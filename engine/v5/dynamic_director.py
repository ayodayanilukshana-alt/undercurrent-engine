#!/usr/bin/env python3
"""UNDERCURRENT V5 — 100% Dynamic AI Senior-Editor Director & Spatial Layout Engine.
NO hardcoded story structures! RelayModels AI (with Gemini free overflow) dynamically invents
each video's unique beat sequence from 12 Senior-Editor spatial modules based on the story,
channel niche, and Visual World — then Python places every module on a randomized zero-collision
spatial path with exact TTS-synced gliding WorldCam keyframes and frame-exact foley SFX."""
from __future__ import annotations
import json, os, random, re, urllib.request
from typing import Any

WORLD_AUDIO_BED = {
    "magnates_crimson": ("magnates_pulse", -17.5),
    "wealth_emerald": ("wealth_beat", -18.0),
    "vintage_dossier": ("projector", -23.0),
    "noir_3d_archive": ("noir_drone", -18.5),
    "tactical_atlas": ("tactical_pulse", -18.5),
    "editorial_cinema": ("editorial_warm", -19.0),
}

CHANNEL_PRESETS = {
    "magnates_crimson": {
        "channel_slug": "the-price-then",
        "niche": "Dramatic business empires, rivalries, rise-and-fall corporate sagas (MagnatesMedia vibe)",
        "language": "en",
        "preferred_openers": ["magnates_impact_title"],
        "preferred_modules": ["magnates_impact_title", "magnates_cutout_stage", "spotlight_stat", "financial_bar_compare", "network_node_graph", "living_geo_map", "evidence_doc_highlight"],
        "default_topic": "How Sony Turned a Bombed Tokyo Radio Shop into a Global Empire",
    },
    "wealth_emerald": {
        "channel_slug": "forecast-autopsy",
        "niche": "Hidden wealth, dark money networks, financial mysteries, billionaire economics",
        "language": "en",
        "preferred_openers": ["magnates_impact_title", "spotlight_stat"],
        "preferred_modules": ["magnates_impact_title", "spotlight_stat", "network_node_graph", "financial_bar_compare", "magnates_cutout_stage", "evidence_doc_highlight"],
        "default_topic": "Why Thousands of Silent Billionaires Never Appear on Rich Lists",
    },
    "vintage_dossier": {
        "channel_slug": "the-quiet-standard",
        "niche": "Hidden engineering standards, archival inventions, true historical case files",
        "language": "en",
        "preferred_openers": ["date_roll_hero"],
        "preferred_modules": ["date_roll_hero", "archival_print_pair", "envelope_dispatch", "blueprint_schematic", "evidence_doc_highlight", "living_geo_map", "evidence_string_board"],
        "default_topic": "How the 1925 Eiffel Tower Scrap Metal Scam Fooled Paris",
    },
    "noir_3d_archive": {
        "channel_slug": "warnings-filed",
        "niche": "True mysteries, unsolved heists, covert operations, ignored warnings in history",
        "language": "en",
        "preferred_openers": ["date_roll_hero", "magnates_impact_title"],
        "preferred_modules": ["date_roll_hero", "evidence_doc_highlight", "archival_print_pair", "living_geo_map", "spotlight_stat", "evidence_string_board"],
        "default_topic": "The 1971 D.B. Cooper Skyjacking That Vanished Into the Night",
    },
    "tactical_atlas": {
        "channel_slug": "chokepoint-atlas",
        "niche": "Geopolitics, maritime chokepoints, global supply chains, energy & water infrastructure",
        "language": "en",
        "preferred_openers": ["magnates_impact_title", "date_roll_hero"],
        "preferred_modules": ["magnates_impact_title", "living_geo_map", "financial_bar_compare", "blueprint_schematic", "network_node_graph", "spotlight_stat", "archival_print_pair"],
        "default_topic": "How One Narrow Canal Controls Twelve Percent of All Global Trade",
    },
    "editorial_cinema": {
        "channel_slug": "built-for-centuries",
        "niche": "Ancient engineering marvels, enduring architecture, timeless science & cultural wonders",
        "language": "en",
        "preferred_openers": ["magnates_impact_title", "date_roll_hero"],
        "preferred_modules": ["magnates_impact_title", "blueprint_schematic", "archival_print_pair", "evidence_doc_highlight", "living_geo_map", "financial_bar_compare", "spotlight_stat"],
        "default_topic": "How Ancient Roman Concrete Still Grows Stronger Under the Sea",
    },
}

# Distinct offline emergency fallbacks (ONLY used if Relay + Gemini keys are completely offline!)
FALLBACK_BY_WORLD: dict[str, dict[str, Any]] = {
    "magnates_crimson": {
        "topic": "How Sony Turned a Bombed Tokyo Radio Shop into a Global Empire",
        "era_year": 1955,
        "map_region": {"lon0": 122.0, "lon1": 152.0, "lat_top": 46.0},
        "scenes": [
            {
                "type": "magnates_impact_title",
                "narration": "Tokyo, nineteen forty-six. Inside a bomb-damaged department store, two young engineers bet everything on fixing broken radios.",
                "photo_queries": [{"slot": "photo", "query": "Tokyo 1945 ruins", "caption": "TOKYO · POSTWAR 1946"}],
                "data": {"badge": "TOKYO · 1946", "headline_top": "FROM BURNT RUINS", "headline_accent": "TO GLOBAL EMPIRE"},
            },
            {
                "type": "magnates_cutout_stage",
                "narration": "Akio Morita and Masaru Ibuka built a pocket transistor radio so small it changed how the entire planet listened to music.",
                "photo_queries": [{"slot": "photo", "query": "Sony Walkman", "caption": "PORTABLE AUDIO REVOLUTION"}],
                "data": {"kicker": "THE BREAKTHROUGH", "top_words": "MADE IN JAPAN", "bottom_words": "REDEFINED", "caption": "Transistor radios & the Walkman turned Sony into a household name."},
            },
            {
                "type": "spotlight_stat",
                "narration": "Everyone mocked the Walkman at launch. Morita vowed to resign if it missed thirty thousand units. It sold three hundred eighty-five million.",
                "photo_queries": [],
                "data": {"eyebrow": "WALKMAN UNITS SOLD WORLDWIDE", "from": 30, "to": 385, "suffix": "M", "unit": "UNITS SOLD", "sublabel": "The portable cassette player critics called a foolish gamble.", "stamp": "WORLD HIT"},
            },
            {
                "type": "financial_bar_compare",
                "narration": "Then came the ultimate betrayal. After Nintendo walked away from their CD console deal, Sony launched PlayStation and crushed the market.",
                "photo_queries": [],
                "data": {
                    "title": "GAMES RELEASED · CONSOLE WAR",
                    "bars": [
                        {"label": "NINTENDO 64 LIBRARY", "value": 400, "display": "400 GAMES"},
                        {"label": "SONY PLAYSTATION 1", "value": 7900, "display": "7,900+ GAMES", "highlight": True},
                    ],
                },
            },
            {
                "type": "network_node_graph",
                "narration": "By uniting electronics, compact discs, cinema, and gaming under one roof, Sony built an interlocking empire spanning five industries.",
                "photo_queries": [],
                "data": {"title": "THE SONY ECOSYSTEM", "center_label": "SONY CORP", "nodes": ["PLAYSTATION", "SONY MUSIC", "PICTURES", "SENSORS", "TRINITRON", "WALKMAN"]},
            },
            {
                "type": "evidence_doc_highlight",
                "narration": "All of it began with a single promise: to turn a label the world once dismissed into the gold standard of engineering.",
                "photo_queries": [],
                "data": {
                    "header": "FOUNDING PROSPECTUS · 1946",
                    "date_label": "TOKYO TELECOM ENG.",
                    "segments": [
                        {"text": "We shall establish an ideal factory that stresses a spirit of freedom and open-mindedness, where engineers can build "},
                        {"text": "technology the world has never seen", "highlight": True},
                        {"text": " and earn global respect for "},
                        {"text": "Japanese precision.", "highlight": True},
                    ],
                    "stamp": "$100B+ LEGACY",
                },
            },
        ],
    },
    "wealth_emerald": {
        "topic": "Why Thousands of Silent Billionaires Never Appear on Rich Lists",
        "era_year": 2010,
        "map_region": {"lon0": -12.0, "lon1": 24.0, "lat_top": 56.0},
        "scenes": [
            {
                "type": "spotlight_stat",
                "narration": "Public rich lists count roughly two thousand seven hundred eighty-one billionaires worldwide. Together, they hold over fourteen trillion dollars.",
                "photo_queries": [],
                "data": {"eyebrow": "OFFICIAL FORBES GLOBAL COUNT", "from": 1200, "to": 2781, "unit": "BILLIONAIRES", "sublabel": "Combined tracked net worth exceeds $14.2 trillion worldwide."},
            },
            {
                "type": "magnates_cutout_stage",
                "narration": "Yet wealth analysts quietly admit the real number is far larger. The richest private families hire entire offices to stay completely invisible.",
                "photo_queries": [{"slot": "photo", "query": "Wall Street New York Stock Exchange", "caption": "PRIVATE CAPITAL MARKETS"}],
                "data": {"kicker": "SHADOW WEALTH", "top_words": "INVISIBLE", "bottom_words": "FORTUNES", "caption": "Private holdings, trusts, and sovereign wealth rarely file public disclosures."},
            },
            {
                "type": "network_node_graph",
                "narration": "Instead of holding stock under their own name, hidden fortunes move through layered family offices, offshore trusts, and private real estate.",
                "photo_queries": [],
                "data": {"title": "HOW PRIVATE WEALTH HIDES", "center_label": "FAMILY OFFICE", "nodes": ["TRUSTS", "PRIVATE EQ", "SWISS BANKS", "REAL ESTATE", "ART VAULTS", "HOLDCO"]},
            },
            {
                "type": "evidence_doc_highlight",
                "narration": "Even rich-list editors openly concede that if a founder sold a private business decades ago and compounded quietly, nobody could track it.",
                "photo_queries": [],
                "data": {
                    "header": "WEALTH VALUATION NOTE",
                    "date_label": "PRIVATE EQUITY AUDIT",
                    "segments": [
                        {"text": "If an entrepreneur sold a private company for "},
                        {"text": "$250 million in the 1990s", "highlight": True},
                        {"text": " and compounded quietly in index funds and land, public trackers would have "},
                        {"text": "zero visibility into the fortune.", "highlight": True},
                    ],
                    "stamp": "UNTRACKED",
                },
            },
            {
                "type": "financial_bar_compare",
                "narration": "Compare visible public stock fortunes against the vast pool of private global wealth tucked inside unlisted corporations and family trusts.",
                "photo_queries": [],
                "data": {
                    "title": "TRACKED VS. ESTIMATED GLOBAL WEALTH ($T)",
                    "bars": [
                        {"label": "PUBLIC BILLIONAIRE LISTS", "value": 14, "display": "$14.2T"},
                        {"label": "OFFSHORE & PRIVATE TRUSTS", "value": 36, "display": "$36T+ EST.", "highlight": True},
                    ],
                },
            },
            {
                "type": "archival_print_pair",
                "narration": "In modern finance, the loudest names make the magazine covers, while the quietest fortunes shape markets from the shadows.",
                "photo_queries": [
                    {"slot": "photo_a", "query": "Zurich Paradeplatz bank", "caption": "ZURICH · PRIVATE BANKING"},
                    {"slot": "photo_b", "query": "United States one hundred dollar bill", "caption": "GLOBAL RESERVE CURRENCY"},
                ],
                "data": {"label_a": "ZERO PUBLIC FILINGS", "label_b": "SILENT CAPITAL", "label_c": "COMPOUNDING QUIETLY"},
            },
        ],
    },
    "vintage_dossier": {
        "topic": "How the 1925 Eiffel Tower Scrap Metal Scam Fooled Paris",
        "era_year": 1925,
        "map_region": {"lon0": -5.0, "lon1": 21.0, "lat_top": 54.0},
        "scenes": [
            {
                "type": "date_roll_hero",
                "narration": "Paris, May nineteen twenty-five. The Eiffel Tower is rusting, expensive, and rumor says the city wants it torn down.",
                "photo_queries": [],
                "data": {"eyebrow": "PARIS · MAY", "year_from": 1889, "year_to": 1925, "subtitle": "THE IMPOSSIBLE SCRAP DEAL"},
            },
            {
                "type": "archival_print_pair",
                "narration": "Enter Victor Lustig, a soft-spoken con man with forged Ministry stationery and an audacious plan to sell the landmark for scrap.",
                "photo_queries": [
                    {"slot": "photo_a", "query": "Eiffel Tower", "caption": "EIFFEL TOWER · PARIS"},
                    {"slot": "photo_b", "query": "Victor Lustig", "caption": "VICTOR LUSTIG · ARCHIVE"},
                ],
                "data": {"label_a": "VICTOR LUSTIG", "label_b": "45 KNOWN ALIASES", "label_c": "CHAMP DE MARS"},
            },
            {
                "type": "envelope_dispatch",
                "narration": "He mails official-looking invitations to six of Paris's biggest scrap metal dealers for a secret briefing at the Hotel de Crillon.",
                "photo_queries": [],
                "data": {"header": "MINISTRY OF POSTS & TELEGRAPHS", "labels": ["POISSON METALS", "DUPONT SCRAP", "MOREAU IRON", "LAURENT FOUNDRY", "BERNARD STEEL", "GIRARD SALVAGE"]},
            },
            {
                "type": "blueprint_schematic",
                "narration": "Inside a luxury suite, Lustig pitches seven thousand three hundred tons of wrought iron, demanding total secrecy to avoid public outrage.",
                "photo_queries": [{"slot": "photo", "query": "Hotel de Crillon Paris", "caption": "HOTEL DE CRILLON · PARIS"}],
                "data": {"schematic_type": "tower", "stat_text": "BUILT 1889 · PARIS", "label": "7,300 TONS OF IRON"},
            },
            {
                "type": "living_geo_map",
                "narration": "Dealer Andre Poisson pays a seventy-thousand-franc bribe in cash. Hours later, Lustig boards an express train straight to Vienna.",
                "photo_queries": [],
                "data": {
                    "origin": {"name": "PARIS", "lon": 2.35, "lat": 48.86},
                    "dest": {"name": "VIENNA", "lon": 16.37, "lat": 48.21},
                    "focus_countries": [{"name": "France", "role": "defender"}, {"name": "Austria", "role": "aggressor"}],
                    "vehicle": "train",
                },
            },
            {
                "type": "evidence_string_board",
                "narration": "Poisson is too humiliated to call the police. Weeks later, seeing zero headlines, Lustig returns to Paris and tries the scam a second time.",
                "photo_queries": [
                    {"slot": "photo_left", "query": "French franc banknote", "caption": "70,000 FRANCS IN CASH"},
                    {"slot": "photo_center", "query": "Paris 1920s street", "caption": "ZERO PRESS HEADLINES"},
                    {"slot": "photo_right", "query": "Vienna Ringstrasse", "caption": "ESCAPE TO VIENNA"},
                ],
                "data": {"left_label": "BRIBE PAID", "right_label": "RETURNED TO PARIS", "verdict_stamp": "SOLD TWICE"},
            },
        ],
    },
    "noir_3d_archive": {
        "topic": "The 1971 D.B. Cooper Skyjacking That Vanished Into the Night",
        "era_year": 1971,
        "map_region": {"lon0": -128.0, "lon1": -110.0, "lat_top": 50.0},
        "scenes": [
            {
                "type": "date_roll_hero",
                "narration": "November twenty-fourth, nineteen seventy-one. A quiet man in a dark suit buys a one-way ticket under the name Dan Cooper.",
                "photo_queries": [],
                "data": {"eyebrow": "PORTLAND TO SEATTLE", "year_from": 1965, "year_to": 1971, "subtitle": "FLIGHT 305 · CASE NORJAK"},
            },
            {
                "type": "evidence_doc_highlight",
                "narration": "Minutes after takeoff, he hands a flight attendant a neatly written note claiming he has a bomb inside his briefcase.",
                "photo_queries": [],
                "data": {
                    "header": "FBI CASE FILE · NORJAK",
                    "date_label": "NOV 24, 1971",
                    "segments": [
                        {"text": "Passenger in seat 18C demanded "},
                        {"text": "$200,000 in unmarked twenty-dollar bills", "highlight": True},
                        {"text": " and four parachutes upon landing at "},
                        {"text": "Seattle-Tacoma Airport.", "highlight": True},
                    ],
                    "stamp": "UNSOLVED",
                },
            },
            {
                "type": "archival_print_pair",
                "narration": "Authorities photographed every single serial number on ten thousand twenty-dollar bills before delivering the ransom to the Boeing 727.",
                "photo_queries": [
                    {"slot": "photo_a", "query": "D. B. Cooper", "caption": "FBI COMPOSITE SKETCH"},
                    {"slot": "photo_b", "query": "Boeing 727", "caption": "BOEING 727 · REAR AIRSTAIR"},
                ],
                "data": {"label_a": "SEAT 18C", "label_b": "10,000 MARKED BILLS", "label_c": "REAR AIRSTAIR"},
            },
            {
                "type": "living_geo_map",
                "narration": "Ordering the pilots south toward Reno at ten thousand feet in freezing rain, Cooper lowered the rear staircase and stepped into the dark.",
                "photo_queries": [],
                "data": {
                    "origin": {"name": "SEATTLE", "lon": -122.33, "lat": 47.60},
                    "dest": {"name": "RENO", "lon": -119.81, "lat": 39.53},
                    "focus_countries": [{"name": "United States", "role": "defender"}],
                    "vehicle": "plane",
                },
            },
            {
                "type": "spotlight_stat",
                "narration": "Nine years later, a boy digging on a river sandbar found five thousand eight hundred dollars of the rotting ransom bills. Nothing else ever surfaced.",
                "photo_queries": [],
                "data": {"eyebrow": "RECOVERED ON TENA BAR · 1980", "from": 0, "to": 5800, "prefix": "$", "unit": "FOUND IN SAND", "sublabel": "Serial numbers matched FBI records; the remaining $194,200 vanished.", "stamp": "COLD CASE"},
            },
            {
                "type": "evidence_string_board",
                "narration": "After forty-five years and over a thousand suspects, the FBI suspended the investigation. To this day, it remains aviation's only unsolved skyjacking.",
                "photo_queries": [
                    {"slot": "photo_left", "query": "Columbia River Washington", "caption": "COLUMBIA RIVER SEARCH"},
                    {"slot": "photo_center", "query": "Parachute vintage", "caption": "FOUR PARACHUTES ISSUED"},
                    {"slot": "photo_right", "query": "Seattle Tacoma Airport", "caption": "SEATTLE TARMAC · 1971"},
                ],
                "data": {"left_label": "TENA BAR FIND", "right_label": "1,000+ SUSPECTS", "verdict_stamp": "NEVER FOUND"},
            },
        ],
    },
    "tactical_atlas": {
        "topic": "How One Narrow Canal Controls Twelve Percent of All Global Trade",
        "era_year": 2010,
        "map_region": {"lon0": 22.0, "lon1": 52.0, "lat_top": 36.0},
        "scenes": [
            {
                "type": "magnates_impact_title",
                "narration": "One hundred twenty miles of dug desert sand separates two oceans. Block it for six days, and the entire global economy freezes.",
                "photo_queries": [{"slot": "photo", "query": "Suez Canal container ship", "caption": "SUEZ CANAL MARITIME CORRIDOR"}],
                "data": {"badge": "GLOBAL CHOKEPOINT", "headline_top": "120 MILES OF SAND", "headline_accent": "12% OF WORLD TRADE"},
            },
            {
                "type": "living_geo_map",
                "narration": "Every day, giant container ships thread from the Red Sea straight into the Mediterranean, shaving ten days off the voyage around Africa.",
                "photo_queries": [],
                "data": {
                    "origin": {"name": "SUEZ", "lon": 32.55, "lat": 29.97},
                    "dest": {"name": "PORT SAID", "lon": 32.30, "lat": 31.26},
                    "focus_countries": [{"name": "Egypt", "role": "aggressor"}, {"name": "Saudi Arabia", "role": "neutral"}],
                    "vehicle": "ship",
                },
            },
            {
                "type": "spotlight_stat",
                "narration": "When the Ever Given wedged sideways across the banks in twenty twenty-one, it stalled nearly nine point six billion dollars in cargo every single day.",
                "photo_queries": [],
                "data": {"eyebrow": "DAILY TRADE BLOCKED · MARCH 2021", "from": 1, "to": 9600, "prefix": "$", "suffix": "M", "unit": "PER DAY", "sublabel": "Over 400 vessels queued on both sides of the canal within 72 hours.", "stamp": "GRIDLOCK"},
            },
            {
                "type": "financial_bar_compare",
                "narration": "Rerouting around the Cape of Good Hope adds thousands of nautical miles, burning extra fuel and straining factory inventories across Europe.",
                "photo_queries": [],
                "data": {
                    "title": "ASIA TO EUROPE VOYAGE TIME (DAYS)",
                    "bars": [
                        {"label": "VIA SUEZ CANAL", "value": 24, "display": "24 DAYS"},
                        {"label": "AROUND AFRICA (CAPE)", "value": 36, "display": "36 DAYS (+50%)", "highlight": True},
                    ],
                },
            },
            {
                "type": "network_node_graph",
                "narration": "Energy tankers, semiconductor shipments, grain carriers, and European retail shelves all depend on one fragile ribbon of dredged water.",
                "photo_queries": [],
                "data": {"title": "DOWNSTREAM SUPPLY IMPACT", "center_label": "SUEZ CORRIDOR", "nodes": ["CRUDE OIL", "LNG GAS", "MICROCHIPS", "GRAIN", "AUTOPARTS", "RETAIL"]},
            },
            {
                "type": "blueprint_schematic",
                "narration": "Modern globalization looks infinite on a screen, until a single gust of desert wind reminds the world how narrow its arteries really are.",
                "photo_queries": [{"slot": "photo", "query": "Ever Given Suez Canal", "caption": "EVER GIVEN GROUNDING · 2021"}],
                "data": {"schematic_type": "gears", "stat_text": "WIDTH: 205 METERS", "label": "ZERO MARGIN FOR ERROR"},
            },
        ],
    },
    "editorial_cinema": {
        "topic": "How Ancient Roman Concrete Still Grows Stronger Under the Sea",
        "era_year": 1800,
        "map_region": {"lon0": 4.0, "lon1": 24.0, "lat_top": 47.0},
        "scenes": [
            {
                "type": "magnates_impact_title",
                "narration": "Modern steel-reinforced concrete crumbles in saltwater within fifty years. Yet Roman harbors built two millennia ago are still standing strong.",
                "photo_queries": [{"slot": "photo", "query": "Pantheon Rome", "caption": "THE PANTHEON · ROME"}],
                "data": {"badge": "ANCIENT ENGINEERING", "headline_top": "TWO THOUSAND YEARS", "headline_accent": "STILL GROWING STRONGER"},
            },
            {
                "type": "blueprint_schematic",
                "narration": "For decades, scientists assumed the white mineral flecks inside Roman walls were sloppy mixing. X-ray imaging revealed the exact opposite.",
                "photo_queries": [{"slot": "photo", "query": "Roman aqueduct", "caption": "ROMAN MASONRY STRUCTURE"}],
                "data": {"schematic_type": "vault", "stat_text": "OPUS CAEMENTICIUM", "label": "SELF-HEALING LIME CLASTS"},
            },
            {
                "type": "evidence_doc_highlight",
                "narration": "Roman builders mixed volcanic ash with quicklime at scorching temperatures, trapping reactive lime nodules right inside the stone.",
                "photo_queries": [],
                "data": {
                    "header": "MATERIALS SCIENCE FINDING",
                    "date_label": "MIT · 2023 STUDY",
                    "segments": [
                        {"text": "When rainwater or seawater seeps into a microscopic crack, it dissolves the trapped "},
                        {"text": "hot-mixed quicklime clasts", "highlight": True},
                        {"text": ", recrystallizing into calcium carbonate that "},
                        {"text": "seals the fracture automatically.", "highlight": True},
                    ],
                    "stamp": "SELF-HEALING",
                },
            },
            {
                "type": "financial_bar_compare",
                "narration": "Look at the lifespan gap: while ordinary Portland cement piers corrode in decades, Roman marine concrete actually gains mineral bonds over centuries.",
                "photo_queries": [],
                "data": {
                    "title": "MARINE STRUCTURAL LIFESPAN (YEARS)",
                    "bars": [
                        {"label": "MODERN PORTLAND SEAWALL", "value": 80, "display": "~50-80 YRS"},
                        {"label": "ROMAN VOLCANIC HARBOR", "value": 2000, "display": "2,000+ YRS", "highlight": True},
                    ],
                },
            },
            {
                "type": "archival_print_pair",
                "narration": "Volcanic ash from Pozzuoli near Mount Vesuvius gave Rome its miracle mortar—building the largest unreinforced dome on Earth.",
                "photo_queries": [
                    {"slot": "photo_a", "query": "Mount Vesuvius Naples", "caption": "POZZOLANA VOLCANIC ASH"},
                    {"slot": "photo_b", "query": "Colosseum Rome", "caption": "ENDURING ROMAN ARCHES"},
                ],
                "data": {"label_a": "POZZUOLI ASH", "label_b": "43-METER DOME", "label_c": "ZERO STEEL REBAR"},
            },
            {
                "type": "spotlight_stat",
                "narration": "Today, engineers are reviving this two-thousand-year-old recipe to cut cement emissions and build coastal infrastructure meant to last.",
                "photo_queries": [],
                "data": {"eyebrow": "CEMENT CO2 SHARE OF GLOBAL EMISSIONS", "from": 0, "to": 8, "suffix": "%", "unit": "GLOBAL CO2", "sublabel": "Longer-lasting self-healing concrete could drastically cut rebuild cycles.", "stamp": "TIMELESS"},
            },
        ],
    },
}


def _extract_json(txt: str) -> dict[str, Any] | None:
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", txt.strip(), flags=re.IGNORECASE | re.MULTILINE)
    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start < 0 or end <= start:
        return None
    try:
        return json.loads(cleaned[start : end + 1])
    except Exception:
        return None


def _call_ai_json(prompt: str, timeout: int = 95) -> dict[str, Any] | None:
    relay_key = os.environ.get("RELAY_API_KEY", "").strip()
    relay_base = os.environ.get("RELAY_BASE_URL", "https://api.relaymodels.com/v1").rstrip("/")
    gemini_key = os.environ.get("GEMINI_API_KEY", "").strip()

    models = ["deepseek-v4-flash", "mimo-v2.6-pro", "deepseek-v4.1-flash", "qwen3.7-plus"]
    if relay_key:
        for m in models:
            try:
                body = json.dumps(
                    {
                        "model": m,
                        "temperature": 0.65,
                        "max_tokens": 5500,
                        "messages": [
                            {"role": "system", "content": "You are an award-winning senior documentary editor and creative director. Return ONLY valid JSON with no markdown fences."},
                            {"role": "user", "content": prompt},
                        ],
                    }
                ).encode("utf-8")
                req = urllib.request.Request(
                    f"{relay_base}/chat/completions",
                    data=body,
                    headers={"Authorization": f"Bearer {relay_key}", "Content-Type": "application/json"},
                )
                with urllib.request.urlopen(req, timeout=timeout) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                parsed = _extract_json(data["choices"][0]["message"]["content"])
                if parsed:
                    print(f"[v5/director] AI dynamic plan generated via Relay:{m}", flush=True)
                    return parsed
            except Exception as exc:
                print(f"[v5/director] Relay:{m} skipped ({str(exc)[:110]})", flush=True)

    if gemini_key:
        for gm in ["gemini-2.5-flash", "gemini-2.0-flash"]:
            try:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{gm}:generateContent?key={gemini_key}"
                body = json.dumps(
                    {
                        "contents": [{"parts": [{"text": prompt}]}],
                        "generationConfig": {"temperature": 0.65, "responseMimeType": "application/json"},
                    }
                ).encode("utf-8")
                req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
                with urllib.request.urlopen(req, timeout=timeout) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                parsed = _extract_json(data["candidates"][0]["content"]["parts"][0]["text"])
                if parsed:
                    print(f"[v5/director] AI dynamic plan generated via Gemini:{gm}", flush=True)
                    return parsed
            except Exception as exc:
                print(f"[v5/director] Gemini:{gm} skipped ({str(exc)[:110]})", flush=True)
    return None


def generate_dynamic_storyboard(
    world: str,
    topic: str = "auto",
    language: str = "en",
    beat_count: int = 6,
    offline_only: bool = False,
) -> dict[str, Any]:
    """Ask AI to dynamically design a UNIQUE, non-templated documentary structure tailored to this exact topic & world."""
    preset = CHANNEL_PRESETS.get(world, CHANNEL_PRESETS["vintage_dossier"])
    chosen_topic = preset["default_topic"] if (not topic or topic.strip().lower() == "auto") else topic.strip()

    if offline_only:
        return json.loads(json.dumps(FALLBACK_BY_WORLD.get(world, FALLBACK_BY_WORLD["vintage_dossier"])))

    lang_note = (
        "Write narration and on-screen display labels in crisp natural Sinhala Unicode (සිංහල) while keeping `photo_queries[].query` in clean 2-3 word English for Wikipedia/Openverse search!"
        if language == "si"
        else "Write crisp, punchy English documentary narration (write years/numbers naturally for TTS, 18-26 spoken words per beat)."
    )

    prompt = f"""You are a senior documentary film editor designing a COMPLETELY ORIGINAL visual sequence for channel world `{world}` ({preset['niche']}).

TOPIC: "{chosen_topic}"
TARGET BEATS: {beat_count}
LANGUAGE RULE: {lang_note}

CRITICAL ANTI-TEMPLATE RULE:
Do NOT follow a fixed formula! Invent the EXACT sequence of visual modules that tells THIS specific story best.
NEVER repeat the same module `type` two beats in a row. Use at least 5 DIFFERENT module types across the {beat_count} beats!
Preferred visual vocabulary for `{world}`: {preset['preferred_modules']}

AVAILABLE 12 SENIOR-EDITOR MODULES (pick the best `type` + exact `data` schema for each beat):
1. `magnates_impact_title`: photo_queries=[{{"slot":"photo","query":"2-3 word real entity","caption":"..."}}], data={{"badge":"SHORT TAG","headline_top":"3-4 WORDS","headline_accent":"3-4 WORDS"}}
2. `date_roll_hero`: photo_queries=[], data={{"eyebrow":"PLACE · MONTH","year_from":1900,"year_to":1955,"subtitle":"3-5 WORDS"}}
3. `archival_print_pair`: photo_queries=[{{"slot":"photo_a","query":"2-3 word entity","caption":"..."}},{{"slot":"photo_b","query":"2-3 word entity","caption":"..."}}], data={{"label_a":"SHORT","label_b":"SHORT","label_c":"SHORT"}}
4. `magnates_cutout_stage`: photo_queries=[{{"slot":"photo","query":"2-3 word entity","caption":"..."}}], data={{"kicker":"SHORT","top_words":"2-3 WORDS","bottom_words":"2-3 WORDS","caption":"1 concise sentence"}}
5. `spotlight_stat`: photo_queries=[], data={{"eyebrow":"METRIC TITLE","from":0,"to":385,"prefix":"$","suffix":"M","unit":"UNIT","sublabel":"1 short sentence","stamp":"OPTIONAL 1-2 WORDS"}}
6. `evidence_doc_highlight`: photo_queries=[], data={{"header":"DOCUMENT HEADER","date_label":"DATE","segments":[{{"text":"plain text "}},{{"text":"key phrase","highlight":true}},{{"text":" more text."}}],"stamp":"OPTIONAL"}}
7. `network_node_graph`: photo_queries=[], data={{"title":"GRAPH TITLE","center_label":"HUB","nodes":["NODE1","NODE2","NODE3","NODE4","NODE5","NODE6"]}}
8. `financial_bar_compare`: photo_queries=[], data={{"title":"CHART TITLE","bars":[{{"label":"ITEM A","value":25,"display":"25"}},{{"label":"ITEM B","value":95,"display":"95","highlight":true}}]}}
9. `blueprint_schematic`: photo_queries=[{{"slot":"photo","query":"2-3 word real subject","caption":"..."}}], data={{"schematic_type":"tower|vault|factory|circuit|gears","stat_text":"SPEC","label":"KEY CALLOUT"}}
10. `envelope_dispatch`: photo_queries=[], data={{"header":"DISPATCH HEADER","labels":["ITEM1","ITEM2","ITEM3","ITEM4","ITEM5","ITEM6"]}}
11. `living_geo_map`: photo_queries=[], data={{"origin":{{"name":"CITY A","lon":2.35,"lat":48.86}},"dest":{{"name":"CITY B","lon":16.37,"lat":48.21}},"focus_countries":[{{"name":"France","role":"defender"}},{{"name":"Austria","role":"aggressor"}}],"vehicle":"train|plane|ship|tank|none"}}
12. `evidence_string_board`: photo_queries=[{{"slot":"photo_left","query":"2-3 word entity","caption":"..."}},{{"slot":"photo_center","query":"2-3 word entity","caption":"..."}},{{"slot":"photo_right","query":"2-3 word entity","caption":"..."}}], data={{"left_label":"SHORT","right_label":"SHORT","verdict_stamp":"2 WORDS"}}

PHOTO QUERY RULE (CRITICAL!):
- Every `query` MUST be a clean 2 to 3 word Wikipedia article name or famous real landmark/person/object (e.g., `"Sony Walkman"`, `"Suez Canal"`, `"Pantheon Rome"`, `"Wall Street"`, `"Boeing 727"`). NEVER write long descriptive sentences or words like "vintage photo".
- Include at least 4 distinct photo queries across the video so real photography shines!

Return STRICT JSON:
{{
  "topic": "{chosen_topic}",
  "era_year": 1955,
  "map_region": {{"lon0": -10.0, "lon1": 30.0, "lat_top": 55.0}},
  "scenes": [
    {{
      "type": "...",
      "narration": "...",
      "photo_queries": [...],
      "data": {{...}}
    }}
  ]
}}
"""
    planned = _call_ai_json(prompt)
    valid_types = {
        "date_roll_hero", "magnates_impact_title", "archival_print_pair", "magnates_cutout_stage",
        "spotlight_stat", "evidence_doc_highlight", "network_node_graph", "financial_bar_compare",
        "blueprint_schematic", "envelope_dispatch", "living_geo_map", "evidence_string_board",
    }
    if planned and isinstance(planned.get("scenes"), list) and len(planned["scenes"]) >= 4:
        clean_scenes = []
        prev_type = None
        for sc in planned["scenes"]:
            st = str(sc.get("type") or "").strip()
            if st not in valid_types:
                continue
            if st == prev_type:
                # Guarantee zero consecutive duplicate modules
                st = "spotlight_stat" if prev_type != "spotlight_stat" else "evidence_doc_highlight"
            sc["type"] = st
            if not sc.get("narration"):
                continue
            sc.setdefault("photo_queries", [])
            sc.setdefault("data", {})
            clean_scenes.append(sc)
            prev_type = st
        if len(clean_scenes) >= 4:
            planned["scenes"] = clean_scenes
            planned.setdefault("era_year", 1980)
            planned.setdefault("map_region", {"lon0": -10.0, "lon1": 28.0, "lat_top": 55.0})
            print(f"[v5/director] AI chose UNIQUE sequence: {[s['type'] for s in clean_scenes]}", flush=True)
            return planned

    print(f"[v5/director] WARN: AI plan fallback for world={world}", flush=True)
    return json.loads(json.dumps(FALLBACK_BY_WORLD.get(world, FALLBACK_BY_WORLD["vintage_dossier"])))


def _compute_spatial_path(n: int, seed: int) -> list[tuple[int, int]]:
    """Place N modules on a randomized ZERO-COLLISION spatial path (minimum 2,700px x 1,950px separation!)."""
    rng = random.Random(seed)
    pattern = rng.choice(["serpentine", "diagonal_sweep", "gallery_arc", "vertical_cascade"])
    coords: list[tuple[int, int]] = []
    DX, DY = 2850, 2050
    for i in range(n):
        if pattern == "serpentine":
            row = i // 3
            col = (i % 3) if (row % 2 == 0) else (2 - (i % 3))
            coords.append((960 + col * DX, 540 + row * DY))
        elif pattern == "diagonal_sweep":
            coords.append((960 + i * 2450, 540 + (i % 2) * 1850 + (i // 2) * 520))
        elif pattern == "gallery_arc":
            col = i % 2
            row = i // 2
            jitter = 320 if (row % 2 == 1) else 0
            coords.append((960 + col * DX + jitter, 540 + row * DY))
        else:
            # vertical_cascade with alternating horizontal offset
            coords.append((960 + (i % 2) * 2650, 540 + i * 1950))
    return coords


def compile_v5_plan_and_timeline(
    storyboard: dict[str, Any],
    beat_timings: list[dict[str, Any]],
    photo_map: dict[str, dict],
    map_payload: dict[str, Any],
    world: str,
    total_duration: float,
    seed: int,
    out_plan_json: str,
    out_timeline_json: str,
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Compile dynamic AI scenes + real photos + randomized non-overlapping spatial coordinates into v5_plan.json & timeline.json."""
    scenes = storyboard["scenes"]
    coords = _compute_spatial_path(len(scenes), seed=seed)

    shape_lookup = {k.lower(): k for k in (map_payload.get("shapes") or {}).keys()}

    def match_country(name: str) -> str:
        low = name.lower().strip()
        if low in shape_lookup:
            return shape_lookup[low]
        for kl, kv in shape_lookup.items():
            if low in kl or kl in low:
                return kv
        return ""

    nodes: list[dict[str, Any]] = []
    cam_keys: list[dict[str, Any]] = []
    shakes: list[float] = []
    flashes: list[float] = []
    ev_list: list[dict[str, Any]] = []

    bed_name, bed_gain = WORLD_AUDIO_BED.get(world, ("projector", -22.0))
    sfx_list: list[dict[str, Any]] = [
        {"t": 0.0, "name": bed_name, "gain": bed_gain, "loop": True},
        {"t": 0.0, "name": "flash", "gain": -20.0},
    ]

    for idx, (sc, timing, (cx, cy)) in enumerate(zip(scenes, beat_timings, coords)):
        t0 = float(timing["start"])
        t1 = float(timing["end"])
        dur = max(1.8, t1 - t0)
        stype = sc["type"]
        data = json.loads(json.dumps(sc.get("data") or {}))

        # Bind fetched real photos into module data slots
        for pq in sc.get("photo_queries") or []:
            slot_key = str(pq.get("slot") or "photo")
            global_slot = str(pq.get("_global_slot") or "")
            if global_slot in photo_map:
                ph = photo_map[global_slot]
                data[slot_key] = {"src": ph["src"], "aspect": ph["aspect"], "caption": ph["caption"]}

        # Normalize living_geo_map country names against actual projected GeoJSON shapes
        if stype == "living_geo_map":
            fcs = []
            for fc in data.get("focus_countries") or []:
                m = match_country(str(fc.get("name") or fc.get("key") or ""))
                if m:
                    fcs.append({"key": m, "role": str(fc.get("role") or "aggressor")})
            data["focus_countries"] = fcs

        nodes.append({"id": f"s{idx}", "type": stype, "x": cx, "y": cy, "t0": round(t0, 3), "t1": round(t1, 3), "data": data})

        # Smooth gliding WorldCam keyframes (arrive cleanly on beat, subtle dynamic drift/zoom during beat!)
        if idx == 0:
            cam_keys.append({"t": 0.0, "x": cx, "y": cy, "z": 1.0, "r": 0.0})
            cam_keys.append({"t": round(max(0.4, t1 - 0.35), 3), "x": cx, "y": cy - 10, "z": 1.06, "r": 0.0})
        else:
            rot_sign = -0.7 if (idx % 2 == 1) else 0.7
            z_arrive = 0.96 if stype in ("evidence_string_board", "living_geo_map") else 1.02
            cam_keys.append({"t": round(t0 + 0.32, 3), "x": cx, "y": cy, "z": z_arrive, "r": rot_sign})
            end_t = round(total_duration if idx == len(scenes) - 1 else max(t0 + 0.6, t1 - 0.35), 3)
            cam_keys.append({"t": end_t, "x": cx, "y": cy - 8, "z": round(z_arrive + 0.06, 3), "r": 0.0})
            sfx_list.append({"t": round(max(0.05, t0 - 0.28), 3), "name": "whip", "gain": -14.5})

        # Module-specific frame-exact foley SFX, ticks, shakes, and flashes
        if stype == "date_roll_hero":
            ev_list.append({"kind": "type", "t": round(t0 + 0.1, 3), "text": str(data.get("eyebrow", "")), "cps": 18})
            ev_list.append({"kind": "roll", "t": round(t0 + 0.55, 3), "t2": round(min(t1 - 0.4, t0 + 1.55), 3)})
            sfx_list.append({"t": round(min(t1 - 0.4, t0 + 1.55), 3), "name": "stamp", "gain": -14.0})
        elif stype in ("magnates_impact_title", "magnates_cutout_stage"):
            sfx_list.append({"t": round(t0 + 0.05, 3), "name": "boom" if idx == 0 else "pop_hit", "gain": -13.0})
            sfx_list.append({"t": round(t0 + 0.35, 3), "name": "tape_rip", "gain": -16.0})
            if idx == 0:
                shakes.append(round(t0 + 0.15, 3))
        elif stype == "archival_print_pair":
            sfx_list.append({"t": round(t0 + 0.06, 3), "name": "paper", "gain": -13.5})
            sfx_list.append({"t": round(t0 + 0.22, 3), "name": "pin", "gain": -15.0})
            sfx_list.append({"t": round(t0 + min(1.6, dur * 0.28), 3), "name": "pen", "gain": -14.0})
            sfx_list.append({"t": round(t0 + dur * 0.48, 3), "name": "shutter", "gain": -15.5})
            ev_list.append({"kind": "type", "t": round(t0 + 0.25, 3), "text": str(data.get("label_a", "")), "cps": 24})
        elif stype == "spotlight_stat":
            t_rend = round(min(t1 - 0.4, t0 + max(1.0, dur * 0.55)), 3)
            ev_list.append({"kind": "roll", "t": round(t0 + 0.15, 3), "t2": t_rend})
            sfx_list.append({"t": round(t0 + 0.08, 3), "name": "pop_hit", "gain": -14.0})
            if data.get("stamp"):
                sfx_list.append({"t": round(t_rend + 0.12, 3), "name": "stamp", "gain": -12.0})
                shakes.append(round(t_rend + 0.12, 3))
        elif stype == "evidence_doc_highlight":
            sfx_list.append({"t": round(t0 + 0.08, 3), "name": "paper", "gain": -13.5})
            sfx_list.append({"t": round(t0 + 0.65, 3), "name": "pen", "gain": -14.0})
            sfx_list.append({"t": round(t0 + 1.60, 3), "name": "pen", "gain": -14.0})
            if data.get("stamp"):
                st_t = round(t0 + max(1.8, dur * 0.65), 3)
                sfx_list.append({"t": st_t, "name": "stamp", "gain": -12.5})
        elif stype in ("network_node_graph", "financial_bar_compare"):
            sfx_list.append({"t": round(t0 + 0.12, 3), "name": "pop_hit", "gain": -14.5})
            for k in range(3):
                sfx_list.append({"t": round(t0 + 0.35 + k * 0.25, 3), "name": "tick", "gain": -19.0})
        elif stype == "blueprint_schematic":
            sfx_list.append({"t": round(t0 + 0.1, 3), "name": "pen", "gain": -15.0})
            sfx_list.append({"t": round(t0 + 0.4, 3), "name": "paper", "gain": -15.0})
        elif stype == "envelope_dispatch":
            for k in range(4):
                sfx_list.append({"t": round(t0 + 0.12 + k * 0.18, 3), "name": "paper", "gain": -15.0})
        elif stype == "living_geo_map":
            sfx_list.append({"t": round(t0 + 0.25, 3), "name": "beep", "gain": -21.0})
            sfx_list.append({"t": round(t0 + 0.60, 3), "name": "pen", "gain": -15.0})
            sfx_list.append({"t": round(t0 + dur * 0.45, 3), "name": "beep", "gain": -21.0})
        elif stype == "evidence_string_board":
            sfx_list.append({"t": round(t0 + 0.1, 3), "name": "paper", "gain": -14.0})
            sfx_list.append({"t": round(t0 + 0.55, 3), "name": "pin", "gain": -14.0})
            sfx_list.append({"t": round(t0 + dur * 0.44, 3), "name": "string", "gain": -13.5})
            sfx_list.append({"t": round(t0 + dur * 0.56, 3), "name": "string", "gain": -13.5})
            st_t = round(t0 + dur * 0.68, 3)
            sfx_list.append({"t": st_t, "name": "stamp", "gain": -9.5})
            sfx_list.append({"t": st_t, "name": "boom", "gain": -13.5})
            shakes.append(st_t)
            flashes.append(st_t)

    min_x = min(c[0] for c in coords)
    max_x = max(c[0] for c in coords)
    min_y = min(c[1] for c in coords)
    max_y = max(c[1] for c in coords)

    fps = 24
    plan = {
        "fps": fps,
        "durationInFrames": int(round(total_duration * fps)) + 6,
        "durationSeconds": round(total_duration, 3),
        "world": world,
        "audioFile": "v5/mix.wav",
        "topic": storyboard.get("topic", "Documentary"),
        "bounds": {"minX": min_x, "minY": min_y, "width": max(3000, max_x - min_x), "height": max(2000, max_y - min_y)},
        "camera": cam_keys,
        "shakes": shakes,
        "flashes": flashes,
        "nodes": nodes,
    }
    timeline = {"fps": fps, "duration": round(total_duration, 3), "world": world, "ev": ev_list, "sfx": sfx_list}

    os.makedirs(os.path.dirname(out_plan_json) or ".", exist_ok=True)
    with open(out_plan_json, "w", encoding="utf-8") as f:
        json.dump(plan, f, indent=2, ensure_ascii=False)
    os.makedirs(os.path.dirname(out_timeline_json) or ".", exist_ok=True)
    with open(out_timeline_json, "w", encoding="utf-8") as f:
        json.dump(timeline, f, indent=2, ensure_ascii=False)

    print(f"[v5/director] compiled dynamic plan ({len(nodes)} unique modules, world={world}) -> {out_plan_json}", flush=True)
    return plan, timeline
