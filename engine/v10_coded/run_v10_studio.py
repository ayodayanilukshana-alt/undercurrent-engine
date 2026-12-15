#!/usr/bin/env python3
"""UNDERCURRENT V10 — DeepSeek AI-Coded Whiteboard Documentary End-to-End Orchestrator.
  --stage prepare : Topic + Visual World -> Multi-Scene Plan -> Vision-Verified Real Photos ->
                    Parallel Sentence TTS -> Parallel DeepSeek TSX Coding + `npx tsc --noEmit` Auto-Repair ->
                    6-Layout Diverse Thumbnail -> SEO -> Emits parallel render chunks!
  --stage stitch  : Losslessly stitches chunk MP4s, muxes -14 LUFS audio, creates 4x3 QC sheet,
                    and optionally auto-uploads to YouTube (USA Afternoon 3-6 PM ET)!"""
from __future__ import annotations
import argparse, asyncio, base64, concurrent.futures, glob, hashlib, json, math, os, shutil, subprocess, sys, urllib.request, wave

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

SR = 48000
PIPER_URL = "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_US/ryan/high/en_US-ryan-high.onnx"
PIPER_CFG = "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_US/ryan/high/en_US-ryan-high.onnx.json"
EDGE_EN = ["en-US-AndrewMultilingualNeural", "en-GB-RyanNeural", "en-US-ChristopherNeural"]


def _tts_edge(text: str, out_wav: str, lang: str, slot_idx: int) -> bool:
    try:
        import edge_tts
    except Exception:
        return False
    pool = ["si-LK-SameeraNeural", "si-LK-ThiliniNeural"] if lang == "si" else (EDGE_EN[slot_idx % 3:] + EDGE_EN[:slot_idx % 3])
    mp3 = out_wav + ".mp3"
    for v in pool:
        try:
            async def _go():
                await edge_tts.Communicate(text, v, rate="+4%").save(mp3)
            asyncio.run(_go())
            if os.path.exists(mp3) and os.path.getsize(mp3) > 800:
                subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-i", mp3, "-ar", str(SR), "-ac", "1", out_wav], check=True, timeout=45)
                os.remove(mp3)
                return True
        except Exception:
            continue
    return False


def _tts_gemini(text: str, out_wav: str, lang: str, voice_name: str) -> bool:
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        return False
    hint = "Speak clearly and engagingly in Sinhala" if lang == "si" else "Speak clearly and conversationally like a Veritasium documentary narrator"
    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-tts:generateContent?key={key}"
        payload = json.dumps({
            "contents": [{"parts": [{"text": f"{hint}: {text}"}]}],
            "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice_name}}}},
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


def _synth_scenes_tts(scenes: list[dict], work_dir: str, lang: str, slot_idx: int, voice_name: str) -> tuple[str, list[dict]]:
    """Synthesize every sentence in parallel (edge-tts -> piper -> gemini) and stamp exact relative timings per scene!"""
    from engine.v10_coded.media_hunter import probe_duration, trim_voice
    os.makedirs(work_dir, exist_ok=True)

    flat_items: list[tuple[int, int, str]] = []
    for si, sc in enumerate(scenes):
        for sj, txt in enumerate(sc.get("sentences") or []):
            flat_items.append((si, sj, str(txt).strip()))

    # Quick probe on sentence 0
    probe_wav = os.path.join(work_dir, "probe.wav")
    active = "piper"
    if len(flat_items) <= 20 and _tts_gemini(flat_items[0][2], probe_wav, lang, voice_name):
        active = "gemini"
    elif _tts_edge(flat_items[0][2], probe_wav, lang, slot_idx):
        active = "edge"
    else:
        if not _tts_piper(flat_items[0][2], probe_wav):
            raise RuntimeError("All 3 TTS layers failed!")
        active = "piper"
    print(f"[v10/tts] engine={active} synthesizing {len(flat_items)} sentences across {len(scenes)} scenes", file=sys.stderr, flush=True)

    def _job(k: int) -> tuple[int, str, float]:
        si, sj, txt = flat_items[k]
        raw = os.path.join(work_dir, f"s{si:02d}_{sj:02d}_raw.wav")
        cln = os.path.join(work_dir, f"s{si:02d}_{sj:02d}.wav")
        ok = False
        if active == "gemini":
            ok = _tts_gemini(txt, raw, lang, voice_name)
        if not ok and active in ("gemini", "edge"):
            ok = _tts_edge(txt, raw, lang, slot_idx)
        if not ok:
            ok = _tts_piper(txt, raw)
        if not ok:
            raise RuntimeError(f"TTS failed on sentence {k}")
        dur = trim_voice(raw, cln, tempo=1.05)
        return k, cln, dur

    res_map: dict[int, tuple[str, float]] = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=1 if active == "gemini" else 4) as ex:
        for fu in concurrent.futures.as_completed([ex.submit(_job, k) for k in range(len(flat_items))]):
            k, p, d = fu.result()
            res_map[k] = (p, d)

    lead = os.path.join(work_dir, "lead.wav")
    sgap = os.path.join(work_dir, "sgap.wav")
    scgap = os.path.join(work_dir, "scgap.wav")
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=mono", "-t", "0.22", lead], check=True, timeout=30)
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=mono", "-t", "0.14", sgap], check=True, timeout=30)
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=mono", "-t", "0.32", scgap], check=True, timeout=30)

    parts = [lead]
    cursor = 0.22
    fps = 24
    sfx_cues: list[dict] = []
    k = 0
    for si, sc in enumerate(scenes):
        sc_start = cursor
        timed_sents = []
        n_s = len(sc.get("sentences") or [])
        for sj in range(n_s):
            cln, dur = res_map[k]
            k += 1
            rel_s = cursor - sc_start
            timed_sents.append({"text": sc["sentences"][sj], "start_s": round(rel_s, 3), "end_s": round(rel_s + dur, 3)})
            parts.append(cln)
            cursor += dur
            if sj < n_s - 1:
                parts.append(sgap)
                cursor += 0.14
        sc_end = cursor + (0.32 if si < len(scenes) - 1 else 0.8)
        if si < len(scenes) - 1:
            parts.append(scgap)
            cursor += 0.32
            sfx_cues.append({"t": round(max(0.05, sc_end - 0.16), 3), "name": "paper_slide" if si % 2 == 0 else "pan_whoosh", "gain": -17.0})

        sc["sentences"] = timed_sents
        sc["start_s"] = round(sc_start, 3)
        sc["end_s"] = round(sc_end, 3)
        sc["duration_s"] = round(sc_end - sc_start, 3)
        sc["startFrame"] = int(round(sc_start * fps))
        sc["durationInFrames"] = max(24, int(round((sc_end - sc_start) * fps)))
        # Sync marker scratches inside each scene
        for m_i in range(3):
            sfx_cues.append({"t": round(sc_start + 0.3 + m_i * ((sc_end - sc_start) * 0.28), 3), "name": f"marker{m_i}", "gain": -19.5})

    lst = os.path.join(work_dir, "voice_list.txt")
    open(lst, "w", encoding="utf-8").write("".join(f"file '{os.path.abspath(p)}'\n" for p in parts))
    full = os.path.join(work_dir, "voice_full.wav")
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c:a", "pcm_s16le", "-ar", str(SR), "-ac", "1", full], check=True, timeout=180)
    return full, sfx_cues


def stage_prepare(topic_hint: str, length_mode: str, language: str, max_chunks: int, work_dir: str) -> list[dict]:
    from engine.v10_coded.story_architect import pick_fresh_topic_and_world, plan_bespoke_scenes, resolve_target_minutes
    from engine.v10_coded.media_hunter import (
        build_v10_seo_metadata, design_v10_thumbnail, ensure_fonts, generate_sfx,
        generate_whiteboard_texture, hunt_all_scene_photos, master_audio,
    )
    from engine.v10_coded.scene_coder import generate_and_compile_all_scenes

    remotion_dir = os.path.join(REPO_ROOT, "remotion")
    pub_v10 = os.path.join(remotion_dir, "public", "v10")
    src_v10 = os.path.join(remotion_dir, "src", "v10_coded")
    sfx_dir = os.path.join(work_dir, "sfx")
    history_path = os.path.join(REPO_ROOT, "engine", "v10_coded", "published_history.json")
    os.makedirs(pub_v10, exist_ok=True)
    os.makedirs(src_v10, exist_ok=True)
    os.makedirs(work_dir, exist_ok=True)

    pick = pick_fresh_topic_and_world(history_path, topic_hint=topic_hint)
    pal = pick["palette"]
    seed = int(hashlib.md5(f"{pick['topic']}:{pal['id']}".encode()).hexdigest()[:8], 16) % 10000

    ensure_fonts(pub_v10)
    generate_whiteboard_texture(pub_v10, bg_hex=pal["boardBg"], seed=seed)
    generate_sfx(sfx_dir)

    target_min = resolve_target_minutes(length_mode)
    scenes = plan_bespoke_scenes(pick["topic"], pick["angle"], target_minutes=target_min, language=language)

    # 1. Hunt REAL Vision-verified photos for every scene!
    hunt_all_scene_photos(scenes, pick["topic"], pub_v10)

    # 2. Synthesize exact sentence-timed narration audio!
    full_voice, sfx_cues = _synth_scenes_tts(scenes, os.path.join(work_dir, "voice"), language, seed % 3, pick["voice"])
    mix_wav = os.path.join(pub_v10, "mix.wav")
    final_dur = master_audio(sfx_cues, full_voice, sfx_dir, mix_wav)
    fps = 24
    total_frames = int(round(final_dur * fps)) + 6

    # Ensure last scene spans cleanly to total_frames with zero gap
    if scenes:
        scenes[-1]["durationInFrames"] = max(24, total_frames - scenes[-1]["startFrame"])

    # 3. Design 1 of 6 Diverse Whiteboard Thumbnails
    thumb = design_v10_thumbnail(pick["topic"], pick["angle"], pub_v10, language=language)

    # 4. Write v10_manifest.json BEFORE tsc compile check
    manifest = {
        "fps": fps,
        "durationInFrames": total_frames,
        "durationSeconds": round(final_dur, 3),
        "episode_id": "v10_ch01",
        "topic": pick["topic"],
        "angle": pick["angle"],
        "visual_world": pal["name"],
        "language": language,
        "palette": pal,
        "audioFile": "v10/mix.wav",
        "scenes": [{k: v for k, v in sc.items() if k not in ("photo_queries", "key_numbers")} for sc in scenes],
        "thumbnail": thumb,
    }
    manifest_path = os.path.join(src_v10, "v10_manifest.json")
    open(manifest_path, "w", encoding="utf-8").write(json.dumps(manifest, indent=2, ensure_ascii=False))

    # 5. DeepSeek AI Codes EVERY SINGLE SCENE (`Scene_00.tsx`..`Scene_NN.tsx`) + `npx tsc --noEmit` Auto-Repair!
    code_stats = generate_and_compile_all_scenes(scenes, pick["topic"], remotion_dir, language=language, run_tsc=True)
    print(f"[v10/prepare] DeepSeek coded {code_stats['total_scenes']} scenes (repaired={code_stats['repaired']}, fallback={code_stats['fallback']})", file=sys.stderr, flush=True)

    # 6. Build YouTube SEO Metadata with real clean chapter titles
    build_v10_seo_metadata(manifest, os.path.join(work_dir, "youtube_meta.json"))

    # 7. Emit parallel chunk matrix (1 chunk for 90s test, up to 12 chunks for 9-26 min!)
    n_chunks = 1 if final_dur < 130 else max(4, min(max_chunks, math.ceil(total_frames / 2500)))
    per = math.ceil(total_frames / n_chunks)
    chunks = []
    for ci in range(n_chunks):
        fs = ci * per
        fe = min(total_frames - 1, (ci + 1) * per - 1)
        if fs <= fe:
            chunks.append({"idx": f"{ci:02d}", "frame_start": fs, "frame_end": fe})

    print(f"[v10/prepare] READY: '{pick['topic']}' | {final_dur / 60.0:.2f} min ({total_frames} frames) -> {len(chunks)} chunk(s)", file=sys.stderr, flush=True)
    return chunks


def stage_stitch(chunks_dir: str, mix_wav: str, thumb_png: str, meta_json: str, out_mp4: str, out_sheet: str, upload_mode: str, usa_hour: int) -> dict:
    from engine.v10_coded.media_hunter import verify_contact_sheet
    chunk_files = sorted(glob.glob(os.path.join(chunks_dir, "**", "chunk_*.mp4"), recursive=True))
    if not chunk_files:
        raise RuntimeError(f"No chunk_*.mp4 found in {chunks_dir}")

    list_txt = os.path.join(chunks_dir, "concat_list.txt")
    open(list_txt, "w", encoding="utf-8").write("".join(f"file '{os.path.abspath(p)}'\n" for p in chunk_files))
    silent_mp4 = os.path.join(chunks_dir, "stitched_silent.mp4")
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", list_txt, "-c", "copy", silent_mp4], check=True, timeout=240)

    os.makedirs(os.path.dirname(out_mp4) or ".", exist_ok=True)
    subprocess.run(
        [
            "ffmpeg", "-nostdin", "-y", "-v", "error",
            "-i", silent_mp4, "-i", mix_wav,
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "libx264", "-crf", "23", "-maxrate", "4200k", "-bufsize", "8400k", "-preset", "medium", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
            out_mp4,
        ],
        check=True,
        timeout=420,
    )
    verify_contact_sheet(out_mp4, out_sheet)

    if upload_mode != "skip_upload":
        from engine.v9_studio.youtube_uploader import upload_to_youtube
        return upload_to_youtube(out_mp4, thumb_png, meta_json, upload_mode=upload_mode, usa_hour_et=usa_hour)
    return {"status": "skipped_for_safe_review"}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True, choices=["prepare", "stitch"])
    ap.add_argument("--topic", default="auto")
    ap.add_argument("--length", default="sample_90s", choices=["sample_90s", "short_long_9_12min", "random_9_26min", "mid_long_14_18min", "deep_long_20_26min"])
    ap.add_argument("--language", default="en", choices=["en", "si"])
    ap.add_argument("--chunks", type=int, default=12)
    ap.add_argument("--work-dir", default="out/v10_work")
    ap.add_argument("--chunks-dir", default="out/chunks")
    ap.add_argument("--mix-wav", default="remotion/public/v10/mix.wav")
    ap.add_argument("--thumb", default="out/v10_work/thumb_final.png")
    ap.add_argument("--meta", default="out/v10_work/youtube_meta.json")
    ap.add_argument("--out-mp4", default="out/v10_ai_coded_final.mp4")
    ap.add_argument("--out-sheet", default="out/v10_contact_sheet.jpg")
    ap.add_argument("--upload-mode", default="skip_upload", choices=["skip_upload", "scheduled_usa_afternoon", "private_draft", "unlisted", "public_now"])
    ap.add_argument("--usa-hour", type=int, default=16)
    a = ap.parse_args()

    if a.stage == "prepare":
        chs = stage_prepare(a.topic, a.length, a.language, a.chunks, a.work_dir)
        print(json.dumps(chs))
    else:
        res = stage_stitch(a.chunks_dir, a.mix_wav, a.thumb, a.meta, a.out_mp4, a.out_sheet, a.upload_mode, a.usa_hour)
        print(json.dumps(res, indent=2))
