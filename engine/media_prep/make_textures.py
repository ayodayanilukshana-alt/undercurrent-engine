"""Procedural high-res desk/stage, paper, map-plate textures and 4 film-grain tiles."""
import argparse
from pathlib import Path
import numpy as np
from PIL import Image

LOOK_TEXTURE_PRESETS = {
    "vintage_dossier": {
        "desk_dark": (14, 11, 9),
        "desk_light": (52, 42, 33),
        "paper_dark": (196, 182, 152),
        "paper_light": (236, 226, 204),
        "map_dark": (120, 104, 78),
        "map_light": (176, 158, 120),
    },
    "noir_3d_archive": {
        "desk_dark": (6, 8, 12),
        "desk_light": (26, 31, 42),
        "paper_dark": (208, 204, 196),
        "paper_light": (244, 241, 234),
        "map_dark": (48, 52, 62),
        "map_light": (92, 98, 112),
    },
    "tactical_atlas": {
        "desk_dark": (7, 14, 26),
        "desk_light": (19, 36, 60),
        "paper_dark": (18, 30, 48),
        "paper_light": (30, 48, 74),
        "map_dark": (14, 28, 48),
        "map_light": (28, 56, 88),
    },
    "editorial_cinema": {
        "desk_dark": (210, 200, 182),
        "desk_light": (242, 235, 220),
        "paper_dark": (232, 224, 208),
        "paper_light": (252, 249, 242),
        "map_dark": (188, 174, 146),
        "map_light": (228, 218, 196),
    },
}


def _fbm(rng: np.random.Generator, w: int, h: int, octaves: int = 5, base: int = 4) -> np.ndarray:
    out = np.zeros((h, w), np.float32)
    amp = 1.0
    tot = 0.0
    for o in range(octaves):
        n = base * (2 ** o)
        g = rng.random((n + 1, int(n * w / h) + 2)).astype(np.float32)
        resized = Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.Resampling.BICUBIC)
        out += amp * (np.asarray(resized, np.float32) / 255.0)
        tot += amp
        amp *= 0.55
    out /= max(1e-6, tot)
    span = max(1e-6, float(out.max() - out.min()))
    return (out - out.min()) / span


def _tint(val: np.ndarray, dark: tuple[int, int, int], light: tuple[int, int, int]) -> np.ndarray:
    v = val[..., None]
    arr = np.array(dark, dtype=np.float32) * (1.0 - v) + np.array(light, dtype=np.float32) * v
    return arr.clip(0, 255).astype(np.uint8)


def generate_textures(out_dir: str | Path, *, seed: int = 3, look: str = "vintage_dossier") -> dict[str, str]:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    preset = LOOK_TEXTURE_PRESETS.get(look, LOOK_TEXTURE_PRESETS["vintage_dossier"])

    desk_path = out / "desk.jpg"
    paper_path = out / "paper.jpg"
    map_path = out / "mapplate.jpg"

    Image.fromarray(_tint(_fbm(rng, 1920, 1080) ** 1.3, preset["desk_dark"], preset["desk_light"])).save(desk_path, quality=90)
    Image.fromarray(_tint(_fbm(rng, 1024, 1024, base=6), preset["paper_dark"], preset["paper_light"])).save(paper_path, quality=90)
    Image.fromarray(_tint(_fbm(rng, 2560, 1440, base=3), preset["map_dark"], preset["map_light"])).save(map_path, quality=88)

    grains: list[str] = []
    for i in range(4):
        gp = out / f"grain{i}.png"
        noise = rng.normal(128, 34, (360, 640)).clip(0, 255).astype(np.uint8)
        Image.fromarray(noise).resize((1920, 1080), Image.Resampling.NEAREST).save(gp)
        grains.append(gp.name)

    return {
        "desk": desk_path.name,
        "paper": paper_path.name,
        "mapplate": map_path.name,
        "grain_prefix": "grain",
        "grains": grains,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Generate procedural desk, paper, mapplate, and film grain textures.")
    ap.add_argument("out_dir")
    ap.add_argument("--seed", type=int, default=3)
    ap.add_argument("--look", default="vintage_dossier")
    ns = ap.parse_args(argv)
    res = generate_textures(ns.out_dir, seed=ns.seed, look=ns.look)
    print(f"textures ok ({ns.look}) -> {ns.out_dir}: {res['desk']}, {res['paper']}, {res['mapplate']}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
