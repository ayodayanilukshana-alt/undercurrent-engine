#!/usr/bin/env python3
"""UNDERCURRENT V9.2 — Production Daily Full-Length Whiteboard Channel Orchestrator.
Supports:
  --stage prepare  : Picks fresh non-repeating viral topic -> 4-chapter 8-min storyboard (or 60s test) ->
                     on-topic AI thumbnail art -> sketches -> TTS -> v9_plan.json -> youtube_meta.json -> emits parallel render chunks!
  --stage stitch   : Losslessly stitches parallel chunk MP4s (`ffmpeg -c copy`), muxes mastered `-14 LUFS` audio,
                     generates 4x3 QC sheet, logs topic to history, and auto-uploads to YouTube scheduled for USA Afternoon (3–6 PM ET)!"""
from __future__ import annotations
import argparse, glob, hashlib, json, math, os, subprocess, sys

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)


def stage_prepare(
    topic_hint: str,
    length_mode: str,
    language: str,
    chunks_count: int,
    work_bundle_dir: str,
) -> list[dict]:
    from engine.v9_studio.ai_director import (
        PALETTES, compile_v9_mural, generate_fast_cut_storyboard,
        generate_full_8min_storyboard, pick_fresh_daily_topic,
    )
    from engine.v9_studio.run_v9_studio import _synth_fast_beats
    from engine.v9_studio.sketch_media import (
        ensure_fonts, generate_whiteboard_sfx, generate_whiteboard_texture,
        hunt_sketch_assets, master_whiteboard_audio, probe_duration,
    )
    from engine.v9_studio.thumb_studio import generate_on_topic_thumbnail_art
    from engine.v9_studio.seo_packager import generate_youtube_metadata

    history_path = os.path.join(REPO_ROOT, "engine", "v9_studio", "published_history.json")
    if topic_hint and topic_hint.strip().lower() not in ("", "auto", "ai_dynamic"):
        ep = {
            "episode_id": "ch01_daily",
            "topic": topic_hint.strip(),
            "angle": "Deep counter-intuitive whiteboard breakdown",
            "opening_layout": "sketch_to_color_hero",
            "ending_layout": "mural_zoom_finale",
            "thumb_style": "after_skool_hero",
            "palette_id": "classic_rsa",
            "voice": "Puck",
        }
    else:
        ep = pick_fresh_daily_topic(history_path, niche_hint="behavioral psychology, hidden engineering, game theory, finance")
        ep["episode_id"] = "ch01_daily"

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

    if length_mode == "full_8min":
        sb = generate_full_8min_storyboard(ep["topic"], ep["angle"], thumb_style=ep["thumb_style"], language=language)
    else:
        sb = generate_fast_cut_storyboard(
            ep["topic"], ep["angle"], ep["opening_layout"], ep["ending_layout"], ep["thumb_style"], "sample_60s", language
        )

    # Hunt real sketch photos for sketch_to_color_hero beats
    queries = []
    qi = 1
    for b in sb["beats"]:
        if isinstance(b.get("photo_query"), dict) and b["photo_query"].get("query"):
            slot = f"sk{qi}"
            b["_asset_slot"] = slot
            queries.append({"slot": slot, "query": b["photo_query"]["query"], "caption": b["photo_query"].get("caption", "")})
            qi += 1

    # On-topic AI Whiteboard Thumbnail artwork (watermark-cropped Pollinations / Gemini / Rich AI SVG)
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

    assets_map = hunt_sketch_assets(queries, pub_v9) if queries else {}
    full_voice, timings = _synth_fast_beats(sb["beats"], os.path.join(work_bundle_dir, "voice"), language, seed % 3, ep["voice"])
    total_dur = round(probe_duration(full_voice) + 1.2, 3)

    plan_path = os.path.join(src_v9, "v9_plan.json")
    plan, sfx_cues = compile_v9_mural(sb, timings, assets_map, ep["episode_id"], pal["id"], language, total_dur, plan_path)

    mix_wav = os.path.join(pub_v9, "mix.wav")
    final_dur = master_whiteboard_audio(sfx_cues, full_voice, sfx_dir, mix_wav)
    total_frames = int(round(final_dur * plan["fps"])) + 6
    plan["durationSeconds"] = round(final_dur, 3)
    plan["durationInFrames"] = total_frames
    open(plan_path, "w", encoding="utf-8").write(json.dumps(plan, indent=2, ensure_ascii=False))

    # Generate Viral YouTube SEO Metadata (Title, Description, Chapters, Tags, Pinned Comment)
    meta_path = os.path.join(work_bundle_dir, "youtube_meta.json")
    generate_youtube_metadata(plan, meta_path)

    # Split total_frames cleanly into parallel chunks (for fast 6-runner parallel 8-min render!)
    n_chunks = 1 if length_mode != "full_8min" else max(2, min(8, chunks_count))
    per = math.ceil(total_frames / n_chunks)
    chunks = []
    for ci in range(n_chunks):
        fs = ci * per
        fe = min(total_frames - 1, (ci + 1) * per - 1)
        if fs <= fe:
            chunks.append({"idx": f"{ci:02d}", "frame_start": fs, "frame_end": fe})

    chunks_file = os.path.join(work_bundle_dir, "chunks.json")
    open(chunks_file, "w", encoding="utf-8").write(json.dumps(chunks))
    print(f"[v9.2/prepare] READY: '{plan['topic']}' | {final_dur:.1f}s ({total_frames} frames) -> {len(chunks)} parallel chunks", file=sys.stderr, flush=True)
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
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", list_txt, "-c", "copy", silent_mp4], check=True, timeout=180)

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
        timeout=300,
    )
    verify_contact_sheet(out_mp4, out_sheet)

    up_res = upload_to_youtube(out_mp4, thumb_png, meta_json, upload_mode=upload_mode, usa_hour_et=usa_hour)
    return up_res


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True, choices=["prepare", "stitch"])
    ap.add_argument("--topic", default="auto")
    ap.add_argument("--length", default="full_8min", choices=["sample_60s", "full_8min"])
    ap.add_argument("--language", default="en", choices=["en", "si"])
    ap.add_argument("--chunks", type=int, default=6)
    ap.add_argument("--work-dir", default="out/ch01_work")
    ap.add_argument("--chunks-dir", default="out/chunks")
    ap.add_argument("--mix-wav", default="remotion/public/v9/mix.wav")
    ap.add_argument("--thumb", default="out/thumb_final.png")
    ap.add_argument("--meta", default="out/ch01_work/youtube_meta.json")
    ap.add_argument("--out-mp4", default="out/channel01_whiteboard_final.mp4")
    ap.add_argument("--out-sheet", default="out/channel01_contact_sheet.jpg")
    ap.add_argument("--upload-mode", default="scheduled_usa_afternoon", choices=["scheduled_usa_afternoon", "private_draft", "unlisted", "public_now", "skip_upload"])
    ap.add_argument("--usa-hour", type=int, default=16)
    a = ap.parse_args()

    if a.stage == "prepare":
        chs = stage_prepare(a.topic, a.length, a.language, a.chunks, a.work_dir)
        print(json.dumps(chs))
    else:
        res = stage_stitch_and_upload(a.chunks_dir, a.mix_wav, a.thumb, a.meta, a.out_mp4, a.out_sheet, a.upload_mode, a.usa_hour)
        print(json.dumps(res, indent=2))
