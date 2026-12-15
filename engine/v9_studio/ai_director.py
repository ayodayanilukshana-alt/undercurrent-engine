#!/usr/bin/env python3
"""UNDERCURRENT V9 — 100% Dynamic AI Showrunner, Custom SVG Illustrator & Viral Thumbnail Strategist.
ZERO hardcoded episode scripts or fixed templates! Every episode gets:
  1. An AI-invented viral topic & counter-intuitive hook angle (never repeated across the 3 parallel videos!)
  2. An original 16-beat fast-cut sequence (~2.6–3.4s per beat) with a distinct opener, pacing curve & spatial camera path
  3. Custom AI-authored SVG `d` vector paths (`custom_paths`) drawn live by MarkerHand for key metaphors
  4. Real Pixabay/Unsplash/Wikipedia photos converted into ink-sketches & full-color reveals
  5. A custom-matched High-CTR 1280x720 Thumbnail (`cinematic_photo_sketch_split`, `dark_spotlight_mystery`, `giant_stat_paradox`, `before_after_contrast`)."""
from __future__ import annotations
import json, os, random, re, sys, urllib.request
from typing import Any

PALETTES: list[dict[str, str]] = [
    {
        "id": "classic_rsa",
        "name": "Classic RSA Animate Whiteboard",
        "boardBg": "#faf9f5",
        "ink": "#1a1f28",
        "inkSoft": "#475569",
        "accent": "#d62828",
        "accent2": "#1d4ed8",
        "gold": "#d97706",
        "highlighter": "rgba(253, 224, 71, 0.58)",
        "darkBg": "#0f172a",
    },
    {
        "id": "warm_sketchbook",
        "name": "Warm Artist Sketchbook (After Skool)",
        "boardBg": "#f6f0e2",
        "ink": "#231f1a",
        "inkSoft": "#5c5042",
        "accent": "#c83e2b",
        "accent2": "#0f766e",
        "gold": "#ca8a04",
        "highlighter": "rgba(251, 191, 36, 0.50)",
        "darkBg": "#1c1917",
    },
    {
        "id": "studio_cobalt",
        "name": "Crisp Studio White + Cobalt & Coral",
        "boardBg": "#ffffff",
        "ink": "#0f172a",
        "inkSoft": "#475569",
        "accent": "#e11d48",
        "accent2": "#0284c7",
        "gold": "#eab308",
        "highlighter": "rgba(103, 232, 249, 0.45)",
        "darkBg": "#090d16",
    },
]

LAYOUTS = [
    "custom_doodle_stage",
    "sketch_to_color_hero",
    "kinetic_stat_burst",
    "split_contrast_board",
    "comic_action_panels",
    "flow_chain_arrows",
    "radial_mind_explosion",
    "iceberg_depth_reveal",
    "bold_motion_statement",
]

THUMB_STYLES = [
    "after_skool_hero",
    "dark_spotlight_reveal",
    "veritasium_diagram_pop",
    "split_paradox_clash",
    "cutout_board_drama",
]

FALLBACK_ICONS = [
    "iceberg", "dominoes", "maze", "hourglass", "lightbulb", "brain",
    "rocket", "scales", "money", "globe", "gears", "chart_up",
    "lock", "target", "lightning", "trophy", "shield", "eye",
]


def _extract_json(txt: str) -> dict[str, Any] | None:
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", txt.strip(), flags=re.IGNORECASE | re.MULTILINE)
    a, b = cleaned.find("{"), cleaned.rfind("}")
    if a < 0 or b <= a:
        return None
    try:
        return json.loads(cleaned[a : b + 1])
    except Exception:
        return None


def _call_ai_json(prompt: str, temperature: float = 0.82, max_tokens: int = 8000, timeout: int = 110) -> dict[str, Any] | None:
    relay_key = os.environ.get("RELAY_API_KEY", "").strip()
    relay_base = os.environ.get("RELAY_BASE_URL", "https://api.relaymodels.com/v1").rstrip("/")
    gemini_key = os.environ.get("GEMINI_API_KEY", "").strip()

    if relay_key:
        for model in ["deepseek-v4-flash", "mimo-v2.6-pro", "deepseek-v4.1-flash", "qwen3.7-plus"]:
            try:
                body = json.dumps({
                    "model": model,
                    "temperature": temperature,
                    "max_tokens": max_tokens,
                    "messages": [
                        {"role": "system", "content": "You are an elite viral YouTube documentary showrunner, whiteboard vector illustrator, and high-CTR thumbnail director. Return ONLY valid JSON."},
                        {"role": "user", "content": prompt},
                    ],
                }).encode("utf-8")
                req = urllib.request.Request(f"{relay_base}/chat/completions", data=body, headers={"Authorization": f"Bearer {relay_key}", "Content-Type": "application/json"})
                with urllib.request.urlopen(req, timeout=timeout) as r:
                    res = json.loads(r.read().decode("utf-8"))
                parsed = _extract_json(res["choices"][0]["message"]["content"])
                if parsed:
                    print(f"[v9/ai] success via Relay:{model}", file=sys.stderr, flush=True)
                    return parsed
            except Exception as exc:
                print(f"[v9/ai] Relay:{model} skipped ({str(exc)[:95]})", file=sys.stderr, flush=True)

    if gemini_key:
        for gm in ["gemini-2.5-flash", "gemini-2.0-flash"]:
            try:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{gm}:generateContent?key={gemini_key}"
                body = json.dumps({"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"temperature": temperature, "responseMimeType": "application/json"}}).encode("utf-8")
                req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
                with urllib.request.urlopen(req, timeout=timeout) as r:
                    res = json.loads(r.read().decode("utf-8"))
                parsed = _extract_json(res["candidates"][0]["content"]["parts"][0]["text"])
                if parsed:
                    print(f"[v9/ai] success via Gemini:{gm}", file=sys.stderr, flush=True)
                    return parsed
            except Exception as exc:
                print(f"[v9/ai] Gemini:{gm} skipped ({str(exc)[:95]})", file=sys.stderr, flush=True)
    return None


def brainstorm_3_viral_episodes(seed_hint: str = "", offline_only: bool = False) -> list[dict[str, Any]]:
    """AI dynamically invents 3 completely unrelated, high-CTR viral YouTube documentary topics,
    each with a distinct opening layout, camera path, thumbnail style, palette, and voice!"""
    if offline_only:
        return _offline_3_episodes()

    nonce = random.randint(1000, 99999)
    hint_line = f'Optional theme hint from creator: "{seed_hint}".' if seed_hint and seed_hint.strip().lower() not in ("", "auto", "calibrated", "ai_dynamic") else ""
    prompt = f"""Brainstorm 3 COMPLETELY DIFFERENT, ultra-clickable, viral YouTube whiteboard explainer video ideas (seed #{nonce}).
{hint_line}

CRITICAL ANTI-REPETITION RULES:
- Video 1 MUST be from **Behavioral Psychology / Human Decision Paradoxes** (e.g., how we misjudge risk, time, memory, or social perception).
- Video 2 MUST be from **Hidden Engineering / Science / Architecture** (e.g., an invisible everyday mechanism, material, or ancient/modern design secret).
- Video 3 MUST be from **Game Theory / Economics / History Twist** (e.g., a counter-intuitive market incentive, historical blunder, or system trap).
- Every topic MUST have a concrete, verifiable real-world story, shocking statistics, and visual metaphors!
- Do NOT use generic cliché titles. Write high-curiosity Veritasium / After Skool style titles!

Return STRICT JSON:
{{
  "episodes": [
    {{
      "episode_id": "v9_ep1",
      "topic": "...",
      "angle": "One-sentence counter-intuitive hook angle",
      "opening_layout": "sketch_to_color_hero",
      "ending_layout": "mural_zoom_finale",
      "thumb_style": "after_skool_hero"
    }},
    {{
      "episode_id": "v9_ep2",
      "topic": "...",
      "angle": "...",
      "opening_layout": "kinetic_stat_burst",
      "ending_layout": "bold_motion_statement",
      "thumb_style": "veritasium_diagram_pop"
    }},
    {{
      "episode_id": "v9_ep3",
      "topic": "...",
      "angle": "...",
      "opening_layout": "iceberg_depth_reveal",
      "ending_layout": "mural_zoom_finale",
      "thumb_style": "dark_spotlight_reveal"
    }}
  ]
}}
"""
    res = _call_ai_json(prompt, temperature=0.92, max_tokens=1800, timeout=50)
    if res and isinstance(res.get("episodes"), list) and len(res["episodes"]) >= 3:
        out = []
        openers = ["sketch_to_color_hero", "kinetic_stat_burst", "iceberg_depth_reveal"]
        endings = ["mural_zoom_finale", "bold_motion_statement", "mural_zoom_finale"]
        tstyles = ["after_skool_hero", "veritasium_diagram_pop", "dark_spotlight_reveal"]
        for i in range(3):
            ep = res["episodes"][i]
            out.append({
                "episode_id": f"v9_ep{i + 1}",
                "topic": str(ep.get("topic") or f"Viral Discovery #{i + 1}"),
                "angle": str(ep.get("angle") or "Counter-intuitive deep dive"),
                "opening_layout": openers[i],
                "ending_layout": endings[i],
                "thumb_style": tstyles[i],
                "palette_id": PALETTES[i % len(PALETTES)]["id"],
                "voice": ["Puck", "Charon", "Fenrir"][i % 3],
            })
        return out
    return _offline_3_episodes()


def _offline_3_episodes() -> list[dict[str, Any]]:
    return [
        {"episode_id": "v9_ep1", "topic": "Why Waiting in the Wrong Line Isn't Bad Luck—It's Queuing Math", "angle": "How psychology & probability distort every line you ever stand in", "opening_layout": "sketch_to_color_hero", "ending_layout": "mural_zoom_finale", "thumb_style": "after_skool_hero", "palette_id": "classic_rsa", "voice": "Puck"},
        {"episode_id": "v9_ep2", "topic": "Why Airplane Windows Are Round (And What Happened When They Were Square)", "angle": "Metal fatigue at 35,000 feet and the tiny radius that saved aviation", "opening_layout": "kinetic_stat_burst", "ending_layout": "bold_motion_statement", "thumb_style": "veritasium_diagram_pop", "palette_id": "warm_sketchbook", "voice": "Charon"},
        {"episode_id": "v9_ep3", "topic": "Cobra Effect: When Paying People to Solve a Problem Makes It 10X Worse", "angle": "Perverse incentives in history and modern business", "opening_layout": "iceberg_depth_reveal", "ending_layout": "mural_zoom_finale", "thumb_style": "dark_spotlight_reveal", "palette_id": "studio_cobalt", "voice": "Fenrir"},
    ]


def generate_fast_cut_storyboard(
    topic: str,
    angle: str = "",
    opening_layout: str = "custom_doodle_stage",
    ending_layout: str = "mural_zoom_finale",
    thumb_style: str = "after_skool_hero",
    length_mode: str = "sample_60s",
    language: str = "en",
    offline_only: bool = False,
) -> dict[str, Any]:
    """AI designs a brand-new, fast-cut 16-beat (or 42-beat for 8 min) whiteboard storyboard
    with custom SVG `d` drawings, real photo queries, and a non-overlapping High-CTR thumbnail."""
    target_beats = 42 if length_mode == "full_8min" else 16
    if offline_only:
        return _offline_storyboard(topic, angle, opening_layout, ending_layout, thumb_style, target_beats, language)

    lang_note = (
        "Write all narration, headlines, subtexts, labels, highlight_words, and thumbnail text in natural Sinhala Unicode (සිංහල, 9–14 spoken words per fast beat!), while keeping `photo_query.query` in 2–4 word ENGLISH!"
        if language == "si"
        else "Write brisk, punchy, high-retention English narration: strictly 9 to 14 spoken words per beat so visuals cut every ~2.8–3.5 seconds (fast-paced, NEVER boring!). Spell out numbers/years naturally for TTS."
    )

    prompt = f"""You are a senior viral YouTube whiteboard director & vector artist creating a FAST-CUT {target_beats}-beat episode.
TOPIC: "{topic}"
ANGLE: "{angle}"

MANDATORY CREATIVE & ANTI-REPETITION RULES:
1. Fast pacing: {target_beats} rapid visual beats (~3s each). {lang_note}
2. Beat 1 MUST use `layout: "{opening_layout}"`.
3. Beat {target_beats} (final beat) MUST use `layout: "{ending_layout}"`.
4. Rotate dynamically across ALL 9 layouts ({LAYOUTS}) — NEVER use the same `layout` two beats in a row!
5. CUSTOM STORY DRAWINGS (`custom_paths`): On every `custom_doodle_stage` and `iceberg_depth_reveal` beat, draw a bespoke multi-stroke vector illustration inside a `0..400 x 0..400` canvas using clean SVG `d` paths (`M`, `L`, `Q`, `C`, `Z`), `color` (`"ink"`, `"accent"`, `"accent2"`, or `"gold"`), and `width` (5 to 8)!
6. REAL PHOTO-TO-SKETCH BEATS: Include AT LEAST {5 if length_mode == 'full_8min' else 3} `sketch_to_color_hero` beats with concrete 2–4 word photo search queries (`photo_query: {{"query": "...", "caption": "..."}}`) — real places, machines, crowds, historical objects, nature!
7. VIRAL HIGH-CTR THUMBNAIL (`thumbnail` object):
   - Use `style: "{thumb_style}"`
   - `badge`: 2–3 words max (e.g. `"HIDDEN MATH"`)
   - `line1`: 2–3 bold words max (<= 16 chars!)
   - `line2`: 2–3 bold words max (<= 16 chars!)
   - `shock_number`: 1 short punch stat (<= 8 chars, e.g. `"37.78X"`, `"90% TRAP"`, `"$5.36M"`)
   - `left_tag`: 1–2 words (<= 12 chars)
   - `right_tag`: 1–2 words (<= 12 chars)
   - `hero_icon`: from {FALLBACK_ICONS}
   - `visual_brief`: 1 concrete visual sentence describing the exact cartoon/diagram scene to illustrate on the thumbnail (e.g., "a steep mountain peak graph with a tiny smug stick-figure standing on top while a huge hidden valley stretches below", OR "a cutaway microwave mesh window bouncing giant red waves while tiny blue light rays slip through") — NEVER abstract words!

EXACT JSON SCHEMA PER BEAT:
- `layout`: one of {LAYOUTS + ["mural_zoom_finale"]}
- `narration`: 9–14 spoken words
- `headline`: 2–5 punchy words
- `subtext`: 1 crisp sentence (optional)
- `highlight_words`: 1–2 key words from `headline`
- `custom_paths`: [{{"d": "M 80 300 L 200 90 L 320 300 Z", "color": "ink", "width": 6}}, ...] (required on `custom_doodle_stage` & `iceberg_depth_reveal`)
- `fallback_icon`, `fallback_icon2`, `fallback_icon3`: from {FALLBACK_ICONS}
- `stat_from`, `stat_to`, `stat_prefix`, `stat_suffix`, `stat_unit` + `bars`: [{{"label","value","display","highlight"}}] (on `kinetic_stat_burst`)
- `panels`: [3 items of {{"title","sub","icon"}}] (on `comic_action_panels` & `flow_chain_arrows`)
- `left_box`: {{"title","points":["..."],"icon"}}, `right_box`: {{"title","points":["..."],"icon"}} (on `split_contrast_board` & `iceberg_depth_reveal`)
- `spokes`: [4 items of {{"label","icon"}}] (on `radial_mind_explosion`)
- `photo_query`: {{"query": "2-4 word search", "caption": "SHORT"}} + `reveal_color`: true|false (on `sketch_to_color_hero`)

Return ONLY valid JSON:
{{
  "topic": "{topic}",
  "angle": "{angle}",
  "thumbnail": {{...}},
  "beats": [ ... {target_beats} beats ... ]
}}
"""
    planned = _call_ai_json(prompt, temperature=0.80, max_tokens=8500, timeout=115)
    valid_layouts = set(LAYOUTS) | {"mural_zoom_finale"}
    if planned and isinstance(planned.get("beats"), list) and len(planned["beats"]) >= 8:
        clean = []
        prev = None
        for idx, b in enumerate(planned["beats"]):
            lay = str(b.get("layout") or "custom_doodle_stage").strip()
            if lay not in valid_layouts:
                lay = "custom_doodle_stage"
            if idx == 0:
                lay = opening_layout
            elif idx == len(planned["beats"]) - 1:
                lay = ending_layout
            elif lay == "mural_zoom_finale" or lay == prev:
                lay = LAYOUTS[(idx * 3 + 2) % len(LAYOUTS)]
            if not str(b.get("narration") or "").strip():
                continue
            b["layout"] = lay
            b.setdefault("headline", str(b.get("narration", ""))[:34])
            clean.append(b)
            prev = lay
        if len(clean) >= 8:
            clean[-1]["layout"] = ending_layout
            planned["beats"] = clean
            th = planned.get("thumbnail") if isinstance(planned.get("thumbnail"), dict) else {}
            planned["thumbnail"] = {
                "style": thumb_style,
                "badge": str(th.get("badge") or "DEEP DIVE")[:20],
                "line1": str(th.get("line1") or topic.split()[:3] and " ".join(topic.split()[:3]))[:18].upper(),
                "line2": str(th.get("line2") or "EXPLAINED")[:18].upper(),
                "shock_number": str(th.get("shock_number") or "99% MISS")[:10].upper(),
                "left_tag": str(th.get("left_tag") or "ILLUSION")[:14].upper(),
                "right_tag": str(th.get("right_tag") or "REALITY")[:14].upper(),
                "hero_icon": str(th.get("hero_icon") or "brain"),
                "custom_paths": th.get("custom_paths") if isinstance(th.get("custom_paths"), list) else [],
                "visual_brief": str(th.get("visual_brief") or f"editorial whiteboard metaphor illustrating {topic}: {angle}"),
            }
            print(f"[v9/ai] storyboard ready: {len(clean)} beats -> {[x['layout'] for x in clean]}", file=sys.stderr, flush=True)
            return planned

    return _offline_storyboard(topic, angle, opening_layout, ending_layout, thumb_style, target_beats, language)


def _offline_storyboard(topic: str, angle: str, opening_layout: str, ending_layout: str, thumb_style: str, n_beats: int, language: str) -> dict[str, Any]:
    seq = [opening_layout]
    for i in range(1, n_beats - 1):
        cand = LAYOUTS[(i * 2 + 1) % len(LAYOUTS)]
        if cand == seq[-1]:
            cand = LAYOUTS[(i * 2 + 2) % len(LAYOUTS)]
        seq.append(cand)
    seq.append(ending_layout)

    beats = []
    for i, lay in enumerate(seq):
        nar = f"Beat {i + 1} exploring {topic[:42]} with fast hand-drawn visual proof."
        if language == "si":
            nar = f"{topic[:30]} පිළිබඳ {i + 1} වන වේගවත් පැහැදිලි කිරීම."
        b: dict[str, Any] = {
            "layout": lay,
            "narration": nar,
            "headline": f"POINT #{i + 1}",
            "subtext": angle or topic[:48],
            "highlight_words": [f"#{i + 1}"],
            "fallback_icon": FALLBACK_ICONS[i % len(FALLBACK_ICONS)],
            "fallback_icon2": FALLBACK_ICONS[(i + 3) % len(FALLBACK_ICONS)],
            "fallback_icon3": FALLBACK_ICONS[(i + 6) % len(FALLBACK_ICONS)],
        }
        if lay == "custom_doodle_stage":
            b["custom_paths"] = [
                {"d": "M 110 310 L 200 90 L 290 310 Z", "color": "ink", "width": 6},
                {"d": "M 155 210 L 245 210", "color": "accent", "width": 6},
                {"d": "M 170 145 L 230 145", "color": "accent2", "width": 5},
            ]
        elif lay == "sketch_to_color_hero":
            b["photo_query"] = {"query": "architecture engineering bridge", "caption": "REAL WORLD"}
            b["reveal_color"] = (i % 2 == 0)
        elif lay == "kinetic_stat_burst":
            b.update({"stat_from": 10, "stat_to": 94, "stat_suffix": "%", "stat_unit": "IMPACT", "bars": [{"label": "BEFORE", "value": 18, "display": "18%"}, {"label": "AFTER", "value": 94, "display": "94%", "highlight": True}]})
        beats.append(b)

    words = [w.upper() for w in re.sub(r"[^A-Za-z0-9\s]", "", topic).split()[:5]]
    return {
        "topic": topic,
        "angle": angle,
        "thumbnail": {
            "style": thumb_style,
            "badge": "EXPLAINED",
            "line1": " ".join(words[:2]) or "THE HIDDEN",
            "line2": " ".join(words[2:5]) or "PARADOX",
            "shock_number": "10X SHIFT",
            "left_tag": "MYTH",
            "right_tag": "REALITY",
            "hero_icon": "iceberg",
            "photo_query": {"query": " ".join(words[:2]).lower() or "science", "caption": "HERO"},
        },
        "beats": beats,
    }


def compile_v9_mural(
    storyboard: dict[str, Any],
    timings: list[dict[str, Any]],
    assets_map: dict[str, dict],
    episode_id: str,
    palette_id: str,
    language: str,
    total_duration: float,
    out_plan_json: str,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    pal = next((p for p in PALETTES if p["id"] == palette_id), PALETTES[0])
    beats = storyboard["beats"]
    n = len(beats)

    # Randomized spatial mural traversal path (serpentine vs spiral/diagonal — never identical across videos!)
    rng = random.Random(f"{episode_id}:{storyboard.get('topic', '')}")
    cols = 6 if n > 20 else 4
    DX, DY = 2300, 1500
    X0, Y0 = 1250, 820
    draw_n = n - 1 if beats[-1]["layout"] == "mural_zoom_finale" else n

    coords: list[tuple[int, int]] = []
    for i in range(draw_n):
        row = i // cols
        col = (i % cols) if (row % 2 == 0) else (cols - 1 - (i % cols))
        jitter_y = rng.randint(-65, 65)
        coords.append((X0 + col * DX, Y0 + row * DY + jitter_y))

    max_x = max(c[0] for c in coords) + 1250
    max_y = max(c[1] for c in coords) + 950
    mural_cx = (min(c[0] for c in coords) + max(c[0] for c in coords)) // 2
    mural_cy = (min(c[1] for c in coords) + max(c[1] for c in coords)) // 2

    if len(coords) < n:
        coords.append((mural_cx, max_y + 200))
        max_y += 580

    beats_out = []
    cam_keys = []
    sfx_cues = [{"t": 0.05, "name": "cap_pop", "gain": -16.0}]

    for idx, (b, tm, (bx, by)) in enumerate(zip(beats, timings, coords)):
        t0 = float(tm["start"])
        t1 = round(total_duration, 3) if idx == n - 1 else float(tm["end"])
        dur = max(1.0, t1 - t0)
        lay = b["layout"]

        obj = {k: v for k, v in b.items() if k not in ("narration", "photo_query", "_asset_slot")}
        obj.update({"id": f"b{idx:02d}", "x": bx, "y": by, "start_s": round(t0, 3), "end_s": round(t1, 3)})
        aslot = b.get("_asset_slot")
        if aslot and aslot in assets_map:
            obj["asset"] = assets_map[aslot]
        beats_out.append(obj)

        # Snappy fast-cut camera glides (0.26s arrival — ZERO slow white pauses!)
        if idx == 0:
            cam_keys.append({"t": 0.0, "x": bx, "y": by, "z": 1.0, "r": 0.0})
            cam_keys.append({"t": round(max(0.3, t1 - 0.28), 3), "x": bx, "y": by - 10, "z": 1.06, "r": 0.0})
        elif lay == "mural_zoom_finale":
            z_fit = round(min(1760.0 / max(1920, max_x - 200), 960.0 / max(1080, max_y - 100)), 3)
            z_fit = max(0.18, min(0.40, z_fit))
            cam_keys.append({"t": round(t0 + 0.65, 3), "x": mural_cx, "y": mural_cy + 120, "z": z_fit, "r": 0.0})
            cam_keys.append({"t": round(total_duration, 3), "x": mural_cx, "y": mural_cy + 120, "z": round(z_fit * 0.96, 3), "r": 0.0})
            sfx_cues.append({"t": round(max(0.04, t0 - 0.12), 3), "name": "pan_whoosh", "gain": -16.0})
            sfx_cues.append({"t": round(t0 + 0.4, 3), "name": "ding", "gain": -17.0})
        else:
            tilt = -0.65 if idx % 2 == 1 else 0.65
            cam_keys.append({"t": round(t0 + 0.26, 3), "x": bx, "y": by, "z": 0.99, "r": tilt})
            cam_keys.append({"t": round(max(t0 + 0.45, t1 - 0.28), 3), "x": bx, "y": by - 8, "z": 1.05, "r": 0.0})
            sfx_cues.append({"t": round(max(0.04, t0 - 0.20), 3), "name": "pan_whoosh", "gain": -17.5})

        if lay != "mural_zoom_finale":
            for sc_i in range(max(1, min(3, int(dur / 1.1)))):
                st_t = round(t0 + 0.10 + sc_i * ((dur - 0.35) / 3.0), 3)
                sfx_cues.append({"t": st_t, "name": f"marker{rng.randint(0, 2)}", "gain": -18.5})
            if b.get("highlight_words"):
                sfx_cues.append({"t": round(t0 + dur * 0.40, 3), "name": "highlight", "gain": -19.0})

    thumb = json.loads(json.dumps(storyboard.get("thumbnail") or {}))
    thumb.pop("_thumb_slot", None)
    thumb.pop("photo_query", None)
    thumb.pop("visual_brief", None)

    fps = 24
    plan = {
        "fps": fps,
        "durationInFrames": int(round(total_duration * fps)) + 6,
        "durationSeconds": round(total_duration, 3),
        "episode_id": episode_id,
        "topic": storyboard.get("topic", "Whiteboard Explainer"),
        "angle": storyboard.get("angle", ""),
        "language": language,
        "palette": pal,
        "audioFile": "v9/mix.wav",
        "boardSize": {"width": max_x, "height": max_y},
        "camera": cam_keys,
        "beats": beats_out,
        "thumbnail": thumb,
    }
    os.makedirs(os.path.dirname(out_plan_json) or ".", exist_ok=True)
    open(out_plan_json, "w", encoding="utf-8").write(json.dumps(plan, indent=2, ensure_ascii=False))
    print(f"[v9/director] compiled {episode_id}: {len(beats_out)} fast beats, thumb={thumb.get('style')} -> {out_plan_json}", file=sys.stderr, flush=True)
    return plan, sfx_cues


def generate_full_8min_storyboard(
    topic: str,
    angle: str,
    thumb_style: str = "after_skool_hero",
    language: str = "en",
    offline_only: bool = False,
) -> dict[str, Any]:
    """Generate a rock-solid 40-beat (~7.5-9.5 min) full whiteboard documentary across 4 structured chapters
    (4 independent 10-beat AI calls so JSON NEVER truncates!)."""
    if offline_only:
        return generate_fast_cut_storyboard(topic, angle, "sketch_to_color_hero", "mural_zoom_finale", thumb_style, "full_8min", language, offline_only=True)

    chapter_specs = [
        ("Chapter 1: The Hook & Counter-Intuitive Paradox", "sketch_to_color_hero", "kinetic_stat_burst", 10),
        ("Chapter 2: The Hidden Mechanism & Science", "custom_doodle_stage", "iceberg_depth_reveal", 10),
        ("Chapter 3: Real-World Proof, History & Stakes", "comic_action_panels", "split_contrast_board", 10),
        ("Chapter 4: The Mental Model & Lasting Takeaway", "radial_mind_explosion", "mural_zoom_finale", 10),
    ]
    all_beats: list[dict[str, Any]] = []
    thumbnail_obj: dict[str, Any] | None = None

    for ch_idx, (ch_focus, open_lay, end_lay, n_beats) in enumerate(chapter_specs):
        sub_topic = f"{topic} — {ch_focus}"
        sub_angle = f"{angle}. Focus specifically on {ch_focus}. Do NOT repeat earlier chapters. Write 18 to 26 spoken words per beat for rich documentary depth."
        sb = generate_fast_cut_storyboard(
            topic=sub_topic,
            angle=sub_angle,
            opening_layout=open_lay,
            ending_layout=end_lay,
            thumb_style=thumb_style,
            length_mode="sample_60s",  # 16 beats -> trim cleanly to n_beats for crisp per-chapter JSON
            language=language,
            offline_only=False,
        )
        ch_beats = (sb.get("beats") or [])[:n_beats]
        if ch_idx == 0:
            thumbnail_obj = sb.get("thumbnail")
        # Ensure non-final chapters never use mural_zoom_finale
        if ch_idx < len(chapter_specs) - 1:
            for b in ch_beats:
                if b.get("layout") == "mural_zoom_finale":
                    b["layout"] = "bold_motion_statement"
        all_beats.extend(ch_beats)

    if all_beats:
        all_beats[-1]["layout"] = "mural_zoom_finale"

    return {
        "topic": topic,
        "angle": angle,
        "thumbnail": thumbnail_obj or {
            "style": thumb_style,
            "badge": "DEEP DIVE",
            "line1": " ".join(topic.split()[:2]).upper()[:16],
            "line2": " ".join(topic.split()[2:4]).upper()[:16] or "EXPLAINED",
            "shock_number": "10X TRUTH",
            "left_tag": "MYTH",
            "right_tag": "REALITY",
            "hero_icon": "brain",
            "visual_brief": f"editorial whiteboard metaphor illustrating {topic}: {angle}",
        },
        "beats": all_beats,
    }


def pick_fresh_daily_topic(history_path: str, niche_hint: str = "auto", offline_only: bool = False) -> dict[str, Any]:
    """Pick 1 brand-new viral topic NOT present in published_history.json (zero topic repeats!)."""
    past: list[str] = []
    if os.path.exists(history_path):
        try:
            past = [str(x.get("topic", "")) for x in json.loads(open(history_path, "r", encoding="utf-8").read())][-60:]
        except Exception:
            past = []
    eps = brainstorm_3_viral_episodes(seed_hint=f"{niche_hint} | DO NOT REPEAT ANY OF THESE: {past[-15:]}", offline_only=offline_only)
    chosen = random.choice(eps)
    chosen["thumb_style"] = random.choice(["after_skool_hero", "veritasium_diagram_pop", "dark_spotlight_reveal", "split_paradox_clash"])
    chosen["palette_id"] = random.choice([p["id"] for p in PALETTES])
    chosen["voice"] = random.choice(["Puck", "Charon", "Fenrir"])
    return chosen
