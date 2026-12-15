#!/usr/bin/env python3
"""UNDERCURRENT V9.3 — Production 9–26 Min Randomized Long-Form Whiteboard & TikTak-Style Thumbnail Runner.
Supports:
  --stage prepare  : Picks fresh topic + randomized 9–26 min duration (or thumb_only_test) ->
                     multi-chapter storyboard with word-count guarantee -> full-bleed 1280x720 TikTak-Draw art ->
                     parallel TTS -> v9_plan.json -> youtube_meta.json -> emits up to 12 parallel render chunks!
  --stage stitch   : Losslessly stitches chunks, muxes -14 LUFS audio, verifies contact sheet, and ONLY uploads to
                     YouTube when upload_mode != 'skip_upload' (default is safe local Artifact download!)."""
from __future__ import annotations
import argparse, concurrent.futures, glob, hashlib, json, math, os, subprocess, sys

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)


def _synth_beats_parallel(beats: list[dict], work_dir: str, lang: str, slot_idx: int, voice_name: str) -> tuple[str, list[dict]]:
    """Fast parallel beat-by-beat TTS (4 concurrent workers for edge-tts/piper; graceful Gemini fallback).
    Synthesizes 150+ beats (20+ minutes of narration!) in ~60-90 seconds."""
    from engine.v9_studio.run_v9_studio import SR, _tts_edge, _tts_gemini, _tts_piper
    from engine.v9_studio.sketch_media import probe_duration, trim_voice

    os.makedirs(work_dir, exist_ok=True)
    # Quick probe on beat 0 to pick the fastest reliable active engine for all beats
    b0_raw = os.path.join(work_dir, "b000_raw.wav")
    b0_txt = str(beats[0].get("narration") or "Welcome.").strip()
    active_engine = "piper"
    if len(beats) <= 25 and _tts_gemini(b0_txt, b0_raw, lang, voice_name):
        active_engine = "gemini"
    elif _tts_edge(b0_txt, b0_raw, lang, slot_idx):
        active_engine = "edge"
    else:
        if not _tts_piper(b0_txt, b0_raw):
            raise RuntimeError("All 3 TTS engines failed on beat 0!")
        active_engine = "piper"

    print(f"[v9.3/tts] locked engine={active_engine} for {len(beats)} beats (parallel workers)", file=sys.stderr, flush=True)

    def _do_one(idx: int) -> tuple[int, str, float]:
        txt = str(beats[idx].get("narration") or "").strip()
        raw = os.path.join(work_dir, f"b{idx:03d}_raw.wav")
        cln = os.path.join(work_dir, f"b{idx:03d}.wav")
        if idx > 0 or not os.path.exists(raw):
            ok = False
            if active_engine == "gemini":
                ok = _tts_gemini(txt, raw, lang, voice_name)
            if not ok and active_engine in ("gemini", "edge"):
                ok = _tts_edge(txt, raw, lang, slot_idx)
            if not ok:
                ok = _tts_piper(txt, raw)
            if not ok:
                raise RuntimeError(f"TTS failed on beat {idx}")
        dur = trim_voice(raw, cln, tempo=1.04)
        return idx, cln, dur

    max_w = 1 if active_engine == "gemini" else 4
    results: dict[int, tuple[str, float]] = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=max_w) as ex:
        futs = [ex.submit(_do_one, i) for i in range(len(beats))]
        for fu in concurrent.futures.as_completed(futs):
            i, path, dur = fu.result()
            results[i] = (path, dur)

    lead = os.path.join(work_dir, "lead.wav")
    gap = os.path.join(work_dir, "gap.wav")
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=mono", "-t", "0.20", lead], check=True, timeout=30)
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=mono", "-t", "0.14", gap], check=True, timeout=30)

    parts = [lead]
    timings = []
    cursor = 0.20
    for i in range(len(beats)):
        cln, dur = results[i]
        timings.append({"start": round(cursor, 3), "end": round(cursor + dur, 3), "duration": round(dur, 3)})
        parts.append(cln)
        cursor += dur
        if i < len(beats) - 1:
            parts.append(gap)
            cursor += 0.14

    lst = os.path.join(work_dir, "concat_voice.txt")
    open(lst, "w", encoding="utf-8").write("".join(f"file '{os.path.abspath(p)}'\n" for p in parts))
    full_wav = os.path.join(work_dir, "voice_full.wav")
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c:a", "pcm_s16le", "-ar", str(SR), "-ac", "1", full_wav], check=True, timeout=180)
    print(f"[v9.3/tts] stitched full voice: {probe_duration(full_wav) / 60.0:.2f} min ({len(beats)} beats)", file=sys.stderr, flush=True)
    return full_wav, timings


def stage_prepare(
    topic_hint: str,
    length_mode: str,
    language: str,
    max_chunks: int,
    work_bundle_dir: str,
) -> list[dict]:
    from engine.v9_studio.ai_director import (
        PALETTES, THUMB_STYLES, compile_v9_mural, generate_fast_cut_storyboard,
        generate_longform_storyboard, pick_fresh_daily_topic, resolve_target_minutes,
    )
    from engine.v9_studio.sketch_media import (
        ensure_fonts, generate_whiteboard_sfx, generate_whiteboard_texture,
        hunt_sketch_assets, master_whiteboard_audio, probe_duration,
    )
    from engine.v9_studio.thumb_studio import generate_on_topic_thumbnail_art
    from engine.v9_studio.seo_packager import generate_youtube_metadata

    history_path = os.path.join(REPO_ROOT, "engine", "v9_studio", "published_history.json")
    if topic_hint and topic_hint.strip().lower() not in ("", "auto", "ai_dynamic"):
        ep = {
            "episode_id": "ch01_longform",
            "topic": topic_hint.strip(),
            "angle": "Deep counter-intuitive whiteboard breakdown",
            "opening_layout": "sketch_to_color_hero",
            "ending_layout": "mural_zoom_finale",
            "thumb_style": THUMB_STYLES[hash(topic_hint) % len(THUMB_STYLES)],
            "palette_id": PALETTES[hash(topic_hint) % len(PALETTES)]["id"],
            "voice": "Puck",
        }
    else:
        ep = pick_fresh_daily_topic(history_path, niche_hint="behavioral psychology, hidden engineering, game theory, finance, historical paradoxes")
        ep["episode_id"] = "ch01_longform"
        ep["thumb_style"] = THUMB_STYLES[hash(ep["topic"]) % len(THUMB_STYLES)]

    pal = next((p for p in PALETTES if p["id"] == ep["palette_id"]), PALETTES[0])
    seed = int(hashlib.md5(f"{ep['topic']}:{pal['id']}".encode()).hexdigest()[:8], 16) % 10000

    remotion_dir = os.path.join(REPO_ROOT, "remotion")
    pub_v9 = os.path.join(remotion_dir, "public", "v9")
    src_v9 = os.path.join(remotion_dir, "src", "v9_studio")
    sfx_dir = os.path.join(work_bundle_dir, "sfx")
    os.makedirs(pub_v9, exist_ok=True)
    os.makedirs(src_v9, exist_ok=True)
    os.makedirs(work_bundle_dir, exist_ok=True)

    ensure_fonts(pub_v9)
    generate_whiteboard_texture(pub_v9, bg_hex=pal["boardBg"], seed=seed)
    generate_whiteboard_sfx(sfx_dir)

    thumb_only = (length_mode == "thumb_only_test")
    if thumb_only or length_mode == "sample_60s":
        sb = generate_fast_cut_storyboard(
            ep["topic"], ep["angle"], ep["opening_layout"], ep["ending_layout"], ep["thumb_style"], "sample_60s", language
        )
    else:
        target_min = resolve_target_minutes(length_mode)
        sb = generate_longform_storyboard(ep["topic"], ep["angle"], target_minutes=target_min, thumb_style=ep["thumb_style"], language=language)

    # Full-Bleed 1280x720 TikTak Draw / Arandano 13 Illustrated Thumbnail Art!
    th = sb.get("thumbnail") or {}
    art_res = generate_on_topic_thumbnail_art(
        topic=sb.get("topic", ep["topic"]),
        angle=sb.get("angle", ep["angle"]),
        visual_brief=str(th.get("visual_brief") or ""),
        accent=pal["accent"],
        accent2=pal["accent2"],
        pub_v9_dir=pub_v9,
        episode_id=ep["episode_id"],
        seed=seed,
    )
    if art_res.get("hero_art_src"):
        th["hero_art_src"] = art_res["hero_art_src"]
    if art_res.get("hero_svg_elements"):
        th["hero_svg_elements"] = art_res["hero_svg_elements"]
    sb["thumbnail"] = th

    plan_path = os.path.join(src_v9, "v9_plan.json")
    meta_path = os.path.join(work_bundle_dir, "youtube_meta.json")

    if thumb_only:
        dummy_timings = [{"start": round(i * 3.0 + 0.18, 3), "end": round((i + 1) * 3.0, 3), "duration": 2.82} for i in range(len(sb["beats"]))]
        plan, _ = compile_v9_mural(sb, dummy_timings, {}, ep["episode_id"], pal["id"], language, 10.0, plan_path)
        generate_youtube_metadata(plan, meta_path)
        print(f"[v9.3/prepare] THUMB-ONLY READY: '{plan['topic']}' style={th.get('style')}", file=sys.stderr, flush=True)
        return []

    # Hunt real photos for sketch_to_color_hero beats (cap at 14 unique sketches to keep prepare fast!)
    queries = []
    qi = 1
    for b in sb["beats"]:
        if isinstance(b.get("photo_query"), dict) and b["photo_query"].get("query"):
            if qi <= 14:
                slot = f"sk{qi}"
                b["_asset_slot"] = slot
                queries.append({"slot": slot, "query": b["photo_query"]["query"], "caption": b["photo_query"].get("caption", "")})
                qi += 1
            else:
                b["layout"] = "custom_doodle_stage"

    assets_map = hunt_sketch_assets(queries, pub_v9) if queries else {}
    full_voice, timings = _synth_beats_parallel(sb["beats"], os.path.join(work_bundle_dir, "voice"), language, seed % 3, ep["voice"])
    total_dur = round(probe_duration(full_voice) + 1.4, 3)

    plan, sfx_cues = compile_v9_mural(sb, timings, assets_map, ep["episode_id"], pal["id"], language, total_dur, plan_path)

    mix_wav = os.path.join(pub_v9, "mix.wav")
    final_dur = master_whiteboard_audio(sfx_cues, full_voice, sfx_dir, mix_wav)
    total_frames = int(round(final_dur * plan["fps"])) + 6
    plan["durationSeconds"] = round(final_dur, 3)
    plan["durationInFrames"] = total_frames
    open(plan_path, "w", encoding="utf-8").write(json.dumps(plan, indent=2, ensure_ascii=False))

    generate_youtube_metadata(plan, meta_path)

    # Smart parallel chunking: ~2,400-3,200 frames/chunk, up to 12 parallel GitHub Actions runners!
    n_chunks = 1 if final_dur < 120 else max(4, min(max_chunks, math.ceil(total_frames / 2600)))
    per = math.ceil(total_frames / n_chunks)
    chunks = []
    for ci in range(n_chunks):
        fs = ci * per
        fe = min(total_frames - 1, (ci + 1) * per - 1)
        if fs <= fe:
            chunks.append({"idx": f"{ci:02d}", "frame_start": fs, "frame_end": fe})

    print(f"[v9.3/prepare] READY: '{plan['topic']}' | {final_dur / 60.0:.2f} min ({total_frames} frames) -> {len(chunks)} parallel chunks", file=sys.stderr, flush=True)
    return chunks


def stage_stitch_and_upload(
    chunks_dir: str,
    mix_wav: str,
    thumb_png: str,
    meta_json: str,
    out_mp4: str,
    out_sheet: str,
    upload_mode: str,
    usa_hour: int,
) -> dict:
    from engine.v9_studio.sketch_media import verify_contact_sheet
    from engine.v9_studio.youtube_uploader import upload_to_youtube

    chunk_files = sorted(glob.glob(os.path.join(chunks_dir, "**", "chunk_*.mp4"), recursive=True))
    if not chunk_files:
        raise RuntimeError(f"No rendered chunk_*.mp4 files found in {chunks_dir}")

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
            "-c:v", "libx264", "-crf", "23", "-maxrate", "4000k", "-bufsize", "8000k", "-preset", "medium", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
            out_mp4,
        ],
        check=True,
        timeout=420,
    )
    verify_contact_sheet(out_mp4, out_sheet)

    up_res = upload_to_youtube(out_mp4, thumb_png, meta_json, upload_mode=upload_mode, usa_hour_et=usa_hour)
    return up_res


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True, choices=["prepare", "stitch"])
    ap.add_argument("--topic", default="auto")
    ap.add_argument("--length", default="random_9_26min", choices=["random_9_26min", "short_long_9_12min", "mid_long_14_18min", "deep_long_20_26min", "sample_60s", "thumb_only_test"])
    ap.add_argument("--language", default="en", choices=["en", "si"])
    ap.add_argument("--chunks", type=int, default=12)
    ap.add_argument("--work-dir", default="out/ch01_work")
    ap.add_argument("--chunks-dir", default="out/chunks")
    ap.add_argument("--mix-wav", default="remotion/public/v9/mix.wav")
    ap.add_argument("--thumb", default="out/thumb_final.png")
    ap.add_argument("--meta", default="out/ch01_work/youtube_meta.json")
    ap.add_argument("--out-mp4", default="out/channel01_whiteboard_final.mp4")
    ap.add_argument("--out-sheet", default="out/channel01_contact_sheet.jpg")
    ap.add_argument("--upload-mode", default="skip_upload", choices=["skip_upload", "scheduled_usa_afternoon", "private_draft", "unlisted", "public_now"])
    ap.add_argument("--usa-hour", type=int, default=16)
    a = ap.parse_args()

    if a.stage == "prepare":
        chs = stage_prepare(a.topic, a.length, a.language, a.chunks, a.work_dir)
        print(json.dumps(chs))
    else:
        res = stage_stitch_and_upload(a.chunks_dir, a.mix_wav, a.thumb, a.meta, a.out_mp4, a.out_sheet, a.upload_mode, a.usa_hour)
        print(json.dumps(res, indent=2))
