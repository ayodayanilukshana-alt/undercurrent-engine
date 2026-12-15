#!/usr/bin/env python3
"""UNDERCURRENT V10 — DeepSeek AI Showrunner & Multi-World Visual Story Architect."""
from __future__ import annotations
import json, os, random, re, sys, urllib.request
from typing import Any

PALETTES: list[dict[str, str]] = [
    {
        "id": "warm_editorial",
        "name": "Warm Editorial Sketchbook",
        "boardBg": "#faf8f2",
        "ink": "#181c24",
        "inkSoft": "#475569",
        "accent": "#d62828",
        "accent2": "#1d4ed8",
        "gold": "#d97706",
        "highlighter": "rgba(253, 224, 71, 0.58)",
        "darkBg": "#111827",
    },
    {
        "id": "emerald_studio",
        "name": "Crisp Studio Whiteboard + Emerald & Crimson",
        "boardBg": "#ffffff",
        "ink": "#0f172a",
        "inkSoft": "#475569",
        "accent": "#e11d48",
        "accent2": "#059669",
        "gold": "#eab308",
        "highlighter": "rgba(110, 231, 183, 0.45)",
        "darkBg": "#0f172a",
    },
    {
        "id": "cobalt_archival",
        "name": "Archival Paper + Royal Cobalt & Vermilion",
        "boardBg": "#f5efe2",
        "ink": "#211d17",
        "inkSoft": "#5c5245",
        "accent": "#c83e2b",
        "accent2": "#0284c7",
        "gold": "#ca8a04",
        "highlighter": "rgba(251, 191, 36, 0.48)",
        "darkBg": "#1c1917",
    },
    {
        "id": "indigo_modern",
        "name": "Modern Explainer + Indigo & Coral",
        "boardBg": "#f8fafc",
        "ink": "#0f172a",
        "inkSoft": "#475569",
        "accent": "#f43f5e",
        "accent2": "#4f46e5",
        "gold": "#f59e0b",
        "highlighter": "rgba(165, 180, 252, 0.45)",
        "darkBg": "#0b1120",
    },
]

SURFACES = [
    "warm_paper",
    "dot_grid",
    "graph_blue",
    "dark_chalkboard",
    "cork_editorial",
    "blueprint",
    "crisp_whiteboard",
]

TRANSITIONS = ["slide_left", "slide_up", "zoom_punch", "ink_wipe", "crossfade"]

DOMAINS = [
    "Forgotten Engineering Disasters & Clever Fixes (bridges, dams, elevators, skyscrapers, ships, tunnels)",
    "Counter-Intuitive Behavioral Psychology & Decision Paradoxes (NOT Dunning-Kruger! e.g. Hick's Law, Goodhart's Law, Paradox of Choice, Survivorship Bias, Framing)",
    "Wild Historical Economic Blunders & Perverse Incentives (Tulip Mania, Cobra Effect, Great Molasses Flood, 1904 Olympic Marathon, South Sea Bubble)",
    "Invisible Everyday Physics & Urban Infrastructure Secrets (traffic waves, airport runways, submarine cables, city water towers, microwave Faraday cages)",
    "Game Theory & Strategic Traps in Real Life (Braess's Paradox, Prisoner's Dilemma in supermarkets, Dollar Auction, Tragedy of the Commons)",
    "Weird Biology, Memory & Time Perception Paradoxes (why childhood feels longer, placebo surgery, optical illusions, sleep architecture)",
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


def call_deepseek_json(prompt: str, temperature: float = 0.78, max_tokens: int = 7500, timeout: int = 115) -> dict[str, Any] | None:
    relay_key = os.environ.get("RELAY_API_KEY", "").strip()
    relay_base = os.environ.get("RELAY_BASE_URL", "https://api.relaymodels.com/v1").rstrip("/")
    gemini_key = os.environ.get("GEMINI_API_KEY", "").strip()

    if relay_key:
        for model in ["deepseek-v4.1-flash", "deepseek-v4-flash", "qwen3.7-plus", "mimo-v2.6-pro"]:
            try:
                body = json.dumps({
                    "model": model,
                    "temperature": temperature,
                    "max_tokens": max_tokens,
                    "messages": [
                        {"role": "system", "content": "You are an elite documentary showrunner & creative visual director (Veritasium / Johnny Harris / After Skool). Return ONLY valid JSON."},
                        {"role": "user", "content": prompt},
                    ],
                }).encode("utf-8")
                req = urllib.request.Request(f"{relay_base}/chat/completions", data=body, headers={"Authorization": f"Bearer {relay_key}", "Content-Type": "application/json"})
                with urllib.request.urlopen(req, timeout=timeout) as r:
                    res = json.loads(r.read().decode("utf-8"))
                parsed = _extract_json(res["choices"][0]["message"]["content"])
                if parsed:
                    print(f"[v10/architect] JSON ok via Relay:{model}", file=sys.stderr, flush=True)
                    return parsed
            except Exception as exc:
                print(f"[v10/architect] Relay:{model} skipped ({str(exc)[:90]})", file=sys.stderr, flush=True)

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
                    print(f"[v10/architect] JSON ok via Gemini:{gm}", file=sys.stderr, flush=True)
                    return parsed
            except Exception as exc:
                print(f"[v10/architect] Gemini:{gm} skipped ({str(exc)[:90]})", file=sys.stderr, flush=True)
    return None


def resolve_target_minutes(length_mode: str) -> float:
    if length_mode == "sample_90s":
        return 1.5
    if length_mode == "short_long_9_12min":
        return float(random.randint(9, 12))
    if length_mode == "mid_long_14_18min":
        return float(random.randint(14, 18))
    if length_mode == "deep_long_20_26min":
        return float(random.randint(20, 26))
    return float(random.randint(9, 26))


def pick_fresh_topic_and_world(history_path: str, topic_hint: str = "auto", offline_only: bool = False) -> dict[str, Any]:
    past_topics: list[str] = []
    if os.path.exists(history_path):
        try:
            past_topics = [str(x.get("topic", "")) for x in json.loads(open(history_path, "r", encoding="utf-8").read())][-60:]
        except Exception:
            past_topics = []

    pal = random.choice(PALETTES)
    voice = random.choice(["Puck", "Charon", "Fenrir"])

    if topic_hint and topic_hint.strip().lower() not in ("", "auto", "ai_dynamic"):
        return {
            "topic": topic_hint.strip(),
            "angle": "Uncovering the hidden visual mechanics, real history, and counter-intuitive math behind this story",
            "domain": "Custom Topic",
            "palette": pal,
            "voice": voice,
        }

    domain = random.choice(DOMAINS)
    if offline_only:
        return {
            "topic": "Braess's Paradox: Why Building a New Road Can Make Traffic Worse",
            "angle": "How selfish drivers and network math caused Seoul and New York to fix gridlock by tearing highways down",
            "domain": domain,
            "palette": pal,
            "voice": voice,
        }

    nonce = random.randint(10000, 999999)
    avoid = past_topics[-20:] + ["Dunning-Kruger Effect", "QWERTY Keyboard"]
    prompt = f"""Pitch ONE unforgettable, ultra-clickable viral YouTube explainer documentary topic (seed #{nonce}).
REQUIRED DOMAIN: {domain}
STRICTLY FORBIDDEN (already covered recently): {avoid}

RULES:
- Must feature a concrete, verifiable real-world story, surprising numbers, and rich visual objects/places that photograph and sketch brilliantly!
- Veritasium / Johnny Harris / After Skool curiosity level.

Return STRICT JSON:
{{
  "topic": "Specific intriguing title",
  "angle": "2-sentence counter-intuitive hook explaining the hidden twist and real historical/scientific proof"
}}
"""
    res = call_deepseek_json(prompt, temperature=0.92, max_tokens=500, timeout=45)
    if res and res.get("topic"):
        return {
            "topic": str(res["topic"]).strip(),
            "angle": str(res.get("angle") or "Counter-intuitive deep dive").strip(),
            "domain": domain,
            "palette": pal,
            "voice": voice,
        }
    return {
        "topic": "Braess's Paradox: Why Building a New Road Can Make Traffic Worse",
        "angle": "How selfish routing and game theory caused cities to speed up traffic by demolishing highways",
        "domain": domain,
        "palette": pal,
        "voice": voice,
    }


def plan_bespoke_scenes(
    topic: str,
    angle: str,
    target_minutes: float,
    language: str = "en",
    offline_only: bool = False,
) -> list[dict[str, Any]]:
    target_words = max(220, int(target_minutes * 155))
    n_scenes = 5 if target_minutes <= 2.0 else max(22, min(68, round(target_words / 54.0)))
    print(f"[v10/architect] Planning {n_scenes} bespoke AI-coded scenes (~{target_minutes:.1f} min, ~{target_words} words)", file=sys.stderr, flush=True)

    if offline_only:
        return _offline_scenes(topic, angle, n_scenes, language)

    batch_size = 5 if n_scenes <= 10 else 6
    n_batches = max(1, (n_scenes + batch_size - 1) // batch_size)

    arc_prompt = f"""Create a {n_batches}-chapter documentary outline for a {target_minutes:.1f}-minute video on:
TOPIC: "{topic}"
ANGLE: "{angle}"

Return STRICT JSON:
{{
  "chapters": [
    {{"title": "Crisp 3-5 word YouTube chapter title", "focus": "Specific real story, experiment, number, or twist covered in this chapter (zero overlap with other chapters)"}}
  ]
}}
"""
    arc = call_deepseek_json(arc_prompt, temperature=0.72, max_tokens=2000, timeout=65)
    chapters = (arc or {}).get("chapters") if isinstance((arc or {}).get("chapters"), list) else []
    while len(chapters) < n_batches:
        chapters.append({"title": f"Part {len(chapters) + 1}: The Deeper Twist", "focus": f"Fresh real-world case study and hidden mechanism behind {topic}."})
    chapters = chapters[:n_batches]

    lang_rule = (
        "Write `headline`, `chapter_title`, and `sentences` in natural engaging Sinhala Unicode (සිංහල, 13–18 spoken words per sentence!), while keeping `visual_concept` and `photo_queries` in clean ENGLISH."
        if language == "si"
        else "Write `sentences` in crisp, vivid, conversational Veritasium / Johnny Harris English (14–20 spoken words per sentence; spell out years/numbers naturally for TTS)."
    )

    all_scenes: list[dict[str, Any]] = []
    used_concepts: list[str] = []

    for b_idx, ch in enumerate(chapters):
        rem = n_scenes - len(all_scenes)
        cnt = min(batch_size, rem) if b_idx < len(chapters) - 1 else max(3, rem)
        ch_title = str(ch.get("title") or f"Chapter {b_idx + 1}").strip()
        ch_focus = str(ch.get("focus") or angle).strip()

        sc_prompt = f"""You are directing Chapter {b_idx + 1}/{len(chapters)} ("{ch_title}") of a bespoke AI-coded whiteboard & motion documentary.
TOPIC: "{topic}"
CHAPTER FOCUS: "{ch_focus}"
RECENT VISUAL CONCEPTS ALREADY USED (DO NOT REPEAT THESE LAYOUTS!): {used_concepts[-6:]}

Design EXACTLY {cnt} COMPLETELY DIFFERENT visual scenes. Every scene MUST feel hand-crafted for its specific moment!
RULES:
1. {lang_rule}
2. Each scene MUST have 3 to 4 `sentences` (total ~50-65 words per scene).
3. `headline`: crisp 2-5 word visual title (NOT the first words of narration!).
4. `visual_concept`: 2 concrete sentences telling our React/SVG coder EXACTLY what unique composition to code (mix hand-drawn physical mechanisms, timelines, dark chalkboards, pinned archival photos with red arrows, sticky-note evidence walls, custom graphs, before/after blueprints, expressive character reactions — NEVER repeat the same structure!).
5. `surface`: choose varied surfaces from {SURFACES} (NEVER same surface twice in a row!).
6. `photo_queries`: MANDATORY 1 to 2 ULTRA-CONCRETE physical object/place search queries (2-4 English words, e.g. "highway traffic jam aerial", "vintage steam locomotive", "suspension bridge cables", "hospital MRI scanner") so REAL photographs appear in almost every scene! NEVER abstract words like "paradox" or "concept"!
7. `key_numbers`: concrete real numbers/years mentioned in this scene.

Return STRICT JSON:
{{
  "scenes": [
    {{
      "chapter_title": "{ch_title}",
      "headline": "...",
      "visual_concept": "...",
      "surface": "warm_paper",
      "transition": "slide_left",
      "sentences": ["Sentence 1...", "Sentence 2...", "Sentence 3..."],
      "photo_queries": [{{"query": "concrete physical photo search", "caption": "SHORT CAPTION"}}],
      "key_numbers": ["..."]
    }}
  ]
}}
"""
        res = call_deepseek_json(sc_prompt, temperature=0.80, max_tokens=5500, timeout=105)
        batch_scenes = (res or {}).get("scenes") if isinstance((res or {}).get("scenes"), list) else []
        if not batch_scenes:
            batch_scenes = _offline_scenes(f"{topic} - {ch_title}", ch_focus, cnt, language)

        for raw_sc in batch_scenes[:cnt]:
            sents = [str(s).strip() for s in (raw_sc.get("sentences") or []) if str(s).strip()]
            if not sents:
                continue
            surf = str(raw_sc.get("surface") or "").strip()
            if surf not in SURFACES or (all_scenes and surf == all_scenes[-1]["surface"]):
                surf = SURFACES[(len(all_scenes) * 2 + b_idx) % len(SURFACES)]
            tr = str(raw_sc.get("transition") or "").strip()
            if tr not in TRANSITIONS:
                tr = TRANSITIONS[len(all_scenes) % len(TRANSITIONS)]

            pqs = []
            for pq in (raw_sc.get("photo_queries") if isinstance(raw_sc.get("photo_queries"), list) else [])[:2]:
                if isinstance(pq, dict) and str(pq.get("query") or "").strip():
                    pqs.append({"query": str(pq["query"]).strip(), "caption": str(pq.get("caption") or pq["query"])[:30].upper()})
                elif isinstance(pq, str) and pq.strip():
                    pqs.append({"query": pq.strip(), "caption": pq.strip()[:30].upper()})

            sc_obj = {
                "id": f"Scene_{len(all_scenes):02d}",
                "chapter_title": ch_title,
                "headline": str(raw_sc.get("headline") or ch_title).strip()[:52],
                "visual_concept": str(raw_sc.get("visual_concept") or f"Original whiteboard illustration depicting {ch_title}").strip(),
                "surface": surf,
                "transition": tr,
                "sentences": sents,
                "photo_queries": pqs,
                "key_numbers": [str(x) for x in (raw_sc.get("key_numbers") or [])[:4]],
            }
            all_scenes.append(sc_obj)
            used_concepts.append(f"{sc_obj['surface']}: {sc_obj['visual_concept'][:90]}")

    return all_scenes


def _offline_scenes(topic: str, angle: str, n: int, language: str) -> list[dict[str, Any]]:
    concepts = [
        ("warm_paper", "Pinned aerial highway photograph on right with hand-drawn red detour arrows and bold impact headline on left"),
        ("blueprint", "Architectural blueprint network diagram showing two competing routes A and B with live animated travel time badges"),
        ("dark_chalkboard", "Dramatic chalkboard calculation showing selfish Nash equilibrium vs cooperative optimal flow with glowing yellow highlights"),
        ("cork_editorial", "Investigative evidence board with two pinned city photos connected by red string and three angled sticky notes"),
        ("graph_blue", "Hand-sketched traffic delay curve climbing sharply after a shortcut opens, with shocked character reaction on left"),
    ]
    out = []
    for i in range(n):
        surf, vc = concepts[i % len(concepts)]
        sents = [
            f"Scene {i + 1} explores {topic} through concrete engineering and real city history.",
            "When planners added a faster shortcut, individual drivers all shifted into the exact same bottleneck.",
            "The surprising result proved that removing capacity can actually accelerate the entire network.",
        ]
        if language == "si":
            sents = [
                f"{topic[:28]} පිළිබඳ {i + 1} වන දර්ශනයෙන් සැඟවුණු තාක්ෂණික සත්‍යය හෙළි වේ.",
                "අලුත් කෙටි මාර්ගයක් එකතු කළ විට හැමෝම එකම තැනට යොමු වී තදබදය දෙගුණ වේ.",
                "එබැවින් සමහර පද්ධතිවල කොටසක් ඉවත් කිරීමෙන් මුළු පද්ධතියම වේගවත් වේ.",
            ]
        out.append({
            "id": f"Scene_{i:02d}",
            "chapter_title": f"Part {(i // 3) + 1}: {topic[:28]}",
            "headline": f"INSIGHT #{i + 1}: {topic.split()[0].upper()}",
            "visual_concept": vc,
            "surface": surf,
            "transition": TRANSITIONS[i % len(TRANSITIONS)],
            "sentences": sents,
            "photo_queries": [{"query": "city highway traffic aerial", "caption": "URBAN NETWORK"}],
            "key_numbers": ["1968", "42%"],
        })
    return out
