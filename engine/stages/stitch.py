"""Stage 7: Lossless chunk concatenation, studio audio mix (-14 LUFS), and final MP4 mux."""
import hashlib
import json
from pathlib import Path
import subprocess

try:
    from engine import audio_sfx
except ImportError:
    import audio_sfx

from stages.common import (
    StageContext,
    StageResult,
    artifact_exists,
    load_json_artifact,
    save_file_artifact,
    ts_log,
)

FFMPEG_TIMEOUT_S = 600


def _probe_final_mp4(mp4_path: Path) -> dict:
    raw = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(mp4_path)],
        text=True,
        timeout=60,
    )
    info = json.loads(raw)
    v = next((s for s in info.get("streams", []) if s.get("codec_type") == "video"), None)
    a = next((s for s in info.get("streams", []) if s.get("codec_type") == "audio"), None)
    if not v or not a:
        raise RuntimeError(f"final.mp4 missing streams: video={bool(v)} audio={bool(a)}")
    if int(v.get("width") or 0) != 1920 or int(v.get("height") or 0) != 1080:
        raise RuntimeError(f"final.mp4 wrong resolution: {v.get('width')}x{v.get('height')}")
    if v.get("codec_name") != "h264":
        raise RuntimeError(f"final.mp4 wrong video codec: {v.get('codec_name')}")
    dur = float((info.get("format") or {}).get("duration") or 0.0)
    return {
        "width": int(v["width"]),
        "height": int(v["height"]),
        "fps": v.get("r_frame_rate"),
        "video_codec": v.get("codec_name"),
        "audio_codec": a.get("codec_name"),
        "duration_s": round(dur, 3),
        "bytes": mp4_path.stat().st_size,
    }


def _run_ffmpeg(cmd: list[str], label: str) -> None:
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=FFMPEG_TIMEOUT_S)
    if proc.returncode != 0:
        tail = (proc.stderr or proc.stdout or "").strip()[-1500:]
        raise RuntimeError(f"ffmpeg {label} failed (rc={proc.returncode}): {tail}")


def run(job: dict, ctx: StageContext) -> StageResult:
    if job.get("mp4_key") and artifact_exists(ctx, "final.mp4"):
        local_final = ctx.work_dir / "final.mp4"
        if not local_final.is_file():
            ctx.work_dir.mkdir(parents=True, exist_ok=True)
            ctx.storage.download(ctx.job_tag, "final.mp4", local_final)
        return StageResult(
            next_state="qc",
            keys={},
            meta={"skipped": True, "bytes": local_final.stat().st_size},
        )

    chunks_rows = ctx.db.execute(
        "SELECT * FROM chunks WHERE job_id = ? ORDER BY chunk ASC",
        [job["id"]],
    )
    if not chunks_rows:
        raise ValueError(f"No chunks planned in Turso for job {job['id']}")

    chunks_dir = ctx.work_dir / "chunks"
    chunks_dir.mkdir(parents=True, exist_ok=True)
    local_chunks: list[Path] = []
    for row in chunks_rows:
        idx = int(row["chunk"])
        if row.get("status") != "done":
            raise RuntimeError(f"Chunk {idx} is not done (status={row.get('status')})")
        fname = f"chunk_{idx}.mp4"
        dest = chunks_dir / fname
        if not dest.is_file():
            ctx.storage.download(ctx.job_tag, fname, dest)
        expected_sha = str(row.get("sha256") or "").strip()
        if expected_sha:
            actual_sha = hashlib.sha256(dest.read_bytes()).hexdigest()
            if actual_sha != expected_sha:
                raise RuntimeError(f"Chunk {idx} sha256 mismatch: expected {expected_sha[:12]} got {actual_sha[:12]}")
        local_chunks.append(dest)

    list_txt = ctx.work_dir / "list.txt"
    lines = [f"file '{p.resolve().as_posix()}'" for p in local_chunks]
    list_txt.write_text("\n".join(lines) + "\n", encoding="utf-8")

    video_only = ctx.work_dir / "video_only.mp4"
    _run_ffmpeg(
        ["ffmpeg", "-nostdin", "-y", "-f", "concat", "-safe", "0", "-i", str(list_txt), "-c", "copy", str(video_only)],
        "concat",
    )
    ts_log(f"stitch: concatenated {len(local_chunks)} chunks -> video_only.mp4")

    scenes_data = load_json_artifact(ctx, "scenes.json")
    narration_wav = ctx.work_dir / "narration.wav"
    if not narration_wav.is_file():
        ctx.storage.download(ctx.job_tag, "narration.wav", narration_wav)

    mix_wav = ctx.work_dir / "mix.wav"
    audio_sfx.mix_documentary_audio(narration_wav, scenes_data, mix_wav, work_dir=ctx.work_dir / "audio_mix")
    ts_log("stitch: mixed narration + music + SFX at -14 LUFS")

    final_mp4 = ctx.work_dir / "final.mp4"
    _run_ffmpeg(
        [
            "ffmpeg",
            "-nostdin",
            "-y",
            "-i",
            str(video_only),
            "-i",
            str(mix_wav),
            "-c:v",
            "libx264",
            "-crf",
            "24",
            "-maxrate",
            "4500k",
            "-bufsize",
            "9000k",
            "-preset",
            "medium",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-shortest",
            "-movflags",
            "+faststart",
            str(final_mp4),
        ],
        "mux",
    )

    probe_meta = _probe_final_mp4(final_mp4)
    mp4_key = save_file_artifact(ctx, job["id"], "final_mp4", "final.mp4", final_mp4)
    ts_log(f"stitch: uploaded final.mp4 ({probe_meta['bytes']} bytes, {probe_meta['duration_s']}s)")

    return StageResult(
        next_state="qc",
        keys={"mp4_key": mp4_key},
        meta=probe_meta,
    )
