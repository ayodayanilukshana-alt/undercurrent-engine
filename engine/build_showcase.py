"""Build the 30-second 4-world showcase props, fetch public-domain media, and mix voice+music+SFX."""
import json
from pathlib import Path
import sys

_ENGINE_DIR = str(Path(__file__).resolve().parent)
if _ENGINE_DIR not in sys.path:
    sys.path.insert(0, _ENGINE_DIR)

import audio_sfx
import media_fetcher
from stages import tts

ROOT = Path(__file__).resolve().parent.parent
PROPS_PATH = ROOT / "remotion" / "test" / "sample_props.json"
MEDIA_DIR = ROOT / "remotion" / "public" / "media"

MEDIA_QUERIES = [
    {"key": "a4_paper_sizes", "query": "DIN 476 A4 paper sizes", "fallback_queries": ["A4 paper format", "paper sheet technical drawing"]},
    {"key": "drafting_compass", "query": "technical drawing compass ruler", "fallback_queries": ["brass drafting compass", "architectural drafting tools"]},
    {"key": "lichtenberg", "query": "Georg Christoph Lichtenberg", "fallback_queries": ["18th century scientist portrait engraving"]},
    {"key": "printing_press", "query": "historic printing press", "fallback_queries": ["Gutenberg printing press", "letterpress printing"]},
    {"key": "vintage_map", "query": "vintage world map 19th century", "fallback_queries": ["antique world map engraving"]},
]

SHOWCASE_BEATS = [
    {
        "id": "s01",
        "chapter": 0,
        "world": "gallery_spotlight",
        "component": "Title",
        "narration": "Every sheet of printer paper on your desk hides a forgotten mathematical secret.",
        "media_key": "a4_paper_sizes",
        "props": {
            "transition": "ZoomThrough",
            "number": 1,
            "kicker": "THE QUIET STANDARD",
            "text": "Why Every Sheet in Your Printer Is A4",
            "subtitle": "One mathematical ratio that replaced a hundred rival paper sizes.",
            "watermark": "ISO 216",
            "mediaBadge": "ARCHIVE 01",
        },
    },
    {
        "id": "s02",
        "chapter": 0,
        "world": "gallery_spotlight",
        "component": "KineticText",
        "narration": "Fold it in half, and its exact proportions never change.",
        "props": {
            "transition": "WhipPan",
            "text": "Fold one sheet in half and its proportions never change.",
            "emphasisWords": ["half", "proportions", "never"],
            "style": "highlight",
            "redCircle": "1 : 1.4142",
            "watermark": "RATIO",
        },
    },
    {
        "id": "s03",
        "chapter": 0,
        "world": "gallery_spotlight",
        "component": "IllustrationScene",
        "narration": "Only the square root of two preserves the same rectangle at every cut.",
        "media_key": "drafting_compass",
        "props": {
            "transition": "ShutterFlash",
            "mechanic": "a4_fold",
            "title": "The Square Root of Two Secret",
            "caption": "Every cut preserves the exact 1 : √2 aspect ratio.",
            "scanner": True,
            "mediaBadge": "GEOMETRY SCAN",
            "watermark": "ROOT TWO",
            "layers": [
                {"asset": "paper-sheet", "x": 30, "y": 50, "z": 1, "scale": 1.15, "motion": "float"},
                {"asset": "compass", "x": 70, "y": 50, "z": 2, "scale": 1.1, "motion": "pulse"},
            ],
        },
    },
    {
        "id": "s04",
        "chapter": 1,
        "world": "vintage_collage",
        "component": "ChapterCard",
        "narration": "In seventeen eighty-six, a German physicist spotted this ratio in a letter.",
        "media_key": "vintage_map",
        "props": {
            "transition": "PaperSlide",
            "number": 1,
            "text": "A Letter in Göttingen",
            "subtitle": "1786: Georg Christoph Lichtenberg writes to Johann Beckmann.",
            "watermark": "1786",
        },
    },
    {
        "id": "s05",
        "chapter": 1,
        "world": "vintage_collage",
        "component": "QuoteCard",
        "narration": "He proved the shape stays geometrically identical every single time you fold it.",
        "media_key": "lichtenberg",
        "props": {
            "transition": "ShutterFlash",
            "text": "The shape stays geometrically similar every single time the sheet is folded.",
            "attribution": "Georg Christoph Lichtenberg",
            "year": "1786",
            "citation": "Letter to Johann Beckmann (1786)",
            "watermark": "MANUSCRIPT",
        },
    },
    {
        "id": "s06",
        "chapter": 1,
        "world": "vintage_collage",
        "component": "Timeline",
        "narration": "From that letter to Berlin in nineteen twenty-two, to a global rule.",
        "props": {
            "transition": "WhipPan",
            "title": "From Curiosity to Global Rule",
            "highlight": 2,
            "citation": "DIN 476 (1922) -> ISO 216 (1975)",
            "watermark": "TIMELINE",
            "events": [
                {"date": "1786", "label": "Lichtenberg defines √2"},
                {"date": "1922", "label": "DIN 476 in Germany"},
                {"date": "1975", "label": "ISO 216 worldwide"},
            ],
        },
    },
    {
        "id": "s07",
        "chapter": 2,
        "world": "dark_tactical_ui",
        "component": "MapReveal",
        "narration": "Berlin's standard spread across Europe, Britain, and Asia.",
        "props": {
            "transition": "ZoomThrough",
            "title": "Adoption Across Five Continents",
            "regionIds": ["germany", "europe", "uk", "india", "australia"],
            "route": ["berlin", "london", "mumbai"],
            "labels": ["berlin", "london", "mumbai"],
            "watermark": "GLOBAL",
        },
    },
    {
        "id": "s08",
        "chapter": 2,
        "world": "dark_tactical_ui",
        "component": "DiagramFlow",
        "narration": "Start with one square meter, fold four times, with zero trim waste.",
        "props": {
            "transition": "WhipPan",
            "title": "One Square Meter, Zero Trim Waste",
            "watermark": "SYSTEM",
            "nodes": [
                {"id": "a0", "label": "A0 Sheet", "subtitle": "1.00 m² area"},
                {"id": "a1", "label": "Fold × 4", "subtitle": "Halved cleanly"},
                {"id": "a4", "label": "A4 Sheet", "subtitle": "210 × 297 mm"},
            ],
            "edges": [
                {"from": "a0", "to": "a1", "label": "1 : √2 aspect locked"},
                {"from": "a1", "to": "a4", "label": "80 g/m² = 5 g per page"},
            ],
            "revealOrder": ["a0", "a1", "a4"],
        },
    },
    {
        "id": "s09",
        "chapter": 3,
        "world": "editorial_luxury",
        "component": "StatCounter",
        "narration": "Two hundred ninety-seven by two hundred ten millimeters.",
        "media_key": "a4_paper_sizes",
        "props": {
            "transition": "ShutterFlash",
            "label": "ISO 216 Standard A4 Height",
            "from": 0,
            "to": 297,
            "unit": "mm (× 210 mm)",
            "comparison": "Exact area: 1/16th of a square meter",
            "citation": "ISO 216 · DIN 476 (1922)",
            "redCircle": True,
            "watermark": "297 MM",
        },
    },
    {
        "id": "s10",
        "chapter": 3,
        "world": "editorial_luxury",
        "component": "BarRace",
        "narration": "Today, ninety-four percent of countries use A4.",
        "props": {
            "transition": "PaperSlide",
            "title": "Global Standard Paper Share",
            "unit": "%",
            "citation": "ISO Member Nation Adoption Survey",
            "watermark": "ADOPTION",
            "series": [
                {"label": "ISO 216 (A4)", "value": 94, "highlight": True},
                {"label": "US Letter", "value": 6, "highlight": False},
            ],
        },
    },
    {
        "id": "s11",
        "chapter": 3,
        "world": "editorial_luxury",
        "component": "SourceCard",
        "narration": "One quiet standard, hidden inside every page.",
        "media_key": "printing_press",
        "props": {
            "transition": "ShutterFlash",
            "date": "1922 / 1975",
            "text": "DIN 476 & ISO 216: Writing paper and printed matter — Trimmed A and B series.",
            "attribution": "Deutsches Institut für Normung & ISO",
            "citation": "ISO 216 · DIN 476 (1922)",
            "scanner": True,
            "watermark": "SOURCE",
        },
    },
]


def build_showcase(out_dir: str | Path = ROOT / "out") -> dict:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    audio_work = out / "showcase_audio"
    audio_work.mkdir(parents=True, exist_ok=True)

    # 1. Fetch real public-domain Wikimedia Commons imagery into remotion/public/media/
    media_map = media_fetcher.fetch_media_pack(MEDIA_QUERIES, MEDIA_DIR)
    print(f"Fetched {len(media_map)}/{len(MEDIA_QUERIES)} Wikimedia archival images", flush=True)

    # 2. Synthesize narration with unified 3-layer zero-fail TTS (Gemini -> sequential edge-tts -> Piper TTS)
    # Group by visual world chapter so each block flows as one continuous multi-sentence paragraph
    voice_wav = out / "showcase_voice.wav"
    tts_sentences = [{"id": b["id"], "text": b["narration"], "chapter": b["chapter"]} for b in SHOWCASE_BEATS]
    tts_res = tts.synthesize_sentences_3layer(tts_sentences, "en", voice_wav, work_dir=audio_work)
    beat_durs = tts_res["sentence_durations"]

    # 3. Build exact frame-aligned scenes matching narration timings
    props_doc = json.loads(PROPS_PATH.read_text(encoding="utf-8"))
    cursor = 0.0
    scenes = []
    for idx, (beat, dur) in enumerate(zip(SHOWCASE_BEATS, beat_durs), start=1):
        start_s = round(cursor, 3)
        end_s = round(cursor + dur, 3)
        cursor = end_s
        scene_props = dict(beat["props"])
        scene_props["worldOverride"] = beat["world"]
        mkey = beat.get("media_key")
        if mkey and mkey in media_map:
            scene_props["imageUrl"] = f"media/{media_map[mkey]['local_file']}"
        scenes.append({
            "id": beat["id"],
            "start_s": start_s,
            "end_s": end_s,
            "chapter": beat["chapter"],
            "weight": "heavy" if beat["component"] in ("IllustrationScene", "MapReveal") else "standard",
            "component": beat["component"],
            "props": scene_props,
            "narration_ids": [f"n{idx:03d}"],
        })

    props_doc["scenes_data"]["scenes"] = scenes
    PROPS_PATH.write_text(json.dumps(props_doc, ensure_ascii=False, indent=2), encoding="utf-8")

    # 4. Mix narration + procedural cinematic underscore + frame-exact SFX at -14 LUFS
    mix_wav = out / "showcase_mix.wav"
    audio_sfx.mix_documentary_audio(voice_wav, props_doc["scenes_data"], mix_wav, work_dir=audio_work)
    total_frames = round(cursor * 24)
    print(
        f"Showcase ready: {len(scenes)} beats, {cursor:.2f}s ({total_frames} frames @ 24fps), "
        f"tts={tts_res['engine']} ({tts_res['voice']}), mix={mix_wav}",
        flush=True,
    )
    return {
        "duration_s": cursor,
        "total_frames": total_frames,
        "mix_wav": str(mix_wav),
        "media_count": len(media_map),
        "tts_engine": tts_res["engine"],
    }


if __name__ == "__main__":
    build_showcase()
