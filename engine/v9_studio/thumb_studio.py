#!/usr/bin/env python3
"""UNDERCURRENT V9.3 — Full-Bleed 1280x720 TikTak Draw / Arandano 13 Illustrated Thumbnail Engine.
Generates ONE cohesive edge-to-edge 16:9 dramatic 2D illustrated cartoon scene (expressive character/focal subject
on right 60%, atmospheric darker negative space on left 40% for giant yellow/white outlined title — ZERO white boxes,
ZERO empty middle, ZERO watermarks!)."""
from __future__ import annotations
import base64, json, os, re, sys, urllib.parse, urllib.request
import numpy as np
from PIL import Image

UA = "UndercurrentStudio/9.3 (https://github.com/ayodayanilukshana-alt/undercurrent-engine)"


def sanitize_svg_inner(raw_svg: str) -> str:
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
    if len(hits) < 4:
        return ""
    return s.strip()


def _validate_image(path: str) -> bool:
    try:
        if not os.path.exists(path) or os.path.getsize(path) < 15000:
            return False
        with Image.open(path) as im:
            im.load()
            if min(im.size) < 400:
                return False
            arr = np.asarray(im.convert("L").resize((64, 64)), np.float32)
            if float(arr.std()) < 14.0:
                return False
        return True
    except Exception:
        return False


def _save_fullbleed_1280x720(src_path: str, dst_path: str, crop_watermark: bool = False) -> None:
    """Cleanly crop any corner watermark and center-fill exact 1280x720 16:9 edge-to-edge."""
    with Image.open(src_path) as im:
        im = im.convert("RGB")
        w, h = im.size
        if crop_watermark:
            # Remove bottom 11% & right 7% so corner badges NEVER survive
            im = im.crop((0, 0, int(w * 0.93), int(h * 0.89)))
            w, h = im.size
        target_ratio = 1280.0 / 720.0
        cur_ratio = w / float(h)
        if cur_ratio > target_ratio:
            new_w = int(h * target_ratio)
            left = (w - new_w) // 2
            im = im.crop((left, 0, left + new_w, h))
        else:
            new_h = int(w / target_ratio)
            top = max(0, (h - new_h) // 3)
            im = im.crop((0, top, w, min(h, top + new_h)))
        im = im.resize((1280, 720), Image.LANCZOS)
        im.save(dst_path, format="JPEG", quality=93)


def _try_gemini_image(art_prompt: str, out_path: str) -> bool:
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
                        tmp = out_path + ".raw"
                        open(tmp, "wb").write(base64.b64decode(inl["data"]))
                        if _validate_image(tmp):
                            _save_fullbleed_1280x720(tmp, out_path, crop_watermark=False)
                            os.remove(tmp)
                            print(f"[v9.3/thumb] 16:9 full-bleed cartoon art via Gemini:{model}", file=sys.stderr, flush=True)
                            return True
        except Exception as exc:
            print(f"[v9.3/thumb] Gemini:{model} skipped ({str(exc)[:85]})", file=sys.stderr, flush=True)
    return False


def _try_pollinations_16x9(art_prompt: str, out_path: str, seed: int = 42) -> bool:
    """Request oversized 1408x800 16:9 Flux cartoon illustration, crop corner watermark, scale cleanly to 1280x720."""
    try:
        encoded = urllib.parse.quote(art_prompt, safe="")
        url = f"https://image.pollinations.ai/prompt/{encoded}?width=1408&height=800&model=flux&nologo=true&enhance=false&seed={seed}"
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "image/jpeg,image/png,*/*"})
        with urllib.request.urlopen(req, timeout=55) as r:
            ctype = str(r.headers.get("Content-Type") or "")
            blob = r.read()
        if "image" not in ctype.lower() or len(blob) < 20000:
            return False
        tmp = out_path + ".raw"
        open(tmp, "wb").write(blob)
        if _validate_image(tmp):
            _save_fullbleed_1280x720(tmp, out_path, crop_watermark=True)
            os.remove(tmp)
            print(f"[v9.3/thumb] 16:9 full-bleed TikTak-style art ok & watermark-free via Pollinations Flux", file=sys.stderr, flush=True)
            return True
    except Exception as exc:
        print(f"[v9.3/thumb] Pollinations 16:9 skipped ({str(exc)[:90]})", file=sys.stderr, flush=True)
    return False


def _call_llm_fullbleed_svg(topic: str, angle: str, accent: str, accent2: str, timeout: int = 60) -> str:
    """Fallback Tier 2: Full-bleed 1280x720 2D cartoon comic scene SVG (dark atmospheric left, expressive character/scene right)."""
    relay_key = os.environ.get("RELAY_API_KEY", "").strip()
    relay_base = os.environ.get("RELAY_BASE_URL", "https://api.relaymodels.com/v1").rstrip("/")
    gemini_key = os.environ.get("GEMINI_API_KEY", "").strip()

    prompt = f"""Draw a FULL-BLEED 1280x720 2D hand-drawn cartoon/comic scene (TikTak Draw / Arandano 13 YouTube thumbnail style) for:
TOPIC: "{topic}"
ANGLE: "{angle}"

COMPOSITION RULES:
- Return ONLY inner SVG shapes for `<svg viewBox="0 0 1280 720">` (NO <svg> tag, NO <text> tags, NO markdown!).
- FULL-BLEED dark atmospheric room/outdoor environment filling the ENTIRE 0..1280 x 0..720 canvas (NO white boxes, NO borders!).
- Keep the LEFT side (x: 0..480) darker atmospheric background so a big yellow headline can sit there cleanly.
- Draw a HUGE, EXPRESSIVE 2D cartoon character with wide shocked/curious eyes AND the dramatic story props/metaphor filling the CENTER-RIGHT (x: 480..1240, y: 60..720)!
- Thick black cartoon outlines (`stroke="#0a0c10" stroke-width="8" stroke-linejoin="round"`), vibrant cel-shaded fills (`{accent}`, `{accent2}`, `#facc15`, warm skin `#f4c59f`, dramatic spotlight cone `rgba(250,204,21,0.18)`).
- Use 16 to 28 clean shapes.
"""
    if relay_key:
        for model in ["deepseek-v4.1-flash", "qwen3.7-plus", "deepseek-v4-flash"]:
            try:
                body = json.dumps({
                    "model": model,
                    "temperature": 0.65,
                    "max_tokens": 3000,
                    "messages": [
                        {"role": "system", "content": "You are a 2D cartoon thumbnail illustrator (TikTak Draw style). Output ONLY raw inner SVG shapes for viewBox 0 0 1280 720 with ZERO <text> tags."},
                        {"role": "user", "content": prompt},
                    ],
                }).encode("utf-8")
                req = urllib.request.Request(f"{relay_base}/chat/completions", data=body, headers={"Authorization": f"Bearer {relay_key}", "Content-Type": "application/json"})
                with urllib.request.urlopen(req, timeout=timeout) as r:
                    res = json.loads(r.read().decode("utf-8"))
                clean = sanitize_svg_inner(res["choices"][0]["message"]["content"])
                if clean:
                    print(f"[v9.3/thumb] Full-bleed 1280x720 cartoon SVG via Relay:{model}", file=sys.stderr, flush=True)
                    return clean
            except Exception:
                continue

    if gemini_key:
        for gm in ["gemini-2.5-flash", "gemini-2.0-flash"]:
            try:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{gm}:generateContent?key={gemini_key}"
                body = json.dumps({"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"temperature": 0.65}}).encode("utf-8")
                req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
                with urllib.request.urlopen(req, timeout=timeout) as r:
                    res = json.loads(r.read().decode("utf-8"))
                clean = sanitize_svg_inner(res["candidates"][0]["content"]["parts"][0]["text"])
                if clean:
                    return clean
            except Exception:
                continue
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
    """Generate 100% FULL-BLEED 1280x720 TikTak Draw / Arandano 13 style 2D illustrated thumbnail scene."""
    os.makedirs(pub_v9_dir, exist_ok=True)
    art_fname = f"thumb_art_{episode_id}.jpg"
    art_path = os.path.join(pub_v9_dir, art_fname)

    if offline_only:
        return {"hero_art_src": None, "hero_svg_elements": ""}

    scene_desc = visual_brief.strip() if visual_brief and len(visual_brief.strip()) > 10 else f"{topic} ({angle})"
    art_prompt = (
        f"Full-bleed 16:9 widescreen 2D hand-drawn cartoon illustration in the exact viral YouTube thumbnail style of TikTak Draw and Draw My Life, "
        f"showing an expressive shocked or intensely curious hand-drawn cartoon person on the right side reacting to {scene_desc}, "
        f"thick crisp black ink comic outlines, vibrant cel-shaded colors, dramatic cinematic lighting and moody dark shadows on the left side of the frame, "
        f"edge-to-edge full scene filling the entire frame with NO white borders and NO frames, "
        f"STRICTLY NO TEXT, NO LETTERS, NO WORDS, NO NUMBERS, NO SIGNATURES, NO WATERMARKS"
    )

    if _try_gemini_image(art_prompt, art_path) or _try_pollinations_16x9(art_prompt, art_path, seed=seed):
        return {"hero_art_src": f"v9/{art_fname}", "hero_svg_elements": ""}

    svg_markup = _call_llm_fullbleed_svg(topic, angle, accent, accent2)
    return {"hero_art_src": None, "hero_svg_elements": svg_markup}
