#!/usr/bin/env python3
"""Archival print treatment: unifies mixed-source photos into one cohesive look + reports exact aspect ratio."""
from __future__ import annotations
import argparse
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter, ImageOps


def prep_print(src: str, dst: str, look: str = "vintage_dossier", long_side: int = 1500, color: bool = False) -> dict:
    im = Image.open(src)
    im = ImageOps.exif_transpose(im)
    orig_w, orig_h = im.size
    use_color = color or look in ("tactical_atlas",)
    im = im.convert("RGB") if use_color else im.convert("L")
    im = ImageOps.autocontrast(im, cutoff=1)

    scale = long_side / max(im.size)
    new_w = max(64, round(im.width * scale))
    new_h = max(64, round(im.height * scale))
    im = im.resize((new_w, new_h), Image.LANCZOS).filter(
        ImageFilter.UnsharpMask(radius=1.8, percent=68, threshold=2)
    )

    if use_color:
        arr = np.asarray(ImageEnhance.Color(im).enhance(0.68), np.float32)
        tint = np.array([0.92, 1.0, 1.08]) if look == "tactical_atlas" else np.array([1.04, 1.0, 0.90])
        out = Image.fromarray((arr * tint).clip(0, 255).astype(np.uint8))
    else:
        v = np.asarray(im, np.float32)[..., None] / 255.0
        if look == "noir_3d_archive":
            dark, light = np.array((16, 17, 20)), np.array((232, 229, 222))
        elif look == "editorial_cinema":
            dark, light = np.array((26, 22, 18)), np.array((244, 236, 220))
        else:
            dark, light = np.array((24, 19, 14)), np.array((238, 228, 208))
        out = Image.fromarray((dark * (1.0 - v) + light * v).clip(0, 255).astype(np.uint8))

    out.save(dst, quality=92)
    aspect = round(out.width / out.height, 4)
    return {
        "path": dst,
        "width": out.width,
        "height": out.height,
        "aspect": aspect,
        "low_res_warn": max(orig_w, orig_h) < 700,
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--look", default="vintage_dossier")
    ap.add_argument("--long", type=int, default=1500)
    ap.add_argument("--color", action="store_true")
    a = ap.parse_args()
    info = prep_print(a.src, a.dst, a.look, a.long, a.color)
    print(f"[v4/prep_prints] {info}", flush=True)
