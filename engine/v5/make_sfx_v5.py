#!/usr/bin/env python3
"""World-specific documentary underscores (6 distinct beds) + 20 crisp 48kHz foley SFX."""
from __future__ import annotations
import os, wave
import numpy as np

SR = 48000


def _t(d: float) -> np.ndarray:
    return np.arange(int(SR * d)) / SR


def _bp(x: np.ndarray, lo: float, hi: float) -> np.ndarray:
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1.0 / SR)
    X[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(X, len(x))


def _save(out_dir: str, name: str, x: np.ndarray) -> None:
    x = x / (np.max(np.abs(x)) + 1e-9) * 0.708
    n = min(int(0.004 * SR), len(x) // 4)
    if n > 0:
        x[:n] *= np.linspace(0, 1, n)
        x[-n:] *= np.linspace(1, 0, n)
    with wave.open(os.path.join(out_dir, f"{name}.wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())


def generate_sfx_v5(out_dir: str) -> list[str]:
    os.makedirs(out_dir, exist_ok=True)
    rng = np.random.default_rng(23)

    # Tactile foley SFX
    for i in range(4):
        x = _t(0.09)
        clack = _bp(rng.standard_normal(len(x)), 1500, 7000) * np.exp(-x * 120)
        thud = np.sin(2 * np.pi * (900 + 280 * i / 3) * x) * np.exp(-x * 90) * 0.5
        _save(out_dir, f"key{i}", clack + thud)

    x = _t(0.65)
    _save(out_dir, "carriage", (np.sin(2 * np.pi * 2093 * x) + 0.5 * np.sin(2 * np.pi * 4186 * x)) * np.exp(-x * 6))
    x = _t(0.42)
    _save(out_dir, "paper", _bp(rng.standard_normal(len(x)), 1200, 8800) * np.sin(np.pi * x / 0.42) ** 2)
    x = _t(0.34)
    n = rng.standard_normal(len(x))
    _save(out_dir, "whip", np.concatenate([_bp(seg, 260 + 480 * i, 1400 + 1500 * i) for i, seg in enumerate(np.array_split(n, 5))]) * np.sin(np.pi * x / 0.34) ** 3)
    x = _t(1.7)
    ph = 2 * np.pi * np.cumsum(40 + 70 * np.exp(-x * 15)) / SR
    _save(out_dir, "boom", np.sin(ph) * np.exp(-x * 2.3) + 0.65 * _bp(rng.standard_normal(len(x)), 40, 800) * np.exp(-x * 3.0))
    x = _t(0.42)
    ph = 2 * np.pi * np.cumsum(70 + 160 * np.exp(-x * 40)) / SR
    _save(out_dir, "stamp", np.sin(ph) * np.exp(-x * 14) + 0.65 * _bp(rng.standard_normal(len(x)), 300, 3000) * np.exp(-x * 60))
    x = _t(0.48)
    _save(out_dir, "pen", _bp(rng.standard_normal(len(x)), 2400, 8000) * (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 7 * x))) * np.sin(np.pi * x / 0.48) ** 0.6)
    x = _t(0.44)
    ph = 2 * np.pi * np.cumsum(600 + 900 * x / 0.44) / SR
    _save(out_dir, "string", 0.25 * np.sin(ph) * np.sin(np.pi * x / 0.44) + _bp(rng.standard_normal(len(x)), 3000, 9000) * np.sin(np.pi * x / 0.44) * 0.6)
    x = _t(0.12)
    _save(out_dir, "pin", np.sin(2 * np.pi * 3100 * x) * np.exp(-x * 70) + _bp(rng.standard_normal(len(x)), 2000, 8000) * np.exp(-x * 200))
    x = _t(0.16)
    c1 = _bp(rng.standard_normal(len(x)), 1800, 9000) * np.exp(-x * 110)
    c2 = np.roll(c1, int(0.055 * SR)) * 0.75
    c2[: int(0.055 * SR)] = 0
    _save(out_dir, "shutter", c1 + c2)
    x = _t(0.05)
    _save(out_dir, "tick", np.sign(np.sin(2 * np.pi * 1600 * x)) * np.exp(-x * 90))
    x = _t(0.12)
    _save(out_dir, "beep", np.sin(2 * np.pi * 1320 * x) * np.exp(-x * 25))
    x = _t(0.55)
    _save(out_dir, "flash", _bp(rng.standard_normal(len(x)), 500, 8000) * (x / 0.55) ** 2.4)
    x = _t(0.30)
    _save(out_dir, "tape_rip", _bp(rng.standard_normal(len(x)), 1600, 7200) * np.sin(np.pi * x / 0.30) ** 1.4)
    x = _t(0.28)
    _save(out_dir, "pop_hit", np.sin(2 * np.pi * (180 + 260 * np.exp(-x * 24)) * x) * np.exp(-x * 18))

    # 6 DISTINCT WORLD AUDIO BEDS (8-second seamless loops!)
    # 1. projector (vintage_dossier)
    x = _t(4.0)
    clat = np.zeros_like(x)
    for i in range(0, len(x) - 400, int(SR / 18)):
        clat[i : i + 400] += _bp(rng.standard_normal(400), 1500, 6000) * np.exp(-np.arange(400) / 60)
    _save(out_dir, "projector", clat + 0.14 * np.sin(2 * np.pi * 55 * x))

    # 2. magnates_pulse (dramatic dark business bass + tension kick pulse)
    x = _t(8.0)
    bass = 0.45 * np.sin(2 * np.pi * 55.0 * x) + 0.25 * np.sin(2 * np.pi * 82.41 * x) + 0.16 * np.sin(2 * np.pi * 130.81 * x) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.25 * x))
    kicks = np.zeros_like(x)
    for b in range(16):
        idx = int(b * 0.5 * SR)
        seg = np.arange(min(6000, len(x) - idx)) / SR
        if b % 2 == 0:
            phk = 2 * np.pi * np.cumsum(46 + 75 * np.exp(-seg * 26)) / SR
            kicks[idx : idx + len(seg)] += 0.42 * np.sin(phk) * np.exp(-seg * 12)
        else:
            kicks[idx : idx + len(seg)] += 0.16 * _bp(rng.standard_normal(len(seg)), 2400, 7000) * np.exp(-seg * 55)
    _save(out_dir, "magnates_pulse", _bp(bass, 38, 420) + kicks)

    # 3. wealth_beat (sleek modern dark-money synth pulse + crisp 16th hi-hat groove)
    x = _t(8.0)
    groove = 0.36 * np.sin(2 * np.pi * 65.41 * x) * (0.7 + 0.3 * np.sin(2 * np.pi * 1.0 * x)) + 0.20 * np.sin(2 * np.pi * 196.0 * x) * (0.5 + 0.5 * np.cos(2 * np.pi * 0.25 * x))
    hats = np.zeros_like(x)
    for b in range(32):
        idx = int(b * 0.25 * SR)
        seg = np.arange(min(1800, len(x) - idx)) / SR
        amp = 0.24 if b % 4 == 0 else 0.10
        hats[idx : idx + len(seg)] += amp * _bp(rng.standard_normal(len(seg)), 4000, 10000) * np.exp(-seg * 70)
    _save(out_dir, "wealth_beat", _bp(groove, 45, 900) + hats)

    # 4. noir_drone (deep Kreelux/Fern ominous dark tension sub-drone)
    x = _t(8.0)
    nd = 0.42 * np.sin(2 * np.pi * 49.0 * x) + 0.28 * np.sin(2 * np.pi * 73.42 * x) + 0.18 * np.sin(2 * np.pi * 116.54 * x) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.125 * x))
    _save(out_dir, "noir_drone", _bp(nd, 35, 500) + _bp(rng.standard_normal(len(x)), 100, 700) * 0.09)

    # 5. tactical_pulse (Johnny Harris crisp radar clock pulse + warm low pad)
    x = _t(8.0)
    pad = 0.32 * np.sin(2 * np.pi * 73.42 * x) + 0.22 * np.sin(2 * np.pi * 110.0 * x) + 0.14 * np.sin(2 * np.pi * 220.0 * x)
    ticks = np.zeros_like(x)
    for b in range(32):
        idx = int(b * 0.25 * SR)
        seg = np.arange(min(1200, len(x) - idx)) / SR
        freq = 1480 if b % 4 == 0 else 980
        ticks[idx : idx + len(seg)] += (0.20 if b % 4 == 0 else 0.09) * np.sin(2 * np.pi * freq * seg) * np.exp(-seg * 75)
    _save(out_dir, "tactical_pulse", _bp(pad, 50, 650) + ticks)

    # 6. editorial_warm (warm documentary piano-like harmonic swells)
    x = _t(8.0)
    chords = np.zeros_like(x)
    for ci, freqs in enumerate([(130.81, 196.0, 246.94), (110.0, 164.81, 220.0), (146.83, 220.0, 261.63), (98.0, 146.83, 196.0)]):
        idx = int(ci * 2.0 * SR)
        seg = np.arange(min(int(2.0 * SR), len(x) - idx)) / SR
        env = np.sin(np.pi * seg / 2.0) ** 0.7 * np.exp(-seg * 0.45)
        for frq in freqs:
            chords[idx : idx + len(seg)] += 0.22 * np.sin(2 * np.pi * frq * seg) * env
    _save(out_dir, "editorial_warm", _bp(chords, 70, 1200))

    files = sorted(os.listdir(out_dir))
    print(f"[v5/sfx] generated {len(files)} SFX + 6 world audio beds -> {out_dir}", flush=True)
    return files
