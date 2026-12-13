"""Tiny HTTP client for Turso (libSQL Hrana v2 pipeline API)."""
import os
import time
import requests


def normalize_turso_url(raw: str) -> str:
    """Convert libsql:// or wss:// Turso URLs to an https:// base URL."""
    u = (raw or "").strip().rstrip("/")
    if u.startswith("libsql://"):
        return "https://" + u[len("libsql://"):]
    if u.startswith("wss://"):
        return "https://" + u[len("wss://"):]
    if u and not u.startswith(("http://", "https://")):
        return "https://" + u
    return u


def _enc(val) -> dict:
    if val is None:
        return {"type": "null"}
    if isinstance(val, bool):
        return {"type": "integer", "value": "1" if val else "0"}
    if isinstance(val, int):
        return {"type": "integer", "value": str(val)}
    if isinstance(val, float):
        return {"type": "float", "value": float(val)}
    return {"type": "text", "value": str(val)}


def _dec(cell: dict):
    t = cell.get("type")
    if t == "null" or t is None:
        return None
    v = cell.get("value")
    if t == "integer":
        return int(v)
    if t == "float":
        return float(v)
    return v


def _parse_rows(res_obj: dict) -> list[dict]:
    cols = [c.get("name", f"c{i}") for i, c in enumerate(res_obj.get("cols") or [])]
    return [
        {cols[i]: _dec(row[i]) for i in range(min(len(cols), len(row)))}
        for row in (res_obj.get("rows") or [])
    ]


class TursoError(RuntimeError):
    """Raised when a Turso HTTP request or SQL statement fails."""


class TursoClient:
    """Parameterized Turso Hrana v2 HTTP client."""

    def __init__(self, url: str | None = None, token: str | None = None, timeout: float = 25.0):
        self.base_url = normalize_turso_url(url if url is not None else os.getenv("TURSO_URL", ""))
        self.token = (token if token is not None else os.getenv("TURSO_TOKEN", "")).strip()
        self.timeout = timeout
        if not self.base_url or not self.token:
            raise TursoError("TURSO_URL and TURSO_TOKEN must be configured")

    def batch(self, statements: list[tuple[str, list | tuple | None] | str]) -> list[list[dict]]:
        """Execute a sequence of SQL statements in a single Hrana pipeline request."""
        if not statements:
            return []
        reqs = []
        for entry in statements:
            if isinstance(entry, str):
                sql, args = entry, None
            else:
                sql, args = entry
            stmt: dict = {"sql": sql}
            if args:
                stmt["args"] = [_enc(a) for a in args]
            reqs.append({"type": "execute", "stmt": stmt})
        reqs.append({"type": "close"})

        headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json",
        }
        last_err: Exception | None = None
        for attempt in range(3):
            try:
                r = requests.post(
                    f"{self.base_url}/v2/pipeline",
                    headers=headers,
                    json={"requests": reqs},
                    timeout=self.timeout,
                )
                if 400 <= r.status_code < 500:
                    raise TursoError(f"Turso HTTP {r.status_code}: {r.text[:300]}")
                r.raise_for_status()
                data = r.json()
                results = data.get("results") or []
                out: list[list[dict]] = []
                for i in range(len(statements)):
                    item = results[i] if i < len(results) else {}
                    if item.get("type") == "error":
                        msg = (item.get("error") or {}).get("message", str(item))
                        raise TursoError(f"Turso SQL error #{i}: {msg}")
                    out.append(_parse_rows((item.get("response") or {}).get("result") or {}))
                return out
            except TursoError:
                raise
            except Exception as e:
                last_err = e
                if attempt < 2:
                    time.sleep(1.5 * (attempt + 1))
        raise TursoError(f"Turso batch failed after 3 attempts: {last_err}")

    def execute(self, sql: str, params: list | tuple | None = None) -> list[dict]:
        """Execute a single parameterized SQL statement and return rows as dicts."""
        res = self.batch([(sql, params)])
        return res[0] if res else []


def conn(url: str | None = None, token: str | None = None) -> TursoClient:
    """Return a configured TursoClient using env vars by default."""
    return TursoClient(url=url, token=token)
