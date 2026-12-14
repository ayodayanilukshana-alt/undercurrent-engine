#!/usr/bin/env python3
"""UNDERCURRENT V7 — 12 Radically Distinct Style Themes & Channel-to-Style Mapper (stdlib only)."""
from __future__ import annotations
import json, os, sys
from typing import Any

STYLES_12: dict[str, dict[str, Any]] = {
    "whiteboard_sketch": {
        "id": "whiteboard_sketch",
        "label": "Whiteboard / Sketch Animation",
        "bg": "#fafaf6", "bg2": "#f1f5f9", "surface": "#ffffff",
        "text": "#1e293b", "muted": "#475569", "accent": "#e11d48", "accentRgb": "225,29,72",
        "accent2": "#2563eb", "ink": "#1e293b", "audioBed": "editorial_warm",
        "transitions": ["wipe_right", "hard_cut", "whip_left"],
        "default_topic": "Why Most People Misjudge Compounding Percentages in Daily Life",
    },
    "kinetic_motion": {
        "id": "kinetic_motion",
        "label": "Kinetic Typography & Motion Graphics",
        "bg": "#0a0f1f", "bg2": "#182447", "surface": "#111a33",
        "text": "#f8fafc", "muted": "#cbd5e1", "accent": "#ff4d4d", "accentRgb": "255,77,77",
        "accent2": "#22d3ee", "ink": "#0a0f1f", "audioBed": "magnates_pulse",
        "transitions": ["whip_left", "zoom_punch", "whip_up", "wipe_right"],
        "default_topic": "How One Paper Size Standard Quietly Took Over 190 Countries",
    },
    "vector_character": {
        "id": "vector_character",
        "label": "2D Character / Vector Storytelling",
        "bg": "#93c5fd", "bg2": "#fef3c7", "surface": "#ffffff",
        "text": "#1e293b", "muted": "#475569", "accent": "#0d9488", "accentRgb": "13,148,136",
        "accent2": "#f59e0b", "ink": "#1a1d24", "audioBed": "editorial_warm",
        "transitions": ["whip_left", "wipe_right", "hard_cut"],
        "default_topic": "How an Accidental Mistake Created One of History's Smartest Designs",
    },
    "cinema_doc_broll": {
        "id": "cinema_doc_broll",
        "label": "Stock B-Roll + Documentary Voiceover",
        "bg": "#050608", "bg2": "#1c2028", "surface": "#101318",
        "text": "#f8f6f0", "muted": "#cbd5e1", "accent": "#eab308", "accentRgb": "234,179,8",
        "accent2": "#38bdf8", "ink": "#101318", "audioBed": "noir_drone",
        "transitions": ["flash_burn", "hard_cut", "zoom_punch"],
        "default_topic": "Inside the Forgotten Engineering That Still Keeps Great Cities Alive",
    },
    "isometric_3d": {
        "id": "isometric_3d",
        "label": "3D Render / Stylized CGI Loop",
        "bg": "#060a16", "bg2": "#14244a", "surface": "#0d162d",
        "text": "#f1f5f9", "muted": "#94a3b8", "accent": "#3b82f6", "accentRgb": "59,130,246",
        "accent2": "#06b6d4", "ink": "#060a16", "audioBed": "tactical_pulse",
        "transitions": ["zoom_punch", "whip_up", "flash_burn"],
        "default_topic": "How Underground Megastructures Move Billions of Liters of Water Daily",
    },
    "dark_mood_edit": {
        "id": "dark_mood_edit",
        "label": "Dark Aesthetic / Mood Edit",
        "bg": "#050608", "bg2": "#17141a", "surface": "#0d0d12",
        "text": "#f3f4f6", "muted": "#9ca3af", "accent": "#dc2626", "accentRgb": "220,38,38",
        "accent2": "#f59e0b", "ink": "#050608", "audioBed": "noir_drone",
        "transitions": ["flash_burn", "hard_cut"],
        "default_topic": "The Ignored Engineering Warning Written Three Years Before Disaster Struck",
    },
    "comic_manga": {
        "id": "comic_manga",
        "label": "Comic / Manga Panel Motion",
        "bg": "#fdf6e3", "bg2": "#fef08a", "surface": "#ffffff",
        "text": "#111111", "muted": "#374151", "accent": "#ef4444", "accentRgb": "239,68,68",
        "accent2": "#facc15", "ink": "#111111", "audioBed": "magnates_pulse",
        "transitions": ["zoom_punch", "whip_left", "whip_up", "hard_cut"],
        "default_topic": "The Audacious 1925 Con Man Who Sold the Eiffel Tower for Scrap Metal",
    },
    "map_timeline": {
        "id": "map_timeline",
        "label": "Map & Timeline Visual Explainer",
        "bg": "#08141c", "bg2": "#122c3d", "surface": "#0e202c",
        "text": "#f0f9ff", "muted": "#bae6fd", "accent": "#ff5a36", "accentRgb": "255,90,54",
        "accent2": "#2ec4f1", "ink": "#08141c", "audioBed": "tactical_pulse",
        "transitions": ["wipe_right", "whip_left", "zoom_punch"],
        "default_topic": "How One Eighty-Kilometer Canal Reshaped Global Maritime Trade Forever",
    },
    "ui_walkthrough": {
        "id": "ui_walkthrough",
        "label": "Screen Recording / Interactive UI Walkthrough",
        "bg": "#0b1120", "bg2": "#1e293b", "surface": "#0f172a",
        "text": "#f8fafc", "muted": "#94a3b8", "accent": "#10b981", "accentRgb": "16,185,129",
        "accent2": "#38bdf8", "ink": "#0f172a", "audioBed": "wealth_beat",
        "transitions": ["wipe_right", "hard_cut", "zoom_punch"],
        "default_topic": "Autopsy of Famous Tech Forecasts That Missed Reality by Orders of Magnitude",
    },
    "tactile_stopmotion": {
        "id": "tactile_stopmotion",
        "label": "Stop-Motion / Tactile Craft Look",
        "bg": "#b89b72", "bg2": "#8c6d46", "surface": "#f7efe1",
        "text": "#261e16", "muted": "#5c4d3c", "accent": "#c2410c", "accentRgb": "194,65,12",
        "accent2": "#eab308", "ink": "#261e16", "audioBed": "projector",
        "transitions": ["hard_cut", "whip_up", "wipe_right"],
        "default_topic": "The Surprising First Drafts of Everyday Objects We Never Knew Existed",
    },
    "retention_memecut": {
        "id": "retention_memecut",
        "label": "Fast-Paced Retention / Meme-Cut Edit",
        "bg": "#09090b", "bg2": "#27102a", "surface": "#18181b",
        "text": "#ffffff", "muted": "#e4e4e7", "accent": "#f43f5e", "accentRgb": "244,63,94",
        "accent2": "#facc15", "ink": "#09090b", "audioBed": "wealth_beat",
        "transitions": ["zoom_punch", "whip_left", "hard_cut", "whip_up"],
        "default_topic": "Why a Coned Train Wheel Secretly Keeps High-Speed Rail From Derailing",
    },
    "cozy_lofi": {
        "id": "cozy_lofi",
        "label": "Cozy Lo-Fi / Ambient Visual Loop",
        "bg": "#1b1726", "bg2": "#2a2038", "surface": "#231c33",
        "text": "#fef3c7", "muted": "#e9d5ff", "accent": "#fbbf24", "accentRgb": "251,191,36",
        "accent2": "#a78bfa", "ink": "#1b1726", "audioBed": "editorial_warm",
        "transitions": ["flash_burn", "hard_cut"],
        "default_topic": "How Ancient Roman Marine Concrete Quietly Grows Stronger Over Two Thousand Years",
    },
}

STYLE_ORDER = list(STYLES_12.keys())


def _match_best_style(ch: dict[str, Any], idx: int, used: set[str]) -> str:
    blob = (
        str(ch.get("slug") or "")
        + " "
        + str(ch.get("name") or "")
        + " "
        + json.dumps(ch.get("concept_json") or {}, ensure_ascii=False)
    ).lower()
    lang = str(ch.get("language") or "en").lower()

    prefs: list[str] = []
    if any(k in blob for k in ("map", "chokepoint", "atlas", "border", "canal", "geopolit", "route", "war")):
        prefs = ["map_timeline", "cinema_doc_broll", "isometric_3d"]
    elif any(k in blob for k in ("forecast", "autopsy", "data", "market", "audit", "software", "tool", "ai")):
        prefs = ["ui_walkthrough", "kinetic_motion", "whiteboard_sketch"]
    elif any(k in blob for k in ("math", "ratio", "psych", "learn", "explain", "finance", "small")):
        prefs = ["whiteboard_sketch", "retention_memecut", "ui_walkthrough"]
    elif any(k in blob for k in ("warning", "mystery", "lost", "signal", "dark", "disaster", "stoic")):
        prefs = ["dark_mood_edit", "comic_manga", "cinema_doc_broll"]
    elif any(k in blob for k in ("scam", "crime", "monopoly", "rival", "price", "empire", "thriller")):
        prefs = ["comic_manga", "kinetic_motion", "dark_mood_edit"]
    elif any(k in blob for k in ("draft", "craft", "quirk", "object", "everyday", "diy")):
        prefs = ["tactile_stopmotion", "whiteboard_sketch", "vector_character"]
    elif any(k in blob for k in ("city", "drink", "mainten", "grid", "infra", "3d", "space", "future")):
        prefs = ["isometric_3d", "map_timeline", "kinetic_motion"]
    elif any(k in blob for k in ("centur", "ancient", "evolved", "nature", "calm", "sleep", "study")):
        prefs = ["cozy_lofi", "cinema_doc_broll", "vector_character"]
    elif any(k in blob for k in ("standard", "quiet", "business", "tech", "news", "product")):
        prefs = ["kinetic_motion", "ui_walkthrough", "retention_memecut"]
    elif lang == "si" or any(k in blob for k in ("story", "life", "lesson", "nopenena", "sinhala")):
        prefs = ["vector_character", "cozy_lofi", "cinema_doc_broll"]

    for p in prefs:
        if p not in used:
            return p
    for s in STYLE_ORDER:
        if s not in used:
            return s
    return STYLE_ORDER[idx % len(STYLE_ORDER)]


def load_channels_with_12_styles(repo_root: str) -> list[dict[str, Any]]:
    seed_path = os.path.join(repo_root, "db", "channels.seed.json")
    raw = None
    if os.path.exists(seed_path):
        try:
            data = json.loads(open(seed_path, "r", encoding="utf-8").read())
            if isinstance(data, list) and len(data) > 0:
                raw = data
                print(f"[v7/registry] loaded {len(data)} channels from db/channels.seed.json", file=sys.stderr, flush=True)
        except Exception as exc:
            print(f"[v7/registry] WARN seed parse error ({exc})", file=sys.stderr, flush=True)

    if not raw:
        raw = [
            {"slug": f"ch-{sid.replace('_', '-')}", "name": STYLES_12[sid]["label"], "language": "en", "concept_json": {"style": sid}}
            for sid in STYLE_ORDER
        ]
        print("[v7/registry] using 12 built-in style showcase channels", file=sys.stderr, flush=True)

    used: set[str] = set()
    out: list[dict[str, Any]] = []
    for idx, ch in enumerate(raw):
        sid = _match_best_style(ch, idx, used)
        used.add(sid)
        out.append({**ch, "style_id": sid, "style": STYLES_12[sid]})
    return out


def build_12_style_showcase_jobs(repo_root: str) -> list[dict[str, Any]]:
    """Build EXACTLY 12 jobs — one for EVERY ONE of the 12 radically distinct styles!
    Pairs each style with its best matching channel from db/channels.seed.json if available."""
    channels = load_channels_with_12_styles(repo_root)
    by_style: dict[str, dict[str, Any]] = {}
    for ch in channels:
        if ch["style_id"] not in by_style:
            by_style[ch["style_id"]] = ch

    jobs = []
    for sid in STYLE_ORDER:
        if sid in by_style:
            ch = by_style[sid]
            jobs.append({"job_key": f"{sid}__{ch['slug']}", "style_id": sid, "channel_slug": ch["slug"], "channel_name": ch["name"], "language": str(ch.get("language") or "en")})
        else:
            jobs.append({"job_key": sid, "style_id": sid, "channel_slug": sid.replace("_", "-"), "channel_name": STYLES_12[sid]["label"], "language": "en"})
    return jobs
