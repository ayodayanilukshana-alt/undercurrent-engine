#!/usr/bin/env python3
"""UNDERCURRENT V8.1 — Multi-Video Diversity Whiteboard Director, High-CTR Thumbnail Planner & 8-Min Expander."""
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
    "spotlight_eye", "person_explain", "person_aha", "person_curious",
]

COMPOSITIONS = [
    "center_metaphor", "character_scene", "sketch_strip_3", "ink_sketch_reveal",
    "cause_effect_flow", "rough_graph", "balance_compare", "brush_statement", "mind_map",
]

# 3 Completely Distinct Episode Showcase Blueprints (different topics, openers, structures, themes, voices & thumbnails!)
EPISODE_SHOWCASES: list[dict[str, Any]] = [
    # EPISODE 1: Finance/Math Illusion — opens with `center_metaphor`, `split_vs_dilemma` thumbnail
    {
        "slot_id": "ep1_compounding",
        "theme_id": "classic_rsa",
        "voice": "Puck",
        "topic": "Why Your Brain Falls for the Compounding Illusion (The 1% Rule)",
        "thumbnail": {
            "archetype": "split_vs_dilemma",
            "eyebrow": "THE 30-DAY TEST",
            "hook_line1": "$1,000,000 NOW",
            "hook_line2": "OR ONE PENNY?",
            "accent_word": "$5.36M?!",
            "stat_badge": "$5.36M",
            "left_label": "TRAP CHOICE",
            "right_label": "THE 1% SECRET",
            "stamp_text": "37.78X",
            "hero_icon": "coins",
            "secondary_icon": "money",
        },
        "beats": [
            {
                "composition": "center_metaphor",
                "narration": "If someone offered you one million dollars today, or a single penny that doubles every day for thirty days, which would you pick?",
                "title": "A PENNY OR A MILLION?",
                "subtitle": "Most people grab the instant million—and lose over four million dollars.",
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
                "narration": "The exact same math governs everyday habits. Improve by just one percent each day, and you end the year thirty-seven times better.",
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
                "narration": "This single principle quietly drives four massive areas of life: wealth, knowledge, health, and reputation—all rewarding patience over intensity.",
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
    },

    # EPISODE 2: Psychology Decision Trap — opens with `character_scene`, `hero_arrow_secret` thumbnail
    {
        "slot_id": "ep2_sunk_cost",
        "theme_id": "warm_sketchbook",
        "voice": "Charon",
        "topic": "The Sunk Cost Trap: Why Smart People Keep Backing Bad Decisions",
        "thumbnail": {
            "archetype": "hero_arrow_secret",
            "eyebrow": "PSYCHOLOGY TRAP",
            "hook_line1": "WHY SMART PEOPLE",
            "hook_line2": "NEVER WALK AWAY",
            "accent_word": "SUNK COST",
            "stat_badge": "84% TRAP",
            "left_label": "PAST LOSS",
            "right_label": "FUTURE VALUE",
            "stamp_text": "BRAIN BIAS",
            "hero_icon": "scales",
            "secondary_icon": "lock",
            "photo_query": {"query": "chess game decision thinking", "caption": "THE NEXT MOVE"},
        },
        "beats": [
            {
                "composition": "character_scene",
                "narration": "Imagine buying a non-refundable hundred-dollar concert ticket, then waking up with a terrible flu during a freezing thunderstorm. Would you still force yourself to go?",
                "title": "THE $100 TICKET DILEMMA",
                "subtitle": "The money is already gone—yet our brains refuse to let it go.",
                "highlight_words": ["$100", "gone"],
                "character_mood": "curious",
                "speech_left": "I already paid $100!",
                "icon": "money",
            },
            {
                "composition": "balance_compare",
                "narration": "Economists call this the Sunk Cost Fallacy: letting past unrecoverable losses dictate future choices instead of weighing what happens next.",
                "title": "PAST PAIN VS. FUTURE REALITY",
                "highlight_words": ["PAST", "FUTURE"],
                "compare_left": {"title": "EMOTIONAL BRAIN", "icon": "lock", "points": ["Protects past ego", "Hates admitting loss"]},
                "compare_right": {"title": "RATIONAL CHOICE", "icon": "scales", "points": ["Ignores sunk cash", "Maximizes tomorrow"]},
            },
            {
                "composition": "ink_sketch_reveal",
                "narration": "In the nineteen sixties, Britain and France poured billions into the Concorde supersonic jet long after studies proved it would never turn a profit.",
                "title": "THE CONCORDE FALLACY",
                "subtitle": "Neither government wanted to be the first to admit billions were wasted.",
                "highlight_words": ["CONCORDE", "billions"],
                "photo_query": {"query": "Concorde supersonic jet flight", "caption": "CONCORDE · BILLIONS INVESTED"},
                "reveal_color": True,
            },
            {
                "composition": "mind_map",
                "narration": "The same hidden trap keeps people stuck in four everyday prisons: dead-end careers, failing businesses, toxic relationships, and half-read boring books.",
                "title": "FOUR HIDDEN PRISONS",
                "spokes": [
                    {"icon": "factory", "label": "DEAD-END JOBS"},
                    {"icon": "chart_down", "label": "FAILING PROJECTS"},
                    {"icon": "book", "label": "BORING BOOKS"},
                    {"icon": "hourglass", "label": "WASTED YEARS"},
                ],
            },
            {
                "composition": "rough_graph",
                "narration": "In classic behavioral experiments, people who paid full price for a bad meal forced themselves to eat nearly twice as much as people who got it free.",
                "title": "PAYING MORE MAKES US SUFFER MORE",
                "highlight_words": ["SUFFER", "MORE"],
                "bars": [
                    {"label": "FREE TICKET", "value": 42, "display": "42% STAY"},
                    {"label": "DISCOUNTED", "value": 68, "display": "68% STAY"},
                    {"label": "FULL PRICE", "value": 91, "display": "91% STAY", "highlight": True},
                ],
                "metric_value": "91%",
                "metric_label": "REFUSE TO QUIT",
            },
            {
                "composition": "cause_effect_flow",
                "narration": "Why? Because walking away forces us to convert a vague 'unfinished investment' into a permanent, painful loss on our mental scoreboard.",
                "title": "WHY QUITTING FEELS LIKE LOSING",
                "highlight_words": ["QUITTING", "LOSING"],
                "steps": [
                    {"icon": "coins", "label": "INVEST TIME/CASH"},
                    {"icon": "brain", "label": "FEAR OF WASTE"},
                    {"icon": "lock", "label": "DOUBLE DOWN"},
                ],
            },
            {
                "composition": "sketch_strip_3",
                "narration": "To break free, use the Zero-Based Reset: ask yourself, 'If I had zero invested today, would I start this again right now?'",
                "title": "THE ZERO-BASED RESET",
                "highlight_words": ["ZERO-BASED", "RESET"],
                "steps": [
                    {"icon": "magnifier", "label": "1. FREEZE", "sub": "Ignore past cost"},
                    {"icon": "scales", "label": "2. ASK TODAY", "sub": "Would I buy now?"},
                    {"icon": "rocket", "label": "3. PIVOT FAST", "sub": "Free your future"},
                ],
            },
            {
                "composition": "brush_statement",
                "narration": "Never cling to a mistake just because you spent a long time making it.",
                "title": "DON'T CLING TO PAST MISTAKES",
                "subtitle": "Your future owes nothing to your past.",
                "highlight_words": ["PAST", "MISTAKES"],
                "icon": "shield",
            },
            {
                "composition": "big_picture_pullback",
                "narration": "Zoom out on the whole board: smart decision-makers don't chase sunk costs—they cut losses early and reinvest in what actually works.",
                "title": "CUT LOSSES. FREE YOUR FUTURE.",
                "subtitle": "Escaping the Sunk Cost Trap.",
                "highlight_words": ["FREE", "FUTURE"],
            },
        ],
    },

    # EPISODE 3: Social Perception Paradox — opens with `ink_sketch_reveal`, `shock_stat_magnifier` thumbnail
    {
        "slot_id": "ep3_spotlight",
        "theme_id": "studio_cobalt",
        "voice": "Fenrir",
        "topic": "The Spotlight Effect: Why Nobody Notices Your Mistakes as Much as You Think",
        "thumbnail": {
            "archetype": "shock_stat_magnifier",
            "eyebrow": "SOCIAL PSYCHOLOGY",
            "hook_line1": "HOW MANY PEOPLE",
            "hook_line2": "ACTUALLY NOTICE?",
            "accent_word": "ONLY 23%",
            "stat_badge": "ONLY 23%",
            "left_label": "YOUR FEAR",
            "right_label": "REALITY",
            "stamp_text": "SPOTLIGHT LIE",
            "hero_icon": "spotlight_eye",
            "secondary_icon": "brain",
            "photo_query": {"query": "busy city crowd street walking", "caption": "EVERYONE IN THEIR OWN WORLD"},
        },
        "beats": [
            {
                "composition": "ink_sketch_reveal",
                "narration": "Walk into a crowded room with a tiny coffee stain on your shirt, and it feels like every single pair of eyes is locked onto your chest.",
                "title": "THE INVISIBLE SPOTLIGHT",
                "subtitle": "We overestimate how closely other people observe us.",
                "highlight_words": ["INVISIBLE", "SPOTLIGHT"],
                "photo_query": {"query": "busy city crowd street walking", "caption": "CROWDED ROOM ILLUSION"},
                "reveal_color": False,
            },
            {
                "composition": "rough_graph",
                "narration": "In a famous Cornell University experiment, students wore an embarrassing Barry Manilow t-shirt into a room. They guessed half the room noticed—only twenty-three percent did.",
                "title": "THE CORNELL T-SHIRT EXPERIMENT",
                "highlight_words": ["CORNELL", "23%"],
                "bars": [
                    {"label": "WHAT WEARERS GUESSED", "value": 50, "display": "50% NOTICED"},
                    {"label": "ACTUAL OBSERVERS", "value": 23, "display": "ONLY 23%", "highlight": True},
                ],
                "metric_value": "23%",
                "metric_label": "ACTUALLY NOTICED",
            },
            {
                "composition": "character_scene",
                "narration": "Psychologists call this the Spotlight Effect. Because you are the center of your own universe, your brain tricks you into thinking you are the center of everyone else's.",
                "title": "THE EGOCENTRIC ANCHOR",
                "subtitle": "Everyone else is busy worrying about their own imaginary spotlight.",
                "highlight_words": ["EGOCENTRIC", "everyone"],
                "character_mood": "aha",
                "speech_left": "They're watching their own shirt!",
                "icon": "spotlight_eye",
            },
            {
                "composition": "sketch_strip_3",
                "narration": "Here is what actually happens inside a stranger's mind within ten seconds of your awkward moment: glance, forget, and return to their own problems.",
                "title": "THE 10-SECOND MEMORY FADE",
                "highlight_words": ["10-SECOND", "FADE"],
                "steps": [
                    {"icon": "spotlight_eye", "label": "1. BRIEF GLANCE", "sub": "0.5 seconds"},
                    {"icon": "brain", "label": "2. SELF-FOCUS", "sub": "Back to own worries"},
                    {"icon": "clock", "label": "3. ERASED", "sub": "Gone by dinner"},
                ],
            },
            {
                "composition": "mind_map",
                "narration": "Dropping this illusion unlocks four immediate superpowers: speaking up in meetings, starting creative projects, dressing boldly, and recovering fast from mistakes.",
                "title": "FREEDOM FROM THE SPOTLIGHT",
                "spokes": [
                    {"icon": "megaphone", "label": "SPEAK BOLDLY"},
                    {"icon": "rocket", "label": "LAUNCH IDEAS"},
                    {"icon": "shield", "label": "ZERO PANIC"},
                    {"icon": "trophy", "label": "FAST GROWTH"},
                ],
            },
            {
                "composition": "balance_compare",
                "narration": "Compare the mental energy wasted rehearsing imaginary judgment against the calm confidence of realizing nobody is keeping score.",
                "title": "IMAGINARY CROWD VS. REAL LIFE",
                "highlight_words": ["IMAGINARY", "REAL"],
                "compare_left": {"title": "ANXIOUS MIND", "icon": "magnifying" if False else "magnifier", "points": ["100% under scrutiny", "Paralyzed by fear"]},
                "compare_right": {"title": "ACTUAL ROOM", "icon": "globe", "points": ["77% never even notice", "Free to take risks"]},
            },
            {
                "composition": "brush_statement",
                "narration": "You wouldn't worry so much about what others think of you if you realized how seldom they do.",
                "title": "NOBODY IS KEEPING SCORE",
                "subtitle": "Step out of the imaginary spotlight and build.",
                "highlight_words": ["NOBODY", "SCORE"],
                "icon": "lightbulb",
            },
            {
                "composition": "big_picture_pullback",
                "narration": "Step back and see the big picture: the spotlight was never on you—which means you are completely free to try, fail, and grow.",
                "title": "TURN OFF THE SPOTLIGHT.",
                "subtitle": "The quiet freedom of the Spotlight Effect.",
                "highlight_words": ["SPOTLIGHT"],
            },
        ],
    },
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


def _call_ai_json(prompt: str, timeout: int = 110) -> dict[str, Any] | None:
    relay_key = os.environ.get("RELAY_API_KEY", "").strip()
    relay_base = os.environ.get("RELAY_BASE_URL", "https://api.relaymodels.com/v1").rstrip("/")
    gemini_key = os.environ.get("GEMINI_API_KEY", "").strip()

    if relay_key:
        for model in ["deepseek-v4-flash", "mimo-v2.6-pro", "deepseek-v4.1-flash", "qwen3.7-plus"]:
            try:
                body = json.dumps({
                    "model": model,
                    "temperature": 0.72,
                    "max_tokens": 7500,
                    "messages": [
                        {"role": "system", "content": "You are an RSA Animate / After Skool senior whiteboard director and viral YouTube thumbnail strategist. Return ONLY valid JSON."},
                        {"role": "user", "content": prompt},
                    ],
                }).encode("utf-8")
                req = urllib.request.Request(f"{relay_base}/chat/completions", data=body, headers={"Authorization": f"Bearer {relay_key}", "Content-Type": "application/json"})
                with urllib.request.urlopen(req, timeout=timeout) as r:
                    res = json.loads(r.read().decode("utf-8"))
                parsed = _extract_json(res["choices"][0]["message"]["content"])
                if parsed:
                    print(f"[v8.1/director] AI storyboard + thumbnail planned via Relay:{model}", flush=True)
                    return parsed
            except Exception as exc:
                print(f"[v8.1/director] Relay:{model} skipped ({str(exc)[:95]})", flush=True)

    if gemini_key:
        for gm in ["gemini-2.5-flash", "gemini-2.0-flash"]:
            try:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{gm}:generateContent?key={gemini_key}"
                body = json.dumps({"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"temperature": 0.72, "responseMimeType": "application/json"}}).encode("utf-8")
                req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
                with urllib.request.urlopen(req, timeout=timeout) as r:
                    res = json.loads(r.read().decode("utf-8"))
                parsed = _extract_json(res["candidates"][0]["content"]["parts"][0]["text"])
                if parsed:
                    print(f"[v8.1/director] AI storyboard + thumbnail planned via Gemini:{gm}", flush=True)
                    return parsed
            except Exception as exc:
                print(f"[v8.1/director] Gemini:{gm} skipped ({str(exc)[:95]})", flush=True)
    return None


def plan_whiteboard_episode(
    topic: str,
    slot_index: int = 0,
    length_mode: str = "sample_75s",
    language: str = "en",
    offline_only: bool = False,
) -> dict[str, Any]:
    """Plan a distinct Whiteboard Episode + High-CTR Thumbnail (supports 3 distinct showcase slots AND sample_75s / full_8min)."""
    showcase = json.loads(json.dumps(EPISODE_SHOWCASES[slot_index % len(EPISODE_SHOWCASES)]))
    is_calibrated = topic.strip().lower() in ("", "calibrated", "auto_3_distinct")

    if offline_only or (is_calibrated and length_mode == "sample_75s"):
        return showcase

    target_beats = 42 if length_mode == "full_8min" else 10
    chosen_topic = showcase["topic"] if is_calibrated else topic.strip()
    forced_opener = ["center_metaphor", "character_scene", "ink_sketch_reveal"][slot_index % 3]
    forced_thumb = ["split_vs_dilemma", "hero_arrow_secret", "shock_stat_magnifier"][slot_index % 3]

    lang_rule = (
        "Write narration, titles, subtitles, labels, highlight_words, and thumbnail text in natural Sinhala Unicode (සිංහල, 12–18 words per beat), while keeping `photo_query.query` in clean 2–4 word ENGLISH!"
        if language == "si"
        else "Write warm, crisp, engaging English narration (16–24 spoken words per beat; spell out numbers/years naturally for TTS)."
    )

    prompt = f"""You are a senior RSA Animate / After Skool whiteboard animator & viral YouTube thumbnail strategist.
Create a {target_beats}-beat whiteboard documentary on:
TOPIC: "{chosen_topic}"

MANDATORY DIVERSITY & ANTI-POWERPOINT RULES:
1. Beat 1 MUST open with `composition: "{forced_opener}"` so parallel episodes never start alike.
2. Beats 1..{target_beats - 1} MUST rotate across varied `composition` types from {COMPOSITIONS} — NEVER repeat the same `composition` twice in a row!
3. Beat {target_beats} (the FINAL beat) MUST be `"big_picture_pullback"`.
4. Include AT LEAST {4 if length_mode == 'full_8min' else 2} `ink_sketch_reveal` beats with concrete 2–4 word `photo_query` terms.
5. Also design a HIGH-CTR 1280x720 YouTube `thumbnail` object using `archetype: "{forced_thumb}"` (2–3 word bold hook_line1, hook_line2, 1–2 word accent_word, stat_badge, stamp_text, hero_icon from {AVAILABLE_ICONS}, and optional `photo_query`).
6. {lang_rule}

Return STRICT JSON matching this exact structure:
{{
  "topic": "{chosen_topic}",
  "thumbnail": {json.dumps(showcase["thumbnail"])},
  "beats": [ ... {target_beats} beat objects ... ]
}}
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
            if idx == 0:
                comp = forced_opener
            elif idx == len(planned["beats"]) - 1:
                comp = "big_picture_pullback"
            elif comp == "big_picture_pullback" or comp == prev:
                comp = COMPOSITIONS[(idx * 3 + slot_index + 1) % len(COMPOSITIONS)]
            if not str(b.get("narration") or "").strip():
                continue
            b["composition"] = comp
            b.setdefault("title", str(b.get("narration", ""))[:36])
            clean.append(b)
            prev = comp
        if len(clean) >= 6:
            clean[-1]["composition"] = "big_picture_pullback"
            planned["beats"] = clean
            if not isinstance(planned.get("thumbnail"), dict):
                planned["thumbnail"] = showcase["thumbnail"]
            else:
                th = json.loads(json.dumps(showcase["thumbnail"]))
                th.update(planned["thumbnail"])
                th["archetype"] = forced_thumb
                planned["thumbnail"] = th
            print(f"[v8.1/director] slot={slot_index} sequence: {[b['composition'] for b in clean]}", flush=True)
            return planned

    return showcase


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
    theme = THEMES.get(theme_id, THEMES["classic_rsa"])
    beats = storyboard["beats"]
    n = len(beats)

    # Dynamic grid columns (3 cols for 10-beat sample, 5 cols for 42-beat full 8-min documentary!)
    cols = 5 if n > 15 else 3
    DX, DY = 2350, 1550
    X0, Y0 = 1250, 820
    draw_beats = n - 1 if beats[-1]["composition"] == "big_picture_pullback" else n

    coords: list[tuple[int, int]] = []
    for i in range(draw_beats):
        row = i // cols
        col = (i % cols) if (row % 2 == 0) else (cols - 1 - (i % cols))
        coords.append((X0 + col * DX, Y0 + row * DY))

    max_x = max(c[0] for c in coords) + 1250
    max_y = max(c[1] for c in coords) + 950
    mural_cx = (min(c[0] for c in coords) + max(c[0] for c in coords)) // 2
    mural_cy = (min(c[1] for c in coords) + max(c[1] for c in coords)) // 2

    if len(coords) < n:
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

        if idx == 0:
            cam_keys.append({"t": 0.0, "x": bx, "y": by, "z": 1.0, "r": 0.0})
            cam_keys.append({"t": round(max(0.4, t1 - 0.42), 3), "x": bx, "y": by - 10, "z": 1.05, "r": 0.0})
        elif comp == "big_picture_pullback":
            z_fit = round(min(1760.0 / max(1920, max_x - 200), 960.0 / max(1080, max_y - 100)), 3)
            z_fit = max(0.18, min(0.42, z_fit))
            cam_keys.append({"t": round(t0 + 0.85, 3), "x": mural_cx, "y": mural_cy + 140, "z": z_fit, "r": 0.0})
            cam_keys.append({"t": round(total_duration, 3), "x": mural_cx, "y": mural_cy + 140, "z": round(z_fit * 0.96, 3), "r": 0.0})
            sfx_cues.append({"t": round(max(0.05, t0 - 0.15), 3), "name": "pan_whoosh", "gain": -16.5})
            sfx_cues.append({"t": round(t0 + 0.5, 3), "name": "ding", "gain": -17.0})
        else:
            rot_tilt = -0.6 if idx % 2 == 1 else 0.6
            cam_keys.append({"t": round(t0 + 0.35, 3), "x": bx, "y": by, "z": 0.98, "r": rot_tilt})
            cam_keys.append({"t": round(max(t0 + 0.6, t1 - 0.40), 3), "x": bx, "y": by - 8, "z": 1.04, "r": 0.0})
            sfx_cues.append({"t": round(max(0.05, t0 - 0.28), 3), "name": "pan_whoosh", "gain": -17.5})

        if comp != "big_picture_pullback":
            n_scratches = max(2, min(5, int(dur / 1.1)))
            for sc_i in range(n_scratches):
                st_t = round(t0 + 0.18 + sc_i * ((dur - 0.55) / max(1, n_scratches)), 3)
                sfx_cues.append({"t": st_t, "name": f"marker{rng.randint(0, 2)}", "gain": -18.5})
            if b.get("highlight_words"):
                sfx_cues.append({"t": round(t0 + dur * 0.45, 3), "name": "highlight", "gain": -19.0})
            if comp in ("rough_graph", "brush_statement"):
                sfx_cues.append({"t": round(t0 + dur * 0.68, 3), "name": "ding", "gain": -20.0})

    # Bind High-CTR Thumbnail spec + hero asset
    thumb = json.loads(json.dumps(storyboard.get("thumbnail") or EPISODE_SHOWCASES[0]["thumbnail"]))
    th_slot = thumb.pop("_thumb_slot", None)
    thumb.pop("photo_query", None)
    if th_slot and th_slot in assets_map:
        thumb["hero_asset"] = assets_map[th_slot]
    elif assets_map:
        # Reuse first fetched ink-sketch/color visual so thumbnail always has rich art if available
        first_key = sorted(assets_map.keys())[0]
        thumb["hero_asset"] = assets_map[first_key]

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
        "thumbnail": thumb,
    }
    os.makedirs(os.path.dirname(out_plan_json) or ".", exist_ok=True)
    open(out_plan_json, "w", encoding="utf-8").write(json.dumps(plan, indent=2, ensure_ascii=False))
    print(f"[v8.1/director] compiled mural ({max_x}x{max_y}, {len(beats_out)} beats, thumb={thumb['archetype']}) -> {out_plan_json}", flush=True)
    return plan, sfx_cues
