"""Render labeled 3x4 (4 cols x 3 rows) approval contact sheets from video or still frames."""
import argparse
from pathlib import Path
import subprocess
import tempfile
from PIL import Image, ImageDraw


def frames_to_contact_sheet(
    frame_paths: list[Path],
    out_path: str | Path,
    *,
    cols: int = 4,
    rows: int = 3,
    timestamps: list[float] | None = None,
    tile_w: int = 480,
) -> Path:
    if not frame_paths:
        raise ValueError("No frames supplied for contact sheet")
    per_sheet = cols * rows
    ims = []
    for p in frame_paths[:per_sheet]:
        with Image.open(p) as raw:
            im = raw.convert("RGB")
            if im.width != tile_w:
                th = max(1, round(im.height * tile_w / im.width))
                im = im.resize((tile_w, th), Image.Resampling.LANCZOS)
            ims.append(im)

    tw, th = ims[0].size
    sheet = Image.new("RGB", (cols * tw, rows * th), (10, 12, 16))
    draw = ImageDraw.Draw(sheet)
    for k, im in enumerate(ims):
        x = (k % cols) * tw
        y = (k // cols) * th
        sheet.paste(im, (x, y))
        ts = timestamps[k] if timestamps and k < len(timestamps) else float(k)
        draw.rectangle([x + 6, y + 6, x + 114, y + 30], fill=(10, 12, 16))
        draw.text((x + 12, y + 12), f"{ts:06.2f}s", fill=(255, 214, 10))

    dest = Path(out_path)
    dest.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(dest, format="JPEG", quality=84)
    return dest


def make_contact_sheet(
    video_path: str | Path,
    out_dir: str | Path,
    *,
    fps: float = 0.25,
    cols: int = 4,
    rows: int = 3,
    start: float = 0.0,
    end: float = 0.0,
    width: int = 480,
    prefix: str = "sheet",
) -> list[Path]:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="cs_") as td:
        tmp_dir = Path(td)
        cmd = ["ffmpeg", "-nostdin", "-y", "-v", "error", "-ss", str(start)]
        if end > start:
            cmd.extend(["-to", str(end)])
        cmd.extend(["-i", str(video_path), "-vf", f"fps={fps},scale={width}:-1", str(tmp_dir / "f%05d.png")])
        subprocess.run(cmd, check=True, timeout=180)
        frames = sorted(tmp_dir.glob("f*.png"))
        if not frames:
            raise RuntimeError(f"No frames extracted from {video_path}")

        per_sheet = cols * rows
        sheets: list[Path] = []
        for idx, offset in enumerate(range(0, len(frames), per_sheet)):
            batch = frames[offset : offset + per_sheet]
            ts_list = [start + (offset + k) / max(0.01, fps) for k in range(len(batch))]
            sp = out / f"{prefix}_{idx:02d}.jpg"
            frames_to_contact_sheet(batch, sp, cols=cols, rows=rows, timestamps=ts_list, tile_w=width)
            sheets.append(sp)

        if sheets:
            # Also save convenience root copy contact_sheet.jpg next to out_dir/.. or out_dir
            convenience = out.parent / "contact_sheet.jpg"
            convenience.write_bytes(sheets[0].read_bytes())
        return sheets


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Extract 3x4 labeled contact sheets from MP4.")
    ap.add_argument("video")
    ap.add_argument("out_dir")
    ap.add_argument("--fps", type=float, default=0.25)
    ap.add_argument("--cols", type=int, default=4)
    ap.add_argument("--rows", type=int, default=3)
    ap.add_argument("--start", type=float, default=0.0)
    ap.add_argument("--end", type=float, default=0.0)
    ap.add_argument("--w", type=int, default=480)
    ap.add_argument("--prefix", default="sheet")
    ns = ap.parse_args(argv)
    sheets = make_contact_sheet(
        ns.video,
        ns.out_dir,
        fps=ns.fps,
        cols=ns.cols,
        rows=ns.rows,
        start=ns.start,
        end=ns.end,
        width=ns.w,
        prefix=ns.prefix,
    )
    print(f"generated {len(sheets)} contact sheet(s) -> {ns.out_dir}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
