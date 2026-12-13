"""Procedural sound design engine: studio SFX synthesis, cinematic music bed, and -14 LUFS mix."""
from pathlib import Path
import shutil
import subprocess
import wave
import numpy as np

SAMPLE_RATE = 48000
SUBPROCESS_TIMEOUT_S = 180

SFX_NAMES = (
    "whoosh_deep",
    "whoosh_paper",
    "shutter_click",
    "ui_pop",
    "bass_boom",
    "riser_tension",
)


def _run_ffmpeg(cmd: list[str], timeout: int = SUBPROCESS_TIMEOUT_S) -> subprocess.CompletedProcess:
    """Run an FFmpeg command and print full stderr on failure."""
    proc = subprocess.run(
        cmd,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        timeout=timeout,
    )
    if proc.returncode != 0:
        err_out = (proc.stderr or proc.stdout or "").strip()
        print(f"[FFMPEG ERROR exit={proc.returncode}] cmd={' '.join(cmd)}\n{err_out}", flush=True)
        raise subprocess.CalledProcessError(proc.returncode, cmd, output=proc.stdout, stderr=proc.stderr)
    return proc


def _write_mono_wav(path: Path, samples: np.ndarray, sr: int = SAMPLE_RATE) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    clipped = np.clip(samples, -0.98, 0.98)
    pcm = (clipped * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())
    return path


def _read_mono_wav_float(path: Path, sr: int = SAMPLE_RATE) -> np.ndarray:
    with wave.open(str(path), "rb") as wf:
        ch = wf.getnchannels()
        rate = wf.getframerate()
        raw = wf.readframes(wf.getnframes())
    arr = np.frombuffer(raw, dtype=np.int16).astype(np.float64) / 32768.0
    if ch > 1:
        arr = arr.reshape(-1, ch).mean(axis=1)
    if rate != sr and len(arr) > 0:
        x_old = np.linspace(0.0, 1.0, len(arr))
        x_new = np.linspace(0.0, 1.0, int(round(len(arr) * sr / rate)))
        arr = np.interp(x_new, x_old, arr)
    return arr


def _lowpass(x: np.ndarray, alpha: float) -> np.ndarray:
    """Simple deterministic 1-pole IIR low-pass filter."""
    y = np.empty_like(x)
    prev = 0.0
    a = float(np.clip(alpha, 0.001, 0.999))
    for i in range(len(x)):
        prev = prev + a * (x[i] - prev)
        y[i] = prev
    return y


def _highpass(x: np.ndarray, alpha: float) -> np.ndarray:
    return x - _lowpass(x, alpha)


def synthesize_sfx_pack(out_dir: str | Path, sr: int = SAMPLE_RATE) -> dict[str, Path]:
    """Deterministically synthesize all 6 documentary SFX WAVs offline."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(42)
    paths: dict[str, Path] = {}

    # 1. whoosh_deep (0.55s): sweeping filtered brown noise + warm sub glide
    n = int(0.55 * sr)
    t = np.linspace(0.0, 0.55, n, endpoint=False)
    env = np.sin(np.pi * (t / 0.55)) ** 1.6
    brown = _lowpass(rng.standard_normal(n), 0.045)
    brown = brown / max(1e-6, np.max(np.abs(brown)))
    sub = np.sin(2.0 * np.pi * np.cumsum(np.linspace(115.0, 46.0, n)) / sr)
    whoosh_deep = (0.52 * brown + 0.30 * sub) * env
    paths["whoosh_deep"] = _write_mono_wav(out / "whoosh_deep.wav", whoosh_deep, sr)

    # 2. whoosh_paper (0.36s): airy paper slide transient
    n = int(0.36 * sr)
    t = np.linspace(0.0, 0.36, n, endpoint=False)
    env = np.sin(np.pi * (t / 0.36)) ** 1.3 * np.exp(-t * 4.5)
    airy = _highpass(_lowpass(rng.standard_normal(n), 0.38), 0.08)
    airy = airy / max(1e-6, np.max(np.abs(airy)))
    paths["whoosh_paper"] = _write_mono_wav(out / "whoosh_paper.wav", 0.55 * airy * env, sr)

    # 3. shutter_click (0.18s): dual crisp mechanical shutter clicks 14ms apart
    n = int(0.18 * sr)
    t = np.linspace(0.0, 0.18, n, endpoint=False)
    c1 = np.exp(-t * 160.0) * (np.sin(2 * np.pi * 1750 * t) + 0.6 * rng.standard_normal(n))
    t2 = np.maximum(0.0, t - 0.015)
    c2 = np.where(t >= 0.015, np.exp(-t2 * 190.0) * (np.sin(2 * np.pi * 2400 * t2) + 0.5 * rng.standard_normal(n)), 0.0)
    click = 0.45 * (c1 + 0.85 * c2)
    paths["shutter_click"] = _write_mono_wav(out / "shutter_click.wav", click, sr)

    # 4. ui_pop (0.16s): clean upward chime pop
    n = int(0.16 * sr)
    t = np.linspace(0.0, 0.16, n, endpoint=False)
    freq = np.linspace(460.0, 920.0, n)
    pop = np.sin(2.0 * np.pi * np.cumsum(freq) / sr) * np.exp(-t * 28.0) * np.minimum(1.0, t / 0.006)
    paths["ui_pop"] = _write_mono_wav(out / "ui_pop.wav", 0.55 * pop, sr)

    # 5. bass_boom (1.20s): punchy cinema sub impact
    n = int(1.20 * sr)
    t = np.linspace(0.0, 1.20, n, endpoint=False)
    freq = 40.0 + 68.0 * np.exp(-t * 18.0)
    boom = np.sin(2.0 * np.pi * np.cumsum(freq) / sr) * np.exp(-t * 2.8) * np.minimum(1.0, t / 0.008)
    punch = _lowpass(rng.standard_normal(n), 0.06) * np.exp(-t * 24.0)
    boom_mix = np.tanh(1.3 * (0.72 * boom + 0.35 * punch))
    paths["bass_boom"] = _write_mono_wav(out / "bass_boom.wav", 0.82 * boom_mix, sr)

    # 6. riser_tension (1.80s): rising harmonic swell peaking near 1.75s
    n = int(1.80 * sr)
    t = np.linspace(0.0, 1.80, n, endpoint=False)
    prog = t / 1.80
    rise_f = 110.0 * (2.0 ** (prog * 1.5))
    shimmer = _highpass(_lowpass(rng.standard_normal(n), 0.22), 0.05) * (prog ** 2.2)
    tone = 0.5 * np.sin(2 * np.pi * np.cumsum(rise_f) / sr) + 0.25 * np.sin(2 * np.pi * np.cumsum(rise_f * 1.5) / sr)
    riser = (0.45 * tone + 0.30 * shimmer) * (prog ** 1.8) * np.where(t > 1.72, np.maximum(0.0, (1.80 - t) / 0.08), 1.0)
    paths["riser_tension"] = _write_mono_wav(out / "riser_tension.wav", riser, sr)

    return paths


def synthesize_music_bed(duration_s: float, out_wav: str | Path, sr: int = SAMPLE_RATE) -> Path:
    """Synthesize a moody, warm documentary underscore bed (or use custom track from assets/music/)."""
    out = Path(out_wav)
    out.parent.mkdir(parents=True, exist_ok=True)
    music_dir = Path(__file__).resolve().parent.parent / "assets" / "music"
    if music_dir.is_dir():
        tracks = sorted([p for p in music_dir.iterdir() if p.suffix.lower() in (".mp3", ".wav", ".ogg", ".m4a")])
        if tracks:
            _run_ffmpeg(
                [
                    "ffmpeg", "-nostdin", "-y", "-stream_loop", "-1", "-i", str(tracks[0]),
                    "-t", f"{duration_s:.3f}", "-ar", str(sr), "-ac", "1", "-c:a", "pcm_s16le", str(out),
                ],
                timeout=SUBPROCESS_TIMEOUT_S,
            )
            return out

    # Procedural editorial D-minor progression: Dm9 -> Bbmaj7 -> Gm7 -> A7sus4 (4s per bar)
    chords = [
        [73.42, 146.83, 220.00, 261.63, 329.63],  # Dm9
        [58.27, 116.54, 174.61, 220.00, 293.66],  # Bbmaj7
        [49.00, 196.00, 233.08, 293.66, 349.23],  # Gm7
        [55.00, 110.00, 164.81, 220.00, 293.66],  # A7sus4
    ]
    n = max(sr, int(round(duration_s * sr)))
    t = np.linspace(0.0, duration_s, n, endpoint=False)
    bed = np.zeros(n, dtype=np.float64)

    bar_len = 4.0
    n_bars = int(np.ceil(duration_s / bar_len))
    for bar in range(n_bars):
        st_s = bar * bar_len
        en_s = min(duration_s, st_s + bar_len)
        i0 = int(round(st_s * sr))
        i1 = int(round(en_s * sr))
        if i1 <= i0:
            continue
        tb = t[i0:i1] - st_s
        bar_dur = (i1 - i0) / sr
        env = np.minimum(1.0, tb / 0.45) * np.minimum(1.0, np.maximum(0.0, (bar_dur - tb) / 0.45))
        notes = chords[bar % len(chords)]

        # Warm low-passed pad
        pad = np.zeros(i1 - i0, dtype=np.float64)
        for idx, freq in enumerate(notes):
            detune = 1.0 + (idx - 2) * 0.0012
            pad += (0.28 if idx == 0 else 0.16) * np.sin(2.0 * np.pi * freq * detune * tb)
        bed[i0:i1] += pad * env

        # Felt piano motif arpeggio every 1.0s
        for beat in range(4):
            bt = beat * 1.0
            if bt >= bar_dur:
                break
            j0 = i0 + int(round(bt * sr))
            note_f = notes[min(len(notes) - 1, 1 + (beat % (len(notes) - 1)))]
            tn = np.linspace(0.0, (i1 - j0) / sr, i1 - j0, endpoint=False)
            pluck = (
                0.18 * np.sin(2.0 * np.pi * note_f * tn)
                + 0.06 * np.sin(2.0 * np.pi * note_f * 2.0 * tn)
            ) * np.exp(-tn * 2.4) * np.minimum(1.0, tn / 0.015)
            bed[j0:i1] += pluck

    # Subtle sub-bass heartbeat pulse every 0.5s
    pulse_env = np.exp(-((t % 0.5) * 9.0)) * 0.14
    bed += pulse_env * np.sin(2.0 * np.pi * 55.0 * t)

    # Warm low-pass so music never competes with speech presence (1-4 kHz)
    bed = _lowpass(bed, 0.09)
    fade_in = np.minimum(1.0, t / 0.8)
    fade_out = np.minimum(1.0, np.maximum(0.0, (duration_s - t) / 1.2))
    bed = bed * fade_in * fade_out
    peak = max(1e-6, float(np.max(np.abs(bed))))
    bed = (bed / peak) * 0.45
    return _write_mono_wav(out, bed, sr)


def plan_sfx_events(scenes_data: dict) -> list[dict]:
    """Automatically cue frame-exact SFX triggers from scenes_data."""
    events: list[dict] = []
    scenes = scenes_data.get("scenes") or []
    for idx, sc in enumerate(scenes):
        st = float(sc.get("start_s") or 0.0)
        comp = str(sc.get("component") or "")
        props = sc.get("props") or {}

        if comp == "Title":
            events.append({"sfx": "bass_boom", "time_s": st, "gain": 0.68})
        elif comp == "ChapterCard":
            if st >= 1.8:
                events.append({"sfx": "riser_tension", "time_s": max(0.0, st - 1.5), "gain": 0.34})
            events.append({"sfx": "bass_boom", "time_s": st, "gain": 0.65})
        elif comp in ("IllustrationScene", "QuoteCard", "SourceCard") or props.get("imageUrl"):
            events.append({"sfx": "whoosh_paper", "time_s": st, "gain": 0.50})
            if props.get("imageUrl"):
                events.append({"sfx": "shutter_click", "time_s": st + 0.08, "gain": 0.42})
        elif comp in ("StatCounter", "BarRace", "KineticText"):
            events.append({"sfx": "whoosh_deep", "time_s": st, "gain": 0.44})
            events.append({"sfx": "ui_pop", "time_s": st + 0.14, "gain": 0.45})
        else:
            events.append({"sfx": "whoosh_deep", "time_s": st, "gain": 0.46})
    return events


def build_sfx_track(duration_s: float, events: list[dict], sfx_dir: Path, out_wav: Path, sr: int = SAMPLE_RATE) -> Path:
    """Render sample-accurate SFX cue buffer into a single mono WAV."""
    sfx_map = synthesize_sfx_pack(sfx_dir, sr=sr)
    cache = {k: _read_mono_wav_float(p, sr=sr) for k, p in sfx_map.items()}
    buf = np.zeros(max(sr, int(round(duration_s * sr))), dtype=np.float64)

    for ev in events:
        clip = cache.get(ev["sfx"])
        if clip is None:
            continue
        idx0 = max(0, int(round(float(ev["time_s"]) * sr)))
        if idx0 >= len(buf):
            continue
        take = min(len(clip), len(buf) - idx0)
        buf[idx0 : idx0 + take] += clip[:take] * float(ev.get("gain", 0.5))

    return _write_mono_wav(out_wav, np.tanh(buf), sr)


def mix_documentary_audio(
    voice_wav: str | Path,
    scenes_data: dict,
    out_wav: str | Path,
    *,
    work_dir: str | Path | None = None,
    music_path: str | Path | None = None,
) -> Path:
    """Mix EQ'd voiceover + sidechain-ducked music bed + frame-exact SFX normalized to -14 LUFS."""
    voice_p = Path(voice_wav)
    out_p = Path(out_wav)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    wdir = Path(work_dir) if work_dir else out_p.parent / "_audio_work"
    wdir.mkdir(parents=True, exist_ok=True)

    dur_str = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(voice_p)],
        stdin=subprocess.DEVNULL,
        text=True,
        timeout=SUBPROCESS_TIMEOUT_S,
    ).strip()
    scenes_end = max((float(s.get("end_s") or 0.0) for s in (scenes_data.get("scenes") or [])), default=0.0)
    total_dur = max(float(dur_str), scenes_end, 1.0)

    if music_path and Path(music_path).is_file():
        music_wav = Path(music_path)
    else:
        music_wav = synthesize_music_bed(total_dur, wdir / "music_bed.wav")

    sfx_wav = build_sfx_track(total_dur, plan_sfx_events(scenes_data), wdir / "sfx", wdir / "sfx_track.wav")

    raw_mix_wav = wdir / "raw_mix.wav"

    # Step A: EQ/compress voice -> asplit=2 -> sidechain-duck music -> mix voice + ducked music + SFX
    step_a_filter = (
        "[0:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,"
        "highpass=f=80,equalizer=f=180:t=q:w=1.2:g=2.5,equalizer=f=3200:t=q:w=1.4:g=2.2,"
        "acompressor=threshold=-18dB:ratio=3:attack=10:release=140,asplit=2[v_sc][v_mix];"
        "[1:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,volume=0.35[m];"
        "[m][v_sc]sidechaincompress=threshold=0.04:ratio=6:attack=20:release=400:level_sc=1[duck];"
        "[2:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,volume=0.55[sfx];"
        "[v_mix][duck][sfx]amix=inputs=3:duration=longest:dropout_transition=2:normalize=0[out]"
    )
    try:
        _run_ffmpeg([
            "ffmpeg", "-nostdin", "-y",
            "-i", str(voice_p),
            "-i", str(music_wav),
            "-i", str(sfx_wav),
            "-filter_complex", step_a_filter,
            "-map", "[out]",
            "-t", f"{total_dur:.3f}",
            "-ar", str(SAMPLE_RATE),
            "-ac", "2",
            "-c:a", "pcm_s16le",
            str(raw_mix_wav),
        ])
        # Step B: Normalize to -14 LUFS and peak-limit cleanly
        _run_ffmpeg([
            "ffmpeg", "-nostdin", "-y",
            "-i", str(raw_mix_wav),
            "-af", "loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.95",
            "-ar", str(SAMPLE_RATE),
            "-ac", "2",
            "-c:a", "pcm_s16le",
            str(out_p),
        ])
    except Exception as exc:
        print(f"[WARN] Primary two-step audio mix failed ({exc}); using universal fallback mix", flush=True)
        fallback_filter = (
            "[0:a]aresample=48000,highpass=f=80,volume=1.0[v];"
            "[1:a]aresample=48000,volume=0.22[m];"
            "[2:a]aresample=48000,volume=0.55[sfx];"
            "[v][m][sfx]amix=inputs=3:duration=longest:dropout_transition=2,dynaudnorm,volume=0.95[out]"
        )
        _run_ffmpeg([
            "ffmpeg", "-nostdin", "-y",
            "-i", str(voice_p),
            "-i", str(music_wav),
            "-i", str(sfx_wav),
            "-filter_complex", fallback_filter,
            "-map", "[out]",
            "-t", f"{total_dur:.3f}",
            "-ar", str(SAMPLE_RATE),
            "-ac", "2",
            "-c:a", "pcm_s16le",
            str(out_p),
        ])
    return out_p
