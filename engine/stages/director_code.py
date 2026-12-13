"""V3 AI Senior-Editor Code-Director: beat planning, bespoke TSX codegen, security gate, and tsc repair."""
import json
import os
from pathlib import Path
import re
import subprocess

from stages.common import (
    SCHEMAS_DIR,
    StageContext,
    StageResult,
    fill_prompt,
    load_json_artifact,
    load_prompt,
    parse_llm_json,
    save_file_artifact,
    save_json_artifact,
    ts_log,
)

TOOLKIT_API_REFERENCE = """
Imports:
  import React from "react";
  import { interpolate, spring } from "remotion";
  import {
    CameraWorld, ThreeStage, Gate, BurnFlash, ShutterCut, PaperSweepTransition, CloudVeilTransition,
    ArchivalPrint, BrollVideo, AnimatedMap, CustomSVGStage, PlaneIcon, GearsIcon,
    DocumentHighlight, TypeLabel, TypewriterStamp, Stamp, PenPath, wobblyEllipse,
    RedStringBoard, StringLine, TimelineTrack, MetricCallout, Roll,
    useLook, useSec, useProg, clamp, ease, easeInOut, type K
  } from "../toolkit";

Key Prop Signatures (NEVER pass .json paths into src/imageSrc/mapPlateSrc/paperSrc/deskSrc — ONLY .jpg/.png/.webp raster images):
    - useSec(): returns { f, fps, s, durationS, fr } — ALWAYS destructure `const { f, fps, s, durationS, fr } = useSec();` (NOT a number!).
  - CameraWorld: { keys: K[] ({ t: number; x: number; y: number; z?: number; r?: number; rx?: number; ry?: number }[]), children }
  - ThreeStage: { w?: number; h?: number; deskSrc?: string }
  - Gate: { shakes?: number[]; children }
  - TypewriterStamp: { kicker?: string; headline: string; stampText?: string; t: number; stampT?: number; x: number; y: number }
  - ArchivalPrint: { src: string; aspect?: number; w: number; keys: K[]; t0: number; caption?: string; paperSrc?: string; pin?: boolean; children?: React.ReactNode }
  - BrollVideo: { src: string; x: number; y: number; w: number; h?: number; t: number; dur?: number; rot?: number; label?: string }
  - AnimatedMap: { x: number; y: number; s?: number; rot?: number; mapPlateSrc?: string; paperSrc?: string; highlightIds?: string[]; routes?: {d:string;t:number;dur:number}[]; markers?: {x:number;y:number;t:number;label?:string}[]; svg?: React.ReactNode }
  - DocumentHighlight: { src?: string; title?: string; excerpt: string; highlightPhrase?: string; marginNote?: string; sourceLabel?: string; x: number; y: number; w?: number; t: number; dur?: number; rot?: number }
  - MetricCallout: { from?: number; to: number; unit?: string; label: string; sublabel?: string; x: number; y: number; t: number; dur?: number }
  - TimelineTrack: { events: { date: string; label: string; t: number }[]; x: number; y: number; w?: number; t: number }
  - RedStringBoard: { links: { a: [number, number]; b: [number, number]; t: number; sag?: number }[] }
  - CustomSVGStage: { x: number; y: number; w?: number; h?: number; t?: number; children: React.ReactNode }
  - Stamp: { text: string; t: number; x: number; y: number; rot?: number; size?: number }
"""

FORBIDDEN_PATTERNS = (
    r"\bfetch\s*\(",
    r"\bXMLHttpRequest\b",
    r"\beval\s*\(",
    r"\bnew\s+Function\b",
    r"\bFunction\s*\(",
    r"\brequire\s*\(",
    r"\bchild_process\b",
    r"""from\s+['"]fs['"]""",
    r"""from\s+['"]node:""",
    r"\bprocess\.env\b",
    r"\bMath\.random\s*\(",
    r"\bDate\.now\s*\(",
    r"https?://",
    r"<script",
)
ALLOWED_IMPORTS = {"react", "remotion", "../toolkit", "../looks"}
VALID_SFX = {
    "whoosh_deep", "whoosh_paper", "shutter_click", "ui_pop", "bass_boom",
    "riser_tension", "marker_tick", "key_click", "carriage_bell", "pen_scratch",
    "string_pull", "pin_tack", "stamp_slam", "film_flash", "map_burst", "projector_bed",
}


IMAGE_PROP_JSON_RE = re.compile(
    r"""(\b(?:src|imageSrc|mapSrc|mapPlateSrc|printSrc|paperSrc|deskSrc)\s*=\s*(?:\{\s*staticFile\(\s*)?["'])([^"']+\.json)(["']\s*\)?\s*\}?)""",
    re.IGNORECASE,
)


def _rewrite_json_image_props(txt: str, public_dir: Path | None = None) -> str:
    """Auto-rewrite any `.json` file accidentally placed inside an image prop to its `.png` sibling."""
    def _repl(match: re.Match) -> str:
        prefix, path_str, suffix = match.group(1), match.group(2), match.group(3)
        png_cand = re.sub(r"\.json$", ".png", path_str, flags=re.IGNORECASE)
        jpg_cand = re.sub(r"\.json$", ".jpg", path_str, flags=re.IGNORECASE)
        chosen = png_cand
        if public_dir is not None:
            if (public_dir / png_cand).is_file():
                chosen = png_cand
            elif (public_dir / jpg_cand).is_file():
                chosen = jpg_cand
            elif (public_dir / Path(path_str).parent / "mapplate.jpg").is_file():
                chosen = (Path(path_str).parent / "mapplate.jpg").as_posix()
        return f"{prefix}{chosen}{suffix}"

    return IMAGE_PROP_JSON_RE.sub(_repl, txt)


def sanitize_tsx(code: str, chapter_idx: int, public_dir: Path | None = None) -> str:
    """Validate generated TSX contains no dangerous APIs, unauthorized imports, or .json image props."""
    txt = str(code or "").strip()
    m = re.search(r"```(?:tsx|typescript|ts)?\s*([\s\S]*?)\s*```", txt)
    if m and "import " in m.group(1):
        txt = m.group(1).strip()

    for pat in FORBIDDEN_PATTERNS:
        if re.search(pat, txt, re.IGNORECASE):
            raise ValueError(f"forbidden_code_pattern:{pat}")

    for imp_m in re.finditer(r"""import\s+[\s\S]*?\s+from\s+['"]([^'"]+)['"]""", txt):
        mod = imp_m.group(1).strip()
        if mod not in ALLOWED_IMPORTS and not mod.startswith(("../", "./")):
            raise ValueError(f"unauthorized_import:{mod}")

    if public_dir is None:
        default_pub = SCHEMAS_DIR.parent / "remotion" / "public"
        public_dir = default_pub if default_pub.is_dir() else None
    txt = _rewrite_json_image_props(txt, public_dir=public_dir)
    if IMAGE_PROP_JSON_RE.search(txt):
        raise ValueError("json_path_in_image_prop")

    comp_name = f"Chapter_{chapter_idx}"
    if comp_name not in txt:
        raise ValueError(f"missing_component_export:{comp_name}")
    if "export default" not in txt:
        txt += f"\nexport default {comp_name};\n"
    return txt


def run_tsc_check(remotion_dir: Path) -> tuple[bool, str]:
    """Run `npx tsc --noEmit` in remotion/ and return (ok, combined_output)."""
    cmd = "npx tsc --noEmit" if os.name == "nt" else ["npx", "tsc", "--noEmit"]
    proc = subprocess.run(
        cmd,
        cwd=str(remotion_dir),
        shell=(os.name == "nt"),
        capture_output=True,
        text=True,
        timeout=90,
    )
    out = ((proc.stdout or "") + "\n" + (proc.stderr or "")).strip()
    return proc.returncode == 0, out


def update_chapters_registry(chapter_ids: list[int | str], generated_dir: Path) -> Path:
    """Write remotion/src/generated/chapters.ts exporting GENERATED_CHAPTERS cleanly."""
    generated_dir.mkdir(parents=True, exist_ok=True)
    uniq = []
    for cid in chapter_ids:
        s = str(cid)
        if s not in uniq:
            uniq.append(s)
    imports = "\n".join(f'import Chapter_{cid} from "./Chapter_{cid}";' for cid in uniq)
    entries = "\n".join(f'  "{cid}": Chapter_{cid},' for cid in uniq)
    body = (
        'import React from "react";\n'
        f"{imports}\n\n"
        "export type GeneratedChapterComponent = React.FC<{ startS?: number }>;\n\n"
        "export const GENERATED_CHAPTERS: Record<string, GeneratedChapterComponent> = {\n"
        f"{entries}\n"
        "};\n"
    )
    reg_path = generated_dir / "chapters.ts"
    reg_path.write_text(body, encoding="utf-8")
    return reg_path


def _format_numbered_error_context(tsc_out: str, tsx_code: str, chapter_idx: int) -> str:
    """Extract numbered source lines around every TypeScript error line in Chapter_<N>.tsx."""
    lines = tsx_code.splitlines()
    err_lines: list[int] = []
    pat = re.compile(rf"Chapter_{chapter_idx}\.tsx[(\:](\d+)")
    for m in pat.finditer(tsc_out):
        ln = int(m.group(1))
        if ln not in err_lines:
            err_lines.append(ln)
    if not err_lines:
        err_lines = [1]

    blocks: list[str] = []
    seen_ranges: list[tuple[int, int]] = []
    for ln in err_lines[:6]:
        lo = max(1, ln - 4)
        hi = min(len(lines), ln + 4)
        if any(a <= ln <= b for a, b in seen_ranges):
            continue
        seen_ranges.append((lo, hi))
        snippet = "\n".join(
            f"{'>' if i == ln else ' '} {i:3d} | {lines[i - 1]}"
            for i in range(lo, hi + 1)
        )
        blocks.append(snippet)
    return "\n---\n".join(blocks)


def _validate_beat_plan(raw, duration_s: float) -> dict:
    data = parse_llm_json(raw)
    if not isinstance(data, dict):
        raise ValueError("plan_not_dict")
    beats = data.get("beats") or []
    cam_keys = data.get("cam_keys") or []
    if not isinstance(beats, list) or len(beats) < 2:
        raise ValueError("plan_needs_at_least_2_beats")
    if not isinstance(cam_keys, list) or len(cam_keys) < 2:
        raise ValueError("plan_needs_cam_keys")
    for a, b in zip(beats, beats[1:]):
        if a.get("type") and a.get("type") == b.get("type"):
            raise ValueError(f"consecutive_duplicate_beat_type:{a.get('type')}")
    return data


def _extract_code_and_cues(raw, chapter_idx: int) -> tuple[str, list[dict]]:
    txt = str(raw or "").strip()
    tsx_code = ""
    cues: list[dict] = []
    try:
        obj = parse_llm_json(txt)
        if isinstance(obj, dict) and isinstance(obj.get("tsx"), str):
            tsx_code = obj["tsx"]
            cues = [c for c in (obj.get("sfx_cues") or []) if isinstance(c, dict)]
    except Exception:
        m = re.search(r"```(?:tsx|typescript|ts)\s*([\s\S]*?)\s*```", txt)
        if m:
            tsx_code = m.group(1)
    if not tsx_code:
        raise ValueError("missing_tsx_in_director_output")
    clean_tsx = sanitize_tsx(tsx_code, chapter_idx)
    clean_cues = [
        {"t": round(float(c.get("t") or 0.0), 3), "sfx": c["sfx"], "gain_db": float(c.get("gain_db", -14))}
        for c in cues
        if c.get("sfx") in VALID_SFX
    ]
    return clean_tsx, clean_cues


def _build_fallback_chapter_tsx(chapter_idx: int, plan: dict, manifest: dict, duration_s: float) -> tuple[str, list[dict]]:
    """Deterministic fallback chapter compiler if LLM TSX fails 3 tsc repair loops."""
    beats = list(plan.get("beats") or [])
    if not beats:
        beats = [
            {"id": "b01", "type": "date_card", "start_s": 0.0, "end_s": duration_s * 0.5, "world_x": 960, "world_y": 540, "headline": "The Case File", "kicker": "ARCHIVE", "stamp": "VERIFIED"},
            {"id": "b02", "type": "metric_callout", "start_s": duration_s * 0.5, "end_s": duration_s, "world_x": 2100, "world_y": 640, "headline": "Documented Evidence", "metric": {"from": 0, "to": 1925, "unit": "RECORD"}},
        ]

    # Build strictly increasing cam keyframes
    cam_lines = []
    last_t = -1.0
    for idx, b in enumerate(beats):
        t_val = round(max(last_t + 0.2, float(b.get("start_s") or idx * 3.0)), 3)
        last_t = t_val
        wx = float(b.get("world_x") or (960 + idx * 1150))
        wy = float(b.get("world_y") or (540 + (idx % 2) * 320))
        z = 1.0 + (idx % 2) * 0.06
        r = (-1.2 if idx % 2 else 1.1)
        cam_lines.append(f"  {{ t: {t_val}, x: {wx:.0f}, y: {wy:.0f}, z: {z:.2f}, r: {r:.2f}, rx: 0.8, ry: {(-0.7 if idx % 2 else 0.7):.2f} }},")
    end_t = round(max(last_t + 0.5, duration_s), 3)
    last_b = beats[-1]
    cam_lines.append(f"  {{ t: {end_t}, x: {float(last_b.get('world_x') or 960):.0f}, y: {float(last_b.get('world_y') or 540):.0f}, z: 1.08, r: 0, rx: 0.4, ry: 0 }},")

    tex = manifest.get("textures") or {}
    desk_val = str(tex.get("desk") or "").strip()
    paper_val = str(tex.get("paper") or "").strip()
    map_plate_val = str(tex.get("mapplate") or "").strip()
    desk_prop = f" deskSrc={json.dumps(desk_val)}" if desk_val else ""
    paper_prop = f" paperSrc={json.dumps(paper_val)}" if paper_val else ""
    map_plate_prop = f" mapPlateSrc={json.dumps(map_plate_val)}" if map_plate_val else ""
    photos = manifest.get("photos") or []
    videos = manifest.get("videos") or []

    elements = []
    sfx_cues = list(plan.get("sfx_cues") or [])
    shakes = []
    for idx, b in enumerate(beats):
        bt = str(b.get("type") or "hero_print")
        st = round(float(b.get("start_s") or 0.0), 3)
        en = round(float(b.get("end_s") or (st + 4.0)), 3)
        dur = round(max(1.5, en - st), 2)
        wx = float(b.get("world_x") or (960 + idx * 1150))
        wy = float(b.get("world_y") or (540 + (idx % 2) * 320))
        headline = json.dumps(str(b.get("headline") or "Archival Evidence")[:90])
        kicker = json.dumps(str(b.get("kicker") or "DOSSIER")[:32].upper())
        stamp = json.dumps(str(b.get("stamp") or "VERIFIED")[:24].upper())
        ph = photos[idx % len(photos)] if photos else None

        if bt in ("date_card", "stamp_finale"):
            shakes.append(round(st + 0.75, 2))
            elements.append(f'        <TypewriterStamp kicker={{{kicker}}} headline={{{headline}}} stampText={{{stamp}}} t={{{st}}} stampT={{{round(st + 0.75, 2)}}} x={{{wx:.0f}}} y={{{wy:.0f}}} />')
            sfx_cues.append({"t": round(st + 0.75, 2), "sfx": "stamp_slam", "gain_db": -11})
        elif bt == "document_highlight":
            ex = json.dumps(str(b.get("headline") or b.get("excerpt") or "Archival record confirmed in Paris.")[:140])
            hi = json.dumps(str(b.get("highlight_phrase") or "")[:40])
            src_img = f'src={{{json.dumps(ph["src"])}}}' if ph else ""
            elements.append(f'        <DocumentHighlight {src_img} title={{{kicker}}} excerpt={{{ex}}} highlightPhrase={{{hi}}} x={{{wx:.0f}}} y={{{wy:.0f}}} t={{{st}}} dur={{{dur}}} />')
            sfx_cues.append({"t": round(st + 0.35, 2), "sfx": "pen_scratch", "gain_db": -14})
        elif bt == "broll_video" and videos:
            vid = videos[idx % len(videos)]
            elements.append(f'        <BrollVideo src={{{json.dumps(vid["src"])}}} x={{{wx:.0f}}} y={{{wy:.0f}}} w={{1080}} t={{{st}}} dur={{{dur}}} label={{{kicker}}} />')
            sfx_cues.append({"t": st, "sfx": "film_flash", "gain_db": -15})
        elif bt == "animated_map":
            elements.append(f'        <AnimatedMap x={{{wx - 700:.0f}}} y={{{wy - 420:.0f}}} s={{0.58}}{map_plate_prop}{paper_prop} highlightIds={{["france", "europe"]}} markers={{[{{ x: 1180, y: 540, t: {round(st + 0.3, 2)}, label: "ARCHIVE" }}]}} />')
            sfx_cues.append({"t": round(st + 0.3, 2), "sfx": "map_burst", "gain_db": -14})
        elif bt == "metric_callout":
            met = b.get("metric") or {}
            m_to = int(met.get("to") or 1925)
            m_unit = json.dumps(str(met.get("unit") or ""))
            elements.append(f'        <MetricCallout from={{0}} to={{{m_to}}} unit={{{m_unit}}} label={{{kicker}}} sublabel={{{headline}}} x={{{wx:.0f}}} y={{{wy:.0f}}} t={{{st}}} dur={{1.1}} />')
            sfx_cues.append({"t": round(st + 0.2, 2), "sfx": "ui_pop", "gain_db": -14})
        elif bt == "timeline_track":
            elements.append(f'        <TimelineTrack events={{[{{ date: "1925", label: {headline}, t: {round(st + 0.2, 2)} }}, {{ date: "ARCHIVE", label: "Public Record Verified", t: {round(st + 1.0, 2)} }}]}} x={{{wx:.0f}}} y={{{wy:.0f}}} t={{{st}}} />')
            sfx_cues.append({"t": round(st + 0.2, 2), "sfx": "marker_tick", "gain_db": -14})
        elif bt == "custom_svg":
            elements.append(f'        <CustomSVGStage x={{{wx:.0f}}} y={{{wy:.0f}}} w={{880}} h={{520}} t={{{st}}}><GearsIcon x={{280}} y={{260}} r={{78}} speed={{1.5}} /><GearsIcon x={{460}} y={{260}} r={{58}} speed={{-2.0}} /></CustomSVGStage>')
            sfx_cues.append({"t": st, "sfx": "whoosh_deep", "gain_db": -15})
        elif ph:
            elements.append(f'        <ArchivalPrint src={{{json.dumps(ph["src"])}}} aspect={{{float(ph.get("aspect") or 1.45):.3f}}} w={{840}} keys={{[{{ t: {st}, x: {wx:.0f}, y: {wy:.0f}, r: {(-2.0 if idx % 2 else 2.2)} }}]}} t0={{{st}}}{paper_prop} caption={{{headline}}} />')
            sfx_cues.append({"t": st, "sfx": "whoosh_paper", "gain_db": -13})
        else:
            elements.append(f'        <TypewriterStamp kicker={{{kicker}}} headline={{{headline}}} t={{{st}}} x={{{wx:.0f}}} y={{{wy:.0f}}} />')
            sfx_cues.append({"t": st, "sfx": "key_click", "gain_db": -15})

    tsx = (
        'import React from "react";\n'
        'import {\n'
        '  AnimatedMap, ArchivalPrint, BrollVideo, CameraWorld, CustomSVGStage,\n'
        '  DocumentHighlight, Gate, GearsIcon, MetricCallout, ThreeStage,\n'
        '  TimelineTrack, TypewriterStamp, type K,\n'
        '} from "../toolkit";\n\n'
        "const CAM: K[] = [\n"
        + "\n".join(cam_lines)
        + "\n];\n\n"
        f"export const Chapter_{chapter_idx}: React.FC<{{ startS?: number }}> = () => {{\n"
        "  return (\n"
        f"    <Gate shakes={{{json.dumps(shakes)}}}>\n"
        "      <CameraWorld keys={CAM}>\n"
        f"        <ThreeStage w={{6400}} h={{4200}}{desk_prop} />\n"
        + "\n".join(elements)
        + "\n      </CameraWorld>\n"
        "    </Gate>\n"
        "  );\n"
        "};\n\n"
        f"export default Chapter_{chapter_idx};\n"
    )
    valid_cues = [c for c in sfx_cues if c.get("sfx") in VALID_SFX]
    return tsx, valid_cues


def generate_chapter(
    chapter_idx: int,
    *,
    sentences: list[dict],
    words: list[dict],
    look_name: str,
    manifest: dict,
    duration_s: float,
    router,
    remotion_dir: Path,
    max_tsc_retries: int = 3,
    existing_chapter_ids: list[int | str] | None = None,
) -> dict:
    """Plan, generate, sanitize, compile-check, and auto-repair one bespoke Chapter_<N>.tsx."""
    plan_tmpl = load_prompt("director_plan")
    code_tmpl = load_prompt("director_code")
    repair_tmpl = load_prompt("director_repair")

    plan_prompt = fill_prompt(
        plan_tmpl,
        chapter_index=chapter_idx,
        duration_s=round(duration_s, 2),
        look_name=look_name,
        sentences=[{"id": s.get("id"), "start_s": s.get("start_s"), "end_s": s.get("end_s"), "text": s.get("display_text") or s.get("text")} for s in sentences],
        words_sample=words[:80],
        assets_manifest=manifest,
    )
    plan_holder: dict = {}

    def _val_plan(raw) -> bool:
        plan_holder["plan"] = _validate_beat_plan(raw, duration_s)
        return True

    res_plan = router.run("director_plan", plan_prompt, validate=_val_plan)
    beat_plan = plan_holder["plan"]
    ts_log(f"director: chapter={chapter_idx} plan ready ({len(beat_plan['beats'])} beats via {res_plan['model']})")

    code_prompt = fill_prompt(
        code_tmpl,
        chapter_index=chapter_idx,
        duration_s=round(duration_s, 2),
        look_name=look_name,
        beat_plan=beat_plan,
        assets_manifest=manifest,
        toolkit_api=TOOLKIT_API_REFERENCE,
    )
    code_holder: dict = {}

    def _val_code(raw) -> bool:
        tsx_src, cues = _extract_code_and_cues(raw, chapter_idx)
        code_holder["tsx"] = tsx_src
        code_holder["cues"] = cues
        return True

    res_code = router.run("director_code", code_prompt, validate=_val_code)
    tsx_code = code_holder["tsx"]
    sfx_cues = code_holder["cues"] or list(beat_plan.get("sfx_cues") or [])
    code_model = res_code["model"]

    generated_dir = remotion_dir / "src" / "generated"
    generated_dir.mkdir(parents=True, exist_ok=True)
    tsx_path = generated_dir / f"Chapter_{chapter_idx}.tsx"
    tsx_path.write_text(tsx_code, encoding="utf-8")

    reg_ids = list(existing_chapter_ids or [])
    if chapter_idx not in reg_ids and str(chapter_idx) not in [str(x) for x in reg_ids]:
        reg_ids.append(chapter_idx)
    update_chapters_registry(reg_ids, generated_dir)

    repairs = 0
    used_fallback = False
    ok_tsc, tsc_out = run_tsc_check(remotion_dir)
    while not ok_tsc and repairs < max_tsc_retries:
        repairs += 1
        ts_log(f"[WARN] director tsc error on Chapter_{chapter_idx}.tsx (retry {repairs}/{max_tsc_retries}):\n{tsc_out[:1200]}")
        numbered_ctx = _format_numbered_error_context(tsc_out, tsx_code, chapter_idx)
        rep_prompt = fill_prompt(
            repair_tmpl,
            chapter_index=chapter_idx,
            tsc_errors=tsc_out[:2000],
            numbered_context=numbered_ctx,
            tsx_code=tsx_code,
        )
        rep_holder: dict = {}

        def _val_rep(raw) -> bool:
            tsx_src, _ = _extract_code_and_cues(raw, chapter_idx)
            rep_holder["tsx"] = tsx_src
            return True

        try:
            router.run("director_code", rep_prompt, validate=_val_rep)
            tsx_code = rep_holder["tsx"]
            tsx_path.write_text(tsx_code, encoding="utf-8")
            ok_tsc, tsc_out = run_tsc_check(remotion_dir)
        except Exception as exc:
            ts_log(f"[WARN] director repair attempt {repairs} failed: {str(exc)[:160]}")
            break

    if not ok_tsc:
        ts_log(f"[WARN] Falling back to deterministic compiled Chapter_{chapter_idx}.tsx after {repairs} tsc retries")
        tsx_code, fb_cues = _build_fallback_chapter_tsx(chapter_idx, beat_plan, manifest, duration_s)
        tsx_path.write_text(tsx_code, encoding="utf-8")
        if not sfx_cues:
            sfx_cues = fb_cues
        used_fallback = True
        ok_tsc, tsc_out = run_tsc_check(remotion_dir)
        if not ok_tsc:
            raise RuntimeError(f"Deterministic fallback Chapter_{chapter_idx}.tsx failed tsc: {tsc_out[:400]}")

    return {
        "chapter_id": str(chapter_idx),
        "tsx_path": str(tsx_path),
        "sfx_cues": [c for c in sfx_cues if c.get("sfx") in VALID_SFX],
        "plan": beat_plan,
        "models": {"plan": res_plan["model"], "code": code_model},
        "repaired": repairs,
        "used_fallback": used_fallback,
    }


def run(job: dict, ctx: StageContext) -> StageResult:
    """Pipeline stage adapter for full multi-chapter V3 code-directed rendering."""
    timed = load_json_artifact(ctx, "script_timed.json")
    manifest = load_json_artifact(ctx, "assets_manifest.json")
    try:
        words = load_json_artifact(ctx, "words.json")
    except Exception:
        words = []

    sentences = list(timed.get("sentences") or [])
    by_ch: dict[int, list[dict]] = {}
    for s in sentences:
        by_ch.setdefault(int(s.get("chapter") or 0), []).append(s)

    look_name = str((ctx.style_dna or {}).get("look") or "noir_3d_archive")
    remotion_dir = SCHEMAS_DIR.parent / "remotion"

    chapter_entries = []
    all_cues = []
    ch_ids = sorted(by_ch.keys())
    for ch_id in ch_ids:
        ch_sents = by_ch[ch_id]
        st = float(ch_sents[0]["start_s"])
        en = float(ch_sents[-1]["end_s"])
        dur = max(2.0, en - st)
        shifted_sents = [{**s, "start_s": round(float(s["start_s"]) - st, 3), "end_s": round(float(s["end_s"]) - st, 3)} for s in ch_sents]
        shifted_words = [
            {"word": w["word"], "start": round(float(w["start"]) - st, 3), "end": round(float(w["end"]) - st, 3)}
            for w in words
            if st <= float(w.get("start") or 0.0) <= en
        ]
        res = generate_chapter(
            ch_id,
            sentences=shifted_sents,
            words=shifted_words,
            look_name=look_name,
            manifest=manifest,
            duration_s=dur,
            router=ctx.router,
            remotion_dir=remotion_dir,
            existing_chapter_ids=ch_ids,
        )
        chapter_entries.append({"id": str(ch_id), "start_s": st, "end_s": en, "transition": "burn" if ch_id % 2 == 0 else "paper"})
        for cue in res["sfx_cues"]:
            all_cues.append({**cue, "t": round(float(cue["t"]) + st, 3)})
        save_file_artifact(ctx, job["id"], f"chapter_tsx_{ch_id}", f"Chapter_{ch_id}.tsx", Path(res["tsx_path"]))

    save_json_artifact(ctx, job["id"], "sfx_cues", "sfx_cues.json", {"cues": all_cues})
    props_key = save_json_artifact(
        ctx,
        job["id"],
        "generated_props",
        "generated_props.json",
        {"look": look_name, "fps": 24, "width": 1920, "height": 1080, "chapters": chapter_entries},
    )
    return StageResult(next_state="render", keys={"scenes_key": props_key}, meta={"chapters": len(chapter_entries)})
