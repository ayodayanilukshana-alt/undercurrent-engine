"""Idempotently initialize the Turso database from db/schema.sql without modifying schema.sql."""
from pathlib import Path
import re
import sys

try:
    from engine.turso import conn
except ImportError:
    from turso import conn

DEFAULT_SCHEMA = Path(__file__).resolve().parent.parent / "db" / "schema.sql"


def _strip_sql_comments(sql: str) -> str:
    """Remove -- line comments outside single-quoted string literals."""
    out = []
    i, n = 0, len(sql)
    in_str = False
    while i < n:
        ch = sql[i]
        if ch == "'":
            in_str = not in_str
            out.append(ch)
            i += 1
        elif not in_str and ch == "-" and i + 1 < n and sql[i + 1] == "-":
            while i < n and sql[i] != "\n":
                i += 1
        else:
            out.append(ch)
            i += 1
    return "".join(out)


def prepare_idempotent_statements(sql_text: str) -> tuple[list[str], list[str]]:
    """Split SQL into idempotent statements and return (statements, expected_tables)."""
    cleaned = _strip_sql_comments(sql_text)
    raw_stmts = [s.strip() for s in cleaned.split(";") if s.strip()]
    stmts: list[str] = []
    expected_tables: list[str] = []
    for s in raw_stmts:
        s = re.sub(r"\bCREATE\s+TABLE\s+(?!IF\s+NOT\s+EXISTS\b)", "CREATE TABLE IF NOT EXISTS ", s, flags=re.IGNORECASE)
        s = re.sub(r"\bCREATE\s+INDEX\s+(?!IF\s+NOT\s+EXISTS\b)", "CREATE INDEX IF NOT EXISTS ", s, flags=re.IGNORECASE)
        m = re.match(r"CREATE\s+TABLE\s+IF\s+NOT\s+EXISTS\s+([A-Za-z_][A-Za-z0-9_]*)", s, flags=re.IGNORECASE)
        if m:
            expected_tables.append(m.group(1))
        stmts.append(s)
    return stmts, expected_tables


def init_db(schema_path: str | Path = DEFAULT_SCHEMA, db=None) -> list[str]:
    """Apply schema.sql idempotently statement-by-statement and verify all tables exist."""
    path = Path(schema_path)
    stmts, expected_tables = prepare_idempotent_statements(path.read_text(encoding="utf-8"))
    db = db or conn()
    for stmt in stmts:
        db.execute(stmt)

    rows = db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name")
    actual_tables = sorted(r["name"] for r in rows)
    missing = [t for t in expected_tables if t not in actual_tables]
    if missing:
        raise RuntimeError(f"Missing expected tables after init_db: {missing}")
    return actual_tables


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    schema_path = Path(args[0]) if args else DEFAULT_SCHEMA
    tables = init_db(schema_path)
    print(f"init_db OK: {len(tables)} tables verified ({', '.join(tables)})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
