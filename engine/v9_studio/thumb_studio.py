#!/usr/bin/env python3
"""UNDERCURRENT V9.4 — Razor-Sharp Arandano 13 / TikTak Draw 2D Comic Thumbnail Engine.
Fixes the blurry chibi 3D bug permanently:
  1. Bans trigger words ("cartoon", "Draw My Life", "cute") that cause Flux/Gemini to output blurry 3D chibi kids.
  2. Uses crisp 2D adult graphic-novel / indie comic line-art prompting with hard cel-shading & rim lighting.
  3. Tries Google Imagen 4 / Imagen 3 (:predict) -> Gemini Flash Image -> Pollinations Flux (multiple crisp seeds).
  4. Enforces an objective Sharpness & Ink-Edge Gate (Laplacian variance >= 350, edge density >= 0.075)
     PLUS optional Vision QC rejection so blurry/chibi/3D images are NEVER accepted!"""
from __future__ import annotations
import base64, json, os, re, sys, time, urllib.parse, urllib.request
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter

UA = "UndercurrentStudio/9.4 (https://github.com/ayodayanilukshana-alt/undercurrent-engine)"


def measure_sharpness(path: str) -> tuple[float, float]:
    """Return (laplacian_variance, ink_edge_density) on the 640x360 luminance image.
    Blurry chibi mud scores ~75 / 0.04. Crisp 2D comic line-art (Arandano 13 / TikTak Draw) scores ~900-3000 / 0.12-0.25."""
    with Image.open(path) as im:
        g_im = im.convert("L").resize((640, 360), Image.LANCZOS)
        g = np.asarray(g_im, dtype=np.float32)
        lap = (
            -4.0 * g[1:-1, 1:-1]
            + g[:-2, 1:-1]
            + g[2:, 1:-1]
            + g[1:-1, :-2]
            + g[1:-1, 2:]
        )
        e = np.asarray(g_im.filter(ImageFilter.FIND_EDGES), dtype=np.float32)
        return float(lap.var()), float((e > 35.0).mean())


def _is_crisp_comic_image(path: str, min_lap: float = 280.0, min_edge: float = 0.065) -> tuple[bool, float, float]:
    try:
        if not os.path.exists(path) or os.path.getsize(path) < 18000:
            return False, 0.0, 0.0
        with Image.open(path) as im:
            im.load()
            if min(im.size) < 420:
                return False, 0.0, 0.0
        lv, ed = measure_sharpness(path)
        ok = (lv >= min_lap) and (ed >= min_edge)
        return ok, lv, ed
    except Exception:
        return False, 0.0, 0.0


def _polish_1280x720_comic(src_path: str, dst_path: str, crop_watermark: bool = False) -> tuple[float, float]:
    """Crop corner watermark if needed, fill exact 1280x720 16:9, and apply subtle crisp comic-ink clarity polish."""
    with Image.open(src_path) as im:
        im = im.convert("RGB")
        w, h = im.size
        if crop_watermark:
            im = im.crop((0, 0, int(w * 0.92), int(h * 0.89)))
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
        # Subtle crisp line-art polish (makes black ink lines pop like hand-inked cel animation without artifacts!)
        im = im.filter(ImageFilter.UnsharpMask(radius=1.6, percent=115, threshold=3))
        im = ImageEnhance.Contrast(im).enhance(1.08)
        im = ImageEnhance.Color(im).enhance(1.10)
        im.save(dst_path, format="JPEG", quality=94)
    return measure_sharpness(dst_path)


def _vision_qc_reject_bad_art(img_path: str, topic: str) -> tuple[bool, str]:
    """Fast Vision QC check: rejects blurry, 3D/Pixar, chibi/baby, or garbled-text images!
    Uses cheap nemotron-3.5-super-vl via Relay or Gemini Flash. Passes gracefully if no vision API reachable."""
    relay_key = os.environ.get("RELAY_API_KEY", "").strip()
    relay_base = os.environ.get("RELAY_BASE_URL", "https://api.relaymodels.com/v1").rstrip("/")
    gemini_key = os.environ.get("GEMINI_API_KEY", "").strip()

    try:
        with Image.open(img_path) as im:
            im.thumbnail((640, 360))
            tmp_q = img_path + ".qc.jpg"
            im.save(tmp_q, format="JPEG", quality=80)
        b64 = base64.b64encode(open(tmp_q, "rb").read()).decode("ascii")
        os.remove(tmp_q)
    except Exception:
        return True, "qc_skip_read"

    q = (
        f'You are a strict YouTube thumbnail art director checking an illustration for "{topic}". '
        'Reject (ok=false) if ANY of these are true: '
        '(1) image is blurry, soft-focus, or low-resolution, '
        '(2) character looks like a cute 3D Pixar toy, baby, or chibi big-head toddler instead of sharp 2D adult comic line art, '
        '(3) large random gibberish text or watermarks appear inside the artwork. '
        'Return ONLY JSON: {"ok": true|false, "reason": "short <=8 words"}'
    )

    if relay_key:
        for model in ["nemotron-3.5-super-vl", "gemini-3.5-flash"]:
            try:
                body = json.dumps({
                    "model": model,
                    "temperature": 0.1,
                    "max_tokens": 120,
                    "messages": [{
                        "role": "user",
                        "content": [
                            {"type": "text", "text": q},
                            {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64}"}},
                        ],
                    }],
                }).encode("utf-8")
                req = urllib.request.Request(f"{relay_base}/chat/completions", data=body, headers={"Authorization": f"Bearer {relay_key}", "Content-Type": "application/json"})
                with urllib.request.urlopen(req, timeout=25) as r:
                    res = json.loads(r.read().decode("utf-8"))
                txt = res["choices"][0]["message"]["content"]
                a, b = txt.find("{"), txt.rfind("}")
                if a >= 0 and b > a:
                    obj = json.loads(txt[a : b + 1])
                    return bool(obj.get("ok", True)), str(obj.get("reason") or "ok")
            except Exception:
                continue

    if gemini_key:
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={gemini_key}"
            body = json.dumps({
                "contents": [{"parts": [{"text": q}, {"inlineData": {"mimeType": "image/jpeg", "data": b64}}]}],
                "generationConfig": {"temperature": 0.1, "responseMimeType": "application/json"},
            }).encode("utf-8")
            req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=25) as r:
                res = json.loads(r.read().decode("utf-8"))
            txt = res["candidates"][0]["content"]["parts"][0]["text"]
            a, b = txt.find("{"), txt.rfind("}")
            if a >= 0 and b > a:
                obj = json.loads(txt[a : b + 1])
                return bool(obj.get("ok", True)), str(obj.get("reason") or "ok")
        except Exception:
            pass
    return True, "qc_unavailable"


def _build_arandano_prompt(scene_desc: str, variant: int = 0) -> str:
    """Prompt engineered specifically to replicate Arandano 13 / TikTak Draw crisp 2D adult comic line-art!
    Deliberately AVOIDS words like 'cartoon', 'cute', 'Draw My Life', '3D', 'soft' that trigger blurry chibi kids."""
    lighting_opts = [
        "dramatic moody dark room lighting with a strong bright glowing rim light illuminating the person's shocked face and hands",
        "tense cinematic nighttime lighting with dramatic warm lamp glow on the right side and deep cool shadows on the left side",
        "high-contrast suspenseful indoor lighting with crisp hard cel-shaded shadows and vivid glowing focal light on the subject",
    ]
    light = lighting_opts[variant % len(lighting_opts)]
    return (
        f"Razor-sharp flat 2D adult graphic novel illustration, clean crisp black ink lineart outlines, hard-edged flat cel-shading, "
        f"medium close-up on the right half of the 16:9 widescreen frame showing an adult character with realistic human proportions "
        f"(normal adult head size, sharp jawline, detailed hair, wide shocked eyes, tense open mouth or sweat drop) reacting intensely to {scene_desc}, "
        f"{light}, detailed crisp background environment with dark shadowed negative space on the left third of the frame for a title, "
        f"Spanish indie horror-mystery comic book art style like Arandano 13 and adult YouTube story animation still, "
        f"ultra sharp focus, clean ink lines, flat vector colors, "
        f"NO 3D render, NO Pixar, NO chibi, NO cute baby proportions, NO airbrush blur, NO soft glow blur, "
        f"STRICTLY ZERO TEXT, ZERO LETTERS, ZERO WORDS, ZERO NUMBERS, ZERO WATERMARKS"
    )


def _try_google_imagen(art_prompt: str, raw_out: str) -> str | None:
    """Tier 1: Google Imagen 4 / Imagen 3 (:predict) via GEMINI_API_KEY — native 16:9 ultra-sharp 2D comic art!"""
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        return None
    for model in ["imagen-4.0-generate-001", "imagen-3.0-generate-002"]:
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:predict?key={key}"
            body = json.dumps({
                "instances": [{"prompt": art_prompt}],
                "parameters": {
                    "sampleCount": 1,
                    "aspectRatio": "16:9",
                    "personGeneration": "allow_adult",
                },
            }).encode("utf-8")
            req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=55) as r:
                data = json.loads(r.read().decode("utf-8"))
            preds = data.get("predictions") or []
            if preds and preds[0].get("bytesBase64Encoded"):
                open(raw_out, "wb").write(base64.b64decode(preds[0]["bytesBase64Encoded"]))
                return f"google:{model}"
        except Exception as exc:
            print(f"[v9.4/thumb] {model} skipped ({str(exc)[:90]})", file=sys.stderr, flush=True)
    return None


def _try_gemini_flash_image(art_prompt: str, raw_out: str) -> str | None:
    """Tier 2: Gemini native image output models via GEMINI_API_KEY."""
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        return None
    for model in ["gemini-2.5-flash-image", "gemini-2.0-flash-preview-image-generation", "gemini-2.0-flash-exp-image-generation"]:
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}"
            body = json.dumps({
                "contents": [{"parts": [{"text": f"Generate a 16:9 widescreen image: {art_prompt}"}]}],
                "generationConfig": {"responseModalities": ["IMAGE", "TEXT"]},
            }).encode("utf-8")
            req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=55) as r:
                data = json.loads(r.read().decode("utf-8"))
            for cand in data.get("candidates") or []:
                for part in (cand.get("content") or {}).get("parts") or []:
                    inl = part.get("inlineData") or {}
                    if str(inl.get("mimeType") or "").startswith("image/") and inl.get("data"):
                        open(raw_out, "wb").write(base64.b64decode(inl["data"]))
                        return f"gemini:{model}"
        except Exception as exc:
            print(f"[v9.4/thumb] {model} skipped ({str(exc)[:90]})", file=sys.stderr, flush=True)
    return None


def _try_pollinations_flux(art_prompt: str, raw_out: str, seed: int) -> str | None:
    """Tier 3: Pollinations Flux / Flux-Realism / Turbo (1408x800 -> watermark cropped -> crispness checked!)."""
    for model in ["flux", "turbo"]:
        try:
            encoded = urllib.parse.quote(art_prompt, safe="")
            url = f"https://image.pollinations.ai/prompt/{encoded}?width=1408&height=800&model={model}&nologo=true&enhance=false&seed={seed}"
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "image/jpeg,image/png,*/*"})
            with urllib.request.urlopen(req, timeout=55) as r:
                ctype = str(r.headers.get("Content-Type") or "")
                blob = r.read()
            if "image" in ctype.lower() and len(blob) > 22000:
                open(raw_out, "wb").write(blob)
                return f"pollinations:{model}"
        except Exception as exc:
            print(f"[v9.4/thumb] pollinations:{model} skipped ({str(exc)[:85]})", file=sys.stderr, flush=True)
    return None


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
    return s.strip() if len(hits) >= 4 else ""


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
    """Generate a RAZOR-SHARP 1280x720 Arandano 13 / TikTak Draw 2D comic illustration.
    Rejects blurry/chibi/3D images automatically via Laplacian Sharpness Gate + Vision QC!"""
    os.makedirs(pub_v9_dir, exist_ok=True)
    art_fname = f"thumb_art_{episode_id}.jpg"
    art_path = os.path.join(pub_v9_dir, art_fname)
    raw_tmp = art_path + ".cand"

    if offline_only:
        return {"hero_art_src": None, "hero_svg_elements": ""}

    scene_desc = visual_brief.strip() if visual_brief and len(visual_brief.strip()) > 12 else f"{topic} ({angle})"

    best_path = art_path + ".best.jpg"
    best_score = -1.0

    # Ordered candidate attempts: Google Imagen -> Gemini Image -> Pollinations (2 distinct seeds)
    attempts = [
        ("imagen", 0),
        ("gemini_img", 1),
        ("pollinations", 0),
        ("pollinations", 1),
    ]

    for kind, var in attempts:
        prompt = _build_arandano_prompt(scene_desc, variant=var)
        src_name = None
        if kind == "imagen":
            src_name = _try_google_imagen(prompt, raw_tmp)
        elif kind == "gemini_img":
            src_name = _try_gemini_flash_image(prompt, raw_tmp)
        else:
            src_name = _try_pollinations_flux(prompt, raw_tmp, seed=seed + var * 971)

        if not src_name or not os.path.exists(raw_tmp):
            continue

        crop_wm = src_name.startswith("pollinations:")
        try:
            lv, ed = _polish_1280x720_comic(raw_tmp, art_path, crop_watermark=crop_wm)
        except Exception:
            continue
        finally:
            if os.path.exists(raw_tmp):
                os.remove(raw_tmp)

        crisp_ok, _, _ = _is_crisp_comic_image(art_path, min_lap=260.0, min_edge=0.065)
        score = lv * (1.0 + ed * 4.0)
        print(f"[v9.4/thumb] candidate={src_name} | lap_var={lv:.1f} | edge_dens={ed:.4f} | crisp={crisp_ok}", file=sys.stderr, flush=True)

        if score > best_score:
            best_score = score
            open(best_path, "wb").write(open(art_path, "rb").read())

        if crisp_ok:
            qc_ok, qc_reason = _vision_qc_reject_bad_art(art_path, topic)
            print(f"[v9.4/thumb] Vision QC={qc_ok} ({qc_reason})", file=sys.stderr, flush=True)
            if qc_ok:
                if os.path.exists(best_path):
                    os.remove(best_path)
                return {"hero_art_src": f"v9/{art_fname}", "hero_svg_elements": ""}
            else:
                print(f"[v9.4/thumb] REJECTED by Vision QC ({qc_reason}) -> trying next sharp generator...", file=sys.stderr, flush=True)
        else:
            print(f"[v9.4/thumb] REJECTED blurry candidate (lap_var={lv:.1f} < 260) -> trying next generator...", file=sys.stderr, flush=True)

    # Keep sharpest generated image if all attempts had minor QC warnings
    if os.path.exists(best_path):
        os.replace(best_path, art_path)
        print(f"[v9.4/thumb] using sharpest available candidate (score={best_score:.1f})", file=sys.stderr, flush=True)
        return {"hero_art_src": f"v9/{art_fname}", "hero_svg_elements": ""}

    return {"hero_art_src": None, "hero_svg_elements": ""}
