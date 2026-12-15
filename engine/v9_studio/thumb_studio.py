#!/usr/bin/env python3
"""UNDERCURRENT V9.1 — On-Topic High-CTR Whiteboard Thumbnail Artwork Engine.
Eliminates random irrelevant stock photos (horses/flowers/bridges) permanently!
Priority order:
  1. AI-generated hand-drawn whiteboard editorial illustration (Gemini Image -> Pollinations Flux)
  2. Rich multi-color AI-authored SVG scene (viewBox 0..640 x 0..640, sanitized!)
  3. Vision-verified concrete photo (gated by nemotron-3.5-super-vl / Gemini Flash >= 7/10)."""
from __future__ import annotations
import base64, json, os, re, sys, time, urllib.parse, urllib.request
import numpy as np
from PIL import Image, ImageDraw

UA = "UndercurrentStudio/9.1 (https://github.com/ayodayanilukshana-alt/undercurrent-engine)"

SAFE_SVG_TAGS = {"g", "path", "circle", "ellipse", "rect", "line", "polygon", "polyline", "text", "defs", "linearGradient", "stop"}


def sanitize_svg_inner(raw_svg: str) -> str:
    """Keep ONLY safe, well-formed SVG shape elements for embedding inside <svg viewBox='0 0 640 640'>."""
    if not raw_svg or not isinstance(raw_svg, str):
        return ""
    s = raw_svg.strip()
    # Strip markdown fences or outer <svg> wrapper
    s = re.sub(r"^```(?:svg|xml|html)?\s*|\s*```$", "", s, flags=re.IGNORECASE | re.MULTILINE).strip()
    s = re.sub(r"<svg[^>]*>", "", s, flags=re.IGNORECASE)
    s = re.sub(r"</svg>", "", s, flags=re.IGNORECASE)
    # Remove any script/style/foreignObject/image/event handlers
    s = re.sub(r"<(script|style|foreignObject|image|iframe)[^>]*>.*?</\1>", "", s, flags=re.IGNORECASE | re.DOTALL)
    s = re.sub(r"\son\w+\s*=\s*['\"][^'\"]*['\"]", "", s, flags=re.IGNORECASE)
    s = re.sub(r"javascript:", "", s, flags=re.IGNORECASE)
    # Check it actually contains at least 3 vector drawing elements
    hits = re.findall(r"<(path|circle|ellipse|rect|polygon|polyline|line)\b", s, flags=re.IGNORECASE)
    if len(hits) < 3:
        return ""
    return s.strip()


def _validate_image_file(path: str) -> bool:
    try:
        if not os.path.exists(path) or os.path.getsize(path) < 12000:
            return False
        with Image.open(path) as im:
            im.load()
            w, h = im.size
            if min(w, h) < 380:
                return False
            arr = np.asarray(im.convert("L").resize((64, 64)), np.float32)
            if float(arr.std()) < 12.0:
                return False
        return True
    except Exception:
        return False


def _try_gemini_image(art_prompt: str, out_path: str) -> bool:
    """Tier 1A: Try Gemini native image generation (if enabled on user's GEMINI_API_KEY)."""
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        return False
    for model in ["gemini-2.0-flash-exp-image-generation", "gemini-2.5-flash-image-preview"]:
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}"
            body = json.dumps({
                "contents": [{"parts": [{"text": art_prompt}]}],
                "generationConfig": {"responseModalities": ["IMAGE", "TEXT"]},
            }).encode("utf-8")
            req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=55) as r:
                data = json.loads(r.read().decode("utf-8"))
            for cand in data.get("candidates") or []:
                for part in (cand.get("content") or {}).get("parts") or []:
                    inl = part.get("inlineData") or {}
                    if str(inl.get("mimeType") or "").startswith("image/") and inl.get("data"):
                        raw = base64.b64decode(inl["data"])
                        open(out_path, "wb").write(raw)
                        if _validate_image_file(out_path):
                            print(f"[v9.1/thumb] AI illustration ok via Gemini:{model}", file=sys.stderr, flush=True)
                            return True
        except Exception as exc:
            print(f"[v9.1/thumb] Gemini:{model} skipped ({str(exc)[:85]})", file=sys.stderr, flush=True)
    return False


def _try_pollinations_flux(art_prompt: str, out_path: str, seed: int = 42) -> bool:
    """Tier 1B: Free Pollinations Flux AI illustration (zero API key, clean whiteboard marker art, NO text!)."""
    try:
        encoded = urllib.parse.quote(art_prompt, safe="")
        url = f"https://image.pollinations.ai/prompt/{encoded}?width=768&height=768&model=flux&nologo=true&enhance=false&seed={seed}"
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "image/jpeg,image/png,*/*"})
        with urllib.request.urlopen(req, timeout=45) as r:
            ctype = str(r.headers.get("Content-Type") or "")
            blob = r.read()
        if "image" not in ctype.lower() or len(blob) < 15000:
            return False
        open(out_path, "wb").write(blob)
        if _validate_image_file(out_path):
            # Auto-crop 10% off bottom & right to cleanly remove any corner badge/watermark
            with Image.open(out_path) as im:
                w, h = im.size
                cropped = im.crop((0, 0, int(w * 0.92), int(h * 0.89))).convert("RGB")
                cropped.save(out_path, format="JPEG", quality=93)
            print(f"[v9.2/thumb] AI illustration ok & watermark-cropped via Pollinations Flux", file=sys.stderr, flush=True)
            return True
    except Exception as exc:
        print(f"[v9.1/thumb] Pollinations skipped ({str(exc)[:90]})", file=sys.stderr, flush=True)
    return False


def _call_llm_svg(topic: str, angle: str, accent: str, accent2: str, timeout: int = 60) -> str:
    """Tier 2: Ask Relay/Gemini LLM to author a RICH, COLORED, EXPRESSIVE 640x640 whiteboard SVG illustration
    directly depicting this specific topic (zero text inside SVG, thick marker outlines, filled marker washes!)."""
    relay_key = os.environ.get("RELAY_API_KEY", "").strip()
    relay_base = os.environ.get("RELAY_BASE_URL", "https://api.relaymodels.com/v1").rstrip("/")
    gemini_key = os.environ.get("GEMINI_API_KEY", "").strip()

    prompt = f"""Design a bold, expressive, editorial whiteboard cartoon/diagram illustration inside a 640x640 SVG canvas for a viral YouTube thumbnail about:
TOPIC: "{topic}"
ANGLE: "{angle}"

ART DIRECTION (After Skool / Veritasium / TED-Ed whiteboard illustration):
- Return ONLY the inner SVG elements (NO <svg> wrapper, NO markdown fences, NO <text> elements at all!).
- Use 10 to 20 rich shapes: <path>, <circle>, <ellipse>, <rect>, <polygon>, <line>.
- Make it IMMEDIATELY recognizable as the story's core visual metaphor (e.g., for Dunning-Kruger: a steep red mountain peak curve with a smug character standing on top & a huge dark valley; for Faraday Cage / Microwave: a cutaway oven door with metal grid blocking giant red sine waves while tiny blue waves pass through; for 1904 Marathon: a vintage car speeding past a dizzy exhausted runner with dust clouds; for Cobra Effect: a basket of coiled cobras overflowing with coins!).
- Use thick charcoal marker outlines (`stroke="#111827" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"`).
- Fill key areas with bold marker colors: primary accent `{accent}`, secondary `{accent2}`, warm highlighter yellow `#fde047`, soft cream `#fef3c7`, sky `#bae6fd`, and clean shadows `rgba(15,23,42,0.12)`.
- Keep ALL artwork inside x: 40..600, y: 40..600 so nothing clips!
- ZERO <text> tags! Pure bold visual storytelling!
"""
    if relay_key:
        for model in ["deepseek-v4.1-flash", "qwen3.7-plus", "deepseek-v4-flash", "mimo-v2.6-pro"]:
            try:
                body = json.dumps({
                    "model": model,
                    "temperature": 0.65,
                    "max_tokens": 2600,
                    "messages": [
                        {"role": "system", "content": "You are a master SVG editorial whiteboard illustrator. Output ONLY raw inner SVG shape tags with no <svg> wrapper and no markdown."},
                        {"role": "user", "content": prompt},
                    ],
                }).encode("utf-8")
                req = urllib.request.Request(f"{relay_base}/chat/completions", data=body, headers={"Authorization": f"Bearer {relay_key}", "Content-Type": "application/json"})
                with urllib.request.urlopen(req, timeout=timeout) as r:
                    res = json.loads(r.read().decode("utf-8"))
                svg_clean = sanitize_svg_inner(res["choices"][0]["message"]["content"])
                if svg_clean:
                    print(f"[v9.1/thumb] Rich custom SVG artwork authored via Relay:{model} ({len(svg_clean)} chars)", file=sys.stderr, flush=True)
                    return svg_clean
            except Exception as exc:
                print(f"[v9.1/thumb] SVG Relay:{model} skipped ({str(exc)[:80]})", file=sys.stderr, flush=True)

    if gemini_key:
        for gm in ["gemini-2.5-flash", "gemini-2.0-flash"]:
            try:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{gm}:generateContent?key={gemini_key}"
                body = json.dumps({"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"temperature": 0.65}}).encode("utf-8")
                req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
                with urllib.request.urlopen(req, timeout=timeout) as r:
                    res = json.loads(r.read().decode("utf-8"))
                svg_clean = sanitize_svg_inner(res["candidates"][0]["content"]["parts"][0]["text"])
                if svg_clean:
                    print(f"[v9.1/thumb] Rich custom SVG artwork authored via Gemini:{gm}", file=sys.stderr, flush=True)
                    return svg_clean
            except Exception as exc:
                print(f"[v9.1/thumb] SVG Gemini:{gm} skipped ({str(exc)[:80]})", file=sys.stderr, flush=True)
    return ""


def generate_on_topic_thumbnail_art(
    topic: str,
    angle: str,
    visual_brief: str,
    accent: str,
    accent2: str,
    pub_v9_dir: str,
    episode_id: str,
    seed: int = 42,
    offline_only: bool = False,
) -> dict:
    """Build 100% ON-TOPIC high-CTR whiteboard thumbnail artwork (NEVER random irrelevant stock photos!).
    Returns {"hero_art_src": "v9/thumb_art_....jpg" | None, "hero_svg_elements": "<path...>" | ""}."""
    os.makedirs(pub_v9_dir, exist_ok=True)
    art_fname = f"thumb_art_{episode_id}.jpg"
    art_path = os.path.join(pub_v9_dir, art_fname)

    if offline_only:
        return {"hero_art_src": None, "hero_svg_elements": ""}

    scene_desc = visual_brief.strip() if visual_brief and len(visual_brief.strip()) > 8 else f"{topic} ({angle})"
    art_prompt = (
        f"Bold hand-drawn editorial whiteboard marker illustration of {scene_desc}, "
        f"After Skool and Kurzgesagt editorial cartoon style, crisp thick black ink outlines, "
        f"vibrant red and golden yellow marker shading on clean off-white paper background, "
        f"expressive dramatic central subject, high contrast YouTube thumbnail focal artwork, "
        f"STRICTLY NO TEXT, NO LETTERS, NO WORDS, NO NUMBERS, NO WATERMARKS"
    )

    # Tier 1: AI-generated custom whiteboard illustration (Gemini Image -> Pollinations Flux)
    if _try_gemini_image(art_prompt, art_path) or _try_pollinations_flux(art_prompt, art_path, seed=seed):
        # Convert cleanly to high-quality RGB JPEG so Remotion loads it fast & reliably
        try:
            with Image.open(art_path) as im:
                im.convert("RGB").save(art_path, format="JPEG", quality=92)
            return {"hero_art_src": f"v9/{art_fname}", "hero_svg_elements": ""}
        except Exception:
            pass

    # Tier 2: Bespoke Rich Multi-Color AI SVG Illustration (100% on-topic, zero random photos!)
    svg_markup = _call_llm_svg(topic, angle, accent, accent2)
    return {"hero_art_src": None, "hero_svg_elements": svg_markup}
