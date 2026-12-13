"""Stage 4: Documentary outline, chapter-by-chapter narration script, and retention repair audit."""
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

MIN_WORDS = 1150
MAX_WORDS = 2400
MIN_CHAPTER_WORDS = 140
VALID_EMOTIONS = {"calm", "curious", "tense", "wry", "awed", "grave"}


def count_spoken_words(sentences: list[dict]) -> int:
    total = 0
    for s in sentences:
        cleaned = re.sub(r"\[(beat|pause)\]", " ", str(s.get("text") or ""), flags=re.IGNORECASE)
        total += len([w for w in cleaned.split() if w.strip()])
    return total


def _validate_outline(raw) -> dict:
    try:
        data = parse_llm_json(raw)
    except Exception as exc:
        raise ValueError(f"outline_json_error:{str(exc)[:100]}") from exc
    if not isinstance(data, dict):
        raise ValueError("outline_not_dict")
    if not data.get("title_working") or not isinstance(data.get("chapters"), list) or len(data["chapters"]) < 3:
        raise ValueError(f"outline_missing_chapters:{len(data.get('chapters') or [])}")
    if not isinstance(data.get("loops"), list) or len(data["loops"]) < 1:
        raise ValueError("outline_missing_loops")
    return data


def _validate_sentences(
    raw,
    ledger: dict,
    *,
    min_words: int,
    max_words: int,
    default_chapter: int | None = None,
) -> list[dict]:
    try:
        data = parse_llm_json(raw)
    except Exception as exc:
        raise ValueError(f"json_parse_error:{str(exc)[:100]}") from exc
    if isinstance(data, dict):
        for k in ("sentences", "script", "lines"):
            if isinstance(data.get(k), list):
                data = data[k]
                break
    if not isinstance(data, list) or not data:
        raise ValueError("empty_or_non_list_script")

    seen_ids: set[str] = set()
    normalized: list[dict] = []
    for idx, item in enumerate(data):
        if not isinstance(item, dict):
            raise ValueError(f"sentence_{idx}_not_dict")
        sid = str(item.get("id") or "").strip() or f"tmp_{idx + 1:03d}"
        while sid in seen_ids:
            sid = f"{sid}_{idx}"
        text = str(item.get("text") or "").strip()
        if not text:
            raise ValueError(f"empty_text:{sid}")
        seen_ids.add(sid)
        factual = bool(item.get("factual"))
        claim_id = item.get("claim_id")
        if factual and not claim_id:
            raise ValueError(f"factual_missing_claim_id:{sid}")
        emotion = str(item.get("emotion") or "calm").lower()
        if emotion not in VALID_EMOTIONS:
            emotion = "calm"
        ch_num = default_chapter if default_chapter is not None else int(item.get("chapter") or 1)
        normalized.append({
            "id": sid,
            "text": text,
            "factual": factual,
            "claim_id": claim_id if factual else None,
            "chapter": ch_num,
            "emotion": emotion,
            "visual_hint": str(item.get("visual_hint") or "")[:120],
        })

    uncovered = script_claims_covered(normalized, ledger)
    if uncovered:
        raise ValueError(f"unverified_claim_ids:{uncovered[:5]}")
    wc = count_spoken_words(normalized)
    if not (min_words <= wc <= max_words):
        raise ValueError(f"word_count={wc}_outside_{min_words}..{max_words}")
    return normalized


def _renumber_sentences(sentences: list[dict]) -> list[dict]:
    """Assign clean sequential n001, n002, ... IDs after merging chapters."""
    return [{**s, "id": f"n{idx:03d}"} for idx, s in enumerate(sentences, start=1)]


def _split_long_text(text: str, max_words: int = 26) -> list[str]:
    words = [w for w in text.split() if w]
    if len(words) <= max_words:
        return [text]
    candidates = [m.start() + 1 for m in re.finditer(r"[;—:,.]", text)]
    mid = len(text) // 2
    candidates.sort(key=lambda pos: abs(pos - mid))
    for pos in candidates:
        left = text[:pos].strip()
        right = text[pos:].strip()
        if len(left.split()) >= 4 and len(right.split()) >= 4:
            return [left, right]
    return [text]


def cleanup_sentences(sentences: list[dict], ledger: dict) -> list[dict]:
    """Deterministic cleanup fallback when LLM script_repair is unavailable."""
    valid_ids = {c["id"] for c in ledger.get("claims", [])}
    out: list[dict] = []
    seen: set[str] = set()
    for s in sentences:
        item = dict(s)
        if item.get("factual") and item.get("claim_id") not in valid_ids:
            item["factual"] = False
            item["claim_id"] = None
        chunks = _split_long_text(str(item.get("text") or ""), max_words=26)
        base_id = str(item.get("id") or "n")
        for idx, chunk in enumerate(chunks):
            new_id = base_id if idx == 0 else f"{base_id}{chr(ord('a') + idx - 1)}"
            while new_id in seen:
                new_id += "x"
            seen.add(new_id)
            out.append({**item, "id": new_id, "text": chunk})
    return out


def _select_chapter_claims(ch: dict, ledger_summary: list[dict], ch_idx: int, total_chapters: int) -> list[dict]:
    by_id = {c["id"]: c for c in ledger_summary}
    picked: list[dict] = []
    seen: set[str] = set()
    for cid in ch.get("claim_ids") or []:
        if cid in by_id and cid not in seen:
            picked.append(by_id[cid])
            seen.add(cid)
    # Also ensure an even slice of ledger claims so each chapter has rich factual material
    n = len(ledger_summary)
    if n > 0 and total_chapters > 0:
        span = max(6, (n + total_chapters - 1) // total_chapters)
        start = min(max(0, ch_idx * span), max(0, n - span))
        for c in ledger_summary[start : start + span]:
            if c["id"] not in seen:
                picked.append(c)
                seen.add(c["id"])
    return picked


def _build_chapter_prompt(
    script_tmpl: str,
    *,
    chapter: dict,
    ch_idx: int,
    total_chapters: int,
    assigned_claims: list[dict],
    ledger_index: list[dict],
    prev_tail: list[dict],
    voice_rules: str,
    lang: str,
    chapter_target_words: int,
    extra_note: str = "",
) -> str:
    base = fill_prompt(
        script_tmpl,
        outline=chapter,
        ledger=assigned_claims,
        voice_rules=voice_rules,
        language=lang,
        target_words=chapter_target_words,
    )
    prev_text = [s.get("text", "") for s in prev_tail[-2:]] if prev_tail else []
    chapter_header = (
        f"\nCHAPTER_SCOPE: Chapter {ch_idx + 1} of {total_chapters} "
        f"(write ONLY this chapter, aiming for {chapter_target_words} spoken words; minimum {MIN_CHAPTER_WORDS} words).\n"
        f"CHAPTER_NUMBER: {chapter.get('n', ch_idx + 1)}\n"
        f"PREVIOUS_CHAPTER_LAST_2_SENTENCES: {json.dumps(prev_text, ensure_ascii=False)}\n"
        f"FULL_LEDGER_INDEX: {json.dumps(ledger_index, ensure_ascii=False)}\n"
    )
    if extra_note:
        chapter_header += f"EXPANSION_NOTE: {extra_note}\n"
    return base + chapter_header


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
    target_words = max(1250, target_minutes * 150)
    min_words = MIN_WORDS
    max_words = max(MAX_WORDS, int(round(target_words * 1.25)))

    ledger_summary = [
        {"id": c["id"], "type": c.get("type"), "text": c["text"]}
        for c in ledger["claims"]
    ]
    ledger_index = [{"id": c["id"], "text": c["text"][:140]} for c in ledger["claims"]]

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
        outline_holder["value"] = _validate_outline(raw)
        return True

    res_outline = ctx.router.run("script_outline", outline_prompt, validate=val_outline)
    outline = outline_holder["value"]
    chapters = list(outline["chapters"])
    ts_log(f"script: outline ready ({len(chapters)} chapters, target_words={target_words})")

    # 2. Chapter-by-chapter script draft (eliminates single-call LLM brevity bias)
    script_tmpl = load_prompt("script")
    chapter_target_words = max(220, int(round(target_words / len(chapters))))
    chapter_slices: list[list[dict]] = []
    draft_models: list[str] = []

    for ch_idx, ch in enumerate(chapters):
        ch_num = int(ch.get("n") or (ch_idx + 1))
        assigned = _select_chapter_claims(ch, ledger_summary, ch_idx, len(chapters))
        prev_tail = chapter_slices[-1][-2:] if chapter_slices else []
        ch_prompt = _build_chapter_prompt(
            script_tmpl,
            chapter=ch,
            ch_idx=ch_idx,
            total_chapters=len(chapters),
            assigned_claims=assigned,
            ledger_index=ledger_index,
            prev_tail=prev_tail,
            voice_rules=voice_rules,
            lang=lang,
            chapter_target_words=chapter_target_words,
        )
        ch_max_words = max(650, int(chapter_target_words * 2.4))
        ch_holder: dict = {}

        def _val_ch(raw, _ch=ch_num, _maxw=ch_max_words) -> bool:
            ch_holder["sents"] = _validate_sentences(
                raw,
                ledger,
                min_words=MIN_CHAPTER_WORDS,
                max_words=_maxw,
                default_chapter=_ch,
            )
            return True

        res_ch = ctx.router.run("script_draft", ch_prompt, validate=_val_ch)
        ch_sents = ch_holder["sents"]
        chapter_slices.append(ch_sents)
        draft_models.append(res_ch["model"])
        ts_log(
            f"script: chapter {ch_idx + 1}/{len(chapters)} drafted "
            f"({len(ch_sents)} sentences, {count_spoken_words(ch_sents)} words via {res_ch['model']})"
        )

    merged = _renumber_sentences([s for sl in chapter_slices for s in sl])
    wc = count_spoken_words(merged)

    # 3. Targeted expansion pass on the 2 shortest chapters if still below 1,150 words
    if wc < MIN_WORDS and chapter_slices:
        used_cids = {s.get("claim_id") for s in merged if s.get("claim_id")}
        unused_claims = [c for c in ledger_summary if c["id"] not in used_cids] or ledger_summary[:12]
        shortest = sorted(range(len(chapter_slices)), key=lambda idx: count_spoken_words(chapter_slices[idx]))[:2]
        ts_log(f"script: total word_count={wc} < {MIN_WORDS}; expanding shortest chapters {[i + 1 for i in shortest]}")

        for ch_idx in shortest:
            ch = chapters[ch_idx]
            ch_num = int(ch.get("n") or (ch_idx + 1))
            cur_words = count_spoken_words(chapter_slices[ch_idx])
            exp_target = max(cur_words + 180, chapter_target_words + 120)
            exp_min = cur_words + 90
            prev_tail = chapter_slices[ch_idx - 1][-2:] if ch_idx > 0 else []
            exp_prompt = _build_chapter_prompt(
                script_tmpl,
                chapter=ch,
                ch_idx=ch_idx,
                total_chapters=len(chapters),
                assigned_claims=unused_claims[:12] + _select_chapter_claims(ch, ledger_summary, ch_idx, len(chapters)),
                ledger_index=ledger_index,
                prev_tail=prev_tail,
                voice_rules=voice_rules,
                lang=lang,
                chapter_target_words=exp_target,
                extra_note=f"Expand this chapter with deeper concrete detail from the unused verified claims so this chapter reaches ~{exp_target} words.",
            )
            exp_holder: dict = {}

            def _val_exp(raw, _ch=ch_num, _minw=exp_min) -> bool:
                exp_holder["sents"] = _validate_sentences(
                    raw,
                    ledger,
                    min_words=_minw,
                    max_words=max(750, exp_target * 2),
                    default_chapter=_ch,
                )
                return True

            try:
                res_exp = ctx.router.run("script_draft", exp_prompt, validate=_val_exp)
                chapter_slices[ch_idx] = exp_holder["sents"]
                draft_models.append(res_exp["model"])
                ts_log(f"script: expanded chapter {ch_idx + 1} -> {count_spoken_words(chapter_slices[ch_idx])} words")
            except Exception as exc:
                ts_log(f"[WARN] script expansion on chapter {ch_idx + 1} skipped ({str(exc)[:140]})")

        merged = _renumber_sentences([s for sl in chapter_slices for s in sl])
        wc = count_spoken_words(merged)

    ts_log(f"script: merged chapters total={wc} words ({len(merged)} sentences)")

    # 4. Lightweight non-fatal retention repair
    repair_prompt = (
        load_prompt("script_repair").strip()
        + "\n\nTARGET_WORDS: "
        + f"{wc} (must stay between {min_words} and {max_words} words)\n"
        + "VALID_LEDGER_IDS: "
        + json.dumps([c["id"] for c in ledger["claims"]])
        + "\nSCRIPT: "
        + json.dumps(merged, ensure_ascii=False)
    )
    repaired_holder: dict = {}

    def val_repair(raw) -> bool:
        repaired_holder["value"] = _validate_sentences(raw, ledger, min_words=min_words, max_words=max_words)
        return True

    try:
        res_repair = ctx.router.run("script_draft", repair_prompt, validate=val_repair)
        final_sentences = _renumber_sentences(repaired_holder["value"])
        repair_model = res_repair["model"]
    except Exception as exc:
        ts_log(f"[WARN] script_repair failed ({str(exc)[:180]}); keeping validated script_draft")
        final_sentences = cleanup_sentences(merged, ledger)
        repair_model = "deterministic_fallback"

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
            "draft": draft_models[0] if len(set(draft_models)) == 1 else ",".join(sorted(set(draft_models))),
            "repair": repair_model,
        },
    }
    script_key = save_json_artifact(ctx, job["id"], "script", "script.json", script_doc)
    return StageResult(
        next_state="tts",
        keys={"script_key": script_key},
        meta={"word_count": wc, "title": outline["title_working"], "repair_model": repair_model},
    )
