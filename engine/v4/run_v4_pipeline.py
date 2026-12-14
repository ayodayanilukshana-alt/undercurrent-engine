#!/usr/bin/env python3
'''UNDERCURRENT V4 — End-to-End Senior-Editor Documentary Runner.
Builds:
  1. Procedural look-matched desk/paper/grain textures + offline fonts
  2. Story blueprint via RelayModels AI (or calibrated showcase)
  3. 6 DISTINCT real Wikimedia Commons archival prints (prepped to unified look + exact aspect)
  4. Real historical-era GeoJSON projected map plate
  5. Beat-by-beat continuous 3-layer zero-fail TTS (Gemini -> edge-tts -> offline neural piper-tts)
     with exact measured timestamps (ZERO mid-sentence audio cutoffs!)
  6. Zero-Collision 6-Zone WorldGenerated.tsx + frame-exact timeline.json
  7. Studio foley SFX pack + mastered -14 LUFS mix.wav
  8. v4_manifest.json with exact durationInFrames for Remotion V4Doc
'''
from __future__ import annotations
import argparse, asyncio, base64, json, os, shutil, subprocess, sys, urllib.request, wave

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from engine.v4.make_textures import generate_textures
from engine.v4.make_map import project_map
from engine.v4.make_sfx_v4 import generate_sfx_pack
from engine.v4.media_hunter import ensure_v4_fonts, hunt_distinct_prints
from engine.v4.mix_v4 import mix_timeline_audio, probe_duration, trim_voice_pauses
from engine.v4.director_v4 import compile_world_and_timeline, plan_story_blueprint

SR = 48000
PIPER_MODEL_URL = "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_US/ryan/high/en_US-ryan-high.onnx"
PIPER_CONFIG_URL = "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_US/ryan/high/en_US-ryan-high.onnx.json"


def _synth_gemini_tts(text: str, out_wav: str) -> bool:
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        return False
    for model in ["gemini-2.5-flash-preview-tts"]:
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}"
            payload = json.dumps(
                {
                    "contents": [{"parts": [{"text": f"Speak in a calm, authoritative, cinematic documentary narrator voice with natural cadence: {text}"}]}],
                    "generationConfig": {
                        "responseModalities": ["AUDIO"],
                        "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": "Charon"}}},
                    },
                }
            ).encode("utf-8")
            req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=45) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            part = data["candidates"][0]["content"]["parts"][0]["inlineData"]
            pcm = base64.b64decode(part["data"])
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
            print(f"[v4/tts] gemini skipped: {str(exc)[:120]}", flush=True)
    return False


def _synth_edge_tts(text: str, out_wav: str) -> bool:
    try:
        import edge_tts
    except Exception:
        return False
    mp3 = out_wav + ".mp3"
    for voice in ["en-US-AndrewMultilingualNeural", "en-GB-RyanNeural", "en-US-ChristopherNeural"]:
        try:
            async def _run():
                comm = edge_tts.Communicate(text, voice, rate="+2%")
                await comm.save(mp3)
            asyncio.run(_run())
            if os.path.exists(mp3) and os.path.getsize(mp3) > 1000:
                subprocess.run(
                    ["ffmpeg", "-nostdin", "-y", "-v", "error", "-i", mp3, "-ar", str(SR), "-ac", "1", out_wav],
                    check=True,
                    timeout=45,
                )
                os.remove(mp3)
                return True
        except Exception as exc:
            print(f"[v4/tts] edge-tts ({voice}) skipped: {str(exc)[:100]}", flush=True)
    return False


def _ensure_piper_model(cache_dir: str = ".cache/piper") -> tuple[str, str] | None:
    os.makedirs(cache_dir, exist_ok=True)
    onnx = os.path.join(cache_dir, "en_US-ryan-high.onnx")
    cfg = os.path.join(cache_dir, "en_US-ryan-high.onnx.json")
    try:
        if not (os.path.exists(onnx) and os.path.getsize(onnx) > 1_000_000):
            print("[v4/tts] downloading offline neural Piper voice (en_US-ryan-high)...", flush=True)
            urllib.request.urlretrieve(PIPER_MODEL_URL, onnx)
        if not (os.path.exists(cfg) and os.path.getsize(cfg) > 500):
            urllib.request.urlretrieve(PIPER_CONFIG_URL, cfg)
        return onnx, cfg
    except Exception as exc:
        print(f"[v4/tts] piper download error: {exc}", flush=True)
        return None


def _synth_piper_tts(text: str, out_wav: str) -> bool:
    model_pair = _ensure_piper_model()
    if not model_pair:
        return False
    onnx, cfg = model_pair
    tmp_wav = out_wav + ".piper.wav"
    try:
        if shutil.which("piper"):
            subprocess.run(
                ["piper", "--model", onnx, "--config", cfg, "--output_file", tmp_wav],
                input=text.encode("utf-8"),
                check=True,
                timeout=60,
            )
        else:
            from piper.voice import PiperVoice
            voice = PiperVoice.load(onnx, config_path=cfg)
            with wave.open(tmp_wav, "wb") as wf:
                voice.synthesize(text, wf)
        subprocess.run(
            ["ffmpeg", "-nostdin", "-y", "-v", "error", "-i", tmp_wav, "-ar", str(SR), "-ac", "1", out_wav],
            check=True,
            timeout=45,
        )
        os.remove(tmp_wav)
        return os.path.exists(out_wav) and os.path.getsize(out_wav) > 4000
    except Exception as exc:
        print(f"[v4/tts] piper error: {exc}", flush=True)
        return False


def synthesize_beats_continuous(beats: list[dict], work_dir: str) -> tuple[str, list[dict]]:
    os.makedirs(work_dir, exist_ok=True)
    gemini_broken = False
    edge_broken = False
    engine_used = "unknown"

    timings = []
    cursor = 0.25

    lead_wav = os.path.join(work_dir, "lead_sil.wav")
    subprocess.run(
        ["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=mono", "-t", "0.25", lead_wav],
        check=True,
        timeout=30,
    )
    concat_inputs = [lead_wav]

    gap_wav = os.path.join(work_dir, "gap_sil.wav")
    gap_s = 0.18
    subprocess.run(
        ["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=mono", "-t", str(gap_s), gap_wav],
        check=True,
        timeout=30,
    )

    for idx, beat in enumerate(beats):
        text = str(beat.get("narration") or "").strip()
        raw_wav = os.path.join(work_dir, f"beat_{idx}_raw.wav")
        clean_wav = os.path.join(work_dir, f"beat_{idx}.wav")

        ok = False
        if not gemini_broken:
            ok = _synth_gemini_tts(text, raw_wav)
            if ok:
                engine_used = "gemini"
            else:
                gemini_broken = True
        if not ok and not edge_broken:
            ok = _synth_edge_tts(text, raw_wav)
            if ok:
                engine_used = "edge"
            else:
                edge_broken = True
        if not ok:
            ok = _synth_piper_tts(text, raw_wav)
            if ok:
                engine_used = "piper"
        if not ok:
            raise RuntimeError(f"All 3 TTS engines failed on beat {idx}")

        dur = trim_voice_pauses(raw_wav, clean_wav, tempo=1.05)
        start_t = round(cursor, 3)
        end_t = round(cursor + dur, 3)
        timings.append({"id": beat.get("id", f"b{idx + 1}"), "start": start_t, "end": end_t, "duration": round(dur, 3)})
        concat_inputs.append(clean_wav)
        cursor = end_t
        if idx < len(beats) - 1:
            concat_inputs.append(gap_wav)
            cursor += gap_s

    list_txt = os.path.join(work_dir, "voice_concat.txt")
    with open(list_txt, "w", encoding="utf-8") as f:
        for p in concat_inputs:
            f.write(f"file '{os.path.abspath(p)}'\n")

    full_voice = os.path.join(work_dir, "voice_full.wav")
    subprocess.run(
        ["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", list_txt, "-c:a", "pcm_s16le", "-ar", str(SR), "-ac", "1", full_voice],
        check=True,
        timeout=120,
    )
    print(f"[v4/tts] synthesized {len(beats)} beats via engine={engine_used}, total voice={probe_duration(full_voice):.2f}s", flush=True)
    return full_voice, timings


def build_v4_project(topic: str, look: str, era_year: int, mode: str, seed: int) -> dict:
    remotion_dir = os.path.join(REPO_ROOT, "remotion")
    pub_v4 = os.path.join(remotion_dir, "public", "v4")
    src_v4 = os.path.join(remotion_dir, "src", "v4")
    work_dir = os.path.join(REPO_ROOT, "out", "v4_work")
    sfx_dir = os.path.join(work_dir, "sfx")

    os.makedirs(pub_v4, exist_ok=True)
    os.makedirs(src_v4, exist_ok=True)
    os.makedirs(work_dir, exist_ok=True)

    generate_textures(pub_v4, look=look, seed=seed)
    ensure_v4_fonts(pub_v4)
    generate_sfx_pack(sfx_dir)

    blueprint = plan_story_blueprint(topic=topic, era_year=era_year, mode=mode)
    with open(os.path.join(work_dir, "blueprint.json"), "w", encoding="utf-8") as f:
        json.dump(blueprint, f, indent=2)

    prints = hunt_distinct_prints(blueprint["photo_queries"][:6], pub_v4, look=look)

    mp = blueprint["map"]
    map_json_path = os.path.join(src_v4, "map_data.json")
    map_payload = project_map(
        out_json=map_json_path,
        lon0=float(mp["lon0"]),
        lon1=float(mp["lon1"]),
        lat_top=float(mp["lat_top"]),
        year=int(blueprint.get("era_year") or era_year),
        cache_dir=os.path.join(REPO_ROOT, ".cache", "basemaps"),
    )

    full_voice, beat_timings = synthesize_beats_continuous(blueprint["beats"], os.path.join(work_dir, "voice"))
    vo_dur = probe_duration(full_voice)
    total_dur = round(vo_dur + 1.4, 3)

    world_tsx = os.path.join(src_v4, "WorldGenerated.tsx")
    timeline_json = os.path.join(work_dir, "timeline.json")
    timeline = compile_world_and_timeline(
        blueprint=blueprint,
        beat_timings=beat_timings,
        prints=prints,
        map_payload=map_payload,
        look=look,
        total_duration=total_dur,
        out_world_tsx=world_tsx,
        out_timeline_json=timeline_json,
    )

    mix_wav = os.path.join(pub_v4, "mix.wav")
    final_dur = mix_timeline_audio(timeline, full_voice, sfx_dir, mix_wav)

    fps = 24
    manifest = {
        "fps": fps,
        "durationInFrames": int(round(final_dur * fps)) + 6,
        "durationSeconds": round(final_dur, 3),
        "look": look,
        "audioFile": "v4/mix.wav",
        "topic": blueprint.get("topic", topic),
    }
    manifest_path = os.path.join(src_v4, "v4_manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)

    print(f"[v4/pipeline] READY TO RENDER: {manifest}", flush=True)
    return manifest


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--topic", default="How the 1925 Eiffel Tower Scrap Metal Scam Fooled Paris")
    ap.add_argument("--look", default="vintage_dossier", choices=["vintage_dossier", "noir_3d_archive", "tactical_atlas", "editorial_cinema"])
    ap.add_argument("--era-year", type=int, default=1925)
    ap.add_argument("--mode", default="calibrated_showcase", choices=["calibrated_showcase", "ai_generated"])
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()
    build_v4_project(args.topic, args.look, args.era_year, args.mode, args.seed)
