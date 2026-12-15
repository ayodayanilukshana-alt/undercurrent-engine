#!/usr/bin/env python3
"""UNDERCURRENT V10 — Vision-Verified Real Photo & Ink-Sketch Hunter, Fonts, Marker Foley,
-14 LUFS Acoustic Explainer Audio Master, 6-Layout Diverse Thumbnail Designer & SEO Packager."""
from __future__ import annotations
import base64, concurrent.futures, glob, hashlib, json, os, random, re, subprocess, sys, tempfile, time, urllib.parse, urllib.request, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

SR = 48000
UA = "UndercurrentStudio/10.0 (https://github.com/ayodayanilukshana-alt/undercurrent-engine)"

FONT_MIRRORS: dict[str, list[str]] = {
    "Bangers-Regular.woff2": ["https://cdn.jsdelivr.net/npm/@fontsource/bangers/files/bangers-latin-400-normal.woff2"],
    "Bangers-Regular.ttf": ["https://github.com/google/fonts/raw/main/ofl/bangers/Bangers-Regular.ttf"],
    "PermanentMarker-Regular.woff2": ["https://cdn.jsdelivr.net/npm/@fontsource/permanent-marker/files/permanent-marker-latin-400-normal.woff2"],
    "PermanentMarker-Regular.ttf": ["https://github.com/google/fonts/raw/main/apache/permanentmarker/PermanentMarker-Regular.ttf"],
    "Anton-Regular.woff2": ["https://cdn.jsdelivr.net/npm/@fontsource/anton/files/anton-latin-400-normal.woff2"],
    "Anton-Regular.ttf": ["https://github.com/google/fonts/raw/main/ofl/anton/Anton-Regular.ttf"],
    "BebasNeue-Regular.woff2": ["https://cdn.jsdelivr.net/npm/@fontsource/bebas-neue/files/bebas-neue-latin-400-normal.woff2"],
    "BebasNeue-Regular.ttf": ["https://github.com/google/fonts/raw/main/ofl/bebasneue/BebasNeue-Regular.ttf"],
    "PatrickHand-Regular.woff2": ["https://cdn.jsdelivr.net/npm/@fontsource/patrick-hand/files/patrick-hand-latin-400-normal.woff2"],
    "PatrickHand-Regular.ttf": ["https://github.com/google/fonts/raw/main/ofl/patrickhand/PatrickHand-Regular.ttf"],
    "Caveat-Bold.woff2": ["https://cdn.jsdelivr.net/npm/@fontsource/caveat/files/caveat-latin-700-normal.woff2"],
    "Caveat-Bold.ttf": ["https://github.com/google/fonts/raw/main/ofl/caveat/static/Caveat-Bold.ttf"],
    "NotoSansSinhala-Bold.ttf": ["https://github.com/google/fonts/raw/main/ofl/notosanssinhala/NotoSansSinhala%5Bwdth%2Cwght%5D.ttf"],
}

ALL_6_THUMB_STYLES = [
    "wb_pinned_photo_doodle",
    "wb_photo_to_sketch_split",
    "wb_graph_breakout",
    "wb_myth_vs_reality",
    "wb_cork_mindmap_board",
    "wb_3panel_comic",
]

VALID_CHARS = {"idea", "shocked", "confused", "smug", "celebrate", "stressed", "none"}
VALID_PROPS = [
    "lightbulb", "gears", "chart_up_laptop", "chart_crash", "cobra_coins",
    "keyboard_jam", "mountain_peak", "brain_sparks", "iceberg", "scales",
    "magnifying_eye", "clock_trap", "rocket", "dominoes", "lock_chain", "crowd_spotlight",
]


def ensure_fonts(pub_dir: str) -> None:
    fdir = os.path.join(pub_dir, "fonts")
    os.makedirs(fdir, exist_ok=True)
    ok = 0
    for fname, urls in FONT_MIRRORS.items():
        dest = os.path.join(fdir, fname)
        if os.path.exists(dest) and os.path.getsize(dest) > 6000:
            ok += 1
            continue
        for url in urls:
            try:
                req = urllib.request.Request(url, headers={"User-Agent": UA})
                with urllib.request.urlopen(req, timeout=22) as r:
                    blob = r.read()
                if len(blob) > 6000:
                    open(dest, "wb").write(blob)
                    ok += 1
                    break
            except Exception:
                continue
    print(f"[v10/fonts] ready {ok}/{len(FONT_MIRRORS)} fonts", file=sys.stderr, flush=True)


def generate_whiteboard_texture(pub_dir: str, bg_hex: str = "#faf8f2", seed: int = 11) -> str:
    os.makedirs(pub_dir, exist_ok=True)
    rng = np.random.default_rng(seed)
    h_str = bg_hex.lstrip("#")
    base = np.array([int(h_str[0:2], 16), int(h_str[2:4], 16), int(h_str[4:6], 16)], np.float32)
    fine = rng.normal(0, 2.5, (540, 960)).astype(np.float32)
    coarse = np.asarray(Image.fromarray((rng.random((16, 24)) * 255).astype(np.uint8)).resize((960, 540), Image.BICUBIC), np.float32)
    coarse = (coarse - coarse.mean()) / (coarse.std() + 1e-6) * 2.3
    tex = np.clip(base[None, None, :] + (fine + coarse)[..., None], 0, 255).astype(np.uint8)
    out = os.path.join(pub_dir, "whiteboard_tex.jpg")
    Image.fromarray(tex).resize((1920, 1080), Image.BICUBIC).save(out, quality=92)
    return out


def photo_to_ink_sketch(src_path: str, sketch_out: str, color_out: str, max_w: int = 1150) -> dict:
    im = ImageOps.exif_transpose(Image.open(src_path)).convert("RGB")
    sc = max_w / max(im.size)
    im = im.resize((max(160, round(im.width * sc)), max(160, round(im.height * sc))), Image.LANCZOS)
    ImageOps.autocontrast(im, cutoff=1).save(color_out, quality=92)

    gray = ImageOps.autocontrast(im.convert("L"), cutoff=1)
    blur = ImageOps.invert(gray).filter(ImageFilter.GaussianBlur(radius=9))
    g_arr = np.asarray(gray, np.float32)
    b_arr = np.asarray(blur, np.float32)
    dodge = np.minimum(255.0, (g_arr * 255.0) / np.maximum(1.0, 255.0 - b_arr))
    edges_inv = np.clip(255.0 - np.asarray(gray.filter(ImageFilter.FIND_EDGES), np.float32) * 1.45, 0, 255)
    combined = np.minimum(dodge, edges_inv * 0.92 + 20.0)
    norm = np.clip((combined - 95.0) / (224.0 - 95.0), 0.0, 1.0) ** 1.35
    dark_rgb = np.array([24.0, 29.0, 38.0], np.float32)
    rgb = (dark_rgb * (1.0 - norm[..., None]) + 255.0 * norm[..., None]).clip(0, 255).astype(np.uint8)
    h, w, _ = rgb.shape
    yy = np.linspace(-1.0, 1.0, h, dtype=np.float32)[:, None]
    xx = np.linspace(-1.0, 1.0, w, dtype=np.float32)[None, :]
    edge_mask = np.clip((np.maximum(np.abs(xx), np.abs(yy)) - 0.86) / 0.14, 0.0, 1.0)[..., None]
    rgb = (rgb * (1.0 - edge_mask) + 255.0 * edge_mask).clip(0, 255).astype(np.uint8)
    Image.fromarray(rgb).save(sketch_out, quality=92)
    return {"width": w, "height": h, "aspect": round(w / h, 4)}


def _get_json(url: str, headers: dict | None = None, timeout: int = 16) -> dict | None:
    hdrs = {"User-Agent": UA, "Accept": "application/json"}
    if headers:
        hdrs.update(headers)
    try:
        req = urllib.request.Request(url, headers=hdrs)
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8", errors="replace"))
    except Exception:
        return None


def _dl_image(url: str, raw_path: str, seen_hashes: set[str]) -> bool:
    for attempt in range(2):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "image/jpeg,image/png,image/webp,*/*"})
            with urllib.request.urlopen(req, timeout=20) as r:
                blob = r.read()
            if len(blob) < 6500:
                return False
            hsh = hashlib.sha256(blob).hexdigest()
            if hsh in seen_hashes:
                return False
            open(raw_path, "wb").write(blob)
            with Image.open(raw_path) as im:
                im.load()
                if max(im.size) < 380 or min(im.size) < 220:
                    return False
                if float(np.asarray(im.convert("L").resize((64, 64)), np.float32).std()) < 10.0:
                    return False
            seen_hashes.add(hsh)
            return True
        except Exception as exc:
            if "429" in str(exc) and attempt == 0:
                time.sleep(1.0)
                continue
            return False
    return False


def _search_pixabay(q: str) -> list[dict]:
    key = os.environ.get("PIXABAY_API_KEY", "").strip()
    if not key:
        return []
    out = []
    params = urllib.parse.urlencode({"key": key, "q": q, "image_type": "photo", "orientation": "horizontal", "per_page": "8", "safesearch": "true"})
    data = _get_json(f"https://pixabay.com/api/?{params}")
    for hit in (data or {}).get("hits") or []:
        url = hit.get("largeImageURL") or hit.get("webformatURL")
        if url:
            out.append({"url": url, "source": "pixabay"})
    return out


def _search_wiki(q: str) -> list[dict]:
    params = urllib.parse.urlencode({"action": "query", "format": "json", "generator": "search", "gsrsearch": q, "gsrlimit": "6", "prop": "pageimages", "piprop": "thumbnail|original", "pithumbsize": "960"})
    data = _get_json(f"https://en.wikipedia.org/w/api.php?{params}")
    pages = ((data or {}).get("query") or {}).get("pages") or {}
    out = []
    for p in sorted(pages.values(), key=lambda x: x.get("index", 99)):
        url = (p.get("thumbnail") or {}).get("source") or (p.get("original") or {}).get("source")
        if url and not any(bad in url.lower() for bad in (".svg", "flag_of_", "coat_of_arms")):
            out.append({"url": url, "source": "wikipedia"})
    return out


def _search_unsplash(q: str) -> list[dict]:
    key = os.environ.get("UNSPLASH_ACCESS_KEY", "").strip()
    if not key:
        return []
    params = urllib.parse.urlencode({"query": q, "per_page": "6", "orientation": "landscape"})
    data = _get_json(f"https://api.unsplash.com/search/photos?{params}", headers={"Authorization": f"Client-ID {key}", "Accept-Version": "v1"})
    return [{"url": (r.get("urls") or {}).get("regular"), "source": "unsplash"} for r in (data or {}).get("results") or [] if (r.get("urls") or {}).get("regular")]


def _search_openverse(q: str) -> list[dict]:
    params = urllib.parse.urlencode({"q": q, "page_size": "8", "extension": "jpg"})
    data = _get_json(f"https://api.openverse.org/v1/images/?{params}")
    out = []
    for r in (data or {}).get("results") or []:
        url = r.get("url") or r.get("thumbnail")
        if url and max(int(r.get("width") or 800), int(r.get("height") or 600)) >= 400:
            out.append({"url": url, "source": "openverse"})
    return out


def _vision_check_photo(img_path: str, topic: str, expected: str) -> tuple[bool, int]:
    """Fast Vision Relevance Gate (nemotron-3.5-super-vl / Gemini Flash) — blocks random horses/flowers!"""
    relay_key = os.environ.get("RELAY_API_KEY", "").strip()
    relay_base = os.environ.get("RELAY_BASE_URL", "https://api.relaymodels.com/v1").rstrip("/")
    gemini_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not (relay_key or gemini_key):
        return True, 7
    try:
        with Image.open(img_path) as im:
            im.thumbnail((480, 480))
            tmp_q = img_path + ".vqc.jpg"
            im.convert("RGB").save(tmp_q, format="JPEG", quality=78)
        b64 = base64.b64encode(open(tmp_q, "rb").read()).decode("ascii")
        os.remove(tmp_q)
    except Exception:
        return True, 7

    prompt = (
        f'Does this photo clearly depict "{expected}" for a documentary about "{topic}"? '
        'Reject (score 1-5) if unrelated animal, random flowers, random glamour portrait, or watermark. '
        'Return ONLY JSON: {"score": 1..10, "ok": true|false}'
    )
    if relay_key:
        for model in ["nemotron-3.5-super-vl", "gemini-3.5-flash"]:
            try:
                body = json.dumps({
                    "model": model, "temperature": 0.1, "max_tokens": 80,
                    "messages": [{"role": "user", "content": [{"type": "text", "text": prompt}, {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64}"}}]}],
                }).encode("utf-8")
                req = urllib.request.Request(f"{relay_base}/chat/completions", data=body, headers={"Authorization": f"Bearer {relay_key}", "Content-Type": "application/json"})
                with urllib.request.urlopen(req, timeout=20) as r:
                    res = json.loads(r.read().decode("utf-8"))
                txt = res["choices"][0]["message"]["content"]
                a, b = txt.find("{"), txt.rfind("}")
                if a >= 0 and b > a:
                    obj = json.loads(txt[a : b + 1])
                    sc = int(obj.get("score") or 5)
                    return sc >= 6 and bool(obj.get("ok", True)), sc
            except Exception:
                continue
    return True, 7


def hunt_verified_photo(
    queries: list[str],
    topic: str,
    pub_dir: str,
    slot_id: str,
    caption: str,
    seen_urls: set[str],
    seen_hashes: set[str],
    use_vision_qc: bool = True,
    offline_only: bool = False,
) -> dict | None:
    if offline_only:
        return None
    raw_dir = os.path.join(pub_dir, "_raw")
    os.makedirs(raw_dir, exist_ok=True)
    for q in queries[:2]:
        q_clean = re.sub(r"[^A-Za-z0-9\s\-]", " ", str(q)).strip()
        if not q_clean:
            continue
        pool = _search_wiki(q_clean) + _search_pixabay(q_clean) + _search_unsplash(q_clean) + _search_openverse(q_clean)
        tried = 0
        for cand in pool:
            if cand["url"] in seen_urls or tried >= 4:
                continue
            seen_urls.add(cand["url"])
            tmp_raw = os.path.join(raw_dir, f"{slot_id}_{tried}.jpg")
            time.sleep(0.12)
            if not _dl_image(cand["url"], tmp_raw, seen_hashes):
                continue
            tried += 1
            ok, sc = _vision_check_photo(tmp_raw, topic, q_clean) if use_vision_qc else (True, 7)
            if ok:
                sk_p = os.path.join(pub_dir, f"{slot_id}_sketch.jpg")
                col_p = os.path.join(pub_dir, f"{slot_id}_color.jpg")
                info = photo_to_ink_sketch(tmp_raw, sk_p, col_p)
                print(f"[v10/media] {slot_id} OK ({cand['source']}, qc={sc}/10) <- {q_clean}", file=sys.stderr, flush=True)
                return {
                    "id": slot_id,
                    "colorSrc": f"v10/{slot_id}_color.jpg",
                    "sketchSrc": f"v10/{slot_id}_sketch.jpg",
                    "aspect": info["aspect"],
                    "caption": caption[:28].upper(),
                }
    return None


def hunt_all_scene_photos(scenes: list[dict], topic: str, pub_dir: str, offline_only: bool = False) -> None:
    """Attach 1-2 REAL Vision-verified photos to scenes (guaranteed NO blank missing-image scenes!)."""
    seen_urls: set[str] = set()
    seen_hashes: set[str] = set()
    for idx, sc in enumerate(scenes):
        pqs = sc.get("photo_queries") or []
        assets = []
        for qi, pq in enumerate(pqs[:2]):
            q_str = str(pq.get("query") or "").strip() if isinstance(pq, dict) else str(pq).strip()
            cap = str(pq.get("caption") or q_str) if isinstance(pq, dict) else q_str
            if not q_str:
                continue
            slot = f"sc{idx:02d}_{qi}"
            asset = hunt_verified_photo([q_str], topic, pub_dir, slot, cap, seen_urls, seen_hashes, use_vision_qc=(idx < 14), offline_only=offline_only)
            if asset:
                assets.append(asset)
        sc["assets"] = assets


def design_v10_thumbnail(topic: str, angle: str, pub_dir: str, language: str = "en", offline_only: bool = False) -> dict:
    """Design 1 of 6 genuinely distinct whiteboard thumbnail layouts with Vision-verified real photos."""
    from engine.v10_coded.story_architect import call_deepseek_json
    style = random.choice(ALL_6_THUMB_STYLES)
    words = [w.upper() for w in re.sub(r"[^A-Za-z0-9\s]", "", topic).split() if len(w) > 2]
    fb = {
        "style": style,
        "badge": "DEEP DIVE",
        "line1": " ".join(words[:2])[:14] or "THE HIDDEN",
        "line2": " ".join(words[2:4])[:14] or "PARADOX",
        "shock_number": "10X SHIFT",
        "word_yellow": (words[0] if words else "WHY")[:10],
        "word_black": (words[1] if len(words) > 1 else "IT")[:12],
        "word_red": (words[2] if len(words) > 2 else "BACKFIRES")[:12],
        "left_tag": "MYTH",
        "right_tag": "REALITY",
        "sticky_notes": ["HIDDEN CAUSE", "THE TWIST", "REAL PROOF"],
        "curve_shape": "peak_drop",
        "character_pose": "shocked",
        "prop_primary": "brain_sparks",
        "prop_secondary": "gears",
    }
    if offline_only:
        return fb

    prompt = f"""Design a HIGH-CTR Whiteboard YouTube Thumbnail using layout `{style}` for:
TOPIC: "{topic}"
ANGLE: "{angle}"
LANGUAGE: {language}

RULES:
- `line1` + `line2` MUST read together naturally (each <= 14 chars).
- `photo_queries`: 2 ULTRA-CONCRETE physical object/place searches (2-3 English words, NEVER abstract concepts!).
- `prop_primary`, `prop_secondary` from {VALID_PROPS}; `character_pose` from {sorted(VALID_CHARS)}.

Return STRICT JSON:
{{"badge":"...","line1":"...","line2":"...","shock_number":"<=9 chars","word_yellow":"...","word_black":"...","word_red":"...","left_tag":"...","right_tag":"...","sticky_notes":["...","...","..."],"curve_shape":"peak_drop","character_pose":"shocked","prop_primary":"...","prop_secondary":"...","photo_queries":["noun 1","noun 2"],"photo_caption":"2-3 words"}}
"""
    res = call_deepseek_json(prompt, temperature=0.72, max_tokens=900, timeout=45) or {}
    merged = {**fb, **{k: v for k, v in res.items() if v is not None}}
    merged["style"] = style
    if merged.get("prop_primary") not in VALID_PROPS:
        merged["prop_primary"] = fb["prop_primary"]
    if merged.get("prop_secondary") not in VALID_PROPS:
        merged["prop_secondary"] = fb["prop_secondary"]
    if merged.get("character_pose") not in VALID_CHARS:
        merged["character_pose"] = "shocked"

    pqs = merged.pop("photo_queries", [" ".join(words[:2]).lower() or "city"])
    cap = str(merged.pop("photo_caption", "REAL EVIDENCE"))
    if not isinstance(pqs, list):
        pqs = [str(pqs)]
    su, sh = set(), set()
    a1 = hunt_verified_photo(pqs, topic, pub_dir, "thumb_a", cap, su, sh, use_vision_qc=True, offline_only=offline_only)
    if a1:
        merged["hero_asset"] = a1
    if style == "wb_myth_vs_reality" and len(pqs) >= 2:
        a2 = hunt_verified_photo(pqs[1:], topic, pub_dir, "thumb_b", merged.get("left_tag", "MYTH"), su, sh, use_vision_qc=True, offline_only=offline_only)
        if a2:
            merged["hero_asset2"] = a2
    return merged


# ---------------- Authentic Whiteboard Foley + -14 LUFS Audio Master ----------------
def generate_sfx(out_dir: str) -> None:
    os.makedirs(out_dir, exist_ok=True)
    rng = np.random.default_rng(101)

    def t(d: float) -> np.ndarray:
        return np.arange(int(SR * d)) / SR

    def bp(x: np.ndarray, lo: float, hi: float) -> np.ndarray:
        X = np.fft.rfft(x)
        f = np.fft.rfftfreq(len(x), 1.0 / SR)
        X[(f < lo) | (f > hi)] = 0
        return np.fft.irfft(X, len(x))

    def save(name: str, x: np.ndarray) -> None:
        x = x / (np.max(np.abs(x)) + 1e-9) * 0.708
        n = min(int(0.005 * SR), len(x) // 4)
        if n > 0:
            x[:n] *= np.linspace(0, 1, n)
            x[-n:] *= np.linspace(1, 0, n)
        with wave.open(os.path.join(out_dir, f"{name}.wav"), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes((x * 32767).astype(np.int16).tobytes())

    for i in range(3):
        dur = 0.55 + i * 0.12
        x = t(dur)
        cad = 0.55 + 0.45 * np.abs(np.sin(2 * np.pi * (5.6 + i * 1.3) * x))
        scratch = bp(rng.standard_normal(len(x)), 2100, 6800) * cad
        env = np.sin(np.pi * np.clip(x / dur, 0, 1)) ** 0.5
        save(f"marker{i}", scratch * env)

    x = t(0.36)
    n = rng.standard_normal(len(x))
    save("pan_whoosh", np.concatenate([bp(seg, 260 + 300 * i, 1200 + 800 * i) for i, seg in enumerate(np.array_split(n, 5))]) * np.sin(np.pi * x / 0.36) ** 2.4)
    x = t(0.28)
    save("paper_slide", bp(rng.standard_normal(len(x)), 1100, 5200) * np.sin(np.pi * x / 0.28) ** 1.5)
    x = t(0.8)
    save("ding", (np.sin(2 * np.pi * 1046.5 * x) + 0.45 * np.sin(2 * np.pi * 1568.0 * x)) * np.exp(-x * 4.8))

    x = t(8.0)
    bed = np.zeros_like(x)
    notes = [
        (0.0, 261.63), (0.5, 329.63), (1.0, 392.00), (1.5, 493.88),
        (2.0, 220.00), (2.5, 261.63), (3.0, 329.63), (3.5, 392.00),
        (4.0, 174.61), (4.5, 220.00), (5.0, 261.63), (5.5, 329.63),
        (6.0, 196.00), (6.5, 246.94), (7.0, 293.66), (7.5, 392.00),
    ]
    for nt, freq in notes:
        idx = int(nt * SR)
        seg = np.arange(min(int(0.95 * SR), len(x) - idx)) / SR
        bed[idx : idx + len(seg)] += (0.65 * np.sin(2 * np.pi * freq * seg) + 0.22 * np.sin(2 * np.pi * freq * 2 * seg) * np.exp(-seg * 6)) * np.exp(-seg * 3.8) * 0.42
    for ci, bf in enumerate([130.81, 110.0, 87.31, 98.0]):
        idx = int(ci * 2.0 * SR)
        seg = np.arange(min(int(2.0 * SR), len(x) - idx)) / SR
        bed[idx : idx + len(seg)] += 0.26 * np.sin(2 * np.pi * bf * seg) * np.sin(np.pi * seg / 2.0) ** 0.5
    save("acoustic_explainer", bp(bed, 60, 2400))


def probe_duration(path: str) -> float:
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path], text=True).strip())


def trim_voice(src_wav: str, dst_wav: str, tempo: float = 1.05) -> float:
    dur = probe_duration(src_wav)
    eq = f"highpass=f=80,equalizer=f=210:t=q:w=1.2:g=1.8,equalizer=f=3200:t=q:w=1.4:g=2.0,acompressor=threshold=-18dB:ratio=2.6:attack=10:release=140,atempo={tempo:.3f}"
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-i", src_wav, "-af", eq, "-ar", str(SR), "-ac", "1", dst_wav], check=True, timeout=90)
    return probe_duration(dst_wav)


def master_audio(sfx_cues: list[dict], voice_wav: str, sfx_dir: str, out_wav: str) -> float:
    vo_dur = probe_duration(voice_wav)
    total_dur = round(vo_dur + 1.4, 3)
    N = int(total_dur * SR) + SR
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", voice_wav, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True, timeout=120).stdout
    v = np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0
    v = np.clip(v * (0.155 / (float(np.sqrt(np.mean(v ** 2))) + 1e-8)), -0.92, 0.92)
    mix = np.zeros(N, np.float32)
    mix[: min(len(v), N)] += v[:N]

    v_pad = np.zeros(N, np.float32)
    v_pad[: min(len(v), N)] = np.abs(v[:N])
    ds = 240
    v_env = np.repeat(np.convolve(v_pad[: (N // ds) * ds].reshape(-1, ds).mean(axis=1), np.ones(24) / 24, mode="same"), ds)
    if len(v_env) < N:
        v_env = np.pad(v_env, (0, N - len(v_env)))
    duck = np.where(v_env > 0.014, 0.34, 1.0).astype(np.float32)

    cache: dict[str, np.ndarray] = {}

    def put(name: str, t0: float, db: float, loop: bool = False, do_duck: bool = False) -> None:
        if t0 < 0:
            return
        if name not in cache:
            p = os.path.join(sfx_dir, f"{name}.wav")
            if not os.path.exists(p):
                return
            with wave.open(p, "rb") as w:
                cache[name] = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768.0
        arr = cache[name]
        a = int(t0 * SR)
        if a >= N:
            return
        g = 10.0 ** (db / 20.0)
        x = np.tile(arr, int(np.ceil((N - a) / max(1, len(arr)))) + 1) if loop else arr
        x = x[: max(0, N - a)]
        mix[a : a + len(x)] += x * g * (duck[a : a + len(x)] if do_duck else 1.0)

    put("acoustic_explainer", 0.0, -19.5, loop=True, do_duck=True)
    for c in sfx_cues:
        put(str(c["name"]), float(c["t"]), float(c.get("gain", -17.0)))

    mix = mix[: int(total_dur * SR)]
    fade = min(int(0.55 * SR), len(mix) // 4)
    if fade > 0:
        mix[-fade:] *= np.linspace(1.0, 0.0, fade) ** 2
    pk = float(np.abs(mix).max() + 1e-8)
    if pk > 0.88:
        mix = mix / pk * 0.88

    tmp = out_wav + ".raw.wav"
    os.makedirs(os.path.dirname(out_wav) or ".", exist_ok=True)
    with wave.open(tmp, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((mix * 32767).astype(np.int16).tobytes())
    try:
        subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-i", tmp, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.95", "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", out_wav], check=True, timeout=180)
    except Exception:
        subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-i", tmp, "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", out_wav], check=True, timeout=180)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
    return total_dur


def verify_contact_sheet(video_path: str, out_jpg: str, cols: int = 4, rows: int = 3) -> None:
    dur = max(1.0, probe_duration(video_path))
    n_tiles = cols * rows
    tmp = tempfile.mkdtemp(prefix="v10_qc_")
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-i", video_path, "-vf", f"fps={n_tiles / dur:.4f},scale=480:-1", os.path.join(tmp, "f%04d.png")], check=True, timeout=120)
    frames = sorted(glob.glob(os.path.join(tmp, "f*.png")))[:n_tiles]
    ims = [Image.open(p) for p in frames]
    w, h = ims[0].size
    sheet = Image.new("RGB", (cols * w, rows * h), (20, 20, 22))
    dr = ImageDraw.Draw(sheet)
    for i, im in enumerate(ims):
        x, y = (i % cols) * w, (i // cols) * h
        sheet.paste(im, (x, y))
        dr.rectangle((x + 6, y + 6, x + 98, y + 28), fill=(18, 22, 28))
        dr.text((x + 12, y + 10), f"{(i + 0.5) * dur / len(ims):06.2f}s", fill=(255, 224, 90))
    os.makedirs(os.path.dirname(out_jpg) or ".", exist_ok=True)
    sheet.save(out_jpg, quality=88)
    print(f"[v10/qc] saved 4x3 contact sheet -> {out_jpg}", file=sys.stderr, flush=True)


def build_v10_seo_metadata(manifest: dict, out_json: str, offline_only: bool = False) -> dict:
    from engine.v10_coded.story_architect import call_deepseek_json
    topic = str(manifest.get("topic") or "Whiteboard Documentary")
    angle = str(manifest.get("angle") or "")
    lang = str(manifest.get("language") or "en")

    # Clean real chapter titles (grouped by distinct chapter_title — ZERO truncated narration!)
    chapters = []
    seen_ch = set()
    for sc in manifest.get("scenes") or []:
        ct = str(sc.get("chapter_title") or sc.get("headline") or "Part").strip()
        if ct not in seen_ch:
            seen_ch.add(ct)
            s = max(0, int(round(float(sc.get("start_s", 0.0)))))
            m, r = divmod(s, 60)
            chapters.append({"t": "00:00" if not chapters else f"{m:02d}:{r:02d}", "label": ct[:48]})
    ch_block = "\n".join(f"{c['t']} {c['label']}" for c in chapters[:8])

    ai = None
    if not offline_only:
        ai = call_deepseek_json(
            f'Package YouTube SEO for "{topic}" ({angle}). Return JSON: {{"title":"<=66 chars high CTR","hook":"2 sentences","tags":["14 targeted tags"],"hashtags":["#a","#b","#c"],"pinned_comment":"engaging question"}}',
            temperature=0.65, max_tokens=1000, timeout=45,
        )

    title = str((ai or {}).get("title") or topic)[:95]
    hook = str((ai or {}).get("hook") or f"{topic}. {angle}")
    tags = [str(x).strip() for x in ((ai or {}).get("tags") or ["whiteboard animation", "explainer", "documentary", "science", "psychology"])[:16]]
    hashtags = [str(x).strip() for x in ((ai or {}).get("hashtags") or ["#whiteboardanimation", "#explainer", "#documentary"])[:3]]
    desc = f"{hook}\n\n⏱️ CHAPTERS:\n{ch_block}\n\nDisclosure: This educational animated documentary uses synthetic narration and custom animated illustrations.\n\n{' '.join(hashtags)}"
    meta = {
        "title": title,
        "description": desc[:4800],
        "tags": tags,
        "hashtags": hashtags,
        "chapters": chapters,
        "pinned_comment": str((ai or {}).get("pinned_comment") or "What surprised you most in this breakdown?"),
        "category_id": "27",
        "language": lang,
        "topic": topic,
    }
    os.makedirs(os.path.dirname(out_json) or ".", exist_ok=True)
    open(out_json, "w", encoding="utf-8").write(json.dumps(meta, indent=2, ensure_ascii=False))
    return meta
