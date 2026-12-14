#!/usr/bin/env python3
"""UNDERCURRENT V7 — 12-Style Multi-Universe Runner (lazy imports so --emit-matrix needs zero numpy/PIL!)."""
from __future__ import annotations
import argparse, asyncio, base64, hashlib, json, os, shutil, subprocess, sys, urllib.request, wave

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from engine.v7.style_registry import STYLES_12, STYLE_ORDER, build_12_style_showcase_jobs, load_channels_with_12_styles

SR = 48000
PIPER_URL = "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_US/ryan/high/en_US-ryan-high.onnx"
PIPER_CFG = "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_US/ryan/high/en_US-ryan-high.onnx.json"
EDGE_VOICES = {
    "en": ["en-GB-RyanNeural", "en-US-AndrewMultilingualNeural", "en-US-ChristopherNeural", "en-US-GuyNeural"],
    "si": ["si-LK-SameeraNeural", "si-LK-ThiliniNeural"],
    "de": ["de-DE-ConradNeural", "de-DE-KillianNeural"],
    "es": ["es-ES-AlvaroNeural", "es-MX-JorgeNeural"],
}
GEMINI_VOICES = ["Charon", "Fenrir", "Orus", "Puck"]


def _tts_gemini(text: str, out_wav: str, lang: str, vidx: int) -> bool:
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        return False
    vname = GEMINI_VOICES[vidx % len(GEMINI_VOICES)]
    hint = "Speak naturally in Sinhala documentary style" if lang == "si" else "Speak briskly in engaging documentary narrator voice"
    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-tts:generateContent?key={key}"
        payload = json.dumps({"contents": [{"parts": [{"text": f"{hint}: {text}"}]}], "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": vname}}}}}).encode("utf-8")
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


def _tts_edge(text: str, out_wav: str, lang: str, vidx: int) -> bool:
    try:
        import edge_tts
    except Exception:
        return False
    pool = EDGE_VOICES.get(lang, EDGE_VOICES["en"])
    ordered = pool[vidx % len(pool):] + pool[: vidx % len(pool)]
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


def _synth_beats_tts(beats: list[dict], work_dir: str, lang: str, vidx: int, style_id: str) -> tuple[str, list[dict]]:
    from engine.v7.media_assets import probe_duration, trim_voice
    os.makedirs(work_dir, exist_ok=True)
    gem_bad = edge_bad = False
    used = "unknown"
    tempo = 1.01 if style_id in ("cozy_lofi", "dark_mood_edit") else (1.09 if style_id == "retention_memecut" else 1.06)

    lead = os.path.join(work_dir, "lead.wav")
    gap = os.path.join(work_dir, "gap.wav")
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=mono", "-t", "0.18", lead], check=True, timeout=30)
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=mono", "-t", "0.10", gap], check=True, timeout=30)

    parts = [lead]
    timings = []
    cursor = 0.18

    for i, b in enumerate(beats):
        txt = str(b.get("narration") or "").strip()
        raw = os.path.join(work_dir, f"b{i:02d}_raw.wav")
        cln = os.path.join(work_dir, f"b{i:02d}.wav")
        ok = False
        if not gem_bad:
            ok = _tts_gemini(txt, raw, lang, vidx)
            if ok:
                used = "gemini"
            else:
                gem_bad = True
        if not ok and not edge_bad:
            ok = _tts_edge(txt, raw, lang, vidx)
            if ok:
                used = "edge"
            else:
                edge_bad = True
        if not ok:
            ok = _tts_piper(txt, raw)
            if ok:
                used = "piper"
        if not ok:
            raise RuntimeError(f"All 3 TTS layers failed on beat {i}")

        dur = trim_voice(raw, cln, tempo=tempo)
        timings.append({"start": round(cursor, 3), "end": round(cursor + dur, 3), "duration": round(dur, 3)})
        parts.append(cln)
        cursor += dur
        if i < len(beats) - 1:
            parts.append(gap)
            cursor += 0.10

    lst = os.path.join(work_dir, "list.txt")
    open(lst, "w", encoding="utf-8").write("".join(f"file '{os.path.abspath(p)}'\n" for p in parts))
    full = os.path.join(work_dir, "voice_full.wav")
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c:a", "pcm_s16le", "-ar", str(SR), "-ac", "1", full], check=True, timeout=90)
    print(f"[v7/tts] engine={used} beats={len(beats)} total={probe_duration(full):.2f}s avg={cursor / max(1, len(beats)):.2f}s/beat", flush=True)
    return full, timings


def run_build(style_id: str, channel_slug: str, beats_count: int = 12, custom_topic: str = "auto") -> dict:
    from engine.v7.media_assets import ensure_fonts, generate_sfx_pack, generate_textures, hunt_photos, master_audio, probe_duration, project_map
    from engine.v7.ai_showrunner import assemble_v7_plan, plan_v7_episode

    channels = load_channels_with_12_styles(REPO_ROOT)
    ch = next((c for c in channels if c["slug"] == channel_slug), None)
    if style_id not in STYLES_12:
        style_id = ch["style_id"] if ch else "kinetic_motion"
    style = STYLES_12[style_id]
    ch_name = ch["name"] if ch else style["label"]
    ch_slug = ch["slug"] if ch else style_id.replace("_", "-")
    ch_lang = str((ch or {}).get("language") or "en").lower()
    concept = (ch or {}).get("concept_json") or {"style": style_id}

    seed = int(hashlib.md5(f"{ch_slug}:{style_id}:{custom_topic}".encode()).hexdigest()[:8], 16) % 10000
    remotion_dir = os.path.join(REPO_ROOT, "remotion")
    pub_v7 = os.path.join(remotion_dir, "public", "v7")
    src_v7 = os.path.join(remotion_dir, "src", "v7")
    work_dir = os.path.join(REPO_ROOT, "out", f"v7_{style_id}_{ch_slug}")
    sfx_dir = os.path.join(work_dir, "sfx")

    os.makedirs(pub_v7, exist_ok=True)
    os.makedirs(src_v7, exist_ok=True)
    os.makedirs(work_dir, exist_ok=True)

    ensure_fonts(pub_v7)
    generate_textures(pub_v7, seed=seed)
    generate_sfx_pack(sfx_dir)

    sb = plan_v7_episode(ch_name, concept, style, language=ch_lang, beat_count=beats_count, custom_topic=custom_topic)
    open(os.path.join(work_dir, "storyboard.json"), "w", encoding="utf-8").write(json.dumps(sb, indent=2, ensure_ascii=False))

    flat_q = []
    qc = 1
    for b in sb["beats"]:
        if isinstance(b.get("photo_query"), dict) and b["photo_query"].get("query"):
            gs = f"p{qc}"
            b["_p1"] = gs
            flat_q.append({"slot": gs, "query": b["photo_query"]["query"], "caption": b["photo_query"].get("caption", "")})
            qc += 1
        if isinstance(b.get("photo2_query"), dict) and b["photo2_query"].get("query"):
            gs = f"p{qc}"
            b["_p2"] = gs
            flat_q.append({"slot": gs, "query": b["photo2_query"]["query"], "caption": b["photo2_query"].get("caption", "")})
            qc += 1

    photo_map = hunt_photos(flat_q, pub_v7, style_id) if flat_q else {}
    mr = sb.get("map_region") or {"lon0": -10.0, "lon1": 28.0, "lat_top": 55.0}
    map_payload = project_map(os.path.join(src_v7, "map_data.json"), float(mr.get("lon0", -10)), float(mr.get("lon1", 28)), float(mr.get("lat_top", 55)), int(sb.get("era_year", 1980)))

    full_voice, timings = _synth_beats_tts(sb["beats"], os.path.join(work_dir, "voice"), ch_lang, seed, style_id)
    total_dur = round(probe_duration(full_voice) + 1.0, 3)

    plan_path = os.path.join(src_v7, "v7_plan.json")
    plan, sfx_cues = assemble_v7_plan(ch_slug, ch_name, ch_lang, style, sb, timings, photo_map, map_payload, total_dur, plan_path)

    final_dur = master_audio(sfx_cues, style["audioBed"], full_voice, sfx_dir, os.path.join(pub_v7, "mix.wav"))
    plan["durationSeconds"] = round(final_dur, 3)
    plan["durationInFrames"] = int(round(final_dur * plan["fps"])) + 4
    open(plan_path, "w", encoding="utf-8").write(json.dumps(plan, indent=2, ensure_ascii=False))

    print(f"[v7/ready] style={style_id} channel={ch_slug} beats={len(plan['beats'])} dur={final_dur:.1f}s", flush=True)
    return plan


def emit_matrix(selection: str, single_style: str = "") -> None:
    if single_style and single_style in STYLES_12:
        jobs = [j for j in build_12_style_showcase_jobs(REPO_ROOT) if j["style_id"] == single_style]
    elif selection == "all_12_styles":
        jobs = build_12_style_showcase_jobs(REPO_ROOT)
    elif selection == "batch_1_6":
        jobs = build_12_style_showcase_jobs(REPO_ROOT)[0:6]
    elif selection == "batch_7_12":
        jobs = build_12_style_showcase_jobs(REPO_ROOT)[6:12]
    elif selection == "all_channels":
        chs = load_channels_with_12_styles(REPO_ROOT)
        jobs = [{"job_key": f"{c['style_id']}__{c['slug']}", "style_id": c["style_id"], "channel_slug": c["slug"], "channel_name": c["name"], "language": str(c.get("language") or "en")} for c in chs]
    else:
        jobs = build_12_style_showcase_jobs(REPO_ROOT)
    print(json.dumps(jobs))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--emit-matrix", default="")
    ap.add_argument("--single-style", default="")
    ap.add_argument("--style", default="")
    ap.add_argument("--channel", default="")
    ap.add_argument("--beats", type=int, default=12)
    ap.add_argument("--topic", default="auto")
    ap.add_argument("--verify-sheet", nargs=2, metavar=("MP4", "JPG"))
    a = ap.parse_args()
    if a.emit_matrix:
        emit_matrix(a.emit_matrix, a.single_style)
    elif a.verify_sheet:
        from engine.v7.media_assets import make_contact_sheet_and_verify
        make_contact_sheet_and_verify(a.verify_sheet[0], a.verify_sheet[1])
    elif a.style or a.channel:
        run_build(a.style, a.channel, a.beats, a.topic)
    else:
        print(json.dumps(build_12_style_showcase_jobs(REPO_ROOT), indent=2, ensure_ascii=False))
