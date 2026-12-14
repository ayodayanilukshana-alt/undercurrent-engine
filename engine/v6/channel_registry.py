#!/usr/bin/env python3
"""UNDERCURRENT V6 — Dynamic 15-Channel Registry & Anti-Template DNA Assigner.
Reads `db/channels.seed.json` directly from the repo (preserving all 15 channel cards verbatim!)
and gives EVERY channel a genuinely distinct Engine + Palette + Typography + Surface + Audio Bed."""
from __future__ import annotations
import json, os, sys
from typing import Any

# 15 Distinct Channel Visual DNA Archetypes spanning 5 genuinely different Render Engines:
#   CINE_CUT, STAGE_3D, VOX_PAPER, DOSSIER_DESK, VECTOR_STORY
DNA_PROFILES: list[dict[str, Any]] = [
    # 0 — CINE_CUT (Magnates Crimson Business Drama)
    {
        "profile_id": "cine_crimson",
        "engine": "CINE_CUT",
        "palette": {"bg": "#150406", "bg2": "#590b12", "surface": "#1c090c", "paper": "#f2eadb", "ink": "#181112", "text": "#ffffff", "muted": "#e0c8ca", "accent": "#e8272c", "accentRgb": "232,39,44", "accent2": "#24d665"},
        "typography": {"display": "oswald", "body": "baskerville", "upper": True},
        "surface": {"mode": "dark", "grid": True, "gridSize": 84, "gridOpacity": 0.11, "spotlight": True, "grainOpacity": 0.18, "vignette": 0.85, "tapeAccent": True},
        "camera": {"tilt3D": 3.5, "pushPct": 4.2, "shakeOnImpact": True},
        "audioBed": "magnates_pulse",
    },
    # 1 — STAGE_3D (Kreelux Obsidian 3D Spotlight)
    {
        "profile_id": "stage3d_noir",
        "engine": "STAGE_3D",
        "palette": {"bg": "#07080c", "bg2": "#1d2230", "surface": "#0e1118", "paper": "#e2ddd2", "ink": "#14151a", "text": "#f4f1ea", "muted": "#b8bcc8", "accent": "#dc2e34", "accentRgb": "220,46,52", "accent2": "#f2b84b"},
        "typography": {"display": "oswald", "body": "baskerville", "upper": True},
        "surface": {"mode": "dark", "grid": True, "gridSize": 110, "gridOpacity": 0.08, "spotlight": True, "grainOpacity": 0.20, "vignette": 0.90, "tapeAccent": False},
        "camera": {"tilt3D": 5.5, "pushPct": 3.8, "shakeOnImpact": True},
        "audioBed": "noir_drone",
    },
    # 2 — VOX_PAPER (Bright Warm Archival Editorial — LIGHT MODE!)
    {
        "profile_id": "vox_parchment",
        "engine": "VOX_PAPER",
        "palette": {"bg": "#f2ece0", "bg2": "#e4dac7", "surface": "#faf6ee", "paper": "#ffffff", "ink": "#181512", "text": "#181512", "muted": "#524a40", "accent": "#d94326", "accentRgb": "217,67,38", "accent2": "#1c6ea4"},
        "typography": {"display": "oswald", "body": "baskerville", "upper": True},
        "surface": {"mode": "light", "grid": True, "gridSize": 64, "gridOpacity": 0.08, "spotlight": False, "grainOpacity": 0.08, "vignette": 0.18, "tapeAccent": False},
        "camera": {"tilt3D": 1.2, "pushPct": 3.0, "shakeOnImpact": False},
        "audioBed": "tactical_pulse",
    },
    # 3 — DOSSIER_DESK (Vintage Archival Desk)
    {
        "profile_id": "dossier_warm",
        "engine": "DOSSIER_DESK",
        "palette": {"bg": "#15110e", "bg2": "#382c21", "surface": "#1f1914", "paper": "#efe6d2", "ink": "#1d1813", "text": "#f2ead8", "muted": "#cabfa8", "accent": "#b8262b", "accentRgb": "184,38,43", "accent2": "#dca03a"},
        "typography": {"display": "baskerville", "body": "courier", "upper": False},
        "surface": {"mode": "dark", "grid": False, "gridSize": 100, "gridOpacity": 0.03, "spotlight": True, "grainOpacity": 0.22, "vignette": 0.86, "tapeAccent": False},
        "camera": {"tilt3D": 1.8, "pushPct": 3.6, "shakeOnImpact": True},
        "audioBed": "projector",
    },
    # 4 — VECTOR_STORY (Royal Indigo & Gold Museum Cinema)
    {
        "profile_id": "vector_museum",
        "engine": "VECTOR_STORY",
        "palette": {"bg": "#0e1326", "bg2": "#1d2748", "surface": "#161e38", "paper": "#f5efe2", "ink": "#161924", "text": "#f8f4ea", "muted": "#bcc6de", "accent": "#e2a93b", "accentRgb": "226,169,59", "accent2": "#46c7b8"},
        "typography": {"display": "baskerville", "body": "baskerville", "upper": False},
        "surface": {"mode": "dark", "grid": False, "gridSize": 90, "gridOpacity": 0.04, "spotlight": True, "grainOpacity": 0.10, "vignette": 0.65, "tapeAccent": False},
        "camera": {"tilt3D": 2.2, "pushPct": 3.4, "shakeOnImpact": False},
        "audioBed": "editorial_warm",
    },
    # 5 — CINE_CUT (Dark Money Emerald & Neon Tape)
    {
        "profile_id": "cine_emerald",
        "engine": "CINE_CUT",
        "palette": {"bg": "#04140d", "bg2": "#0f4529", "surface": "#0a1c13", "paper": "#e4ece6", "ink": "#0e1711", "text": "#f2fff7", "muted": "#b2d6c0", "accent": "#18c964", "accentRgb": "24,201,100", "accent2": "#f5c542"},
        "typography": {"display": "oswald", "body": "baskerville", "upper": True},
        "surface": {"mode": "dark", "grid": True, "gridSize": 68, "gridOpacity": 0.10, "spotlight": True, "grainOpacity": 0.16, "vignette": 0.86, "tapeAccent": True},
        "camera": {"tilt3D": 3.8, "pushPct": 4.4, "shakeOnImpact": True},
        "audioBed": "wealth_beat",
    },
    # 6 — VOX_PAPER (Dark Maritime Tactical Cartography)
    {
        "profile_id": "vox_tactical_navy",
        "engine": "VOX_PAPER",
        "palette": {"bg": "#08141c", "bg2": "#132e40", "surface": "#0e202c", "paper": "#e6eff5", "ink": "#0d1a24", "text": "#eef8fc", "muted": "#a6cadc", "accent": "#ff5a36", "accentRgb": "255,90,54", "accent2": "#2ec4f1"},
        "typography": {"display": "oswald", "body": "courier", "upper": True},
        "surface": {"mode": "dark", "grid": True, "gridSize": 88, "gridOpacity": 0.09, "spotlight": True, "grainOpacity": 0.10, "vignette": 0.72, "tapeAccent": False},
        "camera": {"tilt3D": 2.6, "pushPct": 3.5, "shakeOnImpact": True},
        "audioBed": "tactical_pulse",
    },
    # 7 — STAGE_3D (Cyber Cobalt 3D Tech Forensic)
    {
        "profile_id": "stage3d_cobalt",
        "engine": "STAGE_3D",
        "palette": {"bg": "#060b16", "bg2": "#13244a", "surface": "#0c1528", "paper": "#e4eaf4", "ink": "#101626", "text": "#eff5ff", "muted": "#9fb4d8", "accent": "#3b82f6", "accentRgb": "59,130,246", "accent2": "#f97316"},
        "typography": {"display": "oswald", "body": "courier", "upper": True},
        "surface": {"mode": "dark", "grid": True, "gridSize": 104, "gridOpacity": 0.10, "spotlight": True, "grainOpacity": 0.14, "vignette": 0.86, "tapeAccent": False},
        "camera": {"tilt3D": 5.8, "pushPct": 4.0, "shakeOnImpact": True},
        "audioBed": "tactical_pulse",
    },
    # 8 — VOX_PAPER (Crisp Swiss Ivory & Teal Data Explainer — LIGHT MODE!)
    {
        "profile_id": "vox_swiss_teal",
        "engine": "VOX_PAPER",
        "palette": {"bg": "#eef3f2", "bg2": "#d8e4e2", "surface": "#ffffff", "paper": "#ffffff", "ink": "#102022", "text": "#102022", "muted": "#446064", "accent": "#0d9488", "accentRgb": "13,148,136", "accent2": "#e11d48"},
        "typography": {"display": "oswald", "body": "baskerville", "upper": True},
        "surface": {"mode": "light", "grid": True, "gridSize": 72, "gridOpacity": 0.09, "spotlight": False, "grainOpacity": 0.06, "vignette": 0.14, "tapeAccent": False},
        "camera": {"tilt3D": 1.4, "pushPct": 3.2, "shakeOnImpact": False},
        "audioBed": "editorial_warm",
    },
    # 9 — VECTOR_STORY (Warm Terracotta & Sandstone Ancient Engineering)
    {
        "profile_id": "vector_terracotta",
        "engine": "VECTOR_STORY",
        "palette": {"bg": "#1e1410", "bg2": "#4a2a1c", "surface": "#291b15", "paper": "#f5eadb", "ink": "#1f1510", "text": "#fbf2e4", "muted": "#d8bfb0", "accent": "#e06d3b", "accentRgb": "224,109,59", "accent2": "#e8c05a"},
        "typography": {"display": "baskerville", "body": "baskerville", "upper": False},
        "surface": {"mode": "dark", "grid": False, "gridSize": 96, "gridOpacity": 0.04, "spotlight": True, "grainOpacity": 0.14, "vignette": 0.72, "tapeAccent": False},
        "camera": {"tilt3D": 2.4, "pushPct": 3.5, "shakeOnImpact": False},
        "audioBed": "editorial_warm",
    },
    # 10 — DOSSIER_DESK (Cold-War Olive Military Blueprint Desk)
    {
        "profile_id": "dossier_olive",
        "engine": "DOSSIER_DESK",
        "palette": {"bg": "#111610", "bg2": "#2a3626", "surface": "#182016", "paper": "#ebe6d4", "ink": "#181d15", "text": "#eef2e6", "muted": "#b6c2ae", "accent": "#d97706", "accentRgb": "217,119,6", "accent2": "#dc2626"},
        "typography": {"display": "courier", "body": "courier", "upper": True},
        "surface": {"mode": "dark", "grid": True, "gridSize": 90, "gridOpacity": 0.06, "spotlight": True, "grainOpacity": 0.20, "vignette": 0.84, "tapeAccent": False},
        "camera": {"tilt3D": 2.0, "pushPct": 3.8, "shakeOnImpact": True},
        "audioBed": "projector",
    },
    # 11 — CINE_CUT (Royal Violet & Gold Power/Media Drama)
    {
        "profile_id": "cine_violet",
        "engine": "CINE_CUT",
        "palette": {"bg": "#12091c", "bg2": "#3b185c", "surface": "#1c102b", "paper": "#f2edf7", "ink": "#170f21", "text": "#f8f4ff", "muted": "#cabae0", "accent": "#a855f7", "accentRgb": "168,85,247", "accent2": "#facc15"},
        "typography": {"display": "oswald", "body": "baskerville", "upper": True},
        "surface": {"mode": "dark", "grid": True, "gridSize": 80, "gridOpacity": 0.09, "spotlight": True, "grainOpacity": 0.16, "vignette": 0.84, "tapeAccent": True},
        "camera": {"tilt3D": 3.8, "pushPct": 4.2, "shakeOnImpact": True},
        "audioBed": "magnates_pulse",
    },
    # 12 — STAGE_3D (Deep Crimson Amber Warning/Disaster 3D Stage)
    {
        "profile_id": "stage3d_amber",
        "engine": "STAGE_3D",
        "palette": {"bg": "#100c08", "bg2": "#362312", "surface": "#1a130d", "paper": "#efe5d4", "ink": "#1a140e", "text": "#faf2e6", "muted": "#d4bea6", "accent": "#f59e0b", "accentRgb": "245,158,11", "accent2": "#ef4444"},
        "typography": {"display": "oswald", "body": "courier", "upper": True},
        "surface": {"mode": "dark", "grid": True, "gridSize": 112, "gridOpacity": 0.09, "spotlight": True, "grainOpacity": 0.18, "vignette": 0.88, "tapeAccent": False},
        "camera": {"tilt3D": 5.2, "pushPct": 3.8, "shakeOnImpact": True},
        "audioBed": "noir_drone",
    },
    # 13 — VOX_PAPER (Warm Ochre Newspaper/Math Explainer — LIGHT MODE!)
    {
        "profile_id": "vox_ochre_math",
        "engine": "VOX_PAPER",
        "palette": {"bg": "#f5f0dc", "bg2": "#e5dbb8", "surface": "#fffdf5", "paper": "#ffffff", "ink": "#1a1710", "text": "#1a1710", "muted": "#58503c", "accent": "#2563eb", "accentRgb": "37,99,235", "accent2": "#dc2626"},
        "typography": {"display": "oswald", "body": "courier", "upper": True},
        "surface": {"mode": "light", "grid": True, "gridSize": 56, "gridOpacity": 0.09, "spotlight": False, "grainOpacity": 0.06, "vignette": 0.12, "tapeAccent": False},
        "camera": {"tilt3D": 1.2, "pushPct": 3.0, "shakeOnImpact": False},
        "audioBed": "wealth_beat",
    },
    # 14 — VECTOR_STORY (Deep Emerald & Gold Cultural / Sinhala Documentary Cinema)
    {
        "profile_id": "vector_sinhala_gold",
        "engine": "VECTOR_STORY",
        "palette": {"bg": "#0b1918", "bg2": "#183d38", "surface": "#122624", "paper": "#f6f0e2", "ink": "#121c1a", "text": "#f9f5eb", "muted": "#bad4ce", "accent": "#eab308", "accentRgb": "234,179,8", "accent2": "#f97316"},
        "typography": {"display": "baskerville", "body": "baskerville", "upper": False},
        "surface": {"mode": "dark", "grid": False, "gridSize": 92, "gridOpacity": 0.04, "spotlight": True, "grainOpacity": 0.12, "vignette": 0.68, "tapeAccent": False},
        "camera": {"tilt3D": 2.4, "pushPct": 3.4, "shakeOnImpact": False},
        "audioBed": "editorial_warm",
    },
]

# Fallback 15-channel seed ONLY if db/channels.seed.json does not exist
FALLBACK_CHANNELS: list[dict[str, Any]] = [
    {"slug": "the-price-then", "name": "The Price Then", "language": "en", "concept_json": {"premise": "Historical economics, corporate empires, prices and wealth shocks across eras"}},
    {"slug": "warnings-filed", "name": "Warnings Filed", "language": "en", "concept_json": {"premise": "Ignored warnings, near-misses, forensic investigations, and disasters before they struck"}},
    {"slug": "the-quiet-standard", "name": "The Quiet Standard", "language": "en", "concept_json": {"premise": "Hidden engineering standards, ISO rules, and everyday objects that quietly govern the world"}},
    {"slug": "second-draft", "name": "Second Draft", "language": "en", "concept_json": {"premise": "Famous inventions, treaties, and companies whose forgotten first drafts changed history"}},
    {"slug": "built-for-centuries", "name": "Built for Centuries", "language": "en", "concept_json": {"premise": "Ancient and modern structures engineered to survive millennia"}},
    {"slug": "forecast-autopsy", "name": "Forecast Autopsy", "language": "en", "concept_json": {"premise": "Bold financial, tech, and market predictions that went spectacularly wrong"}},
    {"slug": "chokepoint-atlas", "name": "Chokepoint Atlas", "language": "en", "concept_json": {"premise": "Maritime canals, straits, cables, and global supply-chain chokepoints"}},
    {"slug": "the-maintenance-files", "name": "The Maintenance Files", "language": "en", "concept_json": {"premise": "How invisible maintenance keeps power grids, bridges, aircraft, and subways alive"}},
    {"slug": "how-a-city-drinks", "name": "How a City Drinks", "language": "en", "concept_json": {"premise": "Urban megastructures, aqueducts, tunnels, and hidden municipal lifelines"}},
    {"slug": "evolved-engineering", "name": "Evolved Engineering", "language": "en", "concept_json": {"premise": "Biomimicry and natural designs reverse-engineered by scientists"}},
    {"slug": "border-lines", "name": "Border Lines", "language": "en", "concept_json": {"premise": "Strange borders, enclaves, and cartographic decisions that reshaped nations"}},
    {"slug": "monopoly-anatomy", "name": "Monopoly Anatomy", "language": "en", "concept_json": {"premise": "How dominant empires cornered industries and how rivals broke them"}},
    {"slug": "signal-lost", "name": "Signal Lost", "language": "en", "concept_json": {"premise": "Aviation, maritime, and space mysteries reconstructed from verified logs"}},
    {"slug": "small-math", "name": "Small Math", "language": "en", "concept_json": {"premise": "Counter-intuitive math, probability paradoxes, and tiny ratios with massive effects"}},
    {"slug": "nopenena-lowa", "name": "නොපෙනෙන ලොව", "language": "si", "concept_json": {"premise": "Hidden global engineering, science, and historical mysteries told in authoritative Sinhala"}},
]


def _pick_profile_index(ch: dict[str, Any], idx: int, used: set[int]) -> int:
    """Smartly match a channel's niche/language to its best visual engine while guaranteeing ZERO duplicate profiles across 15 channels!"""
    slug = str(ch.get("slug") or "").lower()
    lang = str(ch.get("language") or "en").lower()
    blob = (slug + " " + str(ch.get("name") or "") + " " + json.dumps(ch.get("concept_json") or {})).lower()

    preferred_order: list[int] = []
    if lang == "si" or "sinhala" in blob or "nopenena" in slug:
        preferred_order = [14, 4, 9]
    elif any(k in blob for k in ("price", "monopoly", "empire", "brand", "business", "company", "billion")):
        preferred_order = [0, 11, 5]
    elif any(k in blob for k in ("forecast", "money", "finance", "market", "wealth", "econom")):
        preferred_order = [5, 0, 13]
    elif any(k in blob for k in ("chokepoint", "canal", "atlas", "geopolit", "trade", "supply", "maritime")):
        preferred_order = [6, 2, 10]
    elif any(k in blob for k in ("warning", "mystery", "crime", "forensic", "lost", "heist", "crash", "disaster")):
        preferred_order = [1, 12, 7]
    elif any(k in blob for k in ("standard", "archive", "draft", "treaty", "border", "history", "dossier")):
        preferred_order = [3, 10, 2]
    elif any(k in blob for k in ("math", "number", "ratio", "stat", "city", "drink", "water")):
        preferred_order = [8, 13, 2]
    elif any(k in blob for k in ("centur", "ancient", "evolved", "nature", "bio", "architect")):
        preferred_order = [4, 9, 14]
    elif any(k in blob for k in ("mainten", "grid", "tech", "cyber", "chip", "ai")):
        preferred_order = [7, 6, 1]

    for cand in preferred_order:
        if cand not in used:
            return cand
    # Deterministic fallback: pick first unused profile in engine-interleaved order
    for cand in range(len(DNA_PROFILES)):
        p = (idx + cand) % len(DNA_PROFILES)
        if p not in used:
            return p
    return idx % len(DNA_PROFILES)


def load_all_channels(repo_root: str) -> list[dict[str, Any]]:
    seed_path = os.path.join(repo_root, "db", "channels.seed.json")
    raw_channels = None
    if os.path.exists(seed_path):
        try:
            data = json.loads(open(seed_path, "r", encoding="utf-8").read())
            if isinstance(data, list) and len(data) >= 1:
                raw_channels = data
                print(f"[v6/registry] loaded {len(data)} channels from db/channels.seed.json", file=sys.stderr, flush=True)
        except Exception as exc:
            print(f"[v6/registry] WARN could not parse db/channels.seed.json ({exc}); using fallback list", file=sys.stderr, flush=True)

    if not raw_channels:
        raw_channels = FALLBACK_CHANNELS
        print(f"[v6/registry] using built-in 15-channel fallback registry", file=sys.stderr, flush=True)

    used_profiles: set[int] = set()
    enriched: list[dict[str, Any]] = []
    for idx, ch in enumerate(raw_channels):
        p_idx = _pick_profile_index(ch, idx, used_profiles)
        used_profiles.add(p_idx)
        prof = json.loads(json.dumps(DNA_PROFILES[p_idx]))
        lang = str(ch.get("language") or "en").lower()
        if lang == "si":
            prof["typography"]["display"] = "sinhala"
            prof["typography"]["body"] = "sinhala"
            prof["typography"]["upper"] = False

        dna = {
            "slug": str(ch["slug"]),
            "name": str(ch["name"]),
            "language": lang,
            "engine": prof["engine"],
            "profile_id": prof["profile_id"],
            "palette": prof["palette"],
            "typography": prof["typography"],
            "surface": prof["surface"],
            "camera": prof["camera"],
            "audioBed": prof["audioBed"],
        }
        enriched.append({**ch, "dna": dna})
    return enriched


def get_channel_by_slug(repo_root: str, slug: str) -> dict[str, Any]:
    channels = load_all_channels(repo_root)
    for ch in channels:
        if ch["slug"] == slug:
            return ch
    raise ValueError(f"Channel slug not found: {slug}. Available: {[c['slug'] for c in channels]}")
