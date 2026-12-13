"""CLI: finalize a finished or failed job, clean up chunk MP4s, update Turso, and print summary."""
import argparse
import json
from pathlib import Path
import sys

_ENGINE_DIR = str(Path(__file__).resolve().parent)
if _ENGINE_DIR not in sys.path:
    sys.path.insert(0, _ENGINE_DIR)

import storage
import turso

REQUIRED_RELEASE_ARTIFACTS = ("final.mp4", "thumb.png", "captions.srt", "metadata.json")


def finalize_job(job_id: str, status: str, *, db=None, storage_client=None) -> dict:
    db = db or turso.conn()
    storage_client = storage_client or storage.GitHubReleaseStorage()

    jobs = db.execute("SELECT * FROM jobs WHERE id = ?", [job_id])
    if not jobs:
        raise ValueError(f"Job not found: {job_id}")
    job = dict(jobs[0])
    tag = f"job-{job_id}"

    if str(status).lower() == "success":
        missing = []
        for fname in REQUIRED_RELEASE_ARTIFACTS:
            try:
                storage_client.get_signed_url(tag, fname)
            except Exception:
                missing.append(fname)
        if missing:
            err = f"Missing required release artifacts for {tag}: {missing}"
            db.batch([
                (
                    "UPDATE jobs SET state = 'failed', last_error = ?, lock_owner = NULL, lock_until = NULL, updated_at = datetime('now') WHERE id = ?",
                    [err, job_id],
                ),
                ("UPDATE slots SET status = 'failed' WHERE id = ?", [job["slot_id"]]),
                ("INSERT INTO alerts(job_id, level, message) VALUES(?, 'error', ?)", [job_id, err]),
            ])
            raise RuntimeError(err)

        # Delete temporary chunk_*.mp4 assets from private storage to keep footprint minimal
        chunk_rows = db.execute("SELECT chunk FROM chunks WHERE job_id = ? ORDER BY chunk ASC", [job_id])
        deleted_chunks = 0
        for row in chunk_rows:
            if storage_client.delete(tag, f"chunk_{int(row['chunk'])}.mp4"):
                deleted_chunks += 1

        db.batch([
            (
                "UPDATE jobs SET state = 'ready', lock_owner = NULL, lock_until = NULL, updated_at = datetime('now') WHERE id = ?",
                [job_id],
            ),
            ("UPDATE slots SET status = 'ready' WHERE id = ?", [job["slot_id"]]),
        ])

        topic_obj = {}
        try:
            topic_obj = json.loads(job.get("topic_json") or "{}")
        except Exception:
            pass
        qc_obj = {}
        try:
            qc_obj = json.loads(job.get("qc_report_json") or "{}")
        except Exception:
            pass
        asset_rows = db.execute("SELECT bytes FROM assets WHERE id = ?", [f"{job_id}:final_mp4"])
        mp4_bytes = int(asset_rows[0]["bytes"]) if asset_rows and asset_rows[0].get("bytes") else 0
        det = qc_obj.get("deterministic") or {}

        summary = {
            "job_id": job_id,
            "state": "ready",
            "release_tag": tag,
            "topic": topic_obj.get("topic", ""),
            "duration_s": det.get("duration_s", 0),
            "final_mp4_mb": round(mp4_bytes / (1024 * 1024), 2),
            "chunks_count": len(chunk_rows),
            "chunks_deleted": deleted_chunks,
            "qc_score": qc_obj.get("score"),
            "qc_gate": qc_obj.get("gate"),
            "router_ratio_spent": round(float(job.get("router_ratio_spent") or 0.0), 4),
        }
        print("=== PRODUCTION JOB READY ===", flush=True)
        for k, v in summary.items():
            print(f"  {k}: {v}", flush=True)
        return summary

    # Failure handling
    err_msg = job.get("last_error") or f"Workflow finished with status={status}"
    db.batch([
        (
            "UPDATE jobs SET state = 'failed', last_error = ?, lock_owner = NULL, lock_until = NULL, updated_at = datetime('now') WHERE id = ?",
            [str(err_msg)[:400], job_id],
        ),
        ("UPDATE slots SET status = 'failed' WHERE id = ?", [job["slot_id"]]),
        ("INSERT INTO alerts(job_id, level, message) VALUES(?, 'error', ?)", [job_id, f"Production failed ({status}): {str(err_msg)[:300]}"]),
    ])
    print(f"=== PRODUCTION JOB FAILED === job_id={job_id} status={status} err={err_msg}", flush=True)
    return {"job_id": job_id, "state": "failed", "status": status}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Finalize production job and clean up chunk files.")
    parser.add_argument("--job", required=True, help="Job ID")
    parser.add_argument("--status", required=True, help="GitHub job.status (success|failure|cancelled)")
    ns = parser.parse_args(argv)
    finalize_job(ns.job, ns.status)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
