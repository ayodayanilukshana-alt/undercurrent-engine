#!/usr/bin/env python3
"""UNDERCURRENT V6 — End-to-End Fast-Cut Channel Runner (supports all 15 channels & EN/SI/DE/ES)."""
from __future__ import annotations
import argparse, asyncio, base64, hashlib, json, os, shutil, subprocess, sys, urllib.request, wave

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from engine.v6.channel_registry import get_channel_by_slug, load_all_channels

SR = 48000

PIPER_URL = "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_US/ryan/high/en_US-ryan-high.onnx"
PIPER_CFG = "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_US/ryan/high/en_US-ryan-high.onnx.json"

EDGE_VOICES_BY_LANG = {
    "en": ["en-GB-RyanNeural", "en-US-AndrewMultilingualNeural", "en-US-ChristopherNeural", "en-US-GuyNeural"],
    "si": ["si-LK-SameeraNeural", "si-LK-ThiliniNeural"],
    "de": ["de-DE-ConradNeural", "de-DE-KillianNeural"],
    "es": ["es-ES-AlvaroNeural", "es-MX-JorgeNeural"],
}
GEMINI_VOICES = ["Charon", "Fenrir", "Orus", "Puck"]


def _tts_gemini(text: str, out_wav: str, lang: str, voice_idx: int) -> bool:
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        return False
    vname = GEMINI_VOICES[voice_idx % len(GEMINI_VOICES)]
    hint = "Speak briskly and authoritatively in Sinhala documentary narration" if lang == "si" else "Speak briskly in engaging, high-retention YouTube documentary narrator voice"
    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-tts:generateContent?key={key}"
        payload = json.dumps({
            "contents": [{"parts": [{"text": f"{hint}: {text}"}]}],
            "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": vname}}}},
        }).encode("utf-8")
        req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=45) as r:
            data = json.loads(r.read().decode("utf-8"))
        pcm = base64.b64decode(data["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
        tmp = out_wav + ".pcm"
        open(tmp, "wb").write(pcm)
        subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "s16le", "-ar", "24000", "-ac", "1", "-i", tmp, "-ar", str(SR), "-ac", "1", out_wav], check=True, timeout=45)
        os.remove(tmp)
        return os.path.exists(out_wav) and os.path.getsize(out_wav) > 3000
    except Exception:
        return False


def _tts_edge(text: str, out_wav: str, lang: str, voice_idx: int) -> bool:
    try:
        import edge_tts
    except Exception:
        return False
    pool = EDGE_VOICES_BY_LANG.get(lang, EDGE_VOICES_BY_LANG["en"])
    ordered = pool[voice_idx % len(pool):] + pool[: voice_idx % len(pool)]
    mp3 = out_wav + ".mp3"
    for v in ordered:
        try:
            async def _go():
                await edge_tts.Communicate(text, v, rate="+5%").save(mp3)
            asyncio.run(_go())
            if os.path.exists(mp3) and os.path.getsize(mp3) > 800:
                subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-i", mp3, "-ar", str(SR), "-ac", "1", out_wav], check=True, timeout=45)
                os.remove(mp3)
                return True
        except Exception:
            continue
    return False


def _tts_piper(text: str, out_wav: str, cache_dir: str = ".cache/piper") -> bool:
    os.makedirs(cache_dir, exist_ok=True)
    onnx = os.path.join(cache_dir, "en_US-ryan-high.onnx")
    cfg = os.path.join(cache_dir, "en_US-ryan-high.onnx.json")
    try:
        if not (os.path.exists(onnx) and os.path.getsize(onnx) > 1_000_000):
            urllib.request.urlretrieve(PIPER_URL, onnx)
        if not (os.path.exists(cfg) and os.path.getsize(cfg) > 500):
            urllib.request.urlretrieve(PIPER_CFG, cfg)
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
        return os.path.exists(out_wav) and os.path.getsize(out_wav) > 3000
    except Exception:
        return False


def synth_fast_shots_tts(shots: list[dict], work_dir: str, lang: str, voice_idx: int) -> tuple[str, list[dict]]:
    from engine.v6.media_assets import probe_duration, trim_voice
    os.makedirs(work_dir, exist_ok=True)
    gem_bad = False
    edge_bad = False
    used = "unknown"

    lead = os.path.join(work_dir, "lead.wav")
    gap = os.path.join(work_dir, "gap.wav")
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=mono", "-t", "0.18", lead], check=True, timeout=30)
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=mono", "-t", "0.10", gap], check=True, timeout=30)

    parts = [lead]
    timings = []
    cursor = 0.18

    for idx, sc in enumerate(shots):
        txt = str(sc.get("narration") or "").strip()
        raw = os.path.join(work_dir, f"s{idx:02d}_raw.wav")
        cln = os.path.join(work_dir, f"s{idx:02d}.wav")

        ok = False
        if not gem_bad:
            ok = _tts_gemini(txt, raw, lang, voice_idx)
            if ok:
                used = "gemini"
            else:
                gem_bad = True
        if not ok and not edge_bad:
            ok = _tts_edge(txt, raw, lang, voice_idx)
            if ok:
                used = "edge"
            else:
                edge_bad = True
        if not ok:
            ok = _tts_piper(txt, raw)
            if ok:
                used = "piper"
        if not ok:
            raise RuntimeError(f"All TTS layers failed on shot {idx}")

        dur = trim_voice(raw, cln, tempo=1.06)
        timings.append({"start": round(cursor, 3), "end": round(cursor + dur, 3), "duration": round(dur, 3)})
        parts.append(cln)
        cursor += dur
        if idx < len(shots) - 1:
            parts.append(gap)
            cursor += 0.10

    lst = os.path.join(work_dir, "list.txt")
    open(lst, "w", encoding="utf-8").write("".join(f"file '{os.path.abspath(p)}'\n" for p in parts))
    full = os.path.join(work_dir, "voice_full.wav")
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c:a", "pcm_s16le", "-ar", str(SR), "-ac", "1", full], check=True, timeout=90)
    avg_s = round(cursor / max(1, len(shots)), 2)
    print(f"[v6/tts] engine={used} shots={len(shots)} total={probe_duration(full):.2f}s avg_shot={avg_s}s", flush=True)
    return full, timings


def run_channel_build(slug: str, shots_count: int = 14, custom_topic: str = "auto") -> dict:
    from engine.v6.media_assets import (
        ensure_fonts, generate_sfx_pack, generate_textures, hunt_photos,
        master_audio, probe_duration, project_map,
    )
    from engine.v6.ai_showrunner import assemble_v6_plan, plan_fast_cut_episode
    ch = get_channel_by_slug(REPO_ROOT, slug)
    dna = ch["dna"]
    seed = int(hashlib.md5(f"{slug}:{custom_topic}".encode()).hexdigest()[:8], 16) % 10000

    remotion_dir = os.path.join(REPO_ROOT, "remotion")
    pub_v6 = os.path.join(remotion_dir, "public", "v6")
    src_v6 = os.path.join(remotion_dir, "src", "v6")
    work_dir = os.path.join(REPO_ROOT, "out", f"v6_{slug}")
    sfx_dir = os.path.join(work_dir, "sfx")

    os.makedirs(pub_v6, exist_ok=True)
    os.makedirs(src_v6, exist_ok=True)
    os.makedirs(work_dir, exist_ok=True)

    ensure_fonts(pub_v6)
    generate_textures(pub_v6, dna, seed=seed)
    generate_sfx_pack(sfx_dir)

    sb = plan_fast_cut_episode(ch, shot_count=shots_count, custom_topic=custom_topic)
    open(os.path.join(work_dir, "storyboard.json"), "w", encoding="utf-8").write(json.dumps(sb, indent=2, ensure_ascii=False))

    # Collect all real photo queries across all 14 shots
    flat_q = []
    qc = 1
    for sc in sb["shots"]:
        if isinstance(sc.get("photo_query"), dict) and sc["photo_query"].get("query"):
            gs = f"p{qc}"
            sc["_photo_slot"] = gs
            flat_q.append({"slot": gs, "query": sc["photo_query"]["query"], "caption": sc["photo_query"].get("caption", "")})
            qc += 1
        if isinstance(sc.get("photo2_query"), dict) and sc["photo2_query"].get("query"):
            gs = f"p{qc}"
            sc["_photo2_slot"] = gs
            flat_q.append({"slot": gs, "query": sc["photo2_query"]["query"], "caption": sc["photo2_query"].get("caption", "")})
            qc += 1

    photo_map = hunt_photos(flat_q, pub_v6, dna) if flat_q else {}

    mr = sb.get("map_region") or {"lon0": -10.0, "lon1": 28.0, "lat_top": 55.0}
    map_payload = project_map(os.path.join(src_v6, "map_data.json"), float(mr.get("lon0", -10)), float(mr.get("lon1", 28)), float(mr.get("lat_top", 55)), int(sb.get("era_year", 1980)))

    full_voice, timings = synth_fast_shots_tts(sb["shots"], os.path.join(work_dir, "voice"), dna["language"], seed)
    total_dur = round(probe_duration(full_voice) + 1.1, 3)

    plan_path = os.path.join(src_v6, "v6_plan.json")
    plan, sfx_cues = assemble_v6_plan(ch, sb, timings, photo_map, map_payload, total_dur, plan_path)

    final_dur = master_audio(sfx_cues, dna["audioBed"], full_voice, sfx_dir, os.path.join(pub_v6, "mix.wav"))
    plan["durationSeconds"] = round(final_dur, 3)
    plan["durationInFrames"] = int(round(final_dur * plan["fps"])) + 4
    open(plan_path, "w", encoding="utf-8").write(json.dumps(plan, indent=2, ensure_ascii=False))

    print(f"[v6/ready] slug={slug} engine={dna['engine']} profile={dna['profile_id']} shots={len(plan['shots'])} dur={final_dur:.1f}s", flush=True)
    return plan


def emit_matrix(selection: str) -> None:
    channels = load_all_channels(REPO_ROOT)
    slugs = [c["slug"] for c in channels]
    if selection == "all_channels":
        picked = slugs
    elif selection == "first_5_distinct_engines":
        seen_eng = set()
        picked = []
        for c in channels:
            eng = c["dna"]["engine"]
            if eng not in seen_eng:
                seen_eng.add(eng)
                picked.append(c["slug"])
        if len(picked) < 5:
            picked = slugs[:5]
    elif selection == "batch_1_5":
        picked = slugs[0:5]
    elif selection == "batch_6_10":
        picked = slugs[5:10]
    elif selection == "batch_11_15":
        picked = slugs[10:15]
    else:
        # Treat selection as single custom slug
        picked = [selection]
    print(json.dumps(picked))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--emit-matrix", default="", help="Print JSON array of channel slugs for GitHub Actions matrix")
    ap.add_argument("--channel", default="", help="Channel slug to build")
    ap.add_argument("--shots", type=int, default=14)
    ap.add_argument("--topic", default="auto")
    ap.add_argument("--contact-sheet", nargs=2, metavar=("MP4", "JPG"))
    a = ap.parse_args()
    if a.emit_matrix:
        emit_matrix(a.emit_matrix)
    elif a.contact_sheet:
        from engine.v6.media_assets import make_contact_sheet
        make_contact_sheet(a.contact_sheet[0], a.contact_sheet[1])
    elif a.channel:
        run_channel_build(a.channel, a.shots, a.topic)
    else:
        print(json.dumps([{"slug": c["slug"], "engine": c["dna"]["engine"], "profile": c["dna"]["profile_id"], "lang": c["dna"]["language"]} for c in load_all_channels(REPO_ROOT)], indent=2, ensure_ascii=False))
