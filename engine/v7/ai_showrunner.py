#!/usr/bin/env python3
"""UNDERCURRENT V7 — Dynamic AI Showrunner for all 12 Radically Distinct Styles."""
from __future__ import annotations
import json, os, random, re, urllib.request
from typing import Any

VALID_ROLES = ["hook", "story_visual", "concept_diagram", "stat_shock", "comparison", "quote_doc", "map_journey", "timeline", "verdict"]


def _extract_json(txt: str) -> dict[str, Any] | None:
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", txt.strip(), flags=re.IGNORECASE | re.MULTILINE)
    a, b = cleaned.find("{"), cleaned.rfind("}")
    if a < 0 or b <= a:
        return None
    try:
        return json.loads(cleaned[a : b + 1])
    except Exception:
        return None


def _call_llm_json(prompt: str, timeout: int = 95) -> dict[str, Any] | None:
    relay_key = os.environ.get("RELAY_API_KEY", "").strip()
    relay_base = os.environ.get("RELAY_BASE_URL", "https://api.relaymodels.com/v1").rstrip("/")
    gemini_key = os.environ.get("GEMINI_API_KEY", "").strip()

    if relay_key:
        for model in ["deepseek-v4-flash", "mimo-v2.6-pro", "deepseek-v4.1-flash", "qwen3.7-plus"]:
            try:
                body = json.dumps({
                    "model": model,
                    "temperature": 0.72,
                    "max_tokens": 5600,
                    "messages": [
                        {"role": "system", "content": "You are an award-winning YouTube documentary showrunner. Return ONLY valid JSON with no markdown fences."},
                        {"role": "user", "content": prompt},
                    ],
                }).encode("utf-8")
                req = urllib.request.Request(f"{relay_base}/chat/completions", data=body, headers={"Authorization": f"Bearer {relay_key}", "Content-Type": "application/json"})
                with urllib.request.urlopen(req, timeout=timeout) as r:
                    res = json.loads(r.read().decode("utf-8"))
                parsed = _extract_json(res["choices"][0]["message"]["content"])
                if parsed:
                    print(f"[v7/ai] dynamic episode planned via Relay:{model}", flush=True)
                    return parsed
            except Exception as exc:
                print(f"[v7/ai] Relay:{model} skipped ({str(exc)[:95]})", flush=True)

    if gemini_key:
        for gm in ["gemini-2.5-flash", "gemini-2.0-flash"]:
            try:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{gm}:generateContent?key={gemini_key}"
                body = json.dumps({"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"temperature": 0.72, "responseMimeType": "application/json"}}).encode("utf-8")
                req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
                with urllib.request.urlopen(req, timeout=timeout) as r:
                    res = json.loads(r.read().decode("utf-8"))
                parsed = _extract_json(res["candidates"][0]["content"]["parts"][0]["text"])
                if parsed:
                    print(f"[v7/ai] dynamic episode planned via Gemini:{gm}", flush=True)
                    return parsed
            except Exception as exc:
                print(f"[v7/ai] Gemini:{gm} skipped ({str(exc)[:95]})", flush=True)
    return None


def _offline_fallback(channel_name: str, style: dict[str, Any], language: str, beat_count: int) -> dict[str, Any]:
    rng = random.Random(f"{channel_name}:{style['id']}")
    mid_roles = ["story_visual", "stat_shock", "comparison", "concept_diagram", "quote_doc", "map_journey", "timeline"]
    rng.shuffle(mid_roles)
    seq = ["hook"] + (mid_roles * 2)[: max(4, beat_count - 2)] + ["verdict"]
    photo_bank = [
        ("Panama Canal", "GLOBAL ROUTE"), ("Eiffel Tower", "HISTORIC DESIGN"),
        ("Pantheon Rome", "ANCIENT STRUCTURE"), ("Boeing 727", "AVIATION ARCHIVE"),
        ("Wall Street", "FINANCIAL HUB"), ("Tokyo Tower", "MODERN CITY"),
        ("Suez Canal", "TRADE ARTERY"), ("Clockwork mechanism", "ENGINEERING DETAIL"),
    ]
    beats = []
    for i, role in enumerate(seq):
        q, cap = photo_bank[i % len(photo_bank)]
        nar = f"Beat {i + 1}: how {channel_name} reveals the hidden design behind everyday systems."
        if language == "si":
            nar = f"{channel_name} වාර්තාවේ {i + 1} කොටස, ලෝකය වෙනස් කළ සැඟවුණු සත්‍යය."
        b: dict[str, Any] = {
            "role": role,
            "narration": nar,
            "badge": f"PART 0{i + 1}" if i < 9 else f"PART {i + 1}",
            "headline": f"{style['label'].split('/')[0].strip()} · #{i + 1}",
            "subtext": f"A real-world documentary beat tailored for {channel_name}.",
            "caption": nar,
            "highlight_phrase": "KEY INSIGHT",
            "character_mood": rng.choice(["curious", "explaining", "shocked", "confident"]),
            "photo_query": {"query": q, "caption": cap},
            "photo2_query": {"query": photo_bank[(i + 3) % len(photo_bank)][0], "caption": "COMPARE"} if i % 3 == 1 else None,
        }
        if role in ("stat_shock", "verdict"):
            b.update({"metric_from": 10, "metric_to": 85 + i * 12, "metric_prefix": "", "metric_suffix": "%", "metric_unit": "IMPACT"})
        if role in ("comparison", "concept_diagram"):
            b["items"] = [
                {"label": "OLD MODEL", "value": 28, "display": "28"},
                {"label": "NEW REALITY", "value": 94, "display": "94", "highlight": True},
            ]
        if role == "map_journey" or style["id"] == "map_timeline":
            b["map_origin"] = {"name": "PARIS", "lon": 2.35, "lat": 48.86}
            b["map_dest"] = {"name": "VIENNA", "lon": 16.37, "lat": 48.21}
            b["focus_countries"] = ["France", "Austria"]
        beats.append(b)
    return {"topic": style["default_topic"], "era_year": 1975, "map_region": {"lon0": -8.0, "lon1": 24.0, "lat_top": 56.0}, "beats": beats}


def plan_v7_episode(
    channel_name: str,
    concept_json: dict[str, Any],
    style: dict[str, Any],
    language: str = "en",
    beat_count: int = 12,
    custom_topic: str = "auto",
    offline_only: bool = False,
) -> dict[str, Any]:
    if offline_only:
        return _offline_fallback(channel_name, style, language, beat_count)

    sid = style["id"]
    topic_line = (
        f'TOPIC: "{custom_topic}"'
        if custom_topic and custom_topic.strip().lower() != "auto"
        else f'INVENT ONE fascinating, verifiable, evergreen documentary topic fitting channel "{channel_name}" ({json.dumps(concept_json, ensure_ascii=False)}) AND visual style "{style["label"]}".'
    )
    pace_words = "6 to 10" if sid in ("retention_memecut", "comic_manga", "kinetic_motion") else ("12 to 17" if sid in ("cozy_lofi", "cinema_doc_broll") else "8 to 13")
    lang_note = (
        f"Write narration, headline, subtext, badge, caption in crisp natural Sinhala Unicode (සිංහල, {pace_words} words/beat), while keeping `photo_query.query` in 2-3 word ENGLISH for Wikipedia/Openverse search!"
        if language == "si"
        else f"Write punchy {language.upper()} documentary narration ({pace_words} spoken words per beat so visuals cut briskly every 2.4–3.6 seconds — NEVER boring!). Write years/numbers in spoken words in narration."
    )

    prompt = f"""You are a senior YouTube creative director building a COMPLETELY UNIQUE {beat_count}-beat fast-cut episode in the `{sid}` style ({style['label']}).
{topic_line}

RULES:
1. Create EXACTLY {beat_count} beats with varied `role` values chosen from: {VALID_ROLES}. NEVER repeat the same `role` twice in a row!
2. {lang_note}
3. Keep `headline` punchy (2 to 5 words max!), `subtext` concise (8 to 15 words), `caption` short (6 to 10 words).
4. Provide real 2-3 word Wikipedia/Openverse `photo_query` objects on at least 8 beats (famous landmarks, real inventions, cities, ships, machines, historical people — NO generic words like "vintage photo").
5. On `stat_shock` beats, include integer `metric_from`, `metric_to`, `metric_prefix`, `metric_suffix`, `metric_unit`.
6. On `comparison` or `concept_diagram` beats, include `items`: 2 to 4 objects of `{{"label","value"(number),"display","highlight"(bool)}}`.
7. On `map_journey` beats (or ALL beats if style is `map_timeline`), include `map_origin` (`{{name,lon,lat}}`), `map_dest` (`{{name,lon,lat}}`), and `focus_countries` (country names) matching `map_region`.
8. On `vector_character` style, set `character_mood` per beat (`"curious"|"shocked"|"explaining"|"confident"`).

Return STRICT JSON:
{{
  "topic": "...",
  "era_year": 1975,
  "map_region": {{"lon0": -10.0, "lon1": 28.0, "lat_top": 56.0}},
  "beats": [
    {{
      "role": "hook",
      "narration": "...",
      "badge": "SHORT TAG",
      "headline": "2-5 PUNCHY WORDS",
      "subtext": "One clear concise insight sentence.",
      "caption": "Short punchy caption",
      "highlight_phrase": "2-3 WORDS",
      "character_mood": "explaining",
      "photo_query": {{"query": "2-3 word real entity", "caption": "SHORT"}},
      "photo2_query": null
    }}
  ]
}}
"""
    planned = _call_llm_json(prompt)
    if planned and isinstance(planned.get("beats"), list) and len(planned["beats"]) >= 6:
        clean = []
        prev = None
        for b in planned["beats"]:
            role = str(b.get("role") or "story_visual").strip()
            if role not in VALID_ROLES:
                role = "story_visual"
            if role == prev:
                role = "stat_shock" if prev != "stat_shock" else "story_visual"
            if not str(b.get("narration") or "").strip():
                continue
            b["role"] = role
            b.setdefault("headline", str(b.get("narration", ""))[:36])
            b.setdefault("subtext", str(b.get("narration", "")))
            b.setdefault("caption", str(b.get("narration", "")))
            clean.append(b)
            prev = role
        if len(clean) >= 6:
            planned["beats"] = clean
            planned.setdefault("era_year", 1980)
            planned.setdefault("map_region", {"lon0": -10.0, "lon1": 28.0, "lat_top": 55.0})
            print(f"[v7/ai] {style['id']}: {len(clean)} beats -> {[x['role'] for x in clean]}", flush=True)
            return planned

    print(f"[v7/ai] WARN using fallback episode for style={style['id']}", flush=True)
    return _offline_fallback(channel_name, style, language, beat_count)


def assemble_v7_plan(
    channel_slug: str,
    channel_name: str,
    language: str,
    style: dict[str, Any],
    storyboard: dict[str, Any],
    timings: list[dict[str, Any]],
    photo_map: dict[str, dict],
    map_payload: dict[str, Any],
    total_duration: float,
    out_plan_json: str,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    rng = random.Random(f"{channel_slug}:{style['id']}:{storyboard.get('topic', '')}")
    tr_pool = style.get("transitions") or ["whip_left", "zoom_punch", "wipe_right", "hard_cut"]
    shape_lookup = {k.lower(): k for k in (map_payload.get("shapes") or {}).keys()}

    beats_out = []
    sfx_cues = [{"t": 0.0, "name": "boom", "gain": -15.5}]
    last_trs: list[str] = []

    for idx, (b, tm) in enumerate(zip(storyboard["beats"], timings)):
        t0, t1 = float(tm["start"]), float(tm["end"])
        if idx == len(storyboard["beats"]) - 1:
            t1 = round(total_duration, 3)

        cands = [t for t in tr_pool if t not in last_trs[-2:]] or tr_pool
        tr = "hard_cut" if idx == 0 else rng.choice(cands)
        last_trs.append(tr)

        fkeys = []
        for fc in b.get("focus_countries") or []:
            low = str(fc).lower().strip()
            if low in shape_lookup:
                fkeys.append(shape_lookup[low])
            else:
                for kl, kv in shape_lookup.items():
                    if low and (low in kl or kl in low):
                        fkeys.append(kv)
                        break

        obj: dict[str, Any] = {
            "id": f"b{idx:02d}",
            "role": b["role"],
            "start_s": round(t0, 3),
            "end_s": round(t1, 3),
            "transition": tr,
            "headline": str(b.get("headline") or ""),
            "subtext": str(b.get("subtext") or ""),
            "caption": str(b.get("caption") or b.get("narration") or ""),
            "badge": str(b.get("badge") or ""),
            "highlight_phrase": str(b.get("highlight_phrase") or ""),
            "character_mood": str(b.get("character_mood") or "explaining"),
        }
        for k in ("metric_from", "metric_to", "metric_prefix", "metric_suffix", "metric_unit", "items", "map_origin", "map_dest"):
            if b.get(k) is not None:
                obj[k] = b[k]
        if fkeys:
            obj["focus_keys"] = fkeys
        if b.get("_p1") and b["_p1"] in photo_map:
            obj["photo"] = photo_map[b["_p1"]]
        if b.get("_p2") and b["_p2"] in photo_map:
            obj["photo2"] = photo_map[b["_p2"]]
        beats_out.append(obj)

        # Style-appropriate SFX cues
        if idx > 0:
            if tr in ("whip_left", "whip_up"):
                sfx_cues.append({"t": round(max(0.02, t0 - 0.06), 3), "name": "whip", "gain": -16.0})
            elif tr == "zoom_punch":
                sfx_cues.append({"t": round(t0, 3), "name": "pop", "gain": -14.5})
            elif tr == "flash_burn":
                sfx_cues.append({"t": round(max(0.02, t0 - 0.06), 3), "name": "flash", "gain": -18.0})
            elif tr == "wipe_right":
                sfx_cues.append({"t": round(t0, 3), "name": "paper", "gain": -16.0})

        if style["id"] == "whiteboard_sketch":
            sfx_cues.append({"t": round(t0 + 0.08, 3), "name": "pen", "gain": -16.5})
        elif style["id"] == "ui_walkthrough":
            sfx_cues.append({"t": round(t0 + 0.45, 3), "name": "tick", "gain": -17.5})
        elif b["role"] == "verdict":
            sfx_cues.append({"t": round(t0 + 0.25, 3), "name": "boom", "gain": -13.5})

    fps = 24
    plan = {
        "fps": fps,
        "durationInFrames": int(round(total_duration * fps)) + 4,
        "durationSeconds": round(total_duration, 3),
        "topic": storyboard.get("topic", channel_name),
        "channel_slug": channel_slug,
        "channel_name": channel_name,
        "language": language,
        "style": style,
        "audioFile": "v7/mix.wav",
        "beats": beats_out,
    }
    os.makedirs(os.path.dirname(out_plan_json) or ".", exist_ok=True)
    open(out_plan_json, "w", encoding="utf-8").write(json.dumps(plan, indent=2, ensure_ascii=False))
    return plan, sfx_cues
