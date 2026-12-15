// UNDERCURRENT V9 — 10 Fast-Cut Whiteboard & Motion Graphics Spatial Layouts
// Supports AI-authored custom SVG paths (`custom_paths`) traced live by MarkerHand,
// real photo-to-ink-sketch + vivid color reveals, kinetic motion graphics & non-overlapping typography.

import React from "react";
import { Img, interpolate, spring, staticFile } from "remotion";
import { V9Beat, V9Palette } from "./types";
import {
  Pt,
  TimedStroke,
  roughArrow,
  roughEllipse,
  roughLine,
  roughRect,
  scheduleStrokes,
  svgPathToPoints,
  transformStrokes,
} from "./vector_engine";
import { getSketchIcon } from "./icons";

export const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

/** Coerce ANY malformed LLM JSON value (number, array, object, null) into a clean string — prevents `text.split is not a function` forever! */
export function safeStr(val: unknown, fallback = ""): string {
  if (typeof val === "string") return val;
  if (typeof val === "number" || typeof val === "boolean") return String(val);
  if (Array.isArray(val)) return val.map((v) => safeStr(v)).filter(Boolean).join(" ");
  if (val && typeof val === "object") {
    const o = val as Record<string, unknown>;
    for (const k of ["text", "label", "title", "value", "name"]) {
      if (o[k] !== undefined && o[k] !== null) return safeStr(o[k], fallback);
    }
  }
  return fallback;
}

export function safeStrList(val: unknown): string[] {
  if (Array.isArray(val)) return val.map((v) => safeStr(v).trim()).filter(Boolean);
  const s = safeStr(val).trim();
  return s ? [s] : [];
}

export const hasSinhala = (t?: unknown) => {
  const s = safeStr(t);
  return !!s && /[\u0D80-\u0DFF]/.test(s);
};

export const handFont = (txt: unknown, bold = false, lang = "en"): string => {
  if (hasSinhala(txt) || lang === "si") return "'V9Sinhala', sans-serif";
  return bold ? "'V9Brush', 'V9Hand', cursive" : "'V9Hand', 'Comic Sans MS', cursive";
};

export const impactFont = (txt: unknown, lang = "en"): string => {
  if (hasSinhala(txt) || lang === "si") return "'V9Sinhala', sans-serif";
  return "'V9Impact', 'Oswald', Impact, sans-serif";
};

const resolveColor = (c: string | undefined, pal: V9Palette): string => {
  if (c === "accent") return pal.accent;
  if (c === "accent2") return pal.accent2;
  if (c === "gold") return pal.gold;
  return pal.ink;
};

function aiPathsToRaw(
  beat: V9Beat,
  cx: number,
  cy: number,
  boxSize: number,
  pal: V9Palette
): { points: Pt[]; color: string; width: number; fill?: string }[] {
  if (!Array.isArray(beat.custom_paths) || beat.custom_paths.length === 0) return [];
  const ox = cx - boxSize / 2;
  const oy = cy - boxSize / 2;
  const sc = boxSize / 400;
  const out: { points: Pt[]; color: string; width: number; fill?: string }[] = [];
  for (const cp of beat.custom_paths.slice(0, 16)) {
    if (!cp || typeof cp.d !== "string") continue;
    const pts = svgPathToPoints(cp.d, ox, oy, sc);
    if (pts.length >= 2) {
      out.push({
        points: pts,
        color: resolveColor(cp.color, pal),
        width: Math.max(4, Math.min(10, Number(cp.width || 6))),
        fill: cp.fill,
      });
    }
  }
  return out;
}

function iconToRaw(
  iconName: string | undefined,
  cx: number,
  cy: number,
  size: number,
  pal: V9Palette,
  width = 5.8
): { points: Pt[]; color: string; width: number }[] {
  const ic = getSketchIcon(iconName);
  const tr = transformStrokes(ic.strokes, cx, cy, size);
  const acc = new Set(ic.accentIdx || []);
  return tr.map((pts, i) => ({
    points: pts,
    color: acc.has(i) ? pal.accent : pal.ink,
    width,
  }));
}

/** Build all live-traced strokes for ONE fast-cut beat */
export function buildV9BeatStrokes(beat: V9Beat, pal: V9Palette, seed: number): TimedStroke[] {
  const { x, y, start_s, end_s, layout } = beat;
  const raw: { points: Pt[]; color: string; width: number; fill?: string }[] = [];
  const t0 = start_s + 0.06;
  const t1 = Math.max(t0 + 0.45, end_s - 0.16);

  if (layout === "mural_zoom_finale") {
    raw.push({ points: roughLine(x - 440, y + 65, x + 440, y + 60, seed + 1, 4.5), color: pal.accent, width: 9 });
    raw.push({ points: roughEllipse(x, y, 540, 155, seed + 2, 0.04), color: pal.accent, width: 7.5 });
    return scheduleStrokes(raw, t0, Math.min(t1, t0 + 1.4));
  }

  if (layout === "custom_doodle_stage") {
    const custom = aiPathsToRaw(beat, x, y + 35, 420, pal);
    if (custom.length >= 2) {
      raw.push(...custom);
    } else {
      raw.push(...iconToRaw(beat.fallback_icon || "lightbulb", x, y + 35, 370, pal, 6.2));
    }
    const a1 = roughArrow([x - 225, y - 20], [x - 350, y - 105], [x - 455, y - 70], seed + 11, 20);
    const a2 = roughArrow([x + 225, y - 20], [x + 350, y - 105], [x + 455, y - 70], seed + 21, 20);
    raw.push({ points: a1[0], color: pal.accent, width: 5 }, { points: a1[1], color: pal.accent, width: 5 });
    raw.push({ points: a2[0], color: pal.accent2, width: 5 }, { points: a2[1], color: pal.accent2, width: 5 });
  } else if (layout === "sketch_to_color_hero") {
    const bx = x - 480;
    const by = y - 235;
    const bw = 960;
    const bh = 520;
    const sweep: Pt[] = [];
    for (let k = 0; k < 8; k++) {
      const u = k / 7;
      sweep.push(k % 2 === 0 ? [bx + u * bw * 0.88, by + 30 + u * bh * 0.2] : [bx + 30 + u * bw * 0.9, by + bh - 35 - (1 - u) * bh * 0.2]);
    }
    raw.push({ points: sweep, color: "rgba(0,0,0,0)", width: 1 });
    roughRect(bx - 10, by - 10, bw + 20, bh + 20, seed + 31, 4.0).forEach((pts) =>
      raw.push({ points: pts, color: pal.ink, width: 5.5 })
    );
  } else if (layout === "kinetic_stat_burst") {
    const ax0 = x - 520;
    const ay0 = y + 245;
    const axW = 900;
    const axH = 420;
    raw.push({ points: roughLine(ax0, ay0 - axH, ax0, ay0 + 12, seed + 1, 3.0), color: pal.ink, width: 6 });
    raw.push({ points: roughLine(ax0 - 12, ay0, ax0 + axW, ay0, seed + 2, 3.0), color: pal.ink, width: 6 });
    const bars = (beat.bars && beat.bars.length >= 2 ? beat.bars : [
      { label: "BEFORE", value: 22, display: "22" },
      { label: "AFTER", value: 94, display: "94", highlight: true },
    ]).slice(0, 4);
    const maxV = Math.max(1, ...bars.map((b) => Number(b.value) || 1));
    const slotW = (axW - 60) / bars.length;
    let px = ax0 + axW - 140;
    let py = ay0 - axH + 60;
    bars.forEach((b, i) => {
      const h = Math.max(44, (Number(b.value) / maxV) * (axH - 65));
      const bx = ax0 + 50 + i * slotW;
      const bw = Math.min(135, slotW * 0.56);
      const col = b.highlight ? pal.accent : pal.accent2;
      roughRect(bx, ay0 - h, bw, h, seed + 12 + i * 7, 3.0).forEach((pts) => raw.push({ points: pts, color: col, width: 5.5 }));
      if (b.highlight || i === bars.length - 1) {
        px = bx + bw / 2;
        py = ay0 - h - 18;
      }
    });
    raw.push({ points: roughEllipse(px, py, 102, 54, seed + 88, 0.045), color: pal.accent, width: 6 });
  } else if (layout === "split_contrast_board") {
    raw.push({ points: roughLine(x, y - 235, x, y + 310, seed + 1, 5.0), color: pal.ink, width: 5.5 });
    raw.push(...iconToRaw(beat.left_box?.icon || beat.fallback_icon || "lock", x - 430, y - 75, 220, pal, 5.4));
    raw.push(...iconToRaw(beat.right_box?.icon || beat.fallback_icon2 || "rocket", x + 430, y - 75, 220, pal, 5.4));
    raw.push({ points: roughEllipse(x, y + 25, 52, 52, seed + 9, 0.05), color: pal.accent, width: 6 });
  } else if (layout === "comic_action_panels") {
    const panels = (beat.panels && beat.panels.length >= 2 ? beat.panels : [
      { title: "1. TRIGGER", icon: beat.fallback_icon || "lightning" },
      { title: "2. SHIFT", icon: beat.fallback_icon2 || "gears" },
      { title: "3. IMPACT", icon: beat.fallback_icon3 || "trophy" },
    ]).slice(0, 3);
    const xs = [x - 535, x, x + 535];
    panels.forEach((pn, i) => {
      const cx = xs[i];
      roughRect(cx - 215, y - 180, 430, 385, seed + i * 17, 3.4).forEach((pts) => raw.push({ points: pts, color: pal.ink, width: 4.8 }));
      raw.push(...iconToRaw(pn.icon, cx, y - 15, 210, pal, 5.4));
      if (i < panels.length - 1) {
        const ar = roughArrow([cx + 225, y + 10], [cx + 265, y - 18], [cx + 305, y + 10], seed + i * 29, 18);
        raw.push({ points: ar[0], color: pal.accent, width: 5.5 }, { points: ar[1], color: pal.accent, width: 5.5 });
      }
    });
  } else if (layout === "flow_chain_arrows") {
    const panels = (beat.panels && beat.panels.length >= 2 ? beat.panels : [
      { title: "STEP A", icon: beat.fallback_icon || "brain" },
      { title: "STEP B", icon: beat.fallback_icon2 || "gears" },
      { title: "STEP C", icon: beat.fallback_icon3 || "rocket" },
    ]).slice(0, 3);
    const xs = [x - 540, x, x + 540];
    panels.forEach((pn, i) => {
      const cx = xs[i];
      raw.push({ points: roughEllipse(cx, y - 10, 142, 142, seed + i * 13, 0.045), color: i === panels.length - 1 ? pal.accent : pal.accent2, width: 5.5 });
      raw.push(...iconToRaw(pn.icon, cx, y - 10, 175, pal, 5.2));
      if (i < panels.length - 1) {
        const ar = roughArrow([cx + 160, y - 10], [cx + 270, y - 75], [cx + 380, y - 10], seed + i * 23, 22);
        raw.push({ points: ar[0], color: pal.accent, width: 6 }, { points: ar[1], color: pal.accent, width: 6 });
      }
    });
  } else if (layout === "radial_mind_explosion") {
    raw.push({ points: roughEllipse(x, y + 20, 175, 112, seed + 1, 0.045), color: pal.accent, width: 6.5 });
    const spokes = (beat.spokes && beat.spokes.length >= 3 ? beat.spokes : [
      { label: "NODE 1", icon: "brain" },
      { label: "NODE 2", icon: "money" },
      { label: "NODE 3", icon: "globe" },
      { label: "NODE 4", icon: "target" },
    ]).slice(0, 4);
    const offs: [number, number][] = [[-500, -165], [500, -165], [-500, 210], [500, 210]];
    spokes.forEach((sp, i) => {
      const [ox, oy] = offs[i];
      const sx = x + Math.sign(ox) * 185;
      const sy = y + 20 + Math.sign(oy) * 45;
      const ex = x + ox - Math.sign(ox) * 125;
      const ey = y + oy;
      const ar = roughArrow([sx, sy], [(sx + ex) / 2, (sy + ey) / 2 - 32], [ex, ey], seed + i * 19, 18);
      raw.push({ points: ar[0], color: pal.ink, width: 4.8 }, { points: ar[1], color: pal.ink, width: 4.8 });
      raw.push(...iconToRaw(sp.icon, x + ox, y + oy - 24, 150, pal, 4.8));
    });
  } else if (layout === "iceberg_depth_reveal") {
    // Dramatic Iceberg Surface vs Deep Hidden Reality diagram!
    raw.push({ points: roughLine(x - 620, y - 40, x + 620, y - 40, seed + 1, 4.0), color: pal.accent2, width: 6 });
    const custom = aiPathsToRaw(beat, x - 180, y + 40, 420, pal);
    if (custom.length >= 2) {
      raw.push(...custom);
    } else {
      raw.push(...iconToRaw("iceberg", x - 180, y + 45, 440, pal, 6.2));
    }
    const ar = roughArrow([x + 65, y + 120], [x + 175, y + 85], [x + 285, y + 115], seed + 14, 22);
    raw.push({ points: ar[0], color: pal.accent, width: 6 }, { points: ar[1], color: pal.accent, width: 6 });
  } else {
    // bold_motion_statement
    raw.push(...iconToRaw(beat.fallback_icon || "lightning", x, y - 225, 175, pal, 5.6));
    raw.push({ points: roughLine(x - 520, y + 125, x + 520, y + 118, seed + 1, 4.2), color: pal.accent, width: 8 });
    raw.push({ points: roughLine(x - 420, y + 148, x + 410, y + 142, seed + 2, 3.8), color: pal.accent2, width: 5.5 });
  }

  return scheduleStrokes(raw, t0, t1);
}

const HandwrittenLine: React.FC<{
  text: unknown;
  tStart: number;
  dur: number;
  s: number;
  pal: V9Palette;
  language: string;
  highlightWords?: unknown;
  fontSize?: number;
  bold?: boolean;
  align?: "left" | "center" | "right";
  color?: string;
}> = ({
  text: rawText,
  tStart,
  dur,
  s,
  pal,
  language,
  highlightWords = [],
  fontSize = 46,
  bold = false,
  align = "center",
  color,
}) => {
  const text = safeStr(rawText).trim();
  if (!text || s < tStart) return null;
  const words = text.split(/\s+/).filter(Boolean);
  if (words.length === 0) return null;
  const hlList = safeStrList(highlightWords);
  const hlSet = new Set(hlList.map((w) => w.toLowerCase().replace(/[^a-z0-9\u0D80-\u0DFF]/g, "")));
  const p = interpolate(s, [tStart, tStart + Math.max(0.28, dur)], [0, words.length], clamp);

  return (
    <div
      style={{
        fontFamily: handFont(text, bold, language),
        fontSize,
        lineHeight: 1.2,
        color: color || pal.ink,
        textAlign: align,
        fontWeight: bold ? 700 : 400,
        display: "flex",
        flexWrap: "wrap",
        justifyContent: align === "center" ? "center" : align === "right" ? "flex-end" : "flex-start",
        gap: "4px 14px",
      }}
    >
      {words.map((w, i) => {
        const wp = interpolate(p, [i, i + 0.55], [0, 1], clamp);
        if (wp <= 0.02) return null;
        const clean = w.toLowerCase().replace(/[^a-z0-9\u0D80-\u0DFF]/g, "");
        const isHl = hlSet.has(clean);
        const hlP = isHl
          ? interpolate(
              s,
              [tStart + (i / Math.max(1, words.length)) * dur + 0.06, tStart + (i / Math.max(1, words.length)) * dur + 0.34],
              [0, 1],
              clamp
            )
          : 0;
        return (
          <span
            key={i}
            style={{
              opacity: wp,
              transform: `translateY(${((1 - wp) * 7).toFixed(1)}px)`,
              padding: isHl ? "0 8px" : "0",
              borderRadius: 4,
              backgroundImage: isHl
                ? `linear-gradient(90deg, ${pal.highlighter} ${(hlP * 100).toFixed(1)}%, transparent ${(hlP * 100).toFixed(1)}%)`
                : undefined,
            }}
          >
            {w}
          </span>
        );
      })}
    </div>
  );
};

export const V9BeatOverlay: React.FC<{
  beat: V9Beat;
  pal: V9Palette;
  s: number;
  fps: number;
  language: string;
}> = ({ beat, pal, s, fps, language }) => {
  if (s < beat.start_s) return null;
  const { x, y, start_s, end_s, layout } = beat;
  const dur = Math.max(1.0, end_s - start_s);
  const hl = beat.highlight_words || [];
  const localF = Math.max(0, Math.round((s - start_s) * fps));
  const pop = spring({ frame: localF, fps, config: { damping: 13, stiffness: 220, mass: 0.65 } });

  if (layout === "mural_zoom_finale") {
    return (
      <div style={{ position: "absolute", left: x - 540, top: y - 125, width: 1080, pointerEvents: "none" }}>
        <HandwrittenLine text={beat.headline} tStart={start_s + 0.15} dur={0.95} s={s} pal={pal} language={language} highlightWords={hl} fontSize={88} bold color={pal.accent} />
        {beat.subtext ? (
          <div style={{ marginTop: 14 }}>
            <HandwrittenLine text={beat.subtext} tStart={start_s + 0.7} dur={0.9} s={s} pal={pal} language={language} fontSize={44} color={pal.ink} />
          </div>
        ) : null}
      </div>
    );
  }

  if (layout === "custom_doodle_stage") {
    return (
      <div style={{ position: "absolute", left: x - 780, top: y - 410, width: 1560, height: 820, pointerEvents: "none" }}>
        <div style={{ position: "absolute", left: 140, right: 140, top: 18 }}>
          <HandwrittenLine text={beat.headline} tStart={start_s + 0.08} dur={0.85} s={s} pal={pal} language={language} highlightWords={hl} fontSize={74} bold />
        </div>
        {beat.left_box?.title ? (
          <div style={{ position: "absolute", left: 20, top: 250, width: 320 }}>
            <HandwrittenLine text={beat.left_box.title} tStart={start_s + dur * 0.32} dur={0.75} s={s} pal={pal} language={language} fontSize={36} bold color={pal.accent} align="right" />
          </div>
        ) : null}
        {beat.right_box?.title ? (
          <div style={{ position: "absolute", right: 20, top: 250, width: 320 }}>
            <HandwrittenLine text={beat.right_box.title} tStart={start_s + dur * 0.48} dur={0.75} s={s} pal={pal} language={language} fontSize={36} bold color={pal.accent2} align="left" />
          </div>
        ) : null}
        {beat.subtext ? (
          <div style={{ position: "absolute", left: 180, right: 180, bottom: 20 }}>
            <HandwrittenLine text={beat.subtext} tStart={start_s + dur * 0.42} dur={0.95} s={s} pal={pal} language={language} highlightWords={hl} fontSize={40} color={pal.inkSoft} />
          </div>
        ) : null}
      </div>
    );
  }

  if (layout === "sketch_to_color_hero") {
    const wipeP = interpolate(s, [start_s + 0.12, start_s + Math.max(0.9, dur * 0.52)], [0, 100], clamp);
    const colorP = beat.reveal_color && beat.asset?.colorSrc
      ? interpolate(s, [start_s + dur * 0.55, start_s + dur * 0.80], [0, 1], clamp)
      : 0;
    return (
      <div style={{ position: "absolute", left: x - 780, top: y - 410, width: 1560, height: 820, pointerEvents: "none" }}>
        <div style={{ position: "absolute", left: 100, right: 100, top: 14 }}>
          <HandwrittenLine text={beat.headline} tStart={start_s + 0.08} dur={0.85} s={s} pal={pal} language={language} highlightWords={hl} fontSize={68} bold />
        </div>
        {beat.asset?.sketchSrc ? (
          <div
            style={{
              position: "absolute",
              left: 300,
              top: 175,
              width: 960,
              height: 520,
              overflow: "hidden",
              clipPath: `inset(0 ${(100 - wipeP).toFixed(1)}% 0 0)`,
            }}
          >
            <Img src={staticFile(beat.asset.sketchSrc)} style={{ width: "100%", height: "100%", objectFit: "cover", mixBlendMode: "multiply" }} />
            {colorP > 0.02 && beat.asset.colorSrc ? (
              <Img src={staticFile(beat.asset.colorSrc)} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover", opacity: colorP }} />
            ) : null}
          </div>
        ) : null}
        {beat.subtext ? (
          <div style={{ position: "absolute", left: 160, right: 160, bottom: 16 }}>
            <HandwrittenLine text={beat.subtext} tStart={start_s + dur * 0.42} dur={0.95} s={s} pal={pal} language={language} highlightWords={hl} fontSize={38} />
          </div>
        ) : null}
      </div>
    );
  }

  if (layout === "kinetic_stat_burst") {
    const bars = (beat.bars && beat.bars.length >= 2 ? beat.bars : [
      { label: "BEFORE", value: 22, display: "22" },
      { label: "AFTER", value: 94, display: "94", highlight: true },
    ]).slice(0, 4);
    const slotW = 840 / bars.length;
    const sFrom = Number.isFinite(Number(beat.stat_from)) ? Number(beat.stat_from) : 0;
    const sTo = Number.isFinite(Number(beat.stat_to)) ? Number(beat.stat_to) : 100;
    const rollVal = Math.round(
      interpolate(s, [start_s + 0.12, start_s + Math.max(0.5, dur * 0.58)], [sFrom, sTo], clamp)
    );
    return (
      <div style={{ position: "absolute", left: x - 780, top: y - 410, width: 1560, height: 820, pointerEvents: "none" }}>
        <div style={{ position: "absolute", left: 100, right: 100, top: 20 }}>
          <HandwrittenLine text={beat.headline} tStart={start_s + 0.08} dur={0.85} s={s} pal={pal} language={language} highlightWords={hl} fontSize={68} bold />
        </div>
        {bars.map((b, i) => (
          <div key={i} style={{ position: "absolute", left: 300 + i * slotW, top: 675, width: Math.min(200, slotW - 10) }}>
            <HandwrittenLine text={`${safeStr(b?.label, "ITEM")} (${safeStr(b?.display ?? b?.value)})`} tStart={start_s + 0.25 + i * 0.25} dur={0.55} s={s} pal={pal} language={language} fontSize={32} bold={!!b.highlight} color={b.highlight ? pal.accent : pal.ink} />
          </div>
        ))}
        {/* Kinetic Motion-Graphics Counter Callout Badge */}
        <div
          style={{
            position: "absolute",
            right: 48,
            top: 245,
            width: 340,
            background: pal.accent,
            color: "#ffffff",
            borderRadius: 18,
            padding: "22px 26px",
            boxShadow: "10px 12px 0px #1a1f28",
            transform: `rotate(2deg) scale(${pop.toFixed(3)})`,
            textAlign: "center",
          }}
        >
          <div style={{ fontFamily: impactFont(beat.stat_unit || "STAT", language), fontSize: 82, lineHeight: 0.98 }}>
            {beat.stat_prefix || ""}{rollVal.toLocaleString("en-US")}{beat.stat_suffix || ""}
          </div>
          {beat.stat_unit ? (
            <div style={{ fontFamily: handFont(beat.stat_unit, true, language), fontSize: 32, marginTop: 8 }}>
              {beat.stat_unit}
            </div>
          ) : null}
        </div>
      </div>
    );
  }

  if (layout === "split_contrast_board") {
    const L = beat.left_box || { title: "MYTH", points: ["Common illusion"] };
    const R = beat.right_box || { title: "REALITY", points: ["Verified truth"] };
    return (
      <div style={{ position: "absolute", left: x - 780, top: y - 410, width: 1560, height: 820, pointerEvents: "none" }}>
        <div style={{ position: "absolute", left: 100, right: 100, top: 18 }}>
          <HandwrittenLine text={beat.headline} tStart={start_s + 0.08} dur={0.8} s={s} pal={pal} language={language} highlightWords={hl} fontSize={66} bold />
        </div>
        <div style={{ position: "absolute", left: 70, top: 470, width: 580 }}>
          <HandwrittenLine text={L.title} tStart={start_s + 0.25} dur={0.6} s={s} pal={pal} language={language} fontSize={52} bold color={pal.accent2} />
          {safeStrList(L.points).slice(0, 2).map((pt, i) => (
            <div key={i} style={{ marginTop: 12 }}>
              <HandwrittenLine text={`• ${pt}`} tStart={start_s + 0.55 + i * 0.3} dur={0.6} s={s} pal={pal} language={language} fontSize={34} />
            </div>
          ))}
        </div>
        <div style={{ position: "absolute", left: 745, top: 408, width: 70 }}>
          <HandwrittenLine text="VS" tStart={start_s + 0.4} dur={0.35} s={s} pal={pal} language={language} fontSize={44} bold color={pal.accent} />
        </div>
        <div style={{ position: "absolute", right: 70, top: 470, width: 580 }}>
          <HandwrittenLine text={R.title} tStart={start_s + 0.42} dur={0.6} s={s} pal={pal} language={language} fontSize={52} bold color={pal.accent} />
          {safeStrList(R.points).slice(0, 2).map((pt, i) => (
            <div key={i} style={{ marginTop: 12 }}>
              <HandwrittenLine text={`• ${pt}`} tStart={start_s + 0.75 + i * 0.3} dur={0.6} s={s} pal={pal} language={language} fontSize={34} />
            </div>
          ))}
        </div>
      </div>
    );
  }

  if (layout === "comic_action_panels" || layout === "flow_chain_arrows") {
    const panels = (beat.panels && beat.panels.length >= 2 ? beat.panels : [
      { title: "STEP 1", sub: "Trigger" },
      { title: "STEP 2", sub: "Shift" },
      { title: "STEP 3", sub: "Result" },
    ]).slice(0, 3);
    const xs = [115, 650, 1185];
    const topY = layout === "comic_action_panels" ? 505 : 565;
    return (
      <div style={{ position: "absolute", left: x - 835, top: y - 410, width: 1670, height: 820, pointerEvents: "none" }}>
        <div style={{ position: "absolute", left: 100, right: 100, top: 32 }}>
          <HandwrittenLine text={beat.headline} tStart={start_s + 0.08} dur={0.85} s={s} pal={pal} language={language} highlightWords={hl} fontSize={68} bold />
        </div>
        {panels.map((pn, idx) => (
          <div key={idx} style={{ position: "absolute", left: xs[idx], top: topY, width: 370 }}>
            <HandwrittenLine text={typeof pn === "string" ? pn : safeStr(pn?.title ?? (pn as any)?.label)} tStart={start_s + 0.25 + idx * (dur * 0.22)} dur={0.6} s={s} pal={pal} language={language} fontSize={40} bold color={idx === panels.length - 1 ? pal.accent : pal.ink} />
            {pn.sub ? (
              <div style={{ marginTop: 6 }}>
                <HandwrittenLine text={pn.sub} tStart={start_s + 0.42 + idx * (dur * 0.22)} dur={0.55} s={s} pal={pal} language={language} fontSize={28} color={pal.inkSoft} />
              </div>
            ) : null}
          </div>
        ))}
      </div>
    );
  }

  if (layout === "iceberg_depth_reveal") {
    return (
      <div style={{ position: "absolute", left: x - 780, top: y - 410, width: 1560, height: 820, pointerEvents: "none" }}>
        <div style={{ position: "absolute", left: 100, right: 100, top: 16 }}>
          <HandwrittenLine text={beat.headline} tStart={start_s + 0.08} dur={0.85} s={s} pal={pal} language={language} highlightWords={hl} fontSize={68} bold />
        </div>
        <div style={{ position: "absolute", left: 820, top: 210, width: 620 }}>
          <HandwrittenLine text={beat.left_box?.title || "SURFACE (10% VISIBLE)"} tStart={start_s + 0.3} dur={0.7} s={s} pal={pal} language={language} fontSize={44} bold color={pal.accent2} align="left" />
        </div>
        <div style={{ position: "absolute", left: 820, top: 470, width: 640 }}>
          <HandwrittenLine text={beat.right_box?.title || "BENEATH THE SURFACE (90%)"} tStart={start_s + 0.75} dur={0.85} s={s} pal={pal} language={language} fontSize={48} bold color={pal.accent} align="left" />
          {beat.subtext ? (
            <div style={{ marginTop: 12 }}>
              <HandwrittenLine text={beat.subtext} tStart={start_s + 1.1} dur={0.85} s={s} pal={pal} language={language} fontSize={34} align="left" />
            </div>
          ) : null}
        </div>
      </div>
    );
  }

  if (layout === "radial_mind_explosion") {
    const spokes = (beat.spokes && beat.spokes.length >= 3 ? beat.spokes : [
      { label: "FACTOR 1" }, { label: "FACTOR 2" }, { label: "FACTOR 3" }, { label: "FACTOR 4" },
    ]).slice(0, 4);
    const pos = [
      { left: 120, top: 325 }, { left: 1120, top: 325 },
      { left: 120, top: 700 }, { left: 1120, top: 700 },
    ];
    return (
      <div style={{ position: "absolute", left: x - 780, top: y - 410, width: 1560, height: 820, pointerEvents: "none" }}>
        <div style={{ position: "absolute", left: 625, top: 382, width: 310 }}>
          <HandwrittenLine text={beat.headline} tStart={start_s + 0.1} dur={0.75} s={s} pal={pal} language={language} fontSize={44} bold color={pal.accent} />
        </div>
        {spokes.map((sp, i) => (
          <div key={i} style={{ position: "absolute", left: pos[i].left, top: pos[i].top, width: 320 }}>
            <HandwrittenLine text={typeof sp === "string" ? sp : safeStr(sp?.label ?? (sp as any)?.title)} tStart={start_s + 0.3 + i * (dur * 0.15)} dur={0.55} s={s} pal={pal} language={language} fontSize={36} bold />
          </div>
        ))}
      </div>
    );
  }

  // bold_motion_statement
  return (
    <div style={{ position: "absolute", left: x - 760, top: y - 340, width: 1520, height: 680, pointerEvents: "none" }}>
      <div style={{ position: "absolute", left: 50, right: 50, top: 235 }}>
        <HandwrittenLine text={beat.headline} tStart={start_s + 0.12} dur={0.95} s={s} pal={pal} language={language} highlightWords={hl} fontSize={90} bold />
      </div>
      {beat.subtext ? (
        <div style={{ position: "absolute", left: 150, right: 150, top: 505 }}>
          <HandwrittenLine text={beat.subtext} tStart={start_s + dur * 0.42} dur={0.9} s={s} pal={pal} language={language} fontSize={42} color={pal.inkSoft} />
        </div>
      ) : null}
    </div>
  );
};
