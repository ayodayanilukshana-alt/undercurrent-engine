"""End-to-end 60-second V3 Senior-Editor mini-documentary builder."""
import argparse
import json
from pathlib import Path
import re
import sys

_ENGINE_DIR = str(Path(__file__).resolve().parent)
if _ENGINE_DIR not in sys.path:
    sys.path.insert(0, _ENGINE_DIR)

import audio_sfx
from llm_router import LLMRouter, extract_json
import media_fetcher
from media_prep import align
from stages import director_code, tts
from stages.common import ts_log

ROOT = Path(__file__).resolve().parent.parent


def _draft_60s_story(topic: str, router: LLMRouter) -> dict:
    prompt = (
        f"You are a senior documentary writer creating a gripping 60-second cold-open mini-documentary about: {topic}\n"
        "Return ONLY valid JSON with:\n"
        '{"photo_queries": [4 concise archival search phrases suitable for Wikimedia Commons],'
        ' "video_queries": [2 concise public-domain footage search phrases],'
        ' "region_bbox": {"lon0": -10, "lon1": 25, "lat_top": 58},'
        ' "sentences": [{"id": "n001", "text": "<punchy spoken sentence, 10-18 words, max 140 words total across 9-11 sentences>"}]}\n'
        "Focus on concrete dates, names, locations, and stakes."
    )
    try:
        def _val(raw) -> bool:
            obj = extract_json(raw)
            if not isinstance(obj, dict):
                raise ValueError("not_dict")
            sents = obj.get("sentences") or []
            if len(sents) < 4:
                raise ValueError("too_few_sentences")
            return True

        res = router.run("script_draft", prompt, validate=_val)
        data = extract_json(res["output"])
        ts_log(f"[V3 Demo] Story scripted via {res['model']} ({len(data['sentences'])} sentences)")
        return data
    except Exception as exc:
        ts_log(f"[WARN] Story LLM failed ({str(exc)[:140]}); using grounded built-in 60s script")
        return {
            "photo_queries": [topic, "Eiffel Tower Paris 1925", "Paris vintage newspaper archive", "Victor Lustig"],
            "video_queries": ["Paris vintage 1920s", "Eiffel Tower"],
            "region_bbox": {"lon0": -6.0, "lon1": 16.0, "lat_top": 54.0},
            "sentences": [
                {"id": "n001", "text": f"Paris, spring nineteen twenty-five. One man checks into a luxury suite with an impossible plan for {topic}."},
                {"id": "n002", "text": "A morning newspaper carries a quiet complaint about rust and steep city repair bills."},
                {"id": "n003", "text": "Within days, five major scrap dealers receive an official-looking invitation on government stationery."},
                {"id": "n004", "text": "Inside a rented limousine, the supposed deputy director whispers a state secret."},
                {"id": "n005", "text": "The landmark is too expensive to maintain, he claims, so Paris has voted to tear it down."},
                {"id": "n006", "text": "Seven thousand tons of iron are about to be auctioned behind closed doors."},
                {"id": "n007", "text": "Every dealer inspects the forged seal, weighs the numbers, and rushes to submit a sealed bid."},
                {"id": "n008", "text": "One nervous buyer hands over a suitcase of cash plus a discreet extra bribe to win."},
                {"id": "n009", "text": "An hour later, the swindler boards a midnight train for Vienna and disappears without a trace."},
                {"id": "n010", "text": "Too humiliated to call the police, the victim stays silent, letting the con man try twice."},
            ],
        }


def run_v3_demo(
    topic: str,
    *,
    look: str = "noir_3d_archive",
    mode: str = "zero_spend",
    router: LLMRouter | None = None,
) -> dict:
    router = router or LLMRouter(mode=mode)
    out_dir = ROOT / "out"
    work_dir = ROOT / "work"
    pub_dir = ROOT / "remotion" / "public" / "v3_demo"
    out_dir.mkdir(parents=True, exist_ok=True)
    work_dir.mkdir(parents=True, exist_ok=True)
    pub_dir.mkdir(parents=True, exist_ok=True)

    # 1. Script + search plan
    story = _draft_60s_story(topic, router)
    sentences = [
        {"id": f"n{i:03d}", "chapter": 0, "text": str(s.get("text") or "").strip()}
        for i, s in enumerate(story["sentences"], start=1)
        if str(s.get("text") or "").strip()
    ]

    # 2. Fetch real archive, stock B-roll, procedural look textures, and projected regional basemap
    manifest = media_fetcher.fetch_story_assets(
        topic,
        story.get("photo_queries") or [topic],
        pub_dir,
        public_prefix="v3_demo",
        look=look,
        seed=1925,
        video_queries=story.get("video_queries") or [topic],
        region_bbox=story.get("region_bbox"),
    )
    ts_log(f"[V3 Demo] Assets ready: {len(manifest['photos'])} photos, {len(manifest['videos'])} videos, look={look}")

    # 3. Synthesize 3-layer continuous voiceover + exact word-level alignment (words.json)
    voice_wav = out_dir / "v3_voice.wav"
    tts_res = tts.synthesize_sentences_3layer(sentences, "en", voice_wav, work_dir=work_dir / "v3_tts")
    durs = tts_res["sentence_durations"]
    cursor = 0.0
    timed_sents = []
    for s, dur in zip(sentences, durs):
        st = round(cursor, 3)
        en = round(cursor + dur, 3)
        clean_txt = re.sub(r"\s+", " ", re.sub(r"\[(beat|pause)\]", "", s["text"], flags=re.IGNORECASE)).strip()
        timed_sents.append({**s, "display_text": clean_txt, "start_s": st, "end_s": en, "duration_s": dur})
        cursor = en

    total_dur = max(4.0, round(float(tts_res["total_duration_s"]), 3))
    script_timed = {"title": topic, "language": "en", "total_duration_s": total_dur, "sentences": timed_sents}
    timed_path = work_dir / "v3_script_timed.json"
    timed_path.write_text(json.dumps(script_timed, ensure_ascii=False, indent=2), encoding="utf-8")

    words_path = work_dir / "v3_words.json"
    words = align.align_words(voice_wav, script_timed, words_path)

    # 4. Senior-Editor Code-Director generates bespoke Chapter_0.tsx + sfx_cues.json + runs tsc gate
    dir_res = director_code.generate_chapter(
        0,
        sentences=timed_sents,
        words=words,
        look_name=look,
        manifest=manifest,
        duration_s=total_dur,
        router=router,
        remotion_dir=ROOT / "remotion",
        existing_chapter_ids=[0],
    )
    cues_path = out_dir / "sfx_cues.json"
    cues_path.write_text(json.dumps({"cues": dir_res["sfx_cues"]}, ensure_ascii=False, indent=2), encoding="utf-8")

    # 5. Frame-exact SFX + music underscore + voice mixed to -14 LUFS
    mix_wav = out_dir / "v3_mix.wav"
    audio_sfx.mix_with_cues(
        voice_wav,
        dir_res["sfx_cues"],
        mix_wav,
        look=look,
        duration_s=total_dur,
        work_dir=work_dir / "v3_audio_mix",
    )

    # 6. Write GeneratedDoc props
    props_doc = {
        "look": look,
        "fps": 24,
        "width": 1920,
        "height": 1080,
        "grain_prefix": manifest["textures"]["grain_prefix"],
        "chapters": [{"id": "0", "start_s": 0.0, "end_s": total_dur, "transition": "none"}],
    }
    props_path = work_dir / "v3_props.json"
    props_path.write_text(json.dumps(props_doc, ensure_ascii=False, indent=2), encoding="utf-8")

    summary = {
        "topic": topic,
        "look": look,
        "duration_s": total_dur,
        "frames": round(total_dur * 24),
        "tts_engine": tts_res["engine"],
        "words_aligned": len(words),
        "director_models": dir_res["models"],
        "tsc_repairs": dir_res["repaired"],
        "used_fallback": dir_res["used_fallback"],
        "sfx_cues": len(dir_res["sfx_cues"]),
        "router_ratio_spent": round(router.spent_ratio, 4),
    }
    print(f"V3_DEMO_READY {json.dumps(summary)}", flush=True)
    return summary


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Build 60s V3 AI Senior-Editor mini-documentary.")
    ap.add_argument("--topic", default="How the 1925 Eiffel Tower Scrap Metal Scam Fooled Paris")
    ap.add_argument("--look", default="noir_3d_archive", choices=["vintage_dossier", "noir_3d_archive", "tactical_atlas", "editorial_cinema"])
    ap.add_argument("--mode", default="zero_spend", choices=["zero_spend", "quality"])
    ns = ap.parse_args(argv)
    run_v3_demo(ns.topic, look=ns.look, mode=ns.mode)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
