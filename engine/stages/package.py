"""Stage 9: YouTube SEO packaging, chapters, AI disclosure checklist, and code-rendered 1280x720 thumbnail."""
import json
from pathlib import Path
import re
import subprocess
import textwrap

from PIL import Image, ImageDraw, ImageFont

from stages.common import (
    SCHEMAS_DIR,
    StageContext,
    StageResult,
    artifact_exists,
    fill_prompt,
    load_json_artifact,
    load_prompt,
    parse_llm_json,
    resolve_style_dna,
    save_file_artifact,
    save_json_artifact,
    ts_log,
)

AI_DISCLOSURE_LINE = (
    "Disclosure: Narration audio includes synthetic voice generation; archival illustrations and charts were animated programmatically."
)


def _fmt_ts(sec: float) -> str:
    total = max(0, int(round(sec)))
    m, s = divmod(total, 60)
    h, m = divmod(m, 60)
    if h > 0:
        return f"{h}:{m:02d}:{s:02d}"
    return f"{m:02d}:{s:02d}"


def build_chapters(scenes_data: dict, script_timed: dict) -> list[dict]:
    """Compute exact YouTube chapter timestamps (first at 00:00, >= 10s apart, >= 3 chapters)."""
    scenes = list(scenes_data.get("scenes") or [])
    if not scenes:
        return [{"t": "00:00", "label": "Introduction", "start_s": 0.0, "scene_id": "s001"}]

    chapters: list[dict] = []
    seen_ch = set()
    for sc in scenes:
        ch = int(sc.get("chapter") or 0)
        start_s = float(sc.get("start_s") or 0.0)
        if ch in seen_ch:
            continue
        if chapters and start_s - chapters[-1]["start_s"] < 10.0:
            continue
        seen_ch.add(ch)
        props = sc.get("props") or {}
        raw_lbl = str(props.get("text") or props.get("title") or props.get("label") or f"Chapter {ch + 1}").strip()
        label = re.sub(r"\s+", " ", raw_lbl)[:56].strip(" .:-") or f"Chapter {ch + 1}"
        chapters.append({
            "t": "00:00" if not chapters else _fmt_ts(start_s),
            "label": label,
            "start_s": 0.0 if not chapters else start_s,
            "scene_id": sc["id"],
        })

    total_s = float(scenes[-1]["end_s"])
    if len(chapters) < 3 and total_s >= 30.0:
        for frac, fallback_lbl in ((0.33, "Key Mechanism"), (0.66, "Global Consequences")):
            if len(chapters) >= 3:
                break
            ts = round(total_s * frac, 1)
            if all(abs(ts - c["start_s"]) >= 10.0 for c in chapters):
                hit = next((s for s in scenes if float(s["end_s"]) >= ts), scenes[-1])
                chapters.append({"t": _fmt_ts(ts), "label": fallback_lbl, "start_s": ts, "scene_id": hit["id"]})
        chapters.sort(key=lambda c: c["start_s"])
        if chapters:
            chapters[0]["t"] = "00:00"

    return [{"t": c["t"], "label": c["label"]} for c in chapters]


def _validate_package(raw, valid_scene_ids: set[str], fallback_chapters: list[dict]) -> dict:
    data = parse_llm_json(raw)
    if not isinstance(data, dict):
        raise ValueError("package_not_dict")

    titles = [str(t).strip() for t in (data.get("titles") or []) if str(t).strip()]
    if len(titles) < 3:
        raise ValueError(f"need_at_least_3_titles:{len(titles)}")
    normalized_titles: list[str] = []
    for t in titles[:5]:
        if t.isupper() and len(t) > 6:
            t = t.title()
        normalized_titles.append(t[:62].rstrip())
    while len(normalized_titles) < 5:
        normalized_titles.append(normalized_titles[0])

    best_idx = int(data.get("best_title") or 0)
    if not (0 <= best_idx < len(normalized_titles)):
        best_idx = 0

    desc = str(data.get("description") or "").strip()
    if not desc:
        raise ValueError("empty_description")

    chapters = data.get("chapters") or fallback_chapters
    if not isinstance(chapters, list) or not chapters:
        chapters = fallback_chapters
    chapters = [{"t": str(c.get("t") or "00:00"), "label": str(c.get("label") or "Chapter")[:64]} for c in chapters]
    chapters[0]["t"] = "00:00"

    thumb = data.get("thumbnail") or {}
    if not isinstance(thumb, dict):
        thumb = {}
    t_text = " ".join(str(thumb.get("text") or "HIDDEN STANDARD").split()[:4])
    scene_id = str(thumb.get("scene_id") or "")
    if scene_id not in valid_scene_ids and valid_scene_ids:
        scene_id = sorted(valid_scene_ids)[0]
    layout = str(thumb.get("layout") or "text-left")
    if layout not in ("text-left", "text-right", "center"):
        layout = "text-left"

    return {
        "titles": normalized_titles,
        "best_title": best_idx,
        "description": desc[:4500],
        "chapters": chapters,
        "tags": [str(x).strip() for x in (data.get("tags") or [])[:12] if str(x).strip()],
        "hashtags": [str(x).strip() for x in (data.get("hashtags") or [])[:3] if str(x).strip()],
        "pinned_comment": str(data.get("pinned_comment") or "").strip(),
        "thumbnail": {
            "text": t_text,
            "scene_id": scene_id,
            "layout": layout,
            "emphasis_word": str(thumb.get("emphasis_word") or (t_text.split()[-1] if t_text else "")).strip(),
        },
        "disclosure_checklist": list(data.get("disclosure_checklist") or [
            "Synthetic narration used: yes",
            "Realistic-looking altered footage: no",
            "Sources in description: yes",
        ]),
        "language_subtitles": str(data.get("language_subtitles") or "same as narration"),
    }


def _hex_to_rgb(hx: str, default=(18, 22, 32)) -> tuple[int, int, int]:
    s = str(hx or "").strip().lstrip("#")
    if len(s) == 6:
        try:
            return int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)
        except ValueError:
            pass
    return default


def _load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        SCHEMAS_DIR.parent / "remotion" / "public" / "fonts" / "PlayfairDisplay-Bold.ttf",
        SCHEMAS_DIR.parent / "remotion" / "public" / "fonts" / "Inter-Bold.ttf",
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
        Path("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"),
        Path("C:/Windows/Fonts/arialbd.ttf"),
        Path("C:/Windows/Fonts/segoeuib.ttf"),
    ]
    for fp in candidates:
        if fp.is_file():
            try:
                return ImageFont.truetype(str(fp), size=size)
            except Exception:
                continue
    return ImageFont.load_default()


def render_thumbnail_png(
    final_mp4: Path | None,
    scenes_data: dict,
    thumb_spec: dict,
    style_dna: dict,
    out_png: Path,
) -> Path:
    """Render deterministic 1280x720 thumbnail from chosen scene midpoint + Style DNA typography."""
    w, h = 1280, 720
    scenes = scenes_data.get("scenes") or []
    target_sc = next((s for s in scenes if s["id"] == thumb_spec.get("scene_id")), scenes[0] if scenes else None)
    mid_t = 1.0
    if target_sc:
        mid_t = max(0.1, (float(target_sc["start_s"]) + float(target_sc["end_s"])) / 2.0)

    pal = style_dna.get("palette") or {}
    bg_rgb = _hex_to_rgb(pal.get("bg"), (14, 18, 26))
    acc_rgb = _hex_to_rgb(pal.get("accent1"), (245, 158, 11))

    base: Image.Image | None = None
    if final_mp4 and final_mp4.is_file():
        raw_frame = out_png.parent / "_thumb_raw.png"
        proc = subprocess.run(
            ["ffmpeg", "-nostdin", "-y", "-ss", f"{mid_t:.2f}", "-i", str(final_mp4), "-frames:v", "1", str(raw_frame)],
            capture_output=True,
            text=True,
            timeout=45,
        )
        if proc.returncode == 0 and raw_frame.is_file():
            base = Image.open(raw_frame).convert("RGBA").resize((w, h), Image.Resampling.LANCZOS)

    if base is None:
        base = Image.new("RGBA", (w, h), (*bg_rgb, 255))

    # Directional high-contrast gradient scrim
    scrim = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(scrim)
    layout = str(thumb_spec.get("layout") or "text-left")
    for x in range(w):
        frac = x / float(w - 1)
        if layout == "text-right":
            alpha = int(40 + 185 * (frac ** 1.15))
        elif layout == "center":
            alpha = int(175 - 50 * abs(frac - 0.5))
        else:
            alpha = int(225 - 185 * (frac ** 1.15))
        sdraw.line([(x, 0), (x, h)], fill=(10, 12, 18, max(35, min(230, alpha))))
    comp = Image.alpha_composite(base, scrim).convert("RGB")

    draw = ImageDraw.Draw(comp)
    font = _load_font(86)
    lines = textwrap.wrap(str(thumb_spec.get("text") or "HIDDEN STANDARD").upper(), width=14)[:3]
    emph = str(thumb_spec.get("emphasis_word") or "").strip().lower()

    # Accent vertical bar + centered vertical stack
    block_h = len(lines) * 104
    y = max(90, (h - block_h) // 2)
    margin_x = 76
    if layout == "text-left":
        draw.rectangle([margin_x - 24, y, margin_x - 12, y + block_h - 14], fill=acc_rgb)
    elif layout == "text-right":
        draw.rectangle([w - margin_x + 12, y, w - margin_x + 24, y + block_h - 14], fill=acc_rgb)

    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        tw = bbox[2] - bbox[0]
        if layout == "text-right":
            x = w - margin_x - tw
        elif layout == "center":
            x = (w - tw) // 2
        else:
            x = margin_x
        is_emph = bool(emph and emph in line.lower())
        fill_col = acc_rgb if is_emph else (255, 255, 255)
        draw.text((x + 3, y + 4), line, font=font, fill=(0, 0, 0))
        draw.text((x, y), line, font=font, fill=fill_col)
        y += 104

    out_png.parent.mkdir(parents=True, exist_ok=True)
    comp.save(out_png, format="PNG")
    return out_png


def run(job: dict, ctx: StageContext) -> StageResult:
    timed = load_json_artifact(ctx, "script_timed.json")
    scenes_data = load_json_artifact(ctx, "scenes.json")
    ledger = load_json_artifact(ctx, "ledger.json")
    try:
        sources_doc = load_json_artifact(ctx, "sources.json")
    except Exception:
        sources_doc = {"sources": []}

    chapters_auto = build_chapters(scenes_data, timed)
    source_urls = [
        {"id": s.get("id"), "title": s.get("title", ""), "url": s.get("url", "")}
        for s in (sources_doc.get("sources") or [])
        if s.get("url")
    ]
    compact_script = [
        {"id": s["id"], "chapter": s.get("chapter"), "text": s.get("display_text") or s.get("text")}
        for s in (timed.get("sentences") or [])
    ]

    concept = ctx.channel.get("concept_json")
    if isinstance(concept, str):
        concept = json.loads(concept)
    lang = str(timed.get("language") or ctx.channel.get("language") or "en")

    prompt = fill_prompt(
        load_prompt("package"),
        script=compact_script[:180],
        chapters=chapters_auto,
        sources=source_urls or ledger.get("claims", [])[:10],
        concept_json=concept or {},
        language=lang,
    )
    valid_scene_ids = {sc["id"] for sc in (scenes_data.get("scenes") or [])}
    holder: dict = {}

    def _val(raw) -> bool:
        holder["meta"] = _validate_package(raw, valid_scene_ids, chapters_auto)
        return True

    res = ctx.router.run("seo_packaging", prompt, validate=_val)
    meta_doc = holder["meta"]

    # Guarantee description contains chapters, verified source URLs, and AI disclosure
    desc = meta_doc["description"]
    if "00:00" not in desc:
        desc += "\n\nChapters:\n" + "\n".join(f"{c['t']} {c['label']}" for c in meta_doc["chapters"])
    if source_urls and "Sources:" not in desc:
        desc += "\n\nSources:\n" + "\n".join(f"- {s['url']}" for s in source_urls[:12])
    if "synthetic" not in desc.lower() and "disclosure" not in desc.lower():
        desc += f"\n\n{AI_DISCLOSURE_LINE}"
    meta_doc["description"] = desc[:4500]
    meta_doc["packaging_model"] = res["model"]

    chapters_txt_path = ctx.work_dir / "chapters.txt"
    chapters_txt_path.write_text(
        "\n".join(f"{c['t']} {c['label']}" for c in meta_doc["chapters"]) + "\n",
        encoding="utf-8",
    )

    final_mp4 = ctx.work_dir / "final.mp4"
    if not final_mp4.is_file() and artifact_exists(ctx, "final.mp4"):
        ctx.storage.download(ctx.job_tag, "final.mp4", final_mp4)

    style_dna = resolve_style_dna(ctx.db, ctx.channel, ctx.style_dna)
    thumb_png = ctx.work_dir / "thumb.png"
    render_thumbnail_png(final_mp4 if final_mp4.is_file() else None, scenes_data, meta_doc["thumbnail"], style_dna, thumb_png)

    save_file_artifact(ctx, job["id"], "chapters_txt", "chapters.txt", chapters_txt_path)
    save_json_artifact(ctx, job["id"], "metadata_json", "metadata.json", meta_doc)
    thumb_key = save_file_artifact(ctx, job["id"], "thumb_png", "thumb.png", thumb_png)
    ts_log(f"package: saved metadata.json, chapters.txt, thumb.png (title={meta_doc['titles'][meta_doc['best_title']]})")

    return StageResult(
        next_state="ready",
        keys={
            "metadata_json": json.dumps(meta_doc, ensure_ascii=False),
            "thumb_key": thumb_key,
        },
        meta={
            "best_title": meta_doc["titles"][meta_doc["best_title"]],
            "chapters": len(meta_doc["chapters"]),
            "model": res["model"],
        },
    )
