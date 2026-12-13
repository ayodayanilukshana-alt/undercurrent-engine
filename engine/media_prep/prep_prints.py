"""Prepare fetched archival photos into aged monochrome or warm-graded documentary prints."""
import argparse
from pathlib import Path
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter, ImageOps


def prep_print(
    src_path: str | Path,
    dst_path: str | Path,
    *,
    long_edge: int = 1500,
    color: bool = False,
    look: str = "vintage_dossier",
) -> dict:
    src = Path(src_path)
    dst = Path(dst_path)
    dst.parent.mkdir(parents=True, exist_ok=True)

    with Image.open(src) as orig:
        orig_max = max(orig.size)
        im = ImageOps.exif_transpose(orig)
        im = im.convert("RGB") if color else im.convert("L")
        im = ImageOps.autocontrast(im, cutoff=1)

        scale = long_edge / max(1, max(im.size))
        new_size = (max(64, round(im.width * scale)), max(64, round(im.height * scale)))
        im = im.resize(new_size, Image.Resampling.LANCZOS).filter(
            ImageFilter.UnsharpMask(radius=2, percent=70, threshold=2)
        )

        if color:
            arr = np.asarray(ImageEnhance.Color(im).enhance(0.75), np.float32)
            arr = arr * np.array([1.04, 1.0, 0.9], dtype=np.float32)
            out = Image.fromarray(arr.clip(0, 255).astype(np.uint8))
        else:
            v = np.asarray(im, np.float32)[..., None] / 255.0
            if look == "noir_3d_archive":
                dark = np.array((14, 16, 20), dtype=np.float32)
                light = np.array((236, 234, 228), dtype=np.float32)
            else:
                dark = np.array((24, 19, 14), dtype=np.float32)
                light = np.array((238, 228, 208), dtype=np.float32)
            out = Image.fromarray((dark * (1.0 - v) + light * v).clip(0, 255).astype(np.uint8))

        out.save(dst, format="JPEG", quality=92)
        return {
            "path": str(dst),
            "width": out.width,
            "height": out.height,
            "aspect": round(out.width / max(1, out.height), 4),
            "low_res_warning": orig_max < 800,
        }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Archival print preparation tool.")
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--long", type=int, default=1500)
    ap.add_argument("--color", action="store_true")
    ap.add_argument("--look", default="vintage_dossier")
    ns = ap.parse_args(argv)
    info = prep_print(ns.src, ns.dst, long_edge=ns.long, color=ns.color, look=ns.look)
    print(f"{info['path']} {info['width']}x{info['height']} aspect={info['aspect']:.4f}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
