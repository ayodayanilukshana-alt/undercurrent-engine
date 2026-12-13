"""Stage 8: Deterministic FFmpeg Quality Gate + Vision QC + Bounded Safe Auto-Repair."""
import base64
import io
import json
from pathlib import Path
import re
import subprocess
import zipfile

from PIL import Image

from stages.common import (
    StageContext,
    StageResult,
    artifact_exists,
    fill_prompt,
    load_json_artifact,
    load_prompt,
    parse_llm_json,
    resolve_style_dna,
    save_file_artifact,
    save_json_artifact,
    ts_log,
)
from stages.scenes import COMPONENT_CATALOG, VALID_COMPONENTS, load_svg_kit_ids

MAX_REPAIR_LOOPS = 2


def run_deterministic_checks(mp4_path: Path, expected_dur_s: float) -> dict:
    """Verify resolution, fps, codec, audio stream, duration tolerance (+/-3%), loudness, and black frames."""
    raw = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(mp4_path)],
        text=True,
        timeout=60,
    )
    info = json.loads(raw)
    v = next((s for s in info.get("streams", []) if s.get("codec_type") == "video"), None)
    a = next((s for s in info.get("streams", []) if s.get("codec_type") == "audio"), None)
    dur = float((info.get("format") or {}).get("duration") or 0.0)

    defects: list[str] = []
    if not v:
        defects.append("missing_video_stream")
    else:
        w, h = int(v.get("width") or 0), int(v.get("height") or 0)
        if w != 1920 or h != 1080:
            defects.append(f"wrong_resolution_{w}x{h}")
        if v.get("codec_name") != "h264":
            defects.append(f"wrong_codec_{v.get('codec_name')}")
        fps_str = str(v.get("r_frame_rate") or "")
        if fps_str not in ("24/1", "24", "24/1.0"):
            defects.append(f"wrong_fps_{fps_str}")
    if not a:
        defects.append("missing_audio_stream")

    tol = max(1.5, expected_dur_s * 0.03)
    if expected_dur_s > 0 and abs(dur - expected_dur_s) > tol:
        defects.append(f"duration_drift_{dur:.2f}s_vs_{expected_dur_s:.2f}s")

    # Loudness check via ebur128
    lufs = None
    try:
        loud = subprocess.run(
            ["ffmpeg", "-nostdin", "-i", str(mp4_path), "-af", "ebur128=framelog=quiet", "-f", "null", "-"],
            capture_output=True,
            text=True,
            timeout=120,
        )
        matches = re.findall(r"I:\s*(-?\d+(?:\.\d+)?)\s*LUFS", loud.stderr or "")
        if matches:
            lufs = float(matches[-1])
            if lufs < -24.0 or lufs > -9.0:
                defects.append(f"loudness_out_of_range_{lufs:.1f}LUFS")
    except Exception:
        pass

    # Black-frame check (>= 0.5s contiguous black frame)
    black_segments = 0
    try:
        blk = subprocess.run(
            ["ffmpeg", "-nostdin", "-i", str(mp4_path), "-vf", "blackdetect=d=0.5:pix_th=0.10", "-an", "-f", "null", "-"],
            capture_output=True,
            text=True,
            timeout=120,
        )
        black_segments = len(re.findall(r"black_duration:", blk.stderr or ""))
        if black_segments > 0:
            defects.append(f"black_frames_detected_{black_segments}")
    except Exception:
        pass

    return {
        "ok": len(defects) == 0,
        "duration_s": round(dur, 3),
        "expected_duration_s": round(expected_dur_s, 3),
        "loudness_lufs": lufs,
        "black_segments": black_segments,
        "defects": defects,
    }


def extract_qc_frames(mp4_path: Path, scenes: list[dict], out_dir: Path, count: int = 12) -> list[dict]:
    """Sample up to `count` evenly spaced scene midpoint PNGs for Admin Panel + Vision QC."""
    out_dir.mkdir(parents=True, exist_ok=True)
    if not scenes:
        return []
    n = min(count, len(scenes))
    indices = sorted({min(len(scenes) - 1, int(round(i * (len(scenes) - 1) / max(1, n - 1)))) for i in range(n)})
    sampled: list[dict] = []
    for k, sidx in enumerate(indices, start=1):
        sc = scenes[sidx]
        mid_t = max(0.05, (float(sc["start_s"]) + float(sc["end_s"])) / 2.0)
        png_path = out_dir / f"qc_{k:02d}.png"
        proc = subprocess.run(
            ["ffmpeg", "-nostdin", "-y", "-ss", f"{mid_t:.3f}", "-i", str(mp4_path), "-frames:v", "1", str(png_path)],
            capture_output=True,
            text=True,
            timeout=45,
        )
        if proc.returncode == 0 and png_path.is_file():
            sampled.append({
                "index": k,
                "scene_id": sc["id"],
                "component": sc["component"],
                "props": sc.get("props") or {},
                "timestamp_s": round(mid_t, 2),
                "path": png_path,
            })
    return sampled


def _encode_jpeg_b64(png_path: Path, width: int = 640) -> str:
    im = Image.open(png_path).convert("RGB")
    if im.width > width:
        im = im.resize((width, max(1, int(im.height * width / im.width))), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, format="JPEG", quality=78)
    return base64.b64encode(buf.getvalue()).decode("ascii")


def _apply_safe_patches(scenes_data: dict, findings: list[dict], kit_set: set[str]) -> list[str]:
    """Apply bounded safe patches (shrink_text, shorten_text, change_asset, change_component) to scenes.json."""
    by_id = {sc["id"]: sc for sc in (scenes_data.get("scenes") or [])}
    applied: list[str] = []
    for f in findings:
        if str(f.get("severity") or "").lower() != "blocking":
            continue
        sc = by_id.get(str(f.get("scene_id") or ""))
        fix = f.get("fix") or {}
        if not sc or not isinstance(fix, dict):
            continue
        op = str(fix.get("op") or "").strip()
        target = str(fix.get("target") or "text").strip()
        val = str(fix.get("value") or "").strip()
        props = sc.setdefault("props", {})

        if op == "shrink_text":
            props["fontScale"] = 0.85
            applied.append(f"{sc['id']}:shrink_text")
        elif op == "shorten_text":
            for key in (target, "text", "subtitle", "title"):
                if isinstance(props.get(key), str) and props[key]:
                    new_txt = val if (val and len(val.split()) <= 14) else " ".join(props[key].split()[:12])
                    props[key] = new_txt
                    applied.append(f"{sc['id']}:shorten_text:{key}")
                    break
        elif op == "change_asset" and sc.get("component") == "IllustrationScene":
            new_asset = val if val in kit_set else "archive-doc"
            for lay in props.get("layers") or []:
                if isinstance(lay, dict):
                    lay["asset"] = new_asset
                    break
            applied.append(f"{sc['id']}:change_asset:{new_asset}")
        elif op == "change_component" and val in VALID_COMPONENTS:
            sc["component"] = val
            applied.append(f"{sc['id']}:change_component:{val}")
    return applied


def _parse_qc_findings(raw) -> list[dict]:
    data = parse_llm_json(raw)
    if isinstance(data, dict):
        data = data.get("findings") or data.get("defects") or []
    if not isinstance(data, list):
        raise ValueError("qc_output_not_list")
    return [x for x in data if isinstance(x, dict)]


def run(job: dict, ctx: StageContext) -> StageResult:
    scenes_data = load_json_artifact(ctx, "scenes.json")
    scenes = list(scenes_data.get("scenes") or [])
    expected_dur_s = float(scenes[-1]["end_s"]) if scenes else 0.0

    final_mp4 = ctx.work_dir / "final.mp4"
    if not final_mp4.is_file():
        ctx.storage.download(ctx.job_tag, "final.mp4", final_mp4)

    prior_loops = 0
    if job.get("qc_report_json"):
        try:
            prior = json.loads(job["qc_report_json"]) if isinstance(job["qc_report_json"], str) else job["qc_report_json"]
            prior_loops = int(prior.get("repair_loops") or 0)
            if prior.get("gate") == "pass" and artifact_exists(ctx, "qc_frames.zip"):
                return StageResult(next_state="package", keys={}, meta={"skipped": True, "score": prior.get("score", 100)})
        except Exception:
            pass

    det = run_deterministic_checks(final_mp4, expected_dur_s)
    ts_log(f"qc: deterministic ok={det['ok']} defects={det['defects']}")

    qc_dir = ctx.work_dir / "qc_frames"
    sampled = extract_qc_frames(final_mp4, scenes, qc_dir, count=12)

    qc_zip = ctx.work_dir / "qc_frames.zip"
    with zipfile.ZipFile(qc_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for item in sampled:
            zf.write(item["path"], arcname=item["path"].name)
    save_file_artifact(ctx, job["id"], "qc_frames", "qc_frames.zip", qc_zip)

    style_dna = resolve_style_dna(ctx.db, ctx.channel, ctx.style_dna)
    style_summary = f"world={style_dna.get('world')}, texture={style_dna.get('texture')}, bg={style_dna.get('palette', {}).get('bg')}"
    qc_prompt_text = fill_prompt(load_prompt("qc"), n=len(sampled), style_dna_summary=style_summary)

    frame_notes = [
        {
            "frame": item["index"],
            "scene_id": item["scene_id"],
            "component": item["component"],
            "expected_props": {k: item["props"].get(k) for k in ("title", "text", "subtitle", "label", "citation") if item["props"].get(k)},
        }
        for item in sampled
    ]
    content_parts: list[dict] = [
        {"type": "text", "text": qc_prompt_text + "\n\nFRAMES_METADATA:\n" + json.dumps(frame_notes, ensure_ascii=False)}
    ]
    for item in sampled:
        content_parts.append({"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{_encode_jpeg_b64(item['path'])}"}})

    findings: list[dict] = []
    vision_model = "unavailable"
    vision_status = "unavailable"
    if sampled:
        try:
            holder: dict = {}

            def _val_qc(raw) -> bool:
                holder["findings"] = _parse_qc_findings(raw)
                return True

            res = ctx.router.run("visual_qc_vision", [{"role": "user", "content": content_parts}], validate=_val_qc)
            findings = holder["findings"]
            vision_model = res["model"]
            vision_status = "ok"
        except Exception as exc:
            ts_log(f"[WARN] qc vision model unavailable ({str(exc)[:160]}); relying on deterministic gate")

    blocking = [f for f in findings if str(f.get("severity") or "").lower() == "blocking"]
    minor = [f for f in findings if str(f.get("severity") or "").lower() == "minor"]
    patches_applied: list[str] = []
    repair_loops = prior_loops

    if blocking and repair_loops < MAX_REPAIR_LOOPS:
        patches_applied = _apply_safe_patches(scenes_data, blocking, set(load_svg_kit_ids()))
        if patches_applied:
            repair_loops += 1
            save_json_artifact(ctx, job["id"], "scenes_json", "scenes.json", scenes_data)
            ts_log(f"[WARN] qc applied {len(patches_applied)} safe scene patches (loop {repair_loops}/{MAX_REPAIR_LOOPS})")

    gate_ok = det["ok"] and len(blocking) == 0
    score = max(0, 100 - len(det["defects"]) * 25 - len(blocking) * 18 - len(minor) * 4)

    if not gate_ok and ctx.db:
        msg = f"QC warning/blocker (repair_loops={repair_loops}): det={det['defects']} blocking={len(blocking)}"
        if repair_loops >= MAX_REPAIR_LOOPS or not det["ok"]:
            ctx.db.execute("INSERT INTO alerts(job_id, level, message) VALUES(?, 'warning', ?)", [job["id"], msg[:400]])

    report = {
        "gate": "pass" if gate_ok else "warn",
        "score": score,
        "deterministic": det,
        "vision_status": vision_status,
        "vision_model": vision_model,
        "sampled_frames": len(sampled),
        "findings": findings,
        "patches_applied": patches_applied,
        "repair_loops": repair_loops,
    }
    report_str = json.dumps(report, ensure_ascii=False)
    return StageResult(
        next_state="package",
        keys={"qc_report_json": report_str},
        meta={"gate": report["gate"], "score": score, "blocking": len(blocking)},
    )
