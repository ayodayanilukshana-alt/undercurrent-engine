#!/usr/bin/env python3
"""UNDERCURRENT V8 — Flagship Whiteboard / Sketch Animation End-to-End Runner."""
from __future__ import annotations
import argparse, asyncio, base64, hashlib, json, os, shutil, subprocess, sys, urllib.request, wave

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from engine.v8_whiteboard.director import THEMES, compile_whiteboard_mural, plan_whiteboard_story
from engine.v8_whiteboard.sketch_media import (
    SR, ensure_fonts, generate_whiteboard_sfx, generate_whiteboard_texture,
    hunt_sketch_assets, master_whiteboard_audio, probe_duration, trim_voice, verify_contact_sheet,
)

PIPER_URL = "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_US/ryan/high/en_US-ryan-high.onnx"
PIPER_CFG = "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_US/ryan/high/en_US-ryan-high.onnx.json"


def _tts_gemini(text: str, out_wav: str, lang: str) -> bool:
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        return False
    hint = (
        "Speak warmly, clearly, and engagingly in Sinhala like an educational explainer host"
        if lang == "si"
        else "Speak warmly, clearly, and conversationally like an RSA Animate or TED-Ed whiteboard explainer narrator"
    )
    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-tts:generateContent?key={key}"
        payload = json.dumps({
            "contents": [{"parts": [{"text": f"{hint}: {text}"}]}],
            "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": "Puck"}}}},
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


def _tts_edge(text: str, out_wav: str, lang: str) -> bool:
    try:
        import edge_tts
    except Exception:
        return False
    voices = ["si-LK-SameeraNeural", "si-LK-ThiliniNeural"] if lang == "si" else ["en-US-AndrewMultilingualNeural", "en-GB-RyanNeural", "en-US-ChristopherNeural"]
    mp3 = out_wav + ".mp3"
    for v in voices:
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


def _synth_beats_tts(beats: list[dict], work_dir: str, lang: str) -> tuple[str, list[dict]]:
    os.makedirs(work_dir, exist_ok=True)
    gem_bad = edge_bad = False
    used = "unknown"

    lead = os.path.join(work_dir, "lead.wav")
    gap = os.path.join(work_dir, "gap.wav")
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=mono", "-t", "0.22", lead], check=True, timeout=30)
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=mono", "-t", "0.18", gap], check=True, timeout=30)

    parts = [lead]
    timings = []
    cursor = 0.22

    for i, b in enumerate(beats):
        txt = str(b.get("narration") or "").strip()
        raw = os.path.join(work_dir, f"b{i:02d}_raw.wav")
        cln = os.path.join(work_dir, f"b{i:02d}.wav")
        ok = False
        if not gem_bad:
            ok = _tts_gemini(txt, raw, lang)
            if ok:
                used = "gemini"
            else:
                gem_bad = True
        if not ok and not edge_bad:
            ok = _tts_edge(txt, raw, lang)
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

        dur = trim_voice(raw, cln, tempo=1.04)
        timings.append({"start": round(cursor, 3), "end": round(cursor + dur, 3), "duration": round(dur, 3)})
        parts.append(cln)
        cursor += dur
        if i < len(beats) - 1:
            parts.append(gap)
            cursor += 0.18

    lst = os.path.join(work_dir, "list.txt")
    open(lst, "w", encoding="utf-8").write("".join(f"file '{os.path.abspath(p)}'\n" for p in parts))
    full = os.path.join(work_dir, "voice_full.wav")
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c:a", "pcm_s16le", "-ar", str(SR), "-ac", "1", full], check=True, timeout=90)
    print(f"[v8/tts] engine={used} beats={len(beats)} total_voice={probe_duration(full):.2f}s", flush=True)
    return full, timings


def build_whiteboard(topic: str, theme_id: str, language: str, beats: int) -> dict:
    remotion_dir = os.path.join(REPO_ROOT, "remotion")
    pub_v8 = os.path.join(remotion_dir, "public", "v8")
    src_v8 = os.path.join(remotion_dir, "src", "v8_whiteboard")
    work_dir = os.path.join(REPO_ROOT, "out", "v8_whiteboard_work")
    sfx_dir = os.path.join(work_dir, "sfx")

    os.makedirs(pub_v8, exist_ok=True)
    os.makedirs(src_v8, exist_ok=True)
    os.makedirs(work_dir, exist_ok=True)

    theme = THEMES.get(theme_id, THEMES["classic_rsa"])
    seed = int(hashlib.md5(f"{topic}:{theme_id}".encode()).hexdigest()[:8], 16) % 10000

    ensure_fonts(pub_v8)
    generate_whiteboard_texture(pub_v8, bg_hex=theme["boardBg"], seed=seed)
    generate_whiteboard_sfx(sfx_dir)

    sb = plan_whiteboard_story(topic=topic, language=language, beat_count=beats)
    open(os.path.join(work_dir, "storyboard.json"), "w", encoding="utf-8").write(json.dumps(sb, indent=2, ensure_ascii=False))

    # Collect Pexels ink-sketch queries
    queries = []
    q_idx = 1
    for b in sb["beats"]:
        if isinstance(b.get("photo_query"), dict) and b["photo_query"].get("query"):
            slot = f"sk{q_idx}"
            b["_asset_slot"] = slot
            queries.append({"slot": slot, "query": b["photo_query"]["query"], "caption": b["photo_query"].get("caption", "")})
            q_idx += 1

    assets_map = hunt_sketch_assets(queries, pub_v8) if queries else {}
    full_voice, timings = _synth_beats_tts(sb["beats"], os.path.join(work_dir, "voice"), language)
    total_dur = round(probe_duration(full_voice) + 1.4, 3)

    plan_path = os.path.join(src_v8, "v8_plan.json")
    plan, sfx_cues = compile_whiteboard_mural(
        storyboard=sb,
        timings=timings,
        assets_map=assets_map,
        theme_id=theme_id,
        channel_name="Whiteboard Studio",
        language=language,
        total_duration=total_dur,
        out_plan_json=plan_path,
    )

    final_dur = master_whiteboard_audio(sfx_cues, full_voice, sfx_dir, os.path.join(pub_v8, "mix.wav"))
    plan["durationSeconds"] = round(final_dur, 3)
    plan["durationInFrames"] = int(round(final_dur * plan["fps"])) + 6
    open(plan_path, "w", encoding="utf-8").write(json.dumps(plan, indent=2, ensure_ascii=False))

    print(f"[v8/ready] topic='{plan['topic']}' theme={theme_id} beats={len(plan['beats'])} frames={plan['durationInFrames']}", flush=True)
    return plan


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--topic", default="Why Your Brain Falls for the Compounding Illusion (The 1% Rule)")
    ap.add_argument("--theme", default="classic_rsa", choices=list(THEMES.keys()))
    ap.add_argument("--language", default="en", choices=["en", "si"])
    ap.add_argument("--beats", type=int, default=10)
    ap.add_argument("--verify-sheet", nargs=2, metavar=("MP4", "JPG"))
    a = ap.parse_args()
    if a.verify_sheet:
        verify_contact_sheet(a.verify_sheet[0], a.verify_sheet[1])
    else:
        build_whiteboard(a.topic, a.theme, a.language, a.beats)
