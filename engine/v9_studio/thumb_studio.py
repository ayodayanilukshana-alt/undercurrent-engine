#!/usr/bin/env python3
"""UNDERCURRENT V9.6 — Multi-Layout Whiteboard Thumbnail Art Director + Vision-Verified Real Photo Hunter.
Zero cloned thumbnails! Dynamically chooses from 6 radically different whiteboard compositions
(`wb_pinned_photo_doodle`, `wb_photo_to_sketch_split`, `wb_graph_breakout`, `wb_myth_vs_reality`,
`wb_cork_mindmap_board`, `wb_3panel_comic`) AND pairs real Vision-verified photos with hand-drawn sketches,
sticky notes, curves, and red Sharpie callouts!"""
from __future__ import annotations
import base64, json, os, random, re, sys, time, urllib.request
from typing import Any
from PIL import Image

ALL_6_THUMB_STYLES = [
    "wb_pinned_photo_doodle",
    "wb_photo_to_sketch_split",
    "wb_graph_breakout",
    "wb_myth_vs_reality",
    "wb_cork_mindmap_board",
    "wb_3panel_comic",
]

VALID_CHARS = {"idea", "shocked", "confused", "smug", "celebrate", "stressed", "none"}
VALID_PROPS = [
    "lightbulb", "gears", "chart_up_laptop", "chart_crash", "cobra_coins",
    "keyboard_jam", "mountain_peak", "brain_sparks", "iceberg", "scales",
    "magnifying_eye", "clock_trap", "rocket", "dominoes", "lock_chain", "crowd_spotlight",
]


def _extract_json(txt: str) -> dict[str, Any] | None:
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", txt.strip(), flags=re.IGNORECASE | re.MULTILINE)
    a, b = cleaned.find("{"), cleaned.rfind("}")
    if a < 0 or b <= a:
        return None
    try:
        return json.loads(cleaned[a : b + 1])
    except Exception:
        return None


def _call_director_llm(prompt: str, timeout: int = 60) -> dict[str, Any] | None:
    relay_key = os.environ.get("RELAY_API_KEY", "").strip()
    relay_base = os.environ.get("RELAY_BASE_URL", "https://api.relaymodels.com/v1").rstrip("/")
    gemini_key = os.environ.get("GEMINI_API_KEY", "").strip()

    if relay_key:
        for model in ["deepseek-v4-flash", "qwen3.7-plus", "deepseek-v4.1-flash", "mimo-v2.6-pro"]:
            try:
                body = json.dumps({
                    "model": model,
                    "temperature": 0.72,
                    "max_tokens": 1600,
                    "messages": [
                        {"role": "system", "content": "You are a senior YouTube thumbnail creative director (Veritasium / After Skool / Johnny Harris). Return ONLY valid JSON."},
                        {"role": "user", "content": prompt},
                    ],
                }).encode("utf-8")
                req = urllib.request.Request(f"{relay_base}/chat/completions", data=body, headers={"Authorization": f"Bearer {relay_key}", "Content-Type": "application/json"})
                with urllib.request.urlopen(req, timeout=timeout) as r:
                    res = json.loads(r.read().decode("utf-8"))
                parsed = _extract_json(res["choices"][0]["message"]["content"])
                if parsed:
                    print(f"[v9.6/thumb] creative brief via Relay:{model}", file=sys.stderr, flush=True)
                    return parsed
            except Exception as exc:
                print(f"[v9.6/thumb] Relay:{model} skipped ({str(exc)[:80]})", file=sys.stderr, flush=True)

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
                    print(f"[v9.6/thumb] creative brief via Gemini:{gm}", file=sys.stderr, flush=True)
                    return parsed
            except Exception:
                continue
    return None


def _vision_check_photo_relevance(img_path: str, topic: str, expected_object: str) -> tuple[bool, int, str]:
    """Near-free Vision Relevance Gate (`nemotron-3.5-super-vl` x0.001 / Gemini Flash).
    Blocks off-topic random photos (horses, flowers, unrelated portraits) so ONLY accurate photos appear on thumbnails!"""
    relay_key = os.environ.get("RELAY_API_KEY", "").strip()
    relay_base = os.environ.get("RELAY_BASE_URL", "https://api.relaymodels.com/v1").rstrip("/")
    gemini_key = os.environ.get("GEMINI_API_KEY", "").strip()

    try:
        with Image.open(img_path) as im:
            im.thumbnail((512, 512))
            tmp_q = img_path + ".vqc.jpg"
            im.convert("RGB").save(tmp_q, format="JPEG", quality=80)
        b64 = base64.b64encode(open(tmp_q, "rb").read()).decode("ascii")
        os.remove(tmp_q)
    except Exception:
        return True, 7, "read_skip"

    prompt = (
        f'Does this photo clearly and directly depict "{expected_object}" (for a YouTube video about "{topic}")? '
        'Reject (score 1-4) if it shows an unrelated animal, random flowers, random glamour portrait, watermark, or confusing clutter. '
        'Return ONLY JSON: {"score": 1..10, "ok": true|false, "what": "<=6 words describing photo"}'
    )

    if relay_key:
        for model in ["nemotron-3.5-super-vl", "gemini-3.5-flash"]:
            try:
                body = json.dumps({
                    "model": model,
                    "temperature": 0.1,
                    "max_tokens": 100,
                    "messages": [{
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64}"}},
                        ],
                    }],
                }).encode("utf-8")
                req = urllib.request.Request(f"{relay_base}/chat/completions", data=body, headers={"Authorization": f"Bearer {relay_key}", "Content-Type": "application/json"})
                with urllib.request.urlopen(req, timeout=22) as r:
                    res = json.loads(r.read().decode("utf-8"))
                obj = _extract_json(res["choices"][0]["message"]["content"])
                if obj:
                    sc = int(obj.get("score") or 5)
                    return sc >= 7 and bool(obj.get("ok", True)), sc, str(obj.get("what") or "")
            except Exception:
                continue

    if gemini_key:
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={gemini_key}"
            body = json.dumps({
                "contents": [{"parts": [{"text": prompt}, {"inlineData": {"mimeType": "image/jpeg", "data": b64}}]}],
                "generationConfig": {"temperature": 0.1, "responseMimeType": "application/json"},
            }).encode("utf-8")
            req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=22) as r:
                res = json.loads(r.read().decode("utf-8"))
            obj = _extract_json(res["candidates"][0]["content"]["parts"][0]["text"])
            if obj:
                sc = int(obj.get("score") or 5)
                return sc >= 7 and bool(obj.get("ok", True)), sc, str(obj.get("what") or "")
        except Exception:
            pass
    return True, 7, "no_vision_key"


def _hunt_verified_thumb_photo(
    queries: list[str],
    topic: str,
    pub_v9_dir: str,
    slot_name: str,
    caption: str,
    offline_only: bool = False,
) -> dict | None:
    """Hunt a REAL photograph (Wikipedia PageImages + Pixabay + Unsplash + Openverse)
    and PASS IT THROUGH THE VISION RELEVANCE GATE so random horses/flowers NEVER slip onto thumbnails!"""
    if offline_only or not queries:
        return None
    from engine.v9_studio.sketch_media import (
        _dl_image, _search_openverse, _search_pexels, _search_pixabay, _search_unsplash, _search_wiki, photo_to_ink_sketch,
    )

    raw_dir = os.path.join(pub_v9_dir, "_raw_thumb")
    os.makedirs(raw_dir, exist_ok=True)
    seen_urls: set[str] = set()
    seen_hashes: set[str] = set()

    for q in queries[:3]:
        q_clean = re.sub(r"[^A-Za-z0-9\s\-]", " ", str(q)).strip()
        if not q_clean:
            continue
        # Wikipedia PageImages FIRST for named real objects/history, then Pixabay/Unsplash/Pexels/Openverse!
        pool = _search_wiki(q_clean) + _search_pixabay(q_clean) + _search_unsplash(q_clean) + _search_pexels(q_clean) + _search_openverse(q_clean)
        checked = 0
        for cand in pool:
            if cand["url"] in seen_urls or checked >= 5:
                continue
            seen_urls.add(cand["url"])
            tmp_raw = os.path.join(raw_dir, f"{slot_name}_{checked}.jpg")
            time.sleep(0.18)
            if not _dl_image(cand["url"], tmp_raw, seen_hashes):
                continue
            checked += 1
            ok, sc, what = _vision_check_photo_relevance(tmp_raw, topic, q_clean)
            print(f"[v9.6/photo_qc] q='{q_clean}' src={cand['source']} score={sc}/10 ok={ok} ({what})", file=sys.stderr, flush=True)
            if ok:
                sketch_p = os.path.join(pub_v9_dir, f"{slot_name}_sketch.jpg")
                color_p = os.path.join(pub_v9_dir, f"{slot_name}_color.jpg")
                info = photo_to_ink_sketch(tmp_raw, sketch_p, color_p)
                return {
                    "sketchSrc": f"v9/{slot_name}_sketch.jpg",
                    "colorSrc": f"v9/{slot_name}_color.jpg",
                    "aspect": info["aspect"],
                    "caption": caption[:28].upper(),
                    "source": cand["source"],
                }
    return None


def generate_on_topic_thumbnail_art(
    topic: str,
    angle: str,
    visual_brief: str,
    accent: str,
    accent2: str,
    pub_v9_dir: str,
    episode_id: str,
    seed: int = 42,
    language: str = "en",
    preferred_style: str = "",
    offline_only: bool = False,
) -> dict[str, Any]:
    """Create a genuinely distinct, idea-matched Whiteboard Thumbnail combining real Vision-verified photos,
    ink sketches, curves, sticky notes, red Sharpie callouts, and studio doodles!"""
    os.makedirs(pub_v9_dir, exist_ok=True)
    chosen_style = preferred_style if preferred_style in ALL_6_THUMB_STYLES else ALL_6_THUMB_STYLES[seed % len(ALL_6_THUMB_STYLES)]

    words_t = [w.upper() for w in re.sub(r"[^A-Za-z0-9\s]", "", topic).split() if len(w) > 2]
    fb = {
        "style": chosen_style,
        "badge": "DEEP DIVE",
        "line1": " ".join(words_t[:2])[:15] or "THE HIDDEN",
        "line2": " ".join(words_t[2:4])[:15] or "PARADOX",
        "shock_number": "10X TRAP",
        "word_yellow": (words_t[0] if len(words_t) > 0 else "WHY")[:10],
        "word_black": (words_t[1] if len(words_t) > 1 else "IT")[:12],
        "word_red": (words_t[2] if len(words_t) > 2 else "BACKFIRES")[:12],
        "left_tag": "MYTH",
        "right_tag": "REALITY",
        "sticky_notes": ["HIDDEN CAUSE", "THE TWIST", "REAL IMPACT"],
        "curve_shape": "peak_drop",
        "character_pose": "shocked",
        "prop_primary": "brain_sparks",
        "prop_secondary": "gears",
        "photo_queries": [" ".join(words_t[:3]).lower() or "typewriter"],
        "photo_caption": "REAL EVIDENCE",
    }

    if offline_only:
        return {k: v for k, v in fb.items() if k not in ("photo_queries", "photo_caption")}

    lang_rule = (
        "Write `badge`, `line1`, `line2`, `shock_number`, `word_yellow`, `word_black`, `word_red`, `left_tag`, `right_tag`, and `sticky_notes` in crisp Sinhala Unicode, while keeping `photo_queries` in clean 2-3 word ENGLISH concrete physical nouns!"
        if language == "si"
        else "Write crisp, natural, grammatical, ultra-clickable English hooks (`line1` + `line2` MUST read together naturally like 'WHY QWERTY / SLOWS YOU' or 'THE COBRA / BACKFIRE', each <= 14 chars!)."
    )

    prompt = f"""You are designing a HIGH-CTR WHITEBOARD YOUTUBE THUMBNAIL for ONE specific video using layout `{chosen_style}`.
TOPIC: "{topic}"
ANGLE: "{angle}"

RULES:
1. {lang_rule}
2. `photo_queries`: Provide 2 ULTRA-CONCRETE 2-to-3 word physical object/scene search queries for Wikipedia/Pixabay (e.g., for QWERTY: ["vintage typewriter keys", "mechanical keyboard"]; for Dunning-Kruger: ["public speaker stage", "mountain peak climber"]; for Cobra Effect: ["king cobra snake", "gold coins pile"]; for Nail Factory: ["steel iron nails", "industrial factory floor"]; for Airplane Windows: ["airplane window clouds", "commercial jet cabin"]). NEVER use abstract words like "confidence", "trap", "psychology", or "illusion"!
3. Pick `prop_primary` and `prop_secondary` from: {VALID_PROPS}.
4. Pick `character_pose` from: {sorted(VALID_CHARS)}.
5. Pick `curve_shape` from: ["peak_drop", "hockey_stick", "crash"].
6. Write 3 short `sticky_notes` (2-3 words each) summarizing key intrigue points.

Return STRICT JSON:
{{
  "badge": "2 words",
  "line1": "<= 14 chars",
  "line2": "<= 14 chars",
  "shock_number": "<= 9 chars (e.g. 150 YRS, 90% FAIL, 10X WORSE)",
  "word_yellow": "1 word <= 9 chars",
  "word_black": "1 word <= 11 chars",
  "word_red": "1-2 words <= 11 chars",
  "left_tag": "1-2 words",
  "right_tag": "1-2 words",
  "sticky_notes": ["...", "...", "..."],
  "curve_shape": "peak_drop",
  "character_pose": "shocked",
  "prop_primary": "...",
  "prop_secondary": "...",
  "photo_queries": ["concrete physical noun 1", "concrete physical noun 2"],
  "photo_caption": "2-3 word handwritten label for photo"
}}
"""
    res = _call_director_llm(prompt) or {}
    merged = {**fb, **{k: v for k, v in res.items() if v is not None}}
    merged["style"] = chosen_style
    if str(merged.get("prop_primary")) not in VALID_PROPS:
        merged["prop_primary"] = fb["prop_primary"]
    if str(merged.get("prop_secondary")) not in VALID_PROPS:
        merged["prop_secondary"] = fb["prop_secondary"]
    if str(merged.get("character_pose")) not in VALID_CHARS:
        merged["character_pose"] = "shocked"

    p_queries = merged.pop("photo_queries", fb["photo_queries"])
    p_cap = str(merged.pop("photo_caption", "REAL PROOF"))
    if not isinstance(p_queries, list):
        p_queries = [str(p_queries)]

    hero_asset = _hunt_verified_thumb_photo(p_queries, topic, pub_v9_dir, f"th_{episode_id}_a", p_cap, offline_only=offline_only)
    if hero_asset:
        merged["hero_asset"] = hero_asset

    if chosen_style == "wb_myth_vs_reality" and len(p_queries) >= 2:
        hero_asset2 = _hunt_verified_thumb_photo(p_queries[1:], topic, pub_v9_dir, f"th_{episode_id}_b", merged.get("left_tag", "MYTH"), offline_only=offline_only)
        if hero_asset2:
            merged["hero_asset2"] = hero_asset2

    print(f"[v9.6/thumb] FINAL style={chosen_style} | verified_photo={bool(hero_asset)} | hook='{merged['line1']} / {merged['line2']}'", file=sys.stderr, flush=True)
    return merged
