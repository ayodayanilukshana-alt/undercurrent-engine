#!/usr/bin/env python3
"""Procedural high-res textures tailored to all 6 UNDERCURRENT V5 Visual Worlds."""
from __future__ import annotations
import os
import numpy as np
from PIL import Image

WORLD_DESK_RGB = {
    "magnates_crimson": ((16, 3, 5), (122, 16, 20)),
    "wealth_emerald": ((4, 16, 10), (18, 66, 40)),
    "vintage_dossier": ((14, 11, 9), (52, 42, 33)),
    "noir_3d_archive": ((7, 8, 12), (28, 32, 44)),
    "tactical_atlas": ((7, 16, 23), (22, 48, 66)),
    "editorial_cinema": ((20, 16, 13), (64, 52, 40)),
}


def _fbm(rng: np.random.Generator, w: int, h: int, octaves: int = 6, base: int = 4) -> np.ndarray:
    out = np.zeros((h, w), np.float32)
    amp = 1.0
    tot = 0.0
    for o in range(octaves):
        n = base * (2 ** o)
        g = rng.random((n + 1, int(n * w / h) + 2)).astype(np.float32)
        up = np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255.0
        out += amp * up
        tot += amp
        amp *= 0.55
    out /= tot
    return (out - out.min()) / (out.max() - out.min() + 1e-8)


def _tint(v: np.ndarray, dark: tuple[int, int, int], light: tuple[int, int, int]) -> np.ndarray:
    vv = v[..., None]
    return (np.array(dark) * (1.0 - vv) + np.array(light) * vv).clip(0, 255).astype(np.uint8)


def generate_world_textures(pub_dir: str, world: str = "vintage_dossier", seed: int = 11) -> dict:
    os.makedirs(pub_dir, exist_ok=True)
    rng = np.random.default_rng(seed)
    dark, light = WORLD_DESK_RGB.get(world, WORLD_DESK_RGB["vintage_dossier"])
    gamma = 1.15 if world in ("magnates_crimson", "wealth_emerald") else 1.32

    desk = os.path.join(pub_dir, "desk.jpg")
    paper = os.path.join(pub_dir, "paper.jpg")
    mapplate = os.path.join(pub_dir, "mapplate.jpg")

    Image.fromarray(_tint(_fbm(rng, 1920, 1080) ** gamma, dark, light)).save(desk, quality=92)
    Image.fromarray(_tint(_fbm(rng, 1200, 1200, base=6), (196, 184, 156), (242, 234, 214))).save(paper, quality=92)
    Image.fromarray(_tint(_fbm(rng, 2560, 1440, base=3), (118, 102, 76), (178, 160, 122))).save(mapplate, quality=90)

    for i in range(4):
        arr = rng.normal(128, 36, (540, 960)).clip(0, 255).astype(np.uint8)
        Image.fromarray(arr).resize((1920, 1080), Image.NEAREST).save(os.path.join(pub_dir, f"grain{i}.png"))

    print(f"[v5/textures] world={world} seed={seed} -> {pub_dir}", flush=True)
    return {"desk": desk, "paper": paper, "mapplate": mapplate}
