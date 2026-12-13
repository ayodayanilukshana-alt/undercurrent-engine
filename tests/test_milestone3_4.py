import json
import sqlite3
import sys
from pathlib import Path
import wave

import pytest

sys.path.insert(0, "engine")

import create_test_job
import init_db
import import_channels
from llm_router import LLMRouter, RelayClient, RouterError
import run_stages
from stages import research, script, topic, tts, verify
from stages.common import StageContext


class _SQLiteDB:
    def __init__(self):
        self.conn = sqlite3.connect(":memory:")

    def execute(self, sql, params=None):
        cur = self.conn.execute(sql, params or [])
        if cur.description is None:
            self.conn.commit()
            return []
        cols = [d[0] for d in cur.description]
        rows = [{cols[i]: row[i] for i in range(len(cols))} for row in cur.fetchall()]
        self.conn.commit()
        return rows

    def batch(self, statements):
        out = []
        for entry in statements:
            sql, params = (entry, None) if isinstance(entry, str) else entry
            out.append(self.execute(sql, params))
        return out


class _FakeStorage:
    def __init__(self):
        self.files: dict[tuple[str, str], bytes] = {}

    def put(self, tag, filename, local_path):
        data = Path(local_path).read_bytes()
        self.files[(tag, filename)] = data
        return {"tag": tag, "filename": filename, "size": len(data)}

    def get_signed_url(self, tag, filename):
        if (tag, filename) not in self.files:
            raise FileNotFoundError(f"{tag}/{filename}")
        return f"https://example.invalid/{tag}/{filename}"

    def download(self, tag, filename, dest_path):
        if (tag, filename) not in self.files:
            raise FileNotFoundError(f"{tag}/{filename}")
        dest = Path(dest_path)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(self.files[(tag, filename)])
        return dest

    def delete(self, tag, filename):
        return self.files.pop((tag, filename), None) is not None

    def delete_release(self, tag):
        keys = [k for k in self.files if k[0] == tag]
        for k in keys:
            del self.files[k]
        return bool(keys)


def _setup_db():
    db = _SQLiteDB()
    init_db.init_db("db/schema.sql", db=db)
    import_channels.import_channels("db/channels.seed.json", db=db, assert_all_disabled=True)
    return db


def _sample_sources():
    text = (
        "Joseph Whitworth proposed standardized screw threads in 1841 across Britain. "
        "Before 1841 every workshop cut its own bolts and nuts with unique pitches. "
        "British Standard Whitworth used a 55 degree thread angle and rounded crests. "
        "The Royal Navy adopted Whitworth threads for steam engine repairs in 1845. "
        "William Sellers introduced an alternative 60 degree flat-topped thread in 1864 in Philadelphia. "
        "During World War Two mismatched British and American bolt threads cost millions in spare parts. "
        "In 1948 the Unified Thread Standard merged the two systems at 60 degrees. "
        "Every railway, bridge, and locomotive relied on interchangeable fasteners after 1850."
    )
    return [
        {"id": "s1", "title": "British Standard Whitworth", "url": "https://en.wikipedia.org/wiki/British_Standard_Whitworth", "retrieved_at": "2026-12-13T00:00:00Z", "text": text},
        {"id": "s2", "title": "Unified Thread Standard", "url": "https://www.wikidata.org/wiki/Q12345", "retrieved_at": "2026-12-13T00:00:00Z", "text": text},
    ]


def _sample_claims(n=45):
    base = [
        ("Joseph Whitworth proposed standardized screw threads in 1841 across Britain", "date"),
        ("Before 1841 every workshop cut its own bolts and nuts with unique pitches", "fact"),
        ("British Standard Whitworth used a 55 degree thread angle and rounded crests", "statistic"),
        ("The Royal Navy adopted Whitworth threads for steam engine repairs in 1845", "date"),
        ("William Sellers introduced an alternative 60 degree flat-topped thread in 1864", "date"),
        ("In 1948 the Unified Thread Standard merged the two systems at 60 degrees", "date"),
        ("Every railway and locomotive relied on interchangeable fasteners after 1850", "fact"),
    ]
    claims = []
    for i in range(1, n + 1):
        txt, ctype = base[(i - 1) % len(base)]
        claims.append({
            "id": f"c{i}",
            "text": txt,
            "type": ctype,
            "source_ids": ["s1", "s2"] if ctype in ("date", "statistic") else ["s1"],
            "quote_span": txt[:60],
            "confidence": "high",
        })
    return claims


def _sample_script_sentences(n_words_target=1320):
    # 110 sentences * 12 words = 1320 words (inside 1200..2250)
    sentences = []
    for i in range(1, 111):
        factual = i % 2 == 1
        txt = (
            "Whitworth standardized British screw threads in 1841 across every major workshop. [beat]"
            if factual
            else "That quiet mechanical choice still shapes how modern machines stay together. [pause]"
        )
        sentences.append({
            "id": f"n{i:03d}",
            "text": txt,
            "factual": factual,
            "claim_id": f"c{((i - 1) % 40) + 1}" if factual else None,
            "chapter": ((i - 1) // 22) + 1,
            "emotion": "curious" if i == 1 else "calm",
            "visual_hint": "technical screw thread cutaway",
        })
    return sentences


def _write_tiny_wav(path: Path, seconds: float = 0.2) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    n = max(1, int(round(seconds * 48000)))
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(48000)
        wf.writeframes(b"\x01\x00" * n)


# --- RelayClient & Router tests ---


def test_relay_client_http_and_missing_key(monkeypatch):
    monkeypatch.delenv("RELAY_API_KEY", raising=False)
    monkeypatch.delenv("RELAY_KEY", raising=False)
    rc = RelayClient()
    with pytest.raises(RouterError, match="RELAY_API_KEY"):
        rc("deepseek-v4-flash", "hello")

    captured = {}

    class _Resp:
        def __init__(self, code, data):
            self.status_code = code
            self._data = data
            self.text = json.dumps(data)

        def json(self):
            return self._data

        def raise_for_status(self):
            if self.status_code >= 400:
                raise RuntimeError(f"HTTP {self.status_code}")

    def fake_get(url, headers=None, timeout=None):
        captured["models_url"] = url
        return _Resp(200, {"data": [{"id": "deepseek/deepseek-v4-flash"}, {"id": "qwen3.8-max"}]})

    def fake_post(url, headers=None, json=None, timeout=None):
        captured["url"] = url
        captured["headers"] = headers
        captured["payload"] = json
        return _Resp(200, {"choices": [{"message": {"content": '{"ok": true}'}}]})

    monkeypatch.setattr("llm_router.requests.get", fake_get)
    monkeypatch.setattr("llm_router.requests.post", fake_post)
    monkeypatch.setenv("RELAY_API_KEY", "rly-secret")
    router = LLMRouter("zero_spend")
    out = router.run("topic_discovery", "pick a topic")
    assert out["model"] == "deepseek/deepseek-v4-flash"
    assert out["output"] == '{"ok": true}'
    assert router.spent_ratio == pytest.approx(0.1)
    assert captured["models_url"] == "https://api.relaymodels.com/v1/models"
    assert captured["url"] == "https://api.relaymodels.com/v1/chat/completions"
    assert captured["headers"]["Authorization"] == "Bearer rly-secret"


def test_relay_discovery_cheapest_fallback_and_gemini_overflow(monkeypatch):
    class _Resp:
        def __init__(self, code, data):
            self.status_code = code
            self._data = data
            self.text = json.dumps(data)

        def json(self):
            return self._data

        def raise_for_status(self):
            if self.status_code >= 400:
                raise RuntimeError(f"HTTP {self.status_code}")

    # Case 1: none of topic_discovery's hardcoded IDs exist, falls back to cheapest <=0.3 model in RATIO
    monkeypatch.setattr(
        "llm_router.requests.get",
        lambda *a, **kw: _Resp(200, {"data": [{"id": "claude-sonnet-5"}, {"id": "vendor/qwen3.7-max"}, {"id": "muse-spark-1.2"}]}),
    )
    posted_models = []

    def post_ok(url, headers=None, json=None, timeout=None):
        posted_models.append(json["model"])
        return _Resp(200, {"choices": [{"message": {"content": "ok"}}]})

    monkeypatch.setattr("llm_router.requests.post", post_ok)
    monkeypatch.setenv("RELAY_API_KEY", "rly-secret")
    r1 = LLMRouter("zero_spend")
    res1 = r1.run("topic_discovery", "pick")
    assert res1["model"] == "muse-spark-1.2"
    assert posted_models == ["muse-spark-1.2"]
    assert r1.spent_ratio == pytest.approx(0.05)

    # Case 2: Relay models fail -> free Google AI Studio GEMINI_API_KEY overflow at ratio 0.0
    monkeypatch.setattr("llm_router.time.sleep", lambda _: None)
    monkeypatch.setenv("GEMINI_API_KEY", "gem-secret")

    def post_relay_fail_gemini_ok(url, headers=None, json=None, timeout=None):
        if "generativelanguage.googleapis.com" in url:
            return _Resp(200, {"candidates": [{"content": {"parts": [{"text": '{"fallback":"gemini"}'}]}}]})
        return _Resp(500, {"error": "relay down"})

    monkeypatch.setattr("llm_router.requests.post", post_relay_fail_gemini_ok)
    r2 = LLMRouter("zero_spend")
    res2 = r2.run("topic_discovery", "pick")
    assert res2["model"].startswith("gemini-free:")
    assert res2["output"] == '{"fallback":"gemini"}'
    assert r2.spent_ratio == 0.0


def test_router_exclude_models_differs_verifier():
    chain = LLMRouter("zero_spend").chain("claim_verification", exclude_models={"vendor/mimo-v2.6-pro"})
    assert "mimo-v2.6-pro" not in chain
    assert chain[0] == "deepseek-v4.1-flash"


# --- Stage-level & end-to-end tests ---


def test_whitelist_check():
    assert research.is_whitelisted_url("https://en.wikipedia.org/wiki/Standard_gauge")
    assert research.is_whitelisted_url("https://www.nist.gov/pml/weights-and-measures")
    assert not research.is_whitelisted_url("https://random-blog.example.com/post")


def test_verify_rejects_and_loops_back(tmp_path):
    db = _setup_db()
    job_id = create_test_job.create_test_job("the-quiet-standard", "zero_spend", db=db)
    store = _FakeStorage()
    tag = f"job-{job_id}"
    sources = _sample_sources()
    bad_claims = _sample_claims(42)
    bad_claims[0]["source_ids"] = []  # rejected by code gate
    bad_claims[1]["text"] = "Unrelated invented claim 1999 with no support"

    (tmp_path / job_id).mkdir(parents=True, exist_ok=True)
    ctx = StageContext(
        db=db,
        storage=store,
        router=LLMRouter("zero_spend", call=lambda m, p: "[]"),
        channel=db.execute("SELECT * FROM channels WHERE slug = ?", ["the-quiet-standard"])[0],
        work_dir=tmp_path / job_id,
        job_tag=tag,
    )
    from stages.common import save_json_artifact
    save_json_artifact(ctx, job_id, "sources", "sources.json", {"sources": sources})
    key = save_json_artifact(ctx, job_id, "raw_ledger", "raw_ledger.json", {"claims": bad_claims, "builder_model": "nemotron-3-ultra", "loop": 0})
    job = db.execute("SELECT * FROM jobs WHERE id = ?", [job_id])[0]
    job["claim_ledger_key"] = key

    res = verify.run(job, ctx)
    assert res.next_state == "research"
    assert res.meta["loop_back"] is True


def test_tts_split_sentence_segments():
    segs = tts.split_sentence_segments("In 1841, [beat] Whitworth proposed a standard. [pause]")
    assert segs == [
        ("speech", "In 1841,"),
        ("silence", 0.14),
        ("speech", "Whitworth proposed a standard."),
        ("silence", 0.40),
    ]


def test_tts_gemini_circuit_breaker_trips_after_two_failures(monkeypatch, tmp_path):
    monkeypatch.setenv("GEMINI_TTS_DELAY_S", "0")
    gem_calls = []
    edge_calls = []

    def fail_gemini(text, lang, voice, out_wav):
        gem_calls.append(text)
        return False, "http_429"

    def ok_edge(text, lang, out_wav):
        edge_calls.append(text)
        _write_tiny_wav(out_wav, 0.2)
        return "en-US-AndrewMultilingualNeural(+0%)"

    monkeypatch.setattr(tts, "call_gemini_tts", fail_gemini)
    monkeypatch.setattr(tts, "call_edge_tts", ok_edge)
    monkeypatch.setattr(tts, "_concat_wavs", lambda wavs, out_wav: _write_tiny_wav(out_wav, 0.2))
    monkeypatch.setattr(tts, "probe_duration", lambda p: 0.2)

    sentences = [{"id": f"n{i}", "text": f"Sentence number {i}."} for i in range(15)]
    with pytest.raises(RuntimeError, match="circuit_breaker"):
        tts._synth_gemini_with_circuit_breaker(sentences, "en", tmp_path / "g")
    assert len(gem_calls) == 2

    wavs, durs, eng, _ = tts._synth_edge_sequential(sentences, "en", tmp_path / "e")
    assert eng == "edge"
    assert len(wavs) == 15 and len(edge_calls) == 15


def test_tts_3layer_falls_back_on_edge_connection_closed(monkeypatch, tmp_path):
    from edge_tts.exceptions import ConnectionClosedBeforeAudio

    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setenv("GEMINI_TTS_DELAY_S", "0")
    monkeypatch.setattr(tts.time, "sleep", lambda _: None)
    monkeypatch.setattr(tts, "call_gemini_tts", lambda text, lang, voice, out_wav: (False, "http_429"))
    monkeypatch.setattr(tts, "_concat_wavs", lambda wavs, out_wav: _write_tiny_wav(out_wav, max(0.2, len(wavs) * 0.2)))
    monkeypatch.setattr(tts, "probe_duration", lambda p: 0.4)

    def raise_1006(text, lang, out_wav, voice_pair=None):
        raise ConnectionClosedBeforeAudio("The service closed the connection before sending any audio (close code 1006)")

    piper_calls = []

    def ok_piper(text, lang, out_wav):
        piper_calls.append(text)
        _write_tiny_wav(out_wav, 0.2)
        return "en_US-ryan-high"

    monkeypatch.setattr(tts, "call_edge_tts", raise_1006)
    monkeypatch.setattr(tts, "call_piper_tts", ok_piper)

    sentences = [{"id": "s1", "text": "First sentence."}, {"id": "s2", "text": "Second sentence."}]
    res = tts.synthesize_sentences_3layer(sentences, "en", tmp_path / "narration.wav", work_dir=tmp_path)
    assert res["engine"] == "piper"
    assert res["voice"] == "en_US-ryan-high"
    assert len(piper_calls) == 2

    # Also verify edge-tts tries next voice when first voice drops with 1006
    voice_attempts = []

    def edge_second_voice_ok(text, lang, out_wav):
        voice_attempts.append(text)
        if len(voice_attempts) == 1:
            raise ConnectionClosedBeforeAudio("close code 1006")
        _write_tiny_wav(out_wav, 0.2)
        return "en-GB-RyanNeural(+0%)"

    monkeypatch.setattr(tts, "call_edge_tts", edge_second_voice_ok)
    res2 = tts.synthesize_sentences_3layer(sentences, "en", tmp_path / "narration2.wav", work_dir=tmp_path / "w2")
    assert res2["engine"] == "edge"
    assert res2["voice"] == "en-GB-RyanNeural(+0%)"


def test_zero_spend_chains_only_confirmed_live_models():
    from llm_router import CHAINS
    confirmed_live = {
        "nemotron-3.5-super-vl",
        "deepseek-v4-flash",
        "deepseek-v4.1-flash",
        "deepseek-v4.1-flash-1017",
        "mimo-v2.6-pro",
        "mimo-v2.6-flash",
        "mimo-v2.5-pro",
        "minimax-m3.1-flash",
    }
    for task, (z_chain, _q_chain) in CHAINS.items():
        for removed in ("hy4flash", "qwen3.7-max", "qwen3.8-max", "mimo-v2.5"):
            assert removed not in z_chain
        assert z_chain[0] != "nemotron-3-ultra", f"{task} puts slow nemotron-3-ultra first"
        assert set(z_chain) <= confirmed_live, f"{task} zero_spend has unconfirmed model: {z_chain}"


def test_router_logs_validation_reasons_dead_models_and_max_tokens(monkeypatch):
    from llm_router import extract_json

    # 1. extract_json handles commentary with extra braces around fenced JSON
    parsed = extract_json('Sure {note}: ```json\n{"a": 1, "b": [2, 3]}\n```\nHope that helps {ok}.')
    assert parsed == {"a": 1, "b": [2, 3]}

    # 2. Validator tuple and ValueError reasons surface in RouterError
    r_tuple = LLMRouter("zero_spend", call=lambda m, p: "bad")
    with pytest.raises(RouterError, match="word_count=980"):
        r_tuple.run("topic_discovery", "x", validate=lambda out: (False, "word_count=980"))

    r_exc = LLMRouter("zero_spend", call=lambda m, p: "bad")
    with pytest.raises(RouterError, match="missing_claim_ids"):
        r_exc.run("topic_discovery", "x", validate=lambda out: (_ for _ in ()).throw(ValueError("missing_claim_ids=['c99']")))

    # 3. Dead-model cache + max_tokens=12000 fallback to 8192 for script_draft
    calls = []

    class _Resp:
        def __init__(self, code, data, text=""):
            self.status_code = code
            self._data = data
            self.text = text or json.dumps(data)

        def json(self):
            return self._data

    monkeypatch.setattr(
        "llm_router.requests.get",
        lambda *a, **kw: _Resp(200, {"data": [{"id": "deepseek-v4.1-flash"}, {"id": "mimo-v2.6-pro"}]}),
    )

    def fake_post(url, headers=None, json=None, timeout=None):
        calls.append((json["model"], json.get("max_tokens")))
        if json["model"] == "deepseek-v4.1-flash":
            return _Resp(400, {"error": "Unknown model: deepseek-v4.1-flash"}, text="Unknown model")
        if json["model"] == "mimo-v2.6-pro" and json.get("max_tokens") == 12000:
            return _Resp(400, {"error": "max_tokens too large"}, text="max_tokens exceeds limit")
        return _Resp(200, {"choices": [{"message": {"content": "ok"}}]})

    monkeypatch.setattr("llm_router.requests.post", fake_post)
    monkeypatch.setenv("RELAY_API_KEY", "rly-secret")
    router = LLMRouter("zero_spend")
    res1 = router.run("script_draft", "write script")
    assert res1["model"] == "mimo-v2.6-pro"
    assert ("deepseek-v4.1-flash", 12000) in calls
    assert ("mimo-v2.6-pro", 12000) in calls
    assert ("mimo-v2.6-pro", 8192) in calls

    # Subsequent call skips dead deepseek-v4.1-flash completely
    calls.clear()
    res2 = router.run("script_draft", "write again")
    assert res2["model"] == "mimo-v2.6-pro"
    assert all(m != "deepseek-v4.1-flash" for m, _ in calls)


def test_script_repair_failure_keeps_validated_draft(tmp_path):
    db = _setup_db()
    job_id = create_test_job.create_test_job("the-quiet-standard", "zero_spend", db=db)
    store = _FakeStorage()
    (tmp_path / job_id).mkdir(parents=True, exist_ok=True)
    channel = db.execute("SELECT * FROM channels WHERE slug = ?", ["the-quiet-standard"])[0]

    # Add one >26-word sentence with a comma so deterministic cleanup splits it cleanly
    sentences = _sample_script_sentences()
    sentences[0]["text"] = (
        "In 1841 Joseph Whitworth walked across dozens of British machine shops and found that no two workshops "
        "could agree on how many threads belonged on a single iron bolt, which stalled repairs nationwide."
    )

    def stub_call(model, prompt):
        if "REQUIRED STRUCTURE:" in prompt:
            return json.dumps({
                "title_working": "The Screw Thread Standard",
                "chapters": [
                    {"n": 1, "name": "Cold Open", "question": "Why?", "reveal": "No pitch", "claim_ids": ["c1"], "target_seconds": 90, "interrupts": ["stat"]},
                    {"n": 2, "name": "1841", "question": "Who?", "reveal": "Whitworth", "claim_ids": ["c2"], "target_seconds": 180, "interrupts": ["diagram"]},
                    {"n": 3, "name": "1948", "question": "Then?", "reveal": "ISO", "claim_ids": ["c3"], "target_seconds": 180, "interrupts": ["map"]},
                ],
                "loops": [{"opens_in": 1, "pays_off_in": 3}],
            })
        if "Audit this script for retention" in prompt:
            raise RuntimeError("all repair models unavailable")
        if "CHAPTER_NUMBER:" in prompt:
            import re
            ch_n = int(re.search(r"CHAPTER_NUMBER:\s*(\d+)", prompt).group(1))
            slices = [sentences[:37], sentences[37:74], sentences[74:]]
            return json.dumps(slices[ch_n - 1])
        raise AssertionError("unexpected prompt")

    ctx = StageContext(
        db=db,
        storage=store,
        router=LLMRouter("zero_spend", call=stub_call),
        channel=channel,
        work_dir=tmp_path / job_id,
        job_tag=f"job-{job_id}",
    )
    from stages.common import save_json_artifact
    save_json_artifact(ctx, job_id, "ledger", "ledger.json", {"claims": _sample_claims(45)})
    job = db.execute("SELECT * FROM jobs WHERE id = ?", [job_id])[0]
    job["topic_json"] = json.dumps({"topic": "Whitworth Threads", "angle": "Hidden industrial standard", "target_minutes": 9})

    res = script.run(job, ctx)
    assert res.next_state == "tts"
    assert res.meta["repair_model"] == "deterministic_fallback"
    saved = json.loads(store.files[(f"job-{job_id}", "script.json")].decode("utf-8"))
    assert saved["models"]["repair"] == "deterministic_fallback"
    ids = [s["id"] for s in saved["sentences"]]
    assert "n001" in ids and "n001a" in ids
    assert saved["word_count"] >= 1150


def test_script_chapter_by_chapter_merge_and_expansion(tmp_path):
    db = _setup_db()
    job_id = create_test_job.create_test_job("the-quiet-standard", "zero_spend", db=db)
    store = _FakeStorage()
    (tmp_path / job_id).mkdir(parents=True, exist_ok=True)
    channel = db.execute("SELECT * FROM channels WHERE slug = ?", ["the-quiet-standard"])[0]

    seen_tails = []
    expanded_chapters = []

    def _make_sents(ch_n: int, count: int, prefix: str):
        out = []
        for i in range(1, count + 1):
            factual = i % 2 == 1
            out.append({
                "id": f"x{i}",
                "text": (
                    f"Chapter {ch_n} {prefix} evidence {i} confirms Whitworth unified British workshops in 1841."
                    if factual
                    else f"Chapter {ch_n} {prefix} line {i} explains why engineers rejected mismatched threads across towns."
                ),
                "factual": factual,
                "claim_id": f"c{((ch_n * 5 + i) % 40) + 1}" if factual else None,
                "chapter": ch_n,
                "emotion": "curious",
                "visual_hint": "workshop cutaway",
            })
        return out

    def stub_call(model, prompt):
        import re
        if "REQUIRED STRUCTURE:" in prompt:
            return json.dumps({
                "title_working": "Chapter Merge & Expansion Test",
                "chapters": [
                    {"n": k, "name": f"Ch {k}", "question": "Q?", "reveal": "R!", "claim_ids": [f"c{k}"], "target_seconds": 95, "interrupts": ["stat"]}
                    for k in range(1, 7)
                ],
                "loops": [{"opens_in": 1, "pays_off_in": 6}],
            })
        if "Audit this script for retention" in prompt:
            payload = json.loads(prompt.split("SCRIPT:", 1)[1].strip())
            return json.dumps(payload)
        if "CHAPTER_NUMBER:" in prompt:
            ch_n = int(re.search(r"CHAPTER_NUMBER:\s*(\d+)", prompt).group(1))
            tail_str = re.search(r"PREVIOUS_CHAPTER_LAST_2_SENTENCES:\s*(\[.*?\])", prompt).group(1)
            seen_tails.append((ch_n, json.loads(tail_str)))
            if "EXPANSION_NOTE:" in prompt:
                expanded_chapters.append(ch_n)
                return json.dumps(_make_sents(ch_n, 32, "expanded"))
            # Initial pass deliberately short on ch 1..6 (150*2 + 175*4 = 1000 < 1150) to trigger targeted expansion
            cnt = 12 if ch_n in (1, 2) else 14
            return json.dumps(_make_sents(ch_n, cnt, "draft"))
        raise AssertionError("unexpected prompt")

    ctx = StageContext(
        db=db,
        storage=store,
        router=LLMRouter("zero_spend", call=stub_call),
        channel=channel,
        work_dir=tmp_path / job_id,
        job_tag=f"job-{job_id}",
    )
    from stages.common import save_json_artifact
    save_json_artifact(ctx, job_id, "ledger", "ledger.json", {"claims": _sample_claims(45)})
    job = db.execute("SELECT * FROM jobs WHERE id = ?", [job_id])[0]
    job["topic_json"] = json.dumps({"topic": "Whitworth Threads", "angle": "Hidden industrial standard", "target_minutes": 10})

    res = script.run(job, ctx)
    assert res.next_state == "tts"
    # Chapter 1 received empty tail; Chapter 2 received last 2 sentences of Chapter 1
    assert seen_tails[0] == (1, [])
    assert seen_tails[1][0] == 2 and len(seen_tails[1][1]) == 2
    assert expanded_chapters == [1, 2]
    saved = json.loads(store.files[(f"job-{job_id}", "script.json")].decode("utf-8"))
    assert [s["id"] for s in saved["sentences"]] == [f"n{i:03d}" for i in range(1, len(saved["sentences"]) + 1)]
    assert 1200 <= saved["word_count"] <= 2250


def test_end_to_end_pipeline_topic_to_tts_and_resume(monkeypatch, tmp_path):
    db = _setup_db()
    job_id = create_test_job.create_test_job("the-quiet-standard", "zero_spend", db=db)
    store = _FakeStorage()

    # Mock external Wikipedia/Wikidata fetchers
    monkeypatch.setattr(
        topic,
        "fetch_candidates",
        lambda ch: [{"source": "wikipedia_dyk", "title": "British Standard Whitworth", "summary": "First national screw thread standard."}],
    )
    monkeypatch.setattr(research, "fetch_sources", lambda tp, lang: _sample_sources())

    # Mock audio/ffprobe calls so test runs fast without external ffmpeg/network TTS
    monkeypatch.setenv("GEMINI_API_KEY", "test-gem-key")
    monkeypatch.setenv("GEMINI_TTS_DELAY_S", "0")
    monkeypatch.setattr(tts, "call_gemini_tts", lambda text, lang, voice, out_wav: (False, ""))
    # Also test fallback to edge-tts: Gemini returns False -> cleanly switches entire job to edge-tts
    def fake_edge(text, lang, out_wav):
        _write_tiny_wav(out_wav, 0.25)
        return "en-US-AndrewMultilingualNeural(+0%)"

    monkeypatch.setattr(tts, "call_edge_tts", fake_edge)
    monkeypatch.setattr(tts, "_concat_wavs", lambda wavs, out_wav: _write_tiny_wav(out_wav, max(0.25, len(wavs) * 0.25)))
    monkeypatch.setattr(tts, "probe_duration", lambda p: 27.5 if Path(p).name == "narration.wav" else 0.25)

    calls = []
    sentences = _sample_script_sentences()

    def stub_llm(model, prompt):
        calls.append((model, prompt[:40]))
        if "propose 5 topics" in prompt:
            return json.dumps({
                "topics": [{
                    "topic": "Why Every Bolt Has Whitworth's Ghost Inside It",
                    "angle": "Standardized screw threads quietly created interchangeable industrial manufacturing.",
                    "why_it_is_surprising": "Before 1841 two identical-looking bolts from rival shops could not fit.",
                    "search_terms": ["British Standard Whitworth", "Unified Thread Standard"],
                    "target_minutes": 9,
                    "risk": "low",
                    "evergreen_score": 9,
                }],
                "pick": 0,
            })
        if "extract 60-120 atomic factual claims" in prompt:
            return json.dumps({"claims": _sample_claims(45)})
        if "skeptical fact-checker" in prompt:
            # Verify builder model was excluded!
            assert model != "deepseek-v4-flash"
            # Return verdicts matching all claim ids present in the payload
            payload_str = prompt.split("CLAIMS+SOURCES:", 1)[1].split("OUTPUT JSON", 1)[0].strip()
            batch_claims = json.loads(payload_str)
            verdicts = []
            for idx, item in enumerate(batch_claims):
                if idx == 0:
                    verdicts.append({
                        "id": item["id"],
                        "verdict": "partially",
                        "fix": "Joseph Whitworth proposed standardized screw threads in 1841 across Britain",
                        "note": "tightened scope",
                    })
                elif idx == len(batch_claims) - 1 and len(batch_claims) > 40:
                    verdicts.append({"id": item["id"], "verdict": "unsupported", "note": "dropped"})
                else:
                    verdicts.append({"id": item["id"], "verdict": "supported", "note": "exact match"})
            return json.dumps(verdicts)
        if "REQUIRED STRUCTURE:" in prompt:
            return json.dumps({
                "title_working": "The Screw Thread That Built Modern Industry",
                "chapters": [
                    {"n": 1, "name": "Cold Open", "question": "Why did bolts fail?", "reveal": "No shared pitch", "claim_ids": ["c1"], "target_seconds": 90, "interrupts": ["stat"]},
                    {"n": 2, "name": "1841", "question": "Who fixed it?", "reveal": "Whitworth", "claim_ids": ["c2", "c3"], "target_seconds": 180, "interrupts": ["diagram"]},
                    {"n": 3, "name": "1948", "question": "Why change again?", "reveal": "Unified 60 deg", "claim_ids": ["c6"], "target_seconds": 180, "interrupts": ["map"]},
                ],
                "loops": [{"opens_in": 1, "pays_off_in": 3}],
            })
        if "CHAPTER_NUMBER:" in prompt:
            import re
            ch_n = int(re.search(r"CHAPTER_NUMBER:\s*(\d+)", prompt).group(1))
            slices = [sentences[:37], sentences[37:74], sentences[74:]]
            return json.dumps(slices[ch_n - 1])
        if "Audit this script for retention" in prompt:
            return json.dumps(sentences)
        raise AssertionError(f"Unexpected prompt: {prompt[:120]}")

    router = LLMRouter("zero_spend", call=stub_llm)
    summary = run_stages.run_job(
        job_id,
        upto_stage="tts",
        db=db,
        storage_client=store,
        router=router,
        work_root=tmp_path,
    )

    assert summary["state"] == "scenes"
    assert [s["stage"] for s in summary["stages"]] == ["topic", "research", "verify", "script", "tts"]
    assert summary["router_ratio_spent"] > 0

    job_row = db.execute("SELECT * FROM jobs WHERE id = ?", [job_id])[0]
    assert job_row["lock_owner"] is None
    assert job_row["topic_json"]
    assert job_row["claim_ledger_key"] == f"job-{job_id}/ledger.json"
    assert job_row["script_key"] == f"job-{job_id}/script.json"
    assert job_row["srt_key"] == f"job-{job_id}/captions.srt"

    timed = json.loads(store.files[(f"job-{job_id}", "script_timed.json")].decode("utf-8"))
    assert timed["tts_engine"] == "edge"
    assert timed["total_duration_s"] == 27.5
    assert len(timed["sentences"]) == 110
    assert (f"job-{job_id}", "narration.wav") in store.files
    assert (f"job-{job_id}", "captions.srt") in store.files
    assert "00:00:00,000 -->" in store.files[(f"job-{job_id}", "captions.srt")].decode("utf-8")

    # Resumability / idempotency check: re-running from topic..tts skips every stage with 0 new LLM calls
    prev_calls = len(calls)
    resumed = run_stages.run_job(
        job_id,
        from_stage="topic",
        upto_stage="tts",
        db=db,
        storage_client=store,
        router=router,
        work_root=tmp_path,
    )
    assert len(calls) == prev_calls
    assert all(s["meta"].get("skipped") is True for s in resumed["stages"])


def test_run_stages_records_alert_on_third_failure(monkeypatch, tmp_path):
    db = _setup_db()
    job_id = create_test_job.create_test_job("the-quiet-standard", "zero_spend", db=db)
    store = _FakeStorage()
    monkeypatch.setattr(topic, "fetch_candidates", lambda ch: [{"source": "test", "title": "T", "summary": "S"}])
    bad_router = LLMRouter("zero_spend", call=lambda m, p: (_ for _ in ()).throw(RuntimeError("boom")))

    for attempt in (1, 2):
        with pytest.raises(RouterError):
            run_stages.run_job(job_id, upto_stage="topic", db=db, storage_client=store, router=bad_router, work_root=tmp_path)
        row = db.execute("SELECT state, attempt, lock_owner FROM jobs WHERE id = ?", [job_id])[0]
        assert row["state"] == "topic"
        assert row["attempt"] == attempt
        assert row["lock_owner"] is None

    with pytest.raises(RouterError):
        run_stages.run_job(job_id, upto_stage="topic", db=db, storage_client=store, router=bad_router, work_root=tmp_path)
    row = db.execute("SELECT state, attempt FROM jobs WHERE id = ?", [job_id])[0]
    assert row["state"] == "failed"
    assert row["attempt"] == 3
    alerts = db.execute("SELECT level, message FROM alerts WHERE job_id = ?", [job_id])
    assert len(alerts) == 1 and alerts[0]["level"] == "error"
