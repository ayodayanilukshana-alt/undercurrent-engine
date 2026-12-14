#!/usr/bin/env python3
"""Procedural 48kHz mono documentary SFX pack (VintageDossier + Kreelux foley suite, zero external downloads)."""
from __future__ import annotations
import os, sys, wave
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
    n = min(int(0.003 * SR), len(x) // 4)
    if n > 0:
        x[:n] *= np.linspace(0, 1, n)
        x[-n:] *= np.linspace(1, 0, n)
    path = os.path.join(out_dir, f"{name}.wav")
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())


def generate_sfx_pack(out_dir: str) -> list[str]:
    os.makedirs(out_dir, exist_ok=True)
    rng = np.random.default_rng(17)

    for i in range(4):
        x = _t(0.09)
        body = 900 + 300 * (i / 3.0)
        clack = _bp(rng.standard_normal(len(x)), 1500, 7000) * np.exp(-x * 120)
        thud = np.sin(2 * np.pi * body * x) * np.exp(-x * 90) * 0.5 + np.sin(2 * np.pi * 180 * x) * np.exp(-x * 60) * 0.6
        _save(out_dir, f"key{i}", clack + thud)

    x = _t(0.7)
    zz = _bp(rng.standard_normal(len(x)), 800, 4000) * (np.sin(2 * np.pi * 38 * x) > 0.2) * np.exp(-x * 3) * 0.5
    bell = (np.sin(2 * np.pi * 2093 * x) + 0.5 * np.sin(2 * np.pi * 4186 * x)) * np.exp(-x * 6)
    _save(out_dir, "carriage", bell * 0.9 + zz)

    x = _t(0.45)
    n = _bp(rng.standard_normal(len(x)), 1200, 9000)
    _save(out_dir, "paper", n * np.sin(np.pi * np.clip(x / 0.45, 0, 1)) ** 2 * (1 + 0.3 * np.sin(2 * np.pi * 23 * x)))

    x = _t(0.36)
    n = rng.standard_normal(len(x))
    y = np.concatenate([_bp(seg, 280 + 480 * i, 1400 + 1500 * i) for i, seg in enumerate(np.array_split(n, 5))])
    _save(out_dir, "whip", y * np.sin(np.pi * np.clip(x / 0.36, 0, 1)) ** 3)

    x = _t(1.8)
    f = 42 + 68 * np.exp(-x * 15)
    ph = 2 * np.pi * np.cumsum(f) / SR
    boom = (
        np.sin(ph) * np.exp(-x * 2.4)
        + 0.7 * _bp(rng.standard_normal(len(x)), 40, 800) * np.exp(-x * 3.0)
        + 0.45 * _bp(rng.standard_normal(len(x)), 800, 4500) * np.exp(-x * 24)
    )
    _save(out_dir, "boom", boom)

    x = _t(0.45)
    f = 70 + 160 * np.exp(-x * 40)
    ph = 2 * np.pi * np.cumsum(f) / SR
    _save(out_dir, "stamp", np.sin(ph) * np.exp(-x * 14) + 0.7 * _bp(rng.standard_normal(len(x)), 300, 3000) * np.exp(-x * 60))

    x = _t(0.5)
    m = 0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 7 * x))
    _save(out_dir, "pen", _bp(rng.standard_normal(len(x)), 2400, 8000) * m * np.sin(np.pi * x / 0.5) ** 0.6)

    x = _t(0.45)
    f = 600 + 900 * x / 0.45
    ph = 2 * np.pi * np.cumsum(f) / SR
    _save(out_dir, "string", 0.25 * np.sin(ph) * np.sin(np.pi * x / 0.45) + _bp(rng.standard_normal(len(x)), 3000, 9000) * np.sin(np.pi * x / 0.45) * 0.6)

    x = _t(0.12)
    _save(out_dir, "pin", np.sin(2 * np.pi * 3100 * x) * np.exp(-x * 70) + _bp(rng.standard_normal(len(x)), 2000, 8000) * np.exp(-x * 200))

    x = _t(0.16)
    c1 = _bp(rng.standard_normal(len(x)), 1800, 9000) * np.exp(-x * 110)
    c2 = np.roll(c1, int(0.055 * SR)) * 0.75
    c2[:int(0.055 * SR)] = 0
    _save(out_dir, "shutter", c1 + c2)

    x = _t(0.05)
    _save(out_dir, "tick", np.sign(np.sin(2 * np.pi * 1600 * x)) * np.exp(-x * 90))
    x = _t(0.12)
    _save(out_dir, "beep", np.sin(2 * np.pi * 1320 * x) * np.exp(-x * 25))

    x = _t(4.0)
    clat = np.zeros_like(x)
    step = int(SR / 18)
    for i in range(0, len(x) - 400, step):
        clat[i:i + 400] += _bp(rng.standard_normal(400), 1500, 6000) * np.exp(-np.arange(400) / 60) * (0.7 + 0.3 * rng.random())
    hum = 0.14 * np.sin(2 * np.pi * 55 * x) + 0.06 * _bp(rng.standard_normal(len(x)), 100, 1800)
    _save(out_dir, "projector", clat + hum)

    x = _t(8.0)
    drone = (
        0.38 * np.sin(2 * np.pi * 65.41 * x)
        + 0.26 * np.sin(2 * np.pi * 98.00 * x)
        + 0.16 * np.sin(2 * np.pi * 155.56 * x) * (0.65 + 0.35 * np.sin(2 * np.pi * 0.25 * x))
        + 0.10 * np.sin(2 * np.pi * 196.00 * x) * (0.5 + 0.5 * np.cos(2 * np.pi * 0.125 * x))
    )
    pulse = np.zeros_like(x)
    for beat in range(16):
        idx = int(beat * 0.5 * SR)
        seg = np.arange(min(2200, len(x) - idx)) / SR
        amp = 0.22 if beat % 4 == 0 else 0.11
        pulse[idx:idx + len(seg)] += amp * np.sin(2 * np.pi * 110 * seg) * np.exp(-seg * 45)
    air = _bp(rng.standard_normal(len(x)), 120, 900) * 0.08
    _save(out_dir, "underscore", _bp(drone, 45, 700) + pulse + air)

    x = _t(0.55)
    _save(out_dir, "flash", _bp(rng.standard_normal(len(x)), 500, 8000) * (x / 0.55) ** 2.4)

    x = _t(2.0)
    chug = np.zeros_like(x)
    step = int(SR / 6)
    for i in range(0, len(x) - 1200, step):
        chug[i:i + 1200] += _bp(rng.standard_normal(1200), 250, 2200) * np.exp(-np.arange(1200) / 380)
    rum = _bp(rng.standard_normal(len(x)), 40, 180) * 0.9
    _save(out_dir, "train", (chug * 0.7 + rum) * np.sin(np.pi * x / 2.0) ** 0.7)

    x = _t(1.6)
    f0 = 95 * (1 + 0.04 * np.tanh((0.8 - x) * 3))
    ph = 2 * np.pi * np.cumsum(f0) / SR
    _save(out_dir, "plane", _bp(np.sign(np.sin(ph)) * 0.4 + np.sin(2 * ph) * 0.3 + 0.3 * _bp(rng.standard_normal(len(x)), 200, 1500), 60, 3000) * np.sin(np.pi * x / 1.6) ** 1.4)

    x = _t(1.4)
    rum = _bp(rng.standard_normal(len(x)), 30, 180) * 1.4
    _save(out_dir, "tank", rum * np.sin(np.pi * x / 1.4) ** 0.8)

    x = _t(0.7)
    f = 60 + 140 * np.exp(-x * 25)
    ph = 2 * np.pi * np.cumsum(f) / SR
    _save(out_dir, "burst", np.sin(ph) * np.exp(-x * 6) + 0.6 * _bp(rng.standard_normal(len(x)), 300, 6000) * np.exp(-x * 9))

    files = sorted(os.listdir(out_dir))
    print(f"[v4/sfx] generated {len(files)} SFX wavs -> {out_dir}", flush=True)
    return files


if __name__ == "__main__":
    generate_sfx_pack(sys.argv[1] if len(sys.argv) > 1 else "out/sfx")
