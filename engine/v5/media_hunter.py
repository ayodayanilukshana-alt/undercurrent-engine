#!/usr/bin/env python3
"""4-Tier Real Archival & Editorial Photo Hunter (Wikipedia PageImages -> Openverse -> Wikimedia Commons 800/1280px -> Pexels).
Fixes the V4 Wikimedia 429/1400px-thumb issue permanently with standard cached widths, polite delays,
progressive query simplification, multi-source fallback, and world-matched color grading."""
from __future__ import annotations
import hashlib, json, os, re, time, urllib.parse, urllib.request
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps

UA = "UndercurrentStudio/5.0 (https://github.com/ayodayanilukshana-alt/undercurrent-engine; documentary-automation)"

FONT_URLS = {
    "CourierPrime-Regular.ttf": "https://github.com/google/fonts/raw/main/ofl/courierprime/CourierPrime-Regular.ttf",
    "CourierPrime-Bold.ttf": "https://github.com/google/fonts/raw/main/ofl/courierprime/CourierPrime-Bold.ttf",
    "LibreBaskerville-Regular.ttf": "https://github.com/google/fonts/raw/main/ofl/librebaskerville/LibreBaskerville-Regular.ttf",
    "LibreBaskerville-Bold.ttf": "https://github.com/google/fonts/raw/main/ofl/librebaskerville/LibreBaskerville-Bold.ttf",
    "Oswald-Bold.ttf": "https://github.com/google/fonts/raw/main/ofl/oswald/static/Oswald-Bold.ttf",
    "NotoSansSinhala-Bold.ttf": "https://github.com/google/fonts/raw/main/ofl/notosanssinhala/NotoSansSinhala%5Bwdth%2Cwght%5D.ttf",
}


def ensure_v5_fonts(pub_v5_dir: str) -> None:
    fdir = os.path.join(pub_v5_dir, "fonts")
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
            print(f"[v5/fonts] WARN {fname}: {str(exc)[:90]}", flush=True)


def _http_get_json(url: str, headers: dict | None = None, timeout: int = 20) -> dict | None:
    hdrs = {"User-Agent": UA, "Accept": "application/json"}
    if headers:
        hdrs.update(headers)
    try:
        req = urllib.request.Request(url, headers=hdrs)
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8", errors="replace"))
    except Exception as exc:
        print(f"[v5/http] skip {url[:75]}... ({str(exc)[:80]})", flush=True)
        return None


def _download_valid_image(url: str, raw_path: str, seen_hashes: set[str]) -> bool:
    for attempt in range(2):
        try:
            req = urllib.request.Request(
                url,
                headers={"User-Agent": UA, "Accept": "image/jpeg,image/png,image/webp,*/*"},
            )
            with urllib.request.urlopen(req, timeout=25) as r:
                blob = r.read()
            if len(blob) < 7000:
                return False
            hsh = hashlib.sha256(blob).hexdigest()
            if hsh in seen_hashes:
                return False
            with open(raw_path, "wb") as f:
                f.write(blob)
            with Image.open(raw_path) as im:
                im.load()
                w, h = im.size
                if max(w, h) < 360 or min(w, h) < 220:
                    return False
                # Reject flat single-color blank frames
                arr = np.asarray(im.convert("L").resize((64, 64)), np.float32)
                if float(arr.std()) < 8.0:
                    return False
            seen_hashes.add(hsh)
            return True
        except Exception as exc:
            msg = str(exc)
            if "429" in msg and attempt == 0:
                time.sleep(1.5)
                continue
            print(f"[v5/dl] fail {url[:72]}... ({msg[:80]})", flush=True)
            return False
    return False


def _clean_query(q: str) -> list[str]:
    """Generate progressive search queries from specific to broader 2-word core terms."""
    q0 = re.sub(r"[^A-Za-z0-9\s\-]", " ", q).strip()
    words = [w for w in q0.split() if len(w) > 1 and w.lower() not in ("vintage", "historical", "photograph", "photo", "archive", "archival", "old", "image", "picture")]
    variants = []
    if q0:
        variants.append(q0)
    if words:
        core3 = " ".join(words[:3])
        if core3 not in variants:
            variants.append(core3)
        core2 = " ".join(words[:2])
        if core2 not in variants:
            variants.append(core2)
    return variants[:3]


def _tier1_wikipedia_pageimages(query: str) -> list[dict]:
    """Tier 1: Search English Wikipedia articles and fetch their curated lead thumbnails (standard 800px/960px cached!)."""
    params = urllib.parse.urlencode(
        {
            "action": "query",
            "format": "json",
            "generator": "search",
            "gsrsearch": query,
            "gsrlimit": "6",
            "prop": "pageimages",
            "piprop": "thumbnail|original",
            "pithumbsize": "960",
        }
    )
    data = _http_get_json(f"https://en.wikipedia.org/w/api.php?{params}")
    if not data:
        return []
    pages = (data.get("query") or {}).get("pages") or {}
    out = []
    for p in sorted(pages.values(), key=lambda x: x.get("index", 99)):
        th = p.get("thumbnail") or {}
        orig = p.get("original") or {}
        url = th.get("source") or orig.get("source")
        if not url:
            continue
        low = url.lower()
        if low.endswith(".svg") or low.endswith(".svg.png") or "flag_of_" in low or "coat_of_arms" in low:
            continue
        out.append({"url": url, "title": p.get("title", query), "source": "wikipedia_pageimage", "license": "Wikimedia/Wikipedia"})
    return out


def _tier2_openverse(query: str) -> list[dict]:
    """Tier 2: Free Openverse API (Smithsonian, Flickr CC, Museum collections — zero key, zero Wikimedia throttling)."""
    params = urllib.parse.urlencode({"q": query, "page_size": "8", "extension": "jpg"})
    data = _http_get_json(f"https://api.openverse.org/v1/images/?{params}")
    if not data:
        return []
    out = []
    for r in data.get("results") or []:
        url = r.get("url") or r.get("thumbnail")
        if not url:
            continue
        w = int(r.get("width") or 800)
        h = int(r.get("height") or 600)
        if max(w, h) < 420:
            continue
        out.append(
            {
                "url": url,
                "title": str(r.get("title") or query)[:70],
                "source": f"openverse:{r.get('source', 'cc')}",
                "license": str(r.get("license") or "CC"),
            }
        )
    return out


def _tier3_wikimedia_commons(query: str) -> list[dict]:
    """Tier 3: Wikimedia Commons with STANDARD 800px cached thumbnail width (avoids 1400px 429 throttle!)."""
    params = urllib.parse.urlencode(
        {
            "action": "query",
            "format": "json",
            "generator": "search",
            "gsrnamespace": "6",
            "gsrlimit": "8",
            "gsrsearch": query,
            "prop": "imageinfo",
            "iiprop": "url|size|mime",
            "iiurlwidth": "800",
        }
    )
    data = _http_get_json(f"https://commons.wikimedia.org/w/api.php?{params}")
    if not data:
        return []
    pages = (data.get("query") or {}).get("pages") or {}
    out = []
    for p in pages.values():
        infos = p.get("imageinfo") or []
        if not infos:
            continue
        ii = infos[0]
        if str(ii.get("mime") or "") not in ("image/jpeg", "image/png"):
            continue
        if max(int(ii.get("width") or 0), int(ii.get("height") or 0)) < 480:
            continue
        url = ii.get("thumburl") or ii.get("url")
        if url:
            out.append({"url": url, "title": p.get("title", query), "source": "wikimedia_commons", "license": "Wikimedia Commons"})
    return out


def _tier4_pexels(query: str) -> list[dict]:
    """Tier 4: Optional free Pexels API if PEXELS_API_KEY is configured in GitHub Secrets."""
    key = os.environ.get("PEXELS_API_KEY", "").strip()
    if not key:
        return []
    params = urllib.parse.urlencode({"query": query, "per_page": "6", "orientation": "landscape"})
    data = _http_get_json(f"https://api.pexels.com/v1/search?{params}", headers={"Authorization": key})
    if not data:
        return []
    out = []
    for ph in data.get("photos") or []:
        url = (ph.get("src") or {}).get("large2x") or (ph.get("src") or {}).get("large")
        if url:
            out.append({"url": url, "title": ph.get("alt") or query, "source": "pexels", "license": "Pexels License"})
    return out


def grade_for_world(raw_path: str, out_path: str, world: str = "vintage_dossier", long_side: int = 1350) -> dict:
    """Apply cohesive Visual-World photo grading (Magnates dramatic contrast / Emerald duotone / Vintage warm sepia / Noir B&W / Tactical cool)."""
    im = Image.open(raw_path)
    im = ImageOps.exif_transpose(im)
    if im.mode not in ("RGB", "L"):
        im = im.convert("RGB")
    scale = long_side / max(im.size)
    im = im.resize((max(64, round(im.width * scale)), max(64, round(im.height * scale))), Image.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(radius=1.6, percent=65, threshold=2))

    if world in ("vintage_dossier", "noir_3d_archive"):
        gray = ImageOps.autocontrast(im.convert("L"), cutoff=1)
        v = np.asarray(gray, np.float32)[..., None] / 255.0
        if world == "noir_3d_archive":
            dark, light = np.array((14, 15, 19)), np.array((236, 233, 226))
        else:
            dark, light = np.array((24, 19, 14)), np.array((240, 230, 210))
        out = Image.fromarray((dark * (1.0 - v) + light * v).clip(0, 255).astype(np.uint8))
    elif world == "magnates_crimson":
        # High-contrast dramatic editorial color/near-mono with crisp punch
        rgb = ImageOps.autocontrast(im.convert("RGB"), cutoff=1)
        rgb = ImageEnhance.Color(rgb).enhance(0.42)
        rgb = ImageEnhance.Contrast(rgb).enhance(1.18)
        arr = np.asarray(rgb, np.float32) * np.array([1.05, 0.98, 0.95])
        out = Image.fromarray(arr.clip(0, 255).astype(np.uint8))
    elif world == "wealth_emerald":
        rgb = ImageOps.autocontrast(im.convert("RGB"), cutoff=1)
        rgb = ImageEnhance.Color(rgb).enhance(0.38)
        rgb = ImageEnhance.Contrast(rgb).enhance(1.16)
        arr = np.asarray(rgb, np.float32) * np.array([0.92, 1.05, 0.96])
        out = Image.fromarray(arr.clip(0, 255).astype(np.uint8))
    elif world == "tactical_atlas":
        rgb = ImageOps.autocontrast(im.convert("RGB"), cutoff=1)
        rgb = ImageEnhance.Color(rgb).enhance(0.62)
        arr = np.asarray(rgb, np.float32) * np.array([0.92, 1.0, 1.08])
        out = Image.fromarray(arr.clip(0, 255).astype(np.uint8))
    else:
        # editorial_cinema: rich warm museum photography
        rgb = ImageOps.autocontrast(im.convert("RGB"), cutoff=1)
        rgb = ImageEnhance.Color(rgb).enhance(0.76)
        arr = np.asarray(rgb, np.float32) * np.array([1.04, 1.0, 0.92])
        out = Image.fromarray(arr.clip(0, 255).astype(np.uint8))

    out.save(out_path, quality=92)
    return {"width": out.width, "height": out.height, "aspect": round(out.width / out.height, 4)}


def _emergency_plate(dst: str, label: str) -> None:
    im = Image.new("RGB", (1200, 900), (36, 32, 28))
    d = ImageDraw.Draw(im)
    d.rectangle([(60, 60), (1140, 840)], outline=(170, 155, 130), width=4)
    d.text((110, 420), f"ARCHIVE: {label[:44].upper()}", fill=(225, 214, 192))
    im.save(dst, quality=90)


def hunt_real_photos(queries: list[dict], pub_v5_dir: str, world: str = "vintage_dossier", offline_only: bool = False) -> dict[str, dict]:
    """Fetch guaranteed distinct REAL photos using our 4-tier hunter (Wikipedia -> Openverse -> Commons -> Pexels)."""
    raw_dir = os.path.join(pub_v5_dir, "_raw")
    os.makedirs(raw_dir, exist_ok=True)
    os.makedirs(pub_v5_dir, exist_ok=True)

    seen_urls: set[str] = set()
    seen_hashes: set[str] = set()
    out_map: dict[str, dict] = {}
    real_hits = 0

    for idx, qitem in enumerate(queries):
        slot = str(qitem.get("slot") or f"p{idx + 1}")
        q_raw = str(qitem.get("query") or "")
        caption = str(qitem.get("caption") or q_raw[:36].upper())
        raw_path = os.path.join(raw_dir, f"{slot}_raw.jpg")
        out_name = f"v5/{slot}.jpg"
        out_path = os.path.join(pub_v5_dir, f"{slot}.jpg")

        chosen = None
        if not offline_only:
            variants = _clean_query(q_raw)
            # Search across all 4 tiers progressively until a valid, unique REAL photo downloads!
            for vq in variants:
                if chosen:
                    break
                pool = []
                pool.extend(_tier1_wikipedia_pageimages(vq))
                pool.extend(_tier2_openverse(vq))
                if not pool:
                    pool.extend(_tier3_wikimedia_commons(vq))
                pool.extend(_tier4_pexels(vq))

                for cand in pool:
                    if cand["url"] in seen_urls:
                        continue
                    time.sleep(0.3)
                    if _download_valid_image(cand["url"], raw_path, seen_hashes):
                        seen_urls.add(cand["url"])
                        chosen = cand
                        real_hits += 1
                        break

                if not chosen:
                    # Try Wikimedia Commons explicitly on simplified query if Tier 1 & 2 didn't land
                    for cand in _tier3_wikimedia_commons(vq):
                        if cand["url"] in seen_urls:
                            continue
                        time.sleep(0.35)
                        if _download_valid_image(cand["url"], raw_path, seen_hashes):
                            seen_urls.add(cand["url"])
                            chosen = cand
                            real_hits += 1
                            break

        if chosen is None:
            _emergency_plate(raw_path, caption)
            chosen = {"title": caption, "source": "fallback_plate", "license": "CC0", "url": ""}

        info = grade_for_world(raw_path, out_path, world=world)
        rec = {
            "slot": slot,
            "src": out_name,
            "aspect": info["aspect"],
            "width": info["width"],
            "height": info["height"],
            "caption": caption,
            "source": chosen.get("source", ""),
            "license": chosen.get("license", ""),
            "source_url": chosen.get("url", ""),
        }
        out_map[slot] = rec
        print(f"[v5/hunter] {slot}: {chosen['source']} ({info['width']}x{info['height']}, a={info['aspect']}) <- {q_raw[:45]}", flush=True)

    print(f"[v5/hunter] SUMMARY: {real_hits}/{len(queries)} real photographs acquired for world={world}", flush=True)
    with open(os.path.join(pub_v5_dir, "rights_log.json"), "w", encoding="utf-8") as f:
        json.dump(list(out_map.values()), f, indent=2)
    return out_map
