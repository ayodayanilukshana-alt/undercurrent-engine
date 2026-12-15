// UNDERCURRENT V10 — Composable Whiteboard, Photo-Sketch & Kinetic Motion Primitive Kit
// Imported by DeepSeek-authored Scene_XX.tsx components to build 100% unique,
// non-repetitive visual stories with real photos, live ink strokes, sticky notes,
// kinetic counters, expressive characters, and synchronized Artist Hand tracking!

import React from "react";
import { AbsoluteFill, Easing, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { CharacterPoseId, SurfaceStyleId, V10Palette, WhiteboardPropId } from "./types";
import { ptsToPath, roughArrow, roughEllipse, roughLine, roughRect } from "./vector_engine";
import { WhiteboardCharacter, WhiteboardProp } from "./ComicArtKit";
import { MarkerHand } from "./HandRig";

export const CLAMP = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const EASE = Easing.bezier(0.25, 0.9, 0.3, 1);

export function safeStr(v: unknown, fb = ""): string {
  if (typeof v === "string") return v;
  if (typeof v === "number" || typeof v === "boolean") return String(v);
  if (Array.isArray(v)) return v.map((x) => safeStr(x)).filter(Boolean).join(" ");
  return fb;
}

export const hasSinhala = (t?: unknown) => /[\u0D80-\u0DFF]/.test(safeStr(t));

export function pickFont(kind: "hand" | "brush" | "impact" | "mono", txt: string, lang = "en"): string {
  if (hasSinhala(txt) || lang === "si") return "'V10Sinhala', sans-serif";
  if (kind === "impact") return "'V10Anton', 'V10Bebas', Impact, sans-serif";
  if (kind === "brush") return "'V10Brush', 'V10Bangers', cursive";
  if (kind === "mono") return "'Courier New', monospace";
  return "'V10Hand', 'Comic Sans MS', cursive";
}

export function useSceneTime(): { s: number; f: number; fps: number; dur: number } {
  const f = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  return { s: f / fps, f, fps, dur: durationInFrames / fps };
}

/** Smooth Ken Burns camera motion + tactile paper/chalkboard/blueprint canvas */
export const SketchCanvas: React.FC<{
  surface?: SurfaceStyleId;
  palette: V10Palette;
  zoomFrom?: number;
  zoomTo?: number;
  panX?: number;
  panY?: number;
  children: React.ReactNode;
}> = ({ surface = "warm_paper", palette, zoomFrom = 1.0, zoomTo = 1.04, panX = 0, panY = 0, children }) => {
  const { s, dur } = useSceneTime();
  const safeDur = Math.max(0.5, dur);
  const z = interpolate(s, [0, safeDur], [zoomFrom, zoomTo], CLAMP);
  const tx = interpolate(s, [0, safeDur], [0, panX], CLAMP);
  const ty = interpolate(s, [0, safeDur], [0, panY], CLAMP);

  const isDark = surface === "dark_chalkboard" || surface === "blueprint";
  const bg =
    surface === "dark_chalkboard"
      ? "#151c24"
      : surface === "blueprint"
      ? "#0d2b4e"
      : surface === "cork_editorial"
      ? "#efe5d1"
      : surface === "crisp_whiteboard"
      ? "#ffffff"
      : palette.boardBg;

  const gridBg =
    surface === "dot_grid"
      ? "radial-gradient(rgba(15,23,42,0.12) 1.6px, transparent 1.6px)"
      : surface === "graph_blue"
      ? "linear-gradient(rgba(37,99,235,0.09) 1.5px, transparent 1.5px), linear-gradient(90deg, rgba(37,99,235,0.09) 1.5px, transparent 1.5px)"
      : surface === "blueprint"
      ? "linear-gradient(rgba(147,197,253,0.15) 1px, transparent 1px), linear-gradient(90deg, rgba(147,197,253,0.15) 1px, transparent 1px)"
      : undefined;

  return (
    <AbsoluteFill style={{ background: bg, overflow: "hidden" }}>
      <div
        style={{
          position: "absolute",
          inset: 0,
          transformOrigin: "50% 50%",
          transform: `translate(${tx.toFixed(1)}px, ${ty.toFixed(1)}px) scale(${z.toFixed(4)})`,
        }}
      >
        {!isDark ? (
          <Img
            src={staticFile("v10/whiteboard_tex.jpg")}
            style={{ position: "absolute", inset: 0, width: 1920, height: 1080, objectFit: "cover", opacity: surface === "crisp_whiteboard" ? 0.25 : 0.55 }}
          />
        ) : null}
        {gridBg ? (
          <div
            style={{
              position: "absolute",
              inset: 0,
              backgroundImage: gridBg,
              backgroundSize: surface === "dot_grid" ? "32px 32px" : "48px 48px",
            }}
          />
        ) : null}
        {children}
      </div>
      {/* Subtle studio lighting vignette */}
      <AbsoluteFill
        style={{
          background: isDark
            ? "radial-gradient(ellipse 84% 80% at 50% 48%, rgba(0,0,0,0) 58%, rgba(0,0,0,0.42) 100%)"
            : "radial-gradient(ellipse 86% 82% at 50% 48%, rgba(255,255,255,0) 64%, rgba(20,24,34,0.12) 100%)",
          pointerEvents: "none",
        }}
      />
    </AbsoluteFill>
  );
};

/** Animated Hand-Drawn SVG Path — draws live stroke-by-stroke, then optionally fills with marker color! */
export const LivePath: React.FC<{
  d: string;
  start: number;
  end: number;
  color?: string;
  width?: number;
  fill?: string;
  fillOpacity?: number;
  dashed?: boolean;
}> = ({ d, start, end, color = "#1a1f28", width = 6, fill = "none", fillOpacity = 0.85, dashed = false }) => {
  const { s } = useSceneTime();
  if (!d || s < start) return null;
  const safeEnd = Math.max(start + 0.08, end);
  const p = interpolate(s, [start, safeEnd], [0, 1], CLAMP);
  const fillP = fill && fill !== "none" ? interpolate(s, [safeEnd - 0.15, safeEnd + 0.35], [0, fillOpacity], CLAMP) : 0;

  return (
    <g>
      {fill && fill !== "none" && fillP > 0.01 ? <path d={d} fill={fill} fillOpacity={fillP} stroke="none" /> : null}
      <path
        d={d}
        fill="none"
        stroke={color}
        strokeWidth={width}
        strokeLinecap="round"
        strokeLinejoin="round"
        pathLength={1}
        strokeDasharray={dashed ? "0.03 0.02" : "1 1"}
        strokeDashoffset={dashed ? 0 : 1 - p}
        opacity={dashed ? p : 1}
      />
    </g>
  );
};

/** Organic Wobbly Curved Hand-Drawn Arrow */
export const LiveArrow: React.FC<{
  from: [number, number];
  via?: [number, number];
  to: [number, number];
  start: number;
  end: number;
  color?: string;
  width?: number;
  seed?: number;
}> = ({ from, via, to, start, end, color = "#d62828", width = 6, seed = 7 }) => {
  const { s } = useSceneTime();
  if (s < start) return null;
  const mid: [number, number] = via || [(from[0] + to[0]) / 2, (from[1] + to[1]) / 2 - 48];
  const [shaft, head] = roughArrow(from, mid, to, seed, Math.max(18, width * 3.4));
  const safeEnd = Math.max(start + 0.12, end);
  const midT = start + (safeEnd - start) * 0.78;
  const p1 = interpolate(s, [start, midT], [0, 1], CLAMP);
  const p2 = interpolate(s, [midT, safeEnd], [0, 1], CLAMP);
  return (
    <g>
      <path d={ptsToPath(shaft)} fill="none" stroke={color} strokeWidth={width} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - p1} />
      {p2 > 0.01 ? (
        <path d={ptsToPath(head)} fill="none" stroke={color} strokeWidth={width} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - p2} />
      ) : null}
    </g>
  );
};

/** Hand-Drawn Wobbly Sharpie Circle/Ellipse */
export const LiveCircle: React.FC<{
  cx: number;
  cy: number;
  rx: number;
  ry?: number;
  start: number;
  end: number;
  color?: string;
  width?: number;
  fill?: string;
  seed?: number;
}> = ({ cx, cy, rx, ry, start, end, color = "#d62828", width = 6.5, fill = "none", seed = 11 }) => {
  const pts = roughEllipse(cx, cy, rx, ry ?? rx, seed, 0.04);
  return <LivePath d={ptsToPath(pts)} start={start} end={end} color={color} width={width} fill={fill} fillOpacity={0.22} />;
};

/** Hand-Drawn Sketchy Box / Card */
export const LiveBox: React.FC<{
  x: number;
  y: number;
  w: number;
  h: number;
  start: number;
  end: number;
  stroke?: string;
  fill?: string;
  width?: number;
  seed?: number;
}> = ({ x, y, w, h, start, end, stroke = "#1a1f28", fill = "#ffffff", width = 5, seed = 5 }) => {
  const { s } = useSceneTime();
  if (s < start) return null;
  const safeEnd = Math.max(start + 0.16, end);
  const edges = roughRect(x, y, w, h, seed, 3.0);
  const fillOp = interpolate(s, [start, start + 0.3], [0, 1], CLAMP);
  return (
    <g>
      {fill !== "none" ? <rect x={x} y={y} width={w} height={h} rx={8} fill={fill} opacity={fillOp} /> : null}
      {edges.map((pts, i) => {
        const segDur = (safeEnd - start) / 4;
        return <LivePath key={i} d={ptsToPath(pts)} start={start + i * segDur} end={start + (i + 1) * segDur} color={stroke} width={width} />;
      })}
    </g>
  );
};

/** Hand-Drawn Underline or Highlighter Swipe */
export const LiveLine: React.FC<{
  x1: number;
  y1: number;
  x2: number;
  y2: number;
  start: number;
  end: number;
  color?: string;
  width?: number;
  seed?: number;
}> = ({ x1, y1, x2, y2, start, end, color = "#d62828", width = 6, seed = 3 }) => {
  const pts = roughLine(x1, y1, x2, y2, seed, 3.0);
  return <LivePath d={ptsToPath(pts)} start={start} end={end} color={color} width={width} />;
};

/** Crisp Handwritten or Kinetic Display Typography with Animated Highlighter Sweep */
export const HandText: React.FC<{
  text: unknown;
  x: number;
  y: number;
  w?: number;
  start: number;
  dur?: number;
  size?: number;
  color?: string;
  highlightWords?: string[];
  highlightColor?: string;
  font?: "hand" | "brush" | "impact" | "mono";
  align?: "left" | "center" | "right";
  rotate?: number;
  language?: string;
}> = ({
  text: rawText,
  x,
  y,
  w = 780,
  start,
  dur = 0.85,
  size = 48,
  color = "#1a1f28",
  highlightWords = [],
  highlightColor = "rgba(253, 224, 71, 0.62)",
  font = "hand",
  align = "left",
  rotate = 0,
  language = "en",
}) => {
  const { s } = useSceneTime();
  const txt = safeStr(rawText).trim();
  if (!txt || s < start) return null;
  const words = txt.split(/\s+/).filter(Boolean);
  if (words.length === 0) return null;
  const hlSet = new Set(
    (Array.isArray(highlightWords) ? highlightWords : []).map((hw) =>
      safeStr(hw).toLowerCase().replace(/[^a-z0-9\u0D80-\u0DFF]/g, "")
    )
  );
  const p = interpolate(s, [start, start + Math.max(0.25, dur)], [0, words.length], CLAMP);

  return (
    <div
      style={{
        position: "absolute",
        left: x,
        top: y,
        width: w,
        transform: rotate ? `rotate(${rotate}deg)` : undefined,
        fontFamily: pickFont(font, txt, language),
        fontSize: hasSinhala(txt) ? Math.round(size * 0.84) : size,
        lineHeight: font === "impact" ? 1.02 : 1.22,
        fontWeight: font === "hand" ? 400 : 700,
        color,
        display: "flex",
        flexWrap: "wrap",
        justifyContent: align === "center" ? "center" : align === "right" ? "flex-end" : "flex-start",
        gap: "4px 14px",
        pointerEvents: "none",
      }}
    >
      {words.map((word, i) => {
        const wp = interpolate(p, [i, i + 0.55], [0, 1], CLAMP);
        if (wp <= 0.02) return null;
        const clean = word.toLowerCase().replace(/[^a-z0-9\u0D80-\u0DFF]/g, "");
        const isHl = hlSet.has(clean);
        const hlP = isHl
          ? interpolate(s, [start + (i / Math.max(1, words.length)) * dur + 0.05, start + (i / Math.max(1, words.length)) * dur + 0.32], [0, 1], CLAMP)
          : 0;
        return (
          <span
            key={i}
            style={{
              opacity: wp,
              transform: `translateY(${((1 - wp) * 8).toFixed(1)}px)`,
              padding: isHl ? "0 8px" : "0",
              borderRadius: 5,
              backgroundImage: isHl
                ? `linear-gradient(90deg, ${highlightColor} ${(hlP * 100).toFixed(1)}%, transparent ${(hlP * 100).toFixed(1)}%)`
                : undefined,
            }}
          >
            {word}
          </span>
        );
      })}
    </div>
  );
};

/** Real Verified Photograph on Whiteboard (5 Modes: sketch_to_color, polaroid, ink_multiply, full_bleed, film_frame) */
export const PinnedPhoto: React.FC<{
  colorSrc?: string;
  sketchSrc?: string;
  mode?: "sketch_to_color" | "polaroid" | "ink_multiply" | "full_bleed" | "film_frame";
  x: number;
  y: number;
  w: number;
  h: number;
  start: number;
  colorRevealAt?: number;
  caption?: string;
  tapeColor?: string;
  rotate?: number;
  language?: string;
}> = ({
  colorSrc,
  sketchSrc,
  mode = "sketch_to_color",
  x,
  y,
  w,
  h,
  start,
  colorRevealAt,
  caption,
  tapeColor = "#d62828",
  rotate = 0,
  language = "en",
}) => {
  const { s, fps } = useSceneTime();
  if ((!colorSrc && !sketchSrc) || s < start) return null;
  const lf = Math.max(0, Math.round((s - start) * fps));
  const pop = spring({ frame: lf, fps, config: { damping: 14, stiffness: 170, mass: 0.7 } });
  const wipe = interpolate(s, [start, start + 1.15], [0, 100], { ...CLAMP, easing: EASE });
  const revT = colorRevealAt ?? start + 1.45;
  const colOp = interpolate(s, [revT, revT + 0.75], [0, 1], CLAMP);

  if (mode === "full_bleed") {
    return (
      <div style={{ position: "absolute", left: x, top: y, width: w, height: h, overflow: "hidden", opacity: interpolate(s, [start, start + 0.45], [0, 1], CLAMP) }}>
        {colorSrc ? <Img src={staticFile(colorSrc)} style={{ width: "100%", height: "100%", objectFit: "cover", filter: "contrast(1.1) brightness(0.72)" }} /> : null}
      </div>
    );
  }

  if (mode === "ink_multiply") {
    return (
      <div
        style={{
          position: "absolute",
          left: x,
          top: y,
          width: w,
          height: h,
          overflow: "hidden",
          transform: rotate ? `rotate(${rotate}deg)` : undefined,
          clipPath: `inset(0 ${(100 - wipe).toFixed(1)}% 0 0)`,
        }}
      >
        {sketchSrc ? <Img src={staticFile(sketchSrc)} style={{ width: "100%", height: "100%", objectFit: "cover", mixBlendMode: "multiply" }} /> : null}
      </div>
    );
  }

  if (mode === "polaroid") {
    return (
      <div
        style={{
          position: "absolute",
          left: x,
          top: y,
          width: w,
          height: h,
          transform: `rotate(${rotate}deg) scale(${(0.86 + 0.14 * pop).toFixed(3)})`,
          opacity: Math.min(1, pop * 1.4),
        }}
      >
        <div style={{ position: "absolute", left: "50%", top: -16, width: 130, height: 34, marginLeft: -65, background: tapeColor, opacity: 0.88, transform: "rotate(-4deg)", boxShadow: "0 4px 10px rgba(0,0,0,0.2)", zIndex: 3 }} />
        <div style={{ width: "100%", height: "100%", background: "#ffffff", border: "5px solid #1a1f28", borderRadius: 8, boxShadow: "12px 14px 0px rgba(15,23,42,0.22)", padding: "12px 12px 46px", boxSizing: "border-box", position: "relative" }}>
          <div style={{ width: "100%", height: "100%", overflow: "hidden", borderRadius: 4, position: "relative" }}>
            {sketchSrc ? <Img src={staticFile(sketchSrc)} style={{ width: "100%", height: "100%", objectFit: "cover" }} /> : null}
            {colorSrc ? <Img src={staticFile(colorSrc)} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover", opacity: colOp }} /> : null}
          </div>
          {caption ? (
            <div style={{ position: "absolute", left: 14, right: 14, bottom: 7, textAlign: "center", fontFamily: pickFont("hand", caption, language), fontSize: 26, color: "#1a1f28", whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis" }}>
              {caption}
            </div>
          ) : null}
        </div>
      </div>
    );
  }

  // Default: sketch_to_color or film_frame (draws ink sketch across canvas, then blooms into real vivid color!)
  return (
    <div
      style={{
        position: "absolute",
        left: x,
        top: y,
        width: w,
        height: h,
        transform: rotate ? `rotate(${rotate}deg)` : undefined,
        border: "5px solid #1a1f28",
        borderRadius: 10,
        boxShadow: "10px 12px 0px rgba(15,23,42,0.18)",
        overflow: "hidden",
        background: "#ffffff",
      }}
    >
      <div style={{ position: "absolute", inset: 0, clipPath: `inset(0 ${(100 - wipe).toFixed(1)}% 0 0)` }}>
        {sketchSrc ? <Img src={staticFile(sketchSrc)} style={{ width: "100%", height: "100%", objectFit: "cover", mixBlendMode: "multiply" }} /> : null}
        {colorSrc ? <Img src={staticFile(colorSrc)} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover", opacity: colOp }} /> : null}
      </div>
      {caption ? (
        <div style={{ position: "absolute", left: 12, bottom: 10, background: "rgba(17,24,39,0.86)", color: "#fef08a", padding: "4px 14px", borderRadius: 6, fontFamily: pickFont("hand", caption, language), fontSize: 24 }}>
          {caption}
        </div>
      ) : null}
    </div>
  );
};

/** Tactile Sticky Note popping onto the board */
export const StickyNote: React.FC<{
  x: number;
  y: number;
  w?: number;
  text: string;
  color?: string;
  start: number;
  rotate?: number;
  language?: string;
}> = ({ x, y, w = 290, text, color = "#FEF08A", start, rotate = -2.5, language = "en" }) => {
  const { s, fps } = useSceneTime();
  if (!text || s < start) return null;
  const pop = spring({ frame: Math.max(0, Math.round((s - start) * fps)), fps, config: { damping: 12, stiffness: 200, mass: 0.6 } });
  return (
    <div
      style={{
        position: "absolute",
        left: x,
        top: y,
        width: w,
        background: color,
        border: "4px solid #1a1f28",
        boxShadow: "8px 10px 0px rgba(15,23,42,0.22)",
        padding: "18px 22px",
        boxSizing: "border-box",
        transform: `rotate(${rotate}deg) scale(${pop.toFixed(3)})`,
        fontFamily: pickFont("brush", text, language),
        fontSize: hasSinhala(text) ? 28 : 34,
        fontWeight: 700,
        lineHeight: 1.16,
        color: "#1a1f28",
      }}
    >
      {text}
    </div>
  );
};

/** Kinetic Animated Counter Badge */
export const CountBadge: React.FC<{
  from?: number;
  to: number;
  prefix?: string;
  suffix?: string;
  label?: string;
  x: number;
  y: number;
  start: number;
  dur?: number;
  color?: string;
  rotate?: number;
  language?: string;
}> = ({ from = 0, to, prefix = "", suffix = "", label = "", x, y, start, dur = 1.2, color = "#d62828", rotate = 2, language = "en" }) => {
  const { s, fps } = useSceneTime();
  if (s < start) return null;
  const pop = spring({ frame: Math.max(0, Math.round((s - start) * fps)), fps, config: { damping: 13, stiffness: 210, mass: 0.65 } });
  const val = Math.round(interpolate(s, [start, start + Math.max(0.3, dur)], [from, to], CLAMP));
  return (
    <div
      style={{
        position: "absolute",
        left: x,
        top: y,
        background: color,
        color: "#ffffff",
        border: "5px solid #1a1f28",
        borderRadius: 18,
        padding: "16px 32px",
        boxShadow: "10px 12px 0px #1a1f28",
        transform: `rotate(${rotate}deg) scale(${pop.toFixed(3)})`,
        textAlign: "center",
      }}
    >
      <div style={{ fontFamily: pickFont("impact", String(val), language), fontSize: 82, lineHeight: 0.96 }}>
        {prefix}{val.toLocaleString("en-US")}{suffix}
      </div>
      {label ? (
        <div style={{ fontFamily: pickFont("hand", label, language), fontSize: 30, marginTop: 6 }}>
          {label}
        </div>
      ) : null}
    </div>
  );
};

/** Expressive Hand-Drawn Character appearing on the board */
export const SketchCharacter: React.FC<{
  pose: CharacterPoseId;
  x: number;
  y: number;
  scale?: number;
  start: number;
  tieColor?: string;
}> = ({ pose, x, y, scale = 1.0, start, tieColor = "#2563EB" }) => {
  const { s, fps } = useSceneTime();
  if (pose === "none" || s < start) return null;
  const pop = spring({ frame: Math.max(0, Math.round((s - start) * fps)), fps, config: { damping: 14, stiffness: 180, mass: 0.7 } });
  return (
    <g transform={`translate(${x}, ${y}) scale(${(scale * pop).toFixed(3)})`}>
      <WhiteboardCharacter pose={pose} tieColor={tieColor} />
    </g>
  );
};

/** Colored Crisp Whiteboard Prop */
export const SketchProp: React.FC<{
  prop: WhiteboardPropId;
  x: number;
  y: number;
  scale?: number;
  start: number;
}> = ({ prop, x, y, scale = 1.0, start }) => {
  const { s, fps } = useSceneTime();
  if (s < start) return null;
  const pop = spring({ frame: Math.max(0, Math.round((s - start) * fps)), fps, config: { damping: 14, stiffness: 180, mass: 0.7 } });
  return (
    <g transform={`translate(${x}, ${y}) scale(${(scale * pop).toFixed(3)})`}>
      <WhiteboardProp prop={prop} />
    </g>
  );
};

/** Smooth Artist Hand gliding between scene drawing waypoints: [timeSec, x, y, inkColor?] */
export const ArtistHand: React.FC<{
  waypoints: [number, number, number, string?][];
}> = ({ waypoints }) => {
  const { s } = useSceneTime();
  if (!Array.isArray(waypoints) || waypoints.length < 2) return null;
  const sorted = [...waypoints].sort((a, b) => a[0] - b[0]);
  const tFirst = sorted[0][0];
  const tLast = sorted[sorted.length - 1][0];
  if (s < tFirst - 0.25 || s > tLast + 0.45) return null;

  let hx = sorted[0][1];
  let hy = sorted[0][2];
  let col = sorted[0][3] || "#1a1f28";
  let op = 1;
  let lifted = false;

  if (s < tFirst) {
    const u = (s - (tFirst - 0.25)) / 0.25;
    hx = sorted[0][1] + (1 - u) * 240;
    hy = sorted[0][2] + (1 - u) * 200;
    op = u;
    lifted = true;
  } else if (s > tLast) {
    const u = (s - tLast) / 0.45;
    hx = sorted[sorted.length - 1][1] + u * 260;
    hy = sorted[sorted.length - 1][2] + u * 220;
    op = 1 - u;
    lifted = true;
  } else {
    for (let i = 0; i < sorted.length - 1; i++) {
      const a = sorted[i];
      const b = sorted[i + 1];
      if (s >= a[0] && s <= b[0]) {
        const span = Math.max(0.01, b[0] - a[0]);
        const u = (s - a[0]) / span;
        hx = a[1] + (b[1] - a[1]) * u + Math.sin(u * Math.PI * 3) * 14;
        hy = a[2] + (b[2] - a[2]) * u + Math.cos(u * Math.PI * 2) * 10;
        col = a[3] || "#1a1f28";
        break;
      }
    }
  }
  return <MarkerHand x={hx} y={hy} inkColor={col} lifted={lifted} opacity={op} />;
};
