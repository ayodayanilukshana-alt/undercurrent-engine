"""Stage 6: Chapter-by-chapter Motion-Graphics Scene Director & Real Archival Media Packager."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import re
from urllib.parse import urlparse
import zipfile

import jsonschema

try:
    from engine import media_fetcher
except ImportError:
    import media_fetcher

from stages.common import (
    SCHEMAS_DIR,
    StageContext,
    StageResult,
    artifact_exists,
    fill_prompt,
    load_json_artifact,
    load_prompt,
    load_schema,
    parse_llm_json,
    resolve_style_dna,
    save_file_artifact,
    save_json_artifact,
    ts_log,
)

COMPONENT_CATALOG = {
    "Title": "text, subtitle, kicker, number, watermark, imageUrl",
    "ChapterCard": "number, text, subtitle, imageUrl",
    "KineticText": "text, emphasisWords[], style(highlight|editorial|typewriter), redCircle, imageUrl",
    "Timeline": "title, events[{date,label}], highlight, citation, imageUrl",
    "MapReveal": "title, regionIds[], route[], labels[]",
    "DiagramFlow": "title, nodes[{id,label,subtitle}], edges[{from,to,label}], revealOrder[]",
    "StatCounter": "label, from, to, value, unit, comparison, citation, redCircle, imageUrl",
    "BarRace": "title, unit, series[{label,value,highlight}], citation, imageUrl",
    "QuoteCard": "text, attribution, year, citation, imageUrl",
    "SourceCard": "text, attribution, date, citation, scanner, imageUrl",
    "IllustrationScene": "title, caption, layers[{asset,x,y,z,scale,motion}], mechanic, watermark, imageUrl",
}
VALID_COMPONENTS = set(COMPONENT_CATALOG.keys())
VALID_WEIGHTS = {"simple", "standard", "heavy"}
INTERNAL_ID_TOKEN_RE = re.compile(r"\[?\b(?:c\d+|s\d+|SOURCE\s+S\d+)\b\]?", re.IGNORECASE)
MEDIA_COMPONENTS = {"Title", "ChapterCard", "IllustrationScene", "QuoteCard", "SourceCard"}


def load_svg_kit_ids() -> list[str]:
    svg_kit = SCHEMAS_DIR.parent / "remotion" / "src" / "assets" / "svgKit.tsx"
    if not svg_kit.is_file():
        return ["paper-sheet", "ruler", "globe", "gears", "archive-doc", "compass"]
    raw = svg_kit.read_text(encoding="utf-8")
    m = re.search(r"export const ASSET_KIT_IDS\s*=\s*\[(.*?)\]\s*as const", raw, re.S)
    if not m:
        return ["paper-sheet", "ruler", "globe", "gears", "archive-doc", "compass"]
    return re.findall(r'"([^"]+)"', m.group(1))


def _human_citation(claim_id: str | None, source_id: str | None, claim_map: dict, source_map: dict) -> str:
    sids: list[str] = []
    if claim_id and claim_id in claim_map:
        sids.extend(claim_map[claim_id].get("source_ids") or [])
    if source_id and source_id not in sids:
        sids.insert(0, source_id)
    parts: list[str] = []
    for sid in sids[:2]:
        src = source_map.get(sid) or {}
        url = str(src.get("url") or "").strip()
        title = str(src.get("title") or "").strip()
        if title:
            parts.append(title[:64])
        elif url:
            host = urlparse(url).netloc.replace("www.", "")
            parts.append(host or url[:48])
    return " · ".join(parts) if parts else "Archival Record"


def _strip_internal_ids_from_props(props: dict, claim_map: dict, source_map: dict) -> dict:
    clean = dict(props or {})
    claim_id = clean.get("claim_id")
    source_id = clean.get("sourceId") or clean.get("source_id")
    for k in ("text", "subtitle", "caption", "label", "comparison", "attribution", "title", "citation"):
        if isinstance(clean.get(k), str):
            val = INTERNAL_ID_TOKEN_RE.sub("", clean[k])
            clean[k] = re.sub(r"\s{2,}", " ", val).strip(" ·:-")
    if (claim_id or source_id) and not clean.get("citation"):
        clean["citation"] = _human_citation(
            str(claim_id) if claim_id else None,
            str(source_id) if source_id else None,
            claim_map,
            source_map,
        )
    # Never leave raw sourceId/claim_id as visible text; keep claim_id only if needed as metadata
    clean.pop("sourceId", None)
    clean.pop("source_id", None)
    return clean


def _validate_chapter_scenes(raw, chapter_sentences: list[dict], kit_set: set[str]) -> list[dict]:
    try:
        data = parse_llm_json(raw)
    except Exception as exc:
        raise ValueError(f"scene_json_parse_error:{str(exc)[:100]}") from exc
    if isinstance(data, dict):
        data = data.get("scenes")
    if not isinstance(data, list) or not data:
        raise ValueError("scenes_not_nonempty_list")

    expected_nids = [s["id"] for s in chapter_sentences]
    expected_set = set(expected_nids)
    covered: list[str] = []
    out: list[dict] = []

    for idx, item in enumerate(data):
        if not isinstance(item, dict):
            raise ValueError(f"scene_{idx}_not_dict")
        comp = str(item.get("component") or "").strip()
        if comp not in VALID_COMPONENTS:
            raise ValueError(f"invalid_component:{comp}")
        nids = [str(nid) for nid in (item.get("narration_ids") or []) if str(nid) in expected_set]
        if not nids:
            raise ValueError(f"scene_{idx}_no_valid_narration_ids")
        covered.extend(nids)
        props = dict(item.get("props") or {})
        if comp == "IllustrationScene":
            layers = props.get("layers") or []
            fixed_layers = []
            for lay in layers:
                if isinstance(lay, dict):
                    asset = str(lay.get("asset") or "archive-doc")
                    if asset not in kit_set:
                        asset = "archive-doc"
                    fixed_layers.append({**lay, "asset": asset})
            if not fixed_layers:
                fixed_layers = [{"asset": "archive-doc", "x": 50, "y": 50, "z": 1, "scale": 1.0, "motion": "float"}]
            props["layers"] = fixed_layers

        weight = str(item.get("weight") or "standard").lower()
        if weight not in VALID_WEIGHTS:
            weight = "heavy" if comp in ("IllustrationScene", "MapReveal") else "standard"

        out.append({
            "id": str(item.get("id") or f"sc_{idx+1}"),
            "start_s": float(item.get("start_s") or 0.0),
            "end_s": float(item.get("end_s") or 0.0),
            "chapter": int(item.get("chapter") if item.get("chapter") is not None else chapter_sentences[0].get("chapter", 0)),
            "weight": weight,
            "component": comp,
            "props": props,
            "narration_ids": nids,
        })

    missing = [nid for nid in expected_nids if nid not in set(covered)]
    if missing:
        raise ValueError(f"uncovered_narration_ids:{missing[:5]}")
    return out


def _snap_and_normalize_scenes(
    raw_scenes: list[dict],
    timed_sentences: list[dict],
    claim_map: dict,
    source_map: dict,
    total_dur_s: float,
    kit_ids: list[str],
) -> list[dict]:
    """Guarantee contiguous sentence-boundary timings, <=14s scenes, anti-repetition, and weight caps."""
    sent_by_id = {s["id"]: s for s in timed_sentences}
    sent_order = {s["id"]: i for i, s in enumerate(timed_sentences)}

    # Ensure every narration_id appears exactly once, in order, splitting any >14s multi-sentence scenes
    assigned: set[str] = set()
    expanded: list[dict] = []
    for sc in raw_scenes:
        nids = [nid for nid in sc["narration_ids"] if nid in sent_by_id and nid not in assigned]
        if not nids:
            continue
        nids.sort(key=lambda nid: sent_order[nid])
        assigned.update(nids)

        # Group nids into <= 14.0s sub-scenes if needed
        bucket: list[str] = []
        bucket_dur = 0.0
        sub_idx = 0
        for nid in nids:
            sdur = float(sent_by_id[nid].get("duration_s") or (sent_by_id[nid]["end_s"] - sent_by_id[nid]["start_s"]))
            if bucket and bucket_dur + sdur > 13.8:
                expanded.append({**sc, "narration_ids": bucket, "_sub": sub_idx})
                sub_idx += 1
                bucket = [nid]
                bucket_dur = sdur
            else:
                bucket.append(nid)
                bucket_dur += sdur
        if bucket:
            expanded.append({**sc, "narration_ids": bucket, "_sub": sub_idx})

    # Reinsert any dropped sentences onto nearest chapter bucket
    for s in timed_sentences:
        if s["id"] not in assigned:
            expanded.append({
                "id": f"auto_{s['id']}",
                "chapter": int(s.get("chapter") or 0),
                "weight": "simple",
                "component": "KineticText",
                "props": {"text": s.get("display_text") or s.get("text") or ""},
                "narration_ids": [s["id"]],
            })

    expanded.sort(key=lambda sc: sent_order[sc["narration_ids"][0]])

    # Snap contiguous start_s/end_s to exact narration timestamps
    for idx, sc in enumerate(expanded):
        first_s = sent_by_id[sc["narration_ids"][0]]
        last_s = sent_by_id[sc["narration_ids"][-1]]
        sc["start_s"] = 0.0 if idx == 0 else expanded[idx - 1]["end_s"]
        end_val = round(float(total_dur_s if idx == len(expanded) - 1 else last_s["end_s"]), 3)
        if end_val <= sc["start_s"]:
            end_val = round(sc["start_s"] + max(0.5, float(first_s.get("duration_s") or 2.0)), 3)
        sc["end_s"] = end_val
        sc["id"] = f"s{idx + 1:03d}"
        sc.pop("_sub", None)

    # Enforce anti-repetition: never same component twice in a row; <= 35% single component
    total = max(1, len(expanded))
    max_per_comp = max(3, int(total * 0.34))
    counts: Counter[str] = Counter(sc["component"] for sc in expanded)
    fallback_rot = ["KineticText", "IllustrationScene", "QuoteCard", "SourceCard", "StatCounter", "DiagramFlow"]

    for idx, sc in enumerate(expanded):
        comp = sc["component"]
        prev_comp = expanded[idx - 1]["component"] if idx > 0 else None
        over_cap = counts[comp] > max_per_comp and idx > 0
        if (idx > 0 and comp == prev_comp) or over_cap:
            next_comp = expanded[idx + 1]["component"] if idx + 1 < len(expanded) else None
            for cand in fallback_rot:
                if cand != prev_comp and cand != next_comp and counts[cand] < max_per_comp:
                    counts[comp] -= 1
                    counts[cand] += 1
                    sc["component"] = cand
                    s0 = sent_by_id[sc["narration_ids"][0]]
                    txt = str(s0.get("display_text") or s0.get("text") or "Documentary Evidence")
                    if cand == "IllustrationScene":
                        asset = kit_ids[idx % len(kit_ids)]
                        sc["props"] = {
                            "title": txt[:70],
                            "caption": str(sc["props"].get("caption") or txt)[:110],
                            "layers": [{"asset": asset, "x": 50, "y": 50, "z": 1, "scale": 1.0, "motion": "float"}],
                        }
                    elif cand == "KineticText":
                        sc["props"] = {"text": txt[:110], "style": "highlight"}
                    elif cand == "QuoteCard":
                        sc["props"] = {"text": txt[:140], "citation": _human_citation(s0.get("claim_id"), None, claim_map, source_map)}
                    elif cand == "SourceCard":
                        sc["props"] = {"text": txt[:120], "citation": _human_citation(s0.get("claim_id"), None, claim_map, source_map), "scanner": True}
                    break

    # Cap heavy weight at <= 15%
    heavy_cap = max(1, int(total * 0.15))
    heavy_count = 0
    for sc in expanded:
        if sc["weight"] == "heavy":
            heavy_count += 1
            if heavy_count > heavy_cap:
                sc["weight"] = "standard"

    # Strip raw internal IDs from visible fields on every scene
    for sc in expanded:
        sc["props"] = _strip_internal_ids_from_props(sc["props"], claim_map, source_map)

    return expanded


def _build_media_query(scene: dict, topic: dict) -> tuple[str, list[str]]:
    props = scene.get("props") or {}
    base = str(topic.get("topic") or "").strip()
    hint = str(props.get("title") or props.get("text") or props.get("attribution") or "").strip()
    terms = [str(t) for t in (topic.get("search_terms") or []) if str(t).strip()]
    words = re.findall(r"[A-Za-z0-9]{4,}", f"{base} {hint}")
    primary = " ".join(words[:4]) if words else (base or "historical archive")
    fallbacks = terms[:2] + ([base] if base else [])
    return primary, fallbacks


def run(job: dict, ctx: StageContext) -> StageResult:
    timed = load_json_artifact(ctx, "script_timed.json")
    ledger = load_json_artifact(ctx, "ledger.json")
    try:
        sources_doc = load_json_artifact(ctx, "sources.json")
    except Exception:
        sources_doc = {"sources": []}

    script_hash = str(timed.get("script_hash") or "")
    if job.get("scenes_key") and artifact_exists(ctx, "scenes.json") and artifact_exists(ctx, "media_pack.zip"):
        try:
            existing = load_json_artifact(ctx, "scenes.json")
            if isinstance(existing, dict) and existing.get("script_hash") == script_hash:
                return StageResult(next_state="render", keys={}, meta={"skipped": True, "scene_count": len(existing.get("scenes") or [])})
        except Exception:
            pass

    topic = json.loads(job["topic_json"]) if isinstance(job.get("topic_json"), str) else (job.get("topic_json") or {})
    style_dna = resolve_style_dna(ctx.db, ctx.channel, ctx.style_dna)
    kit_ids = load_svg_kit_ids()
    kit_set = set(kit_ids)
    scene_schema = load_schema("scene")
    prompt_tmpl = load_prompt("scenes")

    claim_map = {c["id"]: c for c in (ledger.get("claims") or [])}
    source_map = {s["id"]: s for s in (sources_doc.get("sources") or [])}

    sentences = list(timed.get("sentences") or [])
    if not sentences:
        raise ValueError("script_timed.json has no sentences")

    # Group sentences sequentially by chapter so LLM never hits JSON truncation
    chapters_grouped: list[tuple[int, list[dict]]] = []
    cur_ch = None
    cur_list: list[dict] = []
    for s in sentences:
        ch = int(s.get("chapter") or 0)
        if cur_ch is None or ch != cur_ch:
            if cur_list:
                chapters_grouped.append((cur_ch, cur_list))
            cur_ch = ch
            cur_list = [s]
        else:
            cur_list.append(s)
    if cur_list and cur_ch is not None:
        chapters_grouped.append((cur_ch, cur_list))

    all_raw_scenes: list[dict] = []
    models_used: list[str] = []
    for ch_idx, ch_sents in chapters_grouped:
        compact_sents = [
            {
                "id": s["id"],
                "start_s": s["start_s"],
                "end_s": s["end_s"],
                "duration_s": s["duration_s"],
                "chapter": ch_idx,
                "claim_id": s.get("claim_id"),
                "text": s.get("display_text") or s.get("text"),
                "visual_hint": s.get("visual_hint") or "",
            }
            for s in ch_sents
        ]
        prompt = fill_prompt(
            prompt_tmpl,
            script_with_durations=compact_sents,
            style_dna=style_dna,
            component_catalog=COMPONENT_CATALOG,
            svg_kit_ids=kit_ids,
        )
        holder: dict = {}

        def _val(raw, _sents=ch_sents) -> bool:
            holder["scenes"] = _validate_chapter_scenes(raw, _sents, kit_set)
            return True

        res = ctx.router.run("scene_json", prompt, validate=_val)
        models_used.append(res["model"])
        all_raw_scenes.extend(holder["scenes"])
        ts_log(f"scenes: chapter={ch_idx} directed ({len(holder['scenes'])} scenes via {res['model']})")

    total_dur = float(timed.get("total_duration_s") or sentences[-1]["end_s"])
    merged_scenes = _snap_and_normalize_scenes(all_raw_scenes, sentences, claim_map, source_map, total_dur, kit_ids)

    # Fetch real Wikimedia public-domain imagery for visual/archival scenes (max 14 distinct queries)
    media_dir = ctx.work_dir / "media_cache"
    media_dir.mkdir(parents=True, exist_ok=True)
    fetched_by_query: dict[str, dict | None] = {}
    rights_log: list[dict] = []

    for sc in merged_scenes:
        if sc["component"] not in MEDIA_COMPONENTS:
            continue
        q, fallbacks = _build_media_query(sc, topic)
        if q not in fetched_by_query:
            if len(fetched_by_query) < 14:
                rec = media_fetcher.fetch_image(q, media_dir, fallback_queries=fallbacks)
                fetched_by_query[q] = rec
                if rec:
                    rights_log.append(rec)
            else:
                # Reuse an already-fetched image cleanly for secondary scenes once budget reached
                avail = [r for r in fetched_by_query.values() if r]
                fetched_by_query[q] = avail[len(sc["id"]) % len(avail)] if avail else None
        rec = fetched_by_query.get(q)
        if rec and rec.get("local_file"):
            sc["props"]["imageUrl"] = f"job_media/{rec['local_file']}"

    # Zip fetched media images cleanly (even an empty zip if Wikimedia returned 0 offline hits)
    media_zip_path = ctx.work_dir / "media_pack.zip"
    with zipfile.ZipFile(media_zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for p in sorted(media_dir.iterdir()):
            if p.is_file() and p.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp"):
                zf.write(p, arcname=p.name)

    scenes_doc = {
        "fps": 24,
        "width": 1920,
        "height": 1080,
        "script_hash": script_hash,
        "models": sorted(set(models_used)),
        "scenes": merged_scenes,
    }
    schema_to_check = scene_schema
    if len(merged_scenes) < 30 and len(sentences) < 30:
        schema_to_check = json.loads(json.dumps(scene_schema))
        schema_to_check["properties"]["scenes"]["minItems"] = len(merged_scenes)
    jsonschema.validate(instance=scenes_doc, schema=schema_to_check)

    save_json_artifact(ctx, job["id"], "rights_log", "rights_log.json", {"images": rights_log})
    save_file_artifact(ctx, job["id"], "media_pack", "media_pack.zip", media_zip_path)
    scenes_key = save_json_artifact(ctx, job["id"], "scenes_json", "scenes.json", scenes_doc)

    return StageResult(
        next_state="render",
        keys={"scenes_key": scenes_key},
        meta={"scene_count": len(merged_scenes), "images_fetched": len(rights_log), "duration_s": round(total_dur, 2)},
    )
