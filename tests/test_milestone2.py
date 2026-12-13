import hashlib
import json
import sqlite3
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, "engine")

import import_channels
import init_db
import storage
import turso


class _FakeResponse:
    def __init__(self, status_code=200, json_data=None, headers=None, content=b"", text=""):
        self.status_code = status_code
        self._json_data = json_data
        self.headers = headers or {}
        self.content = content
        self.text = text or (json.dumps(json_data) if json_data is not None else "")

    def json(self):
        return self._json_data

    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError(f"HTTP {self.status_code}")

    def iter_content(self, chunk_size=65536):
        for i in range(0, len(self.content), chunk_size):
            yield self.content[i : i + chunk_size]

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


class _SQLiteTursoAdapter:
    """In-memory sqlite3 adapter matching TursoClient's execute/batch contract."""

    def __init__(self):
        self.conn = sqlite3.connect(":memory:")

    def execute(self, sql, params=None):
        cur = self.conn.execute(sql, params or [])
        if cur.description is None:
            self.conn.commit()
            return []
        cols = [d[0] for d in cur.description]
        rows = [{cols[i]: row[i] for i in range(len(cols))} for row in cur.fetchall()]
        self.conn.commit()
        return rows

    def batch(self, statements):
        out = []
        for entry in statements:
            sql, params = (entry, None) if isinstance(entry, str) else entry
            out.append(self.execute(sql, params))
        return out


# --- turso.py tests ---


def test_normalize_turso_url():
    assert turso.normalize_turso_url("libsql://my-db.turso.io/") == "https://my-db.turso.io"
    assert turso.normalize_turso_url("wss://my-db.turso.io") == "https://my-db.turso.io"
    assert turso.normalize_turso_url("my-db.turso.io") == "https://my-db.turso.io"
    assert turso.normalize_turso_url("https://my-db.turso.io/") == "https://my-db.turso.io"


def test_turso_requires_credentials(monkeypatch):
    monkeypatch.delenv("TURSO_URL", raising=False)
    monkeypatch.delenv("TURSO_TOKEN", raising=False)
    with pytest.raises(turso.TursoError):
        turso.conn()


def test_turso_execute_and_batch(monkeypatch):
    captured = {}

    def fake_post(url, headers=None, json=None, timeout=None):
        captured["url"] = url
        captured["headers"] = headers
        captured["json"] = json
        return _FakeResponse(
            200,
            {
                "results": [
                    {
                        "type": "ok",
                        "response": {
                            "result": {
                                "cols": [{"name": "id"}, {"name": "cnt"}, {"name": "score"}, {"name": "note"}],
                                "rows": [[
                                    {"type": "text", "value": "c1"},
                                    {"type": "integer", "value": "15"},
                                    {"type": "float", "value": 0.95},
                                    {"type": "null"},
                                ]],
                            }
                        },
                    },
                    {"type": "ok", "response": {"result": {"cols": [], "rows": []}}},
                ]
            },
        )

    monkeypatch.setattr(turso.requests, "post", fake_post)
    client = turso.TursoClient(url="libsql://demo.turso.io", token="secret-tok")
    res = client.batch([
        ("SELECT id, cnt, score, note FROM t WHERE a=? AND b=? AND c=? AND d=? AND e=?", [None, True, 7, 1.5, "hi"]),
        "DELETE FROM t",
    ])
    assert captured["url"] == "https://demo.turso.io/v2/pipeline"
    assert captured["headers"]["Authorization"] == "Bearer secret-tok"
    reqs = captured["json"]["requests"]
    assert reqs[-1] == {"type": "close"}
    assert reqs[0]["stmt"]["args"] == [
        {"type": "null"},
        {"type": "integer", "value": "1"},
        {"type": "integer", "value": "7"},
        {"type": "float", "value": 1.5},
        {"type": "text", "value": "hi"},
    ]
    assert res == [[{"id": "c1", "cnt": 15, "score": 0.95, "note": None}], []]


def test_turso_retries_5xx_and_fails_sql_error(monkeypatch):
    calls = {"n": 0}
    monkeypatch.setattr(turso.time, "sleep", lambda _: None)

    def flaky_post(url, headers=None, json=None, timeout=None):
        calls["n"] += 1
        if calls["n"] < 2:
            return _FakeResponse(503, text="unavailable")
        return _FakeResponse(
            200,
            {"results": [{"type": "ok", "response": {"result": {"cols": [{"name": "ok"}], "rows": [[{"type": "integer", "value": "1"}]]}}}]},
        )

    monkeypatch.setattr(turso.requests, "post", flaky_post)
    client = turso.TursoClient(url="https://demo.turso.io", token="tok")
    assert client.execute("SELECT 1 AS ok") == [{"ok": 1}]
    assert calls["n"] == 2

    monkeypatch.setattr(
        turso.requests,
        "post",
        lambda *a, **kw: _FakeResponse(200, {"results": [{"type": "error", "error": {"message": "syntax error"}}]}),
    )
    with pytest.raises(turso.TursoError, match="syntax error"):
        client.execute("BAD SQL")


# --- storage.py tests ---


def test_storage_requires_credentials(monkeypatch):
    monkeypatch.delenv("MEDIA_REPO", raising=False)
    monkeypatch.delenv("MEDIA_TOKEN", raising=False)
    with pytest.raises(storage.StorageError):
        storage.GitHubReleaseStorage()


def test_storage_put_creates_release_and_overwrites_asset(monkeypatch, tmp_path):
    events = []
    f = tmp_path / "scene.json"
    f.write_text('{"ok":true}', encoding="utf-8")

    def fake_get(url, headers=None, allow_redirects=True, stream=False, timeout=None):
        events.append(("GET", url))
        if url.endswith("/releases/tags/job-1") and len([e for e in events if e[0] == "GET"]) == 1:
            return _FakeResponse(404)
        return _FakeResponse(
            200,
            {
                "id": 99,
                "upload_url": "https://uploads.github.com/repos/org/media/releases/99/assets{?name,label}",
                "assets": [{"id": 77, "name": "scene.json", "url": "https://api.github.com/repos/org/media/releases/assets/77"}],
            },
        )

    def fake_post(url, headers=None, json=None, data=None, timeout=None):
        if url.endswith("/releases"):
            events.append(("CREATE_RELEASE", json["tag_name"]))
            return _FakeResponse(
                201,
                {
                    "id": 99,
                    "upload_url": "https://uploads.github.com/repos/org/media/releases/99/assets{?name,label}",
                    "assets": [{"id": 77, "name": "scene.json"}],
                },
            )
        body = data.read()
        events.append(("UPLOAD", url, headers["Content-Type"], body))
        return _FakeResponse(
            201,
            {
                "id": 88,
                "size": len(body),
                "url": "https://api.github.com/repos/org/media/releases/assets/88",
                "browser_download_url": "https://github.com/org/media/releases/download/job-1/scene.json",
            },
        )

    def fake_delete(url, headers=None, timeout=None):
        events.append(("DELETE", url))
        return _FakeResponse(204)

    monkeypatch.setattr(storage.requests, "get", fake_get)
    monkeypatch.setattr(storage.requests, "post", fake_post)
    monkeypatch.setattr(storage.requests, "delete", fake_delete)

    st = storage.GitHubReleaseStorage(repo="org/media", token="ghp_test")
    meta = st.put("job-1", "scene.json", f)
    assert meta["asset_id"] == 88
    assert ("CREATE_RELEASE", "job-1") in events
    assert ("DELETE", "https://api.github.com/repos/org/media/releases/assets/77") in events
    upload = next(e for e in events if e[0] == "UPLOAD")
    assert upload[1] == "https://uploads.github.com/repos/org/media/releases/99/assets?name=scene.json"
    assert upload[2] == "application/json"
    assert upload[3] == b'{"ok":true}'


def test_storage_signed_url_download_and_delete(monkeypatch, tmp_path):
    deleted = []
    download_headers = []

    def fake_get(url, headers=None, allow_redirects=True, stream=False, timeout=None):
        if url.endswith("/releases/tags/smoke-test"):
            return _FakeResponse(
                200,
                {
                    "id": 55,
                    "assets": [{"id": 12, "name": "smoke.txt", "url": "https://api.github.com/repos/org/media/releases/assets/12"}],
                },
            )
        if url.endswith("/releases/assets/12"):
            assert allow_redirects is False
            assert headers["Accept"] == "application/octet-stream"
            return _FakeResponse(302, headers={"Location": "https://release-assets.githubusercontent.com/signed?sig=abc"})
        if url.startswith("https://release-assets.githubusercontent.com/"):
            download_headers.append(headers)
            return _FakeResponse(200, content=b"hello-signed")
        return _FakeResponse(404)

    def fake_delete(url, headers=None, timeout=None):
        deleted.append(url)
        return _FakeResponse(204)

    monkeypatch.setattr(storage.requests, "get", fake_get)
    monkeypatch.setattr(storage.requests, "delete", fake_delete)

    st = storage.GitHubReleaseStorage(repo="org/media", token="ghp_test")
    signed = st.get_signed_url("smoke-test", "smoke.txt")
    assert signed == "https://release-assets.githubusercontent.com/signed?sig=abc"

    dest = tmp_path / "out" / "smoke.txt"
    st.download("smoke-test", "smoke.txt", dest)
    assert dest.read_bytes() == b"hello-signed"
    assert download_headers == [None]  # must not forward GitHub Authorization header to signed CDN URL

    assert st.delete("smoke-test", "missing.txt") is False
    assert st.delete("smoke-test", "smoke.txt") is True
    assert st.delete_release("smoke-test") is True
    assert "https://api.github.com/repos/org/media/releases/assets/12" in deleted
    assert "https://api.github.com/repos/org/media/releases/55" in deleted
    assert "https://api.github.com/repos/org/media/git/refs/tags/smoke-test" in deleted


# --- init_db.py & import_channels.py tests ---


def test_init_db_and_import_channels_idempotent(tmp_path):
    schema_path = Path("db/schema.sql")
    before_sha = hashlib.sha256(schema_path.read_bytes()).hexdigest()

    db = _SQLiteTursoAdapter()
    tables_1 = init_db.init_db(schema_path, db=db)
    tables_2 = init_db.init_db(schema_path, db=db)
    expected = {
        "alerts",
        "assets",
        "channels",
        "chunks",
        "claims",
        "jobs",
        "published",
        "quota_usage",
        "reference_videos",
        "slots",
        "style_dna",
    }
    assert set(tables_1) == expected
    assert tables_1 == tables_2
    assert hashlib.sha256(schema_path.read_bytes()).hexdigest() == before_sha

    total1, disabled1 = import_channels.import_channels("db/channels.seed.json", db=db, assert_all_disabled=True)
    total2, disabled2 = import_channels.import_channels("db/channels.seed.json", db=db, assert_all_disabled=True)
    assert (total1, disabled1) == (15, 15)
    assert (total2, disabled2) == (15, 15)

    si = db.execute("SELECT name, language, enabled, concept_json FROM channels WHERE slug = ?", ["nopenena-lowa"])[0]
    assert si["name"] == "නොපෙනෙන ලොව"
    assert si["language"] == "si"
    assert si["enabled"] == 0
    assert "Sinhala" in json.loads(si["concept_json"])["promise"]

    bad_seed = tmp_path / "bad.json"
    bad_seed.write_text("[]", encoding="utf-8")
    with pytest.raises(AssertionError, match="expected 15"):
        import_channels.import_channels(bad_seed, db=db)

    db.execute("UPDATE channels SET enabled = 1 WHERE slug = ?", ["the-quiet-standard"])
    with pytest.raises(AssertionError, match="enabled=0"):
        import_channels.import_channels("db/channels.seed.json", db=db, assert_all_disabled=True)
