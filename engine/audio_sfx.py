"""Procedural sound design engine: driving documentary underscore, punchy transition SFX, and -14 LUFS mix."""
from pathlib import Path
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
    "marker_tick",
    "key_click",
    "carriage_bell",
    "pen_scratch",
    "string_pull",
    "pin_tack",
    "stamp_slam",
    "film_flash",
    "map_burst",
    "projector_bed",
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
    y = np.empty_like(x)
    prev = 0.0
    a = float(np.clip(alpha, 0.001, 0.999))
    for i in range(len(x)):
        prev = prev + a * (x[i] - prev)
        y[i] = prev
    return y


def _highpass(x: np.ndarray, alpha: float) -> np.ndarray:
    return x - _lowpass(x, alpha)


def _bandpass(x: np.ndarray, lo: float, hi: float, sr: int = SAMPLE_RATE) -> np.ndarray:
    spec = np.fft.rfft(x)
    freqs = np.fft.rfftfreq(len(x), 1.0 / sr)
    spec[(freqs < lo) | (freqs > hi)] = 0.0
    return np.fft.irfft(spec, len(x))


def synthesize_sfx_pack(out_dir: str | Path, sr: int = SAMPLE_RATE) -> dict[str, Path]:
    """Deterministically synthesize 7 punchy, crisp editorial SFX WAVs offline."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(42)
    paths: dict[str, Path] = {}

    # 1. whoosh_deep (0.34s): tight, punchy whip-whoosh for WhipPan / ZoomThrough
    n = int(0.34 * sr)
    t = np.linspace(0.0, 0.34, n, endpoint=False)
    env = (np.sin(np.pi * (t / 0.34)) ** 1.4) * np.exp(-t * 2.2)
    air = _highpass(_lowpass(rng.standard_normal(n), 0.24), 0.03)
    air = air / max(1e-6, np.max(np.abs(air)))
    sub = np.sin(2.0 * np.pi * np.cumsum(np.linspace(160.0, 48.0, n)) / sr)
    paths["whoosh_deep"] = _write_mono_wav(out / "whoosh_deep.wav", np.tanh(1.25 * (0.62 * air + 0.38 * sub) * env), sr)

    # 2. whoosh_paper (0.28s): crisp tactile paper snap + slide
    n = int(0.28 * sr)
    t = np.linspace(0.0, 0.28, n, endpoint=False)
    env = np.sin(np.pi * (t / 0.28)) * np.exp(-t * 5.2)
    snap = np.exp(-t * 95.0) * _highpass(rng.standard_normal(n), 0.18)
    airy = _highpass(_lowpass(rng.standard_normal(n), 0.42), 0.10)
    airy = airy / max(1e-6, np.max(np.abs(airy)))
    paths["whoosh_paper"] = _write_mono_wav(out / "whoosh_paper.wav", 0.65 * airy * env + 0.25 * snap, sr)

    # 3. shutter_click (0.16s): snappy dual-blade archival camera shutter
    n = int(0.16 * sr)
    t = np.linspace(0.0, 0.16, n, endpoint=False)
    c1 = np.exp(-t * 175.0) * (np.sin(2 * np.pi * 1900 * t) + 0.7 * rng.standard_normal(n))
    t2 = np.maximum(0.0, t - 0.014)
    c2 = np.where(t >= 0.014, np.exp(-t2 * 210.0) * (np.sin(2 * np.pi * 2650 * t2) + 0.6 * rng.standard_normal(n)), 0.0)
    paths["shutter_click"] = _write_mono_wav(out / "shutter_click.wav", 0.55 * (c1 + 0.9 * c2), sr)

    # 4. ui_pop (0.14s): modern editorial pop chime
    n = int(0.14 * sr)
    t = np.linspace(0.0, 0.14, n, endpoint=False)
    freq = np.linspace(520.0, 1080.0, n)
    pop = np.sin(2.0 * np.pi * np.cumsum(freq) / sr) * np.exp(-t * 32.0) * np.minimum(1.0, t / 0.005)
    paths["ui_pop"] = _write_mono_wav(out / "ui_pop.wav", 0.62 * pop, sr)

    # 5. bass_boom (0.95s): tight cinematic sub-hit impact
    n = int(0.95 * sr)
    t = np.linspace(0.0, 0.95, n, endpoint=False)
    freq = 38.0 + 82.0 * np.exp(-t * 22.0)
    boom = np.sin(2.0 * np.pi * np.cumsum(freq) / sr) * np.exp(-t * 3.4) * np.minimum(1.0, t / 0.005)
    punch = _lowpass(rng.standard_normal(n), 0.09) * np.exp(-t * 30.0)
    paths["bass_boom"] = _write_mono_wav(out / "bass_boom.wav", 0.88 * np.tanh(1.4 * (0.75 * boom + 0.35 * punch)), sr)

    # 6. riser_tension (1.35s): tight forward momentum swell
    n = int(1.35 * sr)
    t = np.linspace(0.0, 1.35, n, endpoint=False)
    prog = t / 1.35
    rise_f = 130.0 * (2.0 ** (prog * 1.4))
    shimmer = _highpass(_lowpass(rng.standard_normal(n), 0.25), 0.06) * (prog ** 2.0)
    tone = 0.45 * np.sin(2 * np.pi * np.cumsum(rise_f) / sr) + 0.25 * np.sin(2 * np.pi * np.cumsum(rise_f * 1.5) / sr)
    riser = (0.48 * tone + 0.32 * shimmer) * (prog ** 1.6) * np.where(t > 1.28, np.maximum(0.0, (1.35 - t) / 0.07), 1.0)
    paths["riser_tension"] = _write_mono_wav(out / "riser_tension.wav", riser, sr)

    # 7. marker_tick (0.22s): crisp pen scribble / highlighter sweep + soft tick
    n = int(0.22 * sr)
    t = np.linspace(0.0, 0.22, n, endpoint=False)
    scribble = _highpass(_lowpass(rng.standard_normal(n), 0.32), 0.14)
    scribble = scribble / max(1e-6, np.max(np.abs(scribble)))
    scrib_env = np.sin(np.pi * (t / 0.22)) * (0.6 + 0.4 * np.sin(2 * np.pi * 42 * t))
    tick = np.sin(2 * np.pi * 1320 * t) * np.exp(-t * 85.0)
    paths["marker_tick"] = _write_mono_wav(out / "marker_tick.wav", 0.45 * scribble * scrib_env + 0.35 * tick, sr)

    # 8. key_click (0.09s): mechanical typewriter clack + thud
    n = int(0.09 * sr)
    t = np.linspace(0.0, 0.09, n, endpoint=False)
    clack = _bandpass(rng.standard_normal(n), 1500.0, 7000.0, sr) * np.exp(-t * 120.0)
    thud = np.sin(2 * np.pi * 1050.0 * t) * np.exp(-t * 90.0) * 0.45 + np.sin(2 * np.pi * 180.0 * t) * np.exp(-t * 60.0) * 0.55
    paths["key_click"] = _write_mono_wav(out / "key_click.wav", 0.65 * np.tanh(clack + thud), sr)

    # 9. carriage_bell (0.65s): typewriter carriage zip + bright brass bell
    n = int(0.65 * sr)
    t = np.linspace(0.0, 0.65, n, endpoint=False)
    zz = _bandpass(rng.standard_normal(n), 800.0, 4000.0, sr) * (np.sin(2 * np.pi * 38.0 * t) > 0.2) * np.exp(-t * 3.0) * 0.4
    bell = (np.sin(2 * np.pi * 2093.0 * t) + 0.5 * np.sin(2 * np.pi * 4186.0 * t)) * np.exp(-t * 6.0)
    paths["carriage_bell"] = _write_mono_wav(out / "carriage_bell.wav", 0.55 * (bell * 0.85 + zz), sr)

    # 10. pen_scratch (0.48s): tactile red pen circle / underline stroke
    n = int(0.48 * sr)
    t = np.linspace(0.0, 0.48, n, endpoint=False)
    mod = 0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 7.0 * t))
    pen = _bandpass(rng.standard_normal(n), 2500.0, 8000.0, sr) * mod * (np.sin(np.pi * t / 0.48) ** 0.6)
    paths["pen_scratch"] = _write_mono_wav(out / "pen_scratch.wav", 0.62 * np.tanh(pen), sr)

    # 11. string_pull (0.45s): taut thread stretched across evidence pins
    n = int(0.45 * sr)
    t = np.linspace(0.0, 0.45, n, endpoint=False)
    f_str = 600.0 + 900.0 * (t / 0.45)
    ph = 2.0 * np.pi * np.cumsum(f_str) / sr
    s_snd = 0.25 * np.sin(ph) * np.sin(np.pi * t / 0.45) + _bandpass(rng.standard_normal(n), 3000.0, 9000.0, sr) * np.sin(np.pi * t / 0.45) * 0.55
    paths["string_pull"] = _write_mono_wav(out / "string_pull.wav", 0.6 * np.tanh(s_snd), sr)

    # 12. pin_tack (0.12s): sharp corkboard pin push
    n = int(0.12 * sr)
    t = np.linspace(0.0, 0.12, n, endpoint=False)
    pin = np.sin(2 * np.pi * 3100.0 * t) * np.exp(-t * 70.0) + _bandpass(rng.standard_normal(n), 2000.0, 8000.0, sr) * np.exp(-t * 200.0)
    paths["pin_tack"] = _write_mono_wav(out / "pin_tack.wav", 0.58 * np.tanh(pin), sr)

    # 13. stamp_slam (0.45s): heavy inked rubber stamp impact
    n = int(0.45 * sr)
    t = np.linspace(0.0, 0.45, n, endpoint=False)
    f_st = 70.0 + 160.0 * np.exp(-t * 40.0)
    ph = 2.0 * np.pi * np.cumsum(f_st) / sr
    st = np.sin(ph) * np.exp(-t * 14.0) + 0.7 * _bandpass(rng.standard_normal(n), 300.0, 3000.0, sr) * np.exp(-t * 60.0)
    paths["stamp_slam"] = _write_mono_wav(out / "stamp_slam.wav", 0.75 * np.tanh(st), sr)

    # 14. film_flash (0.55s): warm burn flash transition swell
    n = int(0.55 * sr)
    t = np.linspace(0.0, 0.55, n, endpoint=False)
    fl = _bandpass(rng.standard_normal(n), 500.0, 8000.0, sr) * ((t / 0.55) ** 2.4)
    paths["film_flash"] = _write_mono_wav(out / "film_flash.wav", 0.58 * np.tanh(fl), sr)

    # 15. map_burst (0.65s): low archival map pin / flash burst
    n = int(0.65 * sr)
    t = np.linspace(0.0, 0.65, n, endpoint=False)
    f_mb = 60.0 + 140.0 * np.exp(-t * 25.0)
    ph = 2.0 * np.pi * np.cumsum(f_mb) / sr
    mb = np.sin(ph) * np.exp(-t * 6.0) + 0.55 * _bandpass(rng.standard_normal(n), 300.0, 6000.0, sr) * np.exp(-t * 9.0)
    paths["map_burst"] = _write_mono_wav(out / "map_burst.wav", 0.68 * np.tanh(mb), sr)

    # 16. projector_bed (2.0s): subtle 18 Hz mechanical projector loop texture
    n = int(2.0 * sr)
    t = np.linspace(0.0, 2.0, n, endpoint=False)
    clat = np.zeros_like(t)
    step = int(sr / 18)
    for idx in range(0, len(t) - 400, step):
        clat[idx : idx + 400] += _bandpass(rng.standard_normal(400), 1500.0, 6000.0, sr) * np.exp(-np.arange(400) / 60.0) * 0.5
    hum = 0.14 * np.sin(2 * np.pi * 50.0 * t) + 0.05 * _bandpass(rng.standard_normal(n), 100.0, 2000.0, sr)
    paths["projector_bed"] = _write_mono_wav(out / "projector_bed.wav", 0.35 * np.tanh(clat + hum), sr)

    return paths


def synthesize_music_bed(duration_s: float, out_wav: str | Path, sr: int = SAMPLE_RATE) -> Path:
    """Synthesize a layered, driving Vox/Fern-style documentary underscore bed (or use custom track in assets/music/)."""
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

    # 116 BPM driving editorial progression: Dm9 -> Bbmaj7 -> Gm7 -> A7sus4 (2.069s per 4-beat bar)
    bpm = 116.0
    beat_s = 60.0 / bpm
    bar_len = beat_s * 4.0
    chords = [
        [73.42, 146.83, 220.00, 261.63, 329.63],  # Dm9
        [58.27, 116.54, 174.61, 220.00, 293.66],  # Bbmaj7
        [49.00, 196.00, 233.08, 293.66, 349.23],  # Gm7
        [55.00, 110.00, 164.81, 220.00, 293.66],  # A7sus4
    ]
    n = max(sr, int(round(duration_s * sr)))
    t = np.linspace(0.0, duration_s, n, endpoint=False)
    rng = np.random.default_rng(77)
    bed = np.zeros(n, dtype=np.float64)
    perc = np.zeros(n, dtype=np.float64)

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
        prog = min(1.0, (bar + 1) / max(1, n_bars))  # evolve energy across track
        env = np.minimum(1.0, tb / 0.18) * np.minimum(1.0, np.maximum(0.0, (bar_dur - tb) / 0.22))
        notes = chords[bar % len(chords)]

        # 1) Evolving warm harmonic pad + 2nd harmonic warmth
        pad = np.zeros(i1 - i0, dtype=np.float64)
        for idx, freq in enumerate(notes):
            detune = 1.0 + (idx - 2) * 0.0014
            w = 0.22 if idx == 0 else (0.12 + 0.05 * prog)
            pad += w * np.sin(2.0 * np.pi * freq * detune * tb)
        bed[i0:i1] += pad * env

        # 2) Driving eighth-note sub-bass pulse + felt-piano motif
        eighth_s = beat_s * 0.5
        for step in range(8):
            bt = step * eighth_s
            if bt >= bar_dur:
                break
            j0 = i0 + int(round(bt * sr))
            tn = np.linspace(0.0, (i1 - j0) / sr, i1 - j0, endpoint=False)

            # Tight driving bass pulse on every 8th note (stronger on downbeats)
            bass_amp = 0.26 if step % 2 == 0 else 0.15
            bed[j0:i1] += bass_amp * np.sin(2.0 * np.pi * notes[0] * tn) * np.exp(-tn * 8.5) * np.minimum(1.0, tn / 0.008)

            # Crisp piano/marimba arpeggio pluck
            note_f = notes[1 + (step % (len(notes) - 1))]
            pluck = (
                0.14 * np.sin(2.0 * np.pi * note_f * tn)
                + 0.05 * np.sin(2.0 * np.pi * note_f * 2.0 * tn)
            ) * np.exp(-tn * 5.0) * np.minimum(1.0, tn / 0.006)
            bed[j0:i1] += pluck * (0.7 + 0.3 * prog)

            # Subtle percussive documentary ticking / muted rim-click on 16th/8th grid
            tick_len = min(int(0.045 * sr), i1 - j0)
            if tick_len > 10:
                tt = np.linspace(0.0, tick_len / sr, tick_len, endpoint=False)
                is_snare = (step % 4 == 2)
                hat = _highpass(rng.standard_normal(tick_len), 0.35) * np.exp(-tt * (48.0 if is_snare else 130.0))
                perc[j0 : j0 + tick_len] += (0.14 if is_snare else 0.065) * hat

    # Warm low-pass on harmonic bed + blend crisp rhythmic percussive ticking
    bed = _lowpass(bed, 0.13) + 0.85 * perc
    fade_in = np.minimum(1.0, t / 0.4)
    fade_out = np.minimum(1.0, np.maximum(0.0, (duration_s - t) / 0.8))
    bed = bed * fade_in * fade_out
    peak = max(1e-6, float(np.max(np.abs(bed))))
    bed = (bed / peak) * 0.52
    return _write_mono_wav(out, bed, sr)


def plan_sfx_events(scenes_data: dict) -> list[dict]:
    """Automatically cue frame-exact SFX triggers aligned to transitions, reveals, and highlights."""
    events: list[dict] = []
    scenes = scenes_data.get("scenes") or []
    for idx, sc in enumerate(scenes):
        st = float(sc.get("start_s") or 0.0)
        dur = max(0.5, float(sc.get("end_s") or st + 1.0) - st)
        comp = str(sc.get("component") or "")
        props = sc.get("props") or {}
        trans = str(props.get("transition") or "")

        # Transition cue right on scene boundary
        if idx > 0:
            if trans == "ShutterFlash":
                events.append({"sfx": "shutter_click", "time_s": st, "gain": 0.52})
            elif trans == "PaperSlide":
                events.append({"sfx": "whoosh_paper", "time_s": st, "gain": 0.56})
            else:
                events.append({"sfx": "whoosh_deep", "time_s": st, "gain": 0.54})

        # Mid-scene beat & impact cues
        if comp in ("Title", "ChapterCard"):
            if st >= 1.5 and comp == "ChapterCard":
                events.append({"sfx": "riser_tension", "time_s": max(0.0, st - 1.2), "gain": 0.36})
            events.append({"sfx": "bass_boom", "time_s": st, "gain": 0.72})
        elif comp == "StatCounter":
            events.append({"sfx": "bass_boom", "time_s": st + dur * 0.42, "gain": 0.62})
            events.append({"sfx": "ui_pop", "time_s": st + 0.18, "gain": 0.45})
        elif comp in ("IllustrationScene", "QuoteCard", "SourceCard") or props.get("imageUrl"):
            events.append({"sfx": "whoosh_paper", "time_s": st + 0.04, "gain": 0.45})
            if props.get("imageUrl"):
                events.append({"sfx": "shutter_click", "time_s": st + dur * 0.25, "gain": 0.42})
            if props.get("scanner") or props.get("redCircle"):
                events.append({"sfx": "marker_tick", "time_s": st + dur * 0.45, "gain": 0.48})
        elif comp in ("KineticText", "BarRace", "Timeline", "MapReveal", "DiagramFlow"):
            events.append({"sfx": "ui_pop", "time_s": st + 0.2, "gain": 0.44})
            events.append({"sfx": "marker_tick", "time_s": st + dur * 0.48, "gain": 0.44})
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


def _mix_tracks(voice_p: Path, music_wav: Path, sfx_wav: Path, out_p: Path, total_dur: float, wdir: Path) -> Path:
    raw_mix_wav = wdir / "raw_mix.wav"
    step_a_filter = (
        "[0:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,"
        "highpass=f=80,equalizer=f=180:t=q:w=1.2:g=2.5,equalizer=f=3200:t=q:w=1.4:g=2.2,"
        "acompressor=threshold=-18dB:ratio=3:attack=10:release=140,asplit=2[v_sc][v_mix];"
        "[1:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,volume=0.34[m];"
        "[m][v_sc]sidechaincompress=threshold=0.04:ratio=6:attack=20:release=400:level_sc=1[duck];"
        "[2:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,volume=0.58[sfx];"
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


def mix_documentary_audio(
    voice_wav: str | Path,
    scenes_data: dict,
    out_wav: str | Path,
    *,
    work_dir: str | Path | None = None,
    music_path: str | Path | None = None,
) -> Path:
    """Mix EQ'd voiceover + sidechain-ducked driving music bed + frame-exact SFX normalized to -14 LUFS."""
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

    music_wav = Path(music_path) if (music_path and Path(music_path).is_file()) else synthesize_music_bed(total_dur, wdir / "music_bed.wav")
    sfx_wav = build_sfx_track(total_dur, plan_sfx_events(scenes_data), wdir / "sfx", wdir / "sfx_track.wav")
    return _mix_tracks(voice_p, music_wav, sfx_wav, out_p, total_dur, wdir)


def mix_with_cues(
    voice_wav: str | Path,
    sfx_cues: list[dict],
    out_wav: str | Path,
    *,
    look: str = "vintage_dossier",
    duration_s: float | None = None,
    work_dir: str | Path | None = None,
    music_path: str | Path | None = None,
) -> Path:
    """Mix voiceover + frame-exact sfx_cues.json ({t, sfx, gain_db?}) + underscore normalized to -14 LUFS."""
    voice_p = Path(voice_wav)
    out_p = Path(out_wav)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    wdir = Path(work_dir) if work_dir else out_p.parent / "_audio_cues"
    wdir.mkdir(parents=True, exist_ok=True)

    dur_str = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(voice_p)],
        stdin=subprocess.DEVNULL,
        text=True,
        timeout=SUBPROCESS_TIMEOUT_S,
    ).strip()
    cue_max = max((float(c.get("t") or 0.0) + 1.0 for c in sfx_cues), default=0.0)
    total_dur = max(float(dur_str), float(duration_s or 0.0), cue_max, 1.0)

    events: list[dict] = []
    for c in sfx_cues:
        sfx_name = str(c.get("sfx") or "").strip()
        if sfx_name not in SFX_NAMES:
            continue
        if "gain_db" in c:
            gain = float(min(1.0, max(0.08, 10.0 ** (float(c["gain_db"]) / 20.0))))
        else:
            gain = float(c.get("gain", 0.55))
        events.append({"sfx": sfx_name, "time_s": max(0.0, float(c.get("t") or 0.0)), "gain": gain})

    if look == "vintage_dossier":
        # Subtle projector loop pulses every 2.0s underneath
        t_cur = 0.0
        while t_cur < total_dur - 0.5:
            events.append({"sfx": "projector_bed", "time_s": t_cur, "gain": 0.14})
            t_cur += 2.0

    music_wav = Path(music_path) if (music_path and Path(music_path).is_file()) else synthesize_music_bed(total_dur, wdir / "music_bed.wav")
    sfx_wav = build_sfx_track(total_dur, events, wdir / "sfx", wdir / "sfx_track.wav")
    return _mix_tracks(voice_p, music_wav, sfx_wav, out_p, total_dur, wdir)
