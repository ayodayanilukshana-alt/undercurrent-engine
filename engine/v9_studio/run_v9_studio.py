#!/usr/bin/env python3
"""UNDERCURRENT V9 — True AI-Directed Fast-Cut Whiteboard & High-CTR Thumbnail Runner."""
from __future__ import annotations
import argparse, asyncio, base64, hashlib, json, os, shutil, subprocess, sys, urllib.request, wave

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from engine.v9_studio.ai_director import (
    PALETTES, THUMB_STYLES, brainstorm_3_viral_episodes, compile_v9_mural, generate_fast_cut_storyboard,
)

SR = 48000
PIPER_URL = "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_US/ryan/high/en_US-ryan-high.onnx"
PIPER_CFG = "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_US/ryan/high/en_US-ryan-high.onnx.json"
EDGE_EN = ["en-US-AndrewMultilingualNeural", "en-GB-RyanNeural", "en-US-ChristopherNeural"]


def _tts_gemini(text: str, out_wav: str, lang: str, voice_name: str) -> bool:
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        return False
    hint = (
        "Speak briskly, warmly, and engagingly in Sinhala like a top educational explainer host"
        if lang == "si"
        else "Speak briskly, warmly, and engagingly like a Veritasium or After Skool explainer narrator"
    )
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
                await edge_tts.Communicate(text, v, rate="+6%").save(mp3)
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


def _synth_fast_beats(beats: list[dict], work_dir: str, lang: str, slot_idx: int, voice_name: str) -> tuple[str, list[dict]]:
    from engine.v9_studio.sketch_media import probe_duration, trim_voice
    os.makedirs(work_dir, exist_ok=True)
    gem_bad = edge_bad = False
    used = "unknown"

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
            ok = _tts_gemini(txt, raw, lang, voice_name)
            if ok:
                used = f"gemini:{voice_name}"
            else:
                gem_bad = True
        if not ok and not edge_bad:
            ok = _tts_edge(txt, raw, lang, slot_idx)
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

        dur = trim_voice(raw, cln, tempo=1.07)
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
    print(f"[v9/tts] engine={used} beats={len(beats)} total={probe_duration(full):.2f}s avg={cursor / max(1, len(beats)):.2f}s/beat", flush=True)
    return full, timings


def build_v9_episode(
    episode_id: str,
    topic: str,
    angle: str = "",
    opening_layout: str = "custom_doodle_stage",
    ending_layout: str = "mural_zoom_finale",
    thumb_style: str = "after_skool_hero",
    palette_id: str = "classic_rsa",
    voice_name: str = "Puck",
    slot_idx: int = 0,
    length_mode: str = "sample_60s",
    language: str = "en",
    thumb_only: bool = False,
) -> dict:
    from engine.v9_studio.sketch_media import (
        ensure_fonts, generate_whiteboard_sfx, generate_whiteboard_texture,
        hunt_sketch_assets, master_whiteboard_audio, probe_duration,
    )
    remotion_dir = os.path.join(REPO_ROOT, "remotion")
    pub_v9 = os.path.join(remotion_dir, "public", "v9")
    src_v9 = os.path.join(remotion_dir, "src", "v9_studio")
    work_dir = os.path.join(REPO_ROOT, "out", f"v9_work_{episode_id}")
    sfx_dir = os.path.join(work_dir, "sfx")

    os.makedirs(pub_v9, exist_ok=True)
    os.makedirs(src_v9, exist_ok=True)
    os.makedirs(work_dir, exist_ok=True)

    pal = next((p for p in PALETTES if p["id"] == palette_id), PALETTES[slot_idx % len(PALETTES)])
    seed = int(hashlib.md5(f"{episode_id}:{topic}".encode()).hexdigest()[:8], 16) % 10000

    ensure_fonts(pub_v9)
    generate_whiteboard_texture(pub_v9, bg_hex=pal["boardBg"], seed=seed)
    generate_whiteboard_sfx(sfx_dir)

    sb = generate_fast_cut_storyboard(
        topic=topic,
        angle=angle,
        opening_layout=opening_layout,
        ending_layout=ending_layout,
        thumb_style=thumb_style,
        length_mode=length_mode,
        language=language,
    )
    open(os.path.join(work_dir, "storyboard.json"), "w", encoding="utf-8").write(json.dumps(sb, indent=2, ensure_ascii=False))

    queries = []
    q_idx = 1
    for b in sb["beats"]:
        if isinstance(b.get("photo_query"), dict) and b["photo_query"].get("query"):
            slot = f"sk{q_idx}"
            b["_asset_slot"] = slot
            queries.append({"slot": slot, "query": b["photo_query"]["query"], "caption": b["photo_query"].get("caption", "")})
            q_idx += 1
    # Generate 100% ON-TOPIC High-CTR Thumbnail Artwork (AI Whiteboard Art -> Rich AI SVG, ZERO random stock photos!)
    from engine.v9_studio.thumb_studio import generate_on_topic_thumbnail_art
    th = sb.get("thumbnail") or {}
    art_res = generate_on_topic_thumbnail_art(
        topic=sb.get("topic", topic),
        angle=sb.get("angle", angle),
        visual_brief=str(th.get("visual_brief") or ""),
        accent=pal["accent"],
        accent2=pal["accent2"],
        pub_v9_dir=pub_v9,
        episode_id=episode_id,
        seed=seed,
    )
    if art_res.get("hero_art_src"):
        th["hero_art_src"] = art_res["hero_art_src"]
    if art_res.get("hero_svg_elements"):
        th["hero_svg_elements"] = art_res["hero_svg_elements"]
    sb["thumbnail"] = th

    plan_path = os.path.join(src_v9, "v9_plan.json")
    if thumb_only:
        dummy_timings = [{"start": round(i * 3.0 + 0.18, 3), "end": round((i + 1) * 3.0, 3), "duration": 2.82} for i in range(len(sb["beats"]))]
        plan, _ = compile_v9_mural(sb, dummy_timings, {}, episode_id, pal["id"], language, 10.0, plan_path)
        print(f"[v9.1/thumb_only] READY: {episode_id} style={plan['thumbnail'].get('style')} art={bool(art_res.get('hero_art_src'))} svg={bool(art_res.get('hero_svg_elements'))}", flush=True)
        return plan

    assets_map = hunt_sketch_assets(queries, pub_v9) if queries else {}
    full_voice, timings = _synth_fast_beats(sb["beats"], os.path.join(work_dir, "voice"), language, slot_idx, voice_name)
    total_dur = round(probe_duration(full_voice) + 1.2, 3)

    plan, sfx_cues = compile_v9_mural(
        storyboard=sb,
        timings=timings,
        assets_map=assets_map,
        episode_id=episode_id,
        palette_id=pal["id"],
        language=language,
        total_duration=total_dur,
        out_plan_json=plan_path,
    )

    final_dur = master_whiteboard_audio(sfx_cues, full_voice, sfx_dir, os.path.join(pub_v9, "mix.wav"))
    plan["durationSeconds"] = round(final_dur, 3)
    plan["durationInFrames"] = int(round(final_dur * plan["fps"])) + 6
    open(plan_path, "w", encoding="utf-8").write(json.dumps(plan, indent=2, ensure_ascii=False))

    print(f"[v9/ready] {episode_id} topic='{plan['topic']}' thumb={plan['thumbnail'].get('style')} frames={plan['durationInFrames']}", flush=True)
    return plan


def emit_ai_batch_matrix(batch_mode: str, custom_topic: str = "") -> None:
    if batch_mode == "3_distinct_ai_videos":
        eps = brainstorm_3_viral_episodes(seed_hint=custom_topic)
        jobs = [
            {
                "episode_id": ep["episode_id"],
                "slot_idx": idx,
                "topic": ep["topic"],
                "angle": ep["angle"],
                "opening_layout": ep["opening_layout"],
                "ending_layout": ep["ending_layout"],
                "thumb_style": ep["thumb_style"],
                "palette_id": ep["palette_id"],
                "voice": ep["voice"],
            }
            for idx, ep in enumerate(eps)
        ]
    else:
        t = custom_topic.strip() if custom_topic.strip() and custom_topic.strip().lower() not in ("auto", "ai_dynamic") else brainstorm_3_viral_episodes()[0]["topic"]
        jobs = [
            {
                "episode_id": "v9_single",
                "slot_idx": 0,
                "topic": t,
                "angle": "Deep counter-intuitive analysis",
                "opening_layout": "sketch_to_color_hero",
                "ending_layout": "mural_zoom_finale",
                "thumb_style": "after_skool_hero",
                "palette_id": "classic_rsa",
                "voice": "Puck",
            }
        ]
    print(json.dumps(jobs, ensure_ascii=False))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--emit-matrix", default="")
    ap.add_argument("--episode-id", default="v9_ep1")
    ap.add_argument("--slot-idx", type=int, default=0)
    ap.add_argument("--topic", default="auto")
    ap.add_argument("--angle", default="")
    ap.add_argument("--opening-layout", default="sketch_to_color_hero")
    ap.add_argument("--ending-layout", default="mural_zoom_finale")
    ap.add_argument("--thumb-style", default="after_skool_hero")
    ap.add_argument("--palette-id", default="classic_rsa")
    ap.add_argument("--voice", default="Puck")
    ap.add_argument("--length", default="sample_60s", choices=["sample_60s", "full_8min"])
    ap.add_argument("--language", default="en", choices=["en", "si"])
    ap.add_argument("--thumb-only", action="store_true")
    ap.add_argument("--verify-sheet", nargs=2, metavar=("MP4", "JPG"))
    a = ap.parse_args()
    if a.emit_matrix:
        emit_ai_batch_matrix(a.emit_matrix, a.topic)
    elif a.verify_sheet:
        from engine.v9_studio.sketch_media import verify_contact_sheet
        verify_contact_sheet(a.verify_sheet[0], a.verify_sheet[1])
    else:
        build_v9_episode(
            episode_id=a.episode_id,
            topic=a.topic,
            angle=a.angle,
            opening_layout=a.opening_layout,
            ending_layout=a.ending_layout,
            thumb_style=a.thumb_style,
            palette_id=a.palette_id,
            voice_name=a.voice,
            slot_idx=a.slot_idx,
            length_mode=a.length,
            language=a.language,
            thumb_only=a.thumb_only,
        )
