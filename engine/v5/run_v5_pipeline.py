#!/usr/bin/env python3
"""UNDERCURRENT V5 — End-to-End Dynamic Multi-World Documentary Runner."""
from __future__ import annotations
import argparse, asyncio, base64, hashlib, json, os, shutil, subprocess, sys, urllib.request, wave

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from engine.v5.make_textures_v5 import generate_world_textures
from engine.v5.make_map_v5 import project_map
from engine.v5.make_sfx_v5 import generate_sfx_v5
from engine.v5.media_hunter import ensure_v5_fonts, hunt_real_photos
from engine.v5.mix_v5 import mix_v5_audio, probe_duration, trim_voice_pauses
from engine.v5.dynamic_director import WORLD_AUDIO_BED, compile_v5_plan_and_timeline, generate_dynamic_storyboard

SR = 48000
PIPER_MODEL_URL = "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_US/ryan/high/en_US-ryan-high.onnx"
PIPER_CONFIG_URL = "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_US/ryan/high/en_US-ryan-high.onnx.json"

WORLD_GEMINI_VOICE = {
    "magnates_crimson": "Fenrir",
    "wealth_emerald": "Puck",
    "vintage_dossier": "Charon",
    "noir_3d_archive": "Orus",
    "tactical_atlas": "Fenrir",
    "editorial_cinema": "Charon",
}

WORLD_EDGE_VOICES = {
    "magnates_crimson": ["en-GB-RyanNeural", "en-US-AndrewMultilingualNeural", "en-US-GuyNeural"],
    "wealth_emerald": ["en-GB-RyanNeural", "en-US-BrianMultilingualNeural", "en-US-ChristopherNeural"],
    "vintage_dossier": ["en-US-ChristopherNeural", "en-US-AndrewMultilingualNeural", "en-GB-RyanNeural"],
    "noir_3d_archive": ["en-US-ChristopherNeural", "en-GB-RyanNeural", "en-US-AndrewMultilingualNeural"],
    "tactical_atlas": ["en-US-AndrewMultilingualNeural", "en-US-GuyNeural", "en-GB-RyanNeural"],
    "editorial_cinema": ["en-US-AndrewMultilingualNeural", "en-GB-RyanNeural", "en-US-ChristopherNeural"],
}


def _synth_gemini_tts(text: str, out_wav: str, world: str, language: str) -> bool:
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        return False
    vname = WORLD_GEMINI_VOICE.get(world, "Charon")
    style_hint = (
        "Speak in dramatic, gripping, high-retention documentary narrator style with brisk modern pacing"
        if world in ("magnates_crimson", "wealth_emerald")
        else "Speak in a calm, authoritative, cinematic documentary narrator voice with natural cadence"
    )
    if language == "si":
        style_hint = "Speak naturally and clearly in authoritative Sinhala documentary narrator voice"
    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-tts:generateContent?key={key}"
        payload = json.dumps(
            {
                "contents": [{"parts": [{"text": f"{style_hint}: {text}"}]}],
                "generationConfig": {
                    "responseModalities": ["AUDIO"],
                    "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": vname}}},
                },
            }
        ).encode("utf-8")
        req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=45) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        pcm = base64.b64decode(data["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
        raw_pcm = out_wav + ".pcm"
        with open(raw_pcm, "wb") as f:
            f.write(pcm)
        subprocess.run(
            ["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "s16le", "-ar", "24000", "-ac", "1", "-i", raw_pcm, "-ar", str(SR), "-ac", "1", out_wav],
            check=True,
            timeout=45,
        )
        os.remove(raw_pcm)
        return os.path.exists(out_wav) and os.path.getsize(out_wav) > 4000
    except Exception as exc:
        print(f"[v5/tts] gemini skipped: {str(exc)[:110]}", flush=True)
        return False


def _synth_edge_tts(text: str, out_wav: str, world: str, language: str) -> bool:
    try:
        import edge_tts
    except Exception:
        return False
    voices = ["si-LK-SameeraNeural", "si-LK-ThiliniNeural"] if language == "si" else WORLD_EDGE_VOICES.get(world, ["en-GB-RyanNeural"])
    mp3 = out_wav + ".mp3"
    for v in voices:
        try:
            async def _run():
                comm = edge_tts.Communicate(text, v, rate="+4%")
                await comm.save(mp3)
            asyncio.run(_run())
            if os.path.exists(mp3) and os.path.getsize(mp3) > 1000:
                subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-i", mp3, "-ar", str(SR), "-ac", "1", out_wav], check=True, timeout=45)
                os.remove(mp3)
                return True
        except Exception as exc:
            print(f"[v5/tts] edge ({v}) skipped: {str(exc)[:90]}", flush=True)
    return False


def _synth_piper_tts(text: str, out_wav: str, cache_dir: str = ".cache/piper") -> bool:
    os.makedirs(cache_dir, exist_ok=True)
    onnx = os.path.join(cache_dir, "en_US-ryan-high.onnx")
    cfg = os.path.join(cache_dir, "en_US-ryan-high.onnx.json")
    try:
        if not (os.path.exists(onnx) and os.path.getsize(onnx) > 1_000_000):
            urllib.request.urlretrieve(PIPER_MODEL_URL, onnx)
        if not (os.path.exists(cfg) and os.path.getsize(cfg) > 500):
            urllib.request.urlretrieve(PIPER_CONFIG_URL, cfg)
        tmp = out_wav + ".piper.wav"
        if shutil.which("piper"):
            subprocess.run(["piper", "--model", onnx, "--config", cfg, "--output_file", tmp], input=text.encode("utf-8"), check=True, timeout=60)
        else:
            from piper.voice import PiperVoice
            voice = PiperVoice.load(onnx, config_path=cfg)
            with wave.open(tmp, "wb") as wf:
                voice.synthesize(text, wf)
        subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-i", tmp, "-ar", str(SR), "-ac", "1", out_wav], check=True, timeout=45)
        os.remove(tmp)
        return os.path.exists(out_wav) and os.path.getsize(out_wav) > 4000
    except Exception as exc:
        print(f"[v5/tts] piper error: {exc}", flush=True)
        return False


def synthesize_scenes_tts(scenes: list[dict], work_dir: str, world: str, language: str) -> tuple[str, list[dict]]:
    os.makedirs(work_dir, exist_ok=True)
    gemini_bad = False
    edge_bad = False
    engine_used = "unknown"

    lead_wav = os.path.join(work_dir, "lead.wav")
    gap_wav = os.path.join(work_dir, "gap.wav")
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=mono", "-t", "0.25", lead_wav], check=True, timeout=30)
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=mono", "-t", "0.16", gap_wav], check=True, timeout=30)

    concat_inputs = [lead_wav]
    timings = []
    cursor = 0.25

    for idx, sc in enumerate(scenes):
        text = str(sc.get("narration") or "").strip()
        raw_wav = os.path.join(work_dir, f"b{idx}_raw.wav")
        clean_wav = os.path.join(work_dir, f"b{idx}.wav")

        ok = False
        if not gemini_bad:
            ok = _synth_gemini_tts(text, raw_wav, world, language)
            if ok:
                engine_used = "gemini"
            else:
                gemini_bad = True
        if not ok and not edge_bad:
            ok = _synth_edge_tts(text, raw_wav, world, language)
            if ok:
                engine_used = "edge"
            else:
                edge_bad = True
        if not ok:
            ok = _synth_piper_tts(text, raw_wav)
            if ok:
                engine_used = "piper"
        if not ok:
            raise RuntimeError(f"All TTS layers failed on scene {idx}")

        dur = trim_voice_pauses(raw_wav, clean_wav, tempo=1.06 if world in ("magnates_crimson", "wealth_emerald") else 1.04)
        timings.append({"id": f"s{idx}", "start": round(cursor, 3), "end": round(cursor + dur, 3), "duration": round(dur, 3)})
        concat_inputs.append(clean_wav)
        cursor += dur
        if idx < len(scenes) - 1:
            concat_inputs.append(gap_wav)
            cursor += 0.16

    list_txt = os.path.join(work_dir, "concat.txt")
    with open(list_txt, "w", encoding="utf-8") as f:
        for p in concat_inputs:
            f.write(f"file '{os.path.abspath(p)}'\n")

    full_voice = os.path.join(work_dir, "voice_full.wav")
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", list_txt, "-c:a", "pcm_s16le", "-ar", str(SR), "-ac", "1", full_voice], check=True, timeout=120)
    print(f"[v5/tts] engine={engine_used} scenes={len(scenes)} total_voice={probe_duration(full_voice):.2f}s", flush=True)
    return full_voice, timings


def build_v5(world: str, topic: str, language: str, beats: int, seed: int | None = None) -> dict:
    remotion_dir = os.path.join(REPO_ROOT, "remotion")
    pub_v5 = os.path.join(remotion_dir, "public", "v5")
    src_v5 = os.path.join(remotion_dir, "src", "v5")
    work_dir = os.path.join(REPO_ROOT, "out", f"v5_{world}")
    sfx_dir = os.path.join(work_dir, "sfx")

    os.makedirs(pub_v5, exist_ok=True)
    os.makedirs(src_v5, exist_ok=True)
    os.makedirs(work_dir, exist_ok=True)

    actual_seed = seed if seed is not None else int(hashlib.md5(f"{world}:{topic}".encode()).hexdigest()[:8], 16) % 10000

    # 1. Procedural textures + offline fonts + world soundscapes & foley SFX
    generate_world_textures(pub_v5, world=world, seed=actual_seed)
    ensure_v5_fonts(pub_v5)
    generate_sfx_v5(sfx_dir)

    # 2. 100% Dynamic AI Storyboard (NO hardcoded structure!)
    storyboard = generate_dynamic_storyboard(world=world, topic=topic, language=language, beat_count=beats)
    with open(os.path.join(work_dir, "storyboard.json"), "w", encoding="utf-8") as f:
        json.dump(storyboard, f, indent=2, ensure_ascii=False)

    # 3. Collect all photo queries across all AI-selected scenes and hunt REAL distinct photos
    flat_queries = []
    q_counter = 1
    for sc in storyboard["scenes"]:
        for pq in sc.get("photo_queries") or []:
            gslot = f"p{q_counter}"
            pq["_global_slot"] = gslot
            flat_queries.append({"slot": gslot, "query": pq.get("query", ""), "caption": pq.get("caption", "")})
            q_counter += 1

    photo_map = hunt_real_photos(flat_queries, pub_v5, world=world) if flat_queries else {}

    # 4. Project historical GeoJSON map for the story's region & era
    mr = storyboard.get("map_region") or {"lon0": -10.0, "lon1": 28.0, "lat_top": 55.0}
    map_payload = project_map(
        out_json=os.path.join(src_v5, "map_data.json"),
        lon0=float(mr.get("lon0", -10.0)),
        lon1=float(mr.get("lon1", 28.0)),
        lat_top=float(mr.get("lat_top", 55.0)),
        year=int(storyboard.get("era_year", 1980)),
        cache_dir=os.path.join(REPO_ROOT, ".cache", "basemaps"),
    )

    # 5. Synthesize voiceover beat-by-beat & measure exact durations
    full_voice, beat_timings = synthesize_scenes_tts(storyboard["scenes"], os.path.join(work_dir, "voice"), world=world, language=language)
    total_dur = round(probe_duration(full_voice) + 1.4, 3)

    # 6. Compile dynamic zero-collision spatial plan + timeline
    plan, timeline = compile_v5_plan_and_timeline(
        storyboard=storyboard,
        beat_timings=beat_timings,
        photo_map=photo_map,
        map_payload=map_payload,
        world=world,
        total_duration=total_dur,
        seed=actual_seed,
        out_plan_json=os.path.join(src_v5, "v5_plan.json"),
        out_timeline_json=os.path.join(work_dir, "timeline.json"),
    )

    # 7. Master world-specific -14 LUFS audio mix & sync exact durationInFrames
    final_dur = mix_v5_audio(timeline, full_voice, sfx_dir, os.path.join(pub_v5, "mix.wav"))
    plan["durationSeconds"] = round(final_dur, 3)
    plan["durationInFrames"] = int(round(final_dur * plan["fps"])) + 6
    with open(os.path.join(src_v5, "v5_plan.json"), "w", encoding="utf-8") as f:
        json.dump(plan, f, indent=2, ensure_ascii=False)

    print(f"[v5/pipeline] READY: world={world} modules={[n['type'] for n in plan['nodes']]} frames={plan['durationInFrames']}", flush=True)
    return plan


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--world", default="magnates_crimson", choices=list(WORLD_AUDIO_BED.keys()))
    ap.add_argument("--topic", default="auto")
    ap.add_argument("--language", default="en", choices=["en", "si"])
    ap.add_argument("--beats", type=int, default=6)
    ap.add_argument("--seed", type=int, default=None)
    args = ap.parse_args()
    build_v5(args.world, args.topic, args.language, args.beats, args.seed)
