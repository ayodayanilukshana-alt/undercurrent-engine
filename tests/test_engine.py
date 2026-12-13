import sys, pytest; sys.path.insert(0, "engine")
from llm_router import LLMRouter, RouterError, RATIO, CHAINS, MAX_ZERO_RATIO
from render_planner import Scene, plan_chunks, check, FPS
from claim_verifier import verify_ledger, check_claim, tokens

def test_zero_spend_chains_cheap():
    for t in CHAINS:
        for m in LLMRouter("zero_spend").chain(t): assert RATIO[m] <= MAX_ZERO_RATIO

def test_router_fallback():
    calls=[]
    def call(m,p):
        calls.append(m)
        if len(calls)<3: raise RuntimeError("429")
        return "ok"
    r = LLMRouter("zero_spend", call).run("script_draft","x")
    assert r["attempts"]==3 and len(calls)==3

def test_router_all_fail():
    with pytest.raises(RouterError): LLMRouter("zero_spend", lambda m,p:(_ for _ in ()).throw(RuntimeError("x"))).run("seo_packaging","x")

def _scenes(total_s, n):
    d = total_s/n
    return [Scene(f"s{i}", i*d, (i+1)*d, "standard", chapter=i*6//n) for i in range(n)]

@pytest.mark.parametrize("minutes", [8, 12, 15])
def test_render_fits(minutes):
    plan = plan_chunks(_scenes(minutes*60, minutes*6))
    t = check(plan, minutes)
    assert t["fits_before_deadline"] and t["total_min"] < 90
    assert plan[0]["frame_start"]==0 and plan[-1]["frame_end"]==round(minutes*60*FPS)
    for a,b in zip(plan, plan[1:]): assert a["frame_end"]==b["frame_start"]

def test_claims():
    src={"w1":{"text":"The Suez Canal opened in 1869 and is 193 km long."}}
    good={"id":"c1","text":"The Suez Canal opened in 1869","type":"date","source_ids":["w1"],"confidence":"high"}
    bad={"id":"c2","text":"The Suez Canal opened in 1870","type":"date","source_ids":["w1"]}
    none={"id":"c3","text":"x is true","source_ids":[]}
    assert check_claim(good,src)["status"]=="pass"
    assert check_claim(bad,src)["status"]=="reject"
    assert verify_ledger({"claims":[good,none]},src)["gate"]=="fail"

def test_unicode_claims():
    assert {"කොළඹ", "ශ්‍රී", "ලංකාවේ"} <= tokens("කොළඹ ශ්‍රී ලංකාවේ වාරි පද්ධති.")
    assert {"münchen", "straße", "größe"} <= tokens("Die Straße in München hat Größe.")
    assert {"españa", "inauguró"} <= tokens("El canal de España se inauguró en 1869.")
    src = {
        "si1": {"text": "ශ්‍රී ලංකාවේ කොළඹ වරාය 1875 වසරේදී ඉදිකිරීම ආරම්භ විය."},
        "de1": {"text": "Die große Straße in München wurde 1869 eröffnet."},
        "es1": {"text": "El puerto histórico de España se inauguró en 1869."},
    }
    si_ok = {"id": "c1", "text": "කොළඹ වරාය 1875 වසරේදී ආරම්භ විය", "type": "date", "source_ids": ["si1"], "confidence": "high"}
    de_ok = {"id": "c2", "text": "Die große Straße in München wurde 1869 eröffnet", "type": "date", "source_ids": ["de1"], "confidence": "high"}
    es_ok = {"id": "c3", "text": "El puerto de España se inauguró en 1869", "type": "date", "source_ids": ["es1"], "confidence": "high"}
    si_bad = {"id": "c4", "text": "කොළඹ වරාය 1900 වසරේදී ආරම්භ විය", "type": "date", "source_ids": ["si1"], "confidence": "high"}
    assert check_claim(si_ok, src)["status"] == "pass"
    assert check_claim(de_ok, src)["status"] == "pass"
    assert check_claim(es_ok, src)["status"] == "pass"
    assert check_claim(si_bad, src)["status"] == "reject"
