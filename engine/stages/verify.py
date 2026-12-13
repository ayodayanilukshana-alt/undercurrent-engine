"""Stage 3: Deterministic claim_verifier gate + independent LLM claim verification."""
import json
import jsonschema

try:
    from engine.claim_verifier import check_claim, verify_ledger
except ImportError:
    from claim_verifier import check_claim, verify_ledger

from stages.common import (
    StageContext,
    StageResult,
    artifact_exists,
    fill_prompt,
    load_json_artifact,
    load_prompt,
    load_schema,
    parse_llm_json,
    save_json_artifact,
    sha256_text,
    ts_log,
)

MAX_VERIFY_LOOPS = 2


def _validate_verdicts(raw, expected_ids: set[str]) -> list[dict] | None:
    try:
        data = parse_llm_json(raw)
    except Exception:
        return None
    if isinstance(data, dict):
        for k in ("verdicts", "results", "claims"):
            if isinstance(data.get(k), list):
                data = data[k]
                break
    if not isinstance(data, list):
        return None

    allowed = {"supported", "partially", "unsupported", "contradicted"}
    by_id: dict[str, dict] = {}
    for item in data:
        if not isinstance(item, dict):
            return None
        cid = item.get("id")
        verdict = item.get("verdict")
        if cid not in expected_ids or verdict not in allowed:
            return None
        by_id[cid] = item
    if set(by_id.keys()) != expected_ids:
        return None
    return [by_id[cid] for cid in expected_ids]


def _save_claims_to_db(db, job_id: str, claims: list[dict], statuses: dict[str, dict]) -> None:
    if not db:
        return
    stmts = [("DELETE FROM claims WHERE job_id = ?", [job_id])]
    for c in claims:
        st = statuses.get(c["id"], {})
        stmts.append(
            (
                "INSERT INTO claims(job_id, id, text, type, source_ids, status, issues) VALUES(?,?,?,?,?,?,?)",
                [
                    job_id,
                    c["id"],
                    c["text"],
                    c.get("type"),
                    json.dumps(c["source_ids"]),
                    st.get("status", "pass"),
                    json.dumps(st.get("issues", []), ensure_ascii=False),
                ],
            )
        )
    db.batch(stmts)


def run(job: dict, ctx: StageContext) -> StageResult:
    raw_ledger = load_json_artifact(ctx, "raw_ledger.json")
    sources_doc = load_json_artifact(ctx, "sources.json")
    sources_list = sources_doc["sources"] if isinstance(sources_doc, dict) else sources_doc
    sources_by_id = {s["id"]: s for s in sources_list}

    raw_hash = sha256_text(json.dumps(raw_ledger.get("claims", []), sort_keys=True, ensure_ascii=False))
    if str(job.get("claim_ledger_key") or "").endswith("/ledger.json") and artifact_exists(ctx, "ledger.json"):
        try:
            existing = load_json_artifact(ctx, "ledger.json")
            if isinstance(existing, dict) and existing.get("raw_hash") == raw_hash:
                return StageResult(next_state="script", keys={}, meta={"skipped": True, "claims": len(existing.get("claims", []))})
        except Exception:
            pass

    loop_num = int(raw_ledger.get("loop", 0))
    code_gate = verify_ledger(raw_ledger, sources_by_id)
    ts_log(
        f"verify: code_gate={code_gate['gate']} pass_ratio={code_gate['pass_ratio']} "
        f"rejected={len(code_gate['rejected'])} claims={len(raw_ledger.get('claims', []))}"
    )
    if code_gate["gate"] != "pass":
        next_loop = loop_num + 1
        save_json_artifact(
            ctx,
            job["id"],
            "verify_report",
            "verify_report.json",
            {"loop": next_loop, "stage": "code_gate", "code_gate": code_gate},
        )
        if next_loop <= MAX_VERIFY_LOOPS:
            return StageResult(
                next_state="research",
                keys={},
                meta={"loop_back": True, "loop": next_loop, "code_gate": code_gate},
            )
        raise RuntimeError(
            f"Claim verifier code gate failed after {loop_num} retries: "
            f"pass_ratio={code_gate['pass_ratio']} rejected={code_gate['rejected'][:10]}"
        )

    builder_model = raw_ledger.get("builder_model")
    exclude = {builder_model} if builder_model else None
    prompt_tpl = load_prompt("verify")

    # Verify in batches of up to 40 claims to keep JSON output reliable
    claims = list(raw_ledger["claims"])
    verdicts_by_id: dict[str, dict] = {}
    verifier_models: list[str] = []
    for i in range(0, len(claims), 40):
        batch = claims[i : i + 40]
        payload = [
            {
                "id": c["id"],
                "text": c["text"],
                "type": c.get("type"),
                "sources": [
                    {"id": sid, "url": sources_by_id[sid]["url"], "text": sources_by_id[sid]["text"]}
                    for sid in c["source_ids"]
                    if sid in sources_by_id
                ],
            }
            for c in batch
        ]
        prompt = fill_prompt(prompt_tpl, payload=payload)
        expected_ids = {c["id"] for c in batch}
        holder: dict = {}

        def validate(raw, _exp=expected_ids, _h=holder) -> bool:
            parsed = _validate_verdicts(raw, _exp)
            if not parsed:
                return False
            _h["value"] = parsed
            return True

        res = ctx.router.run("claim_verification", prompt, validate=validate, exclude_models=exclude)
        verifier_models.append(res["model"])
        for v in holder["value"]:
            verdicts_by_id[v["id"]] = v

    surviving: list[dict] = []
    status_map: dict[str, dict] = {}
    for c in claims:
        v = verdicts_by_id[c["id"]]
        verdict = v["verdict"]
        if verdict == "supported":
            surviving.append(c)
            status_map[c["id"]] = {"status": "pass", "issues": []}
        elif verdict == "partially":
            fix_text = str(v.get("fix") or "").strip()
            if not fix_text:
                status_map[c["id"]] = {"status": "reject", "issues": ["partially_without_fix"]}
                continue
            fixed = {**c, "text": fix_text}
            recheck = check_claim(fixed, sources_by_id)
            if recheck["status"] == "pass":
                surviving.append(fixed)
                status_map[c["id"]] = {"status": "pass", "issues": [f"fixed:{v.get('note', '')}"]}
            else:
                status_map[c["id"]] = {"status": "reject", "issues": recheck["issues"]}
        else:
            status_map[c["id"]] = {"status": "reject", "issues": [verdict]}

    surviving_doc = {"claims": surviving}
    schema = load_schema("claim_ledger")
    try:
        jsonschema.validate(instance=surviving_doc, schema=schema)
    except jsonschema.ValidationError as exc:
        next_loop = loop_num + 1
        save_json_artifact(
            ctx,
            job["id"],
            "verify_report",
            "verify_report.json",
            {"loop": next_loop, "stage": "post_verify", "surviving_count": len(surviving), "error": exc.message},
        )
        if next_loop <= MAX_VERIFY_LOOPS:
            return StageResult(
                next_state="research",
                keys={},
                meta={"loop_back": True, "loop": next_loop, "surviving_count": len(surviving)},
            )
        raise RuntimeError(f"Surviving claim ledger invalid ({len(surviving)} claims): {exc.message}") from exc

    _save_claims_to_db(ctx.db, job["id"], claims, status_map)
    final_ledger = {
        "claims": surviving,
        "builder_model": builder_model,
        "verifier_model": verifier_models[0] if verifier_models else "",
        "pass_ratio": code_gate["pass_ratio"],
        "raw_count": len(claims),
        "surviving_count": len(surviving),
        "raw_hash": raw_hash,
    }
    save_json_artifact(
        ctx,
        job["id"],
        "verify_report",
        "verify_report.json",
        {
            "loop": loop_num,
            "code_gate": code_gate,
            "verifier_models": verifier_models,
            "raw_count": len(claims),
            "surviving_count": len(surviving),
        },
    )
    ledger_key = save_json_artifact(ctx, job["id"], "ledger", "ledger.json", final_ledger)
    return StageResult(
        next_state="script",
        keys={"claim_ledger_key": ledger_key},
        meta={
            "pass_ratio": code_gate["pass_ratio"],
            "raw_count": len(claims),
            "surviving_count": len(surviving),
            "verifier_model": verifier_models[0] if verifier_models else "",
        },
    )
