#!/usr/bin/env python3
"""UNDERCURRENT V10 — DeepSeek AI Remotion TSX Scene Coder + Automatic `tsc --noEmit` Self-Healing Loop!"""
from __future__ import annotations
import concurrent.futures, json, os, re, subprocess, sys, urllib.request
from typing import Any

BANNED_PLACEHOLDERS = [
    "BEFORE (22)",
    "AFTER (94)",
    "FACTOR 1",
    "FACTOR 2",
    "Common illusion",
    "Verified truth",
    "STEP 1",
    "SURFACE (10% VISIBLE)",
]

KIT_CHEATSHEET = """
AVAILABLE IMPORTS (use ONLY these exact imports & props!):
```tsx
import React from "react";
import { SceneProps } from "../types";
import {
  SketchCanvas,    // <SketchCanvas surface={meta.surface} palette={palette} zoomFrom={1} zoomTo={1.05} panX={0} panY={0}>{children}</SketchCanvas>
  LivePath,        // INSIDE <svg>: <LivePath d="M 100 100 L 300 200" start={0.5} end={1.8} color="#1a1f28" width={6} fill="#fde047" fillOpacity={0.6} dashed={false} />
  LiveArrow,       // INSIDE <svg>: <LiveArrow from={[x1,y1]} via={[cx,cy]} to={[x2,y2]} start={1.0} end={1.8} color={palette.accent} width={7} seed={3} />
  LiveCircle,      // INSIDE <svg>: <LiveCircle cx={500} cy={400} rx={160} ry={110} start={1.2} end={2.1} color={palette.accent} width={7} fill="#fde047" />
  LiveBox,         // INSIDE <svg>: <LiveBox x={100} y={200} w={420} h={280} start={0.4} end={1.2} stroke={palette.ink} fill="#ffffff" width={5} />
  LiveLine,        // INSIDE <svg>: <LiveLine x1={100} y1={180} x2={700} y2={176} start={0.4} end={1.1} color={palette.accent} width={7} />
  HandText,        // HTML overlay: <HandText text="..." x={80} y={60} w={820} start={0.2} dur={0.9} size={64} color={palette.ink} highlightWords={["KEY"]} highlightColor={palette.highlighter} font="impact|brush|hand|mono" align="left|center|right" rotate={-1} language={language} />
  PinnedPhoto,     // HTML overlay: <PinnedPhoto colorSrc={a0.colorSrc} sketchSrc={a0.sketchSrc} mode="sketch_to_color|polaroid|ink_multiply|full_bleed|film_frame" x={1020} y={140} w={780} h={560} start={0.5} colorRevealAt={2.4} caption={a0.caption} tapeColor={palette.accent} rotate={2} language={language} />
  StickyNote,      // HTML overlay: <StickyNote x={120} y={640} w={320} text="..." color="#FEF08A" start={3.2} rotate={-2.5} language={language} />
  CountBadge,      // HTML overlay: <CountBadge from={0} to={200} prefix="" suffix="%" label="SHORT LABEL" x={1320} y={120} start={2.0} dur={1.2} color={palette.accent} rotate={2} language={language} />
  SketchCharacter, // INSIDE <svg>: <SketchCharacter pose="idea|shocked|confused|smug|celebrate|stressed" x={120} y={560} scale={1.15} start={0.8} tieColor={palette.accent2} />
  SketchProp,      // INSIDE <svg>: <SketchProp prop="lightbulb|gears|chart_up_laptop|chart_crash|cobra_coins|keyboard_jam|mountain_peak|brain_sparks|iceberg|scales|magnifying_eye|clock_trap|rocket|dominoes|lock_chain|crowd_spotlight" x={500} y={320} scale={0.9} start={1.2} />
  ArtistHand,      // INSIDE <svg> (LAST CHILD!): <ArtistHand waypoints={[[0.2, 160, 180, palette.ink], [3.5, 860, 420, palette.accent], [8.0, 1400, 650, palette.accent2]]} />
} from "../WhiteboardKit";
```
STRICT RULES FOR ZERO TS ERRORS:
1. Export EXACTLY `export const Scene_XX: React.FC<SceneProps> = ({ meta, palette, language }) => { ... };` (matching the scene ID!).
2. Canvas is 1920 x 1080. Keep ALL elements inside x: 60..1860, y: 45..1030 so NOTHING clips or overlaps!
3. Put ALL SVG primitives (`LivePath`, `LiveArrow`, `LiveCircle`, `LiveBox`, `LiveLine`, `SketchCharacter`, `SketchProp`, `ArtistHand`) INSIDE a single `<svg width={1920} height={1080} style={{ position: "absolute", inset: 0, pointerEvents: "none" }}>...</svg>` layer!
4. Put ALL HTML components (`HandText`, `PinnedPhoto`, `StickyNote`, `CountBadge`) directly inside `<SketchCanvas>` (NOT inside `<svg>`)!
5. If `meta.assets` has photos (`const a0 = meta.assets?.[0]; const a1 = meta.assets?.[1];`), YOU MUST RENDER THEM using `<PinnedPhoto>` wrapped in `{a0 ? <PinnedPhoto ... /> : null}`!
6. If `meta.surface` is `"dark_chalkboard"` or `"blueprint"`, use bright chalk colors (`#f8fafc`, `#fde047`, `#38bdf8`, `#fb7185`) instead of dark `#1a1f28`!
7. Synchronize visual reveals to the exact `sentences` timestamps (`start` prop) across the FULL duration so new drawings, arrows, photos, and notes keep unfolding as the narrator speaks!
8. NEVER write generic placeholders like "BEFORE (22)", "FACTOR 1", "STEP 1", "MYTH", "Common illusion". Every label MUST come from THIS scene's actual story!
9. Output ONLY pure valid TSX code (no prose before/after).
"""


def _strip_code_fences(raw: str) -> str:
    s = raw.strip()
    m = re.search(r"```(?:tsx|typescript|ts|jsx)?\s*\n(.*?)```", s, flags=re.DOTALL | re.IGNORECASE)
    if m:
        s = m.group(1).strip()
    else:
        s = re.sub(r"^```(?:tsx|typescript|ts|jsx)?\s*|\s*```$", "", s, flags=re.IGNORECASE | re.MULTILINE).strip()
    return s


def _call_deepseek_coder(prompt: str, temperature: float = 0.55, timeout: int = 90) -> str:
    relay_key = os.environ.get("RELAY_API_KEY", "").strip()
    relay_base = os.environ.get("RELAY_BASE_URL", "https://api.relaymodels.com/v1").rstrip("/")
    gemini_key = os.environ.get("GEMINI_API_KEY", "").strip()

    if relay_key:
        for model in ["deepseek-v4.1-flash", "deepseek-v4-flash", "qwen3.7-plus", "mimo-v2.6-pro"]:
            try:
                body = json.dumps({
                    "model": model,
                    "temperature": temperature,
                    "max_tokens": 3600,
                    "messages": [
                        {"role": "system", "content": "You are a senior Remotion & SVG motion-graphics engineer. Output ONLY clean, compilable TypeScript React (.tsx) code with ZERO markdown commentary."},
                        {"role": "user", "content": prompt},
                    ],
                }).encode("utf-8")
                req = urllib.request.Request(f"{relay_base}/chat/completions", data=body, headers={"Authorization": f"Bearer {relay_key}", "Content-Type": "application/json"})
                with urllib.request.urlopen(req, timeout=timeout) as r:
                    res = json.loads(r.read().decode("utf-8"))
                code = _strip_code_fences(res["choices"][0]["message"]["content"])
                if "export const " in code and "SketchCanvas" in code:
                    return code
            except Exception as exc:
                print(f"[v10/coder] Relay:{model} skipped ({str(exc)[:80]})", file=sys.stderr, flush=True)

    if gemini_key:
        for gm in ["gemini-2.5-flash", "gemini-2.0-flash"]:
            try:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{gm}:generateContent?key={gemini_key}"
                body = json.dumps({"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"temperature": temperature}}).encode("utf-8")
                req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
                with urllib.request.urlopen(req, timeout=timeout) as r:
                    res = json.loads(r.read().decode("utf-8"))
                code = _strip_code_fences(res["candidates"][0]["content"]["parts"][0]["text"])
                if "export const " in code and "SketchCanvas" in code:
                    return code
            except Exception as exc:
                print(f"[v10/coder] Gemini:{gm} skipped ({str(exc)[:80]})", file=sys.stderr, flush=True)
    return ""


def build_guaranteed_custom_fallback_tsx(scene: dict[str, Any], idx: int) -> str:
    """Data-driven fallback ONLY if LLM or tsc repair fails on a single scene. ZERO generic placeholders!"""
    sid = scene["id"]
    is_dark = scene.get("surface") in ("dark_chalkboard", "blueprint")
    ink_expr = '"#f8fafc"' if is_dark else "palette.ink"
    sub_expr = '"#cbd5e1"' if is_dark else "palette.inkSoft"
    dur = max(4.0, float(scene.get("duration_s", 16.0)))
    sents = scene.get("sentences") or [{"text": scene.get("headline", ""), "start_s": 0.2, "end_s": dur}]
    s0 = json.dumps(str(sents[0]["text"])[:115])
    s1 = json.dumps(str(sents[1]["text"])[:115]) if len(sents) > 1 else json.dumps(str(scene.get("chapter_title", ""))[:85])
    s2 = json.dumps(str(sents[-1]["text"])[:115]) if len(sents) > 2 else s0
    t1 = round(float(sents[1]["start_s"]) if len(sents) > 1 else dur * 0.38, 2)
    t2 = round(float(sents[-1]["start_s"]) if len(sents) > 2 else dur * 0.70, 2)
    variant = idx % 4

    if variant == 0:
        return (
            'import React from "react";\n'
            'import { SceneProps } from "../types";\n'
            'import { ArtistHand, HandText, LiveArrow, LiveLine, PinnedPhoto, SketchCanvas, StickyNote } from "../WhiteboardKit";\n\n'
            f'export const {sid}: React.FC<SceneProps> = ({{ meta, palette, language }}) => {{\n'
            '  const a0 = meta.assets?.[0];\n'
            '  return (\n'
            '    <SketchCanvas surface={meta.surface} palette={palette} zoomFrom={1.0} zoomTo={1.045} panX={-18}>\n'
            f'      <HandText text={{meta.headline}} x={{85}} y={{62}} w={{960}} start={{0.15}} dur={{0.9}} size={{76}} font="impact" color={{{ink_expr}}} language={{language}} />\n'
            f'      <HandText text={{{s0}}} x={{85}} y={{225}} w={{860}} start={{0.6}} dur={{1.6}} size={{42}} font="hand" color={{{sub_expr}}} language={{language}} />\n'
            f'      <StickyNote x={{95}} y={{560}} w={{460}} text={{{s1}}} color="#FEF08A" start={{{t1}}} rotate={{-2}} language={{language}} />\n'
            f'      {{a0 ? <PinnedPhoto colorSrc={{a0.colorSrc}} sketchSrc={{a0.sketchSrc}} mode="polaroid" x={{1040}} y={{135}} w={{780}} h={{610}} start={{0.4}} colorRevealAt={{{round(t1 + 0.4, 2)}}} caption={{a0.caption}} tapeColor={{palette.accent}} rotate={{2.2}} language={{language}} /> : null}}\n'
            '      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, pointerEvents: "none" }}>\n'
            '        <LiveLine x1={85} y1={172} x2={760} y2={168} start={0.35} end={1.1} color={palette.accent} width={8} />\n'
            f'        <LiveArrow from={{[590, 640]}} via={{[820, 540]}} to={{[1015, 520]}} start={{{t1}}} end={{{round(t1 + 0.9, 2)}}} color={{palette.accent}} width={{8}} />\n'
            f'        <ArtistHand waypoints={{[[0.2, 110, 170, palette.accent], [1.1, 760, 168, palette.accent], [{t1}, 620, 620, palette.accent], [{round(t1 + 0.9, 2)}, 1015, 520, palette.accent]]}} />\n'
            '      </svg>\n'
            '    </SketchCanvas>\n'
            '  );\n'
            '};\n'
        )
    if variant == 1:
        return (
            'import React from "react";\n'
            'import { SceneProps } from "../types";\n'
            'import { ArtistHand, HandText, LiveBox, LiveCircle, PinnedPhoto, SketchCanvas, StickyNote } from "../WhiteboardKit";\n\n'
            f'export const {sid}: React.FC<SceneProps> = ({{ meta, palette, language }}) => {{\n'
            '  const a0 = meta.assets?.[0];\n'
            '  return (\n'
            '    <SketchCanvas surface={meta.surface} palette={palette} zoomFrom={1.02} zoomTo={1.06} panY={-14}>\n'
            f'      {{a0 ? <PinnedPhoto colorSrc={{a0.colorSrc}} sketchSrc={{a0.sketchSrc}} mode="sketch_to_color" x={{95}} y={{170}} w={{860}} h={{600}} start={{0.25}} colorRevealAt={{{t1}}} caption={{a0.caption}} language={{language}} /> : null}}\n'
            '      <HandText text={meta.headline} x={1020} y={120} w={810} start={0.2} dur={0.9} size={74} font="impact" color={palette.accent} language={language} />\n'
            f'      <HandText text={{{s0}}} x={{1020}} y={{310}} w={{790}} start={{0.8}} dur={{1.5}} size={{40}} font="hand" color={{{ink_expr}}} language={{language}} />\n'
            f'      <StickyNote x={{1040}} y={{620}} w={{720}} text={{{s1}}} color="#BAE6FD" start={{{t1}}} rotate={{1.5}} language={{language}} />\n'
            '      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, pointerEvents: "none" }}>\n'
            '        <LiveBox x={1000} y={285} w={825} h={275} start={0.6} end={1.5} stroke={palette.accent2} fill="none" width={5} />\n'
            f'        <LiveCircle cx={{525}} cy={{470}} rx={{460}} ry={{330}} start={{{t2}}} end={{{round(t2 + 1.0, 2)}}} color={{palette.accent}} width={{7}} />\n'
            f'        <ArtistHand waypoints={{[[0.5, 1010, 290, palette.accent2], [1.5, 1810, 550, palette.accent2], [{t2}, 220, 320, palette.accent], [{round(t2 + 1.0, 2)}, 860, 620, palette.accent]]}} />\n'
            '      </svg>\n'
            '    </SketchCanvas>\n'
            '  );\n'
            '};\n'
        )
    if variant == 2:
        return (
            'import React from "react";\n'
            'import { SceneProps } from "../types";\n'
            'import { ArtistHand, HandText, LiveArrow, LiveLine, PinnedPhoto, SketchCanvas, SketchCharacter } from "../WhiteboardKit";\n\n'
            f'export const {sid}: React.FC<SceneProps> = ({{ meta, palette, language }}) => {{\n'
            '  const a0 = meta.assets?.[0];\n'
            '  return (\n'
            '    <SketchCanvas surface={meta.surface} palette={palette} zoomFrom={1.0} zoomTo={1.04}>\n'
            f'      <HandText text={{meta.headline}} x={{120}} y={{52}} w={{1680}} start={{0.15}} dur={{0.9}} size={{80}} font="impact" color={{{ink_expr}}} align="center" language={{language}} />\n'
            f'      {{a0 ? <PinnedPhoto colorSrc={{a0.colorSrc}} sketchSrc={{a0.sketchSrc}} mode="polaroid" x={{560}} y={{220}} w={{820}} h={{530}} start={{0.4}} colorRevealAt={{{t1}}} caption={{a0.caption}} rotate={{-1.5}} language={{language}} /> : null}}\n'
            f'      <HandText text={{{s0}}} x={{160}} y={{805}} w={{1600}} start={{{t1}}} dur={{1.6}} size={{42}} font="brush" color={{{ink_expr}}} align="center" language={{language}} />\n'
            '      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, pointerEvents: "none" }}>\n'
            '        <LiveLine x1={420} y1={158} x2={1500} y2={154} start={0.35} end={1.0} color={palette.accent} width={8} />\n'
            '        <SketchCharacter pose="idea" x={110} y={410} scale={1.2} start={0.9} tieColor={palette.accent2} />\n'
            '        <LiveArrow from={[370, 500]} via={[460, 410]} to={[545, 445]} start={1.3} end={2.1} color={palette.accent} width={8} />\n'
            '        <ArtistHand waypoints={[[0.3, 440, 158, palette.accent], [1.0, 1480, 154, palette.accent], [1.3, 380, 500, palette.accent], [2.1, 545, 445, palette.accent]]} />\n'
            '      </svg>\n'
            '    </SketchCanvas>\n'
            '  );\n'
            '};\n'
        )
    return (
        'import React from "react";\n'
        'import { SceneProps } from "../types";\n'
        'import { ArtistHand, HandText, LiveLine, PinnedPhoto, SketchCanvas, StickyNote } from "../WhiteboardKit";\n\n'
        f'export const {sid}: React.FC<SceneProps> = ({{ meta, palette, language }}) => {{\n'
        '  const a0 = meta.assets?.[0];\n'
        '  const a1 = meta.assets?.[1];\n'
        '  return (\n'
        '    <SketchCanvas surface={meta.surface} palette={palette} zoomFrom={1.0} zoomTo={1.05} panX={16}>\n'
        f'      <HandText text={{meta.headline}} x={{85}} y={{52}} w={{1750}} start={{0.15}} dur={{0.85}} size={{78}} font="impact" color={{{ink_expr}}} align="center" language={{language}} />\n'
        f'      {{a0 ? <PinnedPhoto colorSrc={{a0.colorSrc}} sketchSrc={{a0.sketchSrc}} mode="polaroid" x={{95}} y={{200}} w={{760}} h={{520}} start={{0.35}} colorRevealAt={{{t1}}} caption={{a0.caption}} rotate={{-2}} language={{language}} /> : null}}\n'
        f'      {{a1 ? <PinnedPhoto colorSrc={{a1.colorSrc}} sketchSrc={{a1.sketchSrc}} mode="sketch_to_color" x={{1045}} y={{200}} w={{770}} h={{520}} start={{{t1}}} colorRevealAt={{{t2}}} caption={{a1.caption}} rotate={{1.8}} language={{language}} /> : <StickyNote x={{1060}} y={{260}} w={{720}} text={{{s1}}} color="#FEF08A" start={{{t1}}} rotate={{1.5}} language={{language}} />}}\n'
        f'      <HandText text={{{s2}}} x={{140}} y={{790}} w={{1640}} start={{{t2}}} dur={{1.4}} size={{42}} font="hand" color={{{ink_expr}}} align="center" language={{language}} />\n'
        '      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, pointerEvents: "none" }}>\n'
        '        <LiveLine x1={960} y1={210} x2={960} y2={735} start={0.5} end={1.2} color={palette.accent} width={7} />\n'
        '        <ArtistHand waypoints={[[0.5, 960, 210, palette.accent], [1.2, 960, 735, palette.accent]]} />\n'
        '      </svg>\n'
        '    </SketchCanvas>\n'
        '  );\n'
        '};\n'
    )


def _has_banned_placeholders(code: str) -> list[str]:
    low = code.lower()
    return [p for p in BANNED_PLACEHOLDERS if p.lower() in low]


def _code_single_scene(
    scene: dict[str, Any],
    idx: int,
    topic: str,
    prior_summaries: list[str],
    language: str,
    offline_only: bool = False,
) -> str:
    sid = scene["id"]
    if offline_only:
        return build_guaranteed_custom_fallback_tsx(scene, idx)

    assets_desc = [
        {"index": i, "caption": a["caption"], "colorSrc": a["colorSrc"], "sketchSrc": a["sketchSrc"]}
        for i, a in enumerate(scene.get("assets") or [])
    ]
    sents_desc = [
        {"start_s": round(float(st["start_s"]), 2), "end_s": round(float(st["end_s"]), 2), "text": st["text"]}
        for st in (scene.get("sentences") or [])
    ]

    prompt = f"""Write a 100% ORIGINAL, visually captivating Remotion TSX component `{sid}` for a whiteboard documentary!
TOPIC: "{topic}"
SCENE ID: {sid} (Duration: {scene['duration_s']:.1f}s | Surface: "{scene['surface']}" | Language: "{language}")
HEADLINE: "{scene['headline']}"
CREATIVE VISUAL DIRECTION FOR THIS SCENE:
{scene['visual_concept']}

EXACT NARRATION TIMELINE (synchronize drawings, arrows, photos, sticky notes, and text to these exact timestamps!):
{json.dumps(sents_desc, indent=2, ensure_ascii=False)}

REAL VERIFIED PHOTOGRAPHS AVAILABLE IN `meta.assets` (YOU MUST VISIBLY DISPLAY THESE USING `<PinnedPhoto>`!):
{json.dumps(assets_desc, indent=2, ensure_ascii=False)}

RECENT SCENES ALREADY CODED (CREATE A COMPLETELY DIFFERENT SPATIAL COMPOSITION FROM THESE!):
{json.dumps(prior_summaries[-3:], indent=2)}

{KIT_CHEATSHEET}

MAKE IT FEEL HAND-CRAFTED BY A SENIOR HUMAN MOTION DESIGNER:
- Draw bespoke custom SVG artwork with `<LivePath d="..." ... />` directly illustrating the scene's actual physical objects, diagrams, maps, timelines, or curves!
- Pair custom hand-drawn vector art + real `<PinnedPhoto>` + `<HandText>` + `<LiveArrow>` + `<StickyNote>` / `<CountBadge>` / `<SketchCharacter>` cleanly across the 1920x1080 frame with ZERO overlap!
- Add `<ArtistHand waypoints={{[...]}} />` as the LAST element inside `<svg>` gliding smoothly across the main drawing moments from `0.2s` to `{max(2.0, scene['duration_s'] - 1.2):.1f}s`.
- Return ONLY the `.tsx` file contents!
"""
    code = _call_deepseek_coder(prompt, temperature=0.58)
    if code and f"export const {sid}" in code and not _has_banned_placeholders(code):
        return code
    print(f"[v10/coder] {sid}: LLM output missing/rejected -> using data-driven custom fallback", file=sys.stderr, flush=True)
    return build_guaranteed_custom_fallback_tsx(scene, idx)


def parse_tsc_errors_by_scene(tsc_output: str) -> dict[str, list[str]]:
    errors: dict[str, list[str]] = {}
    for ln in tsc_output.splitlines():
        m = re.search(r"(Scene_\d+)\.tsx\(([^)]+)\):\s*error\s+(TS\d+:.*)", ln)
        if m:
            sid = m.group(1)
            errors.setdefault(sid, []).append(f"Line {m.group(2)}: {m.group(3)}")
    return errors


def _repair_scene_with_deepseek(sid: str, broken_code: str, error_lines: list[str]) -> str:
    prompt = f"""Fix the TypeScript compiler error(s) in this Remotion component `{sid}.tsx` WITHOUT removing the rich visual artwork!

EXACT `tsc --noEmit` ERRORS:
{chr(10).join(error_lines[:8])}

{KIT_CHEATSHEET}

BROKEN CODE:
```tsx
{broken_code}
```

Return ONLY the fixed, valid `.tsx` code for `{sid}`!
"""
    fixed = _call_deepseek_coder(prompt, temperature=0.2, timeout=75)
    if fixed and f"export const {sid}" in fixed:
        return fixed
    return ""


def generate_and_compile_all_scenes(
    scenes: list[dict[str, Any]],
    topic: str,
    remotion_dir: str,
    language: str = "en",
    offline_only: bool = False,
    run_tsc: bool = True,
) -> dict[str, Any]:
    scenes_dir = os.path.join(remotion_dir, "src", "v10_coded", "scenes")
    os.makedirs(scenes_dir, exist_ok=True)
    for old_f in os.listdir(scenes_dir):
        if old_f.startswith("Scene_") and old_f.endswith(".tsx"):
            os.remove(os.path.join(scenes_dir, old_f))

    summaries = [f"{sc['id']} ({sc['surface']}): {sc['visual_concept'][:100]}" for sc in scenes]
    coded: dict[str, str] = {}
    print(f"[v10/coder] DeepSeek coding {len(scenes)} bespoke TSX scenes in parallel (4 workers)...", file=sys.stderr, flush=True)

    def _job(i: int) -> tuple[str, str]:
        sc = scenes[i]
        prior = summaries[max(0, i - 3) : i]
        code = _code_single_scene(sc, i, topic, prior, language, offline_only=offline_only)
        return sc["id"], code

    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        futs = [ex.submit(_job, i) for i in range(len(scenes))]
        for fu in concurrent.futures.as_completed(futs):
            sid, code = fu.result()
            coded[sid] = code
            open(os.path.join(scenes_dir, f"{sid}.tsx"), "w", encoding="utf-8").write(code)

    reg_lines = ['import React from "react";', 'import { SceneProps } from "./types";']
    for sc in scenes:
        reg_lines.append(f'import {{ {sc["id"]} }} from "./scenes/{sc["id"]}";')
    reg_lines.append("")
    reg_lines.append("export const SCENE_REGISTRY: Record<string, React.FC<SceneProps>> = {")
    for sc in scenes:
        reg_lines.append(f'  {sc["id"]},')
    reg_lines.append("};")
    open(os.path.join(remotion_dir, "src", "v10_coded", "SceneRegistry.ts"), "w", encoding="utf-8").write("\n".join(reg_lines) + "\n")

    repaired_count = 0
    fallback_count = 0
    if run_tsc:
        scene_by_id = {sc["id"]: (idx, sc) for idx, sc in enumerate(scenes)}
        for attempt in range(3):
            proc = subprocess.run(["npx", "tsc", "--noEmit"], cwd=remotion_dir, capture_output=True, text=True, timeout=120)
            if proc.returncode == 0:
                print(f"[v10/tsc] PASS (0 errors across all {len(scenes)} DeepSeek-coded scenes, attempt {attempt + 1})", file=sys.stderr, flush=True)
                break
            err_map = parse_tsc_errors_by_scene((proc.stdout or "") + "\n" + (proc.stderr or ""))
            if not err_map:
                print(f"[v10/tsc] Non-scene TS output:\n{(proc.stdout or proc.stderr)[:1200]}", file=sys.stderr, flush=True)
                break
            print(f"[v10/tsc] Attempt {attempt + 1}: healing {len(err_map)} scene(s): {list(err_map.keys())}", file=sys.stderr, flush=True)
            for sid, errs in err_map.items():
                if sid not in scene_by_id:
                    continue
                idx, sc = scene_by_id[sid]
                fpath = os.path.join(scenes_dir, f"{sid}.tsx")
                if attempt < 2 and not offline_only:
                    fixed = _repair_scene_with_deepseek(sid, coded.get(sid, ""), errs)
                    if fixed:
                        coded[sid] = fixed
                        open(fpath, "w", encoding="utf-8").write(fixed)
                        repaired_count += 1
                        continue
                fb = build_guaranteed_custom_fallback_tsx(sc, idx)
                coded[sid] = fb
                open(fpath, "w", encoding="utf-8").write(fb)
                fallback_count += 1

        final_proc = subprocess.run(["npx", "tsc", "--noEmit"], cwd=remotion_dir, capture_output=True, text=True, timeout=120)
        if final_proc.returncode != 0:
            raise RuntimeError(f"TypeScript failed after self-healing:\n{final_proc.stdout}\n{final_proc.stderr}")

    return {"total_scenes": len(scenes), "repaired": repaired_count, "fallback": fallback_count}
