"""Fetch and cache public-domain / CC0 / CC-BY archival imagery from Wikimedia Commons."""
import hashlib
import json
from pathlib import Path
import re
import requests

HTTP_HEADERS = {
    "User-Agent": "UndercurrentFactory/1.0 (https://github.com/undercurrent-engine; educational documentary media fetcher)"
}
HTTP_TIMEOUT = (10, 30)
ALLOWED_MIMES = {"image/jpeg", "image/png", "image/webp"}
ALLOWED_LICENSE_MARKERS = (
    "public domain",
    "cc0",
    "cc-by",
    "cc by",
    "pd",
    "no restrictions",
)


def _slugify(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", (text or "").lower()).strip("-")
    return (s[:48] or "media") + "-" + hashlib.sha1((text or "").encode("utf-8")).hexdigest()[:6]


def _is_safe_license(extmeta: dict) -> tuple[bool, str]:
    lic = str(((extmeta.get("LicenseShortName") or {}).get("value") or "")).strip()
    low = lic.lower()
    if not low:
        return False, ""
    if "noncommercial" in low or "nc" in re.split(r"[^a-z0-9]+", low):
        return False, lic
    ok = any(marker in low for marker in ALLOWED_LICENSE_MARKERS)
    return ok, lic


def search_wikimedia_image(query: str, *, width: int = 1280, timeout=HTTP_TIMEOUT) -> dict | None:
    """Search Wikimedia Commons File namespace for a clean public-domain/CC-BY bitmap image."""
    r = requests.get(
        "https://commons.wikimedia.org/w/api.php",
        params={
            "action": "query",
            "generator": "search",
            "gsrsearch": f"{query} filetype:bitmap",
            "gsrnamespace": 6,
            "gsrlimit": 10,
            "prop": "imageinfo",
            "iiprop": "url|mime|size|extmetadata",
            "iiurlwidth": width,
            "format": "json",
        },
        headers=HTTP_HEADERS,
        timeout=timeout,
    )
    if r.status_code != 200:
        return None
    pages = (r.json().get("query") or {}).get("pages") or {}
    for page in sorted(pages.values(), key=lambda p: p.get("index", 999)):
        infos = page.get("imageinfo") or []
        if not infos:
            continue
        info = infos[0]
        mime = str(info.get("mime") or "").lower()
        if mime not in ALLOWED_MIMES:
            continue
        w = int(info.get("width") or 0)
        h = int(info.get("height") or 0)
        if w < 500 or h < 350:
            continue
        ext = info.get("extmetadata") or {}
        ok, lic = _is_safe_license(ext)
        if not ok:
            continue
        dl_url = str(info.get("thumburl") or info.get("url") or "")
        if not dl_url:
            continue
        artist = re.sub(r"<[^>]+>", "", str((ext.get("Artist") or {}).get("value") or "Wikimedia Commons")).strip()
        return {
            "query": query,
            "title": str(page.get("title") or ""),
            "url": dl_url,
            "description_url": str(info.get("descriptionurl") or ""),
            "mime": mime,
            "license": lic,
            "artist": artist[:120],
            "width": int(info.get("thumbwidth") or w),
            "height": int(info.get("thumbheight") or h),
        }
    return None


def fetch_image(
    query: str,
    out_dir: str | Path,
    *,
    filename: str | None = None,
    fallback_queries: list[str] | None = None,
) -> dict | None:
    """Fetch, cache, and log license metadata for a single archival image."""
    dest_dir = Path(out_dir)
    dest_dir.mkdir(parents=True, exist_ok=True)
    slug = filename or f"{_slugify(query)}.jpg"
    dest_path = dest_dir / slug
    manifest_path = dest_dir / "licenses.json"

    manifest: dict = {}
    if manifest_path.is_file():
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        except Exception:
            manifest = {}

    if dest_path.is_file() and dest_path.stat().st_size > 1024 and slug in manifest:
        return manifest[slug]

    for q in [query, *(fallback_queries or [])]:
        try:
            hit = search_wikimedia_image(q)
            if not hit:
                continue
            img_r = requests.get(hit["url"], headers=HTTP_HEADERS, timeout=HTTP_TIMEOUT)
            if img_r.status_code != 200 or len(img_r.content) < 2048:
                continue
            dest_path.write_bytes(img_r.content)
            record = {**hit, "local_file": slug, "bytes": len(img_r.content)}
            manifest[slug] = record
            manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
            return record
        except Exception:
            continue
    return None


def fetch_media_pack(queries: list[dict], out_dir: str | Path) -> dict[str, dict]:
    """Fetch a list of {key, query, fallback_queries?} items into out_dir."""
    results: dict[str, dict] = {}
    for item in queries:
        key = item["key"]
        rec = fetch_image(
            item["query"],
            out_dir,
            filename=f"{key}.jpg",
            fallback_queries=item.get("fallback_queries"),
        )
        if rec:
            results[key] = rec
    return results
