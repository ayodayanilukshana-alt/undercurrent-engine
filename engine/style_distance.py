"""Anti-template check: every pair of channel Style DNAs must differ enough to avoid looking like one template."""
import itertools, math
CAT = ["texture","map_style","camera"]
def _hex(c): return tuple(int(c[i:i+2],16) for i in (1,3,5))
def _pal(a,b):
    ks = ["bg","ink","accent1","accent2"]
    return sum(math.dist(_hex(a["palette"][k]),_hex(b["palette"][k])) for k in ks)/(4*441.67)
def distance(a,b):
    d = 0.0
    d += 0.30*_pal(a,b)
    d += 0.15*(a["typography"]["display"]!=b["typography"]["display"])
    d += 0.15*sum(a[k]!=b[k] for k in CAT)/len(CAT)
    d += 0.10*(a["layout"]["card"]!=b["layout"]["card"])
    d += 0.10*(a["motion"]["easing"]!=b["motion"]["easing"])
    d += 0.10*(a["illustration"]["fill_style"]!=b["illustration"]["fill_style"])
    d += 0.10*min(1,abs(a["pacing"]["avg_scene_s"]-b["pacing"]["avg_scene_s"])/6)
    return round(d,3)
def network_report(dnas, min_dist=0.35):
    bad = [(x,y,distance(dnas[x],dnas[y])) for x,y in itertools.combinations(dnas,2) if distance(dnas[x],dnas[y])<min_dist]
    return {"min_required":min_dist,"too_similar":bad,"ok":not bad}
