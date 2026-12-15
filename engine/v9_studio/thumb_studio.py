#!/usr/bin/env python3
"""UNDERCURRENT V9.5 — 3-Panel Hand-Drawn Whiteboard Comic Thumbnail Designer.
Tailors EVERY panel's character emotion, story-specific multi-color whiteboard SVG drawing,
and 3-part highlighter headline directly to the episode's exact topic & angle!
ZERO external image APIs (no blurry mud, no random anime girls, 100% razor-sharp vector crispness!)."""
from __future__ import annotations
import json, os, re, sys, urllib.request
from typing import Any

VALID_CHARS = {"idea", "shocked", "confused", "smug", "celebrate", "stressed", "none"}
VALID_PROPS = [
    "lightbulb", "gears", "chart_up_laptop", "chart_crash", "cobra_coins",
    "keyboard_jam", "mountain_peak", "brain_sparks", "iceberg", "scales",
    "magnifying_eye", "clock_trap", "rocket", "dominoes", "lock_chain", "crowd_spotlight",
]


def sanitize_svg_inner(raw_svg: str) -> str:
    """Keep ONLY safe, well-formed SVG shape primitives (NO <svg>, NO <text>, NO scripts)."""
    if not raw_svg or not isinstance(raw_svg, str):
        return ""
    s = raw_svg.strip()
    s = re.sub(r"^```(?:svg|xml|html)?\s*|\s*```$", "", s, flags=re.IGNORECASE | re.MULTILINE).strip()
    s = re.sub(r"<svg[^>]*>", "", s, flags=re.IGNORECASE)
    s = re.sub(r"</svg>", "", s, flags=re.IGNORECASE)
    s = re.sub(r"<(script|style|foreignObject|image|iframe|text)[^>]*>.*?</\1>", "", s, flags=re.IGNORECASE | re.DOTALL)
    s = re.sub(r"\son\w+\s*=\s*['\"][^'\"]*['\"]", "", s, flags=re.IGNORECASE)
    s = re.sub(r"javascript:", "", s, flags=re.IGNORECASE)
    hits = re.findall(r"<(path|circle|ellipse|rect|polygon|polyline|line)\b", s, flags=re.IGNORECASE)
    return s.strip() if len(hits) >= 4 else ""


def _extract_json(txt: str) -> dict[str, Any] | None:
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", txt.strip(), flags=re.IGNORECASE | re.MULTILINE)
    a, b = cleaned.find("{"), cleaned.rfind("}")
    if a < 0 or b <= a:
        return None
    try:
        return json.loads(cleaned[a : b + 1])
    except Exception:
        return None


def _call_designer_llm(prompt: str, timeout: int = 75) -> dict[str, Any] | None:
    relay_key = os.environ.get("RELAY_API_KEY", "").strip()
    relay_base = os.environ.get("RELAY_BASE_URL", "https://api.relaymodels.com/v1").rstrip("/")
    gemini_key = os.environ.get("GEMINI_API_KEY", "").strip()

    if relay_key:
        for model in ["deepseek-v4.1-flash", "qwen3.7-plus", "deepseek-v4-flash", "mimo-v2.6-pro"]:
            try:
                body = json.dumps({
                    "model": model,
                    "temperature": 0.68,
                    "max_tokens": 4200,
                    "messages": [
                        {"role": "system", "content": "You are a world-class YouTube whiteboard comic thumbnail designer & SVG artist. Return ONLY valid JSON."},
                        {"role": "user", "content": prompt},
                    ],
                }).encode("utf-8")
                req = urllib.request.Request(f"{relay_base}/chat/completions", data=body, headers={"Authorization": f"Bearer {relay_key}", "Content-Type": "application/json"})
                with urllib.request.urlopen(req, timeout=timeout) as r:
                    res = json.loads(r.read().decode("utf-8"))
                parsed = _extract_json(res["choices"][0]["message"]["content"])
                if parsed:
                    print(f"[v9.5/thumb] 3-panel whiteboard comic designed via Relay:{model}", file=sys.stderr, flush=True)
                    return parsed
            except Exception as exc:
                print(f"[v9.5/thumb] Relay:{model} skipped ({str(exc)[:85]})", file=sys.stderr, flush=True)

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
                    print(f"[v9.5/thumb] 3-panel whiteboard comic designed via Gemini:{gm}", file=sys.stderr, flush=True)
                    return parsed
            except Exception as exc:
                print(f"[v9.5/thumb] Gemini:{gm} skipped ({str(exc)[:85]})", file=sys.stderr, flush=True)
    return None


def _smart_fallback_3panel(topic: str, angle: str) -> dict[str, Any]:
    low = (topic + " " + angle).lower()
    if any(k in low for k in ("cobra", "snake", "bounty", "rat", "incentive")):
        return {
            "word_yellow": "COBRA", "word_black": "BOUNTY", "word_red": "BACKFIRE!",
            "panels": [
                {"mode": "character_prop", "character": "idea", "prop": "cobra_coins", "svg_elements": ""},
                {"mode": "diagram_center", "character": "none", "prop": "dominoes", "svg_elements": ""},
                {"mode": "character_prop", "character": "shocked", "prop": "chart_crash", "svg_elements": ""},
            ],
        }
    if any(k in low for k in ("qwerty", "keyboard", "typewriter", "slow")):
        return {
            "word_yellow": "150 YRS", "word_black": "QWERTY", "word_red": "TRAP!",
            "panels": [
                {"mode": "character_prop", "character": "confused", "prop": "keyboard_jam", "svg_elements": ""},
                {"mode": "diagram_center", "character": "none", "prop": "gears", "svg_elements": ""},
                {"mode": "character_prop", "character": "stressed", "prop": "clock_trap", "svg_elements": ""},
            ],
        }
    if any(k in low for k in ("dunning", "kruger", "expert", "confidence", "peak", "fool")):
        return {
            "word_yellow": "BLIND", "word_black": "CONFIDENCE", "word_red": "TRAP!",
            "panels": [
                {"mode": "character_prop", "character": "smug", "prop": "mountain_peak", "svg_elements": ""},
                {"mode": "diagram_center", "character": "none", "prop": "iceberg", "svg_elements": ""},
                {"mode": "character_prop", "character": "celebrate", "prop": "chart_up_laptop", "svg_elements": ""},
            ],
        }
    words = [w.upper() for w in re.sub(r"[^A-Za-z0-9\s]", "", topic).split() if len(w) > 2]
    return {
        "word_yellow": (words[0] if len(words) > 0 else "THE")[:9],
        "word_black": (words[1] if len(words) > 1 else "HIDDEN")[:11],
        "word_red": (words[2] if len(words) > 2 else "TRUTH!")[:10],
        "panels": [
            {"mode": "character_prop", "character": "idea", "prop": "lightbulb", "svg_elements": ""},
            {"mode": "diagram_center", "character": "none", "prop": "gears", "svg_elements": ""},
            {"mode": "character_prop", "character": "celebrate", "prop": "chart_up_laptop", "svg_elements": ""},
        ],
    }


def generate_on_topic_thumbnail_art(
    topic: str,
    angle: str,
    visual_brief: str,
    accent: str,
    accent2: str,
    pub_v9_dir: str,
    episode_id: str,
    seed: int = 42,
    language: str = "en",
    offline_only: bool = False,
) -> dict[str, Any]:
    """Design a 100% story-specific 3-Panel Hand-Drawn Whiteboard Comic Thumbnail (matching the user's exact reference!)."""
    fb = _smart_fallback_3panel(topic, angle)
    if offline_only:
        return {"style": "whiteboard_3panel", **fb}

    lang_rule = (
        "Write `word_yellow`, `word_black`, `word_red` in short punchy Sinhala Unicode (1 word each, <= 10 chars)."
        if language == "si"
        else "Write `word_yellow`, `word_black`, `word_red` in ultra-punchy English so all 3 read together as ONE natural 3-to-4 word viral title! Example: word_yellow='WHY', word_black='QWERTY', word_red='TRAPS YOU' OR word_yellow='COBRA', word_black='BOUNTY', word_red='BACKFIRE!'. Total across all 3 MUST be <= 22 characters!"
    )

    prompt = f"""Design a 3-PANEL HAND-DRAWN WHITEBOARD COMIC THUMBNAIL (exact style of viral whiteboard animation tutorials: bold yellow-highlighted first word + black middle word + red underlined last word on top, and 3 crisp black-ink rounded comic panels below telling a 3-step visual story!).

VIDEO TOPIC: "{topic}"
STORY ANGLE: "{angle}"

RULES:
1. {lang_rule}
2. Design 3 visual story panels (`panels` array of length 3) specifically illustrating THIS exact topic's narrative arc:
   - Panel 1 (The Hook / Trigger / Illusion): `mode: "character_prop"`, pick the best matching character emotion (`"idea" | "smug" | "confused" | "shocked" | "stressed"`) AND draw a bold story-specific colored whiteboard SVG prop in `svg_elements` (`0..360 x 0..420` canvas).
   - Panel 2 (The Hidden Mechanism / Chaos / Turning Point): `mode: "diagram_center"`, `character: "none"`, draw a BIG, BOLD, COLORED story-specific whiteboard diagram/scene in `svg_elements` (`0..360 x 0..420` canvas) with curved black motion arrows & sketchy ground shadow!
   - Panel 3 (The Payoff / Shocking Outcome / Twist): `mode: "character_prop"`, pick the character's reaction (`"celebrate" | "shocked" | "stressed" | "idea"`) AND draw the visual payoff/twist prop in `svg_elements` (`0..360 x 0..420` canvas).
3. SVG ART RULES for every panel's `svg_elements`:
   - Inner SVG shapes ONLY (`<path>`, `<circle>`, `<ellipse>`, `<rect>`, `<polygon>`, `<line>` — NO `<svg>` wrapper, NO `<text>` tags!).
   - Thick black ink comic outlines (`stroke="#111318" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"`).
   - Bright whiteboard marker fills: `#FFE81A` (yellow), `#EF233C` (red), `#2563EB` (blue), `#22C55E` (green), `#F97316` (orange), `#FFFFFF` (white).
   - Use 6 to 14 clean bold shapes per panel, keeping coordinates cleanly inside x: 25..335, y: 25..385 so nothing clips!
   - Also set a matching fallback `prop` from: {VALID_PROPS}.

Return STRICT JSON:
{{
  "word_yellow": "...",
  "word_black": "...",
  "word_red": "...",
  "panels": [
    {{"mode": "character_prop", "character": "smug", "prop": "mountain_peak", "svg_elements": "<path .../>..."}},
    {{"mode": "diagram_center", "character": "none", "prop": "gears", "svg_elements": "<path .../>..."}},
    {{"mode": "character_prop", "character": "celebrate", "prop": "chart_up_laptop", "svg_elements": "<path .../>..."}}
  ]
}}
"""
    res = _call_designer_llm(prompt)
    if res and isinstance(res.get("panels"), list) and len(res["panels"]) >= 3:
        clean_panels = []
        for idx in range(3):
            p = res["panels"][idx] if isinstance(res["panels"][idx], dict) else {}
            mode = "diagram_center" if (idx == 1 or p.get("mode") == "diagram_center") else "character_prop"
            ch = str(p.get("character") or ("none" if mode == "diagram_center" else fb["panels"][idx]["character"])).lower().strip()
            if ch not in VALID_CHARS:
                ch = "none" if mode == "diagram_center" else "idea"
            pr = str(p.get("prop") or fb["panels"][idx]["prop"]).lower().strip()
            if pr not in VALID_PROPS:
                pr = fb["panels"][idx]["prop"]
            svg = sanitize_svg_inner(str(p.get("svg_elements") or ""))
            clean_panels.append({"mode": mode, "character": ch, "prop": pr, "svg_elements": svg})

        return {
            "style": "whiteboard_3panel",
            "word_yellow": str(res.get("word_yellow") or fb["word_yellow"]).strip()[:12].upper(),
            "word_black": str(res.get("word_black") or fb["word_black"]).strip()[:14].upper(),
            "word_red": str(res.get("word_red") or fb["word_red"]).strip()[:13].upper(),
            "panels": clean_panels,
        }

    return {"style": "whiteboard_3panel", **fb}
