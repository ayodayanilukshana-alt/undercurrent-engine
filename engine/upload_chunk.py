"""CLI: upload rendered chunk_<N>.mp4 to storage with SHA256 and mark chunks row done."""
import argparse
import hashlib
from pathlib import Path
import sys

_ENGINE_DIR = str(Path(__file__).resolve().parent)
if _ENGINE_DIR not in sys.path:
    sys.path.insert(0, _ENGINE_DIR)

import storage
import turso


def upload_chunk(
    job_id: str,
    chunk: int,
    file_path: str | Path,
    *,
    db=None,
    storage_client=None,
) -> dict:
    src = Path(file_path)
    if not src.is_file() or src.stat().st_size == 0:
        raise FileNotFoundError(f"Rendered chunk missing or empty: {src}")

    db = db or turso.conn()
    storage_client = storage_client or storage.GitHubReleaseStorage()

    data = src.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    tag = f"job-{job_id}"
    remote_name = f"chunk_{chunk}.mp4"
    storage_key = f"{tag}/{remote_name}"

    storage_client.put(tag, remote_name, src)
    db.batch([
        (
            "UPDATE chunks SET status = 'done', artifact_key = ?, sha256 = ?, attempts = COALESCE(attempts, 0) + 1 "
            "WHERE job_id = ? AND chunk = ?",
            [storage_key, digest, job_id, int(chunk)],
        ),
        (
            "INSERT OR REPLACE INTO assets(id, job_id, kind, storage, storage_key, bytes, sha256) VALUES(?,?,?,?,?,?,?)",
            [f"{job_id}:chunk_{chunk}", job_id, f"chunk_{chunk}", "github_releases", storage_key, len(data), digest],
        ),
    ])
    return {"job_id": job_id, "chunk": int(chunk), "storage_key": storage_key, "bytes": len(data), "sha256": digest}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Upload rendered MP4 chunk and update Turso.")
    parser.add_argument("--job", required=True, help="Job ID")
    parser.add_argument("--chunk", required=True, type=int, help="Chunk index")
    parser.add_argument("--file", required=True, help="Path to chunk MP4")
    ns = parser.parse_args(argv)
    res = upload_chunk(ns.job, ns.chunk, ns.file)
    print(f"Uploaded chunk {res['chunk']} -> {res['storage_key']} ({res['bytes']} bytes, sha256={res['sha256'][:12]})", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
