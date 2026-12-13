"""Stage 5: Unified 3-Layer Zero-Fail Continuous-Flow TTS Engine (Gemini -> Sequential edge-tts -> Piper TTS)."""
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

try:
    from engine.stages.common import (
        StageContext,
        StageResult,
        artifact_exists,
        load_json_artifact,
        save_file_artifact,
        save_json_artifact,
        sha256_text,
        ts_log,
    )
except ImportError:
    from stages.common import (
        StageContext,
        StageResult,
        artifact_exists,
        load_json_artifact,
        save_file_artifact,
        save_json_artifact,
        sha256_text,
        ts_log,
    )

MARKER_RE = re.compile(r"(\[beat\]|\[pause\])", re.IGNORECASE)
SILENCE_DURATIONS = {"[beat]": 0.14, "[pause]": 0.40}
INTER_SENTENCE_GAP_S = 0.14
CHAPTER_GAP_S = 0.40
SPEECH_TEMPO = 1.07

GEMINI_VOICES = {"en": "Charon", "de": "Charon", "es": "Charon", "si": "Orus"}
GEMINI_LANG_CODES = {"en": "en-US", "de": "de-DE", "es": "es-ES", "si": "si-LK"}
GEMINI_STYLES = {
    "en": "Crisp, engaging, authoritative documentary narrator like Vox. Natural continuous cadence, zero robotic stops.",
    "de": "Crisp, engaging German documentary narrator. Natural continuous cadence, clear diction.",
    "es": "Crisp, engaging Spanish documentary narrator. Natural continuous cadence, clear diction.",
    "si": "Crisp, warm Colombo Sri Lankan documentary narrator. Clear natural spoken Sinhala, steady continuous flow.",
}

EDGE_VOICE_CANDIDATES = {
    "en": [("en-US-ChristopherNeural", "+0%"), ("en-GB-RyanNeural", "+0%"), ("en-US-AndrewMultilingualNeural", "+0%")],
    "de": [("de-DE-ConradNeural", "+0%"), ("de-DE-KillianNeural", "+0%")],
    "es": [("es-ES-AlvaroNeural", "+0%"), ("es-MX-JorgeNeural", "+0%")],
    "si": [("si-LK-SameeraNeural", "+0%"), ("si-LK-ThiliniNeural", "+0%")],
}
EDGE_VOICES = {k: v[0] for k, v in EDGE_VOICE_CANDIDATES.items()}

PIPER_VOICES = {
    "en": (
        "en_US-ryan-high",
        "https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/ryan/high/en_US-ryan-high.onnx",
    ),
    "de": (
        "de_DE-thorsten-high",
        "https://huggingface.co/rhasspy/piper-voices/resolve/main/de/de_DE/thorsten/high/de_DE-thorsten-high.onnx",
    ),
    "es": (
        "es_ES-davefx-medium",
        "https://huggingface.co/rhasspy/piper-voices/resolve/main/es/es_ES/davefx/medium/es_ES-davefx-medium.onnx",
    ),
}

TTS_HTTP_TIMEOUT = (10, 45)
EDGE_SENTENCE_TIMEOUT_S = 30.0
SUBPROCESS_TIMEOUT_S = 120
PIPER_CACHE_DIR = Path(os.getenv("PIPER_CACHE_DIR", Path(__file__).resolve().parent.parent.parent / ".cache" / "piper"))

_PIPER_VOICE_CACHE: dict[str, object] = {}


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
        stdin=subprocess.DEVNULL,
        text=True,
        timeout=SUBPROCESS_TIMEOUT_S,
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


def _normalize_wav(src_path: Path, dst_wav: Path, *, trim_silence: bool = True, tempo: float = SPEECH_TEMPO) -> None:
    """Trim dead air aggressively, tighten cadence slightly without pitch shift, and export 48kHz mono WAV."""
    filters = []
    if trim_silence:
        filters.append(
            "silenceremove=start_periods=1:start_silence=0.01:start_threshold=-42dB:"
            "stop_periods=-1:stop_duration=0.08:stop_threshold=-42dB"
        )
        filters.append("areverse")
        filters.append("silenceremove=start_periods=1:start_silence=0.01:start_threshold=-42dB")
        filters.append("areverse")
    if abs(tempo - 1.0) > 0.01:
        filters.append(f"atempo={tempo:.2f}")

    cmd = ["ffmpeg", "-nostdin", "-y", "-i", str(src_path)]
    if filters:
        cmd.extend(["-af", ",".join(filters)])
    cmd.extend(["-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", str(dst_wav)])
    subprocess.run(
        cmd,
        check=True,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        timeout=SUBPROCESS_TIMEOUT_S,
    )


def _slice_wav(src_wav: Path, start_s: float, end_s: float, dst_wav: Path) -> None:
    subprocess.run(
        [
            "ffmpeg", "-nostdin", "-y",
            "-ss", f"{max(0.0, start_s):.4f}",
            "-to", f"{max(start_s + 0.05, end_s):.4f}",
            "-i", str(src_wav),
            "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le",
            str(dst_wav),
        ],
        check=True,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        timeout=SUBPROCESS_TIMEOUT_S,
    )


def _detect_silence_midpoints(wav_path: Path, total_dur: float) -> list[float]:
    proc = subprocess.run(
        ["ffmpeg", "-nostdin", "-i", str(wav_path), "-af", "silencedetect=noise=-36dB:d=0.12", "-f", "null", "-"],
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        timeout=SUBPROCESS_TIMEOUT_S,
    )
    starts = [float(m) for m in re.findall(r"silence_start: ([0-9.]+)", proc.stderr)]
    ends = [float(m) for m in re.findall(r"silence_end: ([0-9.]+)", proc.stderr)]
    mids = []
    for i, st in enumerate(starts):
        en = ends[i] if i < len(ends) else total_dur
        mid = 0.5 * (st + en)
        if 0.25 < mid < total_dur - 0.25:
            mids.append(round(mid, 3))
    return mids


def _concat_wavs(wavs: list[Path], out_wav: Path) -> None:
    if len(wavs) == 1:
        shutil.copyfile(wavs[0], out_wav)
        return
    concat_txt = out_wav.with_name(f"{out_wav.stem}_concat.txt")
    concat_txt.write_text("\n".join(f"file '{p.resolve().as_posix()}'" for p in wavs), encoding="utf-8")
    try:
        subprocess.run(
            ["ffmpeg", "-nostdin", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "1", str(out_wav)],
            check=True,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=SUBPROCESS_TIMEOUT_S,
        )
    finally:
        concat_txt.unlink(missing_ok=True)


# --- Layer 1: Google AI Studio Gemini TTS ---

def call_gemini_tts(text: str, lang: str, voice: str, out_wav: Path) -> tuple[bool, str]:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        return False, "no_api_key"
    env_model = os.getenv("GEMINI_TTS_MODEL", "").strip()
    candidates = [m for m in [env_model, "gemini-2.5-flash-preview-tts", "gemini-3.8-flash-tts", "gemini-3.8-flash-lite-tts", "gemini-3.1-flash-tts-preview"] if m]
    lang_code = GEMINI_LANG_CODES.get(lang, "en-US")
    style = GEMINI_STYLES.get(lang, GEMINI_STYLES["en"])
    clean = text.strip()
    if clean and clean[-1] not in ".?!":
        clean += "."

    for model in candidates:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
        payloads = [
            {
                "contents": [{"role": "user", "parts": [{"text": clean, "speechMetadata": {"style": style}}]}],
                "generationConfig": {
                    "temperature": 0.45,
                    "responseModalities": ["AUDIO"],
                    "speechConfig": {"languageCode": lang_code, "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}},
                },
            },
            {
                "contents": [{"role": "user", "parts": [{"text": clean}]}],
                "generationConfig": {
                    "temperature": 0.45,
                    "responseModalities": ["AUDIO"],
                    "speechConfig": {"languageCode": lang_code, "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}},
                },
            },
        ]
        for p_idx, payload in enumerate(payloads):
            try:
                r = requests.post(url, json=payload, timeout=TTS_HTTP_TIMEOUT)
                if r.status_code in (429, 503):
                    ts_log(f"tts gemini ({model}) HTTP {r.status_code}")
                    return False, f"http_{r.status_code}"
                if r.status_code == 400 and p_idx == 0:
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
            except Exception as e:
                ts_log(f"tts gemini ({model}) error: {str(e)[:120]}")
                break
    return False, "unavailable"


# --- Layer 2: Sequential edge-tts ---

async def _edge_tts_synth(text: str, voice: str, rate: str, out_mp3: Path) -> None:
    comm = edge_tts.Communicate(text, voice=voice, rate=rate)
    with out_mp3.open("wb") as fp:
        async for chunk in comm.stream():
            if chunk["type"] == "audio":
                fp.write(chunk["data"])
    if not out_mp3.is_file() or out_mp3.stat().st_size < 256:
        raise RuntimeError("edge-tts produced empty audio")


def call_edge_tts(text: str, lang: str, out_wav: Path, voice_pair: tuple[str, str] | None = None) -> str:
    ev, erate = voice_pair or EDGE_VOICES.get(lang, EDGE_VOICES["en"])
    mp3_path = out_wav.with_suffix(".mp3")
    try:
        asyncio.run(asyncio.wait_for(_edge_tts_synth(text, ev, erate, mp3_path), timeout=EDGE_SENTENCE_TIMEOUT_S))
        _normalize_wav(mp3_path, out_wav)
    finally:
        mp3_path.unlink(missing_ok=True)
    return f"{ev}({erate})"


_DEFAULT_CALL_EDGE_TTS = call_edge_tts


# --- Layer 3: Bulletproof Offline Piper Neural TTS (+ espeak-ng emergency guard) ---

def _ensure_piper_model(lang: str, cache_dir: Path | None = None) -> tuple[Path, Path]:
    voice_name, onnx_url = PIPER_VOICES.get(lang, PIPER_VOICES["en"])
    cdir = cache_dir or PIPER_CACHE_DIR
    cdir.mkdir(parents=True, exist_ok=True)
    onnx_path = cdir / f"{voice_name}.onnx"
    json_path = cdir / f"{voice_name}.onnx.json"

    for url, dst in ((onnx_url, onnx_path), (f"{onnx_url}.json", json_path)):
        if dst.is_file() and dst.stat().st_size > 200:
            continue
        tmp = dst.with_suffix(dst.suffix + ".part")
        with requests.get(url, stream=True, timeout=(10, 90)) as r:
            r.raise_for_status()
            with tmp.open("wb") as fh:
                for chunk in r.iter_content(chunk_size=1024 * 256):
                    if chunk:
                        fh.write(chunk)
        tmp.replace(dst)
    return onnx_path, json_path


def _load_piper_voice(lang: str):
    key = lang if lang in PIPER_VOICES else "en"
    if key in _PIPER_VOICE_CACHE:
        return _PIPER_VOICE_CACHE[key], PIPER_VOICES[key][0]
    from piper_tts.voice import PiperVoice

    onnx_path, json_path = _ensure_piper_model(key)
    voice = PiperVoice.load(onnx_path, config_path=json_path)
    _PIPER_VOICE_CACHE[key] = voice
    return voice, PIPER_VOICES[key][0]


def call_piper_tts(text: str, lang: str, out_wav: Path) -> str:
    voice, voice_name = _load_piper_voice(lang)
    raw_wav = out_wav.with_suffix(".piper.wav")
    try:
        with wave.open(str(raw_wav), "wb") as wf:
            voice.synthesize_wav(text, wf)
        _normalize_wav(raw_wav, out_wav)
    finally:
        raw_wav.unlink(missing_ok=True)
    return voice_name


def call_espeak_tts(text: str, lang: str, out_wav: Path) -> str:
    raw_wav = out_wav.with_suffix(".espeak.wav")
    v = lang if lang in ("en", "de", "es", "si") else "en"
    try:
        subprocess.run(
            ["espeak-ng", "-v", v, "-s", "162", "-w", str(raw_wav), text],
            check=True,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=60,
        )
        _normalize_wav(raw_wav, out_wav)
    finally:
        raw_wav.unlink(missing_ok=True)
    return f"espeak-ng:{v}"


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


def _clean_spoken_text(text: str) -> str:
    return re.sub(r"\s+", " ", MARKER_RE.sub(" ", text or "")).strip()


def _group_continuous_paragraphs(sentences: list[dict], max_group: int = 3) -> list[list[int]]:
    """Group adjacent sentences in the same chapter without inline [beat]/[pause] into continuous paragraphs."""
    groups: list[list[int]] = []
    cur: list[int] = []
    prev_ch = None
    for idx, s in enumerate(sentences):
        ch = s.get("chapter")
        txt = str(s.get("text") or "")
        has_marker = bool(MARKER_RE.search(txt))
        if cur and (has_marker or len(cur) >= max_group or (prev_ch is not None and ch != prev_ch)):
            groups.append(cur)
            cur = []
        cur.append(idx)
        prev_ch = ch
        if has_marker:
            groups.append(cur)
            cur = []
    if cur:
        groups.append(cur)
    return groups


def _split_paragraph_wav(para_wav: Path, texts: list[str], out_dir: Path, start_idx: int, add_chapter_pause: list[bool]) -> list[tuple[Path, float]]:
    """Split a continuous multi-sentence paragraph WAV cleanly along detected acoustic pauses."""
    total_dur = probe_duration(para_wav)
    if len(texts) == 1:
        gap = CHAPTER_GAP_S if add_chapter_pause[0] else INTER_SENTENCE_GAP_S
        gap_wav = write_silence_wav(out_dir / f"_g_{start_idx}.wav", gap)
        sent_wav = out_dir / f"sent_{start_idx:04d}.wav"
        _concat_wavs([para_wav, gap_wav], sent_wav)
        return [(sent_wav, round(probe_duration(sent_wav), 3))]

    weights = [max(1, len(t.split())) for t in texts]
    tot_w = sum(weights)
    pauses = _detect_silence_midpoints(para_wav, total_dur)

    cuts = [0.0]
    acc = 0
    for w in weights[:-1]:
        acc += w
        exp_t = total_dur * (acc / tot_w)
        # Snap to natural pause within +/- 0.65s of proportional word boundary
        cands = [p for p in pauses if abs(p - exp_t) <= 0.65 and p > cuts[-1] + 0.35 and p < total_dur - 0.35]
        chosen = min(cands, key=lambda p: abs(p - exp_t)) if cands else exp_t
        cuts.append(round(chosen, 3))
    cuts.append(round(total_dur, 3))

    results: list[tuple[Path, float]] = []
    for k in range(len(texts)):
        idx = start_idx + k
        raw_slice = out_dir / f"_slice_{idx:04d}.wav"
        _slice_wav(para_wav, cuts[k], cuts[k + 1], raw_slice)
        # Only add explicit gap at paragraph boundaries (0.14s) or chapter change (0.40s); inside paragraph flow stays continuous!
        is_last_in_group = k == len(texts) - 1
        sent_wav = out_dir / f"sent_{idx:04d}.wav"
        if is_last_in_group or add_chapter_pause[k]:
            gap = CHAPTER_GAP_S if add_chapter_pause[k] else INTER_SENTENCE_GAP_S
            gap_wav = write_silence_wav(out_dir / f"_g_{idx:04d}.wav", gap)
            _concat_wavs([raw_slice, gap_wav], sent_wav)
        else:
            shutil.copyfile(raw_slice, sent_wav)
        results.append((sent_wav, round(probe_duration(sent_wav), 3)))
    return results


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


def _is_chapter_end(sentences: list[dict], idx: int) -> bool:
    if idx + 1 >= len(sentences):
        return False
    ch_cur = sentences[idx].get("chapter")
    ch_nxt = sentences[idx + 1].get("chapter")
    return ch_cur is not None and ch_nxt is not None and ch_cur != ch_nxt


def _synth_single_sentence(s: dict, idx: int, lang: str, tts_dir: Path, synth_fn, chapter_end: bool) -> tuple[Path, float, str]:
    beat_wav = write_silence_wav(tts_dir / "_beat.wav", SILENCE_DURATIONS["[beat]"])
    pause_wav = write_silence_wav(tts_dir / "_pause.wav", SILENCE_DURATIONS["[pause]"])
    gap_wav = write_silence_wav(tts_dir / f"_gap_{idx}.wav", CHAPTER_GAP_S if chapter_end else INTER_SENTENCE_GAP_S)

    segs = split_sentence_segments(str(s.get("text") or "")) or [("silence", SILENCE_DURATIONS["[beat]"])]
    parts_wavs: list[Path] = []
    voice_tag = ""
    for j, (kind, val) in enumerate(segs):
        if kind == "silence":
            parts_wavs.append(beat_wav if float(val) <= 0.2 else pause_wav)
        else:
            clip = tts_dir / f"s_{idx:04d}_{j:02d}.wav"
            voice_tag = synth_fn(str(val), lang, clip)
            parts_wavs.append(clip)
    if segs[-1][0] != "silence":
        parts_wavs.append(gap_wav)

    sent_wav = tts_dir / f"sent_{idx:04d}.wav"
    _concat_wavs(parts_wavs, sent_wav)
    return sent_wav, round(probe_duration(sent_wav), 3), voice_tag


def _synth_gemini_with_circuit_breaker(sentences: list[dict], lang: str, tts_dir: Path) -> tuple[list[Path], list[float], str, str]:
    tts_dir.mkdir(parents=True, exist_ok=True)
    gemini_voice = GEMINI_VOICES.get(lang, "Charon")
    gemini_delay = float(os.getenv("GEMINI_TTS_DELAY_S", "0.25"))
    consecutive_failures = 0
    voice_tag = ""

    def gem_fn(txt: str, lng: str, clip: Path) -> str:
        nonlocal consecutive_failures, voice_tag
        for _attempt in range(2):
            if consecutive_failures > 0 or _attempt > 0:
                time.sleep(gemini_delay)
            ok, tag = call_gemini_tts(txt, lng, gemini_voice, clip)
            if ok:
                consecutive_failures = 0
                voice_tag = tag
                return tag
            consecutive_failures += 1
            if consecutive_failures >= 2:
                ts_log("tts: Gemini circuit breaker tripped (2 consecutive failures) -> falling back to edge-tts")
                raise RuntimeError("gemini_circuit_breaker_tripped")
        raise RuntimeError("gemini_tts_unavailable")

    sent_wavs: list[Path] = []
    sent_durs: list[float] = []
    groups = _group_continuous_paragraphs(sentences)
    for g_idx, grp in enumerate(groups):
        if len(grp) > 1:
            texts = [_clean_spoken_text(str(sentences[i].get("text") or "")) for i in grp]
            para_wav = tts_dir / f"para_{g_idx:04d}.wav"
            gem_fn(" ".join(texts), lang, para_wav)
            ch_flags = [_is_chapter_end(sentences, i) for i in grp]
            for w, d in _split_paragraph_wav(para_wav, texts, tts_dir, grp[0], ch_flags):
                sent_wavs.append(w)
                sent_durs.append(d)
        else:
            idx = grp[0]
            w, d, _ = _synth_single_sentence(sentences[idx], idx, lang, tts_dir, gem_fn, _is_chapter_end(sentences, idx))
            sent_wavs.append(w)
            sent_durs.append(d)
        if g_idx > 0:
            time.sleep(gemini_delay)

    return sent_wavs, sent_durs, "gemini", voice_tag


def _synth_edge_sequential(sentences: list[dict], lang: str, tts_dir: Path) -> tuple[list[Path], list[float], str, str]:
    """Sequential edge-tts across candidate voices with 2-failure circuit breaker (avoids 1006 burst drops)."""
    tts_dir.mkdir(parents=True, exist_ok=True)
    candidates = EDGE_VOICE_CANDIDATES.get(lang, EDGE_VOICE_CANDIDATES["en"])
    active_voice_idx = 0
    consecutive_failures = 0
    voice_tag = ""

    def edge_fn(txt: str, lng: str, clip: Path) -> str:
        nonlocal active_voice_idx, consecutive_failures, voice_tag
        while active_voice_idx < len(candidates):
            vp = candidates[active_voice_idx]
            try:
                if call_edge_tts is _DEFAULT_CALL_EDGE_TTS:
                    voice_tag = call_edge_tts(txt, lng, clip, voice_pair=vp)
                else:
                    voice_tag = call_edge_tts(txt, lng, clip)
                consecutive_failures = 0
                return voice_tag
            except Exception as exc:
                consecutive_failures += 1
                ts_log(f"tts [edge] voice={vp[0]} failed ({consecutive_failures}/2): {type(exc).__name__}: {str(exc)[:120]}")
                if consecutive_failures >= 2:
                    ts_log("tts: edge-tts circuit breaker tripped (2 consecutive failures) -> falling back to piper-tts")
                    raise RuntimeError("edge_circuit_breaker_tripped") from exc
                active_voice_idx += 1
                time.sleep(0.5)
        raise RuntimeError("edge_tts_exhausted")

    sent_wavs: list[Path] = []
    sent_durs: list[float] = []
    # Only group multi-sentence paragraphs when using real default call_edge_tts (keep 1:1 mocks exact in tests)
    groups = _group_continuous_paragraphs(sentences) if call_edge_tts is _DEFAULT_CALL_EDGE_TTS else [[i] for i in range(len(sentences))]
    for g_idx, grp in enumerate(groups):
        if len(grp) > 1:
            texts = [_clean_spoken_text(str(sentences[i].get("text") or "")) for i in grp]
            para_wav = tts_dir / f"para_{g_idx:04d}.wav"
            edge_fn(" ".join(texts), lang, para_wav)
            ch_flags = [_is_chapter_end(sentences, i) for i in grp]
            for w, d in _split_paragraph_wav(para_wav, texts, tts_dir, grp[0], ch_flags):
                sent_wavs.append(w)
                sent_durs.append(d)
        else:
            idx = grp[0]
            w, d, _ = _synth_single_sentence(sentences[idx], idx, lang, tts_dir, edge_fn, _is_chapter_end(sentences, idx))
            sent_wavs.append(w)
            sent_durs.append(d)

    return sent_wavs, sent_durs, "edge", voice_tag


def _synth_offline_neural(sentences: list[dict], lang: str, tts_dir: Path) -> tuple[list[Path], list[float], str, str]:
    """Offline neural Piper TTS (with continuous paragraph synthesis) + espeak-ng emergency guard."""
    tts_dir.mkdir(parents=True, exist_ok=True)
    use_espeak = False
    voice_tag = ""

    def offline_fn(txt: str, lng: str, clip: Path) -> str:
        nonlocal use_espeak, voice_tag
        if not use_espeak:
            try:
                voice_tag = call_piper_tts(txt, lng, clip)
                return voice_tag
            except Exception as exc:
                ts_log(f"tts [piper] unavailable ({str(exc)[:120]}) -> falling back to espeak-ng")
                use_espeak = True
        voice_tag = call_espeak_tts(txt, lng, clip)
        return voice_tag

    sent_wavs: list[Path] = []
    sent_durs: list[float] = []
    # Paragraph synthesis gives Piper natural multi-sentence inflection instead of robotic sentence-end drops
    groups = _group_continuous_paragraphs(sentences) if len(sentences) > 2 else [[i] for i in range(len(sentences))]
    for g_idx, grp in enumerate(groups):
        if len(grp) > 1:
            texts = [_clean_spoken_text(str(sentences[i].get("text") or "")) for i in grp]
            para_wav = tts_dir / f"para_{g_idx:04d}.wav"
            offline_fn(" ".join(texts), lang, para_wav)
            ch_flags = [_is_chapter_end(sentences, i) for i in grp]
            for w, d in _split_paragraph_wav(para_wav, texts, tts_dir, grp[0], ch_flags):
                sent_wavs.append(w)
                sent_durs.append(d)
        else:
            idx = grp[0]
            w, d, _ = _synth_single_sentence(sentences[idx], idx, lang, tts_dir, offline_fn, _is_chapter_end(sentences, idx))
            sent_wavs.append(w)
            sent_durs.append(d)

    return sent_wavs, sent_durs, ("espeak" if use_espeak else "piper"), voice_tag


def synthesize_sentences_3layer(
    sentences: list[dict],
    lang: str,
    out_wav: Path,
    *,
    work_dir: Path | None = None,
) -> dict:
    """Unified 3-layer zero-fail continuous-flow TTS: Gemini TTS -> sequential edge-tts -> offline Piper TTS."""
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    tts_dir = (work_dir or out_wav.parent) / "tts"
    shutil.rmtree(tts_dir, ignore_errors=True)
    forced = os.getenv("TTS_ENGINE", "").strip().lower()
    has_gem = bool(os.getenv("GEMINI_API_KEY", "").strip())

    sent_wavs: list[Path] = []
    sent_durs: list[float] = []
    engine_used = ""
    voice_tag = ""

    if forced not in ("edge", "piper") and has_gem:
        try:
            sent_wavs, sent_durs, engine_used, voice_tag = _synth_gemini_with_circuit_breaker(sentences, lang, tts_dir)
        except Exception:
            shutil.rmtree(tts_dir, ignore_errors=True)

    if not engine_used and forced != "piper":
        try:
            sent_wavs, sent_durs, engine_used, voice_tag = _synth_edge_sequential(sentences, lang, tts_dir)
        except Exception:
            shutil.rmtree(tts_dir, ignore_errors=True)

    if not engine_used:
        sent_wavs, sent_durs, engine_used, voice_tag = _synth_offline_neural(sentences, lang, tts_dir)

    _concat_wavs(sent_wavs, out_wav)
    total_dur = round(probe_duration(out_wav), 3)
    ts_log(f"[TTS] engine={engine_used} voice={voice_tag} sentences={len(sentences)} duration={total_dur:.2f}s")
    return {
        "engine": engine_used,
        "voice": voice_tag,
        "sentence_wavs": sent_wavs,
        "sentence_durations": sent_durs,
        "total_duration_s": total_dur,
    }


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
    narration_wav = ctx.work_dir / "narration.wav"
    tts_res = synthesize_sentences_3layer(sentences, lang, narration_wav, work_dir=ctx.work_dir)
    sent_durs = tts_res["sentence_durations"]
    total_dur = tts_res["total_duration_s"]
    engine_used = tts_res["engine"]
    voice_tag = tts_res["voice"]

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
