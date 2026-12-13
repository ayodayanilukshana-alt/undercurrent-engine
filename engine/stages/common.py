"""Shared stage contract, prompt loader, storage helpers, and HTTP defaults."""
from dataclasses import dataclass, field
import datetime
import hashlib
import json
from pathlib import Path
import re
import uuid

try:
    from engine.llm_router import extract_json
except ImportError:
    from llm_router import extract_json

PROMPTS_DIR = Path(__file__).resolve().parent.parent / "prompts"
SCHEMAS_DIR = Path(__file__).resolve().parent.parent.parent / "schemas"

HTTP_HEADERS = {
    "User-Agent": "UndercurrentFactory/1.0 (https://github.com/undercurrent-engine; educational documentary research)"
}
HTTP_TIMEOUT = (10, 30)


def ts_log(msg: str) -> None:
    ts = datetime.datetime.now(datetime.timezone.utc).strftime("%H:%M:%S")
    print(f"[{ts}Z] {msg}", flush=True)


@dataclass
class StageResult:
    next_state: str
    keys: dict = field(default_factory=dict)
    meta: dict = field(default_factory=dict)


@dataclass
class StageContext:
    db: object
    storage: object
    router: object
    channel: dict
    style_dna: dict | None = None
    work_dir: Path = Path("work")
    job_tag: str = ""
    mode: str = "zero_spend"


def load_prompt(name: str) -> str:
    return (PROMPTS_DIR / f"{name}.txt").read_text(encoding="utf-8")


def fill_prompt(template: str, **values) -> str:
    """Substitute only explicit {key} placeholders without touching JSON brace literals."""
    out = template
    for k, v in values.items():
        val = json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else str(v)
        out = out.replace("{" + k + "}", val)
    return out


def load_schema(name: str) -> dict:
    return json.loads((SCHEMAS_DIR / f"{name}.schema.json").read_text(encoding="utf-8"))


def parse_llm_json(raw):
    return extract_json(raw)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_text(text: str) -> str:
    return sha256_bytes(text.encode("utf-8"))


def save_json_artifact(ctx: StageContext, job_id: str, kind: str, filename: str, payload: dict | list) -> str:
    """Write JSON locally under ctx.work_dir, upload to storage, and record in Turso assets."""
    ctx.work_dir.mkdir(parents=True, exist_ok=True)
    local_path = ctx.work_dir / filename
    raw_bytes = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
    local_path.write_bytes(raw_bytes)
    ctx.storage.put(ctx.job_tag, filename, local_path)
    storage_key = f"{ctx.job_tag}/{filename}"
    record_asset(ctx, job_id, kind, storage_key, len(raw_bytes), sha256_bytes(raw_bytes))
    return storage_key


def save_file_artifact(ctx: StageContext, job_id: str, kind: str, filename: str, local_path: Path) -> str:
    """Upload an existing local file to storage and record it in Turso assets."""
    ctx.storage.put(ctx.job_tag, filename, local_path)
    data = local_path.read_bytes()
    storage_key = f"{ctx.job_tag}/{filename}"
    record_asset(ctx, job_id, kind, storage_key, len(data), sha256_bytes(data))
    return storage_key


def load_json_artifact(ctx: StageContext, filename: str) -> dict | list:
    """Load JSON artifact from local work_dir cache or download from storage."""
    local_path = ctx.work_dir / filename
    if not local_path.is_file():
        ctx.work_dir.mkdir(parents=True, exist_ok=True)
        ctx.storage.download(ctx.job_tag, filename, local_path)
    return json.loads(local_path.read_text(encoding="utf-8"))


def artifact_exists(ctx: StageContext, filename: str) -> bool:
    local_path = ctx.work_dir / filename
    if local_path.is_file():
        return True
    try:
        ctx.storage.get_signed_url(ctx.job_tag, filename)
        return True
    except Exception:
        return False


def load_ts_style_dna(slug: str) -> dict | None:
    """Parse starter StyleDNA object literal from remotion/src/themes/<slug>.ts if present."""
    themes_dir = SCHEMAS_DIR.parent / "remotion" / "src" / "themes"
    ts_path = themes_dir / f"{slug}.ts"
    if not ts_path.is_file():
        return None
    raw = ts_path.read_text(encoding="utf-8")
    m = re.search(r"export const \w+\s*:\s*StyleDNA\s*=\s*(\{.*\});", raw, re.S)
    if not m:
        return None
    obj_src = m.group(1)
    obj_src = re.sub(r'([{\s,])([A-Za-z_][A-Za-z0-9_]*)\s*:', r'\1"\2":', obj_src)
    obj_src = re.sub(r",\s*([}\]])", r"\1", obj_src)
    return json.loads(obj_src)


def resolve_style_dna(db, channel: dict, explicit: dict | None = None) -> dict:
    """Return approved Turso style_dna if linked, else starter theme from remotion/src/themes/."""
    if isinstance(explicit, dict) and explicit.get("palette"):
        return explicit
    if db and channel.get("style_dna_id"):
        rows = db.execute("SELECT dna_json FROM style_dna WHERE id = ?", [channel["style_dna_id"]])
        if rows:
            raw = rows[0].get("dna_json")
            if raw:
                return json.loads(raw) if isinstance(raw, str) else raw
    slug = str(channel.get("slug") or "the-quiet-standard")
    return load_ts_style_dna(slug) or load_ts_style_dna("the-quiet-standard") or {}


def record_asset(ctx: StageContext, job_id: str, kind: str, storage_key: str, nbytes: int, digest: str) -> None:
    if not ctx.db:
        return
    ctx.db.execute(
        "INSERT OR REPLACE INTO assets(id, job_id, kind, storage, storage_key, bytes, sha256) VALUES(?,?,?,?,?,?,?)",
        [f"{job_id}:{kind}", job_id, kind, "github_releases", storage_key, nbytes, digest],
    )
