#!/usr/bin/env python3
"""Historical GeoJSON basemap projector (1700-2010) with global offline fallback (Europe, USA, Asia, Middle East)."""
from __future__ import annotations
import json, math, os, urllib.request

AVAILABLE_YEARS = [1700, 1783, 1800, 1815, 1880, 1900, 1914, 1920, 1930, 1938, 1945, 1960, 1994, 2000, 2010]
BASE_URL = "https://raw.githubusercontent.com/aourednik/historical-basemaps/master/geojson/world_{year}.geojson"

GLOBAL_OFFLINE_GEOJSON = {
    "type": "FeatureCollection",
    "features": [
        {"type": "Feature", "properties": {"NAME": "France"}, "geometry": {"type": "Polygon", "coordinates": [[[-4.8, 48.4], [-1.8, 49.7], [2.5, 51.1], [8.2, 49.0], [7.5, 43.8], [3.2, 42.4], [-1.8, 43.4], [-4.8, 48.4]]]}},
        {"type": "Feature", "properties": {"NAME": "Germany"}, "geometry": {"type": "Polygon", "coordinates": [[[6.0, 51.8], [8.6, 54.9], [14.1, 53.9], [14.9, 51.0], [13.8, 48.5], [7.6, 47.6], [6.0, 51.8]]]}},
        {"type": "Feature", "properties": {"NAME": "Austria"}, "geometry": {"type": "Polygon", "coordinates": [[[9.6, 47.5], [13.8, 48.6], [17.0, 48.8], [17.1, 47.6], [13.7, 46.5], [9.6, 47.5]]]}},
        {"type": "Feature", "properties": {"NAME": "United Kingdom"}, "geometry": {"type": "Polygon", "coordinates": [[[-5.5, 50.1], [-5.2, 54.0], [-4.8, 58.6], [-1.8, 57.7], [1.7, 52.5], [1.4, 51.1], [-5.5, 50.1]]]}},
        {"type": "Feature", "properties": {"NAME": "United States"}, "geometry": {"type": "Polygon", "coordinates": [[[-124.5, 48.5], [-95.0, 49.0], [-67.0, 45.0], [-75.5, 35.0], [-81.0, 25.5], [-97.5, 26.0], [-117.0, 32.5], [-124.5, 48.5]]]}},
        {"type": "Feature", "properties": {"NAME": "Japan"}, "geometry": {"type": "Polygon", "coordinates": [[[130.0, 31.5], [131.0, 34.0], [136.5, 34.8], [140.8, 35.7], [141.5, 41.2], [145.0, 43.5], [141.5, 45.0], [139.5, 38.0], [135.0, 35.5], [130.0, 31.5]]]}},
        {"type": "Feature", "properties": {"NAME": "China"}, "geometry": {"type": "Polygon", "coordinates": [[[75.0, 39.0], [90.0, 48.0], [122.0, 52.0], [134.0, 48.0], [122.0, 31.0], [109.0, 20.0], [98.0, 24.0], [82.0, 29.0], [75.0, 39.0]]]}},
        {"type": "Feature", "properties": {"NAME": "India"}, "geometry": {"type": "Polygon", "coordinates": [[[68.5, 23.5], [74.5, 34.0], [80.0, 30.0], [88.5, 27.0], [94.0, 28.0], [88.0, 22.0], [80.2, 13.0], [77.5, 8.1], [72.8, 19.0], [68.5, 23.5]]]}},
        {"type": "Feature", "properties": {"NAME": "Sri Lanka"}, "geometry": {"type": "Polygon", "coordinates": [[[79.8, 9.8], [81.8, 7.5], [81.2, 6.0], [80.0, 6.0], [79.7, 7.5], [79.8, 9.8]]]}},
        {"type": "Feature", "properties": {"NAME": "Egypt"}, "geometry": {"type": "Polygon", "coordinates": [[[25.0, 31.5], [34.5, 31.2], [35.5, 22.0], [25.0, 22.0], [25.0, 31.5]]]}},
        {"type": "Feature", "properties": {"NAME": "Saudi Arabia"}, "geometry": {"type": "Polygon", "coordinates": [[[35.0, 29.0], [48.5, 29.5], [55.5, 22.0], [43.0, 16.5], [35.0, 29.0]]]}},
        {"type": "Feature", "properties": {"NAME": "Iran"}, "geometry": {"type": "Polygon", "coordinates": [[[44.5, 39.5], [54.0, 37.5], [61.5, 35.5], [61.5, 25.5], [50.0, 29.5], [44.5, 39.5]]]}},
    ],
}


def closest_era_year(year: int) -> int:
    best = AVAILABLE_YEARS[0]
    for y in AVAILABLE_YEARS:
        if y <= year:
            best = y
    return best


def fetch_basemap(year: int, cache_dir: str) -> str | None:
    os.makedirs(cache_dir, exist_ok=True)
    era = closest_era_year(year)
    dest = os.path.join(cache_dir, f"world_{era}.geojson")
    if os.path.exists(dest) and os.path.getsize(dest) > 10000:
        return dest
    try:
        req = urllib.request.Request(BASE_URL.format(year=era), headers={"User-Agent": "UndercurrentStudio/5.0"})
        with urllib.request.urlopen(req, timeout=45) as resp:
            data = resp.read()
        if len(data) > 10000:
            with open(dest, "wb") as f:
                f.write(data)
            return dest
    except Exception as exc:
        print(f"[v5/map] WARN basemap fetch skipped ({exc}); using offline map", flush=True)
    return None


def project_map(
    out_json: str,
    lon0: float,
    lon1: float,
    lat_top: float,
    year: int = 1950,
    cache_dir: str = ".cache/basemaps",
    width: int = 3840,
    offline_only: bool = False,
) -> dict:
    src = None if offline_only else fetch_basemap(year, cache_dir)
    if src and os.path.exists(src):
        with open(src, "r", encoding="utf-8") as f:
            g = json.load(f)
    else:
        g = GLOBAL_OFFLINE_GEOJSON

    W = width
    H = round(W * 9 / 16)
    span = max(8.0, lon1 - lon0)
    latc = max(-60.0, min(65.0, lat_top - span * 0.25))
    c = max(0.25, math.cos(math.radians(latc)))
    k = W / (span * c)
    lat_bot = lat_top - H / k

    def proj_pt(lon: float, lat: float) -> tuple[float, float]:
        return (round((lon - lon0) * c * k, 1), round((lat_top - lat) * k, 1))

    def rings(geom):
        if not geom:
            return []
        t = geom.get("type")
        if t == "Polygon":
            return geom.get("coordinates", [])
        if t == "MultiPolygon":
            return [r for poly in geom.get("coordinates", []) for r in poly]
        return []

    shapes: dict[str, list[str]] = {}
    for feat in g.get("features", []):
        props = feat.get("properties") or {}
        name = str(props.get("NAME") or props.get("name") or props.get("SUBJECTO") or "").strip()
        if not name or name.lower() == "unnamed":
            continue
        for ring in rings(feat.get("geometry")):
            if len(ring) < 4:
                continue
            xs = [p[0] for p in ring]
            ys = [p[1] for p in ring]
            if max(xs) < lon0 - 6 or min(xs) > lon1 + 6 or max(ys) < lat_bot - 6 or min(ys) > lat_top + 6:
                continue
            step = max(1, len(ring) // 160)
            pts = ring[::step]
            if pts[-1] != ring[-1]:
                pts.append(ring[-1])
            shapes.setdefault(name, []).append("M" + "L".join(f"{proj_pt(p[0], p[1])[0]},{proj_pt(p[0], p[1])[1]}" for p in pts) + "Z")

    payload = {
        "w": W,
        "h": H,
        "era_year": closest_era_year(year),
        "proj": {"lon0": lon0, "latTop": lat_top, "c": round(c, 6), "k": round(k, 4)},
        "shapes": {n: " ".join(v) for n, v in shapes.items()},
    }
    os.makedirs(os.path.dirname(out_json) or ".", exist_ok=True)
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(payload, f)
    print(f"[v5/map] projected {len(shapes)} areas for year={year} -> {out_json}", flush=True)
    return payload
