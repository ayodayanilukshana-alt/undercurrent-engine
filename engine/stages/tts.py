"""Stage 5: Sentence-level dual-track TTS (Gemini AI Studio primary, edge-tts single-voice fallback)."""
import asyncio
import base64
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import time
import wave
import edge_tts
import requests

from stages.common import (
    StageContext,
    StageResult,
    artifact_exists,
    load_json_artifact,
    save_file_artifact,
    save_json_artifact,
    sha256_text,
)

MARKER_RE = re.compile(r"(\[beat\]|\[pause\])", re.IGNORECASE)
SILENCE_DURATIONS = {"[beat]": 0.4, "[pause]": 0.9}

GEMINI_VOICES = {"en": "Charon", "de": "Charon", "es": "Charon", "si": "Orus"}
GEMINI_LANG_CODES = {"en": "en-US", "de": "de-DE", "es": "es-ES", "si": "si-LK"}
EDGE_VOICES = {
    "en": ("en-US-AndrewMultilingualNeural", "+0%"),
    "de": ("de-DE-ConradNeural", "+0%"),
    "es": ("es-ES-AlvaroNeural", "+0%"),
    "si": ("si-LK-SameeraNeural", "+0%"),
}


def probe_duration(media_path: Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(media_path),
        ],
        text=True,
    ).strip()
    return float(out)


def write_silence_wav(path: Path, seconds: float, sample_rate: int = 48000) -> Path:
    n_frames = max(1, int(round(seconds * sample_rate)))
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(b"\x00\x00" * n_frames)
    return path


def _decode_raw_audio(raw_bytes: bytes, mime_type: str, out_raw: Path) -> Path:
    mime = (mime_type or "").lower()
    if "wav" in mime or raw_bytes[:4] == b"RIFF":
        tmp = out_raw.with_suffix(".in.wav")
        tmp.write_bytes(raw_bytes)
        return tmp
    if "mpeg" in mime or "mp3" in mime:
        tmp = out_raw.with_suffix(".in.mp3")
        tmp.write_bytes(raw_bytes)
        return tmp
    rate = 24000
    m = re.search(r"rate=(\d+)", mime)
    if m:
        rate = int(m.group(1))
    tmp = out_raw.with_suffix(".in.wav")
    with wave.open(str(tmp), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(rate)
        wf.writeframes(raw_bytes)
    return tmp


def _normalize_wav(src_path: Path, dst_wav: Path) -> None:
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(src_path), "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", str(dst_wav)],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def _concat_wavs(wavs: list[Path], out_wav: Path) -> None:
    if len(wavs) == 1:
        shutil.copyfile(wavs[0], out_wav)
        return
    concat_txt = out_wav.with_name(f"{out_wav.stem}_concat.txt")
    concat_txt.write_text("\n".join(f"file '{p.resolve().as_posix()}'" for p in wavs), encoding="utf-8")
    try:
        subprocess.run(
            ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "1", str(out_wav)],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    finally:
        concat_txt.unlink(missing_ok=True)


def call_gemini_tts(text: str, lang: str, voice: str, out_wav: Path) -> tuple[bool, str]:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        return False, ""
    env_model = os.getenv("GEMINI_TTS_MODEL", "").strip()
    candidates = [m for m in [env_model, "gemini-3.8-flash-tts", "gemini-2.5-flash-preview-tts", "gemini-3.1-flash-tts-preview"] if m]
    lang_code = GEMINI_LANG_CODES.get(lang, "en-US")
    clean = text.strip()
    if clean and clean[-1] not in ".?!":
        clean += "."

    for model in candidates:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
        payload = {
            "contents": [{"role": "user", "parts": [{"text": clean}]}],
            "generationConfig": {
                "temperature": 0.4,
                "responseModalities": ["AUDIO"],
                "speechConfig": {"languageCode": lang_code, "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}},
            },
        }
        for retry in range(2):
            try:
                r = requests.post(url, json=payload, timeout=90)
                if r.status_code in (429, 503):
                    time.sleep(4.0 * (retry + 1))
                    continue
                if r.status_code != 200:
                    break
                parts = (((r.json().get("candidates") or [{}])[0].get("content") or {}).get("parts") or [])
                ap = next((p.get("inlineData") for p in parts if isinstance(p, dict) and p.get("inlineData")), None)
                if not ap or not ap.get("data"):
                    break
                raw_bytes = base64.b64decode(ap["data"])
                if len(raw_bytes) < 500:
                    break
                decoded = _decode_raw_audio(raw_bytes, ap.get("mimeType", ""), out_wav)
                _normalize_wav(decoded, out_wav)
                decoded.unlink(missing_ok=True)
                return True, f"{model}:{voice}"
            except Exception:
                time.sleep(1.5)
    return False, ""


async def _edge_tts_synth(text: str, voice: str, rate: str, out_mp3: Path) -> None:
    comm = edge_tts.Communicate(text, voice=voice, rate=rate)
    with out_mp3.open("wb") as fp:
        async for chunk in comm.stream():
            if chunk["type"] == "audio":
                fp.write(chunk["data"])


def call_edge_tts(text: str, lang: str, out_wav: Path) -> str:
    ev, erate = EDGE_VOICES.get(lang, EDGE_VOICES["en"])
    mp3_path = out_wav.with_suffix(".mp3")
    asyncio.run(_edge_tts_synth(text, ev, erate, mp3_path))
    _normalize_wav(mp3_path, out_wav)
    mp3_path.unlink(missing_ok=True)
    return f"{ev}({erate})"


def split_sentence_segments(text: str) -> list[tuple[str, str | float]]:
    """Split text into ('speech', str) and ('silence', seconds) segments for [beat]/[pause]."""
    out: list[tuple[str, str | float]] = []
    for part in MARKER_RE.split(text or ""):
        low = part.strip().lower()
        if not low:
            continue
        if low in SILENCE_DURATIONS:
            out.append(("silence", SILENCE_DURATIONS[low]))
        else:
            out.append(("speech", part.strip()))
    return out


def _format_srt_ts(sec: float) -> str:
    ms = max(0, int(round(sec * 1000)))
    h, rem = divmod(ms, 3_600_000)
    m, rem = divmod(rem, 60_000)
    s, milli = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{milli:03d}"


def build_srt(timed_sentences: list[dict]) -> str:
    blocks = []
    for idx, s in enumerate(timed_sentences, start=1):
        blocks.append(f"{idx}\n{_format_srt_ts(s['start_s'])} --> {_format_srt_ts(s['end_s'])}\n{s['display_text']}\n")
    return "\n".join(blocks)


def _synth_all_sentences(sentences: list[dict], lang: str, tts_dir: Path, engine_choice: str) -> tuple[list[Path], list[float], str, str]:
    tts_dir.mkdir(parents=True, exist_ok=True)
    beat_wav = write_silence_wav(tts_dir / "_beat.wav", 0.4)
    pause_wav = write_silence_wav(tts_dir / "_pause.wav", 0.9)
    gap_wav = write_silence_wav(tts_dir / "_gap.wav", 0.12)

    gemini_voice = GEMINI_VOICES.get(lang, "Charon")
    gemini_delay = float(os.getenv("GEMINI_TTS_DELAY_S", "0.6"))
    sent_wavs: list[Path] = []
    sent_durs: list[float] = []
    voice_tag = ""

    for i, s in enumerate(sentences):
        segs = split_sentence_segments(str(s.get("text") or ""))
        if not segs:
            segs = [("silence", 0.4)]
        parts_wavs: list[Path] = []
        for j, (kind, val) in enumerate(segs):
            if kind == "silence":
                parts_wavs.append(beat_wav if float(val) <= 0.5 else pause_wav)
            else:
                clip = tts_dir / f"s_{i:04d}_{j:02d}.wav"
                if engine_choice == "gemini":
                    if i > 0 or j > 0:
                        time.sleep(gemini_delay)
                    ok, tag = call_gemini_tts(str(val), lang, gemini_voice, clip)
                    if not ok:
                        raise RuntimeError("gemini_tts_unavailable")
                    voice_tag = tag
                else:
                    voice_tag = call_edge_tts(str(val), lang, clip)
                parts_wavs.append(clip)
        if segs[-1][0] != "silence":
            parts_wavs.append(gap_wav)

        sent_wav = tts_dir / f"sent_{i:04d}.wav"
        _concat_wavs(parts_wavs, sent_wav)
        sent_wavs.append(sent_wav)
        sent_durs.append(round(probe_duration(sent_wav), 3))

    return sent_wavs, sent_durs, ("gemini-tts" if engine_choice == "gemini" else "edge-tts"), voice_tag


def run(job: dict, ctx: StageContext) -> StageResult:
    script = load_json_artifact(ctx, "script.json")
    script_hash = sha256_text(json.dumps(script.get("sentences", []), sort_keys=True, ensure_ascii=False))
    if job.get("srt_key") and artifact_exists(ctx, "script_timed.json") and artifact_exists(ctx, "narration.wav"):
        try:
            existing = load_json_artifact(ctx, "script_timed.json")
            if isinstance(existing, dict) and existing.get("script_hash") == script_hash:
                return StageResult(
                    next_state="scenes",
                    keys={},
                    meta={"skipped": True, "duration_s": existing.get("total_duration_s", 0)},
                )
        except Exception:
            pass

    lang = (str(script.get("language") or ctx.channel.get("language") or "en")).split("-")[0]
    sentences = list(script["sentences"])
    tts_dir = ctx.work_dir / "tts"

    prefer_edge = os.getenv("TTS_ENGINE", "").strip().lower() == "edge" or not os.getenv("GEMINI_API_KEY", "").strip()
    if not prefer_edge:
        try:
            sent_wavs, sent_durs, engine_used, voice_tag = _synth_all_sentences(sentences, lang, tts_dir, "gemini")
        except RuntimeError:
            shutil.rmtree(tts_dir, ignore_errors=True)
            sent_wavs, sent_durs, engine_used, voice_tag = _synth_all_sentences(sentences, lang, tts_dir, "edge")
    else:
        sent_wavs, sent_durs, engine_used, voice_tag = _synth_all_sentences(sentences, lang, tts_dir, "edge")

    narration_wav = ctx.work_dir / "narration.wav"
    _concat_wavs(sent_wavs, narration_wav)
    total_dur = round(probe_duration(narration_wav), 3)

    timed_sentences = []
    cursor = 0.0
    for s, dur in zip(sentences, sent_durs):
        start_s = round(cursor, 3)
        end_s = round(cursor + dur, 3)
        display_text = re.sub(r"\s+", " ", MARKER_RE.sub("", str(s.get("text") or ""))).strip()
        timed_sentences.append({**s, "display_text": display_text, "start_s": start_s, "end_s": end_s, "duration_s": dur})
        cursor = end_s

    srt_text = build_srt(timed_sentences)
    srt_path = ctx.work_dir / "captions.srt"
    srt_path.write_text(srt_text, encoding="utf-8")

    timed_doc = {
        "title": script.get("title", ""),
        "language": lang,
        "tts_engine": engine_used,
        "voice": voice_tag,
        "total_duration_s": total_dur,
        "script_hash": script_hash,
        "sentences": timed_sentences,
    }

    save_file_artifact(ctx, job["id"], "narration_wav", "narration.wav", narration_wav)
    srt_key = save_file_artifact(ctx, job["id"], "captions_srt", "captions.srt", srt_path)
    save_json_artifact(ctx, job["id"], "script_timed", "script_timed.json", timed_doc)

    return StageResult(
        next_state="scenes",
        keys={"srt_key": srt_key},
        meta={"tts_engine": engine_used, "voice": voice_tag, "duration_s": total_dur},
    )
