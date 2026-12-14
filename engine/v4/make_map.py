#!/usr/bin/env python3
"""Fetch closest historical-era GeoJSON basemap & project onto 3840x2160 SVG map plate JSON."""
from __future__ import annotations
import argparse, json, math, os, urllib.request

AVAILABLE_YEARS = [1700, 1783, 1800, 1815, 1880, 1900, 1914, 1920, 1930, 1938, 1945, 1960, 1994, 2000, 2010]
BASE_URL = "https://raw.githubusercontent.com/aourednik/historical-basemaps/master/geojson/world_{year}.geojson"

OFFLINE_FALLBACK_GEOJSON = {
    "type": "FeatureCollection",
    "features": [
        {"type": "Feature", "properties": {"NAME": "France"}, "geometry": {"type": "Polygon", "coordinates": [[[-4.8, 48.4], [-1.8, 49.7], [2.5, 51.1], [8.2, 49.0], [7.5, 47.6], [6.8, 45.8], [7.5, 43.8], [3.2, 42.4], [-1.8, 43.4], [-1.2, 46.2], [-4.8, 48.4]]]}},
        {"type": "Feature", "properties": {"NAME": "Germany"}, "geometry": {"type": "Polygon", "coordinates": [[[6.0, 51.8], [8.6, 54.9], [14.1, 53.9], [14.9, 51.0], [13.8, 48.5], [10.2, 47.4], [7.6, 47.6], [6.2, 49.5], [6.0, 51.8]]]}},
        {"type": "Feature", "properties": {"NAME": "Austria"}, "geometry": {"type": "Polygon", "coordinates": [[[9.6, 47.5], [13.8, 48.6], [17.0, 48.8], [17.1, 47.6], [16.0, 46.7], [13.7, 46.5], [10.4, 46.8], [9.6, 47.5]]]}},
        {"type": "Feature", "properties": {"NAME": "Switzerland"}, "geometry": {"type": "Polygon", "coordinates": [[[6.0, 46.2], [7.6, 47.6], [9.6, 47.5], [10.4, 46.6], [8.9, 45.8], [6.9, 45.9], [6.0, 46.2]]]}},
        {"type": "Feature", "properties": {"NAME": "United Kingdom"}, "geometry": {"type": "Polygon", "coordinates": [[[-5.5, 50.1], [-5.2, 54.0], [-4.8, 58.6], [-1.8, 57.7], [1.7, 52.5], [1.4, 51.1], [-5.5, 50.1]]]}},
        {"type": "Feature", "properties": {"NAME": "Italy"}, "geometry": {"type": "Polygon", "coordinates": [[[6.7, 45.8], [13.7, 46.5], [13.6, 45.5], [18.5, 40.1], [15.8, 38.0], [12.5, 41.9], [8.9, 44.4], [6.7, 45.8]]]}},
        {"type": "Feature", "properties": {"NAME": "Spain"}, "geometry": {"type": "Polygon", "coordinates": [[[-9.2, 43.0], [-1.8, 43.4], [3.2, 42.4], [-0.5, 38.3], [-5.6, 36.0], [-8.8, 37.0], [-9.2, 43.0]]]}},
        {"type": "Feature", "properties": {"NAME": "Belgium"}, "geometry": {"type": "Polygon", "coordinates": [[[2.5, 51.1], [5.8, 51.4], [6.2, 50.2], [4.9, 49.5], [2.5, 51.1]]]}},
        {"type": "Feature", "properties": {"NAME": "Czechoslovakia"}, "geometry": {"type": "Polygon", "coordinates": [[[12.1, 50.3], [14.9, 51.0], [18.8, 49.6], [22.4, 49.0], [22.1, 48.0], [17.0, 48.2], [13.8, 48.6], [12.1, 50.3]]]}},
        {"type": "Feature", "properties": {"NAME": "Poland"}, "geometry": {"type": "Polygon", "coordinates": [[[14.1, 53.9], [19.5, 54.6], [23.8, 53.8], [24.0, 50.2], [18.8, 49.6], [14.9, 51.0], [14.1, 53.9]]]}},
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
    url = BASE_URL.format(year=era)
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "UndercurrentV4/1.0"})
        with urllib.request.urlopen(req, timeout=45) as resp:
            data = resp.read()
        if len(data) > 10000:
            with open(dest, "wb") as f:
                f.write(data)
            print(f"[v4/map] downloaded historical basemap {era} -> {dest}", flush=True)
            return dest
    except Exception as exc:
        print(f"[v4/map] WARN: basemap download failed ({exc}); using offline fallback", flush=True)
    return None


def project_map(
    out_json: str,
    lon0: float,
    lon1: float,
    lat_top: float,
    year: int = 1925,
    cache_dir: str = ".cache/basemaps",
    lat_c: float | None = None,
    width: int = 3840,
    offline_only: bool = False,
) -> dict:
    src_path = None if offline_only else fetch_basemap(year, cache_dir)
    if src_path and os.path.exists(src_path):
        with open(src_path, "r", encoding="utf-8") as f:
            g = json.load(f)
    else:
        g = OFFLINE_FALLBACK_GEOJSON

    W = width
    H = round(W * 9 / 16)
    latc = lat_c if lat_c is not None else lat_top - (lon1 - lon0) * 0.28
    c = math.cos(math.radians(latc))
    k = W / max(1e-6, (lon1 - lon0) * c)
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
            if max(xs) < lon0 - 5 or min(xs) > lon1 + 5 or max(ys) < lat_bot - 5 or min(ys) > lat_top + 5:
                continue
            step = max(1, len(ring) // 180)
            pts = ring[::step]
            if pts[-1] != ring[-1]:
                pts.append(ring[-1])
            path = "M" + "L".join(f"{proj_pt(p[0], p[1])[0]},{proj_pt(p[0], p[1])[1]}" for p in pts) + "Z"
            shapes.setdefault(name, []).append(path)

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
    print(f"[v4/map] projected {len(shapes)} areas (lat {lat_bot:.1f}..{lat_top:.1f}) -> {out_json}", flush=True)
    return payload


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("out_json")
    ap.add_argument("--lon0", type=float, default=-5.0)
    ap.add_argument("--lon1", type=float, default=21.0)
    ap.add_argument("--lat-top", type=float, default=54.0)
    ap.add_argument("--year", type=int, default=1925)
    ap.add_argument("--cache-dir", default=".cache/basemaps")
    a = ap.parse_args()
    project_map(a.out_json, a.lon0, a.lon1, a.lat_top, a.year, a.cache_dir)
