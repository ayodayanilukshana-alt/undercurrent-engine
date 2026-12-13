"""CLI: fetch scenes.json, media_pack.zip, and channel Style DNA into work/props.json for Remotion render."""
import argparse
import json
from pathlib import Path
import shutil
import sys
import zipfile

_ENGINE_DIR = str(Path(__file__).resolve().parent)
if _ENGINE_DIR not in sys.path:
    sys.path.insert(0, _ENGINE_DIR)

from stages.common import resolve_style_dna
import storage
import turso


def fetch_job_inputs(
    job_id: str,
    *,
    db=None,
    storage_client=None,
    root_dir: Path | None = None,
) -> Path:
    db = db or turso.conn()
    storage_client = storage_client or storage.GitHubReleaseStorage()
    root = Path(root_dir) if root_dir else Path(__file__).resolve().parent.parent

    jobs = db.execute("SELECT * FROM jobs WHERE id = ?", [job_id])
    if not jobs:
        raise ValueError(f"Job not found: {job_id}")
    job = dict(jobs[0])
    channels = db.execute("SELECT * FROM channels WHERE id = ?", [job["channel_id"]])
    if not channels:
        raise ValueError(f"Channel not found: {job['channel_id']}")
    channel = dict(channels[0])

    tag = f"job-{job_id}"
    work_dir = root / "work"
    work_dir.mkdir(parents=True, exist_ok=True)
    scenes_path = work_dir / "scenes.json"
    storage_client.download(tag, "scenes.json", scenes_path)
    scenes_data = json.loads(scenes_path.read_text(encoding="utf-8"))

    # Extract archival imagery into remotion/public/job_media/ for Remotion staticFile()
    public_media = root / "remotion" / "public" / "job_media"
    shutil.rmtree(public_media, ignore_errors=True)
    public_media.mkdir(parents=True, exist_ok=True)
    media_zip = work_dir / "media_pack.zip"
    try:
        storage_client.download(tag, "media_pack.zip", media_zip)
        with zipfile.ZipFile(media_zip, "r") as zf:
            zf.extractall(public_media)
    except FileNotFoundError:
        pass

    # Normalize imageUrl paths cleanly relative to remotion/public/
    for sc in scenes_data.get("scenes") or []:
        props = sc.get("props") or {}
        img = str(props.get("imageUrl") or "").strip()
        if img and not img.startswith(("job_media/", "media/", "data:", "/")):
            props["imageUrl"] = f"job_media/{Path(img).name}"

    style_dna = resolve_style_dna(db, channel)
    props_path = work_dir / "props.json"
    props_doc = {"style_dna": style_dna, "scenes_data": scenes_data}
    props_path.write_text(json.dumps(props_doc, ensure_ascii=False, indent=2), encoding="utf-8")

    # Also ensure out/ exists for Remotion chunk output
    (root / "out").mkdir(parents=True, exist_ok=True)
    return props_path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Download job inputs and prepare work/props.json.")
    parser.add_argument("--job", required=True, help="Job ID")
    ns = parser.parse_args(argv)
    out = fetch_job_inputs(ns.job)
    print(f"Prepared {out}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
