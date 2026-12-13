"""Deterministic word-level timing alignment from narration WAV + script_timed.json (zero-fail offline)."""
import argparse
import json
from pathlib import Path
import re
import wave


def _probe_wav_duration(wav_path: Path) -> float:
    with wave.open(str(wav_path), "rb") as wf:
        return wf.getnframes() / float(max(1, wf.getframerate()))


def align_words(
    wav_path: str | Path,
    script_timed: dict | list | str,
    out_json: str | Path,
) -> list[dict]:
    """Produce [{word, start, end}] anchored strictly to sentence start_s/end_s timestamps."""
    wav = Path(wav_path)
    out = Path(out_json)
    out.parent.mkdir(parents=True, exist_ok=True)

    if isinstance(script_timed, (str, Path)) and Path(script_timed).is_file():
        loaded = json.loads(Path(script_timed).read_text(encoding="utf-8"))
    elif isinstance(script_timed, str):
        loaded = {"sentences": [{"text": script_timed, "start_s": 0.0, "end_s": _probe_wav_duration(wav) if wav.is_file() else 10.0}]}
    else:
        loaded = script_timed

    sentences = loaded.get("sentences", loaded) if isinstance(loaded, dict) else loaded
    word_entries: list[dict] = []

    for sent in sentences:
        text = str(sent.get("display_text") or sent.get("text") or "")
        text = re.sub(r"\[(beat|pause)\]", " ", text, flags=re.IGNORECASE)
        tokens = [w for w in re.findall(r"[A-Za-z0-9\u0080-\uffff'’.-]+", text) if w.strip("-.")]
        if not tokens:
            continue
        start_s = float(sent.get("start_s") or 0.0)
        end_s = float(sent.get("end_s") or (start_s + max(0.5, len(tokens) * 0.35)))
        dur = max(0.08, end_s - start_s)
        # Leave tiny 0.06s trailing breathing margin inside sentence clip
        usable_dur = max(0.05, dur - min(0.08, dur * 0.08))
        weights = [max(2, len(re.sub(r"[^A-Za-z0-9\u0080-\uffff]", "", tok)) + 1) for tok in tokens]
        tot_w = float(sum(weights))

        cursor = start_s
        for tok, w in zip(tokens, weights):
            wd = usable_dur * (w / tot_w)
            w_end = min(end_s, cursor + wd)
            word_entries.append({
                "word": tok,
                "start": round(cursor, 3),
                "end": round(w_end, 3),
            })
            cursor = w_end

    out.write_text(json.dumps(word_entries, ensure_ascii=False, indent=2), encoding="utf-8")
    return word_entries


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Align narration words against script_timed.json.")
    ap.add_argument("wav")
    ap.add_argument("script_timed")
    ap.add_argument("out_json")
    ns = ap.parse_args(argv)
    words = align_words(ns.wav, ns.script_timed, ns.out_json)
    last_end = words[-1]["end"] if words else 0.0
    print(f"aligned {len(words)} words (last_end={last_end}s) -> {ns.out_json}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
