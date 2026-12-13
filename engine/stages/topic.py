"""Stage 1: Evergreen Topic + Angle selection from public feeds and channel concept."""
import datetime
import json
import re
import requests

from stages.common import HTTP_HEADERS, HTTP_TIMEOUT, StageContext, StageResult, fill_prompt, load_prompt, parse_llm_json, ts_log


def _extract_search_seeds(channel: dict) -> list[str]:
    concept = channel.get("concept_json")
    if isinstance(concept, str):
        concept = json.loads(concept)
    text = " ".join(
        str(concept.get(k, "")) for k in ("promise", "signature_format", "sources_preferred", "viewer")
    )
    words = re.findall(r"[A-Za-z]{4,}", text)
    stop = {"that", "with", "this", "from", "they", "their", "what", "when", "where", "which", "who", "into", "about", "adults", "who", "like"}
    seeds = []
    for w in words:
        lw = w.lower()
        if lw not in stop and lw not in seeds:
            seeds.append(lw)
    name_words = [w for w in re.findall(r"[A-Za-z]{4,}", str(channel.get("name", ""))) if w.lower() not in {"the", "and"}]
    queries = []
    if name_words:
        queries.append(" ".join(name_words[:3]))
    if len(seeds) >= 2:
        queries.append(" ".join(seeds[:3]))
    if len(seeds) >= 5:
        queries.append(" ".join(seeds[3:6]))
    return queries or ["engineering history standard"]


def fetch_candidates(channel: dict, timeout=HTTP_TIMEOUT) -> list[dict]:
    """Fetch candidate documentary topics from Wikipedia REST featured feed, Wikipedia search, and Wikidata."""
    lang = (channel.get("language") or "en").split("-")[0]
    wiki_lang = lang if lang in ("en", "de", "es", "si") else "en"
    candidates: list[dict] = []
    seen_titles: set[str] = set()

    # 1. Wikipedia REST featured feed (Did You Know + Today's Featured Article + Most Read)
    today = datetime.datetime.now(datetime.timezone.utc)
    for feed_lang in ([wiki_lang, "en"] if wiki_lang != "en" else ["en"]):
        url = f"https://{feed_lang}.wikipedia.org/api/rest_v1/feed/featured/{today:%Y/%m/%d}"
        try:
            r = requests.get(url, headers=HTTP_HEADERS, timeout=timeout)
            if r.status_code == 200:
                data = r.json()
                for item in (data.get("dyk") or [])[:8]:
                    text = re.sub(r"<[^>]+>", "", str(item.get("text") or "")).strip()
                    pages = item.get("pages") or []
                    title = str(pages[0].get("titles", {}).get("normalized") or pages[0].get("title") or "") if pages else ""
                    if text and title not in seen_titles:
                        seen_titles.add(title or text[:40])
                        candidates.append({"source": "wikipedia_dyk", "title": title, "summary": text[:280]})
                tfa = data.get("tfa") or {}
                if tfa.get("title") and tfa["title"] not in seen_titles:
                    seen_titles.add(tfa["title"])
                    candidates.append({"source": "wikipedia_tfa", "title": tfa["title"], "summary": str(tfa.get("extract") or "")[:280]})
                for art in ((data.get("mostread") or {}).get("articles") or [])[:6]:
                    title = str(art.get("title") or "").replace("_", " ")
                    if title and title not in seen_titles and not title.startswith(("Main Page", "Special:")):
                        seen_titles.add(title)
                        candidates.append({"source": "wikipedia_mostread", "title": title, "summary": str(art.get("extract") or "")[:240]})
                if candidates:
                    break
        except Exception:
            continue

    # 2. Wikipedia search using channel concept keywords
    for query in _extract_search_seeds(channel)[:2]:
        try:
            r = requests.get(
                f"https://{wiki_lang}.wikipedia.org/w/api.php",
                params={"action": "query", "list": "search", "srsearch": query, "srlimit": 6, "format": "json"},
                headers=HTTP_HEADERS,
                timeout=timeout,
            )
            if r.status_code == 200:
                for hit in (r.json().get("query") or {}).get("search") or []:
                    title = str(hit.get("title") or "")
                    snippet = re.sub(r"<[^>]+>", "", str(hit.get("snippet") or "")).strip()
                    if title and title not in seen_titles:
                        seen_titles.add(title)
                        candidates.append({"source": "wikipedia_search", "title": title, "summary": snippet[:240]})
        except Exception:
            continue

    # 3. Wikidata entity search for historical/technical systems
    try:
        seed_q = _extract_search_seeds(channel)[0]
        r = requests.get(
            "https://www.wikidata.org/w/api.php",
            params={"action": "wbsearchentities", "search": seed_q, "language": wiki_lang, "limit": 5, "format": "json"},
            headers=HTTP_HEADERS,
            timeout=timeout,
        )
        if r.status_code == 200:
            for item in r.json().get("search") or []:
                label = str(item.get("label") or "")
                desc = str(item.get("description") or "")
                if label and label not in seen_titles:
                    seen_titles.add(label)
                    candidates.append({"source": f"wikidata:{item.get('id')}", "title": label, "summary": desc[:240]})
    except Exception:
        pass

    return candidates[:20]


def _recent_titles(db, channel_id: str) -> list[str]:
    if not db:
        return []
    rows = db.execute(
        "SELECT topic_json FROM jobs WHERE channel_id = ? AND topic_json IS NOT NULL ORDER BY created_at DESC LIMIT 40",
        [channel_id],
    )
    titles = []
    for r in rows:
        try:
            tj = json.loads(r["topic_json"]) if isinstance(r["topic_json"], str) else r["topic_json"]
            if isinstance(tj, dict) and tj.get("topic"):
                titles.append(str(tj["topic"]))
        except Exception:
            continue
    return titles


def _parse_topic_response(raw) -> dict | None:
    try:
        data = parse_llm_json(raw)
    except Exception:
        return None

    proposals = None
    pick_idx = None
    if isinstance(data, dict):
        pick_idx = data.get("pick")
        for k in ("topics", "proposals", "candidates", "items"):
            if isinstance(data.get(k), list):
                proposals = data[k]
                break
        if proposals is None and {"topic", "angle", "search_terms"} <= data.keys():
            proposals = [data]
            pick_idx = 0
    elif isinstance(data, list):
        proposals = data

    if not proposals or not isinstance(proposals, list):
        return None

    valid_items = []
    for item in proposals:
        if not isinstance(item, dict):
            continue
        if not item.get("topic") or not item.get("angle"):
            continue
        terms = item.get("search_terms")
        if not isinstance(terms, list) or not terms:
            continue
        valid_items.append(item)
    if not valid_items:
        return None

    if isinstance(pick_idx, int) and 0 <= pick_idx < len(proposals) and proposals[pick_idx] in valid_items:
        chosen = dict(proposals[pick_idx])
    else:
        chosen = dict(max(valid_items, key=lambda x: float(x.get("evergreen_score") or 0)))

    mins = float(chosen.get("target_minutes") or 10)
    chosen["target_minutes"] = max(8, min(15, int(round(mins))))
    chosen["proposals"] = valid_items
    return chosen


def run(job: dict, ctx: StageContext) -> StageResult:
    if job.get("topic_json"):
        try:
            existing = json.loads(job["topic_json"]) if isinstance(job["topic_json"], str) else job["topic_json"]
            if isinstance(existing, dict) and existing.get("topic") and existing.get("angle"):
                return StageResult(next_state="research", keys={}, meta={"skipped": True, "topic": existing["topic"]})
        except Exception:
            pass

    channel = ctx.channel
    concept = channel.get("concept_json")
    if isinstance(concept, str):
        concept = json.loads(concept)

    candidates = fetch_candidates(channel)
    ts_log(f"topic: fetched {len(candidates)} candidate(s) for channel={channel['slug']}")
    last_40 = _recent_titles(ctx.db, channel["id"])
    prompt = fill_prompt(
        load_prompt("topic"),
        channel_name=channel["name"],
        concept_json=concept,
        last_40_titles=last_40,
        candidates=candidates,
    )

    chosen_holder: dict = {}

    def validate(raw) -> bool:
        parsed = _parse_topic_response(raw)
        if not parsed:
            return False
        chosen_holder["value"] = parsed
        return True

    res = ctx.router.run("topic_discovery", prompt, validate=validate)
    chosen = chosen_holder["value"]
    chosen["model"] = res["model"]
    return StageResult(
        next_state="research",
        keys={"topic_json": json.dumps(chosen, ensure_ascii=False)},
        meta={"model": res["model"], "topic": chosen["topic"]},
    )
