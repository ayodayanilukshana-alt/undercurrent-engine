"""Storage adapter backed by private GitHub Releases (MEDIA_REPO + MEDIA_TOKEN)."""
import os
from pathlib import Path
from urllib.parse import quote
import requests

_CONTENT_TYPES = {
    ".mp4": "video/mp4",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".wav": "audio/wav",
    ".mp3": "audio/mpeg",
    ".json": "application/json",
    ".srt": "text/plain; charset=utf-8",
    ".txt": "text/plain; charset=utf-8",
}


class StorageError(RuntimeError):
    """Raised when a GitHub Releases storage operation fails."""


def _gh_headers(token: str) -> dict[str, str]:
    return {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "undercurrent-engine",
    }


class GitHubReleaseStorage:
    """Store, download, sign, and delete job artifacts as GitHub Release assets."""

    def __init__(self, repo: str | None = None, token: str | None = None, timeout: float = 120.0):
        self.repo = (repo if repo is not None else os.getenv("MEDIA_REPO", "")).strip()
        self.token = (token if token is not None else os.getenv("MEDIA_TOKEN", "")).strip()
        self.timeout = timeout
        if not self.repo or not self.token:
            raise StorageError("MEDIA_REPO and MEDIA_TOKEN must be configured")

    def _headers(self, extra: dict[str, str] | None = None) -> dict[str, str]:
        hdrs = _gh_headers(self.token)
        if extra:
            hdrs.update(extra)
        return hdrs

    def _get_release(self, tag: str) -> dict | None:
        r = requests.get(
            f"https://api.github.com/repos/{self.repo}/releases/tags/{quote(tag, safe='')}",
            headers=self._headers(),
            timeout=self.timeout,
        )
        if r.status_code == 404:
            return None
        r.raise_for_status()
        return r.json()

    def _ensure_release(self, tag: str) -> dict:
        rel = self._get_release(tag)
        if rel is not None:
            return rel
        r = requests.post(
            f"https://api.github.com/repos/{self.repo}/releases",
            headers=self._headers(),
            json={"tag_name": tag, "name": tag, "draft": False, "prerelease": False},
            timeout=self.timeout,
        )
        if r.status_code == 422:
            # Handle concurrent creation of the same tag cleanly.
            rel = self._get_release(tag)
            if rel is not None:
                return rel
        r.raise_for_status()
        return r.json()

    def put(self, tag: str, filename: str, local_path: str | Path) -> dict:
        """Upload local_path as filename under release tag, creating tag or replacing asset if needed."""
        src = Path(local_path)
        if not src.is_file():
            raise FileNotFoundError(f"Local file does not exist: {src}")

        rel = self._ensure_release(tag)
        for existing in rel.get("assets") or []:
            if existing.get("name") == filename:
                del_r = requests.delete(
                    f"https://api.github.com/repos/{self.repo}/releases/assets/{existing['id']}",
                    headers=self._headers(),
                    timeout=self.timeout,
                )
                if del_r.status_code != 404:
                    del_r.raise_for_status()

        upload_url = rel["upload_url"].split("{")[0]
        ctype = _CONTENT_TYPES.get(Path(filename).suffix.lower(), "application/octet-stream")
        with src.open("rb") as fh:
            up_r = requests.post(
                f"{upload_url}?name={quote(filename, safe='')}",
                headers=self._headers({"Content-Type": ctype}),
                data=fh,
                timeout=self.timeout,
            )
        up_r.raise_for_status()
        asset = up_r.json()
        return {
            "tag": tag,
            "filename": filename,
            "asset_id": asset.get("id"),
            "size": asset.get("size"),
            "api_url": asset.get("url"),
            "download_url": asset.get("browser_download_url"),
        }

    def get_signed_url(self, tag: str, filename: str) -> str:
        """Resolve a short-lived signed download URL for a private release asset."""
        rel = self._get_release(tag)
        if rel is None:
            raise FileNotFoundError(f"Release tag not found: {tag}")
        asset = next((a for a in (rel.get("assets") or []) if a.get("name") == filename), None)
        if asset is None:
            raise FileNotFoundError(f"Asset {filename} not found in release {tag}")

        r = requests.get(
            asset["url"],
            headers=self._headers({"Accept": "application/octet-stream"}),
            allow_redirects=False,
            timeout=self.timeout,
        )
        if r.status_code in (301, 302, 303, 307, 308) and r.headers.get("Location"):
            return r.headers["Location"]
        r.raise_for_status()
        raise StorageError(f"Expected redirect with signed URL for {tag}/{filename}, got HTTP {r.status_code}")

    def download(self, tag: str, filename: str, dest_path: str | Path) -> Path:
        """Download asset to dest_path via its short-lived signed URL."""
        signed_url = self.get_signed_url(tag, filename)
        dest = Path(dest_path)
        dest.parent.mkdir(parents=True, exist_ok=True)
        with requests.get(signed_url, stream=True, timeout=self.timeout) as r:
            r.raise_for_status()
            with dest.open("wb") as fh:
                for chunk in r.iter_content(chunk_size=1024 * 256):
                    if chunk:
                        fh.write(chunk)
        return dest

    def delete(self, tag: str, filename: str) -> bool:
        """Delete a single asset from release tag; returns True if deleted, False if absent."""
        rel = self._get_release(tag)
        if rel is None:
            return False
        asset = next((a for a in (rel.get("assets") or []) if a.get("name") == filename), None)
        if asset is None:
            return False
        r = requests.delete(
            f"https://api.github.com/repos/{self.repo}/releases/assets/{asset['id']}",
            headers=self._headers(),
            timeout=self.timeout,
        )
        if r.status_code == 404:
            return False
        r.raise_for_status()
        return True

    def delete_release(self, tag: str) -> bool:
        """Delete a release and its git tag ref; returns True if a release was deleted."""
        rel = self._get_release(tag)
        if rel is None:
            return False
        r = requests.delete(
            f"https://api.github.com/repos/{self.repo}/releases/{rel['id']}",
            headers=self._headers(),
            timeout=self.timeout,
        )
        if r.status_code != 404:
            r.raise_for_status()
        # Clean up the lightweight tag ref so the private media repo stays clean.
        ref_r = requests.delete(
            f"https://api.github.com/repos/{self.repo}/git/refs/tags/{quote(tag, safe='')}",
            headers=self._headers(),
            timeout=self.timeout,
        )
        if ref_r.status_code not in (200, 204, 404, 422):
            ref_r.raise_for_status()
        return True


def _client() -> GitHubReleaseStorage:
    return GitHubReleaseStorage()


def put(tag: str, filename: str, local_path: str | Path) -> dict:
    return _client().put(tag, filename, local_path)


def get_signed_url(tag: str, filename: str) -> str:
    return _client().get_signed_url(tag, filename)


def download(tag: str, filename: str, dest_path: str | Path) -> Path:
    return _client().download(tag, filename, dest_path)


def delete(tag: str, filename: str) -> bool:
    return _client().delete(tag, filename)


def delete_release(tag: str) -> bool:
    return _client().delete_release(tag)
