"""CLI: plan parallel Remotion render chunks for a job and upsert chunks rows in Turso."""
import argparse
import json
from pathlib import Path
import sys
import tempfile

_ENGINE_DIR = str(Path(__file__).resolve().parent)
if _ENGINE_DIR not in sys.path:
    sys.path.insert(0, _ENGINE_DIR)

import render_planner
import storage
import turso


def plan_job_chunks(job_id: str, *, db=None, storage_client=None, target_chunk_s: float = 75.0) -> list[dict]:
    db = db or turso.conn()
    storage_client = storage_client or storage.GitHubReleaseStorage()

    jobs = db.execute("SELECT * FROM jobs WHERE id = ?", [job_id])
    if not jobs:
        raise ValueError(f"Job not found: {job_id}")

    tag = f"job-{job_id}"
    with tempfile.TemporaryDirectory(prefix="plan_") as td:
        scenes_path = Path(td) / "scenes.json"
        storage_client.download(tag, "scenes.json", scenes_path)
        scenes_doc = json.loads(scenes_path.read_text(encoding="utf-8"))

    raw_scenes = scenes_doc.get("scenes") or []
    planner_scenes = [
        render_planner.Scene(
            id=str(s["id"]),
            start_s=float(s["start_s"]),
            end_s=float(s["end_s"]),
            weight=str(s.get("weight") or "standard"),
            chapter=int(s.get("chapter") or 0),
        )
        for s in raw_scenes
    ]
    plan = render_planner.plan_chunks(planner_scenes, target_chunk_s=target_chunk_s)
    video_min = max(0.1, float(raw_scenes[-1]["end_s"]) / 60.0)
    proof = render_planner.check(plan, video_min)
    print(f"[render_planner] job={job_id} chunks={len(plan)} proof={proof}", file=sys.stderr, flush=True)

    stmts = []
    for c in plan:
        stmts.append((
            "INSERT OR REPLACE INTO chunks(job_id, chunk, frame_start, frame_end, status, attempts) VALUES(?,?,?,?, 'pending', 0)",
            [job_id, int(c["chunk"]), int(c["frame_start"]), int(c["frame_end"])],
        ))
    db.batch(stmts)

    return [
        {"chunk": int(c["chunk"]), "frame_start": int(c["frame_start"]), "frame_end": int(c["frame_end"])}
        for c in plan
    ]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Plan render chunks and output JSON matrix array.")
    parser.add_argument("--job", required=True, help="Job ID")
    parser.add_argument("--target-chunk-s", type=float, default=75.0)
    ns = parser.parse_args(argv)
    matrix = plan_job_chunks(ns.job, target_chunk_s=ns.target_chunk_s)
    print(json.dumps(matrix))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
