"""Validate and import the 15 UNDERCURRENT channel cards into Turso."""
import argparse
import json
from pathlib import Path
import sys
import uuid

try:
    from engine.turso import conn
except ImportError:
    from turso import conn

DEFAULT_SEED = Path(__file__).resolve().parent.parent / "db" / "channels.seed.json"
REQUIRED_KEYS = {"slug", "name", "language", "concept_json"}


def import_channels(
    seed_path: str | Path = DEFAULT_SEED,
    db=None,
    assert_all_disabled: bool = False,
) -> tuple[int, int]:
    """Load 15 channel cards idempotently with enabled=0 and return (total_count, enabled_0_count)."""
    cards = json.loads(Path(seed_path).read_text(encoding="utf-8"))
    assert isinstance(cards, list) and len(cards) == 15, f"expected 15 channel cards, got {len(cards)}"

    statements = []
    for c in cards:
        assert REQUIRED_KEYS <= c.keys(), f"channel card missing required keys: {c.get('slug')}"
        statements.append(
            (
                "INSERT INTO channels(id,slug,name,language,concept_json,enabled,publish_cron) "
                "VALUES(?,?,?,?,?,0,?) ON CONFLICT(slug) DO NOTHING",
                [
                    str(uuid.uuid4()),
                    c["slug"],
                    c["name"],
                    c["language"],
                    json.dumps(c["concept_json"], ensure_ascii=False),
                    c.get("publish_cron", "0 14 * * 2"),
                ],
            )
        )

    db = db or conn()
    db.batch(statements)

    total = int(db.execute("SELECT count(*) AS cnt FROM channels")[0]["cnt"])
    disabled = int(db.execute("SELECT count(*) AS cnt FROM channels WHERE enabled = 0")[0]["cnt"])
    assert total == 15, f"expected 15 channels in database, got {total}"
    if assert_all_disabled:
        assert disabled == 15, f"expected all 15 channels to have enabled=0, got {disabled}"
    return total, disabled


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Import 15 channel cards into Turso.")
    parser.add_argument("seed_path", nargs="?", default=str(DEFAULT_SEED), help="Path to channels.seed.json")
    parser.add_argument("--assert-all-disabled", action="store_true", help="Assert all 15 channels have enabled=0")
    ns = parser.parse_args(argv)
    total, disabled = import_channels(ns.seed_path, assert_all_disabled=ns.assert_all_disabled)
    print(f"imported channels: total={total} enabled_0={disabled}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
