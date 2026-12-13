import json
from pathlib import Path
import re
import sys

import jsonschema

sys.path.insert(0, "engine")

import audio_sfx
import media_fetcher
import style_distance


def _extract_theme_dna_from_ts(ts_path: Path) -> dict:
    """Parse exported object literal from remotion/src/themes/<slug>.ts."""
    raw = ts_path.read_text(encoding="utf-8")
    m = re.search(r"export const \w+\s*:\s*StyleDNA\s*=\s*(\{.*\});", raw, re.S)
    assert m, f"Could not parse StyleDNA in {ts_path}"
    obj_src = m.group(1)
    # Convert TS object keys & trailing commas to valid JSON
    obj_src = re.sub(r'([{\s,])([A-Za-z_][A-Za-z0-9_]*)\s*:', r'\1"\2":', obj_src)
    obj_src = re.sub(r",\s*([}\]])", r"\1", obj_src)
    return json.loads(obj_src)


def _asset_kit_ids() -> set[str]:
    raw = Path("remotion/src/assets/svgKit.tsx").read_text(encoding="utf-8")
    m = re.search(r"export const ASSET_KIT_IDS\s*=\s*\[(.*?)\]\s*as const", raw, re.S)
    assert m
    return set(re.findall(r'"([^"]+)"', m.group(1)))


def test_sample_props_validates_against_schemas():
    props = json.loads(Path("remotion/test/sample_props.json").read_text(encoding="utf-8"))
    style_schema = json.loads(Path("schemas/style_dna.schema.json").read_text(encoding="utf-8"))
    scene_schema = json.loads(Path("schemas/scene.schema.json").read_text(encoding="utf-8"))

    # 1. Validate style_dna directly against schemas/style_dna.schema.json
    jsonschema.validate(instance=props["style_dna"], schema=style_schema)

    # 2. Validate scenes_data structure and each scene item against schemas/scene.schema.json
    scenes_data = props["scenes_data"]
    assert scenes_data["fps"] == 24
    assert scenes_data["width"] == 1920
    assert scenes_data["height"] == 1080
    scenes = scenes_data["scenes"]
    assert len(scenes) == 11
    assert scenes[0]["start_s"] == 0.0
    assert scenes[-1]["end_s"] == 30.0

    # Validate against scene_schema with minItems adjusted only for the 30s (11-scene) showcase fixture
    fixture_schema = json.loads(json.dumps(scene_schema))
    fixture_schema["properties"]["scenes"]["minItems"] = 11
    jsonschema.validate(instance=scenes_data, schema=fixture_schema)

    # Check contiguous timing, <= 14s per scene, all 11 components covered, and valid SVG kit asset IDs
    expected_components = set(scene_schema["properties"]["scenes"]["items"]["properties"]["component"]["enum"])
    found_components = set()
    kit_ids = _asset_kit_ids()
    assert len(kit_ids) >= 30

    for idx, sc in enumerate(scenes):
        if idx > 0:
            assert sc["start_s"] == scenes[idx - 1]["end_s"]
        assert 0 < (sc["end_s"] - sc["start_s"]) <= 14.0
        found_components.add(sc["component"])
        if sc["component"] == "IllustrationScene":
            for layer in sc["props"].get("layers", []):
                assert layer["asset"] in kit_ids, f"Unknown asset {layer['asset']}"

    assert found_components == expected_components


def test_starter_themes_pass_schema_and_style_distance():
    style_schema = json.loads(Path("schemas/style_dna.schema.json").read_text(encoding="utf-8"))
    dnas = {}
    for slug in ("the-quiet-standard", "chokepoint-atlas", "nopenena-lowa"):
        dna = _extract_theme_dna_from_ts(Path(f"remotion/src/themes/{slug}.ts"))
        jsonschema.validate(instance=dna, schema=style_schema)
        dnas[slug] = dna

    report = style_distance.network_report(dnas, min_dist=0.35)
    assert report["ok"] is True, f"Starter themes too similar: {report}"


def test_remotion_components_static_guardrails():
    comp_dir = Path("remotion/src/components")
    files = sorted(comp_dir.glob("*.tsx"))
    assert len(files) >= 11

    for f in files:
        txt = f.read_text(encoding="utf-8")
        assert "Math.random" not in txt, f"{f.name} uses Math.random"
        assert "Date.now" not in txt, f"{f.name} uses Date.now"
        assert "http://" not in txt and "https://" not in txt, f"{f.name} references external URL"
        assert "[{claim_id}]" not in txt and "[{sourceId}]" not in txt, f"{f.name} renders raw internal ledger ID"
        assert "SOURCE {sourceId" not in txt, f"{f.name} renders raw SOURCE ID"
        for m in re.finditer(r"fontSize\s*:\s*(\d+)", txt):
            size = int(m.group(1))
            assert size >= 20, f"{f.name} has fontSize {size} < 20"


def test_hand_drawn_circle_and_safe_frame_guardrails():
    hdc = Path("remotion/src/components/HandDrawnCircle.tsx").read_text(encoding="utf-8")
    assert 'viewBox="0 0 220 100"' in hdc
    assert 'preserveAspectRatio="none"' in hdc
    assert 'rx="102"' in hdc and 'ry="42"' in hdc

    theme_src = Path("remotion/src/theme.tsx").read_text(encoding="utf-8")
    assert "export const SafeFrame" in theme_src
    assert 'padding: "96px 128px"' in theme_src
    assert "export const TYPE_SCALE" in theme_src
    assert "RedMarkerOval" not in Path("remotion/src/components/FramedMedia.tsx").read_text(encoding="utf-8")


def test_transitions_and_showcase_no_debug_ids():
    tr_txt = Path("remotion/src/components/Transitions.tsx").read_text(encoding="utf-8")
    for name in ("WhipPan", "ZoomThrough", "ShutterFlash", "PaperSlide"):
        assert f"export const {name}" in tr_txt

    props = json.loads(Path("remotion/test/sample_props.json").read_text(encoding="utf-8"))
    transitions = {sc["props"].get("transition") for sc in props["scenes_data"]["scenes"]}
    assert transitions == {"WhipPan", "ZoomThrough", "ShutterFlash", "PaperSlide"}
    for sc in props["scenes_data"]["scenes"]:
        if sc["component"] in ("QuoteCard", "StatCounter", "SourceCard"):
            assert sc["props"].get("citation"), f"{sc['id']} missing human-readable citation"
            assert "sourceId" not in sc["props"] and "claim_id" not in sc["props"]


def test_showcase_covers_all_4_visual_worlds():
    props = json.loads(Path("remotion/test/sample_props.json").read_text(encoding="utf-8"))
    worlds = {sc["props"].get("worldOverride") for sc in props["scenes_data"]["scenes"]}
    assert worlds == {"gallery_spotlight", "vintage_collage", "dark_tactical_ui", "editorial_luxury"}


def test_audio_sfx_procedural_pack_and_cues(tmp_path):
    assert "marker_tick" in audio_sfx.SFX_NAMES
    sfx_paths = audio_sfx.synthesize_sfx_pack(tmp_path / "sfx")
    assert set(sfx_paths.keys()) == set(audio_sfx.SFX_NAMES)
    for p in sfx_paths.values():
        assert p.is_file() and p.stat().st_size > 1000

    bed = audio_sfx.synthesize_music_bed(4.0, tmp_path / "bed.wav")
    assert bed.is_file() and bed.stat().st_size > 100000

    props = json.loads(Path("remotion/test/sample_props.json").read_text(encoding="utf-8"))
    events = audio_sfx.plan_sfx_events(props["scenes_data"])
    assert len(events) >= 11
    sfx_track = audio_sfx.build_sfx_track(30.0, events, tmp_path / "sfx2", tmp_path / "sfx_mix.wav")
    assert sfx_track.is_file() and sfx_track.stat().st_size > 100000


def test_mix_documentary_audio_two_step_and_fallback(monkeypatch, tmp_path):
    import subprocess
    voice_wav = audio_sfx._write_mono_wav(tmp_path / "voice.wav", audio_sfx.np.zeros(48000))
    scenes_data = {"scenes": [{"id": "s1", "start_s": 0.0, "end_s": 1.0, "component": "Title", "props": {}}]}
    monkeypatch.setattr(audio_sfx.subprocess, "check_output", lambda *a, **kw: "1.0\n")

    # 1. Verify two-step mix uses asplit=2 and loudnorm+alimiter
    cmds = []

    def fake_run(cmd, **kw):
        cmds.append(cmd)
        Path(cmd[-1]).write_bytes(b"RIFFfakewav")
        return subprocess.CompletedProcess(cmd, 0, "", "")

    monkeypatch.setattr(audio_sfx.subprocess, "run", fake_run)
    out1 = audio_sfx.mix_documentary_audio(voice_wav, scenes_data, tmp_path / "mix1.wav", work_dir=tmp_path / "w1")
    assert out1.is_file()
    assert len(cmds) == 2
    assert "asplit=2[v_sc][v_mix]" in cmds[0][cmds[0].index("-filter_complex") + 1]
    assert "loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.95" in cmds[1][cmds[1].index("-af") + 1]

    # 2. Verify exit code 234 triggers stderr log + universal fallback mix
    fb_cmds = []

    def flaky_run(cmd, **kw):
        fb_cmds.append(cmd)
        if len(fb_cmds) == 1:
            return subprocess.CompletedProcess(cmd, 234, "", "Invalid argument in filtergraph")
        Path(cmd[-1]).write_bytes(b"RIFFfallback")
        return subprocess.CompletedProcess(cmd, 0, "", "")

    monkeypatch.setattr(audio_sfx.subprocess, "run", flaky_run)
    out2 = audio_sfx.mix_documentary_audio(voice_wav, scenes_data, tmp_path / "mix2.wav", work_dir=tmp_path / "w2")
    assert out2.is_file() and out2.read_bytes() == b"RIFFfallback"
    assert len(fb_cmds) == 2
    assert "dynaudnorm" in fb_cmds[1][fb_cmds[1].index("-filter_complex") + 1]


def test_media_fetcher_filters_licenses_and_caches(monkeypatch, tmp_path):
    class _Resp:
        def __init__(self, code, data=None, content=b""):
            self.status_code = code
            self._data = data
            self.content = content

        def json(self):
            return self._data

    def fake_get(url, params=None, headers=None, timeout=None):
        if "commons.wikimedia.org" in url:
            return _Resp(
                200,
                {
                    "query": {
                        "pages": {
                            "1": {
                                "index": 0,
                                "title": "File:NonCommercial.jpg",
                                "imageinfo": [{
                                    "mime": "image/jpeg",
                                    "width": 1200,
                                    "height": 800,
                                    "url": "https://upload.wikimedia.org/nc.jpg",
                                    "extmetadata": {"LicenseShortName": {"value": "CC BY-NC 4.0"}},
                                }],
                            },
                            "2": {
                                "index": 1,
                                "title": "File:DIN476.jpg",
                                "imageinfo": [{
                                    "mime": "image/jpeg",
                                    "width": 1200,
                                    "height": 800,
                                    "thumburl": "https://upload.wikimedia.org/din476.jpg",
                                    "descriptionurl": "https://commons.wikimedia.org/wiki/File:DIN476.jpg",
                                    "extmetadata": {"LicenseShortName": {"value": "Public domain"}, "Artist": {"value": "DIN"}},
                                }],
                            },
                        }
                    }
                },
            )
        return _Resp(200, content=b"\xff\xd8\xff" + b"0" * 3000)

    monkeypatch.setattr(media_fetcher.requests, "get", fake_get)
    rec = media_fetcher.fetch_image("DIN 476", tmp_path, filename="din476.jpg")
    assert rec is not None
    assert rec["license"] == "Public domain"
    assert (tmp_path / "din476.jpg").is_file()
    manifest = json.loads((tmp_path / "licenses.json").read_text(encoding="utf-8"))
    assert "din476.jpg" in manifest
