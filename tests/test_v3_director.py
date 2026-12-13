import json
from pathlib import Path
import subprocess
import sys

import numpy as np
from PIL import Image
import pytest
import yaml

sys.path.insert(0, "engine")

import audio_sfx
from llm_router import LLMRouter
import media_fetcher
from media_prep import align, contact_sheets, make_map, make_textures, prep_prints
import run_v3_demo
from stages import director_code


def test_four_look_files_and_toolkit_exports():
    looks_dir = Path("remotion/src/looks")
    for fname in ("vintage_dossier.ts", "noir_3d_archive.ts", "tactical_atlas.ts", "editorial_cinema.ts", "index.ts"):
        assert (looks_dir / fname).is_file()

    toolkit_dir = Path("remotion/src/toolkit")
    for fname in ("world.tsx", "media.tsx", "editorial.tsx", "index.ts"):
        assert (toolkit_dir / fname).is_file()

    world_txt = (toolkit_dir / "world.tsx").read_text(encoding="utf-8")
    media_txt = (toolkit_dir / "media.tsx").read_text(encoding="utf-8")
    edit_txt = (toolkit_dir / "editorial.tsx").read_text(encoding="utf-8")
    for sym in ("CameraWorld", "ThreeStage", "BurnFlash", "PaperSweepTransition", "CloudVeilTransition", "ShutterCut"):
        assert f"export const {sym}" in world_txt
    for sym in ("ArchivalPrint", "BrollVideo", "AnimatedMap", "CustomSVGStage"):
        assert f"export const {sym}" in media_txt
    for sym in ("DocumentHighlight", "TypewriterStamp", "RedStringBoard", "TimelineTrack", "MetricCallout"):
        assert f"export const {sym}" in edit_txt


def test_media_prep_tools(monkeypatch, tmp_path):
    # 1. make_textures
    tex_dir = tmp_path / "tex"
    tex = make_textures.generate_textures(tex_dir, seed=7, look="noir_3d_archive")
    for k in ("desk", "paper", "mapplate"):
        assert (tex_dir / tex[k]).is_file()
    assert len(tex["grains"]) == 4

    # 2. prep_prints
    raw_img = tmp_path / "raw.jpg"
    Image.new("RGB", (1000, 700), (120, 100, 85)).save(raw_img, format="JPEG")
    dst_img = tmp_path / "print.jpg"
    info = prep_prints.prep_print(raw_img, dst_img, long_edge=1200, look="noir_3d_archive")
    assert dst_img.is_file() and info["aspect"] == pytest.approx(1000 / 700, rel=0.02)
    assert info["low_res_warning"] is False

    # 3. make_map (offline GeoJSON from remotion/src/data/worldGeo.ts) -> produces both .json and raster .png
    map_out = tmp_path / "map.json"
    mdoc = make_map.build_map_plate(map_out, lon0=-12, lon1=30, lat_top=58)
    assert map_out.is_file() and mdoc["w"] == 2400 and len(mdoc["shapes"]) >= 1
    assert map_out.with_suffix(".png").is_file()

    # 4. align
    words_out = tmp_path / "words.json"
    timed = {"sentences": [{"id": "n1", "text": "Paris nineteen twenty-five.", "start_s": 0.0, "end_s": 2.4}]}
    words = align.align_words(tmp_path / "missing.wav", timed, words_out)
    assert len(words) == 3 and words[0]["start"] == 0.0 and words[-1]["end"] <= 2.4

    # 5. contact_sheets (frames_to_contact_sheet)
    frames = []
    for i in range(6):
        fp = tmp_path / f"f{i}.png"
        Image.new("RGB", (640, 360), (20 + i * 20, 30, 40)).save(fp)
        frames.append(fp)
    cs_out = tmp_path / "sheet.jpg"
    contact_sheets.frames_to_contact_sheet(frames, cs_out, cols=4, rows=3)
    assert cs_out.is_file()
    with Image.open(cs_out) as im:
        assert im.size == (480 * 4, 270 * 3)


def test_broll_fetcher_and_mix_with_cues(monkeypatch, tmp_path):
    # Verify mix_with_cues handles all tactile SFX cues + look bed cleanly
    voice = audio_sfx._write_mono_wav(tmp_path / "v.wav", np.zeros(48000 * 3))
    cues = [
        {"t": 0.1, "sfx": "key_click", "gain_db": -16},
        {"t": 0.6, "sfx": "stamp_slam", "gain_db": -11},
        {"t": 1.4, "sfx": "pen_scratch", "gain_db": -14},
    ]
    cmds = []

    def fake_run(cmd, **kw):
        cmds.append(cmd)
        Path(cmd[-1]).write_bytes(b"RIFFok")
        return subprocess.CompletedProcess(cmd, 0, "", "")

    monkeypatch.setattr(audio_sfx.subprocess, "check_output", lambda *a, **kw: "3.0\n")
    monkeypatch.setattr(audio_sfx.subprocess, "run", fake_run)
    out = audio_sfx.mix_with_cues(voice, cues, tmp_path / "mix.wav", look="vintage_dossier", work_dir=tmp_path / "w")
    assert out.is_file() and len(cmds) == 2


def test_director_code_sanitizer_repair_and_fallback(monkeypatch, tmp_path):
    with pytest.raises(ValueError, match="forbidden_code_pattern"):
        director_code.sanitize_tsx('import React from "react"; export const Chapter_0 = () => { fetch("https://bad"); return null; };', 0)

    with pytest.raises(ValueError, match="unauthorized_import"):
        director_code.sanitize_tsx('import axios from "axios"; export const Chapter_0 = () => null;', 0)

    # Verify JSON paths inside image props are rewritten to raster .png and safeImageSrc exists in toolkit
    rewritten = director_code.sanitize_tsx(
        'import React from "react";\nimport { AnimatedMap, ArchivalPrint } from "../toolkit";\n'
        'export const Chapter_0 = () => (<><AnimatedMap x={0} y={0} mapPlateSrc="v3_demo/map_plate.json" />'
        '<ArchivalPrint src="v3_demo/map_plate.json" w={600} keys={[{t:0,x:0,y:0}]} t0={0} /></>);',
        0,
    )
    assert "map_plate.json" not in rewritten
    assert "map_plate.png" in rewritten
    assert "export function safeImageSrc" in Path("remotion/src/toolkit/media.tsx").read_text(encoding="utf-8")

    # Set up isolated remotion workspace dir to avoid touching repo generated/Chapter_0.tsx
    fake_rem = tmp_path / "remotion"
    (fake_rem / "src" / "generated").mkdir(parents=True)

    calls = []
    tsc_calls = []

    def stub_llm(model, prompt):
        calls.append(model)
        if "BEAT PLAN" not in prompt and "COMPILER ERRORS" not in prompt:
            return json.dumps({
                "world": {"w": 5200, "h": 3200},
                "cam_keys": [{"t": 0, "x": 960, "y": 540, "z": 1}, {"t": 5, "x": 1900, "y": 600, "z": 1.05}],
                "beats": [
                    {"id": "b1", "type": "date_card", "start_s": 0, "end_s": 2.5, "world_x": 960, "world_y": 540, "headline": "Paris 1925"},
                    {"id": "b2", "type": "metric_callout", "start_s": 2.5, "end_s": 5.0, "world_x": 1900, "world_y": 600, "headline": "Scrap Iron", "metric": {"from": 0, "to": 7000, "unit": "tons"}},
                ],
                "sfx_cues": [{"t": 0.2, "sfx": "stamp_slam", "gain_db": -12}],
            })
        if "COMPILER ERRORS" in prompt:
            return json.dumps({"tsx": 'import React from "react";\nimport { CameraWorld, Gate, ThreeStage } from "../toolkit";\nexport const Chapter_0: React.FC<{ startS?: number }> = () => <Gate><CameraWorld keys={[{ t: 0, x: 960, y: 540, z: 1 }]}><ThreeStage /></CameraWorld></Gate>;\nexport default Chapter_0;'})
        return json.dumps({"tsx": 'import React from "react";\nexport const Chapter_0: React.FC<{ startS?: number }> = () => <BrokenTag />;', "sfx_cues": [{"t": 0.1, "sfx": "key_click", "gain_db": -15}]})

    def fake_tsc(rdir):
        tsc_calls.append(1)
        if len(tsc_calls) == 1:
            return False, "Chapter_0.tsx(2,60): error TS2304: Cannot find name 'BrokenTag'."
        return True, ""

    monkeypatch.setattr(director_code, "run_tsc_check", fake_tsc)
    res = director_code.generate_chapter(
        0,
        sentences=[{"id": "n1", "start_s": 0.0, "end_s": 5.0, "text": "Paris 1925."}],
        words=[{"word": "Paris", "start": 0.0, "end": 0.5}],
        look_name="noir_3d_archive",
        manifest={"textures": {"desk": "v3_demo/desk.jpg"}, "photos": [], "videos": [], "map": {}},
        duration_s=5.0,
        router=LLMRouter("zero_spend", call=stub_llm),
        remotion_dir=fake_rem,
    )
    assert res["repaired"] == 1
    assert res["used_fallback"] is False
    assert (fake_rem / "src" / "generated" / "Chapter_0.tsx").is_file()
    assert (fake_rem / "src" / "generated" / "chapters.ts").is_file()


def test_v3_workflow_yaml_and_root_registration():
    wf = yaml.safe_load(Path(".github/workflows/test-v3-director.yml").read_text(encoding="utf-8"))
    assert "build-v3-demo" in wf["jobs"]
    assert wf["env"]["PYTHONUNBUFFERED"] == "1"
    root_txt = Path("remotion/src/Root.tsx").read_text(encoding="utf-8")
    assert 'id="LongForm"' in root_txt and 'id="GeneratedDoc"' in root_txt


def test_real_tsc_compiles_fallback_and_seclike_toolkit():
    """Generate the deterministic fallback Chapter_0.tsx into remotion/src/generated/ and run real tsc --noEmit."""
    rem_dir = Path("remotion")
    ch_path = rem_dir / "src" / "generated" / "Chapter_0.tsx"
    reg_path = rem_dir / "src" / "generated" / "chapters.ts"
    orig_ch = ch_path.read_text(encoding="utf-8")
    orig_reg = reg_path.read_text(encoding="utf-8")

    sample_plan = {
        "beats": [
            {"id": "b1", "type": "date_card", "start_s": 0.0, "end_s": 3.0, "world_x": 960, "world_y": 540, "headline": "Paris 1925", "kicker": "CASE FILE", "stamp": "CLASSIFIED"},
            {"id": "b2", "type": "hero_print", "start_s": 3.0, "end_s": 6.0, "world_x": 2100, "world_y": 600, "headline": "Eiffel Tower"},
            {"id": "b3", "type": "document_highlight", "start_s": 6.0, "end_s": 9.0, "world_x": 3200, "world_y": 700, "headline": "Secret auction of 7,000 tons of scrap iron.", "highlight_phrase": "7,000 tons"},
            {"id": "b4", "type": "animated_map", "start_s": 9.0, "end_s": 12.0, "world_x": 2600, "world_y": 1700},
            {"id": "b5", "type": "broll_video", "start_s": 12.0, "end_s": 15.0, "world_x": 1400, "world_y": 1700, "kicker": "ARCHIVE"},
            {"id": "b6", "type": "custom_svg", "start_s": 15.0, "end_s": 18.0, "world_x": 960, "world_y": 1600},
            {"id": "b7", "type": "metric_callout", "start_s": 18.0, "end_s": 21.0, "world_x": 1900, "world_y": 1100, "headline": "Scrap Iron", "metric": {"from": 0, "to": 7000, "unit": "tons"}},
            {"id": "b8", "type": "timeline_track", "start_s": 21.0, "end_s": 24.0, "world_x": 3000, "world_y": 1200, "headline": "Escape to Vienna"},
        ],
        "sfx_cues": [{"t": 0.2, "sfx": "stamp_slam", "gain_db": -12}],
    }
    sample_manifest = {
        "textures": {"desk": "v3_demo/desk.jpg", "paper": "v3_demo/paper.jpg", "mapplate": "v3_demo/mapplate.jpg"},
        "photos": [{"src": "v3_demo/p01.jpg", "aspect": 1.45}],
        "videos": [{"src": "v3_demo/broll_01.mp4", "duration_s": 6.0}],
    }

    try:
        tsx, cues = director_code._build_fallback_chapter_tsx(0, sample_plan, sample_manifest, 24.0)
        assert "|| undefined" not in tsx
        assert cues
        ch_path.write_text(tsx, encoding="utf-8")
        director_code.update_chapters_registry([0], ch_path.parent)
        ok, out = director_code.run_tsc_check(rem_dir)
        assert ok, f"Fallback Chapter_0.tsx failed tsc:\n{out}"
    finally:
        ch_path.write_text(orig_ch, encoding="utf-8")
        reg_path.write_text(orig_reg, encoding="utf-8")
