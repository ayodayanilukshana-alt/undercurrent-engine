"""Resumable state machine runner for UNDERCURRENT pipeline stages."""
import argparse
import datetime
import json
import os
from pathlib import Path
import socket
import sys
import time

_ENGINE_DIR = str(Path(__file__).resolve().parent)
if _ENGINE_DIR not in sys.path:
    sys.path.insert(0, _ENGINE_DIR)

from llm_router import LLMRouter
from stages import package, qc, research, scenes, script, stitch, topic, tts, verify
from stages.common import StageContext, ts_log
import storage
import turso

STAGE_ORDER = ["topic", "research", "verify", "script", "tts", "scenes", "render", "stitch", "qc", "package"]
STAGE_REGISTRY = {
    "topic": topic,
    "research": research,
    "verify": verify,
    "script": script,
    "tts": tts,
    "scenes": scenes,
    "stitch": stitch,
    "qc": qc,
    "package": package,
}
ALLOWED_JOB_KEY_COLS = {
    "topic_json",
    "claim_ledger_key",
    "script_key",
    "scenes_key",
    "mp4_key",
    "thumb_key",
    "srt_key",
    "metadata_json",
    "qc_report_json",
}
LOCK_TTL_MINUTES = 45
MAX_VERIFY_LOOPS = 2


def _utcnow() -> datetime.datetime:
    return datetime.datetime.now(datetime.timezone.utc)


def _acquire_lock(db, job: dict, owner: str) -> None:
    now = _utcnow()
    cur_owner = job.get("lock_owner")
    cur_until = job.get("lock_until")
    if cur_owner and cur_owner != owner and cur_until:
        try:
            until_dt = datetime.datetime.fromisoformat(str(cur_until).replace("Z", "+00:00"))
            if until_dt > now:
                raise RuntimeError(f"Job {job['id']} is locked by {cur_owner} until {cur_until}")
        except ValueError:
            pass
    until = (now + datetime.timedelta(minutes=LOCK_TTL_MINUTES)).isoformat()
    run_id = os.getenv("GITHUB_RUN_ID", "")
    db.execute(
        "UPDATE jobs SET lock_owner = ?, lock_until = ?, run_id = ?, updated_at = datetime('now') WHERE id = ?",
        [owner, until, run_id, job["id"]],
    )


def _release_lock(db, job_id: str) -> None:
    db.execute(
        "UPDATE jobs SET lock_owner = NULL, lock_until = NULL, updated_at = datetime('now') WHERE id = ?",
        [job_id],
    )


def run_job(
    job_id: str,
    *,
    from_stage: str = "",
    upto_stage: str = "tts",
    mode_override: str = "",
    db=None,
    storage_client=None,
    router=None,
    work_root: Path | None = None,
) -> dict:
    db = db or turso.conn()
    storage_client = storage_client or storage.GitHubReleaseStorage()

    jobs = db.execute("SELECT * FROM jobs WHERE id = ?", [job_id])
    if not jobs:
        raise ValueError(f"Job not found: {job_id}")
    job = dict(jobs[0])

    channels = db.execute("SELECT * FROM channels WHERE id = ?", [job["channel_id"]])
    if not channels:
        raise ValueError(f"Channel not found: {job['channel_id']}")
    channel = dict(channels[0])

    style_dna = None
    if channel.get("style_dna_id"):
        sd_rows = db.execute("SELECT dna_json FROM style_dna WHERE id = ?", [channel["style_dna_id"]])
        if sd_rows:
            style_dna = json.loads(sd_rows[0]["dna_json"])

    mode = (mode_override or channel.get("mode") or "zero_spend").strip()
    router = router or LLMRouter(mode=mode)

    if upto_stage not in STAGE_ORDER:
        raise ValueError(f"Unknown --upto stage: {upto_stage}")
    if from_stage and from_stage not in STAGE_ORDER:
        raise ValueError(f"Unknown --from stage: {from_stage}")

    if from_stage:
        current_stage = from_stage
    elif job["state"] == "queued":
        current_stage = "topic"
    elif job["state"] in STAGE_ORDER:
        current_stage = job["state"]
    else:
        raise RuntimeError(f"Job {job_id} is in terminal state '{job['state']}' (pass --from to override)")

    if STAGE_ORDER.index(current_stage) > STAGE_ORDER.index(upto_stage):
        return {"job_id": job_id, "state": job["state"], "stages": [], "router_ratio_spent": float(job.get("router_ratio_spent") or 0.0)}

    owner = os.getenv("GITHUB_RUN_ID") or f"{socket.gethostname()}:{os.getpid()}"
    _acquire_lock(db, job, owner)

    work_dir = (work_root or Path("work")) / job_id
    ctx = StageContext(
        db=db,
        storage=storage_client,
        router=router,
        channel=channel,
        style_dna=style_dna,
        work_dir=work_dir,
        job_tag=f"job-{job_id}",
        mode=mode,
    )

    executed: list[dict] = []
    verify_loops = 0
    try:
        while current_stage:
            if current_stage not in STAGE_REGISTRY:
                raise NotImplementedError(f"Stage '{current_stage}' is not implemented yet")

            prev_spent = router.spent_ratio
            t0 = time.monotonic()
            ts_log(f"stage={current_stage} job={job_id} start")
            res = STAGE_REGISTRY[current_stage].run(job, ctx)
            elapsed = time.monotonic() - t0
            delta_spent = max(0.0, router.spent_ratio - prev_spent)
            ts_log(
                f"stage={current_stage} job={job_id} end -> next={res.next_state} "
                f"({elapsed:.1f}s, delta_ratio={delta_spent:.3f}, meta={res.meta})"
            )

            set_parts = ["state = ?", "attempt = 0", "last_error = NULL", "router_ratio_spent = COALESCE(router_ratio_spent, 0) + ?", "updated_at = datetime('now')"]
            params: list = [res.next_state, delta_spent]
            for k, v in (res.keys or {}).items():
                if k not in ALLOWED_JOB_KEY_COLS:
                    raise ValueError(f"Disallowed job column update: {k}")
                set_parts.append(f"{k} = ?")
                params.append(v)
                job[k] = v
            params.append(job_id)
            db.execute(f"UPDATE jobs SET {', '.join(set_parts)} WHERE id = ?", params)
            job["state"] = res.next_state
            job["router_ratio_spent"] = float(job.get("router_ratio_spent") or 0.0) + delta_spent

            executed.append({"stage": current_stage, "next_state": res.next_state, "meta": res.meta})

            if current_stage == "verify" and res.next_state == "research":
                verify_loops += 1
                if verify_loops > MAX_VERIFY_LOOPS:
                    raise RuntimeError(f"Job {job_id} exceeded max verify->research loops ({MAX_VERIFY_LOOPS})")
                current_stage = "research"
                continue

            if current_stage == upto_stage:
                break
            if res.next_state not in STAGE_REGISTRY:
                break
            if STAGE_ORDER.index(res.next_state) > STAGE_ORDER.index(upto_stage):
                break
            current_stage = res.next_state

    except Exception as exc:
        new_attempt = int(job.get("attempt") or 0) + 1
        new_state = "failed" if new_attempt >= 3 else current_stage
        err_msg = f"[{current_stage}] {type(exc).__name__}: {str(exc)[:400]}"
        db.execute(
            "UPDATE jobs SET state = ?, attempt = ?, last_error = ?, updated_at = datetime('now') WHERE id = ?",
            [new_state, new_attempt, err_msg, job_id],
        )
        if new_attempt >= 3:
            db.execute(
                "INSERT INTO alerts(job_id, level, message) VALUES(?, 'error', ?)",
                [job_id, f"Job failed after 3 attempts: {err_msg}"],
            )
        raise
    finally:
        _release_lock(db, job_id)

    return {
        "job_id": job_id,
        "state": job["state"],
        "stages": executed,
        "router_ratio_spent": round(float(job.get("router_ratio_spent") or 0.0), 4),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run UNDERCURRENT pipeline stages for a job.")
    parser.add_argument("--job", required=True, help="Job ID in Turso")
    parser.add_argument("--from", dest="from_stage", default="", help="Optional start stage override")
    parser.add_argument("--upto", dest="upto_stage", default="tts", help="Stop after this stage")
    parser.add_argument("--mode", default="", help="Optional mode override: zero_spend | quality")
    ns = parser.parse_args(argv)
    summary = run_job(
        ns.job,
        from_stage=ns.from_stage.strip(),
        upto_stage=ns.upto_stage.strip(),
        mode_override=ns.mode.strip(),
    )
    print(json.dumps(summary, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
