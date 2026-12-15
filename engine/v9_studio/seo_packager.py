#!/usr/bin/env python3
"""UNDERCURRENT V9.2 — Viral YouTube SEO Packager (Title, Description, Auto-Chapters, Tags, Pinned Comment)."""
from __future__ import annotations
import json, os, re, sys, urllib.request
from typing import Any


def _fmt_ts(sec: float) -> str:
    s = max(0, int(round(sec)))
    m, r = divmod(s, 60)
    return f"{m:02d}:{r:02d}"


def _extract_json(txt: str) -> dict[str, Any] | None:
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", txt.strip(), flags=re.IGNORECASE | re.MULTILINE)
    a, b = cleaned.find("{"), cleaned.rfind("}")
    if a < 0 or b <= a:
        return None
    try:
        return json.loads(cleaned[a : b + 1])
    except Exception:
        return None


def _call_seo_llm(prompt: str, timeout: int = 55) -> dict[str, Any] | None:
    relay_key = os.environ.get("RELAY_API_KEY", "").strip()
    relay_base = os.environ.get("RELAY_BASE_URL", "https://api.relaymodels.com/v1").rstrip("/")
    gemini_key = os.environ.get("GEMINI_API_KEY", "").strip()

    if relay_key:
        for model in ["qwen3.7-plus", "deepseek-v4-flash", "mimo-v2.6-pro"]:
            try:
                body = json.dumps({
                    "model": model,
                    "temperature": 0.65,
                    "max_tokens": 1800,
                    "messages": [
                        {"role": "system", "content": "You are a top YouTube growth & SEO strategist (Veritasium / After Skool niche). Return ONLY valid JSON."},
                        {"role": "user", "content": prompt},
                    ],
                }).encode("utf-8")
                req = urllib.request.Request(f"{relay_base}/chat/completions", data=body, headers={"Authorization": f"Bearer {relay_key}", "Content-Type": "application/json"})
                with urllib.request.urlopen(req, timeout=timeout) as r:
                    res = json.loads(r.read().decode("utf-8"))
                parsed = _extract_json(res["choices"][0]["message"]["content"])
                if parsed:
                    print(f"[v9.2/seo] SEO metadata generated via Relay:{model}", file=sys.stderr, flush=True)
                    return parsed
            except Exception as exc:
                print(f"[v9.2/seo] Relay:{model} skipped ({str(exc)[:80]})", file=sys.stderr, flush=True)

    if gemini_key:
        for gm in ["gemini-2.5-flash", "gemini-2.0-flash"]:
            try:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{gm}:generateContent?key={gemini_key}"
                body = json.dumps({"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"temperature": 0.65, "responseMimeType": "application/json"}}).encode("utf-8")
                req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
                with urllib.request.urlopen(req, timeout=timeout) as r:
                    res = json.loads(r.read().decode("utf-8"))
                parsed = _extract_json(res["candidates"][0]["content"]["parts"][0]["text"])
                if parsed:
                    print(f"[v9.2/seo] SEO metadata generated via Gemini:{gm}", file=sys.stderr, flush=True)
                    return parsed
            except Exception as exc:
                print(f"[v9.2/seo] Gemini:{gm} skipped ({str(exc)[:80]})", file=sys.stderr, flush=True)
    return None


def build_chapters_from_plan(plan: dict[str, Any]) -> list[dict[str, str]]:
    """Generate clean YouTube chapters (>= 10s apart, first at 00:00) from actual beat timestamps."""
    beats = plan.get("beats") or []
    if not beats:
        return [{"t": "00:00", "label": "Introduction"}]
    n = len(beats)
    step = max(1, n // 5)
    chapters = [{"t": "00:00", "label": str(beats[0].get("headline") or "The Paradox").title()[:48]}]
    last_s = 0.0
    for idx in range(step, n, step):
        b = beats[idx]
        st = float(b.get("start_s", 0.0))
        if st - last_s >= 12.0:
            lbl = str(b.get("headline") or f"Part {len(chapters) + 1}").strip()
            lbl = lbl.title() if lbl.isupper() else lbl
            chapters.append({"t": _fmt_ts(st), "label": lbl[:48]})
            last_s = st
    return chapters[:7]


def generate_youtube_metadata(plan: dict[str, Any], out_json: str, offline_only: bool = False) -> dict[str, Any]:
    topic = str(plan.get("topic") or "Whiteboard Documentary")
    angle = str(plan.get("angle") or "")
    lang = str(plan.get("language") or "en")
    thumb = plan.get("thumbnail") or {}
    chapters = build_chapters_from_plan(plan)
    chapter_block = "\n".join(f"{c['t']} {c['label']}" for c in chapters)

    ai_meta = None
    if not offline_only:
        prompt = f"""Package this whiteboard explainer video for maximum YouTube click-through rate & search discovery.
TOPIC: "{topic}"
ANGLE: "{angle}"
THUMBNAIL TEXT: "{thumb.get('line1', '')} {thumb.get('line2', '')} / {thumb.get('shock_number', '')}"
LANGUAGE: {lang}

RULES:
- `title`: High-CTR curiosity title, strictly <= 66 characters, complements the thumbnail without repeating the exact same 3 words, NO clickbait lies, NO ALL CAPS.
- `hook_paragraph`: 2–3 compelling opening sentences for the YouTube description (naturally includes main search keywords).
- `tags`: 14 to 18 targeted YouTube search tags (mix of broad + specific long-tail phrases, total characters under 420).
- `hashtags`: 3 clean hashtags (e.g. ["#psychology", "#whiteboardanimation", "#explainer"]).
- `pinned_comment`: One thoughtful open-ended question to spark viewer comments.

Return STRICT JSON:
{{
  "title": "...",
  "hook_paragraph": "...",
  "tags": ["..."],
  "hashtags": ["#...", "#...", "#..."],
  "pinned_comment": "..."
}}
"""
        ai_meta = _call_seo_llm(prompt)

    title = str((ai_meta or {}).get("title") or topic).strip()[:95]
    hook = str((ai_meta or {}).get("hook_paragraph") or f"{topic}. {angle}").strip()
    tags_raw = (ai_meta or {}).get("tags") or [
        "whiteboard animation", "explainer video", "psychology", "behavioral science",
        "hidden engineering", "how things work", "documentary", "critical thinking",
        "decision making", "education", "animated explainer",
    ]
    # Enforce YouTube's 500-char total tag limit cleanly
    tags: list[str] = []
    tot_chars = 0
    for tg in tags_raw:
        s = re.sub(r"[<>]", "", str(tg).strip())
        if s and tot_chars + len(s) + 2 < 460:
            tags.append(s)
            tot_chars += len(s) + 2

    hashtags = [str(h).strip() for h in ((ai_meta or {}).get("hashtags") or ["#whiteboardanimation", "#explainer", "#science"])[:3]]
    pinned = str((ai_meta or {}).get("pinned_comment") or "Have you ever experienced this in real life? Drop your story below!").strip()

    description = (
        f"{hook}\n\n"
        f"⏱️ CHAPTERS:\n{chapter_block}\n\n"
        f"📌 About this video:\n"
        f"An original hand-drawn whiteboard deep dive breaking down the hidden mechanics behind {topic}.\n\n"
        f"Disclosure: This educational animated explainer uses synthetic narration and procedural whiteboard animation.\n\n"
        f"{' '.join(hashtags)}"
    )[:4800]

    meta = {
        "title": title,
        "description": description,
        "tags": tags,
        "hashtags": hashtags,
        "chapters": chapters,
        "pinned_comment": pinned,
        "category_id": "27",  # 27 = Education
        "language": lang,
        "topic": topic,
    }
    os.makedirs(os.path.dirname(out_json) or ".", exist_ok=True)
    open(out_json, "w", encoding="utf-8").write(json.dumps(meta, indent=2, ensure_ascii=False))
    print(f"[v9.2/seo] title='{title}' tags={len(tags)} chapters={len(chapters)} -> {out_json}", file=sys.stderr, flush=True)
    return meta
