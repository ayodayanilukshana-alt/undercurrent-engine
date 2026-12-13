"""Stage 2: Retrieval-grounded research from whitelisted public sources and claim ledger extraction."""
import datetime
import json
from urllib.parse import quote, urlparse
import jsonschema
import requests

from stages.common import (
    HTTP_HEADERS,
    HTTP_TIMEOUT,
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

ALLOWED_SUFFIXES = (".gov", ".edu", ".int")
ALLOWED_DOMAINS = {
    "en.wikipedia.org",
    "de.wikipedia.org",
    "es.wikipedia.org",
    "si.wikipedia.org",
    "www.wikidata.org",
    "wikidata.org",
    "commons.wikimedia.org",
    "api.nasa.gov",
    "www.nasa.gov",
    "www.archives.gov",
    "www.loc.gov",
    "www.si.edu",
    "www.britishmuseum.org",
    "www.iso.org",
    "www.ieee.org",
    "www.bipm.org",
    "www.ietf.org",
    "www.w3.org",
    "www.britannica.com",
    "data.worldbank.org",
    "www.un.org",
}


def is_whitelisted_url(url: str) -> bool:
    host = (urlparse(url).hostname or "").lower()
    if not host:
        return False
    return host in ALLOWED_DOMAINS or host.endswith(ALLOWED_SUFFIXES)


def _fetch_wikipedia_sources(query_terms: list[str], lang: str, max_pages: int = 5, timeout=HTTP_TIMEOUT) -> list[dict]:
    wiki_langs = [lang] if lang in ("en", "de", "es") else (["si", "en"] if lang == "si" else ["en"])
    found_pages: list[tuple[str, str]] = []
    seen_titles: set[str] = set()

    for wl in wiki_langs:
        for term in query_terms[:4]:
            try:
                r = requests.get(
                    f"https://{wl}.wikipedia.org/w/api.php",
                    params={"action": "query", "list": "search", "srsearch": term, "srlimit": 4, "format": "json"},
                    headers=HTTP_HEADERS,
                    timeout=timeout,
                )
                if r.status_code != 200:
                    continue
                for hit in (r.json().get("query") or {}).get("search") or []:
                    title = str(hit.get("title") or "")
                    if title and (wl, title) not in seen_titles:
                        seen_titles.add((wl, title))
                        found_pages.append((wl, title))
                        if len(found_pages) >= max_pages:
                            break
            except Exception:
                continue
            if len(found_pages) >= max_pages:
                break

    sources: list[dict] = []
    now_iso = datetime.datetime.now(datetime.timezone.utc).isoformat()
    for wl, title in found_pages[:max_pages]:
        url = f"https://{wl}.wikipedia.org/wiki/{quote(title.replace(' ', '_'))}"
        if not is_whitelisted_url(url):
            continue
        parts: list[str] = []
        # 1) Wikipedia REST summary
        try:
            sr = requests.get(
                f"https://{wl}.wikipedia.org/api/rest_v1/page/summary/{quote(title.replace(' ', '_'))}",
                headers=HTTP_HEADERS,
                timeout=timeout,
            )
            if sr.status_code == 200:
                sdata = sr.json()
                url = str(((sdata.get("content_urls") or {}).get("desktop") or {}).get("page") or url)
                if sdata.get("extract"):
                    parts.append(str(sdata["extract"]))
        except Exception:
            pass

        # 2) Full plain-text extract
        try:
            er = requests.get(
                f"https://{wl}.wikipedia.org/w/api.php",
                params={"action": "query", "prop": "extracts", "explaintext": 1, "titles": title, "format": "json"},
                headers=HTTP_HEADERS,
                timeout=timeout,
            )
            if er.status_code == 200:
                pages = ((er.json().get("query") or {}).get("pages") or {}).values()
                for p in pages:
                    ext = str(p.get("extract") or "").strip()
                    if ext and ext not in parts:
                        parts.append(ext)
        except Exception:
            pass

        combined = "\n\n".join(parts).strip()
        if combined:
            sources.append({
                "title": title,
                "url": url,
                "retrieved_at": now_iso,
                "text": combined[:4500],
            })
    return sources


def _fetch_wikidata_sources(query_terms: list[str], lang: str, timeout=HTTP_TIMEOUT) -> list[dict]:
    wl = lang if lang in ("en", "de", "es", "si") else "en"
    now_iso = datetime.datetime.now(datetime.timezone.utc).isoformat()
    entity_ids: list[str] = []
    for term in query_terms[:2]:
        try:
            r = requests.get(
                "https://www.wikidata.org/w/api.php",
                params={"action": "wbsearchentities", "search": term, "language": wl, "limit": 3, "format": "json"},
                headers=HTTP_HEADERS,
                timeout=timeout,
            )
            if r.status_code == 200:
                for item in r.json().get("search") or []:
                    eid = item.get("id")
                    if eid and eid not in entity_ids:
                        entity_ids.append(eid)
        except Exception:
            continue
    if not entity_ids:
        return []

    try:
        er = requests.get(
            "https://www.wikidata.org/w/api.php",
            params={"action": "wbgetentities", "ids": "|".join(entity_ids[:4]), "props": "labels|descriptions|claims", "languages": f"{wl}|en", "format": "json"},
            headers=HTTP_HEADERS,
            timeout=timeout,
        )
        if er.status_code != 200:
            return []
        entities = (er.json().get("entities") or {})
        lines = []
        for eid, ent in entities.items():
            labels = ent.get("labels") or {}
            descs = ent.get("descriptions") or {}
            label = ((labels.get(wl) or labels.get("en")) or {}).get("value", eid)
            desc = ((descs.get(wl) or descs.get("en")) or {}).get("value", "")
            claim_bits = []
            for pid, clist in list((ent.get("claims") or {}).items())[:10]:
                for c in clist[:2]:
                    dv = ((c.get("mainsnak") or {}).get("datavalue") or {})
                    val = dv.get("value")
                    if isinstance(val, dict):
                        val_str = val.get("time") or val.get("amount") or val.get("id") or val.get("text") or ""
                    else:
                        val_str = str(val or "")
                    if val_str:
                        claim_bits.append(f"{pid}={val_str}")
            lines.append(f"{eid} ({label}): {desc}. Facts: {', '.join(claim_bits)}")
        if lines:
            return [{
                "title": f"Wikidata facts: {', '.join(entity_ids[:4])}",
                "url": f"https://www.wikidata.org/wiki/{entity_ids[0]}",
                "retrieved_at": now_iso,
                "text": "\n".join(lines)[:3000],
            }]
    except Exception:
        return []
    return []


def fetch_sources(topic: dict, lang: str) -> list[dict]:
    """Retrieve and number whitelisted sources s1..sN for the chosen topic."""
    terms = [str(topic.get("topic") or "")] + [str(t) for t in (topic.get("search_terms") or [])]
    terms = [t for t in terms if t.strip()]
    raw_sources = _fetch_wikipedia_sources(terms, lang, max_pages=5) + _fetch_wikidata_sources(terms, lang)
    numbered = []
    for idx, src in enumerate(raw_sources, start=1):
        if is_whitelisted_url(src["url"]):
            numbered.append({"id": f"s{idx}", **src})
    return numbered


def _validate_ledger_response(raw, valid_source_ids: set[str], schema: dict) -> dict | None:
    try:
        data = parse_llm_json(raw)
    except Exception:
        return None
    if isinstance(data, list):
        data = {"claims": data}
    if not isinstance(data, dict) or not isinstance(data.get("claims"), list):
        return None

    try:
        jsonschema.validate(instance=data, schema=schema)
    except jsonschema.ValidationError:
        return None

    seen_ids: set[str] = set()
    for c in data["claims"]:
        if c["id"] in seen_ids:
            return None
        seen_ids.add(c["id"])
        if not set(c["source_ids"]) <= valid_source_ids:
            return None
    return data


def run(job: dict, ctx: StageContext) -> StageResult:
    if not job.get("topic_json"):
        raise ValueError("research stage requires topic_json")
    topic = json.loads(job["topic_json"]) if isinstance(job["topic_json"], str) else job["topic_json"]
    topic_hash = sha256_text(json.dumps(topic, sort_keys=True, ensure_ascii=False))
    loop_num = int((ctx.style_dna or {}).get("_verify_loop", 0)) if isinstance(ctx.style_dna, dict) else 0
    # Check job meta loop count from verify_report if present
    if artifact_exists(ctx, "verify_report.json"):
        try:
            vr = load_json_artifact(ctx, "verify_report.json")
            if isinstance(vr, dict):
                loop_num = int(vr.get("loop", 0))
        except Exception:
            pass

    if job.get("claim_ledger_key") and artifact_exists(ctx, "raw_ledger.json") and artifact_exists(ctx, "sources.json"):
        try:
            existing = load_json_artifact(ctx, "raw_ledger.json")
            if isinstance(existing, dict) and existing.get("topic_hash") == topic_hash and int(existing.get("loop", 0)) == loop_num:
                return StageResult(
                    next_state="verify",
                    keys={},
                    meta={"skipped": True, "builder_model": existing.get("builder_model")},
                )
        except Exception:
            pass

    lang = (ctx.channel.get("language") or "en").split("-")[0]
    sources = fetch_sources(topic, lang)
    ts_log(f"research: fetched {len(sources)} whitelisted source(s) for '{topic.get('topic', '')}'")
    if not sources:
        raise RuntimeError(f"No whitelisted sources retrieved for topic: {topic.get('topic')}")

    valid_source_ids = {s["id"] for s in sources}
    schema = load_schema("claim_ledger")
    compact_sources = [{"id": s["id"], "url": s["url"], "text": s["text"]} for s in sources]
    prompt = fill_prompt(
        load_prompt("research"),
        topic=topic["topic"],
        angle=topic["angle"],
        sources=compact_sources,
    )

    ledger_holder: dict = {}

    def validate(raw) -> bool:
        parsed = _validate_ledger_response(raw, valid_source_ids, schema)
        if not parsed:
            return False
        ledger_holder["value"] = parsed
        return True

    res = ctx.router.run("claim_extraction", prompt, validate=validate)
    ledger = ledger_holder["value"]
    ledger["builder_model"] = res["model"]
    ledger["topic_hash"] = topic_hash
    ledger["loop"] = loop_num

    save_json_artifact(ctx, job["id"], "sources", "sources.json", {"sources": sources})
    key = save_json_artifact(ctx, job["id"], "raw_ledger", "raw_ledger.json", ledger)
    return StageResult(
        next_state="verify",
        keys={"claim_ledger_key": key},
        meta={"builder_model": res["model"], "sources_count": len(sources), "claims_count": len(ledger["claims"])},
    )
