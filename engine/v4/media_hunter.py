#!/usr/bin/env python3
"""Multi-query Wikimedia Commons archival photo hunter (6 distinct high-res prints + rights log + offline fonts)."""
from __future__ import annotations
import hashlib, json, os, urllib.parse, urllib.request
from PIL import Image, ImageDraw
from engine.v4.prep_prints import prep_print

UA = "UndercurrentDocumentaryFactory/4.0 (educational-documentary; contact@undercurrent.local)"

FONT_URLS = {
    "CourierPrime-Regular.ttf": "https://github.com/google/fonts/raw/main/ofl/courierprime/CourierPrime-Regular.ttf",
    "CourierPrime-Bold.ttf": "https://github.com/google/fonts/raw/main/ofl/courierprime/CourierPrime-Bold.ttf",
    "LibreBaskerville-Regular.ttf": "https://github.com/google/fonts/raw/main/ofl/librebaskerville/LibreBaskerville-Regular.ttf",
    "LibreBaskerville-Bold.ttf": "https://github.com/google/fonts/raw/main/ofl/librebaskerville/LibreBaskerville-Bold.ttf",
    "Oswald-Bold.ttf": "https://github.com/google/fonts/raw/main/ofl/oswald/static/Oswald-Bold.ttf",
}


def ensure_v4_fonts(pub_v4_dir: str) -> None:
    fdir = os.path.join(pub_v4_dir, "fonts")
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
            print(f"[v4/fonts] WARN: could not download {fname} ({exc}); system fallback will be used", flush=True)


def _search_wikimedia(query: str, limit: int = 10) -> list[dict]:
    params = urllib.parse.urlencode(
        {
            "action": "query",
            "format": "json",
            "generator": "search",
            "gsrnamespace": "6",
            "gsrlimit": str(limit),
            "gsrsearch": f"{query} filetype:bitmap",
            "prop": "imageinfo",
            "iiprop": "url|size|mime|extmetadata",
            "iiurlwidth": "1400",
        }
    )
    url = f"https://commons.wikimedia.org/w/api.php?{params}"
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=25) as r:
        data = json.loads(r.read().decode("utf-8"))
    pages = (data.get("query") or {}).get("pages") or {}
    out = []
    for p in pages.values():
        infos = p.get("imageinfo") or []
        if not infos:
            continue
        ii = infos[0]
        mime = str(ii.get("mime") or "")
        if mime not in ("image/jpeg", "image/png"):
            continue
        w = int(ii.get("width") or 0)
        h = int(ii.get("height") or 0)
        if max(w, h) < 480:
            continue
        dl_url = ii.get("thumburl") or ii.get("url")
        if not dl_url:
            continue
        meta = ii.get("extmetadata") or {}
        lic = (meta.get("LicenseShortName") or {}).get("value", "Wikimedia Commons")
        artist = (meta.get("Artist") or {}).get("value", "Archive")
        out.append(
            {
                "title": p.get("title", ""),
                "url": dl_url,
                "source_page": ii.get("descriptionurl", dl_url),
                "license": str(lic)[:80],
                "artist": str(artist)[:80],
                "width": w,
                "height": h,
            }
        )
    return out


def _make_editorial_placeholder(dst_raw: str, label: str, idx: int) -> None:
    im = Image.new("RGB", (1200, 900), (42, 36, 30))
    d = ImageDraw.Draw(im)
    for y in range(60, 840, 48):
        d.line([(60, y), (1140, y)], fill=(64, 56, 46), width=2)
    d.rectangle([(80, 80), (1120, 820)], outline=(180, 165, 138), width=4)
    d.text((120, 410), f"ARCHIVAL PLATE #{idx + 1}: {label[:42].upper()}", fill=(225, 214, 192))
    im.save(dst_raw, quality=92)


def hunt_distinct_prints(queries: list[dict], pub_v4_dir: str, look: str = "vintage_dossier") -> list[dict]:
    raw_dir = os.path.join(pub_v4_dir, "_raw")
    os.makedirs(raw_dir, exist_ok=True)
    os.makedirs(pub_v4_dir, exist_ok=True)

    seen_urls: set[str] = set()
    seen_hashes: set[str] = set()
    results: list[dict] = []

    for idx, qitem in enumerate(queries):
        slot = qitem.get("slot") or f"p{idx + 1}"
        q_text = str(qitem.get("query") or "")
        caption = str(qitem.get("caption") or slot.upper())
        raw_path = os.path.join(raw_dir, f"{slot}_raw.jpg")
        prepped_name = f"v4/{slot}.jpg"
        prepped_path = os.path.join(pub_v4_dir, f"{slot}.jpg")

        chosen = None
        candidates = []
        try:
            candidates = _search_wikimedia(q_text, limit=10)
        except Exception as exc:
            print(f"[v4/hunter] WARN query '{q_text}' failed: {exc}", flush=True)

        for cand in candidates:
            if cand["url"] in seen_urls:
                continue
            try:
                req = urllib.request.Request(cand["url"], headers={"User-Agent": UA})
                with urllib.request.urlopen(req, timeout=25) as r:
                    blob = r.read()
                if len(blob) < 8000:
                    continue
                hsh = hashlib.sha256(blob).hexdigest()
                if hsh in seen_hashes:
                    continue
                with open(raw_path, "wb") as f:
                    f.write(blob)
                with Image.open(raw_path) as chk:
                    chk.verify()
                seen_urls.add(cand["url"])
                seen_hashes.add(hsh)
                chosen = cand
                break
            except Exception:
                continue

        if chosen is None:
            _make_editorial_placeholder(raw_path, caption, idx)
            chosen = {"title": caption, "source_page": "procedural", "license": "CC0"}

        info = prep_print(raw_path, prepped_path, look=look, long_side=1400)
        results.append(
            {
                "slot": slot,
                "src": prepped_name,
                "aspect": info["aspect"],
                "width": info["width"],
                "height": info["height"],
                "caption": caption,
                "source_page": chosen.get("source_page", ""),
                "license": chosen.get("license", ""),
            }
        )
        print(f"[v4/hunter] {slot}: aspect={info['aspect']} <- {chosen.get('title', '')[:60]}", flush=True)

    with open(os.path.join(pub_v4_dir, "rights_log.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    return results
