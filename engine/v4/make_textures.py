#!/usr/bin/env python3
"""Generate procedural look-matched desk, paper, mapplate, and 4 film-grain tiles."""
from __future__ import annotations
import argparse, os
import numpy as np
from PIL import Image

LOOK_DESK_RGB = {
    "vintage_dossier": ((14, 11, 9), (52, 42, 33)),
    "noir_3d_archive": ((8, 9, 13), (28, 31, 42)),
    "tactical_atlas": ((8, 17, 23), (24, 44, 58)),
    "editorial_cinema": ((20, 17, 14), (58, 49, 39)),
}


def _fbm(rng: np.random.Generator, w: int, h: int, octaves: int = 6, base: int = 4) -> np.ndarray:
    out = np.zeros((h, w), np.float32)
    amp = 1.0
    tot = 0.0
    for o in range(octaves):
        n = base * (2 ** o)
        g = rng.random((n + 1, int(n * w / h) + 2)).astype(np.float32)
        up = (
            np.asarray(
                Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC),
                np.float32,
            )
            / 255.0
        )
        out += amp * up
        tot += amp
        amp *= 0.55
    out /= tot
    return (out - out.min()) / (out.max() - out.min() + 1e-8)


def _tint(v: np.ndarray, dark: tuple[int, int, int], light: tuple[int, int, int]) -> np.ndarray:
    vv = v[..., None]
    return (np.array(dark) * (1.0 - vv) + np.array(light) * vv).clip(0, 255).astype(np.uint8)


def generate_textures(pub_dir: str, look: str = "vintage_dossier", seed: int = 7) -> dict[str, object]:
    os.makedirs(pub_dir, exist_ok=True)
    rng = np.random.default_rng(seed)
    dark, light = LOOK_DESK_RGB.get(look, LOOK_DESK_RGB["vintage_dossier"])

    desk_path = os.path.join(pub_dir, "desk.jpg")
    paper_path = os.path.join(pub_dir, "paper.jpg")
    map_path = os.path.join(pub_dir, "mapplate.jpg")

    Image.fromarray(_tint(_fbm(rng, 1920, 1080) ** 1.3, dark, light)).save(desk_path, quality=92)
    Image.fromarray(_tint(_fbm(rng, 1200, 1200, base=6), (196, 182, 152), (238, 228, 206))).save(paper_path, quality=92)
    Image.fromarray(_tint(_fbm(rng, 2560, 1440, base=3), (118, 102, 76), (178, 160, 122))).save(map_path, quality=90)

    grains = []
    for i in range(4):
        gp = os.path.join(pub_dir, f"grain{i}.png")
        arr = rng.normal(128, 36, (540, 960)).clip(0, 255).astype(np.uint8)
        Image.fromarray(arr).resize((1920, 1080), Image.NEAREST).save(gp)
        grains.append(gp)

    print(f"[v4/textures] generated for look={look} seed={seed} -> {pub_dir}", flush=True)
    return {"desk": desk_path, "paper": paper_path, "mapplate": map_path, "grains": grains}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("pub_dir")
    ap.add_argument("--look", default="vintage_dossier")
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()
    generate_textures(args.pub_dir, args.look, args.seed)
