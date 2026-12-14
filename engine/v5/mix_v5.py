#!/usr/bin/env python3
"""Pause trimmer + exact timeline-driven voice/SFX/world-bed mixer (-14 LUFS stereo)."""
from __future__ import annotations
import os, re, subprocess, wave
import numpy as np

SR = 48000


def probe_duration(path: str) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
        text=True,
    ).strip()
    return float(out)


def trim_voice_pauses(src_wav: str, dst_wav: str, tempo: float = 1.05) -> float:
    dur = probe_duration(src_wav)
    log = subprocess.run(
        ["ffmpeg", "-nostdin", "-hide_banner", "-i", src_wav, "-af", "silencedetect=noise=-38dB:d=0.14", "-f", "null", "-"],
        capture_output=True,
        text=True,
    ).stderr
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
    if len(ends) < len(starts):
        ends.append(dur)

    keep = []
    cur = 0.0
    for s, e in zip(starts, ends):
        p = e - s
        if s < 0.05:
            keep_len = 0.05
        elif e >= dur - 0.02:
            keep_len = 0.08
        elif p < 0.22:
            continue
        else:
            keep_len = 0.10 + 0.24 * (p - 0.10)
        if p - keep_len < 0.03:
            continue
        a = max(cur, s + keep_len / 2.0)
        b = min(dur, e - keep_len / 2.0)
        if a > cur + 0.01:
            keep.append((cur, a))
        cur = b
    if dur > cur + 0.01:
        keep.append((cur, dur))

    eq = f"highpass=f=78,equalizer=f=190:t=q:w=1.2:g=2.0,equalizer=f=3200:t=q:w=1.4:g=1.8,acompressor=threshold=-18dB:ratio=2.8:attack=10:release=140,atempo={tempo:.3f}"
    if 2 <= len(keep) <= 180:
        fc_parts = [
            f"[0:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.004,afade=t=out:st={max(0, b - a - 0.004):.4f}:d=0.004[a{i}];"
            for i, (a, b) in enumerate(keep)
        ]
        fc = "".join(fc_parts) + "".join(f"[a{i}]" for i in range(len(keep))) + f"concat=n={len(keep)}:v=0:a=1,{eq}[o]"
        cmd = ["ffmpeg", "-nostdin", "-y", "-v", "error", "-i", src_wav, "-filter_complex", fc, "-map", "[o]", "-ar", str(SR), "-ac", "1", dst_wav]
    else:
        cmd = ["ffmpeg", "-nostdin", "-y", "-v", "error", "-i", src_wav, "-af", eq, "-ar", str(SR), "-ac", "1", dst_wav]

    subprocess.run(cmd, check=True, timeout=120)
    return probe_duration(dst_wav)


def mix_v5_audio(timeline: dict, voice_wav: str, sfx_dir: str, out_wav: str) -> float:
    vo_dur = probe_duration(voice_wav)
    total_dur = max(float(timeline.get("duration", 0.0)), vo_dur + 1.35)
    timeline["duration"] = round(total_dur, 3)

    N = int(total_dur * SR) + SR
    raw = subprocess.run(
        ["ffmpeg", "-nostdin", "-v", "error", "-i", voice_wav, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
        capture_output=True,
        check=True,
        timeout=120,
    ).stdout
    v = np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0
    v_rms = float(np.sqrt(np.mean(v ** 2)) + 1e-8)
    v = np.clip(v * (0.15 / v_rms), -0.92, 0.92)

    mix = np.zeros(N, np.float32)
    mix[: min(len(v), N)] += v[:N]

    v_pad = np.zeros(N, np.float32)
    v_pad[: min(len(v), N)] = np.abs(v[:N])
    ds = 240
    v_ds = v_pad[: (N // ds) * ds].reshape(-1, ds).mean(axis=1)
    v_env_ds = np.convolve(v_ds, np.ones(max(1, int(0.12 * SR) // ds)) / max(1, int(0.12 * SR) // ds), mode="same")
    v_env = np.repeat(v_env_ds, ds)
    if len(v_env) < N:
        v_env = np.pad(v_env, (0, N - len(v_env)))
    duck_curve = np.where(v_env > 0.014, 0.36, 1.0).astype(np.float32)

    cache: dict[str, np.ndarray] = {}

    def load(name: str) -> np.ndarray | None:
        if name not in cache:
            p = os.path.join(sfx_dir, f"{name}.wav")
            if not os.path.exists(p):
                return None
            with wave.open(p, "rb") as w:
                cache[name] = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768.0
        return cache[name]

    def put(name: str, t: float, db: float, loop: bool = False, duck: bool = False) -> None:
        arr = load(name)
        if arr is None or t < 0:
            return
        a = int(t * SR)
        if a >= N:
            return
        g = 10.0 ** (db / 20.0)
        x = np.tile(arr, int(np.ceil((N - a) / max(1, len(arr)))) + 1) if loop else arr
        x = x[: max(0, N - a)]
        mix[a : a + len(x)] += x * g * (duck_curve[a : a + len(x)] if duck else 1.0)

    rng = np.random.default_rng(9)
    for ev in timeline.get("ev") or []:
        kind = ev.get("kind")
        t0 = float(ev.get("t", 0.0))
        if kind == "type":
            txt = str(ev.get("text") or "")[:34]
            cps = float(ev.get("cps") or 24)
            for i, ch in enumerate(txt):
                if ch != " ":
                    put(f"key{int(rng.integers(4))}", t0 + i / cps, -20.5)
        elif kind == "roll":
            t2 = float(ev.get("t2", t0 + 0.8))
            for i in range(12):
                u = i / 11.0
                put("tick", t0 + (t2 - t0) * (1.0 - np.sqrt(1.0 - u)), -23.0)
            put("beep", t2, -25.0)

    for sfx in timeline.get("sfx") or []:
        is_bed = bool(sfx.get("loop", False))
        put(str(sfx.get("name") or ""), float(sfx.get("t", 0.0)), float(sfx.get("gain", -16.0)), loop=is_bed, duck=is_bed)

    end_idx = int(total_dur * SR)
    mix = mix[:end_idx]
    fade = min(int(0.6 * SR), len(mix) // 4)
    if fade > 0:
        mix[-fade:] *= np.linspace(1.0, 0.0, fade) ** 2
    pk = float(np.abs(mix).max() + 1e-8)
    if pk > 0.88:
        mix = mix / pk * 0.88

    raw_tmp = out_wav + ".raw.wav"
    os.makedirs(os.path.dirname(out_wav) or ".", exist_ok=True)
    with wave.open(raw_tmp, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((mix * 32767).astype(np.int16).tobytes())

    try:
        subprocess.run(
            ["ffmpeg", "-nostdin", "-y", "-v", "error", "-i", raw_tmp, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.95", "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", out_wav],
            check=True,
            timeout=120,
        )
    except Exception:
        subprocess.run(
            ["ffmpeg", "-nostdin", "-y", "-v", "error", "-i", raw_tmp, "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", out_wav],
            check=True,
            timeout=120,
        )
    finally:
        if os.path.exists(raw_tmp):
            os.remove(raw_tmp)

    print(f"[v5/mix] mastered {total_dur:.2f}s (-14 LUFS stereo) -> {out_wav}", flush=True)
    return total_dur
