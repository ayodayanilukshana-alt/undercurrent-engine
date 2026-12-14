#!/usr/bin/env python3
"""UNDERCURRENT V6 — Dynamic Fast-Cut AI Showrunner (14-16 rapid 2.2-3.4s visual shots!).
Invents a completely unique viral documentary topic, script, shot sequence, transitions,
camera moves, and real photo queries tailored to EACH channel's concept_json & EngineId."""
from __future__ import annotations
import json, os, random, re, urllib.request
from typing import Any

VALID_SHOTS = [
    "impact_hook", "zdepth_cutout", "stat_slam", "split_compare", "doc_highlighter",
    "bar_chart_live", "line_chart_surge", "node_web_3d", "geo_map_flight",
    "blueprint_draw", "newspaper_flash", "quote_spotlight", "timeline_rail",
    "photo_montage", "verdict_stamp",
]

ENGINE_TRANSITIONS = {
    "CINE_CUT": ["whip_left", "zoom_punch", "flash_burn", "hard_cut", "whip_up"],
    "STAGE_3D": ["zoom_punch", "flash_burn", "whip_up", "hard_cut"],
    "VOX_PAPER": ["split_wipe", "whip_left", "hard_cut", "whip_up"],
    "DOSSIER_DESK": ["whip_left", "flash_burn", "whip_up", "zoom_punch"],
    "VECTOR_STORY": ["split_wipe", "whip_up", "zoom_punch", "flash_burn"],
}

ENGINE_CAMERAS = {
    "CINE_CUT": ["push_in", "punch_zoom", "pan_left", "pull_out"],
    "STAGE_3D": ["orbit_3d", "push_in", "punch_zoom", "pull_out"],
    "VOX_PAPER": ["push_in", "pan_right", "pan_left", "pull_out"],
    "DOSSIER_DESK": ["push_in", "pan_left", "pan_right", "punch_zoom"],
    "VECTOR_STORY": ["push_in", "pull_out", "pan_right", "orbit_3d"],
}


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
                    "max_tokens": 6000,
                    "messages": [
                        {"role": "system", "content": "You are a world-class YouTube documentary showrunner and fast-cut motion graphics director. Return ONLY valid JSON."},
                        {"role": "user", "content": prompt},
                    ],
                }).encode("utf-8")
                req = urllib.request.Request(f"{relay_base}/chat/completions", data=body, headers={"Authorization": f"Bearer {relay_key}", "Content-Type": "application/json"})
                with urllib.request.urlopen(req, timeout=timeout) as r:
                    res = json.loads(r.read().decode("utf-8"))
                parsed = _extract_json(res["choices"][0]["message"]["content"])
                if parsed:
                    print(f"[v6/ai] fast-cut storyboard generated via Relay:{model}", flush=True)
                    return parsed
            except Exception as exc:
                print(f"[v6/ai] Relay:{model} skipped ({str(exc)[:100]})", flush=True)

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
                    print(f"[v6/ai] fast-cut storyboard generated via Gemini:{gm}", flush=True)
                    return parsed
            except Exception as exc:
                print(f"[v6/ai] Gemini:{gm} skipped ({str(exc)[:100]})", flush=True)
    return None


def _offline_fallback(ch: dict[str, Any], shot_count: int) -> dict[str, Any]:
    """Distinct procedural fallback ONLY if API keys are missing/unreachable."""
    name = ch["name"]
    slug = ch["slug"]
    lang = ch["dna"]["language"]
    rng = random.Random(slug)
    pool = [s for s in VALID_SHOTS if s not in ("impact_hook", "verdict_stamp")]
    rng.shuffle(pool)
    seq = ["impact_hook"] + (pool * 2)[: max(6, shot_count - 2)] + ["verdict_stamp"]

    shots = []
    for i, st in enumerate(seq):
        nar = f"Scene {i + 1} for {name}: a fast documentary beat exploring verified real-world evidence."
        if lang == "si":
            nar = f"{name} වාර්තා වැඩසටහනේ {i + 1} වන කොටස, ලෝකය වෙනස් කළ සැඟවුණු තාක්ෂණික සත්‍යය."
        data: dict[str, Any] = {}
        pq1, pq2 = None, None
        if st == "impact_hook":
            data = {"badge": name.upper(), "headline_top": name[:22], "headline_accent": "HIDDEN MECHANISM"}
            pq1 = {"query": "Library architecture", "caption": name.upper()}
        elif st == "zdepth_cutout":
            data = {"kicker": "DEEP DIVE", "giant_word": "SYSTEM", "bottom_words": "Hidden forces shaping daily life."}
            pq1 = {"query": "Clockwork mechanism", "caption": "PRECISION ENGINEERING"}
        elif st == "stat_slam":
            data = {"eyebrow": "VERIFIED METRIC", "from": 10, "to": 185, "suffix": "%", "unit": "GROWTH", "sublabel": "Measured across historical records."}
        elif st == "split_compare":
            data = {"left_title": "OLD DESIGN", "left_value": "1920", "left_sub": "Fragile manual process", "right_title": "MODERN ERA", "right_value": "2026", "right_sub": "Automated global standard"}
            pq1 = {"query": "Vintage factory", "caption": "1920 ERA"}
            pq2 = {"query": "Modern port", "caption": "MODERN SCALE"}
        elif st == "doc_highlighter":
            data = {"header": "ARCHIVE EXTRACT", "date_label": "VERIFIED", "segments": [{"text": "Official records confirm that "}, {"text": "one tiny design decision", "highlight": True}, {"text": " reshaped the entire industry."}]}
        elif st == "bar_chart_live":
            data = {"title": "IMPACT COMPARISON", "bars": [{"label": "BEFORE", "value": 24, "display": "24"}, {"label": "AFTER", "value": 92, "display": "92", "highlight": True}]}
        elif st == "line_chart_surge":
            data = {"title": "GLOBAL ADOPTION", "peak_label": "4.2X SURGE", "points": [{"label": "1960", "value": 15}, {"label": "1980", "value": 34}, {"label": "2000", "value": 68}, {"label": "2025", "value": 98}]}
        elif st == "node_web_3d":
            data = {"title": "CONNECTED NETWORK", "center_label": "CORE", "nodes": ["TRADE", "ENERGY", "DESIGN", "POLICY", "SAFETY", "SCALE"]}
        elif st == "geo_map_flight":
            data = {"origin": {"name": "LONDON", "lon": -0.12, "lat": 51.5}, "dest": {"name": "VIENNA", "lon": 16.37, "lat": 48.21}, "focus_keys": ["United Kingdom", "France"], "route_label": "GLOBAL CORRIDOR"}
        elif st == "blueprint_draw":
            data = {"schematic_type": "gears", "stat_text": "ENGINEERING SPEC", "label": "PRECISION RATIO"}
            pq1 = {"query": "Bridge engineering", "caption": "STRUCTURAL DESIGN"}
        elif st == "newspaper_flash":
            data = {"masthead": "GLOBAL CHRONICLE", "headline": "THE UNSEEN SHIFT", "subhead": "How quiet engineering reshaped modern life."}
            pq1 = {"query": "Newspaper press", "caption": "PRESS ARCHIVE"}
        elif st == "quote_spotlight":
            data = {"quote": "The systems we never notice are the ones holding civilization together.", "author": name.upper()}
        elif st == "timeline_rail":
            data = {"title": "TURNING POINTS", "events": [{"year": "1922", "label": "STANDARD SET"}, {"year": "1975", "label": "GLOBAL SHIFT", "highlight": True}, {"year": "2026", "label": "EVERYWHERE"}]}
        elif st == "photo_montage":
            data = {"label_a": "PRIMARY ARCHIVE", "label_b": "MODERN PROOF"}
            pq1 = {"query": "Train station", "caption": "ARCHIVE A"}
            pq2 = {"query": "Cargo ship", "caption": "ARCHIVE B"}
        else:
            data = {"headline": f"{name}: THE REAL STORY", "verdict_stamp": "VERIFIED"}
            pq1 = {"query": "World map", "caption": "GLOBAL REACH"}
        shots.append({"type": st, "narration": nar, "photo_query": pq1, "photo2_query": pq2, "data": data})

    return {"topic": f"{name} Documentary Sample", "era_year": 1975, "map_region": {"lon0": -8.0, "lon1": 24.0, "lat_top": 56.0}, "shots": shots}


def plan_fast_cut_episode(ch: dict[str, Any], shot_count: int = 14, custom_topic: str = "auto", offline_only: bool = False) -> dict[str, Any]:
    """AI invents a brand-new, high-retention 14-shot fast-cut episode (~2.2-3.4s per shot!) unique to THIS channel."""
    dna = ch["dna"]
    if offline_only:
        return _offline_fallback(ch, shot_count)

    lang = dna["language"]
    lang_rules = (
        "Write narration and all on-screen labels in crisp, authoritative Sinhala Unicode (සිංහල, 7-11 words per fast shot!), while keeping `photo_query.query` in clean 2-3 word ENGLISH for Wikipedia/Openverse search!"
        if lang == "si"
        else f"Write crisp, punchy {lang.upper()} documentary narration: strictly 7 to 12 spoken words per shot so EVERY visual cut lasts only 2.2 to 3.4 seconds (fast viral YouTube pacing, NEVER lingering!). Write numbers/years in spoken words inside narration."
    )
    topic_directive = (
        f'TOPIC: "{custom_topic}"'
        if custom_topic and custom_topic.strip().lower() != "auto"
        else f'INVENT ONE fascinating, real, verifiable, counter-intuitive evergreen documentary topic that fits this exact channel card verbatim: {json.dumps(ch.get("concept_json") or {}, ensure_ascii=False)}'
    )

    prompt = f"""You are a senior viral YouTube documentary editor designing a FAST-CUT micro-documentary for channel "{ch['name']}" (slug: {ch['slug']}, engine: {dna['engine']}).
{topic_directive}

CRITICAL FAST-CUT & ANTI-TEMPLATE RULES:
1. Create EXACTLY {shot_count} rapid visual shots (so a ~42-second video has {shot_count} distinct visual changes = ~2.8 seconds per shot — ZERO static boring holds!).
2. {lang_rules}
3. NEVER repeat the same shot `type` two shots in a row! Use at least 9 DIFFERENT shot types across the {shot_count} shots!
4. Design a UNIQUE narrative arc suited to THIS channel's engine (`{dna['engine']}`) and topic — do NOT copy a fixed template!
5. Include REAL 2-3 word Wikipedia/Openverse search queries (`photo_query` / `photo2_query`) on at least 7 shots (specific famous landmarks, inventions, people, ships, cities, machines — NO generic words like "vintage photo").

AVAILABLE 15 SHOT TYPES & EXACT `data` FIELDS:
- `impact_hook`: photo_query={{query,caption}}, data={{badge, headline_top, headline_accent}}
- `zdepth_cutout`: photo_query={{query,caption}}, data={{kicker, giant_word (1-2 words!), bottom_words}}
- `stat_slam`: data={{eyebrow, from (int), to (int), prefix, suffix, unit, sublabel}}
- `split_compare`: photo_query={{query,caption}}, photo2_query={{query,caption}}, data={{left_title, left_value, left_sub, right_title, right_value, right_sub}}
- `doc_highlighter`: data={{header, date_label, segments:[{{text}},{{text,highlight:true}},{{text}}]}}
- `bar_chart_live`: data={{title, bars:[{{label,value (number),display,highlight}}]}} (2-4 bars)
- `line_chart_surge`: data={{title, peak_label, points:[{{label,value (number)}}]}} (4-5 points)
- `node_web_3d`: data={{title, center_label, nodes:[4 to 6 short strings]}}
- `geo_map_flight`: data={{origin:{{name,lon,lat}}, dest:{{name,lon,lat}}, focus_countries:[country names], route_label}}
- `blueprint_draw`: photo_query={{query,caption}}, data={{schematic_type:"tower|circuit|gears", stat_text, label}}
- `newspaper_flash`: photo_query={{query,caption}}, data={{masthead, headline, subhead}}
- `quote_spotlight`: data={{quote, author}}
- `timeline_rail`: data={{title, events:[{{year,label,highlight}}]}} (3-4 events)
- `photo_montage`: photo_query={{query,caption}}, photo2_query={{query,caption}}, data={{label_a, label_b}}
- `verdict_stamp`: photo_query={{query,caption}}, data={{headline, verdict_stamp (1-2 words)}}

Return STRICT JSON:
{{
  "topic": "...",
  "era_year": 1975,
  "map_region": {{"lon0": -10.0, "lon1": 28.0, "lat_top": 56.0}},
  "shots": [
    {{
      "type": "...",
      "narration": "7 to 12 spoken words for this fast 2.5s cut.",
      "photo_query": {{"query": "2-3 word real entity", "caption": "SHORT CAPTION"}} or null,
      "photo2_query": null,
      "data": {{...}}
    }}
  ]
}}
"""
    planned = _call_llm_json(prompt)
    if planned and isinstance(planned.get("shots"), list) and len(planned["shots"]) >= 8:
        clean = []
        prev = None
        for sc in planned["shots"]:
            st = str(sc.get("type") or "").strip()
            if st not in VALID_SHOTS:
                continue
            if st == prev:
                st = "stat_slam" if prev != "stat_slam" else "quote_spotlight"
            if not str(sc.get("narration") or "").strip():
                continue
            sc["type"] = st
            sc.setdefault("data", {})
            clean.append(sc)
            prev = st
        if len(clean) >= 8:
            planned["shots"] = clean
            planned.setdefault("era_year", 1980)
            planned.setdefault("map_region", {"lon0": -10.0, "lon1": 28.0, "lat_top": 55.0})
            print(f"[v6/ai] {ch['slug']} ({dna['engine']}): {len(clean)} fast shots -> {[s['type'] for s in clean]}", flush=True)
            return planned

    print(f"[v6/ai] WARN fallback storyboard used for {ch['slug']}", flush=True)
    return _offline_fallback(ch, shot_count)


def assemble_v6_plan(
    ch: dict[str, Any],
    storyboard: dict[str, Any],
    shot_timings: list[dict[str, Any]],
    photo_map: dict[str, dict],
    map_payload: dict[str, Any],
    total_duration: float,
    out_plan_json: str,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Attach non-repeating transitions, engine-specific camera moves, real photos, and frame-exact SFX cues."""
    dna = ch["dna"]
    eng = dna["engine"]
    rng = random.Random(f"{ch['slug']}:{storyboard.get('topic', '')}")

    tr_pool = ENGINE_TRANSITIONS.get(eng, ["whip_left", "zoom_punch", "flash_burn", "hard_cut"])
    cam_pool = ENGINE_CAMERAS.get(eng, ["push_in", "pan_left", "pull_out"])
    shape_lookup = {k.lower(): k for k in (map_payload.get("shapes") or {}).keys()}

    shots_out: list[dict[str, Any]] = []
    sfx_cues: list[dict[str, Any]] = [{"t": 0.0, "name": "boom", "gain": -14.5}]
    last_trs: list[str] = []

    for idx, (sc, tm) in enumerate(zip(storyboard["shots"], shot_timings)):
        t0, t1 = float(tm["start"]), float(tm["end"])
        if idx == len(storyboard["shots"]) - 1:
            t1 = round(total_duration, 3)

        # Pick transition with no_repeat_within=2
        cands = [t for t in tr_pool if t not in last_trs[-2:]] or tr_pool
        tr = "hard_cut" if idx == 0 else rng.choice(cands)
        last_trs.append(tr)
        cam = cam_pool[idx % len(cam_pool)]

        data = json.loads(json.dumps(sc.get("data") or {}))
        if sc["type"] == "geo_map_flight":
            fkeys = []
            for fc in data.get("focus_countries") or []:
                low = str(fc).lower().strip()
                if low in shape_lookup:
                    fkeys.append(shape_lookup[low])
                else:
                    for kl, kv in shape_lookup.items():
                        if low and (low in kl or kl in low):
                            fkeys.append(kv)
                            break
            data["focus_keys"] = fkeys

        shot_obj: dict[str, Any] = {
            "id": f"s{idx:02d}",
            "type": sc["type"],
            "start_s": round(t0, 3),
            "end_s": round(t1, 3),
            "transition": tr,
            "camera_move": cam,
            "data": data,
        }
        g1 = sc.get("_photo_slot")
        g2 = sc.get("_photo2_slot")
        if g1 and g1 in photo_map:
            shot_obj["photo"] = photo_map[g1]
        if g2 and g2 in photo_map:
            shot_obj["photo2"] = photo_map[g2]
        shots_out.append(shot_obj)

        # Fast-cut synced SFX
        if idx > 0:
            if tr in ("whip_left", "whip_up"):
                sfx_cues.append({"t": round(max(0.02, t0 - 0.08), 3), "name": "whip", "gain": -15.5})
            elif tr == "flash_burn":
                sfx_cues.append({"t": round(max(0.02, t0 - 0.08), 3), "name": "flash", "gain": -17.5})
            elif tr == "zoom_punch":
                sfx_cues.append({"t": round(t0, 3), "name": "pop", "gain": -14.5})
            elif tr == "split_wipe":
                sfx_cues.append({"t": round(t0, 3), "name": "paper", "gain": -16.0})

        if sc["type"] == "stat_slam":
            sfx_cues.append({"t": round(t0 + 0.1, 3), "name": "tick", "gain": -19.0})
            sfx_cues.append({"t": round(t0 + 0.4, 3), "name": "tick", "gain": -19.0})
        elif sc["type"] == "doc_highlighter":
            sfx_cues.append({"t": round(t0 + 0.25, 3), "name": "pen", "gain": -15.0})
        elif sc["type"] in ("newspaper_flash", "photo_montage"):
            sfx_cues.append({"t": round(t0 + 0.08, 3), "name": "shutter", "gain": -16.0})
        elif sc["type"] == "verdict_stamp":
            sfx_cues.append({"t": round(t0 + 0.28, 3), "name": "stamp", "gain": -10.5})
            sfx_cues.append({"t": round(t0 + 0.28, 3), "name": "boom", "gain": -14.0})

    fps = 24
    plan = {
        "fps": fps,
        "durationInFrames": int(round(total_duration * fps)) + 4,
        "durationSeconds": round(total_duration, 3),
        "topic": storyboard.get("topic", ch["name"]),
        "channel": dna,
        "audioFile": "v6/mix.wav",
        "shots": shots_out,
    }
    os.makedirs(os.path.dirname(out_plan_json) or ".", exist_ok=True)
    open(out_plan_json, "w", encoding="utf-8").write(json.dumps(plan, indent=2, ensure_ascii=False))
    return plan, sfx_cues
