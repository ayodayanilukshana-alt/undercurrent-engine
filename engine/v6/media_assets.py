#!/usr/bin/env python3
"""UNDERCURRENT V6 — All-in-one Media, Textures, GeoJSON Map, SFX, and -14 LUFS Audio Master."""
from __future__ import annotations
import glob, hashlib, json, math, os, re, subprocess, tempfile, time, urllib.parse, urllib.request, wave
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps

SR = 48000
UA = "UndercurrentStudio/6.0 (https://github.com/ayodayanilukshana-alt/undercurrent-engine; documentary-automation)"

FONT_URLS = {
    "Oswald-Bold.ttf": "https://github.com/google/fonts/raw/main/ofl/oswald/static/Oswald-Bold.ttf",
    "LibreBaskerville-Regular.ttf": "https://github.com/google/fonts/raw/main/ofl/librebaskerville/LibreBaskerville-Regular.ttf",
    "LibreBaskerville-Bold.ttf": "https://github.com/google/fonts/raw/main/ofl/librebaskerville/LibreBaskerville-Bold.ttf",
    "CourierPrime-Regular.ttf": "https://github.com/google/fonts/raw/main/ofl/courierprime/CourierPrime-Regular.ttf",
    "CourierPrime-Bold.ttf": "https://github.com/google/fonts/raw/main/ofl/courierprime/CourierPrime-Bold.ttf",
    "NotoSansSinhala-Bold.ttf": "https://github.com/google/fonts/raw/main/ofl/notosanssinhala/NotoSansSinhala%5Bwdth%2Cwght%5D.ttf",
}

AVAILABLE_MAP_YEARS = [1700, 1783, 1800, 1815, 1880, 1900, 1914, 1920, 1930, 1938, 1945, 1960, 1994, 2000, 2010]
MAP_BASE_URL = "https://raw.githubusercontent.com/aourednik/historical-basemaps/master/geojson/world_{year}.geojson"

GLOBAL_OFFLINE_GEOJSON = {
    "type": "FeatureCollection",
    "features": [
        {"type": "Feature", "properties": {"NAME": "France"}, "geometry": {"type": "Polygon", "coordinates": [[[-4.8, 48.4], [-1.8, 49.7], [2.5, 51.1], [8.2, 49.0], [7.5, 43.8], [3.2, 42.4], [-1.8, 43.4], [-4.8, 48.4]]]}},
        {"type": "Feature", "properties": {"NAME": "Germany"}, "geometry": {"type": "Polygon", "coordinates": [[[6.0, 51.8], [8.6, 54.9], [14.1, 53.9], [14.9, 51.0], [13.8, 48.5], [7.6, 47.6], [6.0, 51.8]]]}},
        {"type": "Feature", "properties": {"NAME": "Austria"}, "geometry": {"type": "Polygon", "coordinates": [[[9.6, 47.5], [13.8, 48.6], [17.0, 48.8], [17.1, 47.6], [13.7, 46.5], [9.6, 47.5]]]}},
        {"type": "Feature", "properties": {"NAME": "United Kingdom"}, "geometry": {"type": "Polygon", "coordinates": [[[-5.5, 50.1], [-5.2, 54.0], [-4.8, 58.6], [-1.8, 57.7], [1.7, 52.5], [1.4, 51.1], [-5.5, 50.1]]]}},
        {"type": "Feature", "properties": {"NAME": "United States"}, "geometry": {"type": "Polygon", "coordinates": [[[-124.5, 48.5], [-95.0, 49.0], [-67.0, 45.0], [-75.5, 35.0], [-81.0, 25.5], [-97.5, 26.0], [-117.0, 32.5], [-124.5, 48.5]]]}},
        {"type": "Feature", "properties": {"NAME": "Japan"}, "geometry": {"type": "Polygon", "coordinates": [[[130.0, 31.5], [131.0, 34.0], [136.5, 34.8], [140.8, 35.7], [141.5, 41.2], [145.0, 43.5], [141.5, 45.0], [139.5, 38.0], [135.0, 35.5], [130.0, 31.5]]]}},
        {"type": "Feature", "properties": {"NAME": "Egypt"}, "geometry": {"type": "Polygon", "coordinates": [[[25.0, 31.5], [34.5, 31.2], [35.5, 22.0], [25.0, 22.0], [25.0, 31.5]]]}},
        {"type": "Feature", "properties": {"NAME": "India"}, "geometry": {"type": "Polygon", "coordinates": [[[68.5, 23.5], [74.5, 34.0], [80.0, 30.0], [88.5, 27.0], [94.0, 28.0], [88.0, 22.0], [80.2, 13.0], [77.5, 8.1], [72.8, 19.0], [68.5, 23.5]]]}},
        {"type": "Feature", "properties": {"NAME": "Sri Lanka"}, "geometry": {"type": "Polygon", "coordinates": [[[79.8, 9.8], [81.8, 7.5], [81.2, 6.0], [80.0, 6.0], [79.7, 7.5], [79.8, 9.8]]]}},
        {"type": "Feature", "properties": {"NAME": "Italy"}, "geometry": {"type": "Polygon", "coordinates": [[[6.7, 45.8], [13.7, 46.5], [18.5, 40.1], [15.8, 38.0], [12.5, 41.9], [6.7, 45.8]]]}},
    ],
}


def _hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def ensure_fonts(pub_v6_dir: str) -> None:
    fdir = os.path.join(pub_v6_dir, "fonts")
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
                with open(dest, "wb") as f:
                    f.write(data)
        except Exception as exc:
            print(f"[v6/fonts] WARN {fname}: {str(exc)[:80]}", flush=True)


def generate_textures(pub_v6_dir: str, dna: dict, seed: int = 11) -> None:
    os.makedirs(pub_v6_dir, exist_ok=True)
    rng = np.random.default_rng(seed)

    def fbm(w: int, h: int, octaves: int = 5, base: int = 4) -> np.ndarray:
        out = np.zeros((h, w), np.float32)
        amp, tot = 1.0, 0.0
        for o in range(octaves):
            n = base * (2 ** o)
            g = rng.random((n + 1, int(n * w / h) + 2)).astype(np.float32)
            out += amp * np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255.0
            tot += amp
            amp *= 0.55
        out /= tot
        return (out - out.min()) / (out.max() - out.min() + 1e-8)

    def tint(v: np.ndarray, d: tuple[int, int, int], l: tuple[int, int, int]) -> np.ndarray:
        vv = v[..., None]
        return (np.array(d) * (1.0 - vv) + np.array(l) * vv).clip(0, 255).astype(np.uint8)

    d_rgb = _hex_to_rgb(dna["palette"]["bg"])
    l_rgb = _hex_to_rgb(dna["palette"]["bg2"])
    Image.fromarray(tint(fbm(1920, 1080) ** 1.2, d_rgb, l_rgb)).save(os.path.join(pub_v6_dir, "desk.jpg"), quality=90)
    Image.fromarray(tint(fbm(1024, 1024, base=6), (204, 192, 168), (244, 238, 224))).save(os.path.join(pub_v6_dir, "paper.jpg"), quality=90)
    for i in range(4):
        arr = rng.normal(128, 36, (540, 960)).clip(0, 255).astype(np.uint8)
        Image.fromarray(arr).resize((1920, 1080), Image.NEAREST).save(os.path.join(pub_v6_dir, f"grain{i}.png"))


# ---------------- 4-Tier Real Photo Hunter ----------------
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
            with open(raw_path, "wb") as f:
                f.write(blob)
            with Image.open(raw_path) as im:
                im.load()
                if max(im.size) < 340 or min(im.size) < 200:
                    return False
                if float(np.asarray(im.convert("L").resize((64, 64)), np.float32).std()) < 8.0:
                    return False
            seen_hashes.add(hsh)
            return True
        except Exception as exc:
            if "429" in str(exc) and attempt == 0:
                time.sleep(1.2)
                continue
            return False
    return False


def _query_variants(q: str) -> list[str]:
    q0 = re.sub(r"[^A-Za-z0-9\s\-]", " ", q).strip()
    stop = {"vintage", "historical", "photograph", "photo", "archive", "archival", "old", "image", "picture", "dramatic"}
    words = [w for w in q0.split() if len(w) > 1 and w.lower() not in stop]
    out = [q0] if q0 else []
    for k in (3, 2):
        if len(words) >= k:
            v = " ".join(words[:k])
            if v not in out:
                out.append(v)
    return out[:3]


def _search_wiki(q: str) -> list[dict]:
    params = urllib.parse.urlencode({"action": "query", "format": "json", "generator": "search", "gsrsearch": q, "gsrlimit": "6", "prop": "pageimages", "piprop": "thumbnail|original", "pithumbsize": "960"})
    data = _get_json(f"https://en.wikipedia.org/w/api.php?{params}")
    pages = ((data or {}).get("query") or {}).get("pages") or {}
    out = []
    for p in sorted(pages.values(), key=lambda x: x.get("index", 99)):
        url = (p.get("thumbnail") or {}).get("source") or (p.get("original") or {}).get("source")
        if url and not any(bad in url.lower() for bad in (".svg", "flag_of_", "coat_of_arms")):
            out.append({"url": url, "source": "wikipedia", "title": p.get("title", q)})
    return out


def _search_openverse(q: str) -> list[dict]:
    params = urllib.parse.urlencode({"q": q, "page_size": "8", "extension": "jpg"})
    data = _get_json(f"https://api.openverse.org/v1/images/?{params}")
    out = []
    for r in (data or {}).get("results") or []:
        url = r.get("url") or r.get("thumbnail")
        if url and max(int(r.get("width") or 800), int(r.get("height") or 600)) >= 400:
            out.append({"url": url, "source": "openverse", "title": str(r.get("title") or q)[:60]})
    return out


def _search_commons(q: str) -> list[dict]:
    params = urllib.parse.urlencode({"action": "query", "format": "json", "generator": "search", "gsrnamespace": "6", "gsrlimit": "8", "gsrsearch": q, "prop": "imageinfo", "iiprop": "url|size|mime", "iiurlwidth": "800"})
    data = _get_json(f"https://commons.wikimedia.org/w/api.php?{params}")
    pages = ((data or {}).get("query") or {}).get("pages") or {}
    out = []
    for p in pages.values():
        infos = p.get("imageinfo") or []
        if not infos:
            continue
        ii = infos[0]
        if ii.get("mime") in ("image/jpeg", "image/png") and max(int(ii.get("width") or 0), int(ii.get("height") or 0)) >= 450:
            url = ii.get("thumburl") or ii.get("url")
            if url:
                out.append({"url": url, "source": "commons", "title": p.get("title", q)})
    return out


def _search_pexels(q: str) -> list[dict]:
    key = os.environ.get("PEXELS_API_KEY", "").strip()
    if not key:
        return []
    params = urllib.parse.urlencode({"query": q, "per_page": "6", "orientation": "landscape"})
    data = _get_json(f"https://api.pexels.com/v1/search?{params}", headers={"Authorization": key})
    out = []
    for ph in (data or {}).get("photos") or []:
        url = (ph.get("src") or {}).get("large2x") or (ph.get("src") or {}).get("large")
        if url:
            out.append({"url": url, "source": "pexels", "title": ph.get("alt") or q})
    return out


def hunt_photos(queries: list[dict], pub_v6_dir: str, dna: dict, offline_only: bool = False) -> dict[str, dict]:
    raw_dir = os.path.join(pub_v6_dir, "_raw")
    os.makedirs(raw_dir, exist_ok=True)
    seen_urls: set[str] = set()
    seen_hashes: set[str] = set()
    result: dict[str, dict] = {}
    hits = 0
    eng = dna["engine"]

    for idx, qi in enumerate(queries):
        slot = str(qi.get("slot") or f"p{idx + 1}")
        q_raw = str(qi.get("query") or "")
        caption = str(qi.get("caption") or q_raw[:34].upper())
        raw_p = os.path.join(raw_dir, f"{slot}.jpg")
        out_p = os.path.join(pub_v6_dir, f"{slot}.jpg")
        chosen = None

        if not offline_only:
            for vq in _query_variants(q_raw):
                if chosen:
                    break
                cands = _search_wiki(vq) + _search_openverse(vq) + _search_pexels(vq)
                if not cands:
                    cands = _search_commons(vq)
                for c in cands:
                    if c["url"] in seen_urls:
                        continue
                    time.sleep(0.22)
                    if _dl_image(c["url"], raw_p, seen_hashes):
                        seen_urls.add(c["url"])
                        chosen = c
                        hits += 1
                        break
                if not chosen:
                    for c in _search_commons(vq):
                        if c["url"] in seen_urls:
                            continue
                        time.sleep(0.28)
                        if _dl_image(c["url"], raw_p, seen_hashes):
                            seen_urls.add(c["url"])
                            chosen = c
                            hits += 1
                            break

        if chosen is None:
            im = Image.new("RGB", (1200, 900), _hex_to_rgb(dna["palette"]["surface"]))
            dr = ImageDraw.Draw(im)
            dr.rectangle([(60, 60), (1140, 840)], outline=_hex_to_rgb(dna["palette"]["accent"]), width=5)
            dr.text((100, 420), f"ARCHIVE: {caption[:42]}", fill=(230, 224, 212))
            im.save(raw_p, quality=90)
            chosen = {"source": "fallback_plate", "url": ""}

        # Grade per Engine so every channel's photos feel cohesive!
        im = ImageOps.exif_transpose(Image.open(raw_p))
        if im.mode not in ("RGB", "L"):
            im = im.convert("RGB")
        sc = 1320 / max(im.size)
        im = im.resize((max(64, round(im.width * sc)), max(64, round(im.height * sc))), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=1.5, percent=60, threshold=2))
        if eng in ("DOSSIER_DESK", "STAGE_3D"):
            g = ImageOps.autocontrast(im.convert("L"), cutoff=1)
            v = np.asarray(g, np.float32)[..., None] / 255.0
            dark, light = (np.array((14, 15, 19)), np.array((236, 234, 228))) if eng == "STAGE_3D" else (np.array((24, 19, 14)), np.array((240, 230, 210)))
            out_im = Image.fromarray((dark * (1.0 - v) + light * v).clip(0, 255).astype(np.uint8))
        elif eng == "CINE_CUT":
            rgb = ImageEnhance.Contrast(ImageEnhance.Color(ImageOps.autocontrast(im.convert("RGB"), cutoff=1)).enhance(0.55)).enhance(1.18)
            out_im = rgb
        else:
            out_im = ImageEnhance.Color(ImageOps.autocontrast(im.convert("RGB"), cutoff=1)).enhance(0.84)
        out_im.save(out_p, quality=91)
        result[slot] = {"src": f"v6/{slot}.jpg", "aspect": round(out_im.width / out_im.height, 4), "caption": caption, "source": chosen["source"]}

    print(f"[v6/hunter] {hits}/{len(queries)} real photos fetched for {dna['slug']} ({eng})", flush=True)
    return result


# ---------------- GeoJSON Map Projector ----------------
def project_map(out_json: str, lon0: float, lon1: float, lat_top: float, year: int = 1980, cache_dir: str = ".cache/basemaps", offline_only: bool = False) -> dict:
    era = AVAILABLE_MAP_YEARS[0]
    for y in AVAILABLE_MAP_YEARS:
        if y <= year:
            era = y
    g = GLOBAL_OFFLINE_GEOJSON
    if not offline_only:
        os.makedirs(cache_dir, exist_ok=True)
        dest = os.path.join(cache_dir, f"world_{era}.geojson")
        if not (os.path.exists(dest) and os.path.getsize(dest) > 10000):
            try:
                req = urllib.request.Request(MAP_BASE_URL.format(year=era), headers={"User-Agent": UA})
                with urllib.request.urlopen(req, timeout=40) as r:
                    blob = r.read()
                if len(blob) > 10000:
                    open(dest, "wb").write(blob)
            except Exception:
                pass
        if os.path.exists(dest) and os.path.getsize(dest) > 10000:
            g = json.loads(open(dest, "r", encoding="utf-8").read())

    W, H = 3840, 2160
    span = max(8.0, lon1 - lon0)
    latc = max(-58.0, min(64.0, lat_top - span * 0.25))
    c = max(0.25, math.cos(math.radians(latc)))
    k = W / (span * c)
    lat_bot = lat_top - H / k

    def pt(lon: float, lat: float) -> tuple[float, float]:
        return (round((lon - lon0) * c * k, 1), round((lat_top - lat) * k, 1))

    shapes: dict[str, list[str]] = {}
    for feat in g.get("features", []):
        props = feat.get("properties") or {}
        name = str(props.get("NAME") or props.get("name") or "").strip()
        if not name or name.lower() == "unnamed":
            continue
        geom = feat.get("geometry") or {}
        rings = geom.get("coordinates", []) if geom.get("type") == "Polygon" else ([r for poly in geom.get("coordinates", []) for r in poly] if geom.get("type") == "MultiPolygon" else [])
        for ring in rings:
            if len(ring) < 4:
                continue
            xs, ys = [p[0] for p in ring], [p[1] for p in ring]
            if max(xs) < lon0 - 6 or min(xs) > lon1 + 6 or max(ys) < lat_bot - 6 or min(ys) > lat_top + 6:
                continue
            step = max(1, len(ring) // 140)
            pts = ring[::step]
            if pts[-1] != ring[-1]:
                pts.append(ring[-1])
            shapes.setdefault(name, []).append("M" + "L".join(f"{pt(p[0], p[1])[0]},{pt(p[0], p[1])[1]}" for p in pts) + "Z")

    payload = {"w": W, "h": H, "era_year": era, "proj": {"lon0": lon0, "latTop": lat_top, "c": round(c, 6), "k": round(k, 4)}, "shapes": {n: " ".join(v) for n, v in shapes.items()}}
    os.makedirs(os.path.dirname(out_json) or ".", exist_ok=True)
    open(out_json, "w", encoding="utf-8").write(json.dumps(payload))
    return payload


# ---------------- SFX + 6 Soundscape Beds + -14 LUFS Audio Master ----------------
def generate_sfx_pack(out_dir: str) -> None:
    os.makedirs(out_dir, exist_ok=True)
    rng = np.random.default_rng(31)

    def t(d: float) -> np.ndarray:
        return np.arange(int(SR * d)) / SR

    def bp(x: np.ndarray, lo: float, hi: float) -> np.ndarray:
        X = np.fft.rfft(x)
        f = np.fft.rfftfreq(len(x), 1.0 / SR)
        X[(f < lo) | (f > hi)] = 0
        return np.fft.irfft(X, len(x))

    def save(name: str, x: np.ndarray) -> None:
        x = x / (np.max(np.abs(x)) + 1e-9) * 0.708
        n = min(int(0.004 * SR), len(x) // 4)
        if n > 0:
            x[:n] *= np.linspace(0, 1, n)
            x[-n:] *= np.linspace(1, 0, n)
        with wave.open(os.path.join(out_dir, f"{name}.wav"), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes((x * 32767).astype(np.int16).tobytes())

    # Crisp Fast-Cut SFX
    x = t(0.28)
    n = rng.standard_normal(len(x))
    save("whip", np.concatenate([bp(seg, 280 + 520 * i, 1500 + 1600 * i) for i, seg in enumerate(np.array_split(n, 5))]) * np.sin(np.pi * x / 0.28) ** 3)
    x = t(1.5)
    ph = 2 * np.pi * np.cumsum(40 + 75 * np.exp(-x * 16)) / SR
    save("boom", np.sin(ph) * np.exp(-x * 2.5) + 0.65 * bp(rng.standard_normal(len(x)), 40, 850) * np.exp(-x * 3.2))
    x = t(0.24)
    save("pop", np.sin(2 * np.pi * (170 + 280 * np.exp(-x * 26)) * x) * np.exp(-x * 19))
    x = t(0.38)
    ph = 2 * np.pi * np.cumsum(70 + 160 * np.exp(-x * 40)) / SR
    save("stamp", np.sin(ph) * np.exp(-x * 14) + 0.65 * bp(rng.standard_normal(len(x)), 300, 3000) * np.exp(-x * 60))
    x = t(0.36)
    save("paper", bp(rng.standard_normal(len(x)), 1200, 8600) * np.sin(np.pi * x / 0.36) ** 2)
    x = t(0.42)
    save("pen", bp(rng.standard_normal(len(x)), 2400, 8000) * np.sin(np.pi * x / 0.42) ** 0.6)
    x = t(0.14)
    c1 = bp(rng.standard_normal(len(x)), 1800, 9000) * np.exp(-x * 115)
    c2 = np.roll(c1, int(0.05 * SR)) * 0.75
    c2[: int(0.05 * SR)] = 0
    save("shutter", c1 + c2)
    x = t(0.05)
    save("tick", np.sign(np.sin(2 * np.pi * 1600 * x)) * np.exp(-x * 90))
    x = t(0.45)
    save("flash", bp(rng.standard_normal(len(x)), 500, 8000) * (x / 0.45) ** 2.3)

    # 6 Distinct Audio Beds (8s seamless loops)
    x = t(4.0)
    clat = np.zeros_like(x)
    for i in range(0, len(x) - 400, int(SR / 18)):
        clat[i : i + 400] += bp(rng.standard_normal(400), 1500, 6000) * np.exp(-np.arange(400) / 60)
    save("projector", clat + 0.14 * np.sin(2 * np.pi * 55 * x))

    x = t(8.0)
    bass = 0.45 * np.sin(2 * np.pi * 55.0 * x) + 0.25 * np.sin(2 * np.pi * 82.41 * x)
    kicks = np.zeros_like(x)
    for b in range(16):
        idx = int(b * 0.5 * SR)
        seg = np.arange(min(5500, len(x) - idx)) / SR
        if b % 2 == 0:
            kicks[idx : idx + len(seg)] += 0.44 * np.sin(2 * np.pi * np.cumsum(46 + 75 * np.exp(-seg * 26)) / SR) * np.exp(-seg * 12)
        else:
            kicks[idx : idx + len(seg)] += 0.16 * bp(rng.standard_normal(len(seg)), 2400, 7200) * np.exp(-seg * 55)
    save("magnates_pulse", bp(bass, 38, 420) + kicks)

    x = t(8.0)
    groove = 0.36 * np.sin(2 * np.pi * 65.41 * x) * (0.7 + 0.3 * np.sin(2 * np.pi * 1.0 * x)) + 0.20 * np.sin(2 * np.pi * 196.0 * x)
    hats = np.zeros_like(x)
    for b in range(32):
        idx = int(b * 0.25 * SR)
        seg = np.arange(min(1800, len(x) - idx)) / SR
        hats[idx : idx + len(seg)] += (0.24 if b % 4 == 0 else 0.10) * bp(rng.standard_normal(len(seg)), 4000, 10000) * np.exp(-seg * 70)
    save("wealth_beat", bp(groove, 45, 900) + hats)

    x = t(8.0)
    nd = 0.44 * np.sin(2 * np.pi * 49.0 * x) + 0.28 * np.sin(2 * np.pi * 73.42 * x) + 0.16 * np.sin(2 * np.pi * 116.54 * x) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.125 * x))
    save("noir_drone", bp(nd, 35, 500) + bp(rng.standard_normal(len(x)), 100, 700) * 0.09)

    x = t(8.0)
    pad = 0.32 * np.sin(2 * np.pi * 73.42 * x) + 0.22 * np.sin(2 * np.pi * 110.0 * x)
    ticks = np.zeros_like(x)
    for b in range(32):
        idx = int(b * 0.25 * SR)
        seg = np.arange(min(1200, len(x) - idx)) / SR
        ticks[idx : idx + len(seg)] += (0.22 if b % 4 == 0 else 0.09) * np.sin(2 * np.pi * (1480 if b % 4 == 0 else 980) * seg) * np.exp(-seg * 75)
    save("tactical_pulse", bp(pad, 50, 650) + ticks)

    x = t(8.0)
    chords = np.zeros_like(x)
    for ci, freqs in enumerate([(130.81, 196.0, 246.94), (110.0, 164.81, 220.0), (146.83, 220.0, 261.63), (98.0, 146.83, 196.0)]):
        idx = int(ci * 2.0 * SR)
        seg = np.arange(min(int(2.0 * SR), len(x) - idx)) / SR
        env = np.sin(np.pi * seg / 2.0) ** 0.7 * np.exp(-seg * 0.45)
        for frq in freqs:
            chords[idx : idx + len(seg)] += 0.22 * np.sin(2 * np.pi * frq * seg) * env
    save("editorial_warm", bp(chords, 70, 1200))


def probe_duration(path: str) -> float:
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path], text=True).strip())


def trim_voice(src_wav: str, dst_wav: str, tempo: float = 1.06) -> float:
    dur = probe_duration(src_wav)
    log = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", src_wav, "-af", "silencedetect=noise=-38dB:d=0.12", "-f", "null", "-"], capture_output=True, text=True).stderr
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
    if len(ends) < len(starts):
        ends.append(dur)
    keep, cur = [], 0.0
    for s, e in zip(starts, ends):
        p = e - s
        kl = 0.04 if s < 0.04 else (0.06 if e >= dur - 0.02 else (0.09 + 0.20 * (p - 0.09) if p >= 0.18 else None))
        if kl is None or p - kl < 0.03:
            continue
        a, b = max(cur, s + kl / 2), min(dur, e - kl / 2)
        if a > cur + 0.01:
            keep.append((cur, a))
        cur = b
    if dur > cur + 0.01:
        keep.append((cur, dur))
    eq = f"highpass=f=78,equalizer=f=190:t=q:w=1.2:g=2.0,equalizer=f=3200:t=q:w=1.4:g=1.8,acompressor=threshold=-18dB:ratio=2.8:attack=10:release=140,atempo={tempo:.3f}"
    if 2 <= len(keep) <= 180:
        fc = "".join(f"[0:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.004,afade=t=out:st={max(0, b - a - 0.004):.4f}:d=0.004[a{i}];" for i, (a, b) in enumerate(keep))
        fc += "".join(f"[a{i}]" for i in range(len(keep))) + f"concat=n={len(keep)}:v=0:a=1,{eq}[o]"
        cmd = ["ffmpeg", "-nostdin", "-y", "-v", "error", "-i", src_wav, "-filter_complex", fc, "-map", "[o]", "-ar", str(SR), "-ac", "1", dst_wav]
    else:
        cmd = ["ffmpeg", "-nostdin", "-y", "-v", "error", "-i", src_wav, "-af", eq, "-ar", str(SR), "-ac", "1", dst_wav]
    subprocess.run(cmd, check=True, timeout=90)
    return probe_duration(dst_wav)


def master_audio(sfx_cues: list[dict], bed_name: str, voice_wav: str, sfx_dir: str, out_wav: str) -> float:
    vo_dur = probe_duration(voice_wav)
    total_dur = round(vo_dur + 1.1, 3)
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
    duck = np.where(v_env > 0.014, 0.36, 1.0).astype(np.float32)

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

    put(bed_name, 0.0, -21.0 if bed_name == "projector" else -17.5, loop=True, do_duck=True)
    for c in sfx_cues:
        put(str(c["name"]), float(c["t"]), float(c.get("gain", -15.5)))

    mix = mix[: int(total_dur * SR)]
    fade = min(int(0.5 * SR), len(mix) // 4)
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


def make_contact_sheet(video_path: str, out_jpg: str, cols: int = 4, rows: int = 3) -> None:
    dur = max(1.0, probe_duration(video_path))
    n_tiles = cols * rows
    tmp = tempfile.mkdtemp(prefix="v6_qc_")
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-i", video_path, "-vf", f"fps={n_tiles / dur:.4f},scale=480:-1", os.path.join(tmp, "f%04d.png")], check=True, timeout=90)
    frames = sorted(glob.glob(os.path.join(tmp, "f*.png")))[:n_tiles]
    ims = [Image.open(p) for p in frames]
    w, h = ims[0].size
    sheet = Image.new("RGB", (cols * w, rows * h), (10, 10, 12))
    dr = ImageDraw.Draw(sheet)
    for i, im in enumerate(ims):
        x, y = (i % cols) * w, (i // cols) * h
        sheet.paste(im, (x, y))
        dr.rectangle((x + 6, y + 6, x + 98, y + 28), fill=(10, 10, 12))
        dr.text((x + 12, y + 10), f"{(i + 0.5) * dur / len(ims):06.2f}s", fill=(255, 224, 90))
    os.makedirs(os.path.dirname(out_jpg) or ".", exist_ok=True)
    sheet.save(out_jpg, quality=86)
