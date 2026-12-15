#!/usr/bin/env python3
"""UNDERCURRENT V9.2 — Official YouTube Data API v3 Resumable Auto-Uploader & USA Afternoon Scheduler.
Pure Python stdlib (zero dependency conflicts!):
  - Exchanges YT_CLIENT_ID + YT_CLIENT_SECRET + YT_REFRESH_TOKEN for a fresh access token
  - Computes next USA Afternoon slot (default 16:00 America/New_York = right inside 3:00 PM - 6:00 PM USA Eastern, EST/EDT auto-handled!)
  - Uploads full 1080p MP4 via resumable upload with Title, Description, Chapters, Tags, Category=27 (Education),
    containsSyntheticMedia=True (honest AI voice disclosure), and publishAt schedule
  - Automatically attaches the custom 1280x720 High-CTR Thumbnail PNG (`thumbnails.set`)!"""
from __future__ import annotations
import argparse, datetime, json, os, sys, time, urllib.error, urllib.parse, urllib.request
from zoneinfo import ZoneInfo

TOKEN_URL = "https://oauth2.googleapis.com/token"
UPLOAD_INIT_URL = "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status"
THUMB_URL_TMPL = "https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId={video_id}&uploadType=media"


def compute_usa_afternoon_publish_iso(target_hour_et: int = 16, target_minute_et: int = 0) -> str:
    """Return ISO-8601 UTC timestamp for the next USA Eastern Afternoon slot (between 3:00 PM and 6:00 PM ET).
    If today's slot is at least 25 minutes in the future, schedules for today; otherwise tomorrow."""
    et = ZoneInfo("America/New_York")
    now_et = datetime.datetime.now(et)
    hour = max(15, min(18, int(target_hour_et)))
    minute = max(0, min(59, int(target_minute_et)))
    candidate = now_et.replace(hour=hour, minute=minute, second=0, microsecond=0)
    if candidate <= now_et + datetime.timedelta(minutes=25):
        candidate += datetime.timedelta(days=1)
    utc_dt = candidate.astimezone(datetime.timezone.utc)
    iso = utc_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    print(f"[v9.2/youtube] Scheduled USA Afternoon slot: {candidate.strftime('%Y-%m-%d %I:%M %p %Z')} -> {iso}", flush=True)
    return iso


def _refresh_access_token(client_id: str, client_secret: str, refresh_token: str) -> str:
    data = urllib.parse.urlencode({
        "client_id": client_id,
        "client_secret": client_secret,
        "refresh_token": refresh_token,
        "grant_type": "refresh_token",
    }).encode("utf-8")
    req = urllib.request.Request(TOKEN_URL, data=data, headers={"Content-Type": "application/x-www-form-urlencoded"})
    with urllib.request.urlopen(req, timeout=30) as r:
        res = json.loads(r.read().decode("utf-8"))
    tok = res.get("access_token")
    if not tok:
        raise RuntimeError(f"Failed to refresh YouTube access token: {res}")
    return str(tok)


def upload_to_youtube(
    mp4_path: str,
    thumb_path: str,
    metadata_json_path: str,
    upload_mode: str = "scheduled_usa_afternoon",
    usa_hour_et: int = 16,
) -> dict:
    client_id = os.environ.get("YT_CLIENT_ID", "").strip()
    client_secret = os.environ.get("YT_CLIENT_SECRET", "").strip()
    refresh_token = os.environ.get("YT_REFRESH_TOKEN", "").strip()

    if upload_mode == "skip_upload":
        print("[v9.2/youtube] upload_mode=skip_upload -> skipping YouTube API call.", flush=True)
        return {"status": "skipped"}

    if not (client_id and client_secret and refresh_token):
        print("[v9.2/youtube] WARN: YT_CLIENT_ID / YT_CLIENT_SECRET / YT_REFRESH_TOKEN not set in GitHub Secrets. Skipping upload gracefully (video + thumbnail + SEO JSON saved in Artifacts).", flush=True)
        return {"status": "missing_secrets"}

    meta = json.loads(open(metadata_json_path, "r", encoding="utf-8").read())
    access_token = _refresh_access_token(client_id, client_secret, refresh_token)
    file_size = os.path.getsize(mp4_path)

    status_obj: dict = {
        "selfDeclaredMadeForKids": False,
        "embeddable": True,
        "publicStatsViewable": True,
        "containsSyntheticMedia": True,
    }
    if upload_mode == "scheduled_usa_afternoon":
        status_obj["privacyStatus"] = "private"
        status_obj["publishAt"] = compute_usa_afternoon_publish_iso(target_hour_et=usa_hour_et)
    elif upload_mode == "public_now":
        status_obj["privacyStatus"] = "public"
    elif upload_mode == "unlisted":
        status_obj["privacyStatus"] = "unlisted"
    else:
        status_obj["privacyStatus"] = "private"

    body = {
        "snippet": {
            "title": str(meta["title"])[:100],
            "description": str(meta["description"])[:5000],
            "tags": list(meta.get("tags") or [])[:30],
            "categoryId": str(meta.get("category_id") or "27"),
            "defaultLanguage": str(meta.get("language") or "en"),
        },
        "status": status_obj,
    }

    # Step 1: Initiate Resumable Upload Session
    init_req = urllib.request.Request(
        UPLOAD_INIT_URL,
        data=json.dumps(body).encode("utf-8"),
        method="POST",
        headers={
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json; charset=UTF-8",
            "X-Upload-Content-Length": str(file_size),
            "X-Upload-Content-Type": "video/mp4",
        },
    )
    try:
        with urllib.request.urlopen(init_req, timeout=45) as resp:
            upload_url = resp.headers.get("Location")
    except urllib.error.HTTPError as err:
        err_txt = err.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"YouTube upload init failed ({err.code}): {err_txt}") from err

    if not upload_url:
        raise RuntimeError("YouTube resumable upload did not return a Location header.")

    # Step 2: Upload MP4 in 8 MB chunks (resilient for large 10-min 1080p videos!)
    chunk_size = 8 * 1024 * 1024
    video_resp = None
    with open(mp4_path, "rb") as f:
        offset = 0
        while offset < file_size:
            chunk = f.read(chunk_size)
            end = offset + len(chunk) - 1
            put_req = urllib.request.Request(
                upload_url,
                data=chunk,
                method="PUT",
                headers={
                    "Content-Length": str(len(chunk)),
                    "Content-Type": "video/mp4",
                    "Content-Range": f"bytes {offset}-{end}/{file_size}",
                },
            )
            try:
                with urllib.request.urlopen(put_req, timeout=180) as r:
                    video_resp = json.loads(r.read().decode("utf-8"))
                    break
            except urllib.error.HTTPError as he:
                if he.code == 308:  # Resume Incomplete -> continue next chunk!
                    offset = end + 1
                    print(f"[v9.2/youtube] uploaded {offset / (1024 * 1024):.1f} / {file_size / (1024 * 1024):.1f} MB", flush=True)
                    continue
                raise RuntimeError(f"YouTube chunk upload failed ({he.code}): {he.read().decode('utf-8', errors='replace')}") from he

    if not video_resp or not video_resp.get("id"):
        raise RuntimeError(f"YouTube upload completed without video ID: {video_resp}")

    video_id = str(video_resp["id"])
    yt_url = f"https://www.youtube.com/watch?v={video_id}"
    print(f"[v9.2/youtube] VIDEO UPLOADED SUCCESSFULLY -> {yt_url}", flush=True)

    # Step 3: Upload Custom 1280x720 High-CTR Thumbnail
    thumb_ok = False
    if thumb_path and os.path.exists(thumb_path):
        time.sleep(2.0)
        ctype = "image/png" if thumb_path.lower().endswith(".png") else "image/jpeg"
        th_bytes = open(thumb_path, "rb").read()
        th_req = urllib.request.Request(
            THUMB_URL_TMPL.format(video_id=video_id),
            data=th_bytes,
            method="POST",
            headers={
                "Authorization": f"Bearer {access_token}",
                "Content-Type": ctype,
                "Content-Length": str(len(th_bytes)),
            },
        )
        try:
            with urllib.request.urlopen(th_req, timeout=60) as tr:
                tr.read()
            thumb_ok = True
            print(f"[v9.2/youtube] THUMBNAIL ATTACHED -> {thumb_path}", flush=True)
        except urllib.error.HTTPError as he:
            print(f"[v9.2/youtube] WARN thumbnail upload returned {he.code} (channel may need phone verification for custom thumbnails): {he.read().decode('utf-8', errors='replace')[:220]}", flush=True)

    result = {
        "status": "uploaded",
        "video_id": video_id,
        "url": yt_url,
        "studio_url": f"https://studio.youtube.com/video/{video_id}/edit",
        "privacy": status_obj.get("privacyStatus"),
        "publish_at": status_obj.get("publishAt"),
        "thumbnail_attached": thumb_ok,
        "title": meta["title"],
    }
    print(f"[v9.2/youtube] RESULT: {json.dumps(result)}", flush=True)
    return result


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--mp4", required=True)
    ap.add_argument("--thumb", required=True)
    ap.add_argument("--meta", required=True)
    ap.add_argument("--mode", default="scheduled_usa_afternoon", choices=["scheduled_usa_afternoon", "private_draft", "unlisted", "public_now", "skip_upload"])
    ap.add_argument("--usa-hour", type=int, default=16, help="US Eastern afternoon hour (15=3PM, 16=4PM, 17=5PM, 18=6PM)")
    a = ap.parse_args()
    upload_to_youtube(a.mp4, a.thumb, a.meta, a.mode, a.usa_hour)
