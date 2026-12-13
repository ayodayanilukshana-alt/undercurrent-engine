"""Fetch and cache public-domain / CC0 / CC-BY archival imagery from Wikimedia Commons."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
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


def search_wikimedia_video(query: str, *, timeout=HTTP_TIMEOUT) -> dict | None:
    """Search Wikimedia Commons File namespace for public-domain / CC0 / CC-BY video clips."""
    r = requests.get(
        "https://commons.wikimedia.org/w/api.php",
        params={
            "action": "query",
            "generator": "search",
            "gsrsearch": f"{query} filetype:video",
            "gsrnamespace": 6,
            "gsrlimit": 8,
            "prop": "imageinfo",
            "iiprop": "url|mime|size|extmetadata",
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
        if not mime.startswith("video/") and "ogg" not in mime:
            continue
        size_bytes = int(info.get("size") or 0)
        if size_bytes <= 10_000 or size_bytes > 40_000_000:
            continue
        ext = info.get("extmetadata") or {}
        ok, lic = _is_safe_license(ext)
        if not ok:
            continue
        dl_url = str(info.get("url") or "")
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
        }
    return None


def _search_pexels_video(query: str) -> dict | None:
    key = os.getenv("PEXELS_API_KEY", "").strip()
    if not key:
        return None
    r = requests.get(
        "https://api.pexels.com/videos/search",
        params={"query": query, "per_page": 3, "orientation": "landscape"},
        headers={"Authorization": key, "User-Agent": HTTP_HEADERS["User-Agent"]},
        timeout=HTTP_TIMEOUT,
    )
    if r.status_code != 200:
        return None
    for vid in (r.json().get("videos") or []):
        files = sorted((vid.get("video_files") or []), key=lambda vf: int(vf.get("width") or 0))
        hit = next((vf for vf in files if int(vf.get("width") or 0) >= 960 and vf.get("link")), None) or (files[-1] if files else None)
        if hit and hit.get("link"):
            return {
                "query": query,
                "title": f"Pexels #{vid.get('id')}",
                "url": hit["link"],
                "description_url": str(vid.get("url") or ""),
                "mime": "video/mp4",
                "license": "Pexels Free License",
                "artist": str((vid.get("user") or {}).get("name") or "Pexels"),
            }
    return None


def _search_pixabay_video(query: str) -> dict | None:
    key = os.getenv("PIXABAY_API_KEY", "").strip()
    if not key:
        return None
    r = requests.get(
        "https://pixabay.com/api/videos/",
        params={"key": key, "q": query, "per_page": 3},
        headers=HTTP_HEADERS,
        timeout=HTTP_TIMEOUT,
    )
    if r.status_code != 200:
        return None
    for vid in (r.json().get("hits") or []):
        vids = vid.get("videos") or {}
        choice = vids.get("medium") or vids.get("large") or vids.get("small") or {}
        if choice.get("url"):
            return {
                "query": query,
                "title": f"Pixabay #{vid.get('id')}",
                "url": choice["url"],
                "description_url": str(vid.get("pageURL") or ""),
                "mime": "video/mp4",
                "license": "Pixabay Content License",
                "artist": str(vid.get("user") or "Pixabay"),
            }
    return None


def _transcode_broll_clip(raw_path: Path, out_mp4: Path, max_s: float = 8.0) -> float:
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    proc = subprocess.run(
        [
            "ffmpeg",
            "-nostdin",
            "-y",
            "-i",
            str(raw_path),
            "-t",
            f"{max_s:.2f}",
            "-vf",
            "scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720,fps=24",
            "-an",
            "-c:v",
            "libx264",
            "-crf",
            "24",
            "-pix_fmt",
            "yuv420p",
            str(out_mp4),
        ],
        capture_output=True,
        text=True,
        timeout=120,
    )
    if proc.returncode != 0 or not out_mp4.is_file():
        raise RuntimeError(f"ffmpeg broll transcode failed: {(proc.stderr or '')[-300:]}")
    dur_s = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(out_mp4)],
        text=True,
        timeout=30,
    ).strip()
    return round(float(dur_s or max_s), 2)


def fetch_broll_video(
    query: str,
    out_dir: str | Path,
    *,
    filename: str | None = None,
    fallback_queries: list[str] | None = None,
) -> dict | None:
    """Fetch & normalize muted 720p24 H.264 stock B-roll clip (Pexels/Pixabay optional -> Wikimedia fallback)."""
    dest_dir = Path(out_dir)
    dest_dir.mkdir(parents=True, exist_ok=True)
    slug = filename or f"{_slugify(query)}.mp4"
    dest_mp4 = dest_dir / slug
    manifest_path = dest_dir / "video_licenses.json"
    manifest: dict = {}
    if manifest_path.is_file():
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        except Exception:
            manifest = {}

    if dest_mp4.is_file() and dest_mp4.stat().st_size > 8192 and slug in manifest:
        return manifest[slug]

    for q in [query, *(fallback_queries or [])]:
        for searcher in (_search_pexels_video, _search_pixabay_video, search_wikimedia_video):
            try:
                hit = searcher(q)
                if not hit:
                    continue
                vr = requests.get(hit["url"], headers=HTTP_HEADERS, timeout=(10, 60))
                if vr.status_code != 200 or len(vr.content) < 10_000:
                    continue
                raw_tmp = dest_dir / f"_raw_{_slugify(q)}.bin"
                raw_tmp.write_bytes(vr.content)
                try:
                    dur_s = _transcode_broll_clip(raw_tmp, dest_mp4)
                finally:
                    raw_tmp.unlink(missing_ok=True)
                rec = {**hit, "local_file": slug, "duration_s": dur_s, "bytes": dest_mp4.stat().st_size}
                manifest[slug] = rec
                manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
                return rec
            except Exception:
                continue
    return None


def fetch_story_assets(
    topic: str,
    photo_queries: list[str],
    asset_dir: str | Path,
    *,
    public_prefix: str = "v3_demo",
    look: str = "vintage_dossier",
    seed: int = 3,
    video_queries: list[str] | None = None,
    region_bbox: dict | None = None,
) -> dict:
    """Fetch & prepare archival photos, B-roll video, textures, and projected regional basemap."""
    try:
        from engine.media_prep import make_map, make_textures, prep_prints
    except ImportError:
        from media_prep import make_map, make_textures, prep_prints

    base_dir = Path(asset_dir)
    raw_dir = base_dir / "_raw"
    raw_dir.mkdir(parents=True, exist_ok=True)

    textures = make_textures.generate_textures(base_dir, seed=seed, look=look)
    pref = public_prefix.strip("/")
    prefix_fn = (lambda name: f"{pref}/{name}") if pref else (lambda name: name)

    bbox = region_bbox or {"lon0": -12.0, "lon1": 34.0, "lat_top": 60.0}
    map_doc = make_map.build_map_plate(
        base_dir / "map_plate.json",
        lon0=float(bbox.get("lon0", -12.0)),
        lon1=float(bbox.get("lon1", 34.0)),
        lat_top=float(bbox.get("lat_top", 60.0)),
    )

    photos: list[dict] = []
    rights: list[dict] = []
    for idx, q in enumerate(photo_queries[:8], start=1):
        rec = fetch_image(q, raw_dir, filename=f"raw_p{idx:02d}.jpg", fallback_queries=[topic])
        if not rec:
            continue
        dst_name = f"p{idx:02d}.jpg"
        p_info = prep_prints.prep_print(raw_dir / rec["local_file"], base_dir / dst_name, color=(look == "tactical_atlas"), look=look)
        photos.append({
            "id": f"p{idx:02d}",
            "src": prefix_fn(dst_name),
            "aspect": p_info["aspect"],
            "width": p_info["width"],
            "height": p_info["height"],
            "query": q,
            "title": rec.get("title") or q,
        })
        rights.append({
            "file": dst_name,
            "title": rec.get("title"),
            "url": rec.get("description_url") or rec.get("url"),
            "license": rec.get("license"),
            "artist": rec.get("artist"),
        })

    videos: list[dict] = []
    for idx, vq in enumerate((video_queries or [topic])[:2], start=1):
        vrec = fetch_broll_video(vq, base_dir, filename=f"broll_{idx:02d}.mp4")
        if vrec:
            videos.append({
                "id": f"v{idx:02d}",
                "src": prefix_fn(vrec["local_file"]),
                "duration_s": vrec["duration_s"],
                "title": vrec.get("title") or vq,
            })
            rights.append({
                "file": vrec["local_file"],
                "title": vrec.get("title"),
                "url": vrec.get("description_url") or vrec.get("url"),
                "license": vrec.get("license"),
                "artist": vrec.get("artist"),
            })

    RASTER_EXTS = (".png", ".jpg", ".jpeg", ".webp")
    verified_photos = [
        p for p in photos
        if str(p.get("src") or "").lower().endswith(RASTER_EXTS)
        and (base_dir / Path(p["src"]).name).is_file()
    ]
    map_png_name = "map_plate.png" if (base_dir / "map_plate.png").is_file() else textures["mapplate"]

    manifest = {
        "topic": topic,
        "look": look,
        "textures": {
            "desk": prefix_fn(textures["desk"]),
            "paper": prefix_fn(textures["paper"]),
            "mapplate": prefix_fn(textures["mapplate"]),
            "grain_prefix": prefix_fn(textures["grain_prefix"]),
        },
        "map": {
            "imageSrc": prefix_fn(map_png_name),
            "dataJson": prefix_fn("map_plate.json"),
            "w": map_doc["w"],
            "h": map_doc["h"],
            "areas": sorted(map_doc["shapes"].keys())[:25],
        },
        "photos": verified_photos,
        "videos": videos,
        "rights": rights,
    }
    (base_dir / "assets_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return manifest
