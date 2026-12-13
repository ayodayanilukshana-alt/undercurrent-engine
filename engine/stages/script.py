"""Stage 4: Documentary outline, narration script, and retention repair audit."""
import json
import re

try:
    from engine.claim_verifier import script_claims_covered
except ImportError:
    from claim_verifier import script_claims_covered

from stages.common import (
    StageContext,
    StageResult,
    artifact_exists,
    fill_prompt,
    load_json_artifact,
    load_prompt,
    parse_llm_json,
    save_json_artifact,
    sha256_text,
    ts_log,
)

MIN_WORDS = 1200
MAX_WORDS = 2250
VALID_EMOTIONS = {"calm", "curious", "tense", "wry", "awed", "grave"}


def count_spoken_words(sentences: list[dict]) -> int:
    total = 0
    for s in sentences:
        cleaned = re.sub(r"\[(beat|pause)\]", " ", str(s.get("text") or ""), flags=re.IGNORECASE)
        total += len([w for w in cleaned.split() if w.strip()])
    return total


def _validate_outline(raw) -> dict | None:
    try:
        data = parse_llm_json(raw)
    except Exception:
        return None
    if not isinstance(data, dict):
        return None
    if not data.get("title_working") or not isinstance(data.get("chapters"), list) or len(data["chapters"]) < 3:
        return None
    if not isinstance(data.get("loops"), list) or len(data["loops"]) < 1:
        return None
    return data


def _validate_sentences(raw, ledger: dict, *, min_words: int, max_words: int) -> list[dict] | None:
    try:
        data = parse_llm_json(raw)
    except Exception:
        return None
    if isinstance(data, dict):
        for k in ("sentences", "script", "lines"):
            if isinstance(data.get(k), list):
                data = data[k]
                break
    if not isinstance(data, list) or not data:
        return None

    seen_ids: set[str] = set()
    normalized: list[dict] = []
    for item in data:
        if not isinstance(item, dict):
            return None
        sid = str(item.get("id") or "").strip()
        text = str(item.get("text") or "").strip()
        if not sid or sid in seen_ids or not text:
            return None
        seen_ids.add(sid)
        factual = bool(item.get("factual"))
        claim_id = item.get("claim_id")
        if factual and not claim_id:
            return None
        emotion = str(item.get("emotion") or "calm").lower()
        if emotion not in VALID_EMOTIONS:
            emotion = "calm"
        normalized.append({
            "id": sid,
            "text": text,
            "factual": factual,
            "claim_id": claim_id if factual else None,
            "chapter": int(item.get("chapter") or 1),
            "emotion": emotion,
            "visual_hint": str(item.get("visual_hint") or "")[:120],
        })

    if script_claims_covered(normalized, ledger):
        return None
    wc = count_spoken_words(normalized)
    if not (min_words <= wc <= max_words):
        return None
    return normalized


def run(job: dict, ctx: StageContext) -> StageResult:
    if not job.get("topic_json"):
        raise ValueError("script stage requires topic_json")
    topic = json.loads(job["topic_json"]) if isinstance(job["topic_json"], str) else job["topic_json"]
    ledger = load_json_artifact(ctx, "ledger.json")
    ledger_hash = sha256_text(json.dumps(ledger.get("claims", []), sort_keys=True, ensure_ascii=False))

    if job.get("script_key") and artifact_exists(ctx, "script.json"):
        try:
            existing = load_json_artifact(ctx, "script.json")
            if isinstance(existing, dict) and existing.get("ledger_hash") == ledger_hash:
                return StageResult(
                    next_state="tts",
                    keys={},
                    meta={"skipped": True, "word_count": existing.get("word_count", 0)},
                )
        except Exception:
            pass

    channel = ctx.channel
    concept = channel.get("concept_json")
    if isinstance(concept, str):
        concept = json.loads(concept)
    voice_rules = str(concept.get("voice") or "calm, precise, dry wit, never hype.")
    lang = str(channel.get("language") or "en")

    target_minutes = max(8, min(15, int(round(float(topic.get("target_minutes") or 10)))))
    target_words = target_minutes * 150

    ledger_summary = [
        {"id": c["id"], "type": c.get("type"), "text": c["text"]}
        for c in ledger["claims"]
    ]

    # 1. Outline
    outline_prompt = fill_prompt(
        load_prompt("outline"),
        target_minutes=target_minutes,
        channel_name=channel["name"],
        ledger_summary=ledger_summary,
        voice_rules=voice_rules,
        interrupt_s=45,
    )
    outline_holder: dict = {}

    def val_outline(raw) -> bool:
        parsed = _validate_outline(raw)
        if not parsed:
            return False
        outline_holder["value"] = parsed
        return True

    res_outline = ctx.router.run("script_outline", outline_prompt, validate=val_outline)
    outline = outline_holder["value"]
    ts_log(f"script: outline ready ({len(outline['chapters'])} chapters, target_words={target_words})")

    # 2. Draft
    draft_prompt = fill_prompt(
        load_prompt("script"),
        outline=outline,
        ledger=ledger_summary,
        voice_rules=voice_rules,
        language=lang,
        target_words=target_words,
    )
    draft_holder: dict = {}

    def val_draft(raw) -> bool:
        parsed = _validate_sentences(raw, ledger, min_words=900, max_words=2600)
        if not parsed:
            return False
        draft_holder["value"] = parsed
        return True

    res_draft = ctx.router.run("script_draft", draft_prompt, validate=val_draft)
    draft_sentences = draft_holder["value"]
    ts_log(f"script: draft ready ({len(draft_sentences)} sentences, {count_spoken_words(draft_sentences)} words)")

    # 3. Retention repair
    repair_prompt = (
        load_prompt("script_repair").strip()
        + "\n\nTARGET_WORDS: "
        + f"{target_words} (must stay between {MIN_WORDS} and {MAX_WORDS} words)\n"
        + "VALID_LEDGER_IDS: "
        + json.dumps([c["id"] for c in ledger["claims"]])
        + "\nSCRIPT: "
        + json.dumps(draft_sentences, ensure_ascii=False)
    )
    repaired_holder: dict = {}

    def val_repair(raw) -> bool:
        parsed = _validate_sentences(raw, ledger, min_words=MIN_WORDS, max_words=MAX_WORDS)
        if not parsed:
            return False
        repaired_holder["value"] = parsed
        return True

    res_repair = ctx.router.run("script_draft", repair_prompt, validate=val_repair)
    final_sentences = repaired_holder["value"]
    wc = count_spoken_words(final_sentences)

    script_doc = {
        "title": outline["title_working"],
        "language": lang,
        "target_minutes": target_minutes,
        "word_count": wc,
        "ledger_hash": ledger_hash,
        "outline": outline,
        "sentences": final_sentences,
        "models": {
            "outline": res_outline["model"],
            "draft": res_draft["model"],
            "repair": res_repair["model"],
        },
    }
    script_key = save_json_artifact(ctx, job["id"], "script", "script.json", script_doc)
    return StageResult(
        next_state="tts",
        keys={"script_key": script_key},
        meta={"word_count": wc, "title": outline["title_working"]},
    )
