"""Create a test slot and queued job in Turso for manual/CI pipeline validation."""
import argparse
import datetime
from pathlib import Path
import sys
import uuid

_ENGINE_DIR = str(Path(__file__).resolve().parent)
if _ENGINE_DIR not in sys.path:
    sys.path.insert(0, _ENGINE_DIR)

import turso


def create_test_job(channel_slug: str, mode: str = "zero_spend", db=None) -> str:
    if mode not in ("zero_spend", "quality"):
        raise ValueError(f"Invalid mode: {mode}")
    db = db or turso.conn()
    channels = db.execute("SELECT id, slug FROM channels WHERE slug = ?", [channel_slug])
    if not channels:
        raise ValueError(f"Channel not found: {channel_slug}")
    channel_id = channels[0]["id"]

    now = datetime.datetime.now(datetime.timezone.utc)
    publish_at = (now + datetime.timedelta(hours=4)).isoformat()
    ready_by = (now + datetime.timedelta(hours=3)).isoformat()
    launch_at = now.isoformat()

    slot_id = str(uuid.uuid4())
    job_id = str(uuid.uuid4())

    db.batch([
        ("UPDATE channels SET mode = ? WHERE id = ?", [mode, channel_id]),
        (
            "INSERT INTO slots(id, channel_id, publish_at, ready_by, launch_at, status) VALUES(?,?,?,?,?,'queued')",
            [slot_id, channel_id, publish_at, ready_by, launch_at],
        ),
        (
            "INSERT INTO jobs(id, slot_id, channel_id, state, attempt) VALUES(?,?,?,'queued',0)",
            [job_id, slot_id, channel_id],
        ),
    ])
    return job_id


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Create a test slot + queued job in Turso.")
    parser.add_argument("--channel", default="the-quiet-standard", help="Channel slug")
    parser.add_argument("--mode", default="zero_spend", choices=["zero_spend", "quality"])
    ns = parser.parse_args(argv)
    job_id = create_test_job(ns.channel, ns.mode)
    print(job_id)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
