"""Claim ledger verification: every factual claim must cite >=1 retrieved source, and the cited
source text must support the claim (lexical overlap gate + numeric/date match gate) before an LLM pass."""
import re, json, unicodedata

STOP = set("the a an of and or to in on for with by is are was were be been it its that this as at from into than then which who whom".split())
NUM = re.compile(r"\b\d[\d,\.]*\b")

def _is_word_char(ch):
    return ch in ("'", "\u200d") or unicodedata.category(ch)[0] in ("L", "M", "N")

def tokens(s):
    words, cur = [], []
    for ch in unicodedata.normalize("NFC", s).lower():
        if _is_word_char(ch):
            cur.append(ch)
        elif cur:
            words.append("".join(cur).strip("'\u200d"))
            cur.clear()
    if cur:
        words.append("".join(cur).strip("'\u200d"))
    return {w for w in words if w not in STOP and len(w) > 2}

def numbers(s): return {n.rstrip(".,").replace(",","") for n in NUM.findall(s)}

def check_claim(claim, sources):
    """claim: {id,text,type,source_ids,confidence}; sources: {id:{url,text,retrieved_at}}"""
    issues = []
    if not claim.get("source_ids"):
        return {"id": claim["id"], "status": "reject", "issues": ["no_source"]}
    best = 0.0; num_ok = True
    ct, cn = tokens(claim["text"]), numbers(claim["text"])
    for sid in claim["source_ids"]:
        src = sources.get(sid)
        if not src: issues.append(f"missing_source:{sid}"); continue
        st = tokens(src["text"])
        overlap = len(ct & st)/max(1, len(ct)); best = max(best, overlap)
        if cn and not cn <= numbers(src["text"]): num_ok = False
    if best < 0.5: issues.append(f"low_overlap:{best:.2f}")
    if not num_ok: issues.append("number_not_in_source")
    if claim.get("type") in ("statistic","date","quote") and len(claim["source_ids"]) < 2 and claim.get("confidence","high") != "high":
        issues.append("needs_second_source")
    status = "pass" if not issues else ("reject" if any(i.startswith(("low_overlap","missing","number")) for i in issues) else "review")
    return {"id": claim["id"], "status": status, "issues": issues, "overlap": round(best,2)}

def verify_ledger(ledger, sources, min_pass_ratio=0.9):
    results = [check_claim(c, sources) for c in ledger["claims"]]
    n_pass = sum(r["status"]=="pass" for r in results)
    ratio = n_pass/max(1,len(results))
    rejected = [r["id"] for r in results if r["status"]=="reject"]
    return {"results": results, "pass_ratio": round(ratio,3), "rejected": rejected,
            "gate": "pass" if ratio >= min_pass_ratio and not rejected else "fail"}

def script_claims_covered(script_sentences, ledger):
    """Every sentence tagged factual:true must reference a ledger claim id that passed."""
    ids = {c["id"] for c in ledger["claims"]}
    return [s["id"] for s in script_sentences if s.get("factual") and s.get("claim_id") not in ids]
