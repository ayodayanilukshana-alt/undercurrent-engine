#!/usr/bin/env python3
"""Render a 4x3 timestamped approval contact sheet from an MP4 for rapid visual QC."""
from __future__ import annotations
import argparse, glob, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from engine.v4.mix_v4 import probe_duration


def make_contact_sheet(video_path: str, out_jpg: str, cols: int = 4, rows: int = 3, tile_w: int = 480) -> str:
    dur = max(1.0, probe_duration(video_path))
    total_tiles = cols * rows
    fps = total_tiles / dur
    tmp = tempfile.mkdtemp(prefix="v4_qc_")
    subprocess.run(
        [
            "ffmpeg", "-nostdin", "-y", "-v", "error", "-i", video_path,
            "-vf", f"fps={fps:.4f},scale={tile_w}:-1",
            os.path.join(tmp, "f%04d.png"),
        ],
        check=True,
        timeout=120,
    )
    frames = sorted(glob.glob(os.path.join(tmp, "f*.png")))[:total_tiles]
    if not frames:
        raise RuntimeError(f"No frames extracted from {video_path}")

    ims = [Image.open(p) for p in frames]
    w, h = ims[0].size
    sheet = Image.new("RGB", (cols * w, rows * h), (12, 12, 14))
    draw = ImageDraw.Draw(sheet)
    for idx, im in enumerate(ims):
        x = (idx % cols) * w
        y = (idx // cols) * h
        sheet.paste(im, (x, y))
        ts = (idx + 0.5) * (dur / len(ims))
        draw.rectangle((x + 6, y + 6, x + 98, y + 28), fill=(12, 12, 14))
        draw.text((x + 12, y + 10), f"{ts:06.2f}s", fill=(255, 224, 90))

    os.makedirs(os.path.dirname(out_jpg) or ".", exist_ok=True)
    sheet.save(out_jpg, quality=86)
    print(f"[v4/qc] contact sheet ({len(ims)} frames) -> {out_jpg}", flush=True)
    return out_jpg


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("out_jpg")
    a = ap.parse_args()
    make_contact_sheet(a.video, a.out_jpg)
