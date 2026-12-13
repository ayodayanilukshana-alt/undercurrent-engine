import hashlib
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import zipfile

import jsonschema
from PIL import Image
import yaml

sys.path.insert(0, "engine")

import create_test_job
import fetch_job_inputs
import finalize
import import_channels
import init_db
from llm_router import LLMRouter
import render_planner_cli
import run_stages
from stages import package, qc, scenes, stitch
from stages.common import StageContext, save_json_artifact
import upload_chunk


class _SQLiteDB:
    def __init__(self):
        self.conn = sqlite3.connect(":memory:")

    def execute(self, sql, params=None):
        cur = self.conn.execute(sql, params or [])
        if cur.description is None:
            self.conn.commit()
            return []
        cols = [d[0] for d in cur.description]
        rows = [{cols[i]: row[i] for i in range(len(cols))} for row in cur.fetchall()]
        self.conn.commit()
        return rows

    def batch(self, statements):
        return [self.execute(*(e, None) if isinstance(e, str) else e) for e in statements]


class _FakeStorage:
    def __init__(self):
        self.files: dict[tuple[str, str], bytes] = {}

    def put(self, tag, filename, local_path):
        data = Path(local_path).read_bytes()
        self.files[(tag, filename)] = data
        return {"tag": tag, "filename": filename, "size": len(data)}

    def get_signed_url(self, tag, filename):
        if (tag, filename) not in self.files:
            raise FileNotFoundError(f"{tag}/{filename}")
        return f"https://example.invalid/{tag}/{filename}"

    def download(self, tag, filename, dest_path):
        if (tag, filename) not in self.files:
            raise FileNotFoundError(f"{tag}/{filename}")
        dest = Path(dest_path)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(self.files[(tag, filename)])
        return dest

    def delete(self, tag, filename):
        return self.files.pop((tag, filename), None) is not None

    def delete_release(self, tag):
        keys = [k for k in self.files if k[0] == tag]
        for k in keys:
            del self.files[k]
        return bool(keys)


def _setup_job(tmp_path):
    db = _SQLiteDB()
    init_db.init_db("db/schema.sql", db=db)
    import_channels.import_channels("db/channels.seed.json", db=db, assert_all_disabled=True)
    job_id = create_test_job.create_test_job("the-quiet-standard", "zero_spend", db=db)
    topic_obj = {"topic": "Why Every Sheet in Your Printer Is A4", "search_terms": ["DIN 476", "ISO 216"]}
    db.execute("UPDATE jobs SET topic_json = ? WHERE id = ?", [json.dumps(topic_obj), job_id])
    job = db.execute("SELECT * FROM jobs WHERE id = ?", [job_id])[0]
    channel = db.execute("SELECT * FROM channels WHERE id = ?", [job["channel_id"]])[0]
    store = _FakeStorage()
    return db, store, job, channel


def _seed_script_timed(ctx, job_id: str, n_sentences: int = 36):
    sentences = []
    t = 0.0
    for i in range(n_sentences):
        ch = i // 12
        dur = 5.0
        sentences.append({
            "id": f"n{i + 1:03d}",
            "chapter": ch,
            "claim_id": "c1" if i % 3 == 0 else None,
            "display_text": f"Sentence {i + 1} explains standard paper dimension ratio {1922 + i}.",
            "text": f"Sentence {i + 1} explains standard paper dimension ratio {1922 + i}.",
            "start_s": round(t, 3),
            "end_s": round(t + dur, 3),
            "duration_s": dur,
            "visual_hint": "archival paper diagram",
        })
        t += dur
    timed = {"title": "Why A4 Rules", "language": "en", "script_hash": "hash123", "total_duration_s": t, "sentences": sentences}
    ledger = {"claims": [{"id": "c1", "text": "DIN 476 was published in 1922.", "type": "date", "source_ids": ["s1"], "confidence": "high"}]}
    sources = {"sources": [{"id": "s1", "title": "DIN 476 Standard Archive", "url": "https://www.din.de/en/standard-476"}]}
    save_json_artifact(ctx, job_id, "script_timed", "script_timed.json", timed)
    save_json_artifact(ctx, job_id, "claim_ledger", "ledger.json", ledger)
    save_json_artifact(ctx, job_id, "sources", "sources.json", sources)
    return timed


def test_scenes_stage_chapter_generation_validation_and_media(monkeypatch, tmp_path):
    db, store, job, channel = _setup_job(tmp_path)
    fake_jpg = tmp_path / "src_img.jpg"
    Image.new("RGB", (640, 480), (40, 60, 80)).save(fake_jpg, format="JPEG")

    def fake_fetch(query, out_dir, **kwargs):
        out = Path(out_dir) / "archive-1.jpg"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(fake_jpg.read_bytes())
        return {
            "query": query,
            "title": "File:DIN_476.jpg",
            "url": "https://commons.wikimedia.org/wiki/File:DIN_476.jpg",
            "description_url": "https://commons.wikimedia.org/wiki/File:DIN_476.jpg",
            "license": "Public domain",
            "artist": "DIN Archive",
            "local_file": "archive-1.jpg",
        }

    monkeypatch.setattr(scenes.media_fetcher, "fetch_image", fake_fetch)

    def stub_call(model, prompt):
        # Extract the SENTENCE ids in this chapter cleanly and return intentionally repetitive components to test normalization
        nids = []
        import re
        for m in re.finditer(r'"id":\s*"(n\d+)"', prompt):
            nids.append(m.group(1))
        out_scenes = []
        for idx, nid in enumerate(nids):
            comp = "Title" if idx == 0 else "StatCounter"
            out_scenes.append({
                "id": f"c_{nid}",
                "start_s": 0.0,
                "end_s": 5.0,
                "chapter": 0,
                "weight": "heavy",
                "component": comp,
                "props": {"text": f"Fact [c1] from [s1] #{idx}", "claim_id": "c1", "value": 297, "unit": "mm"},
                "narration_ids": [nid],
            })
        return json.dumps({"fps": 24, "width": 1920, "height": 1080, "scenes": out_scenes})

    ctx = StageContext(db=db, storage=store, router=LLMRouter("zero_spend", call=stub_call), channel=channel, work_dir=tmp_path / job["id"], job_tag=f"job-{job['id']}")
    _seed_script_timed(ctx, job["id"], n_sentences=36)

    res = scenes.run(job, ctx)
    assert res.next_state == "render"
    assert (ctx.job_tag, "scenes.json") in store.files
    assert (ctx.job_tag, "rights_log.json") in store.files
    assert (ctx.job_tag, "media_pack.zip") in store.files

    scenes_doc = json.loads(store.files[(ctx.job_tag, "scenes.json")].decode("utf-8"))
    schema = json.loads(Path("schemas/scene.schema.json").read_text(encoding="utf-8"))
    jsonschema.validate(instance=scenes_doc, schema=schema)

    sc_list = scenes_doc["scenes"]
    assert len(sc_list) == 36
    assert sc_list[0]["start_s"] == 0.0
    assert sc_list[-1]["end_s"] == 180.0
    for a, b in zip(sc_list, sc_list[1:]):
        assert a["end_s"] == b["start_s"]
        assert a["component"] != b["component"]
    heavy_cnt = sum(1 for s in sc_list if s["weight"] == "heavy")
    assert heavy_cnt <= int(len(sc_list) * 0.15)
    for s in sc_list:
        for txt in (s["props"].get("text", ""), s["props"].get("citation", "")):
            assert "[c1]" not in txt and "[s1]" not in txt


def test_chunk_cli_roundtrip_and_finalize(tmp_path):
    db, store, job, channel = _setup_job(tmp_path)
    tag = f"job-{job['id']}"

    # Seed scenes.json + media_pack.zip
    sc = {
        "fps": 24,
        "width": 1920,
        "height": 1080,
        "scenes": [
            {"id": f"s{i + 1:03d}", "start_s": float(i * 10), "end_s": float((i + 1) * 10), "chapter": i // 5, "weight": "standard", "component": "KineticText", "props": {"text": f"Scene {i + 1}", "imageUrl": "job_media/a.jpg"}, "narration_ids": [f"n{i + 1:03d}"]}
            for i in range(15)
        ],
    }
    p_sc = tmp_path / "scenes.json"
    p_sc.write_text(json.dumps(sc), encoding="utf-8")
    store.put(tag, "scenes.json", p_sc)

    zpath = tmp_path / "media_pack.zip"
    with zipfile.ZipFile(zpath, "w") as zf:
        zf.writestr("a.jpg", b"jpegbytes")
    store.put(tag, "media_pack.zip", zpath)

    matrix = render_planner_cli.plan_job_chunks(job["id"], db=db, storage_client=store, target_chunk_s=75.0)
    assert len(matrix) >= 2
    assert matrix[0]["frame_start"] == 0
    rows = db.execute("SELECT * FROM chunks WHERE job_id = ? ORDER BY chunk ASC", [job["id"]])
    assert len(rows) == len(matrix)

    fake_root = tmp_path / "repo"
    (fake_root / "remotion" / "public").mkdir(parents=True)
    props_out = fetch_job_inputs.fetch_job_inputs(job["id"], db=db, storage_client=store, root_dir=fake_root)
    assert props_out.is_file()
    assert (fake_root / "remotion" / "public" / "job_media" / "a.jpg").read_bytes() == b"jpegbytes"
    props_loaded = json.loads(props_out.read_text(encoding="utf-8"))
    assert props_loaded["style_dna"]["world"] == "vintage_collage"

    for c in matrix:
        cfile = tmp_path / f"chunk_{c['chunk']}.mp4"
        cfile.write_bytes(f"mp4chunk_{c['chunk']}".encode("utf-8"))
        up = upload_chunk.upload_chunk(job["id"], c["chunk"], cfile, db=db, storage_client=store)
        assert up["sha256"] == hashlib.sha256(cfile.read_bytes()).hexdigest()

    # Add required final deliverables then verify finalize cleanup & ready state
    for fname in ("final.mp4", "thumb.png", "captions.srt", "metadata.json"):
        fp = tmp_path / fname
        fp.write_bytes(b"ok")
        store.put(tag, fname, fp)

    summary = finalize.finalize_job(job["id"], "success", db=db, storage_client=store)
    assert summary["state"] == "ready"
    assert summary["chunks_deleted"] == len(matrix)
    assert (tag, "chunk_0.mp4") not in store.files
    assert db.execute("SELECT state FROM jobs WHERE id = ?", [job["id"]])[0]["state"] == "ready"
    assert db.execute("SELECT status FROM slots WHERE id = ?", [job["slot_id"]])[0]["status"] == "ready"

    # Also test failure path creates alert
    db2, store2, job2, _ = _setup_job(tmp_path / "f")
    res_fail = finalize.finalize_job(job2["id"], "failure", db=db2, storage_client=store2)
    assert res_fail["state"] == "failed"
    alerts = db2.execute("SELECT * FROM alerts WHERE job_id = ?", [job2["id"]])
    assert len(alerts) == 1


def test_stitch_qc_package_stages(monkeypatch, tmp_path):
    db, store, job, channel = _setup_job(tmp_path)
    tag = f"job-{job['id']}"
    ctx = StageContext(db=db, storage=store, router=LLMRouter("zero_spend", call=lambda m, p: "[]"), channel=channel, work_dir=tmp_path / job["id"], job_tag=tag)
    _seed_script_timed(ctx, job["id"], n_sentences=30)

    # Seed scenes.json and chunks + narration.wav
    sc = {
        "fps": 24,
        "width": 1920,
        "height": 1080,
        "scenes": [
            {"id": f"s{i + 1:03d}", "start_s": float(i * 5), "end_s": float((i + 1) * 5), "chapter": i // 10, "weight": "standard", "component": "KineticText", "props": {"text": f"Scene {i + 1}"}, "narration_ids": [f"n{i + 1:03d}"]}
            for i in range(30)
        ],
    }
    save_json_artifact(ctx, job["id"], "scenes_json", "scenes.json", sc)

    nav_p = tmp_path / "narration.wav"
    nav_p.write_bytes(b"RIFFwav")
    store.put(tag, "narration.wav", nav_p)

    c0 = tmp_path / "c0.mp4"
    c0.write_bytes(b"chunk0bytes")
    store.put(tag, "chunk_0.mp4", c0)
    db.execute(
        "INSERT INTO chunks(job_id, chunk, frame_start, frame_end, status, artifact_key, sha256) VALUES(?,?,?,?,?,?,?)",
        [job["id"], 0, 0, 3600, "done", f"{tag}/chunk_0.mp4", hashlib.sha256(b"chunk0bytes").hexdigest()],
    )

    # Stub ffmpeg/ffprobe + audio_sfx in stitch
    monkeypatch.setattr(stitch.audio_sfx, "mix_documentary_audio", lambda nv, sd, out, work_dir=None: Path(out).write_bytes(b"MIX") and Path(out))

    def fake_subproc_run(cmd, **kw):
        out_path = Path(cmd[-1])
        if cmd[0] == "ffmpeg" and str(out_path) != "-":
            out_path.parent.mkdir(parents=True, exist_ok=True)
            if out_path.suffix == ".png":
                Image.new("RGB", (640, 360), (20, 30, 40)).save(out_path, format="PNG")
            else:
                out_path.write_bytes(b"MP4FAKE")
            return subprocess.CompletedProcess(cmd, 0, "", "")
        if cmd[0] == "ffmpeg" and str(out_path) == "-":
            return subprocess.CompletedProcess(cmd, 0, "", "I: -14.0 LUFS\n")
        return subprocess.CompletedProcess(cmd, 0, "", "")

    def fake_check_output(cmd, **kw):
        return json.dumps({
            "streams": [
                {"codec_type": "video", "codec_name": "h264", "width": 1920, "height": 1080, "r_frame_rate": "24/1"},
                {"codec_type": "audio", "codec_name": "aac"},
            ],
            "format": {"duration": "150.0"},
        })

    monkeypatch.setattr(stitch.subprocess, "run", fake_subproc_run)
    monkeypatch.setattr(stitch.subprocess, "check_output", fake_check_output)

    st_res = stitch.run(job, ctx)
    assert st_res.next_state == "qc"
    assert (tag, "final.mp4") in store.files
    job["mp4_key"] = st_res.keys["mp4_key"]

    # QC stage with blocking patch loop
    monkeypatch.setattr(qc.subprocess, "run", fake_subproc_run)
    monkeypatch.setattr(qc.subprocess, "check_output", fake_check_output)
    ctx_qc = StageContext(
        db=db,
        storage=store,
        router=LLMRouter("zero_spend", call=lambda m, p: json.dumps([
            {"scene_id": "s001", "severity": "blocking", "issue": "Text slightly wide", "fix": {"op": "shrink_text", "target": "text", "value": "0.85"}}
        ])),
        channel=channel,
        work_dir=ctx.work_dir,
        job_tag=tag,
    )
    qc_res = qc.run(job, ctx_qc)
    assert qc_res.next_state == "package"
    rep = json.loads(qc_res.keys["qc_report_json"])
    assert rep["sampled_frames"] == 12
    assert rep["repair_loops"] == 1
    assert "s001:shrink_text" in rep["patches_applied"]
    assert (tag, "qc_frames.zip") in store.files

    # Package stage with real Pillow 1280x720 thumbnail rendering
    monkeypatch.setattr(package.subprocess, "run", fake_subproc_run)
    pkg_payload = {
        "titles": [
            "Why Every Printer Uses A4 Paper",
            "The 1786 Math Secret Behind A4",
            "How Germany Standardised Paper Sizes",
            "The Hidden Ratio Inside Every Page",
            "Why US Letter Refused ISO 216",
        ],
        "best_title": 0,
        "description": "Every sheet on your desk hides a 1786 equation.",
        "chapters": [
            {"t": "00:00", "label": "The Forgotten Ratio"},
            {"t": "00:50", "label": "DIN 476 in Berlin"},
            {"t": "01:40", "label": "Global Standard"},
        ],
        "tags": ["A4", "ISO 216", "engineering history"],
        "hashtags": ["#design", "#standards", "#history"],
        "pinned_comment": "Which paper size does your desk use? Sources pinned above.",
        "thumbnail": {"text": "WHY A4 WINS", "scene_id": "s001", "layout": "text-left", "emphasis_word": "A4"},
        "disclosure_checklist": ["Synthetic narration used: yes", "Realistic-looking altered footage: no", "Sources in description: yes"],
        "language_subtitles": "en",
    }
    ctx_pkg = StageContext(
        db=db,
        storage=store,
        router=LLMRouter("zero_spend", call=lambda m, p: json.dumps(pkg_payload)),
        channel=channel,
        work_dir=ctx.work_dir,
        job_tag=tag,
    )
    pkg_res = package.run(job, ctx_pkg)
    assert pkg_res.next_state == "ready"
    assert (tag, "thumb.png") in store.files
    assert (tag, "chapters.txt") in store.files
    assert (tag, "metadata.json") in store.files
    with Image.open(ctx.work_dir / "thumb.png") as im:
        assert im.size == (1280, 720)
    meta = json.loads(pkg_res.keys["metadata_json"])
    assert "Sources:" in meta["description"]
    assert "disclosure" in meta["description"].lower()


def test_produce_workflow_yaml_and_stage_registry():
    wf = yaml.safe_load(Path(".github/workflows/produce.yml").read_text(encoding="utf-8"))
    assert "prepare" in wf["jobs"] and "render" in wf["jobs"] and "finish" in wf["jobs"]
    assert wf["env"]["PYTHONUNBUFFERED"] == "1"
    assert wf["jobs"]["finish"]["needs"] == ["prepare", "render"]
    assert "skip_render" in wf["jobs"]["prepare"]["outputs"]
    assert wf["jobs"]["render"]["if"] == "needs.prepare.outputs.skip_render != 'true'"
    for stage in ("topic", "research", "verify", "script", "tts", "scenes", "stitch", "qc", "package"):
        assert stage in run_stages.STAGE_REGISTRY
