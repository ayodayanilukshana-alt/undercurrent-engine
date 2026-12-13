"""Build the 30-second 4-world showcase props, fetch public-domain media, and mix voice+music+SFX."""
import asyncio
import json
from pathlib import Path
import shutil
import subprocess
import sys

_ENGINE_DIR = str(Path(__file__).resolve().parent)
if _ENGINE_DIR not in sys.path:
    sys.path.insert(0, _ENGINE_DIR)

import audio_sfx
import edge_tts
import media_fetcher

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
        "world": "gallery_spotlight",
        "component": "Title",
        "narration": "Every sheet of printer paper on your desk hides a forgotten mathematical secret.",
        "media_key": "a4_paper_sizes",
        "props": {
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
        "world": "gallery_spotlight",
        "component": "KineticText",
        "narration": "Fold it in half, and its exact proportions never change.",
        "props": {
            "text": "Fold one sheet in half and its proportions never change.",
            "emphasisWords": ["half", "proportions", "never"],
            "style": "highlight",
            "redCircle": "1 : 1.4142",
            "watermark": "RATIO",
        },
    },
    {
        "id": "s03",
        "world": "gallery_spotlight",
        "component": "IllustrationScene",
        "narration": "Only the square root of two preserves the same rectangle at every cut.",
        "media_key": "drafting_compass",
        "props": {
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
        "world": "vintage_collage",
        "component": "ChapterCard",
        "narration": "In seventeen eighty-six, a German physicist spotted this ratio in a letter.",
        "media_key": "vintage_map",
        "props": {
            "number": 1,
            "text": "A Letter in Göttingen",
            "subtitle": "1786: Georg Christoph Lichtenberg writes to Johann Beckmann.",
            "watermark": "1786",
        },
    },
    {
        "id": "s05",
        "world": "vintage_collage",
        "component": "QuoteCard",
        "narration": "He proved the shape stays geometrically identical every single time you fold it.",
        "media_key": "lichtenberg",
        "props": {
            "text": "The shape stays geometrically similar every single time the sheet is folded.",
            "attribution": "Georg Christoph Lichtenberg",
            "year": "1786",
            "sourceId": "s1",
            "watermark": "MANUSCRIPT",
        },
    },
    {
        "id": "s06",
        "world": "vintage_collage",
        "component": "Timeline",
        "narration": "From that letter to Berlin in nineteen twenty-two, to a global rule.",
        "props": {
            "title": "From Curiosity to Global Rule",
            "highlight": 2,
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
        "world": "dark_tactical_ui",
        "component": "MapReveal",
        "narration": "Berlin's standard spread across Europe, Britain, and Asia.",
        "props": {
            "title": "Adoption Across Five Continents",
            "regionIds": ["germany", "europe", "uk", "india", "australia"],
            "route": ["berlin", "london", "mumbai"],
            "labels": ["berlin", "london", "mumbai"],
            "watermark": "GLOBAL",
        },
    },
    {
        "id": "s08",
        "world": "dark_tactical_ui",
        "component": "DiagramFlow",
        "narration": "Start with one square meter, fold four times, with zero trim waste.",
        "props": {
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
        "world": "editorial_luxury",
        "component": "StatCounter",
        "narration": "Two hundred ninety-seven by two hundred ten millimeters.",
        "media_key": "a4_paper_sizes",
        "props": {
            "label": "ISO 216 Standard A4 Height",
            "from": 0,
            "to": 297,
            "unit": "mm (× 210 mm)",
            "comparison": "Exact area: 1/16th of a square meter",
            "claim_id": "c1",
            "redCircle": True,
            "watermark": "297 MM",
        },
    },
    {
        "id": "s10",
        "world": "editorial_luxury",
        "component": "BarRace",
        "narration": "Today, ninety-four percent of countries use A4.",
        "props": {
            "title": "Global Standard Paper Share",
            "unit": "%",
            "watermark": "ADOPTION",
            "series": [
                {"label": "ISO 216 (A4)", "value": 94, "highlight": True},
                {"label": "US Letter", "value": 6, "highlight": False},
            ],
        },
    },
    {
        "id": "s11",
        "world": "editorial_luxury",
        "component": "SourceCard",
        "narration": "One quiet standard, hidden inside every page.",
        "media_key": "printing_press",
        "props": {
            "sourceId": "s2",
            "date": "1922 / 1975",
            "text": "DIN 476 & ISO 216: Writing paper and printed matter — Trimmed A and B series.",
            "attribution": "Deutsches Institut für Normung & ISO",
            "scanner": True,
            "watermark": "SOURCE",
        },
    },
]


async def _edge_synth_beat(text: str, out_mp3: Path, voice: str = "en-US-AndrewMultilingualNeural", rate: str = "+6%") -> None:
    comm = edge_tts.Communicate(text, voice=voice, rate=rate)
    with out_mp3.open("wb") as fp:
        async for chunk in comm.stream():
            if chunk["type"] == "audio":
                fp.write(chunk["data"])


def _probe_dur(path: Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        stdin=subprocess.DEVNULL,
        text=True,
        timeout=60,
    ).strip()
    return float(out)


def build_showcase(out_dir: str | Path = ROOT / "out") -> dict:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    audio_work = out / "showcase_audio"
    audio_work.mkdir(parents=True, exist_ok=True)

    # 1. Fetch real public-domain Wikimedia Commons imagery into remotion/public/media/
    media_map = media_fetcher.fetch_media_pack(MEDIA_QUERIES, MEDIA_DIR)
    print(f"Fetched {len(media_map)}/{len(MEDIA_QUERIES)} Wikimedia archival images", flush=True)

    # 2. Synthesize dramatic narration beat-by-beat with edge-tts + measure exact durations
    beat_wavs: list[Path] = []
    beat_durs: list[float] = []
    for idx, beat in enumerate(SHOWCASE_BEATS):
        mp3_p = audio_work / f"beat_{idx:02d}.mp3"
        wav_p = audio_work / f"beat_{idx:02d}.wav"
        asyncio.run(_edge_synth_beat(beat["narration"], mp3_p))
        subprocess.run(
            [
                "ffmpeg", "-nostdin", "-y", "-i", str(mp3_p),
                "-af", "silenceremove=start_periods=1:start_silence=0.02:start_threshold=-42dB,apad=pad_dur=0.22",
                "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", str(wav_p),
            ],
            check=True,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=60,
        )
        mp3_p.unlink(missing_ok=True)
        beat_wavs.append(wav_p)
        beat_durs.append(round(_probe_dur(wav_p), 3))

    voice_wav = out / "showcase_voice.wav"
    concat_txt = audio_work / "concat.txt"
    concat_txt.write_text("\n".join(f"file '{p.resolve().as_posix()}'" for p in beat_wavs), encoding="utf-8")
    subprocess.run(
        ["ffmpeg", "-nostdin", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "1", str(voice_wav)],
        check=True,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        timeout=60,
    )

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
            "chapter": (idx - 1) // 3,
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
    print(f"Showcase ready: {len(scenes)} beats, {cursor:.2f}s ({total_frames} frames @ 24fps), mix={mix_wav}", flush=True)
    return {"duration_s": cursor, "total_frames": total_frames, "mix_wav": str(mix_wav), "media_count": len(media_map)}


if __name__ == "__main__":
    build_showcase()
