#!/usr/bin/env python3
"""UNDERCURRENT V8 — Dynamic AI Whiteboard Storyboard Director & Infinite-Canvas Mural Compiler."""
from __future__ import annotations
import json, os, random, re, urllib.request
from typing import Any

THEMES: dict[str, dict[str, str]] = {
    "classic_rsa": {
        "id": "classic_rsa",
        "name": "Classic RSA Animate Whiteboard",
        "boardBg": "#faf9f5",
        "ink": "#1a1f28",
        "inkSoft": "#475569",
        "accent": "#d62828",
        "accent2": "#1d4ed8",
        "highlighter": "rgba(253, 224, 71, 0.58)",
        "paperTint": "#f5f3ec",
    },
    "warm_sketchbook": {
        "id": "warm_sketchbook",
        "name": "Warm Artist Sketchbook (After Skool)",
        "boardBg": "#f6f0e2",
        "ink": "#231f1a",
        "inkSoft": "#5c5042",
        "accent": "#c83e2b",
        "accent2": "#0f766e",
        "highlighter": "rgba(251, 191, 36, 0.48)",
        "paperTint": "#efe7d5",
    },
    "studio_cobalt": {
        "id": "studio_cobalt",
        "name": "Crisp Studio White + Cobalt & Coral",
        "boardBg": "#ffffff",
        "ink": "#0f172a",
        "inkSoft": "#475569",
        "accent": "#e11d48",
        "accent2": "#0284c7",
        "highlighter": "rgba(103, 232, 249, 0.45)",
        "paperTint": "#f8fafc",
    },
}

AVAILABLE_ICONS = [
    "lightbulb", "brain", "clock", "money", "coins", "rocket", "scales", "globe",
    "gears", "magnifier", "chart_up", "chart_down", "lock", "hourglass", "mountain",
    "city", "factory", "book", "megaphone", "lightning", "trophy", "shield", "target",
    "person_explain", "person_aha", "person_curious",
]

COMPOSITIONS = [
    "center_metaphor", "character_scene", "sketch_strip_3", "ink_sketch_reveal",
    "cause_effect_flow", "rough_graph", "balance_compare", "brush_statement", "mind_map",
]

CALIBRATED_FALLBACK = {
    "topic": "Why Your Brain Falls for the Compounding Illusion (The 1% Rule)",
    "beats": [
        {
            "composition": "center_metaphor",
            "narration": "If someone offered you one million dollars today, or a single penny that doubles every day for thirty days, which would you pick?",
            "title": "A PENNY OR A MILLION?",
            "subtitle": "Most people grab the instant million—and lose ten million dollars.",
            "highlight_words": ["PENNY", "MILLION", "lose"],
            "icon": "coins",
            "speech_left": "$1,000,000 NOW",
            "speech_right": "$0.01 DOUBLED DAILY",
        },
        {
            "composition": "character_scene",
            "narration": "Our brains evolved to think in straight lines, not exponential curves. After ten whole days of doubling, that penny is still just five dollars.",
            "title": "LINEAR BRAINS",
            "subtitle": "Day 10 looks completely disappointing—just $5.12.",
            "highlight_words": ["LINEAR", "disappointing"],
            "character_mood": "curious",
            "speech_left": "Day 10... only $5?!",
            "icon": "brain",
        },
        {
            "composition": "ink_sketch_reveal",
            "narration": "Psychologists call this exponential growth bias. It is why people quit new habits, investments, and skills right before the curve bends upward.",
            "title": "THE VALLEY OF DISAPPOINTMENT",
            "subtitle": "Real progress hides silently beneath the surface before breaking through.",
            "highlight_words": ["VALLEY", "silently"],
            "photo_query": {"query": "person climbing mountain mist", "caption": "THE HIDDEN CLIMB"},
            "reveal_color": True,
        },
        {
            "composition": "rough_graph",
            "narration": "Watch what happens in the final week. By day twenty you have five thousand dollars. By day thirty, that single penny explodes past five point three million.",
            "title": "THE EXPLOSION HAPPENS LATE",
            "highlight_words": ["EXPLOSION", "LATE"],
            "bars": [
                {"label": "DAY 10", "value": 5, "display": "$5"},
                {"label": "DAY 20", "value": 5242, "display": "$5.2K"},
                {"label": "DAY 25", "value": 167772, "display": "$167K"},
                {"label": "DAY 30", "value": 5368709, "display": "$5.36M", "highlight": True},
            ],
            "metric_value": "$5.36M",
            "metric_label": "FROM ONE PENNY",
        },
        {
            "composition": "sketch_strip_3",
            "narration": "The exact same math governs everyday habits. Improve by just one percent each day, and you don't end the year three times better—you end it thirty-seven times better.",
            "title": "THE 1% COMPOUNDING CHAIN",
            "highlight_words": ["1%", "COMPOUNDING"],
            "steps": [
                {"icon": "clock", "label": "TINY DAILY STEP", "sub": "+1% better today"},
                {"icon": "gears", "label": "SILENT MOMENTUM", "sub": "Habits stack"},
                {"icon": "rocket", "label": "37X BREAKOUT", "sub": "1.01^365 = 37.78"},
            ],
        },
        {
            "composition": "balance_compare",
            "narration": "Meanwhile, drifting backwards by just one percent a day quietly shrinks your results down to almost zero within a single year.",
            "title": "TWO OPPOSITE TRAJECTORIES",
            "highlight_words": ["OPPOSITE"],
            "compare_left": {"title": "-1% DAILY DRIFT", "icon": "chart_down", "points": ["0.99^365 = 0.03", "Invisible erosion"]},
            "compare_right": {"title": "+1% DAILY GAIN", "icon": "chart_up", "points": ["1.01^365 = 37.78", "Unstoppable lift"]},
        },
        {
            "composition": "cause_effect_flow",
            "narration": "Think of an ice cube warming from twenty-five to thirty-one degrees. Nothing seems to happen—until thirty-two degrees unlocks a sudden phase shift.",
            "title": "THE TIPPING POINT CHAIN",
            "highlight_words": ["TIPPING", "POINT"],
            "steps": [
                {"icon": "hourglass", "label": "SILENT STORAGE"},
                {"icon": "lightning", "label": "32° THRESHOLD"},
                {"icon": "trophy", "label": "VISIBLE BREAKTHROUGH"},
            ],
        },
        {
            "composition": "mind_map",
            "narration": "This single principle quietly drives four massive areas of life: wealth, knowledge, health, and relationships—all rewarding patience over intensity.",
            "title": "WHERE IT COMPOUNDS",
            "spokes": [
                {"icon": "money", "label": "WEALTH"},
                {"icon": "book", "label": "KNOWLEDGE"},
                {"icon": "shield", "label": "HEALTH"},
                {"icon": "globe", "label": "REPUTATION"},
            ],
        },
        {
            "composition": "brush_statement",
            "narration": "Intensity makes a great story for a weekend. Consistency quietly rewrites an entire decade.",
            "title": "CONSISTENCY BEATS INTENSITY",
            "subtitle": "Fall in love with the flat part of the curve.",
            "highlight_words": ["CONSISTENCY", "BEATS"],
            "icon": "lightning",
        },
        {
            "composition": "big_picture_pullback",
            "narration": "Step back and see the full board: small invisible choices today become the unmistakable breakthroughs of tomorrow.",
            "title": "SMALL STEPS. MASSIVE CURVES.",
            "subtitle": "The quiet math of compounding.",
            "highlight_words": ["MASSIVE", "CURVES"],
        },
    ],
}


def _extract_json(txt: str) -> dict[str, Any] | None:
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", txt.strip(), flags=re.IGNORECASE | re.MULTILINE)
    a, b = cleaned.find("{"), cleaned.rfind("}")
    if a < 0 or b <= a:
        return None
    try:
        return json.loads(cleaned[a : b + 1])
    except Exception:
        return None


def _call_ai_json(prompt: str, timeout: int = 95) -> dict[str, Any] | None:
    relay_key = os.environ.get("RELAY_API_KEY", "").strip()
    relay_base = os.environ.get("RELAY_BASE_URL", "https://api.relaymodels.com/v1").rstrip("/")
    gemini_key = os.environ.get("GEMINI_API_KEY", "").strip()

    if relay_key:
        for model in ["deepseek-v4-flash", "mimo-v2.6-pro", "deepseek-v4.1-flash", "qwen3.7-plus"]:
            try:
                body = json.dumps({
                    "model": model,
                    "temperature": 0.68,
                    "max_tokens": 5800,
                    "messages": [
                        {"role": "system", "content": "You are an RSA Animate / After Skool senior whiteboard illustrator and documentary scriptwriter. Return ONLY valid JSON."},
                        {"role": "user", "content": prompt},
                    ],
                }).encode("utf-8")
                req = urllib.request.Request(f"{relay_base}/chat/completions", data=body, headers={"Authorization": f"Bearer {relay_key}", "Content-Type": "application/json"})
                with urllib.request.urlopen(req, timeout=timeout) as r:
                    res = json.loads(r.read().decode("utf-8"))
                parsed = _extract_json(res["choices"][0]["message"]["content"])
                if parsed:
                    print(f"[v8/director] whiteboard storyboard planned via Relay:{model}", flush=True)
                    return parsed
            except Exception as exc:
                print(f"[v8/director] Relay:{model} skipped ({str(exc)[:95]})", flush=True)

    if gemini_key:
        for gm in ["gemini-2.5-flash", "gemini-2.0-flash"]:
            try:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{gm}:generateContent?key={gemini_key}"
                body = json.dumps({"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"temperature": 0.68, "responseMimeType": "application/json"}}).encode("utf-8")
                req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
                with urllib.request.urlopen(req, timeout=timeout) as r:
                    res = json.loads(r.read().decode("utf-8"))
                parsed = _extract_json(res["candidates"][0]["content"]["parts"][0]["text"])
                if parsed:
                    print(f"[v8/director] whiteboard storyboard planned via Gemini:{gm}", flush=True)
                    return parsed
            except Exception as exc:
                print(f"[v8/director] Gemini:{gm} skipped ({str(exc)[:95]})", flush=True)
    return None


def plan_whiteboard_story(topic: str, language: str = "en", beat_count: int = 10, offline_only: bool = False) -> dict[str, Any]:
    if offline_only or topic.strip().lower() == "calibrated":
        return json.loads(json.dumps(CALIBRATED_FALLBACK))

    lang_rule = (
        "Write narration, titles, subtitles, labels, and highlight_words in natural, engaging Sinhala Unicode (සිංහල, 12–18 words per beat), while keeping `photo_query.query` in clean 2–4 word ENGLISH for Pexels photo search!"
        if language == "si"
        else "Write warm, crisp, intelligent conversational English narration (15–24 words per beat, like RSA Animate / After Skool; spell out numbers/years naturally for TTS)."
    )

    prompt = f"""You are a senior RSA Animate / After Skool whiteboard animator & scriptwriter.
Create a gripping, richly illustrated {beat_count}-beat whiteboard documentary on:
TOPIC: "{topic}"

ANTI-POWERPOINT RULES:
1. Beats 1..{beat_count - 1} MUST use varied `composition` types from: {COMPOSITIONS}. NEVER repeat the same `composition` twice in a row! Use at least 7 DIFFERENT compositions!
2. Include AT LEAST 2 `ink_sketch_reveal` beats with concrete 2–4 word Pexels `photo_query` terms (real scenes/objects that look amazing converted to ink-sketch art!).
3. Beat {beat_count} (the FINAL beat) MUST be `"big_picture_pullback"` (a 1-sentence unifying takeaway as the camera zooms way out to reveal the entire finished whiteboard mural!).
4. {lang_rule}
5. Only pick `icon` names from: {AVAILABLE_ICONS}.
6. Optionally on 1 `center_metaphor` beat, you may include `custom_strokes` (3–8 simple vector polylines `[{{"points":[[x,y],...],"color":"ink|accent|accent2","width":5}}]` in a 0..400 box) for a story-specific hand-drawn doodle!

EXACT FIELDS PER COMPOSITION:
- `center_metaphor`: title, subtitle, highlight_words[], icon, speech_left, speech_right, (optional custom_strokes)
- `character_scene`: title, subtitle, highlight_words[], character_mood("curious"|"aha"|"explaining"), speech_left, icon
- `sketch_strip_3`: title, highlight_words[], steps:[3 items of {{icon,label,sub}}]
- `ink_sketch_reveal`: title, subtitle, highlight_words[], photo_query:{{query,caption}}, reveal_color(true|false)
- `cause_effect_flow`: title, highlight_words[], steps:[3 items of {{icon,label}}]
- `rough_graph`: title, highlight_words[], bars:[3-4 items of {{label,value(num),display,highlight}}], metric_value, metric_label
- `balance_compare`: title, highlight_words[], compare_left:{{title,icon,points:[2 short strings]}}, compare_right:{{title,icon,points:[2 short strings]}}
- `brush_statement`: title, subtitle, highlight_words[], icon
- `mind_map`: title, spokes:[4 items of {{icon,label}}]
- `big_picture_pullback`: title, subtitle, highlight_words[]

Return STRICT JSON: {{"topic": "{topic}", "beats": [...]}}
"""
    planned = _call_ai_json(prompt)
    valid_set = set(COMPOSITIONS) | {"big_picture_pullback"}
    if planned and isinstance(planned.get("beats"), list) and len(planned["beats"]) >= 6:
        clean = []
        prev = None
        for idx, b in enumerate(planned["beats"]):
            comp = str(b.get("composition") or "center_metaphor").strip()
            if comp not in valid_set:
                comp = "center_metaphor"
            if idx == len(planned["beats"]) - 1:
                comp = "big_picture_pullback"
            elif comp == "big_picture_pullback" or comp == prev:
                comp = COMPOSITIONS[(idx * 3 + 1) % len(COMPOSITIONS)]
            if not str(b.get("narration") or "").strip():
                continue
            b["composition"] = comp
            b.setdefault("title", str(b.get("narration", ""))[:36])
            clean.append(b)
            prev = comp
        if len(clean) >= 6:
            clean[-1]["composition"] = "big_picture_pullback"
            planned["beats"] = clean
            print(f"[v8/director] sequence: {[b['composition'] for b in clean]}", flush=True)
            return planned

    print("[v8/director] WARN using calibrated whiteboard fallback", flush=True)
    return json.loads(json.dumps(CALIBRATED_FALLBACK))


def compile_whiteboard_mural(
    storyboard: dict[str, Any],
    timings: list[dict[str, Any]],
    assets_map: dict[str, dict],
    theme_id: str,
    channel_name: str,
    language: str,
    total_duration: float,
    out_plan_json: str,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Place beats on a spacious 3x3 infinite whiteboard mural (zero collisions!),
    generate gliding camera keyframes + dramatic RSA-Animate zoom-out pullback, and sync marker foley SFX."""
    theme = THEMES.get(theme_id, THEMES["classic_rsa"])
    beats = storyboard["beats"]
    n = len(beats)

    # Spacious 3-column serpentine whiteboard mural layout (2,350px x 1,550px per drawing zone!)
    # Every beat gets its own fresh clean canvas area — zero overlap even when zoomed way out!
    DX, DY = 2350, 1550
    X0, Y0 = 1250, 820
    draw_beats = n - 1 if beats[-1]["composition"] == "big_picture_pullback" else n

    coords: list[tuple[int, int]] = []
    for i in range(draw_beats):
        row = i // 3
        col = (i % 3) if (row % 2 == 0) else (2 - (i % 3))
        coords.append((X0 + col * DX, Y0 + row * DY))

    max_x = max(c[0] for c in coords) + 1250
    max_y = max(c[1] for c in coords) + 950
    mural_cx = (min(c[0] for c in coords) + max(c[0] for c in coords)) // 2
    mural_cy = (min(c[1] for c in coords) + max(c[1] for c in coords)) // 2

    if len(coords) < n:
        # Place final big_picture_pullback title cleanly below the mural center
        coords.append((mural_cx, max_y + 220))
        max_y += 620

    beats_out = []
    cam_keys = []
    sfx_cues = [{"t": 0.08, "name": "cap_pop", "gain": -16.0}]
    rng = random.Random(f"{storyboard.get('topic', '')}:{theme_id}")

    for idx, (b, tm, (bx, by)) in enumerate(zip(beats, timings, coords)):
        t0 = float(tm["start"])
        t1 = round(total_duration, 3) if idx == n - 1 else float(tm["end"])
        dur = max(1.2, t1 - t0)
        comp = b["composition"]

        obj = {k: v for k, v in b.items() if k not in ("narration", "photo_query", "_asset_slot")}
        obj.update({"id": f"wb{idx:02d}", "x": bx, "y": by, "start_s": round(t0, 3), "end_s": round(t1, 3)})
        aslot = b.get("_asset_slot")
        if aslot and aslot in assets_map:
            obj["asset"] = assets_map[aslot]
        beats_out.append(obj)

        # Smooth RSA-Animate Camera Choreography
        if idx == 0:
            cam_keys.append({"t": 0.0, "x": bx, "y": by, "z": 1.0, "r": 0.0})
            cam_keys.append({"t": round(max(0.4, t1 - 0.42), 3), "x": bx, "y": by - 10, "z": 1.05, "r": 0.0})
        elif comp == "big_picture_pullback":
            # Dramatic zoom-out showing the ENTIRE hand-drawn whiteboard mural!
            z_fit = round(min(1760.0 / max(1920, max_x - 200), 960.0 / max(1080, max_y - 100)), 3)
            z_fit = max(0.24, min(0.42, z_fit))
            cam_keys.append({"t": round(t0 + 0.85, 3), "x": mural_cx, "y": mural_cy + 140, "z": z_fit, "r": 0.0})
            cam_keys.append({"t": round(total_duration, 3), "x": mural_cx, "y": mural_cy + 140, "z": round(z_fit * 0.96, 3), "r": 0.0})
            sfx_cues.append({"t": round(max(0.05, t0 - 0.15), 3), "name": "pan_whoosh", "gain": -16.5})
            sfx_cues.append({"t": round(t0 + 0.5, 3), "name": "ding", "gain": -17.0})
        else:
            rot_tilt = -0.6 if idx % 2 == 1 else 0.6
            cam_keys.append({"t": round(t0 + 0.35, 3), "x": bx, "y": by, "z": 0.98, "r": rot_tilt})
            cam_keys.append({"t": round(max(t0 + 0.6, t1 - 0.40), 3), "x": bx, "y": by - 8, "z": 1.04, "r": 0.0})
            sfx_cues.append({"t": round(max(0.05, t0 - 0.28), 3), "name": "pan_whoosh", "gain": -17.5})

        # Synced dry-erase marker scratch foley while MarkerHand draws!
        if comp != "big_picture_pullback":
            n_scratches = max(2, min(5, int(dur / 1.1)))
            for sc_i in range(n_scratches):
                st_t = round(t0 + 0.18 + sc_i * ((dur - 0.55) / max(1, n_scratches)), 3)
                sfx_cues.append({"t": st_t, "name": f"marker{rng.randint(0, 2)}", "gain": -18.5})
            if b.get("highlight_words"):
                sfx_cues.append({"t": round(t0 + dur * 0.45, 3), "name": "highlight", "gain": -19.0})
            if comp in ("rough_graph", "brush_statement"):
                sfx_cues.append({"t": round(t0 + dur * 0.68, 3), "name": "ding", "gain": -20.0})

    fps = 24
    plan = {
        "fps": fps,
        "durationInFrames": int(round(total_duration * fps)) + 6,
        "durationSeconds": round(total_duration, 3),
        "topic": storyboard.get("topic", "Whiteboard Explainer"),
        "channel_name": channel_name,
        "language": language,
        "theme": theme,
        "audioFile": "v8/mix.wav",
        "boardSize": {"width": max_x, "height": max_y},
        "camera": cam_keys,
        "beats": beats_out,
    }
    os.makedirs(os.path.dirname(out_plan_json) or ".", exist_ok=True)
    open(out_plan_json, "w", encoding="utf-8").write(json.dumps(plan, indent=2, ensure_ascii=False))
    print(f"[v8/director] compiled mural ({max_x}x{max_y}, {len(beats_out)} beats, {len(sfx_cues)} marker SFX) -> {out_plan_json}", flush=True)
    return plan, sfx_cues
