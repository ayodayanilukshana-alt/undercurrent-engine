// UNDERCURRENT V5 — Deterministic Senior-Editor Core Primitives
// STRICT RULE: ALL React hooks (useSec, useWorld, useProg) MUST run at the top of every component BEFORE any early `return null`.

import React, { createContext, useContext } from "react";
import {
  AbsoluteFill,
  Easing,
  Img,
  interpolate,
  random,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { WORLDS, WorldId, WorldStyle, getWorld } from "./worlds";

const WorldCtx = createContext<WorldStyle>(WORLDS.vintage_dossier);
export const WorldProvider: React.FC<{ world?: WorldId | string; children: React.ReactNode }> = ({
  world,
  children,
}) => <WorldCtx.Provider value={getWorld(world)}>{children}</WorldCtx.Provider>;
export const useWorld = () => useContext(WorldCtx);

export const V5Fonts: React.FC = () => (
  <style>{`
    @font-face { font-family: 'V5Courier'; src: url('${staticFile("v5/fonts/CourierPrime-Regular.ttf")}') format('truetype'); font-weight: 400; }
    @font-face { font-family: 'V5Courier'; src: url('${staticFile("v5/fonts/CourierPrime-Bold.ttf")}') format('truetype'); font-weight: 700; }
    @font-face { font-family: 'V5Serif'; src: url('${staticFile("v5/fonts/LibreBaskerville-Regular.ttf")}') format('truetype'); font-weight: 400; }
    @font-face { font-family: 'V5Serif'; src: url('${staticFile("v5/fonts/LibreBaskerville-Bold.ttf")}') format('truetype'); font-weight: 700; }
    @font-face { font-family: 'V5Display'; src: url('${staticFile("v5/fonts/Oswald-Bold.ttf")}') format('truetype'); font-weight: 700; }
    @font-face { font-family: 'V5Sinhala'; src: url('${staticFile("v5/fonts/NotoSansSinhala-Bold.ttf")}') format('truetype'); font-weight: 700; }
  `}</style>
);

export const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
export const ease = Easing.bezier(0.22, 1, 0.36, 1);
export const easeInOut = Easing.bezier(0.65, 0, 0.35, 1);

export const useSec = () => {
  const f = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  return {
    f,
    fps,
    s: f / fps,
    durationS: durationInFrames / fps,
    fr: (t: number) => Math.round(t * fps),
  };
};

export const useProg = (t: number, dur: number, e = ease) => {
  const { s } = useSec();
  if (dur <= 0) return s >= t ? 1 : 0;
  return interpolate(s, [t, t + dur], [0, 1], { ...clamp, easing: e });
};

export const usePop = (t: number, damping = 12, stiffness = 220, mass = 0.65) => {
  const { f, fr, fps } = useSec();
  if (f < fr(t)) return 0;
  return spring({ frame: f - fr(t), fps, config: { damping, stiffness, mass } });
};

export const hasSinhala = (txt?: string) => !!txt && /[\u0D80-\u0DFF]/.test(txt);

export const pickFont = (txt: string, role: "display" | "serif" | "mono", W: WorldStyle): string => {
  if (hasSinhala(txt)) return W.font.sinhala;
  return W.font[role];
};

export const safeAsset = (src?: string, fallback = "v5/paper.jpg"): string => {
  if (!src) return staticFile(fallback);
  const cleaned = src.replace(/^\/+/, "");
  if (cleaned.toLowerCase().endsWith(".json")) {
    return staticFile(fallback);
  }
  return staticFile(cleaned);
};

export type K = { t: number; x: number; y: number; s?: number; r?: number; z?: number };

export const kf = (keys: K[], s: number, p: "x" | "y" | "s" | "r" | "z", def = 0): number => {
  if (!keys || keys.length === 0) return def;
  if (keys.length === 1) return keys[0][p] ?? def;
  const sorted = [...keys].sort((a, b) => a.t - b.t);
  const ts: number[] = [];
  const vs: number[] = [];
  for (let i = 0; i < sorted.length; i++) {
    const tv = i > 0 && sorted[i].t <= ts[i - 1] ? ts[i - 1] + 0.001 : sorted[i].t;
    ts.push(tv);
    vs.push(sorted[i][p] ?? def);
  }
  return interpolate(s, ts, vs, { ...clamp, easing: easeInOut });
};

export const WorldCam: React.FC<{ keys: K[]; children: React.ReactNode; maxBlur?: number }> = ({
  keys,
  children,
  maxBlur = 3.6,
}) => {
  const { s, fps } = useSec();
  const W = useWorld();
  const d = 1 / fps;
  const x = kf(keys, s, "x");
  const y = kf(keys, s, "y");
  const z = kf(keys, s, "z", 1);
  const r = kf(keys, s, "r", 0);
  const vx = (x - kf(keys, s - d, "x")) * z;
  const vy = (y - kf(keys, s - d, "y")) * z;
  const vz = Math.abs(z - kf(keys, s - d, "z", 1)) * 1100;
  const blur = Math.min(maxBlur, Math.hypot(vx, vy, vz) / 34);

  const tMax = W.motion.cameraTilt3D;
  const ry = Math.max(-tMax, Math.min(tMax, (vx / 60) * tMax));
  const rx = Math.max(-tMax * 0.7, Math.min(tMax * 0.7, (-vy / 60) * tMax));

  return (
    <AbsoluteFill style={{ overflow: "hidden", perspective: 1850 }}>
      <div
        style={{
          position: "absolute",
          inset: 0,
          transformStyle: "preserve-3d",
          transform: `rotateX(${rx.toFixed(2)}deg) rotateY(${ry.toFixed(2)}deg)`,
        }}
      >
        <div
          style={{
            position: "absolute",
            left: 0,
            top: 0,
            transformOrigin: "0 0",
            transform: `translate(960px,540px) rotate(${r}deg) scale(${z}) translate(${-x}px, ${-y}px)`,
            filter: blur > 0.45 ? `blur(${blur.toFixed(2)}px)` : undefined,
          }}
        >
          {children}
        </div>
      </div>
    </AbsoluteFill>
  );
};

export const WorldSurface: React.FC<{ minX: number; minY: number; width: number; height: number }> = ({
  minX,
  minY,
  width,
  height,
}) => {
  const W = useWorld();
  return (
    <div
      style={{
        position: "absolute",
        left: minX - 2000,
        top: minY - 2000,
        width: width + 4000,
        height: height + 4000,
        background: W.color.bg,
      }}
    >
      <Img
        src={staticFile("v5/desk.jpg")}
        style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover" }}
      />
      {W.surface.grid ? (
        <div
          style={{
            position: "absolute",
            inset: 0,
            backgroundImage: `linear-gradient(${W.surface.gridColor} 1.5px, transparent 1.5px), linear-gradient(90deg, ${W.surface.gridColor} 1.5px, transparent 1.5px)`,
            backgroundSize: `${W.surface.gridSize}px ${W.surface.gridSize}px`,
          }}
        />
      ) : null}
    </div>
  );
};

export const Gate: React.FC<{ shakes?: number[]; children: React.ReactNode }> = ({
  shakes = [],
  children,
}) => {
  const { f, s } = useSec();
  let dx = (random(`wx${f}`) - 0.5) * 1.1;
  let dy = (random(`wy${f}`) - 0.5) * 1.1;
  for (const t of shakes) {
    const k = interpolate(s, [t, t + 0.45], [1, 0], clamp);
    if (s >= t && k > 0) {
      dx += Math.sin(f * 2.3) * 13 * k * k;
      dy += Math.cos(f * 2.9) * 9 * k * k;
    }
  }
  return <AbsoluteFill style={{ transform: `translate(${dx}px, ${dy}px)` }}>{children}</AbsoluteFill>;
};

export const FilmAndLightingLayer: React.FC = () => {
  const { f } = useSec();
  const W = useWorld();
  const flick = W.surface.warmFlicker ? 1 + (random(`fl${f}`) - 0.5) * 0.045 : 1;
  const dust = W.surface.dust
    ? Array.from({ length: 3 }, (_, i) => ({
        on: random(`d${f}${i}`) > 0.75,
        x: random(`dx${f}${i}`) * 1920,
        y: random(`dy${f}${i}`) * 1080,
        r: 1 + random(`dr${f}${i}`) * 2.2,
      }))
    : [];

  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      {W.surface.diagonalBeam ? (
        <AbsoluteFill
          style={{
            background: `linear-gradient(128deg, rgba(${W.surface.spotlightColor},${(W.surface.spotlightOpacity * 0.85).toFixed(3)}) 0%, rgba(${W.surface.spotlightColor},0.02) 48%, rgba(0,0,0,0) 76%)`,
            mixBlendMode: "screen",
          }}
        />
      ) : null}
      {W.surface.spotlight ? (
        <AbsoluteFill
          style={{
            background: `radial-gradient(ellipse 62% 54% at 50% 34%, rgba(${W.surface.spotlightColor},${W.surface.spotlightOpacity}) 0%, rgba(0,0,0,0) 74%)`,
            mixBlendMode: "screen",
          }}
        />
      ) : null}
      <AbsoluteFill
        style={{
          background: `radial-gradient(ellipse 74% 70% at 50% 48%, rgba(0,0,0,0) 34%, rgba(0,0,0,${W.surface.vignette}) 100%)`,
        }}
      />
      <Img
        src={staticFile(`v5/grain${f % 4}.png`)}
        style={{
          position: "absolute",
          inset: 0,
          width: "100%",
          height: "100%",
          mixBlendMode: "overlay",
          opacity: W.surface.grainOpacity,
        }}
      />
      {W.surface.warmFlicker ? (
        <AbsoluteFill style={{ background: `rgba(255,236,200,${(flick - 1) * 0.55 + 0.01})` }} />
      ) : null}
      {W.surface.dust ? (
        <svg width={1920} height={1080} style={{ position: "absolute" }}>
          {dust.map((d, i) =>
            d.on ? <circle key={i} cx={d.x} cy={d.y} r={d.r} fill="rgba(235,225,200,0.3)" /> : null
          )}
        </svg>
      ) : null}
    </AbsoluteFill>
  );
};

export const BurnFlash: React.FC<{ t: number; dur?: number; color?: string }> = ({
  t,
  dur = 0.36,
  color = "255,226,180",
}) => {
  const { s } = useSec();
  const o = interpolate(s, [t - dur * 0.4, t, t + dur], [0, 0.85, 0], clamp);
  if (o <= 0) return null;
  return (
    <AbsoluteFill
      style={{
        background: `radial-gradient(ellipse at 50% 50%, rgba(${color},${o}) 0%, rgba(${color},${o * 0.45}) 52%, rgba(0,0,0,0) 100%)`,
        mixBlendMode: "screen",
        pointerEvents: "none",
      }}
    />
  );
};

export const Pin: React.FC<{ x: number; y: number }> = ({ x, y }) => {
  const W = useWorld();
  return (
    <div
      style={{
        position: "absolute",
        left: x - 9,
        top: y - 9,
        width: 18,
        height: 18,
        borderRadius: "50%",
        background: `radial-gradient(circle at 35% 35%, #ffffff, ${W.color.accent} 55%, #2b080a)`,
        boxShadow: "2px 5px 6px rgba(0,0,0,0.65)",
      }}
    />
  );
};

/** Translucent textured masking tape strip (signature MagnatesMedia / Dark Money style!) */
export const TapeStrip: React.FC<{
  x: number;
  y: number;
  w?: number;
  h?: number;
  rot?: number;
  color?: string;
}> = ({ x, y, w = 160, h = 42, rot = -6, color }) => {
  const W = useWorld();
  const c = color ?? (W.surface.hardware === "tape_green" ? "rgba(25,201,100,0.72)" : `rgba(${W.color.accentRgb},0.72)`);
  return (
    <div
      style={{
        position: "absolute",
        left: x - w / 2,
        top: y - h / 2,
        width: w,
        height: h,
        transform: `rotate(${rot}deg)`,
        background: c,
        boxShadow: "0 4px 12px rgba(0,0,0,0.35)",
        borderLeft: "2px dashed rgba(255,255,255,0.22)",
        borderRight: "2px dashed rgba(255,255,255,0.22)",
        mixBlendMode: "screen",
        pointerEvents: "none",
      }}
    />
  );
};

export const printBox = (w: number, aspect: number, borderRatio = 0.042) => {
  const safeA = aspect > 0.25 && aspect < 4.5 ? aspect : 1.333;
  const b = w * borderRatio;
  return { b, W: w + 2 * b, H: w / safeA + 2.3 * b };
};

export const WPrint: React.FC<{
  src: string;
  aspect: number;
  w: number;
  keys: K[];
  t0: number;
  from?: [number, number, number];
  caption?: string;
  children?: React.ReactNode;
}> = ({ src, aspect, w, keys, t0, from = [0, -90, 7], caption, children }) => {
  const { f, s, fr, fps } = useSec();
  const W = useWorld();
  if (f < fr(t0)) return null;
  const p = spring({ frame: f - fr(t0), fps, config: W.motion.spring });
  const safeA = aspect > 0.25 && aspect < 4.5 ? aspect : 1.333;
  const { b, W: boxW, H: boxH } = printBox(w, safeA);
  const x = kf(keys, s, "x") + (1 - p) * from[0];
  const y = kf(keys, s, "y") + (1 - p) * from[1];
  const sc = kf(keys, s, "s", 1) * (1 + 0.22 * (1 - p));
  const r = kf(keys, s, "r", 0) + (1 - p) * from[2];
  const lift = 1 - p;

  return (
    <div
      style={{
        position: "absolute",
        left: x - boxW / 2,
        top: y - boxH / 2,
        width: boxW,
        height: boxH,
        transform: `rotate(${r}deg) scale(${sc})`,
        opacity: Math.min(1, p * 2.5),
        padding: b,
        paddingBottom: b * 1.3,
        boxSizing: "border-box",
        background: W.color.paperEdge,
        boxShadow: `0 ${22 + 44 * lift}px ${48 + 56 * lift}px rgba(0,0,0,${0.68 - 0.15 * lift}), 0 4px 10px rgba(0,0,0,0.52)`,
      }}
    >
      <Img
        src={staticFile("v5/paper.jpg")}
        style={{ position: "absolute", inset: 0, width: "100%", height: "100%", opacity: 0.42, mixBlendMode: "multiply" }}
      />
      <Img
        src={safeAsset(src)}
        style={{ position: "relative", width: w, height: w / safeA, objectFit: "cover", display: "block", filter: "contrast(1.06)" }}
      />
      <div style={{ position: "absolute", inset: b, boxShadow: "inset 0 0 40px rgba(30,20,12,0.38)", pointerEvents: "none" }} />
      {caption ? (
        <div
          style={{
            position: "absolute",
            left: b,
            right: b,
            bottom: b * 0.22,
            fontFamily: pickFont(caption, "mono", W),
            fontSize: Math.max(13, Math.round(w * 0.022)),
            color: W.color.inkSoft,
            letterSpacing: "0.05em",
            textTransform: "uppercase",
            whiteSpace: "nowrap",
            overflow: "hidden",
            textOverflow: "ellipsis",
          }}
        >
          {caption}
        </div>
      ) : null}
      {W.surface.hardware === "pin" ? <Pin x={boxW / 2} y={b * 0.5} /> : null}
      {W.surface.hardware === "tape_green" || W.surface.hardware === "tape_red" ? (
        <TapeStrip x={boxW / 2} y={4} w={Math.round(w * 0.24)} h={34} rot={-3} />
      ) : null}
      {children}
    </div>
  );
};

export const pinAt = (w: number, aspect: number, keys: K[], s: number): [number, number] => {
  const { b, H } = printBox(w, aspect);
  const sc = kf(keys, s, "s", 1);
  const r = (kf(keys, s, "r", 0) * Math.PI) / 180;
  const oy = (-H / 2 + b * 0.5) * sc;
  return [kf(keys, s, "x") - oy * Math.sin(r), kf(keys, s, "y") + oy * Math.cos(r)];
};

export const TypeLabel: React.FC<{
  text: string;
  t: number;
  cps?: number;
  size?: number;
  style?: React.CSSProperties;
  bar?: boolean;
  accent?: boolean;
}> = ({ text, t, cps = 24, size = 24, style, bar = true, accent = false }) => {
  const { s } = useSec();
  const W = useWorld();
  if (s < t || !text) return null;
  const n = Math.min(text.length, Math.floor((s - t) * cps) + 1);
  const done = n >= text.length;
  const cur = !done || s - t - text.length / cps < 0.5 ? (Math.floor(s * 4) % 2 === 0 || !done ? "_" : "\u00A0") : "";
  const bg = bar ? (accent ? W.color.accent : W.color.tape) : "transparent";
  const fg = bar ? W.color.tapeText : W.color.title;
  return (
    <div
      style={{
        position: "absolute",
        fontFamily: pickFont(text, "mono", W),
        fontWeight: 700,
        fontSize: size,
        letterSpacing: hasSinhala(text) ? "0.02em" : "0.08em",
        color: fg,
        background: bg,
        padding: bar ? `${Math.round(size * 0.2)}px ${Math.round(size * 0.46)}px` : 0,
        whiteSpace: "pre",
        lineHeight: 1.18,
        boxShadow: bar ? "0 4px 12px rgba(0,0,0,0.55)" : undefined,
        ...style,
      }}
    >
      {text.slice(0, n)}
      <span>{cur}</span>
    </div>
  );
};

export const Roll: React.FC<{
  from: number;
  to: number;
  t: number;
  t2: number;
  prefix?: string;
  suffix?: string;
  comma?: boolean;
}> = ({ from, to, t, t2, prefix = "", suffix = "", comma = false }) => {
  const { s } = useSec();
  const v = Math.round(interpolate(s, [t, Math.max(t + 0.1, t2)], [from, to], { ...clamp, easing: Easing.out(Easing.quad) }));
  const land = interpolate(s, [t2, t2 + 0.24], [1.09, 1], clamp);
  const txt = comma ? v.toLocaleString("en-US") : String(v);
  return (
    <span style={{ display: "inline-block", transform: `scale(${s >= t2 ? land : 1})` }}>
      {prefix}
      {txt}
      {suffix}
    </span>
  );
};

export const wobblyEllipse = (cx: number, cy: number, rx: number, ry: number, seed = 1) => {
  const pts: string[] = [];
  const N = 60;
  for (let i = 0; i <= N; i++) {
    const a = -2.2 + (i / N) * Math.PI * 2.12;
    const w = 1 + 0.032 * Math.sin(a * 3 + seed) + 0.018 * Math.sin(a * 7 + seed * 2);
    const drift = 1 + (i / N) * 0.045;
    pts.push(`${(cx + Math.cos(a) * rx * w * drift).toFixed(1)},${(cy + Math.sin(a) * ry * w).toFixed(1)}`);
  }
  return "M" + pts.join("L");
};

export const PenPath: React.FC<{ d: string; t: number; dur: number; width?: number; color?: string }> = ({
  d,
  t,
  dur,
  width = 5,
  color,
}) => {
  const W = useWorld();
  const p = useProg(t, dur, Easing.inOut(Easing.quad));
  if (p <= 0) return null;
  return (
    <path
      d={d}
      pathLength={1}
      strokeDasharray="1 1"
      strokeDashoffset={1 - p}
      fill="none"
      stroke={color ?? W.color.accent}
      strokeWidth={width}
      strokeLinecap="round"
      strokeLinejoin="round"
    />
  );
};

export const StringLine: React.FC<{ a: [number, number]; b: [number, number]; t: number; dur: number; sag?: number }> = ({
  a,
  b,
  t,
  dur,
  sag = 65,
}) => {
  const W = useWorld();
  const p = useProg(t, dur, Easing.out(Easing.cubic));
  const { s } = useSec();
  if (p <= 0) return null;
  const sway = Math.sin((s - t) * 7) * 9 * interpolate(s, [t + dur, t + dur + 0.9], [1, 0], clamp);
  const c: [number, number] = [(a[0] + b[0]) / 2, Math.max(a[1], b[1]) + sag + sway];
  const d = `M${a[0]},${a[1]} Q${c[0]},${c[1]} ${b[0]},${b[1]}`;
  return (
    <g>
      <path d={d} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - p} fill="none" stroke="rgba(0,0,0,0.45)" strokeWidth={4} transform="translate(3,6)" />
      <path d={d} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - p} fill="none" stroke={W.color.accent} strokeWidth={3.5} />
    </g>
  );
};

export const Stamp: React.FC<{ text: string; t: number; x: number; y: number; rot?: number; size?: number }> = ({
  text,
  t,
  x,
  y,
  rot = -8,
  size = 54,
}) => {
  const { f, fr, fps } = useSec();
  const W = useWorld();
  if (f < fr(t) || !text) return null;
  const p = spring({ frame: f - fr(t), fps, config: { damping: 14, stiffness: 420, mass: 0.5 } });
  const sc = interpolate(p, [0, 1], [2.15, 1]);
  const op = interpolate(p, [0, 0.4], [0, 0.95], clamp);
  return (
    <div
      style={{
        position: "absolute",
        left: x,
        top: y,
        transform: `translate(-50%,-50%) rotate(${rot}deg) scale(${sc})`,
        opacity: op,
        border: `6px solid ${W.color.accent}`,
        outline: `2px solid ${W.color.accent}`,
        outlineOffset: 5,
        color: W.color.accent,
        background: "rgba(10,10,12,0.58)",
        fontFamily: pickFont(text, "mono", W),
        fontWeight: 700,
        fontSize: size,
        letterSpacing: hasSinhala(text) ? "0.02em" : "0.12em",
        padding: "8px 24px",
        whiteSpace: "nowrap",
        boxShadow: "0 10px 28px rgba(0,0,0,0.5)",
      }}
    >
      {text}
    </div>
  );
};
