// UNDERCURRENT V8 — 10 Radically Varied Whiteboard / Sketch Spatial Compositions
// NO repeated PowerPoint boxes! Every beat has its own organic hand-drawn spatial structure
// on ONE continuous infinite whiteboard canvas, with every stroke traced by MarkerHand.

import React from "react";
import { Img, interpolate, staticFile } from "remotion";
import { V8Theme, WhiteboardBeat } from "./types";
import {
  Pt,
  TimedStroke,
  roughArrow,
  roughEllipse,
  roughLine,
  roughQuad,
  roughRect,
  scheduleStrokes,
  transformStrokes,
} from "./rough";
import { getHandIcon } from "./icons";

export const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
export const hasSinhala = (t?: string) => !!t && /[\u0D80-\u0DFF]/.test(t);

export const handFont = (txt: string, bold = false, lang = "en"): string => {
  if (hasSinhala(txt) || lang === "si") return "'V8Sinhala', sans-serif";
  return bold ? "'V8Brush', 'V8Hand', cursive" : "'V8Hand', 'Comic Sans MS', cursive";
};

function iconToRawStrokes(
  iconName: string | undefined,
  cx: number,
  cy: number,
  size: number,
  theme: V8Theme,
  strokeWidth = 5.5
): { points: Pt[]; color: string; width: number }[] {
  const icon = getHandIcon(iconName);
  const transformed = transformStrokes(icon.strokes, cx, cy, size);
  const acc = new Set(icon.accentIdx || []);
  return transformed.map((pts, i) => ({
    points: pts,
    color: acc.has(i) ? theme.accent : theme.ink,
    width: strokeWidth,
  }));
}

function customStrokesToRaw(
  beat: WhiteboardBeat,
  cx: number,
  cy: number,
  size: number,
  theme: V8Theme
): { points: Pt[]; color: string; width: number }[] {
  if (!Array.isArray(beat.custom_strokes) || beat.custom_strokes.length === 0) return [];
  const half = size / 2;
  const sc = size / 400;
  const out: { points: Pt[]; color: string; width: number }[] = [];
  for (const cs of beat.custom_strokes.slice(0, 14)) {
    if (!Array.isArray(cs.points) || cs.points.length < 2) continue;
    const pts: Pt[] = cs.points.map(([px, py]) => [cx - half + Number(px) * sc, cy - half + Number(py) * sc]);
    const col = cs.color === "accent" ? theme.accent : cs.color === "accent2" ? theme.accent2 : theme.ink;
    out.push({ points: pts, color: col, width: Math.max(3.5, Math.min(9, Number(cs.width || 5.5))) });
  }
  return out;
}

/** Build ALL timed ink strokes for ONE beat so MarkerHand physically draws them! */
export function buildBeatStrokes(beat: WhiteboardBeat, theme: V8Theme, seed: number): TimedStroke[] {
  const { x, y, start_s, end_s, composition } = beat;
  const raw: { points: Pt[]; color: string; width: number }[] = [];
  const drawStart = start_s + 0.14;
  const drawEnd = Math.max(drawStart + 0.6, end_s - 0.35);

  if (composition === "big_picture_pullback") {
    // Final RSA Animate zoom-out: draw one bold victory circle + underline around final takeaway!
    raw.push({ points: roughLine(x - 420, y + 60, x + 420, y + 54, seed + 1, 5), color: theme.accent, width: 9 });
    raw.push({ points: roughEllipse(x, y, 520, 150, seed + 2, 0.04), color: theme.accent, width: 7.5 });
    return scheduleStrokes(raw, drawStart, Math.min(drawEnd, drawStart + 1.8));
  }

  if (composition === "center_metaphor") {
    // Big hand-drawn centerpiece (custom AI doodle OR rich library icon) + radiating curved arrows!
    const custom = customStrokesToRaw(beat, x, y + 30, 380, theme);
    if (custom.length >= 2) {
      raw.push(...custom);
    } else {
      raw.push(...iconToRawStrokes(beat.icon || "lightbulb", x, y + 30, 360, theme, 6.2));
    }
    // Radiating curved arrows pointing to surrounding handwritten labels
    const a1 = roughArrow([x - 210, y - 40], [x - 350, y - 120], [x - 460, y - 80], seed + 10, 20);
    const a2 = roughArrow([x + 210, y - 40], [x + 350, y - 120], [x + 460, y - 80], seed + 20, 20);
    raw.push({ points: a1[0], color: theme.accent, width: 4.8 }, { points: a1[1], color: theme.accent, width: 4.8 });
    raw.push({ points: a2[0], color: theme.accent2, width: 4.8 }, { points: a2[1], color: theme.accent2, width: 4.8 });
    // Sketchy underline under title
    raw.push({ points: roughLine(x - 360, y - 275, x + 360, y - 278, seed + 30, 3.5), color: theme.accent, width: 6 });
  } else if (composition === "character_scene") {
    // Two expressive hand-drawn characters interacting with speech bubbles + central prop!
    const moodIcon =
      beat.character_mood === "aha" ? "person_aha" : beat.character_mood === "curious" ? "person_curious" : "person_explain";
    raw.push(...iconToRawStrokes(moodIcon, x - 440, y + 95, 340, theme, 6.0));
    // Left speech bubble
    raw.push({ points: roughEllipse(x - 240, y - 175, 290, 95, seed + 4, 0.045), color: theme.ink, width: 4.8 });
    raw.push({ points: roughLine(x - 360, y - 92, x - 395, y - 42, seed + 5, 2), color: theme.ink, width: 4.5 });
    // Center/Right concept icon or second character
    raw.push(...iconToRawStrokes(beat.icon || "gears", x + 330, y + 70, 320, theme, 5.8));
    // Connecting curved thought arrow
    const arr = roughArrow([x - 220, y + 40], [x + 40, y - 60], [x + 145, y + 25], seed + 8, 22);
    raw.push({ points: arr[0], color: theme.accent, width: 5 }, { points: arr[1], color: theme.accent, width: 5 });
  } else if (composition === "sketch_strip_3") {
    // 3 progressive hand-drawn comic strip panels (Step 1 -> Step 2 -> Step 3)
    const steps = (beat.steps && beat.steps.length >= 2 ? beat.steps : [
      { icon: beat.icon || "clock", label: "STEP 1" },
      { icon: beat.icon2 || "gears", label: "STEP 2" },
      { icon: beat.icon3 || "rocket", label: "STEP 3" },
    ]).slice(0, 3);
    const xs = [x - 530, x, x + 530];
    steps.forEach((st, idx) => {
      const cx = xs[idx];
      const box = roughRect(cx - 215, y - 185, 430, 390, seed + idx * 17, 3.5);
      box.forEach((pts) => raw.push({ points: pts, color: theme.ink, width: 4.6 }));
      raw.push(...iconToRawStrokes(st.icon, cx, y - 20, 210, theme, 5.2));
      if (idx < steps.length - 1) {
        const ar = roughArrow([cx + 228, y + 10], [cx + 265, y - 16], [cx + 302, y + 10], seed + idx * 31, 18);
        raw.push({ points: ar[0], color: theme.accent, width: 5.5 }, { points: ar[1], color: theme.accent, width: 5.5 });
      }
    });
  } else if (composition === "ink_sketch_reveal") {
    // Diagonal marker sketch-zig-zag path so MarkerHand physically sweeps across the real Pexels ink sketch as it appears!
    const bx = x - 480;
    const by = y - 245;
    const bw = 960;
    const bh = 540;
    const sweepPts: Pt[] = [];
    for (let k = 0; k < 10; k++) {
      const u = k / 9;
      if (k % 2 === 0) {
        sweepPts.push([bx + u * bw * 0.85, by + 30 + u * bh * 0.25]);
      } else {
        sweepPts.push([bx + 40 + u * bw * 0.9, by + bh - 40 - (1 - u) * bh * 0.2]);
      }
    }
    // Invisible guide stroke (width 0.1 transparent) for hand motion, then crisp hand-drawn sketchy border + callout arrow!
    raw.push({ points: sweepPts, color: "rgba(0,0,0,0)", width: 1 });
    const frame = roughRect(bx - 12, by - 12, bw + 24, bh + 24, seed + 55, 4.2);
    frame.forEach((pts) => raw.push({ points: pts, color: theme.ink, width: 5.2 }));
    raw.push({ points: roughLine(x - 320, y - 305, x + 320, y - 308, seed + 59, 3), color: theme.accent, width: 6 });
  } else if (composition === "cause_effect_flow") {
    // Wide horizontal hand-sketched chain: Icon 1 -> Icon 2 -> Icon 3
    const steps = (beat.steps && beat.steps.length >= 2 ? beat.steps : [
      { icon: beat.icon || "brain", label: "CAUSE" },
      { icon: beat.icon2 || "gears", label: "MECHANISM" },
      { icon: beat.icon3 || "trophy", label: "RESULT" },
    ]).slice(0, 3);
    const xs = [x - 540, x, x + 540];
    steps.forEach((st, idx) => {
      const cx = xs[idx];
      raw.push({ points: roughEllipse(cx, y - 10, 145, 145, seed + idx * 13, 0.05), color: idx === steps.length - 1 ? theme.accent : theme.accent2, width: 5.2 });
      raw.push(...iconToRawStrokes(st.icon, cx, y - 10, 180, theme, 5.0));
      if (idx < steps.length - 1) {
        const ar = roughArrow([cx + 165, y - 10], [cx + 270, y - 75], [cx + 375, y - 10], seed + idx * 23, 22);
        raw.push({ points: ar[0], color: theme.accent, width: 6 }, { points: ar[1], color: theme.accent, width: 6 });
      }
    });
  } else if (composition === "rough_graph") {
    // Hand-sketched XY axis + marker-drawn bars + hand-drawn red circle around peak!
    const ax0 = x - 520;
    const ay0 = y + 250;
    const axW = 920;
    const axH = 440;
    raw.push({ points: roughLine(ax0, ay0 - axH, ax0, ay0 + 14, seed + 1, 3.2), color: theme.ink, width: 6.2 });
    raw.push({ points: roughLine(ax0 - 14, ay0, ax0 + axW, ay0, seed + 2, 3.2), color: theme.ink, width: 6.2 });

    const bars = (beat.bars && beat.bars.length >= 2 ? beat.bars : [
      { label: "START", value: 25, display: "25" },
      { label: "MID", value: 58, display: "58" },
      { label: "PEAK", value: 96, display: "96", highlight: true },
    ]).slice(0, 4);
    const maxV = Math.max(1, ...bars.map((b) => Number(b.value) || 1));
    const slotW = (axW - 80) / bars.length;
    let peakX = ax0 + axW - 140;
    let peakY = ay0 - axH + 60;

    bars.forEach((b, i) => {
      const h = Math.max(45, (Number(b.value) / maxV) * (axH - 70));
      const bx = ax0 + 60 + i * slotW;
      const bw = Math.min(135, slotW * 0.56);
      const col = b.highlight ? theme.accent : theme.accent2;
      const rect = roughRect(bx, ay0 - h, bw, h, seed + 10 + i * 7, 3.0);
      rect.forEach((pts) => raw.push({ points: pts, color: col, width: 5.5 }));
      // Diagonal hand-hatch shading inside each bar!
      for (let hh = 28; hh < h - 14; hh += 36) {
        raw.push({ points: roughLine(bx + 8, ay0 - hh, bx + bw - 8, ay0 - hh - 18, seed + i * 41 + hh, 1.5), color: col, width: 3.0 });
      }
      if (b.highlight || i === bars.length - 1) {
        peakX = bx + bw / 2;
        peakY = ay0 - h - 20;
      }
    });
    // Circle the peak with red marker!
    raw.push({ points: roughEllipse(peakX, peakY, 105, 58, seed + 99, 0.05), color: theme.accent, width: 6 });
  } else if (composition === "balance_compare") {
    // Hand-drawn vertical split with sketchy balance beam + left vs right icons!
    raw.push({ points: roughLine(x, y - 240, x, y + 320, seed + 1, 5.5), color: theme.ink, width: 5.5 });
    raw.push(...iconToRawStrokes(beat.compare_left?.icon || beat.icon || "clock", x - 430, y - 80, 220, theme, 5.4));
    raw.push(...iconToRawStrokes(beat.compare_right?.icon || beat.icon2 || "rocket", x + 430, y - 80, 220, theme, 5.4));
    raw.push({ points: roughEllipse(x, y + 20, 56, 56, seed + 7, 0.06), color: theme.accent, width: 6 });
  } else if (composition === "brush_statement") {
    // Bold full-board hand-lettered statement with double marker underlines + circled emphasis
    raw.push({ points: roughLine(x - 520, y + 125, x + 520, y + 118, seed + 1, 4.5), color: theme.accent, width: 8 });
    raw.push({ points: roughLine(x - 420, y + 148, x + 410, y + 142, seed + 2, 4.0), color: theme.accent2, width: 5.5 });
    raw.push(...iconToRawStrokes(beat.icon || "lightning", x, y - 240, 175, theme, 5.4));
  } else if (composition === "mind_map") {
    // Central circled concept branching out to 4 hand-drawn spokes!
    raw.push({ points: roughEllipse(x, y + 20, 175, 115, seed + 1, 0.045), color: theme.accent, width: 6.5 });
    const spokes = (beat.spokes && beat.spokes.length >= 3 ? beat.spokes : [
      { icon: "brain", label: "IDEA A" },
      { icon: "coins", label: "IDEA B" },
      { icon: "globe", label: "IDEA C" },
      { icon: "target", label: "IDEA D" },
    ]).slice(0, 4);
    const offsets: [number, number][] = [[-500, -165], [500, -165], [-500, 210], [500, 210]];
    spokes.forEach((sp, i) => {
      const [ox, oy] = offsets[i];
      const sx = x + Math.sign(ox) * 185;
      const sy = y + 20 + Math.sign(oy) * 45;
      const ex = x + ox - Math.sign(ox) * 125;
      const ey = y + oy;
      const ar = roughArrow([sx, sy], [(sx + ex) / 2, (sy + ey) / 2 - 35], [ex, ey], seed + i * 19, 18);
      raw.push({ points: ar[0], color: theme.ink, width: 4.6 }, { points: ar[1], color: theme.ink, width: 4.6 });
      raw.push(...iconToRawStrokes(sp.icon, x + ox, y + oy - 24, 150, theme, 4.8));
    });
  }

  return scheduleStrokes(raw, drawStart, drawEnd);
}

/** Word-by-word handwritten text reveal with translucent highlighter sweep on key words */
const HandwrittenText: React.FC<{
  text: string;
  tStart: number;
  dur: number;
  s: number;
  theme: V8Theme;
  language: string;
  highlightWords?: string[];
  fontSize?: number;
  bold?: boolean;
  align?: "left" | "center" | "right";
  color?: string;
}> = ({
  text,
  tStart,
  dur,
  s,
  theme,
  language,
  highlightWords = [],
  fontSize = 46,
  bold = false,
  align = "center",
  color,
}) => {
  if (!text || s < tStart) return null;
  const words = text.split(/\s+/).filter(Boolean);
  const hlSet = new Set(highlightWords.map((w) => w.toLowerCase().replace(/[^a-z0-9\u0D80-\u0DFF]/g, "")));
  const p = interpolate(s, [tStart, tStart + Math.max(0.35, dur)], [0, words.length], clamp);

  return (
    <div
      style={{
        fontFamily: handFont(text, bold, language),
        fontSize,
        lineHeight: 1.24,
        color: color || theme.ink,
        textAlign: align,
        fontWeight: bold ? 700 : 400,
        display: "flex",
        flexWrap: "wrap",
        justifyContent: align === "center" ? "center" : align === "right" ? "flex-end" : "flex-start",
        gap: "4px 14px",
      }}
    >
      {words.map((w, i) => {
        const wp = interpolate(p, [i, i + 0.6], [0, 1], clamp);
        if (wp <= 0.02) return null;
        const clean = w.toLowerCase().replace(/[^a-z0-9\u0D80-\u0DFF]/g, "");
        const isHl = hlSet.has(clean);
        const hlP = isHl ? interpolate(s, [tStart + (i / Math.max(1, words.length)) * dur + 0.1, tStart + (i / Math.max(1, words.length)) * dur + 0.42], [0, 1], clamp) : 0;
        return (
          <span
            key={i}
            style={{
              opacity: wp,
              transform: `translateY(${((1 - wp) * 8).toFixed(1)}px)`,
              padding: isHl ? "0 8px" : "0",
              borderRadius: 4,
              backgroundImage: isHl
                ? `linear-gradient(90deg, ${theme.highlighter} ${(hlP * 100).toFixed(1)}%, transparent ${(hlP * 100).toFixed(1)}%)`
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

/** Renders the synchronized handwritten text + real Pexels Ink-Sketch artwork for ONE beat */
export const BeatOverlay: React.FC<{
  beat: WhiteboardBeat;
  theme: V8Theme;
  s: number;
  language: string;
}> = ({ beat, theme, s, language }) => {
  if (s < beat.start_s) return null;
  const { x, y, start_s, end_s, composition } = beat;
  const dur = Math.max(1.2, end_s - start_s);
  const hl = beat.highlight_words || [];

  if (composition === "big_picture_pullback") {
    return (
      <div style={{ position: "absolute", left: x - 520, top: y - 120, width: 1040, pointerEvents: "none" }}>
        <HandwrittenText text={beat.title} tStart={start_s + 0.2} dur={1.1} s={s} theme={theme} language={language} highlightWords={hl} fontSize={86} bold color={theme.accent} />
        {beat.subtitle ? (
          <div style={{ marginTop: 18 }}>
            <HandwrittenText text={beat.subtitle} tStart={start_s + 0.9} dur={1.1} s={s} theme={theme} language={language} fontSize={44} color={theme.ink} />
          </div>
        ) : null}
      </div>
    );
  }

  if (composition === "center_metaphor") {
    return (
      <div style={{ position: "absolute", left: x - 780, top: y - 410, width: 1560, height: 820, pointerEvents: "none" }}>
        <div style={{ position: "absolute", left: 160, right: 160, top: 20 }}>
          <HandwrittenText text={beat.title} tStart={start_s + 0.15} dur={1.1} s={s} theme={theme} language={language} highlightWords={hl} fontSize={74} bold />
        </div>
        {beat.speech_left ? (
          <div style={{ position: "absolute", left: 20, top: 245, width: 320 }}>
            <HandwrittenText text={beat.speech_left} tStart={start_s + dur * 0.35} dur={0.9} s={s} theme={theme} language={language} fontSize={36} color={theme.accent} align="right" />
          </div>
        ) : null}
        {beat.speech_right ? (
          <div style={{ position: "absolute", right: 20, top: 245, width: 320 }}>
            <HandwrittenText text={beat.speech_right} tStart={start_s + dur * 0.52} dur={0.9} s={s} theme={theme} language={language} fontSize={36} color={theme.accent2} align="left" />
          </div>
        ) : null}
        {beat.subtitle ? (
          <div style={{ position: "absolute", left: 180, right: 180, bottom: 26 }}>
            <HandwrittenText text={beat.subtitle} tStart={start_s + dur * 0.45} dur={1.2} s={s} theme={theme} language={language} highlightWords={hl} fontSize={40} color={theme.inkSoft} />
          </div>
        ) : null}
      </div>
    );
  }

  if (composition === "character_scene") {
    return (
      <div style={{ position: "absolute", left: x - 780, top: y - 410, width: 1560, height: 820, pointerEvents: "none" }}>
        <div style={{ position: "absolute", left: 275, top: 150, width: 530 }}>
          <HandwrittenText text={beat.speech_left || beat.title} tStart={start_s + 0.35} dur={1.2} s={s} theme={theme} language={language} highlightWords={hl} fontSize={42} bold />
        </div>
        <div style={{ position: "absolute", left: 860, top: 75, width: 580 }}>
          <HandwrittenText text={beat.title} tStart={start_s + 0.15} dur={0.9} s={s} theme={theme} language={language} fontSize={58} bold color={theme.accent} />
        </div>
        {beat.subtitle ? (
          <div style={{ position: "absolute", left: 840, bottom: 52, width: 620 }}>
            <HandwrittenText text={beat.subtitle} tStart={start_s + dur * 0.48} dur={1.1} s={s} theme={theme} language={language} highlightWords={hl} fontSize={38} />
          </div>
        ) : null}
      </div>
    );
  }

  if (composition === "sketch_strip_3") {
    const steps = (beat.steps && beat.steps.length >= 2 ? beat.steps : [
      { icon: "clock", label: "STEP 1" },
      { icon: "gears", label: "STEP 2" },
      { icon: "rocket", label: "STEP 3" },
    ]).slice(0, 3);
    const xs = [120, 650, 1180];
    return (
      <div style={{ position: "absolute", left: x - 835, top: y - 410, width: 1670, height: 820, pointerEvents: "none" }}>
        <div style={{ position: "absolute", left: 100, right: 100, top: 36 }}>
          <HandwrittenText text={beat.title} tStart={start_s + 0.12} dur={1.0} s={s} theme={theme} language={language} highlightWords={hl} fontSize={68} bold />
        </div>
        {steps.map((st, idx) => (
          <div key={idx} style={{ position: "absolute", left: xs[idx], top: 505, width: 370 }}>
            <HandwrittenText text={st.label} tStart={start_s + 0.35 + idx * (dur * 0.24)} dur={0.7} s={s} theme={theme} language={language} fontSize={40} bold color={idx === 2 ? theme.accent : theme.ink} />
            {st.sub ? (
              <div style={{ marginTop: 6 }}>
                <HandwrittenText text={st.sub} tStart={start_s + 0.55 + idx * (dur * 0.24)} dur={0.6} s={s} theme={theme} language={language} fontSize={28} color={theme.inkSoft} />
              </div>
            ) : null}
          </div>
        ))}
      </div>
    );
  }

  if (composition === "ink_sketch_reveal") {
    const wipeP = interpolate(s, [start_s + 0.2, start_s + Math.max(1.2, dur * 0.56)], [0, 100], clamp);
    const colorRevealP = beat.reveal_color && beat.asset?.colorSrc
      ? interpolate(s, [start_s + dur * 0.62, start_s + dur * 0.85], [0, 1], clamp)
      : 0;
    return (
      <div style={{ position: "absolute", left: x - 780, top: y - 410, width: 1560, height: 820, pointerEvents: "none" }}>
        <div style={{ position: "absolute", left: 120, right: 120, top: 14 }}>
          <HandwrittenText text={beat.title} tStart={start_s + 0.12} dur={1.0} s={s} theme={theme} language={language} highlightWords={hl} fontSize={68} bold />
        </div>
        {/* Real Pexels Photo converted to Pure-White Black-Ink Sketch (drawn via smooth diagonal clip-path!) */}
        {beat.asset?.sketchSrc ? (
          <div
            style={{
              position: "absolute",
              left: 300,
              top: 165,
              width: 960,
              height: 540,
              overflow: "hidden",
              clipPath: `inset(0 ${(100 - wipeP).toFixed(1)}% 0 0)`,
            }}
          >
            <Img
              src={staticFile(beat.asset.sketchSrc)}
              style={{ width: "100%", height: "100%", objectFit: "cover", mixBlendMode: "multiply" }}
            />
            {colorRevealP > 0.02 && beat.asset.colorSrc ? (
              <Img
                src={staticFile(beat.asset.colorSrc)}
                style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover", opacity: colorRevealP }}
              />
            ) : null}
          </div>
        ) : null}
        {beat.subtitle ? (
          <div style={{ position: "absolute", left: 160, right: 160, bottom: 10 }}>
            <HandwrittenText text={beat.subtitle} tStart={start_s + dur * 0.45} dur={1.1} s={s} theme={theme} language={language} highlightWords={hl} fontSize={38} />
          </div>
        ) : null}
      </div>
    );
  }

  if (composition === "cause_effect_flow") {
    const steps = (beat.steps && beat.steps.length >= 2 ? beat.steps : [
      { icon: "brain", label: "CAUSE" },
      { icon: "gears", label: "EFFECT" },
      { icon: "trophy", label: "OUTCOME" },
    ]).slice(0, 3);
    const xs = [110, 650, 1190];
    return (
      <div style={{ position: "absolute", left: x - 835, top: y - 410, width: 1670, height: 820, pointerEvents: "none" }}>
        <div style={{ position: "absolute", left: 120, right: 120, top: 44 }}>
          <HandwrittenText text={beat.title} tStart={start_s + 0.12} dur={1.0} s={s} theme={theme} language={language} highlightWords={hl} fontSize={70} bold />
        </div>
        {steps.map((st, idx) => (
          <div key={idx} style={{ position: "absolute", left: xs[idx], top: 570, width: 370 }}>
            <HandwrittenText text={st.label} tStart={start_s + 0.3 + idx * (dur * 0.25)} dur={0.75} s={s} theme={theme} language={language} fontSize={42} bold color={idx === steps.length - 1 ? theme.accent : theme.ink} />
          </div>
        ))}
      </div>
    );
  }

  if (composition === "rough_graph") {
    const bars = (beat.bars && beat.bars.length >= 2 ? beat.bars : [
      { label: "START", value: 25, display: "25" },
      { label: "MID", value: 58, display: "58" },
      { label: "PEAK", value: 96, display: "96", highlight: true },
    ]).slice(0, 4);
    const slotW = 840 / bars.length;
    return (
      <div style={{ position: "absolute", left: x - 780, top: y - 410, width: 1560, height: 820, pointerEvents: "none" }}>
        <div style={{ position: "absolute", left: 100, right: 100, top: 24 }}>
          <HandwrittenText text={beat.title} tStart={start_s + 0.12} dur={1.0} s={s} theme={theme} language={language} highlightWords={hl} fontSize={68} bold />
        </div>
        {bars.map((b, i) => (
          <div key={i} style={{ position: "absolute", left: 300 + i * slotW, top: 680, width: Math.min(200, slotW - 10) }}>
            <HandwrittenText text={`${b.label} (${b.display || b.value})`} tStart={start_s + 0.4 + i * 0.35} dur={0.65} s={s} theme={theme} language={language} fontSize={32} bold={!!b.highlight} color={b.highlight ? theme.accent : theme.ink} />
          </div>
        ))}
        {beat.metric_value ? (
          <div style={{ position: "absolute", right: 55, top: 250, width: 330 }}>
            <HandwrittenText text={beat.metric_value} tStart={start_s + dur * 0.5} dur={0.7} s={s} theme={theme} language={language} fontSize={86} bold color={theme.accent} />
            {beat.metric_label ? (
              <HandwrittenText text={beat.metric_label} tStart={start_s + dur * 0.62} dur={0.7} s={s} theme={theme} language={language} fontSize={34} color={theme.inkSoft} />
            ) : null}
          </div>
        ) : null}
      </div>
    );
  }

  if (composition === "balance_compare") {
    const L = beat.compare_left || { title: "MYTH", icon: "clock", points: [beat.speech_left || "Old assumption"] };
    const R = beat.compare_right || { title: "REALITY", icon: "rocket", points: [beat.speech_right || "Verified truth"] };
    return (
      <div style={{ position: "absolute", left: x - 780, top: y - 410, width: 1560, height: 820, pointerEvents: "none" }}>
        <div style={{ position: "absolute", left: 100, right: 100, top: 18 }}>
          <HandwrittenText text={beat.title} tStart={start_s + 0.12} dur={0.9} s={s} theme={theme} language={language} highlightWords={hl} fontSize={66} bold />
        </div>
        <div style={{ position: "absolute", left: 70, top: 470, width: 580 }}>
          <HandwrittenText text={L.title} tStart={start_s + 0.35} dur={0.7} s={s} theme={theme} language={language} fontSize={54} bold color={theme.accent2} />
          {(L.points || []).slice(0, 2).map((pt, i) => (
            <div key={i} style={{ marginTop: 14 }}>
              <HandwrittenText text={`• ${pt}`} tStart={start_s + 0.7 + i * 0.4} dur={0.7} s={s} theme={theme} language={language} fontSize={34} />
            </div>
          ))}
        </div>
        <div style={{ position: "absolute", left: 745, top: 405, width: 70 }}>
          <HandwrittenText text="VS" tStart={start_s + 0.55} dur={0.4} s={s} theme={theme} language={language} fontSize={44} bold color={theme.accent} />
        </div>
        <div style={{ position: "absolute", right: 70, top: 470, width: 580 }}>
          <HandwrittenText text={R.title} tStart={start_s + 0.55} dur={0.7} s={s} theme={theme} language={language} fontSize={54} bold color={theme.accent} />
          {(R.points || []).slice(0, 2).map((pt, i) => (
            <div key={i} style={{ marginTop: 14 }}>
              <HandwrittenText text={`• ${pt}`} tStart={start_s + 0.95 + i * 0.4} dur={0.7} s={s} theme={theme} language={language} fontSize={34} />
            </div>
          ))}
        </div>
      </div>
    );
  }

  if (composition === "brush_statement") {
    return (
      <div style={{ position: "absolute", left: x - 740, top: y - 340, width: 1480, height: 680, pointerEvents: "none" }}>
        <div style={{ position: "absolute", left: 60, right: 60, top: 235 }}>
          <HandwrittenText text={beat.title} tStart={start_s + 0.18} dur={1.25} s={s} theme={theme} language={language} highlightWords={hl} fontSize={92} bold />
        </div>
        {beat.subtitle ? (
          <div style={{ position: "absolute", left: 160, right: 160, top: 505 }}>
            <HandwrittenText text={beat.subtitle} tStart={start_s + dur * 0.48} dur={1.1} s={s} theme={theme} language={language} fontSize={42} color={theme.inkSoft} />
          </div>
        ) : null}
      </div>
    );
  }

  // mind_map
  const spokes = (beat.spokes && beat.spokes.length >= 3 ? beat.spokes : [
    { icon: "brain", label: "FACTOR 1" },
    { icon: "coins", label: "FACTOR 2" },
    { icon: "globe", label: "FACTOR 3" },
    { icon: "target", label: "FACTOR 4" },
  ]).slice(0, 4);
  const pos = [
    { left: 120, top: 325 },
    { left: 1120, top: 325 },
    { left: 120, top: 700 },
    { left: 1120, top: 700 },
  ];
  return (
    <div style={{ position: "absolute", left: x - 780, top: y - 410, width: 1560, height: 820, pointerEvents: "none" }}>
      <div style={{ position: "absolute", left: 625, top: 382, width: 310 }}>
        <HandwrittenText text={beat.title} tStart={start_s + 0.15} dur={0.9} s={s} theme={theme} language={language} fontSize={44} bold color={theme.accent} />
      </div>
      {spokes.map((sp, i) => (
        <div key={i} style={{ position: "absolute", left: pos[i].left, top: pos[i].top, width: 320 }}>
          <HandwrittenText text={sp.label} tStart={start_s + 0.4 + i * (dur * 0.16)} dur={0.65} s={s} theme={theme} language={language} fontSize={36} bold />
        </div>
      ))}
    </div>
  );
};
