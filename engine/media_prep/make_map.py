"""Build offline projected regional/world basemap JSON {w,h,proj,shapes} for Remotion AnimatedMap."""
import argparse
import json
import math
from pathlib import Path
import re


def _load_offline_features_from_ts() -> list[dict]:
    ts_path = Path(__file__).resolve().parent.parent.parent / "remotion" / "src" / "data" / "worldGeo.ts"
    if not ts_path.is_file():
        return []
    raw = ts_path.read_text(encoding="utf-8")
    m = re.search(r"export const WORLD_FEATURES[^=]*=\s*(\[[\s\S]*?\]);", raw)
    if not m:
        return []
    txt = re.sub(r'([{\s,])([A-Za-z_][A-Za-z0-9_]*)\s*:', r'\1"\2":', m.group(1))
    txt = re.sub(r",\s*([}\]])", r"\1", txt)
    try:
        items = json.loads(txt)
    except Exception:
        return []
    feats = []
    for item in items:
        feats.append({
            "type": "Feature",
            "properties": {"NAME": item.get("name") or item.get("id") or "region"},
            "geometry": {"type": "MultiPolygon", "coordinates": [[poly] for poly in (item.get("polygons") or [])]},
        })
    return feats


def _iter_rings(geom: dict | None) -> list:
    if not geom:
        return []
    if geom.get("type") == "Polygon":
        return geom.get("coordinates") or []
    if geom.get("type") == "MultiPolygon":
        return [ring for poly in (geom.get("coordinates") or []) for ring in poly]
    return []


def build_map_plate(
    out_json: str | Path,
    *,
    lon0: float = -12.0,
    lon1: float = 34.0,
    lat_top: float = 60.0,
    lat_c: float | None = None,
    w: int = 2400,
    geojson_path: str | Path | None = None,
) -> dict:
    h = round(w * 9 / 16)
    center_lat = lat_c if lat_c is not None else lat_top - (lon1 - lon0) * 0.28
    c = math.cos(math.radians(center_lat))
    k = w / max(1e-6, (lon1 - lon0) * c)
    lat_bot = lat_top - h / k

    def proj(lon: float, lat: float) -> tuple[float, float]:
        return round((lon - lon0) * c * k, 1), round((lat_top - lat) * k, 1)

    features: list[dict] = []
    if geojson_path and Path(geojson_path).is_file():
        features = json.loads(Path(geojson_path).read_text(encoding="utf-8")).get("features") or []
    else:
        features = _load_offline_features_from_ts()

    shapes: dict[str, list[str]] = {}
    for feat in features:
        props = feat.get("properties") or {}
        name = str(props.get("NAME") or props.get("name") or "area")
        for ring in _iter_rings(feat.get("geometry")):
            if len(ring) < 3:
                continue
            xs = [p[0] for p in ring]
            ys = [p[1] for p in ring]
            if max(xs) < lon0 - 10 or min(xs) > lon1 + 10 or max(ys) < lat_bot - 10 or min(ys) > lat_top + 10:
                continue
            d = "M" + "L".join(f"{px},{py}" for px, py in (proj(float(p[0]), float(p[1])) for p in ring)) + "Z"
            shapes.setdefault(name, []).append(d)

    out_doc = {
        "w": w,
        "h": h,
        "proj": {"lon0": lon0, "latTop": lat_top, "c": c, "k": k},
        "shapes": {name: " ".join(paths) for name, paths in shapes.items()},
    }
    out = Path(out_json)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(out_doc, ensure_ascii=False), encoding="utf-8")

    # Also render a sibling raster PNG plate so any <Img src=...> reference has a real image
    try:
        from PIL import Image, ImageDraw
        png_path = out.with_suffix(".png")
        im = Image.new("RGB", (w, h), (38, 42, 48))
        draw = ImageDraw.Draw(im)
        for gx in range(0, w, max(80, w // 16)):
            draw.line([(gx, 0), (gx, h)], fill=(52, 58, 66), width=2)
        for gy in range(0, h, max(80, h // 9)):
            draw.line([(0, gy), (w, gy)], fill=(52, 58, 66), width=2)
        for paths in shapes.values():
            for d in paths:
                pts = [tuple(map(float, pair.split(","))) for pair in d.lstrip("M").rstrip("Z").split("L") if "," in pair]
                if len(pts) >= 3:
                    draw.polygon(pts, fill=(138, 124, 96), outline=(205, 188, 152))
        im.save(png_path, format="PNG")
    except Exception:
        pass

    return out_doc


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Build projected SVG map JSON for AnimatedMap.")
    ap.add_argument("out_json")
    ap.add_argument("--geojson", default=None)
    ap.add_argument("--lon0", type=float, default=-12.0)
    ap.add_argument("--lon1", type=float, default=34.0)
    ap.add_argument("--lat-top", type=float, default=60.0)
    ap.add_argument("--w", type=int, default=2400)
    ns = ap.parse_args(argv)
    doc = build_map_plate(ns.out_json, lon0=ns.lon0, lon1=ns.lon1, lat_top=ns.lat_top, w=ns.w, geojson_path=ns.geojson)
    print(f"map {doc['w']}x{doc['h']} ({len(doc['shapes'])} areas) -> {ns.out_json}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
