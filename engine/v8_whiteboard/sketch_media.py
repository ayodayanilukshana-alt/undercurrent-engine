#!/usr/bin/env python3
"""UNDERCURRENT V8 — Pexels-First Real Photo Hunter + Authentic Ink-Sketch Converter,
Whiteboard Textures, Handwriting Fonts, Marker-Scratch Foley SFX & Acoustic Explainer Master."""
from __future__ import annotations
import glob, hashlib, json, os, re, subprocess, tempfile, time, urllib.parse, urllib.request, wave
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps

SR = 48000
UA = "UndercurrentWhiteboard/8.0 (https://github.com/ayodayanilukshana-alt/undercurrent-engine; documentary-automation)"

FONT_URLS = {
    "PatrickHand-Regular.ttf": "https://github.com/google/fonts/raw/main/ofl/patrickhand/PatrickHand-Regular.ttf",
    "Caveat-Bold.ttf": "https://github.com/google/fonts/raw/main/ofl/caveat/static/Caveat-Bold.ttf",
    "NotoSansSinhala-Bold.ttf": "https://github.com/google/fonts/raw/main/ofl/notosanssinhala/NotoSansSinhala%5Bwdth%2Cwght%5D.ttf",
}


def ensure_fonts(pub_dir: str) -> None:
    fdir = os.path.join(pub_dir, "fonts")
    os.makedirs(fdir, exist_ok=True)
    for fname, url in FONT_URLS.items():
        dest = os.path.join(fdir, fname)
        if os.path.exists(dest) and os.path.getsize(dest) > 5000:
            continue
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=25) as r:
                data = r.read()
            if len(data) > 5000:
                open(dest, "wb").write(data)
        except Exception as exc:
            print(f"[v8/fonts] WARN {fname}: {str(exc)[:80]}", flush=True)


def generate_whiteboard_texture(pub_dir: str, bg_hex: str = "#faf9f5", seed: int = 11) -> str:
    """Create a subtle, tactile, real dry-erase whiteboard / sketchbook paper surface (zero ugly gray grid!)."""
    os.makedirs(pub_dir, exist_ok=True)
    rng = np.random.default_rng(seed)
    h_str = bg_hex.lstrip("#")
    base = np.array([int(h_str[0:2], 16), int(h_str[2:4], 16), int(h_str[4:6], 16)], np.float32)

    # Very subtle multi-scale paper/board grain (+-5 RGB levels)
    fine = rng.normal(0, 2.8, (540, 960)).astype(np.float32)
    coarse = np.asarray(
        Image.fromarray(((rng.random((16, 24)) * 255).astype(np.uint8))).resize((960, 540), Image.BICUBIC),
        np.float32,
    )
    coarse = (coarse - coarse.mean()) / (coarse.std() + 1e-6) * 2.5
    tex = np.clip(base[None, None, :] + (fine + coarse)[..., None], 0, 255).astype(np.uint8)
    out = os.path.join(pub_dir, "whiteboard_tex.jpg")
    Image.fromarray(tex).resize((1920, 1080), Image.BICUBIC).save(out, quality=92)
    return out


def photo_to_ink_sketch(src_path: str, sketch_out: str, color_out: str, max_w: int = 1100) -> dict:
    """Convert any real Pexels/archival photograph into an authentic hand-drawn black-ink sketch
    on PURE WHITE (#FFFFFF) so `mix-blend-mode: multiply` draws ONLY clean ink strokes on the whiteboard!"""
    im = ImageOps.exif_transpose(Image.open(src_path)).convert("RGB")
    sc = max_w / max(im.size)
    im = im.resize((max(120, round(im.width * sc)), max(120, round(im.height * sc))), Image.LANCZOS)

    # Save crisp lightly warmed color version for optional sketch-to-photo reveal
    col_im = ImageOps.autocontrast(im, cutoff=1)
    col_im.save(color_out, quality=90)

    # Color-dodge pencil/ink sketch algorithm (pure NumPy + Pillow — zero OpenCV needed!)
    gray = ImageOps.autocontrast(im.convert("L"), cutoff=1)
    inv = ImageOps.invert(gray)
    blur = inv.filter(ImageFilter.GaussianBlur(radius=9))

    g_arr = np.asarray(gray, np.float32)
    b_arr = np.asarray(blur, np.float32)
    # Dodge blend: min(255, g * 256 / (256 - blur))
    denom = np.maximum(1.0, 255.0 - b_arr)
    dodge = np.minimum(255.0, (g_arr * 255.0) / denom)

    # Add crisp fine contour ink lines via edge filter
    edges = np.asarray(gray.filter(ImageFilter.FIND_EDGES), np.float32)
    edges_inv = np.clip(255.0 - edges * 1.45, 0, 255)
    combined = np.minimum(dodge, edges_inv * 0.92 + 20.0)

    # Push light paper pixels cleanly to PURE WHITE (255) and darken ink lines to rich charcoal (#1a1f28)
    # Levels curve: anything >= 224 becomes 255 (invisible under multiply!), darks become crisp ink
    norm = np.clip((combined - 95.0) / (224.0 - 95.0), 0.0, 1.0)
    # Gamma deepen ink strokes slightly
    ink_val = (norm ** 1.35)
    dark_rgb = np.array([26.0, 31.0, 40.0], np.float32)
    white_rgb = np.array([255.0, 255.0, 255.0], np.float32)
    rgb_sketch = (dark_rgb * (1.0 - ink_val[..., None]) + white_rgb * ink_val[..., None]).clip(0, 255).astype(np.uint8)

    # Soft vignette fade around the outer 6% edges to pure white so there is NEVER a hard rectangular box!
    h, w, _ = rgb_sketch.shape
    yy = np.linspace(-1.0, 1.0, h, dtype=np.float32)[:, None]
    xx = np.linspace(-1.0, 1.0, w, dtype=np.float32)[None, :]
    edge_mask = np.clip((np.maximum(np.abs(xx), np.abs(yy)) - 0.86) / 0.14, 0.0, 1.0)[..., None]
    rgb_sketch = (rgb_sketch * (1.0 - edge_mask) + 255.0 * edge_mask).clip(0, 255).astype(np.uint8)

    Image.fromarray(rgb_sketch).save(sketch_out, quality=92)
    return {
        "width": w,
        "height": h,
        "aspect": round(w / h, 4),
        "white_pct": round(float((rgb_sketch.mean(axis=2) > 245).mean()) * 100.0, 1),
    }


# ---------------- Pexels-First 4-Tier Real Photo Hunter ----------------
def _get_json(url: str, headers: dict | None = None, timeout: int = 18) -> dict | None:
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
            with urllib.request.urlopen(req, timeout=22) as r:
                blob = r.read()
            if len(blob) < 6500:
                return False
            hsh = hashlib.sha256(blob).hexdigest()
            if hsh in seen_hashes:
                return False
            open(raw_path, "wb").write(blob)
            with Image.open(raw_path) as im:
                im.load()
                if max(im.size) < 360 or min(im.size) < 220:
                    return False
                if float(np.asarray(im.convert("L").resize((64, 64)), np.float32).std()) < 10.0:
                    return False
            seen_hashes.add(hsh)
            return True
        except Exception as exc:
            if "429" in str(exc) and attempt == 0:
                time.sleep(1.2)
                continue
            return False
    return False


def _search_pixabay(q: str) -> list[dict]:
    key = os.environ.get("PIXABAY_API_KEY", "").strip()
    if not key:
        return []
    out = []
    for itype in ("photo", "illustration"):
        params = urllib.parse.urlencode({
            "key": key,
            "q": q,
            "image_type": itype,
            "orientation": "horizontal",
            "per_page": "8",
            "safesearch": "true",
        })
        data = _get_json(f"https://pixabay.com/api/?{params}")
        for hit in (data or {}).get("hits") or []:
            url = hit.get("largeImageURL") or hit.get("webformatURL")
            if url:
                out.append({"url": url, "source": f"pixabay:{itype}", "photographer": hit.get("user", "Pixabay")})
        if out:
            break
    return out


def _search_unsplash(q: str) -> list[dict]:
    key = os.environ.get("UNSPLASH_ACCESS_KEY", "").strip()
    if not key:
        return []
    params = urllib.parse.urlencode({"query": q, "per_page": "6", "orientation": "landscape"})
    data = _get_json(f"https://api.unsplash.com/search/photos?{params}", headers={"Authorization": f"Client-ID {key}", "Accept-Version": "v1"})
    out = []
    for res in (data or {}).get("results") or []:
        url = (res.get("urls") or {}).get("regular")
        if url:
            out.append({"url": url, "source": "unsplash", "photographer": ((res.get("user") or {}).get("name") or "Unsplash")})
    return out


def _search_pexels(q: str) -> list[dict]:
    key = os.environ.get("PEXELS_API_KEY", "").strip()
    if not key:
        return []
    params = urllib.parse.urlencode({"query": q, "per_page": "8", "orientation": "landscape"})
    data = _get_json(f"https://api.pexels.com/v1/search?{params}", headers={"Authorization": key})
    out = []
    for ph in (data or {}).get("photos") or []:
        url = (ph.get("src") or {}).get("large") or (ph.get("src") or {}).get("large2x")
        if url:
            out.append({"url": url, "source": "pexels", "photographer": ph.get("photographer", "Pexels")})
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


def _search_openverse(q: str) -> list[dict]:
    params = urllib.parse.urlencode({"q": q, "page_size": "8", "extension": "jpg"})
    data = _get_json(f"https://api.openverse.org/v1/images/?{params}")
    out = []
    for r in (data or {}).get("results") or []:
        url = r.get("url") or r.get("thumbnail")
        if url and max(int(r.get("width") or 800), int(r.get("height") or 600)) >= 400:
            out.append({"url": url, "source": "openverse"})
    return out


def hunt_sketch_assets(queries: list[dict], pub_dir: str, offline_only: bool = False) -> dict[str, dict]:
    """Fetch real Pexels-first photos and convert EVERY one into a pure-white hand-drawn ink sketch!"""
    raw_dir = os.path.join(pub_dir, "_raw")
    os.makedirs(raw_dir, exist_ok=True)
    seen_urls: set[str] = set()
    seen_hashes: set[str] = set()
    out: dict[str, dict] = {}
    active_keys = [k for k in ("PIXABAY_API_KEY", "UNSPLASH_ACCESS_KEY", "PEXELS_API_KEY") if os.environ.get(k, "").strip()]
    print(f"[v8/media] hunting {len(queries)} sketch visuals (keys={active_keys or ['none -> Wikipedia/Openverse free fallback']})", flush=True)

    for idx, qi in enumerate(queries):
        slot = str(qi.get("slot") or f"sk{idx + 1}")
        q_raw = str(qi.get("query") or "")
        caption = str(qi.get("caption") or q_raw[:32])
        raw_p = os.path.join(raw_dir, f"{slot}_raw.jpg")
        sketch_p = os.path.join(pub_dir, f"{slot}_sketch.jpg")
        color_p = os.path.join(pub_dir, f"{slot}_color.jpg")

        chosen = None
        if not offline_only and q_raw:
            q_clean = re.sub(r"[^A-Za-z0-9\s\-]", " ", q_raw).strip()
            words = q_clean.split()
            variants = [q_clean] + ([" ".join(words[:2])] if len(words) > 2 else [])
            for vq in variants:
                if chosen:
                    break
                pool = _search_pixabay(vq) + _search_unsplash(vq) + _search_pexels(vq) + _search_wiki(vq) + _search_openverse(vq)
                for c in pool:
                    if c["url"] in seen_urls:
                        continue
                    time.sleep(0.2)
                    if _dl_image(c["url"], raw_p, seen_hashes):
                        seen_urls.add(c["url"])
                        chosen = c
                        break

        if chosen is None:
            # Clean geometric architectural sketch fallback if offline
            im = Image.new("RGB", (960, 540), (245, 245, 245))
            dr = ImageDraw.Draw(im)
            for k in range(120, 840, 120):
                dr.rectangle([(k, 160), (k + 80, 440)], outline=(30, 35, 45), width=4)
            dr.line([(80, 440), (880, 440)], fill=(20, 25, 35), width=5)
            im.save(raw_p, quality=92)
            chosen = {"source": "fallback"}

        info = photo_to_ink_sketch(raw_p, sketch_p, color_p)
        out[slot] = {
            "sketchSrc": f"v8/{slot}_sketch.jpg",
            "colorSrc": f"v8/{slot}_color.jpg",
            "aspect": info["aspect"],
            "caption": caption,
            "source": chosen["source"],
        }
        print(f"[v8/media] {slot}: source={chosen['source']} white={info['white_pct']}% <- {q_raw[:42]}", flush=True)
    return out


# ---------------- Authentic Whiteboard Marker-Scratch Foley + Warm Acoustic Bed ----------------
def generate_whiteboard_sfx(out_dir: str) -> None:
    os.makedirs(out_dir, exist_ok=True)
    rng = np.random.default_rng(42)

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

    # 3 organic dry-erase felt-tip marker drawing scratches (with subtle felt squeak!)
    for i in range(3):
        dur = 0.55 + i * 0.12
        x = t(dur)
        # Felt friction noise modulated by writing cadence
        cadence = 0.55 + 0.45 * np.abs(np.sin(2 * np.pi * (5.5 + i * 1.4) * x))
        scratch = bp(rng.standard_normal(len(x)), 2100, 6800) * cadence
        # Subtle dry-erase whiteboard resonant squeak overtone (very gentle, realistic!)
        f_squeak = (2400 + i * 310) + 180 * np.sin(2 * np.pi * 4.0 * x)
        squeak = 0.08 * np.sin(2 * np.pi * np.cumsum(f_squeak) / SR) * (cadence ** 2)
        env = np.sin(np.pi * np.clip(x / dur, 0, 1)) ** 0.5
        save(f"marker{i}", (scratch + squeak) * env)

    # Marker cap pop / click
    x = t(0.11)
    save("cap_pop", np.sin(2 * np.pi * (420 + 680 * np.exp(-x * 55)) * x) * np.exp(-x * 45) + 0.35 * bp(rng.standard_normal(len(x)), 1800, 7000) * np.exp(-x * 90))

    # Highlighter soft wet swipe
    x = t(0.38)
    save("highlight", bp(rng.standard_normal(len(x)), 900, 3800) * np.sin(np.pi * x / 0.38) ** 1.2)

    # Smooth air whoosh for whiteboard camera pan
    x = t(0.42)
    n = rng.standard_normal(len(x))
    save("pan_whoosh", np.concatenate([bp(seg, 240 + 300 * i, 1100 + 800 * i) for i, seg in enumerate(np.array_split(n, 5))]) * np.sin(np.pi * x / 0.42) ** 2.4)

    # Subtle bell/chime for "aha!" insight reveal
    x = t(0.85)
    save("ding", (np.sin(2 * np.pi * 1046.5 * x) + 0.45 * np.sin(2 * np.pi * 1568.0 * x) + 0.25 * np.sin(2 * np.pi * 2093.0 * x)) * np.exp(-x * 4.5))

    # Warm, cheerful-thoughtful plucked acoustic / marimba explainer underscore (8s seamless loop!)
    x = t(8.0)
    bed = np.zeros_like(x)
    # Friendly Cmaj7 -> Am7 -> Fmaj7 -> G6 arpeggiated plucked notes (RSA Animate / AsapSCIENCE vibe)
    notes = [
        (0.0, 261.63), (0.5, 329.63), (1.0, 392.00), (1.5, 493.88),
        (2.0, 220.00), (2.5, 261.63), (3.0, 329.63), (3.5, 392.00),
        (4.0, 174.61), (4.5, 220.00), (5.0, 261.63), (5.5, 329.63),
        (6.0, 196.00), (6.5, 246.94), (7.0, 293.66), (7.5, 392.00),
    ]
    for nt, freq in notes:
        idx = int(nt * SR)
        seg = np.arange(min(int(0.95 * SR), len(x) - idx)) / SR
        pluck = (0.65 * np.sin(2 * np.pi * freq * seg) + 0.25 * np.sin(2 * np.pi * freq * 2 * seg) * np.exp(-seg * 6)) * np.exp(-seg * 3.8)
        bed[idx : idx + len(seg)] += pluck * 0.42
    # Warm soft bass root notes
    for ci, bfreq in enumerate([130.81, 110.0, 87.31, 98.0]):
        idx = int(ci * 2.0 * SR)
        seg = np.arange(min(int(2.0 * SR), len(x) - idx)) / SR
        bed[idx : idx + len(seg)] += 0.28 * np.sin(2 * np.pi * bfreq * seg) * np.sin(np.pi * seg / 2.0) ** 0.5
    save("acoustic_explainer", bp(bed, 60, 2400))


def probe_duration(path: str) -> float:
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path], text=True).strip())


def trim_voice(src_wav: str, dst_wav: str, tempo: float = 1.04) -> float:
    dur = probe_duration(src_wav)
    log = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", src_wav, "-af", "silencedetect=noise=-38dB:d=0.14", "-f", "null", "-"], capture_output=True, text=True).stderr
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
    if len(ends) < len(starts):
        ends.append(dur)
    keep, cur = [], 0.0
    for s, e in zip(starts, ends):
        p = e - s
        kl = 0.05 if s < 0.05 else (0.07 if e >= dur - 0.02 else (0.10 + 0.24 * (p - 0.10) if p >= 0.20 else None))
        if kl is None or p - kl < 0.03:
            continue
        a, b = max(cur, s + kl / 2), min(dur, e - kl / 2)
        if a > cur + 0.01:
            keep.append((cur, a))
        cur = b
    if dur > cur + 0.01:
        keep.append((cur, dur))
    eq = f"highpass=f=80,equalizer=f=210:t=q:w=1.2:g=1.8,equalizer=f=3200:t=q:w=1.4:g=2.0,acompressor=threshold=-18dB:ratio=2.6:attack=10:release=140,atempo={tempo:.3f}"
    if 2 <= len(keep) <= 180:
        fc = "".join(f"[0:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.004,afade=t=out:st={max(0, b - a - 0.004):.4f}:d=0.004[a{i}];" for i, (a, b) in enumerate(keep))
        fc += "".join(f"[a{i}]" for i in range(len(keep))) + f"concat=n={len(keep)}:v=0:a=1,{eq}[o]"
        cmd = ["ffmpeg", "-nostdin", "-y", "-v", "error", "-i", src_wav, "-filter_complex", fc, "-map", "[o]", "-ar", str(SR), "-ac", "1", dst_wav]
    else:
        cmd = ["ffmpeg", "-nostdin", "-y", "-v", "error", "-i", src_wav, "-af", eq, "-ar", str(SR), "-ac", "1", dst_wav]
    subprocess.run(cmd, check=True, timeout=90)
    return probe_duration(dst_wav)


def master_whiteboard_audio(sfx_cues: list[dict], voice_wav: str, sfx_dir: str, out_wav: str) -> float:
    vo_dur = probe_duration(voice_wav)
    total_dur = round(vo_dur + 1.4, 3)
    N = int(total_dur * SR) + SR
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", voice_wav, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True, timeout=90).stdout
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
        put(str(c["name"]), float(c["t"]), float(c.get("gain", -16.0)))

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
        subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-i", tmp, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.95", "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", out_wav], check=True, timeout=90)
    except Exception:
        subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-i", tmp, "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", out_wav], check=True, timeout=90)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
    return total_dur


def verify_contact_sheet(video_path: str, out_jpg: str, cols: int = 4, rows: int = 3) -> None:
    dur = max(1.0, probe_duration(video_path))
    n_tiles = cols * rows
    tmp = tempfile.mkdtemp(prefix="v8_qc_")
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-i", video_path, "-vf", f"fps={n_tiles / dur:.4f},scale=480:-1", os.path.join(tmp, "f%04d.png")], check=True, timeout=90)
    frames = sorted(glob.glob(os.path.join(tmp, "f*.png")))[:n_tiles]
    ims = [Image.open(p) for p in frames]
    w, h = ims[0].size
    sheet = Image.new("RGB", (cols * w, rows * h), (20, 20, 22))
    dr = ImageDraw.Draw(sheet)

    stds, diffs = [], []
    prev = None
    for i, im in enumerate(ims):
        x, y = (i % cols) * w, (i // cols) * h
        sheet.paste(im, (x, y))
        dr.rectangle((x + 6, y + 6, x + 98, y + 28), fill=(18, 22, 28))
        dr.text((x + 12, y + 10), f"{(i + 0.5) * dur / len(ims):06.2f}s", fill=(255, 224, 90))
        arr = np.asarray(im.convert("L"), np.float32)
        stds.append(float(arr.std()))
        if prev is not None:
            diffs.append(float(np.abs(arr - prev).mean()))
        prev = arr

    os.makedirs(os.path.dirname(out_jpg) or ".", exist_ok=True)
    sheet.save(out_jpg, quality=88)
    active = sum(1 for d in diffs if d >= 2.0)
    print(f"[v8/qc] contact sheet={out_jpg} | mean_std={np.mean(stds):.1f} | visual_progression={active}/{len(diffs)}", flush=True)
