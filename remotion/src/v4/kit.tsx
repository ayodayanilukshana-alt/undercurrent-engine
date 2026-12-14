// UNDERCURRENT V4 — Senior-Editor World Toolkit
// Pure deterministic Remotion functions (useCurrentFrame / interpolate / spring).
// Combines VintageDossier continuous world choreography + Kreelux 3D spotlight/look discipline
// + non-war animated 2D documentary motion primitives (schematics, envelopes, currency, inline documents, B-roll).

import React, { createContext, useContext } from "react";
import {
  AbsoluteFill,
  Easing,
  Img,
  OffthreadVideo,
  interpolate,
  random,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { LOOKS, LookId, LookSpec, getLook } from "./looks";

const LookCtx = createContext<LookSpec>(LOOKS.vintage_dossier);
export const LookProvider: React.FC<{ look?: LookId | string; children: React.ReactNode }> = ({
  look,
  children,
}) => <LookCtx.Provider value={getLook(look)}>{children}</LookCtx.Provider>;
export const useLook = () => useContext(LookCtx);

export const V4Fonts: React.FC = () => (
  <style>{`
    @font-face { font-family: 'V4Courier'; src: url('${staticFile("v4/fonts/CourierPrime-Regular.ttf")}') format('truetype'); font-weight: 400; font-style: normal; }
    @font-face { font-family: 'V4Courier'; src: url('${staticFile("v4/fonts/CourierPrime-Bold.ttf")}') format('truetype'); font-weight: 700; font-style: normal; }
    @font-face { font-family: 'V4Serif'; src: url('${staticFile("v4/fonts/LibreBaskerville-Regular.ttf")}') format('truetype'); font-weight: 400; font-style: normal; }
    @font-face { font-family: 'V4Serif'; src: url('${staticFile("v4/fonts/LibreBaskerville-Bold.ttf")}') format('truetype'); font-weight: 700; font-style: normal; }
    @font-face { font-family: 'V4Display'; src: url('${staticFile("v4/fonts/Oswald-Bold.ttf")}') format('truetype'); font-weight: 700; font-style: normal; }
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

export const monoW = (n: number, size: number) => n * 0.64 * size;

export const safeAsset = (src: string, fallback = "v4/paper.jpg"): string => {
  if (!src) return staticFile(fallback);
  const cleaned = src.replace(/^\/+/, "");
  if (cleaned.toLowerCase().endsWith(".json")) {
    return staticFile(cleaned.slice(0, -5) + ".png");
  }
  return staticFile(cleaned);
};

export type K = { t: number; x: number; y: number; s?: number; r?: number; z?: number };

export const kf = (
  keys: K[],
  s: number,
  p: "x" | "y" | "s" | "r" | "z",
  def = 0
): number => {
  if (!keys || keys.length === 0) return def;
  if (keys.length === 1) return keys[0][p] ?? def;
  const sorted = [...keys].sort((a, b) => a.t - b.t);
  const ts: number[] = [];
  const vs: number[] = [];
  for (let i = 0; i < sorted.length; i++) {
    const tVal = i > 0 && sorted[i].t <= ts[i - 1] ? ts[i - 1] + 0.001 : sorted[i].t;
    ts.push(tVal);
    vs.push(sorted[i][p] ?? def);
  }
  return interpolate(s, ts, vs, { ...clamp, easing: easeInOut });
};

export const WorldCam: React.FC<{
  keys: K[];
  children: React.ReactNode;
  maxBlur?: number;
}> = ({ keys, children, maxBlur = 3.5 }) => {
  const { s, fps } = useSec();
  const L = useLook();
  const d = 1 / fps;
  const x = kf(keys, s, "x");
  const y = kf(keys, s, "y");
  const z = kf(keys, s, "z", 1);
  const r = kf(keys, s, "r", 0);
  const vx = (x - kf(keys, s - d, "x")) * z;
  const vy = (y - kf(keys, s - d, "y")) * z;
  const vz = Math.abs(z - kf(keys, s - d, "z", 1)) * 1100;
  const speed = Math.hypot(vx, vy, vz);
  const blur = Math.min(maxBlur, speed / 34);

  const tiltMax = L.motion.cameraTilt3D;
  const ry = Math.max(-tiltMax, Math.min(tiltMax, (vx / 60) * tiltMax));
  const rx = Math.max(-tiltMax * 0.7, Math.min(tiltMax * 0.7, (-vy / 60) * tiltMax));

  return (
    <AbsoluteFill style={{ overflow: "hidden", perspective: 1800 }}>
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

export const WorldDesk: React.FC<{ w: number; h: number }> = ({ w, h }) => {
  const L = useLook();
  return (
    <div
      style={{
        position: "absolute",
        left: -1800,
        top: -1800,
        width: w + 3600,
        height: h + 3600,
        background: L.color.desk,
      }}
    >
      <Img
        src={staticFile("v4/desk.jpg")}
        style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover" }}
      />
      {L.lighting.floorGrid ? (
        <div
          style={{
            position: "absolute",
            inset: 0,
            backgroundImage: `linear-gradient(${L.lighting.gridColor} 1px, transparent 1px), linear-gradient(90deg, ${L.lighting.gridColor} 1px, transparent 1px)`,
            backgroundSize: "120px 120px",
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

export const FilmLayer: React.FC<{ vignette?: number }> = ({ vignette }) => {
  const { f } = useSec();
  const L = useLook();
  const vig = vignette ?? L.lighting.vignette;
  const flick = L.lighting.warmFlicker ? 1 + (random(`fl${f}`) - 0.5) * 0.045 : 1;
  const dust = L.lighting.dust
    ? Array.from({ length: 3 }, (_, i) => ({
        on: random(`d${f}${i}`) > 0.74,
        x: random(`dx${f}${i}`) * 1920,
        y: random(`dy${f}${i}`) * 1080,
        r: 1 + random(`dr${f}${i}`) * 2.2,
      }))
    : [];
  const scratch =
    L.lighting.dust && random(`sc${Math.floor(f / 3)}`) > 0.88
      ? random(`sx${Math.floor(f / 3)}`) * 1920
      : -20;

  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      {L.lighting.spotlight ? (
        <AbsoluteFill
          style={{
            background: `radial-gradient(ellipse 58% 54% at 50% 34%, rgba(${L.lighting.spotlightColor},${L.lighting.spotlightOpacity}) 0%, rgba(0,0,0,0) 72%)`,
            mixBlendMode: "screen",
          }}
        />
      ) : null}
      <AbsoluteFill
        style={{
          background: `radial-gradient(ellipse 74% 70% at 50% 48%, rgba(0,0,0,0) 36%, rgba(0,0,0,${vig}) 100%)`,
        }}
      />
      <Img
        src={staticFile(`v4/grain${f % 4}.png`)}
        style={{
          position: "absolute",
          inset: 0,
          width: "100%",
          height: "100%",
          mixBlendMode: "overlay",
          opacity: L.lighting.grainOpacity,
        }}
      />
      {L.lighting.warmFlicker ? (
        <AbsoluteFill style={{ background: `rgba(255,236,200,${(flick - 1) * 0.55 + 0.01})` }} />
      ) : null}
      {L.lighting.dust ? (
        <svg width={1920} height={1080} style={{ position: "absolute" }}>
          {dust.map((d, i) =>
            d.on ? <circle key={i} cx={d.x} cy={d.y} r={d.r} fill="rgba(235,225,200,0.32)" /> : null
          )}
          <line
            x1={scratch}
            y1={0}
            x2={scratch + 3}
            y2={1080}
            stroke="rgba(230,220,195,0.09)"
            strokeWidth={1.4}
          />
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
  return o > 0 ? (
    <AbsoluteFill
      style={{
        background: `radial-gradient(ellipse at 45% 50%, rgba(${color},${o}) 0%, rgba(${color},${o * 0.45}) 52%, rgba(0,0,0,0) 100%)`,
        mixBlendMode: "screen",
        pointerEvents: "none",
      }}
    />
  ) : null;
};

export const Shutter: React.FC<{ t: number }> = ({ t }) => {
  const { s } = useSec();
  return s >= t - 0.06 && s < t + 0.04 ? (
    <AbsoluteFill style={{ background: "#000", pointerEvents: "none" }} />
  ) : null;
};

export const printBox = (w: number, aspect: number, borderRatio = 0.045) => {
  const safeAspect = aspect > 0.2 && aspect < 5 ? aspect : 1.333;
  const b = w * borderRatio;
  return { b, W: w + 2 * b, H: w / safeAspect + 2.3 * b };
};

export const Pin: React.FC<{ x: number; y: number }> = ({ x, y }) => {
  const L = useLook();
  const r = L.shape.pin;
  return (
    <div
      style={{
        position: "absolute",
        left: x - r,
        top: y - r,
        width: r * 2,
        height: r * 2,
        borderRadius: "50%",
        background: `radial-gradient(circle at 35% 35%, #f07a74, ${L.color.accent} 55%, #4a0e10)`,
        boxShadow: "2px 5px 6px rgba(0,0,0,0.62)",
      }}
    />
  );
};

export const WPrint: React.FC<{
  src: string;
  aspect: number;
  w: number;
  keys: K[];
  t0: number;
  from?: [number, number, number];
  pin?: boolean;
  caption?: string;
  children?: React.ReactNode;
}> = ({ src, aspect, w, keys, t0, from = [0, -90, 7], pin = true, caption, children }) => {
  const { f, s, fr, fps } = useSec();
  const L = useLook();
  if (f < fr(t0)) return null;
  const p = spring({ frame: f - fr(t0), fps, config: L.motion.printIn });
  const safeAspect = aspect > 0.2 && aspect < 5 ? aspect : 1.333;
  const { b, W, H } = printBox(w, safeAspect, L.shape.printBorder);
  const x = kf(keys, s, "x") + (1 - p) * from[0];
  const y = kf(keys, s, "y") + (1 - p) * from[1];
  const sc = kf(keys, s, "s", 1) * (1 + 0.24 * (1 - p));
  const r = kf(keys, s, "r", 0) + (1 - p) * from[2];
  const lift = 1 - p;

  return (
    <div
      style={{
        position: "absolute",
        left: x - W / 2,
        top: y - H / 2,
        width: W,
        height: H,
        transform: `rotate(${r}deg) scale(${sc})`,
        opacity: Math.min(1, p * 2.5),
        padding: b,
        paddingBottom: b * 1.3,
        boxSizing: "border-box",
        background: L.color.paperEdge,
        boxShadow: `0 ${20 + 48 * lift}px ${44 + 60 * lift}px rgba(0,0,0,${0.62 - 0.16 * lift}), 0 4px 10px rgba(0,0,0,0.52)`,
      }}
    >
      <Img
        src={staticFile("v4/paper.jpg")}
        style={{
          position: "absolute",
          inset: 0,
          width: "100%",
          height: "100%",
          opacity: L.shape.paperMultiply,
          mixBlendMode: "multiply",
        }}
      />
      <Img
        src={safeAsset(src)}
        style={{
          position: "relative",
          width: w,
          height: w / safeAspect,
          objectFit: "cover",
          display: "block",
          filter: "contrast(1.06)",
        }}
      />
      <div
        style={{
          position: "absolute",
          inset: b,
          boxShadow: "inset 0 0 44px rgba(50,35,18,0.45)",
          pointerEvents: "none",
        }}
      />
      {caption ? (
        <div
          style={{
            position: "absolute",
            left: b,
            right: b,
            bottom: b * 0.22,
            fontFamily: L.font.mono,
            fontSize: Math.max(13, Math.round(w * 0.022)),
            color: L.color.inkSoft,
            letterSpacing: "0.06em",
            textTransform: "uppercase",
            whiteSpace: "nowrap",
            overflow: "hidden",
            textOverflow: "ellipsis",
          }}
        >
          {caption}
        </div>
      ) : null}
      {pin ? <Pin x={W / 2} y={b * 0.5} /> : null}
      {children}
    </div>
  );
};

export const pinAt = (
  w: number,
  aspect: number,
  keys: K[],
  s: number,
  borderRatio = 0.045
): [number, number] => {
  const { b, H } = printBox(w, aspect, borderRatio);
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
}> = ({ text, t, cps = 22, size = 26, style, bar = true, accent = false }) => {
  const { s } = useSec();
  const L = useLook();
  if (s < t) return null;
  const n = Math.min(text.length, Math.floor((s - t) * cps) + 1);
  const done = n >= text.length;
  const cur =
    !done || s - t - text.length / cps < 0.55
      ? Math.floor(s * 4) % 2 === 0 || !done
        ? "_"
        : "\u00A0"
      : "";
  const bg = bar ? (accent ? L.color.accent : L.color.tape) : "transparent";
  const fg = bar ? L.color.tapeText : L.color.title;
  return (
    <div
      style={{
        position: "absolute",
        fontFamily: L.font.mono,
        fontWeight: 700,
        fontSize: size,
        letterSpacing: "0.08em",
        color: fg,
        background: bg,
        padding: bar ? `${Math.round(size * 0.2)}px ${Math.round(size * 0.48)}px` : 0,
        whiteSpace: "pre",
        lineHeight: 1.15,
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
  const v = Math.round(
    interpolate(s, [t, t2], [from, to], { ...clamp, easing: Easing.out(Easing.quad) })
  );
  const land = interpolate(s, [t2, t2 + 0.24], [1.08, 1], clamp);
  const txt = comma ? v.toLocaleString("en-US") : String(v);
  return (
    <span style={{ display: "inline-block", transform: `scale(${s >= t2 ? land : 1})` }}>
      {prefix}
      {txt}
      {suffix}
    </span>
  );
};

export const DateTitlePlate: React.FC<{
  x: number;
  y: number;
  eyebrow: string;
  tEyebrow: number;
  yearFrom: number;
  yearTo: number;
  tYear: number;
  tYearEnd: number;
  subtitle?: string;
  tSubtitle?: number;
}> = ({ x, y, eyebrow, tEyebrow, yearFrom, yearTo, tYear, tYearEnd, subtitle, tSubtitle }) => {
  const { s } = useSec();
  const L = useLook();
  const rule = useProg(tYear, 0.48);
  const dot = interpolate(s, [tYearEnd, tYearEnd + 0.12], [0, 1], clamp);
  const yOp = interpolate(s, [tYear - 0.05, tYear + 0.14], [0, 1], clamp);

  return (
    <div style={{ position: "absolute", left: x - 960, top: y - 540, width: 1920, height: 1080 }}>
      <TypeLabel
        text={eyebrow}
        t={tEyebrow}
        cps={18}
        size={32}
        bar={false}
        style={{
          color: L.color.title,
          left: 960 - monoW(eyebrow.length, 32) / 2,
          top: 370,
          letterSpacing: "0.14em",
        }}
      />
      <div
        style={{
          position: "absolute",
          left: 0,
          width: 1920,
          top: 430,
          textAlign: "center",
          fontFamily: L.font.serif,
          fontWeight: 700,
          fontSize: 184,
          color: L.color.title,
          opacity: yOp,
          textShadow: "0 8px 34px rgba(0,0,0,0.68)",
        }}
      >
        <Roll from={yearFrom} to={yearTo} t={tYear} t2={tYearEnd} />
        <span style={{ color: L.color.accent, opacity: dot }}>.</span>
      </div>
      <div
        style={{
          position: "absolute",
          top: 540,
          left: 960 - 275 - 260 * rule,
          width: 260 * rule,
          height: 2,
          background: "rgba(239,230,210,0.55)",
        }}
      />
      <div
        style={{
          position: "absolute",
          top: 540,
          left: 960 + 275,
          width: 260 * rule,
          height: 2,
          background: "rgba(239,230,210,0.55)",
        }}
      />
      {subtitle ? (
        <TypeLabel
          text={subtitle}
          t={tSubtitle ?? tYearEnd + 0.15}
          cps={26}
          size={24}
          accent
          style={{
            left: 960 - (monoW(subtitle.length, 24) + 28) / 2,
            top: 665,
          }}
        />
      ) : null}
    </div>
  );
};

export const wobblyEllipse = (cx: number, cy: number, rx: number, ry: number, seed = 1) => {
  const pts: string[] = [];
  const N = 60;
  for (let i = 0; i <= N; i++) {
    const a = -2.2 + (i / N) * Math.PI * 2.12;
    const w = 1 + 0.032 * Math.sin(a * 3 + seed) + 0.018 * Math.sin(a * 7 + seed * 2);
    const drift = 1 + (i / N) * 0.045;
    pts.push(
      `${(cx + Math.cos(a) * rx * w * drift).toFixed(1)},${(cy + Math.sin(a) * ry * w).toFixed(1)}`
    );
  }
  return "M" + pts.join("L");
};

export const PenPath: React.FC<{
  d: string;
  t: number;
  dur: number;
  width?: number;
  color?: string;
}> = ({ d, t, dur, width = 5, color }) => {
  const L = useLook();
  const p = useProg(t, dur, Easing.inOut(Easing.quad));
  if (p <= 0) return null;
  return (
    <path
      d={d}
      pathLength={1}
      strokeDasharray="1 1"
      strokeDashoffset={1 - p}
      fill="none"
      stroke={color ?? L.color.accent}
      strokeWidth={width}
      strokeLinecap="round"
      strokeLinejoin="round"
      style={{ filter: "drop-shadow(0 1px 2px rgba(0,0,0,0.45))" }}
    />
  );
};

export const StringLine: React.FC<{
  a: [number, number];
  b: [number, number];
  t: number;
  dur: number;
  sag?: number;
}> = ({ a, b, t, dur, sag = 70 }) => {
  const L = useLook();
  const p = useProg(t, dur, Easing.out(Easing.cubic));
  const { s } = useSec();
  if (p <= 0) return null;
  const sway = Math.sin((s - t) * 7) * 9 * interpolate(s, [t + dur, t + dur + 0.9], [1, 0], clamp);
  const c: [number, number] = [(a[0] + b[0]) / 2, Math.max(a[1], b[1]) + sag + sway];
  const d = `M${a[0]},${a[1]} Q${c[0]},${c[1]} ${b[0]},${b[1]}`;
  return (
    <g>
      <path d={d} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - p} fill="none" stroke="rgba(0,0,0,0.45)" strokeWidth={4} transform="translate(3,6)" />
      <path d={d} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - p} fill="none" stroke={L.color.accent} strokeWidth={3.4} />
    </g>
  );
};

export const Stamp: React.FC<{
  text: string;
  t: number;
  x: number;
  y: number;
  rot?: number;
  size?: number;
}> = ({ text, t, x, y, rot = -8, size = 58 }) => {
  const { f, fr, fps } = useSec();
  const L = useLook();
  if (f < fr(t)) return null;
  const p = spring({ frame: f - fr(t), fps, config: { damping: 14, stiffness: 420, mass: 0.5 } });
  const sc = interpolate(p, [0, 1], [2.15, 1]);
  const op = interpolate(p, [0, 0.4], [0, 0.94], clamp);
  return (
    <div
      style={{
        position: "absolute",
        left: x,
        top: y,
        transform: `translate(-50%,-50%) rotate(${rot}deg) scale(${sc})`,
        opacity: op,
        border: `6px solid ${L.color.accent}`,
        outline: `2px solid ${L.color.accent}`,
        outlineOffset: 5,
        color: L.color.accent,
        background: "rgba(15,12,10,0.48)",
        fontFamily: L.font.mono,
        fontWeight: 700,
        fontSize: size,
        letterSpacing: "0.12em",
        padding: "8px 24px",
        whiteSpace: "nowrap",
        boxShadow: "0 10px 26px rgba(0,0,0,0.45)",
      }}
    >
      {text}
    </div>
  );
};

export const EvidenceDocCard: React.FC<{
  x: number;
  y: number;
  w?: number;
  rot?: number;
  t0: number;
  header: string;
  dateLabel: string;
  segments: { text: string; highlightAt?: number }[];
  stampText?: string;
  tStamp?: number;
}> = ({ x, y, w = 860, rot = -1.2, t0, header, dateLabel, segments, stampText, tStamp }) => {
  const { f, s, fr, fps } = useSec();
  const L = useLook();
  if (f < fr(t0)) return null;
  const p = spring({ frame: f - fr(t0), fps, config: L.motion.printIn });
  const ty = (1 - p) * 140;
  const sc = 1 + (1 - p) * 0.14;

  return (
    <div
      style={{
        position: "absolute",
        left: x - w / 2,
        top: y - 260,
        width: w,
        padding: "44px 52px 52px",
        boxSizing: "border-box",
        background: L.color.paperEdge,
        boxShadow: L.shape.shadow,
        transform: `translate(0px, ${ty}px) rotate(${rot}deg) scale(${sc})`,
        opacity: Math.min(1, p * 2.5),
        borderTop: `8px solid ${L.color.accent}`,
      }}
    >
      <Img
        src={staticFile("v4/paper.jpg")}
        style={{ position: "absolute", inset: 0, width: "100%", height: "100%", opacity: 0.45, mixBlendMode: "multiply", pointerEvents: "none" }}
      />
      <div
        style={{
          position: "relative",
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          borderBottom: "2px solid rgba(30,24,18,0.28)",
          paddingBottom: 14,
          marginBottom: 26,
          fontFamily: L.font.mono,
          fontSize: 20,
          fontWeight: 700,
          color: L.color.accent,
          letterSpacing: "0.1em",
        }}
      >
        <span>{header}</span>
        <span style={{ color: L.color.inkSoft }}>{dateLabel}</span>
      </div>
      <div style={{ position: "relative", fontFamily: L.font.serif, fontSize: 34, lineHeight: 1.55, color: L.color.ink }}>
        {segments.map((seg, i) => {
          if (seg.highlightAt === undefined) {
            return <span key={i}>{seg.text}</span>;
          }
          const hp = interpolate(s, [seg.highlightAt, seg.highlightAt + 0.35], [0, 1], { ...clamp, easing: ease });
          return (
            <span
              key={i}
              style={{
                display: "inline",
                padding: "2px 8px",
                margin: "0 2px",
                borderRadius: 3,
                color: hp > 0.35 ? "#f8f4ea" : L.color.ink,
                fontWeight: 700,
                backgroundImage: `linear-gradient(90deg, ${L.color.accent} ${(hp * 100).toFixed(1)}%, transparent ${(hp * 100).toFixed(1)}%)`,
                boxDecorationBreak: "clone",
                WebkitBoxDecorationBreak: "clone",
              }}
            >
              {seg.text}
            </span>
          );
        })}
      </div>
      {stampText && tStamp !== undefined ? <Stamp text={stampText} t={tStamp} x={w - 190} y={360} rot={-11} size={36} /> : null}
    </div>
  );
};

export const TowerSchematic: React.FC<{
  x: number;
  y: number;
  t0: number;
  tHighlight?: number;
  label?: string;
  statText?: string;
  scale?: number;
}> = ({ x, y, t0, tHighlight, label = "7,300 TONS OF IRON", statText = "1889 · PARIS", scale = 1 }) => {
  const { f, fr } = useSec();
  const L = useLook();
  const draw1 = useProg(t0, 0.9, ease);
  const draw2 = useProg(t0 + 0.4, 0.9, ease);
  const hlRaw = useProg(tHighlight ?? t0 + 9999, 0.55, ease);
  const hl = tHighlight !== undefined ? hlRaw : 0;
  if (f < fr(t0)) return null;

  return (
    <div
      style={{
        position: "absolute",
        left: x - 340,
        top: y - 340,
        width: 680,
        height: 680,
        transform: `scale(${scale})`,
        background: "rgba(18,22,28,0.88)",
        border: "2px solid rgba(235,225,205,0.28)",
        boxShadow: L.shape.shadow,
        padding: 36,
        boxSizing: "border-box",
      }}
    >
      <div
        style={{
          position: "absolute",
          inset: 0,
          backgroundImage:
            "linear-gradient(rgba(235,225,205,0.07) 1px, transparent 1px), linear-gradient(90deg, rgba(235,225,205,0.07) 1px, transparent 1px)",
          backgroundSize: "34px 34px",
        }}
      />
      <svg width={608} height={608} viewBox="0 0 600 600" style={{ position: "relative" }}>
        <line x1={70} y1={520} x2={70 + 460 * draw1} y2={520} stroke={L.color.title} strokeWidth={3} opacity={0.75} />
        <path
          d="M150,520 Q235,390 278,195 L292,70 L300,45 L308,70 L322,195 Q365,390 450,520"
          fill="none"
          stroke={L.color.title}
          strokeWidth={4.5}
          pathLength={1}
          strokeDasharray="1 1"
          strokeDashoffset={1 - draw1}
          strokeLinejoin="round"
        />
        <path
          d="M210,520 A90,82 0 0,1 390,520"
          fill="none"
          stroke={L.color.title}
          strokeWidth={4}
          pathLength={1}
          strokeDasharray="1 1"
          strokeDashoffset={1 - draw2}
        />
        <line x1={196} y1={395} x2={404} y2={395} stroke={L.color.title} strokeWidth={6} opacity={draw2} />
        <line x1={244} y1={275} x2={356} y2={275} stroke={L.color.title} strokeWidth={5} opacity={draw2} />
        <line x1={282} y1={130} x2={318} y2={130} stroke={L.color.title} strokeWidth={4} opacity={draw2} />
        <path
          d="M208,395 L344,275 M392,395 L256,275 M256,275 L318,130 M344,275 L282,130"
          fill="none"
          stroke="rgba(239,230,210,0.45)"
          strokeWidth={2}
          pathLength={1}
          strokeDasharray="1 1"
          strokeDashoffset={1 - draw2}
        />
        {hl > 0 ? (
          <g opacity={hl}>
            <line x1={490} y1={520} x2={490} y2={520 - 470 * hl} stroke={L.color.accent} strokeWidth={3} strokeDasharray="8 6" />
            <circle cx={300} cy={335} r={95 * hl} fill={`rgba(${L.color.accentGlow},0.16)`} stroke={L.color.accent} strokeWidth={4} strokeDasharray="10 8" />
          </g>
        ) : null}
      </svg>
      <TypeLabel text={statText} t={t0 + 0.2} cps={24} size={20} style={{ left: 28, top: 24 }} />
      <TypeLabel text={label} t={tHighlight ?? t0 + 0.8} cps={24} size={24} accent style={{ left: 28, bottom: 24 }} />
    </div>
  );
};

export const EnvelopeFan: React.FC<{
  x: number;
  y: number;
  t0: number;
  count?: number;
  recipientLabels?: string[];
  headerText?: string;
}> = ({
  x,
  y,
  t0,
  count = 6,
  recipientLabels = ["DEALER #1", "DEALER #2", "DEALER #3", "DEALER #4", "DEALER #5", "DEALER #6"],
  headerText = "OFFICIAL MINISTRY STATIONERY",
}) => {
  const { f, fr, fps } = useSec();
  const L = useLook();
  if (f < fr(t0)) return null;

  return (
    <div style={{ position: "absolute", left: x - 520, top: y - 340, width: 1040, height: 680 }}>
      <TypeLabel text={headerText} t={t0} cps={28} size={24} accent style={{ left: 40, top: 10 }} />
      {Array.from({ length: count }, (_, i) => {
        const ti = t0 + 0.12 + i * 0.16;
        const p = f < fr(ti) ? 0 : spring({ frame: f - fr(ti), fps, config: L.motion.printIn });
        if (p <= 0) return null;
        const col = i % 3;
        const row = Math.floor(i / 3);
        const tx = 40 + col * 330;
        const ty = 95 + row * 260;
        const rot = (i % 2 === 0 ? -2.4 : 2.2) + (1 - p) * 14;
        const liftY = (1 - p) * 220;
        return (
          <div
            key={i}
            style={{
              position: "absolute",
              left: tx,
              top: ty + liftY,
              width: 300,
              height: 205,
              background: L.color.paperEdge,
              boxShadow: L.shape.shadow,
              transform: `rotate(${rot}deg) scale(${0.86 + 0.14 * p})`,
              opacity: Math.min(1, p * 2.5),
              border: "1px solid rgba(40,30,20,0.35)",
              overflow: "hidden",
            }}
          >
            <Img src={staticFile("v4/paper.jpg")} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", opacity: 0.45, mixBlendMode: "multiply" }} />
            <svg width={300} height={205} style={{ position: "absolute", inset: 0 }}>
              <polyline points="0,0 150,96 300,0" fill="none" stroke="rgba(40,30,20,0.38)" strokeWidth={2.5} />
              <circle cx={150} cy={96} r={16} fill={L.color.accent} />
              <circle cx={255} cy={38} r={20} fill="none" stroke="rgba(40,30,20,0.45)" strokeWidth={2} strokeDasharray="4 3" />
            </svg>
            <div
              style={{
                position: "absolute",
                left: 20,
                right: 20,
                bottom: 24,
                fontFamily: L.font.mono,
                fontWeight: 700,
                fontSize: 20,
                color: L.color.ink,
                letterSpacing: "0.08em",
                borderBottom: "1px solid rgba(40,30,20,0.3)",
                paddingBottom: 6,
              }}
            >
              {recipientLabels[i] ?? `SEALED #${i + 1}`}
            </div>
          </div>
        );
      })}
    </div>
  );
};

export const MoneyLedger: React.FC<{
  x: number;
  y: number;
  t0: number;
  tRollEnd: number;
  eyebrow: string;
  from: number;
  to: number;
  unit: string;
  sublabel: string;
  stampText?: string;
  tStamp?: number;
}> = ({ x, y, t0, tRollEnd, eyebrow, from, to, unit, sublabel, stampText, tStamp }) => {
  const { f, fr, fps } = useSec();
  const L = useLook();
  const barP = useProg(t0 + 0.15, Math.max(0.4, tRollEnd - t0), ease);
  if (f < fr(t0)) return null;
  const p = spring({ frame: f - fr(t0), fps, config: L.motion.printIn });

  return (
    <div
      style={{
        position: "absolute",
        left: x - 420,
        top: y - 220,
        width: 840,
        padding: "40px 48px",
        boxSizing: "border-box",
        background: L.color.paperEdge,
        boxShadow: L.shape.shadow,
        borderLeft: `10px solid ${L.color.accent}`,
        transform: `translate(0px, ${(1 - p) * 120}px) rotate(${-1 + (1 - p) * 5}deg)`,
        opacity: Math.min(1, p * 2.5),
      }}
    >
      <Img src={staticFile("v4/paper.jpg")} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", opacity: 0.45, mixBlendMode: "multiply" }} />
      <div style={{ position: "relative" }}>
        <div style={{ fontFamily: L.font.mono, fontSize: 22, fontWeight: 700, color: L.color.accent, letterSpacing: "0.12em", marginBottom: 14 }}>
          {eyebrow}
        </div>
        <div style={{ display: "flex", alignItems: "baseline", gap: 20, flexWrap: "wrap", fontFamily: L.font.serif, fontWeight: 700, fontSize: 92, color: L.color.ink, lineHeight: 1.05 }}>
          <Roll from={from} to={to} t={t0 + 0.1} t2={tRollEnd} comma />
          <span style={{ fontFamily: L.font.mono, fontSize: 34, color: L.color.inkSoft }}>{unit}</span>
        </div>
        <div style={{ marginTop: 26, height: 14, width: "100%", background: "rgba(30,24,18,0.16)", overflow: "hidden" }}>
          <div style={{ height: "100%", width: `${(barP * 100).toFixed(1)}%`, background: L.color.accent }} />
        </div>
        <div style={{ marginTop: 18, fontFamily: L.font.mono, fontSize: 22, color: L.color.inkSoft }}>{sublabel}</div>
      </div>
      {stampText && tStamp !== undefined ? <Stamp text={stampText} t={tStamp} x={660} y={130} rot={-12} size={40} /> : null}
    </div>
  );
};

export const BrollPlate: React.FC<{
  src: string;
  x: number;
  y: number;
  w?: number;
  h?: number;
  rot?: number;
  t0: number;
  label?: string;
}> = ({ src, x, y, w = 960, h = 540, rot = 0.8, t0, label }) => {
  const { f, fr, fps } = useSec();
  const L = useLook();
  if (f < fr(t0)) return null;
  const p = spring({ frame: f - fr(t0), fps, config: L.motion.printIn });
  const pad = 26;
  return (
    <div
      style={{
        position: "absolute",
        left: x - (w + pad * 2) / 2,
        top: y - (h + pad * 2) / 2,
        width: w + pad * 2,
        height: h + pad * 2,
        padding: pad,
        boxSizing: "border-box",
        background: "#100f0e",
        border: "2px solid rgba(235,225,205,0.22)",
        boxShadow: L.shape.shadow,
        transform: `rotate(${rot + (1 - p) * 5}deg) scale(${0.92 + 0.08 * p})`,
        opacity: Math.min(1, p * 2.5),
      }}
    >
      <div style={{ width: w, height: h, overflow: "hidden", position: "relative" }}>
        <OffthreadVideo
          src={staticFile(src)}
          muted
          style={{ width: "100%", height: "100%", objectFit: "cover", filter: "contrast(1.12) saturate(0.55) sepia(0.22)" }}
        />
      </div>
      {label ? <TypeLabel text={label} t={t0 + 0.15} cps={26} size={22} style={{ left: 26, bottom: -20 }} /> : null}
    </div>
  );
};

export const NATION = {
  aggressor: "168,44,40",
  defender: "58,108,168",
  ally: "64,138,84",
  neutral: "196,160,70",
};

export type MapData = {
  w: number;
  h: number;
  proj: { lon0: number; latTop: number; c: number; k: number };
  shapes: Record<string, string>;
};

export const mapXY = (m: MapData, lon: number, lat: number): [number, number] => [
  (lon - m.proj.lon0) * m.proj.c * m.proj.k,
  (m.proj.latTop - lat) * m.proj.k,
];

export const MapBase: React.FC<{
  map: MapData;
  x: number;
  y: number;
  s: number;
  rot?: number;
  land?: (name: string) => string;
  svg?: React.ReactNode;
  children?: React.ReactNode;
  grid?: number;
}> = ({ map, x, y, s, rot = -0.6, land, svg, children, grid = 4 }) => {
  const L = useLook();
  const pad = 70;
  const W = map.w;
  const H = map.h;
  const k = map.proj.k;
  const vl = Array.from(
    { length: Math.min(40, Math.ceil(W / Math.max(10, grid * map.proj.c * k))) },
    (_, i) => i * grid * map.proj.c * k
  );
  const hl = Array.from(
    { length: Math.min(30, Math.ceil(H / Math.max(10, grid * k))) },
    (_, i) => i * grid * k
  );

  return (
    <div style={{ position: "absolute", left: x, top: y, width: W, height: H, transform: `scale(${s})`, transformOrigin: "0 0" }}>
      <div
        style={{
          position: "absolute",
          left: -pad,
          top: -pad,
          width: W + 2 * pad,
          height: H + 2 * pad,
          background: L.color.paperEdge,
          boxShadow: "0 44px 96px rgba(0,0,0,0.72), 0 8px 18px rgba(0,0,0,0.55)",
          transform: `rotate(${rot}deg)`,
        }}
      >
        <Img src={staticFile("v4/paper.jpg")} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", mixBlendMode: "multiply", opacity: 0.78 }} />
      </div>
      <Img src={staticFile("v4/mapplate.jpg")} style={{ position: "absolute", width: W, height: H, filter: L.map.plateFilter }} />
      <svg width={W} height={H} style={{ position: "absolute", overflow: "hidden" }}>
        {vl.map((v, i) => <line key={`v${i}`} x1={v} y1={0} x2={v} y2={H} stroke="rgba(40,30,20,0.18)" strokeWidth={1.5} />)}
        {hl.map((v, i) => <line key={`h${i}`} x1={0} y1={v} x2={W} y2={v} stroke="rgba(40,30,20,0.18)" strokeWidth={1.5} />)}
        {Object.entries(map.shapes).map(([n, d]) => (
          <path key={n} d={d} fillRule="evenodd" fill={land ? land(n) : L.map.landDefault} stroke={L.map.stroke} strokeWidth={2.2} />
        ))}
        {svg}
      </svg>
      {children}
    </div>
  );
};

export const CountryFocus: React.FC<{ d?: string; t: number; rgb: string; id: string }> = ({ d, t, rgb, id }) => {
  const { s } = useSec();
  if (!d) return null;
  const p = interpolate(s, [t, t + 0.45], [0, 1], { ...clamp, easing: ease });
  if (p <= 0) return null;
  const pulse = interpolate(s, [t, t + 0.35, t + 1.2], [0, 1, 0.55], clamp);
  return (
    <g>
      <defs>
        <filter id={`gl${id}`} x="-20%" y="-20%" width="140%" height="140%">
          <feGaussianBlur stdDeviation="14" />
        </filter>
      </defs>
      <path d={d} fillRule="evenodd" fill={`rgba(${rgb},${0.44 * p})`} />
      <path d={d} fill="none" stroke={`rgba(${rgb},${pulse})`} strokeWidth={24} filter={`url(#gl${id})`} />
      <path d={d} fill="none" stroke={`rgba(${rgb},${0.95 * p})`} strokeWidth={5} strokeLinejoin="round" />
    </g>
  );
};

export const MapText: React.FC<{ x: number; y: number; text: string; size?: number; spacing?: number }> = ({
  x,
  y,
  text,
  size = 34,
  spacing = 0.35,
}) => {
  const L = useLook();
  return (
    <text x={x} y={y} fontFamily={L.font.serif} fontSize={size} letterSpacing={`${spacing}em`} fill="rgba(36,28,18,0.65)" textAnchor="middle">
      {text}
    </text>
  );
};

export const PulseMarker: React.FC<{ x: number; y: number; t: number; r?: number }> = ({ x, y, t, r = 14 }) => {
  const { s } = useSec();
  const L = useLook();
  if (s < t) return null;
  const ph = ((s - t) % 1.2) / 1.2;
  const pop = interpolate(s, [t, t + 0.25], [0, 1], clamp);
  return (
    <g transform={`translate(${x},${y})`}>
      <circle r={r * (1 + ph * 3.2)} fill="none" stroke={L.color.accent} strokeWidth={4.5} opacity={(1 - ph) * pop} />
      <circle r={r * pop} fill={L.color.accent} stroke="#1d1914" strokeWidth={3} />
    </g>
  );
};

export const RouteLine: React.FC<{
  d: string;
  t: number;
  dur: number;
  color?: string;
  width?: number;
  id?: string;
}> = ({ d, t, dur, color, width = 8, id }) => {
  const L = useLook();
  const p = useProg(t, dur, Easing.inOut(Easing.quad));
  if (p <= 0) return null;
  const mid = id ?? `rt_${Math.round(t * 100)}`;
  return (
    <g>
      <defs>
        <mask id={mid}>
          <path d={d} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - p} stroke="#fff" strokeWidth={width * 3.2} fill="none" />
        </mask>
      </defs>
      <path d={d} fill="none" stroke={color ?? L.color.accent} strokeWidth={width} strokeDasharray={`${width * 2.8} ${width * 1.8}`} strokeLinecap="round" mask={`url(#${mid})`} />
    </g>
  );
};

export const Arrow: React.FC<{
  a: [number, number];
  c: [number, number];
  b: [number, number];
  t: number;
  dur: number;
  width?: number;
}> = ({ a, c, b, t, dur, width = 12 }) => {
  const L = useLook();
  const p = useProg(t, dur, Easing.inOut(Easing.cubic));
  if (p <= 0) return null;
  const q = (u: number) => [
    (1 - u) ** 2 * a[0] + 2 * (1 - u) * u * c[0] + u * u * b[0],
    (1 - u) ** 2 * a[1] + 2 * (1 - u) * u * c[1] + u * u * b[1],
  ];
  const e = q(p);
  const e0 = q(Math.max(0, p - 0.02));
  const ang = (Math.atan2(e[1] - e0[1], e[0] - e0[0]) * 180) / Math.PI;
  const hs = width * 2.5;
  return (
    <g>
      <path d={`M${a[0]},${a[1]} Q${c[0]},${c[1]} ${b[0]},${b[1]}`} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - p * 0.985} fill="none" stroke={L.color.accent} strokeWidth={width} strokeLinecap="round" opacity={0.94} />
      <polygon points={`${hs},0 ${-hs * 0.6},${-hs * 0.75} ${-hs * 0.6},${hs * 0.75}`} fill={L.color.accent} transform={`translate(${e[0]},${e[1]}) rotate(${ang})`} />
    </g>
  );
};

const INK = "#2a2118";
const usePop = (t: number) => {
  const { f, fr, fps } = useSec();
  return f < fr(t) ? 0 : spring({ frame: f - fr(t), fps, config: { damping: 9, stiffness: 220, mass: 0.6 } });
};
const qpt = (a: number[], c: number[], b: number[], u: number) => [
  (1 - u) ** 2 * a[0] + 2 * (1 - u) * u * c[0] + u * u * b[0],
  (1 - u) ** 2 * a[1] + 2 * (1 - u) * u * c[1] + u * u * b[1],
];

export const TrainIcon: React.FC<{ a: number[]; c: number[]; b: number[]; t: number; t2: number; size?: number }> = ({
  a,
  c,
  b,
  t,
  t2,
  size = 110,
}) => {
  const { s, f } = useSec();
  const L = useLook();
  const pop = usePop(t);
  if (pop <= 0 || s > t2 + 0.3) return null;
  const u = interpolate(s, [t, t2], [0, 1], { ...clamp, easing: Easing.inOut(Easing.quad) });
  const p = qpt(a, c, b, u);
  const p2 = qpt(a, c, b, Math.min(1, u + 0.015));
  const ang = (Math.atan2(p2[1] - p[1], p2[0] - p[0]) * 180) / Math.PI;
  const flip = Math.abs(ang) > 90 ? -1 : 1;
  const chug = Math.sin(f * 1.4) * 2;
  return (
    <g transform={`translate(${p[0]},${p[1] + chug}) rotate(${flip < 0 ? ang + 180 : ang}) scale(${(size / 110) * pop * flip},${(size / 110) * pop})`}>
      <circle cx={-12} cy={-44} r={10} fill="rgba(235,228,212,0.55)" />
      <circle cx={-30} cy={-56} r={14} fill="rgba(235,228,212,0.35)" />
      <rect x={-52} y={-22} width={88} height={32} rx={5} fill={INK} />
      <rect x={-52} y={-34} width={28} height={18} rx={3} fill="#5b4a36" stroke={INK} strokeWidth={3} />
      <rect x={14} y={-38} width={11} height={18} fill={INK} />
      <polygon points="36,-8 52,10 36,10" fill={L.color.accent} />
      {[-36, -12, 12, 30].map((wx) => (
        <circle key={wx} cx={wx} cy={14} r={8} fill="#d8ccb0" stroke={INK} strokeWidth={3} />
      ))}
    </g>
  );
};

export const TankIcon: React.FC<{ a: number[]; c: number[]; b: number[]; t: number; t2: number; size?: number }> = ({
  a,
  c,
  b,
  t,
  t2,
  size = 90,
}) => {
  const { s, f } = useSec();
  const L = useLook();
  const pop = usePop(t);
  if (pop <= 0) return null;
  const u = interpolate(s, [t, t2], [0.2, 0.94], { ...clamp, easing: Easing.inOut(Easing.quad) });
  const p = qpt(a, c, b, u);
  const p2 = qpt(a, c, b, Math.min(1, u + 0.01));
  const ang = (Math.atan2(p2[1] - p[1], p2[0] - p[0]) * 180) / Math.PI;
  const flip = Math.abs(ang) > 90 ? -1 : 1;
  return (
    <g transform={`translate(${p[0]},${p[1] + Math.sin(f * 1.3) * 1.5}) rotate(${flip < 0 ? ang + 180 : ang}) scale(${(size / 100) * pop * flip},${(size / 100) * pop})`}>
      <rect x={-48} y={0} width={96} height={20} rx={10} fill={INK} />
      {[-34, -17, 0, 17, 34].map((x) => <circle key={x} cx={x} cy={10} r={6} fill="#d8ccb0" />)}
      <path d="M-42,0 L-36,-14 L38,-14 L44,0 Z" fill="#5b4a36" stroke={INK} strokeWidth={3} />
      <rect x={-18} y={-30} width={36} height={18} rx={7} fill="#5b4a36" stroke={INK} strokeWidth={3} />
      <rect x={16} y={-25} width={44} height={7} rx={3} fill={INK} />
      <circle cx={-2} cy={-21} r={4} fill={L.color.accent} />
    </g>
  );
};

export const PlaneIcon: React.FC<{ a: number[]; b: number[]; t: number; t2: number; size?: number }> = ({
  a,
  b,
  t,
  t2,
  size = 120,
}) => {
  const { s, f } = useSec();
  const L = useLook();
  const pop = usePop(t);
  if (pop <= 0 || s > t2 + 0.1) return null;
  const u = interpolate(s, [t, t2], [0, 1], clamp);
  const x = a[0] + (b[0] - a[0]) * u;
  const y = a[1] + (b[1] - a[1]) * u;
  const ang = (Math.atan2(b[1] - a[1], b[0] - a[0]) * 180) / Math.PI;
  const fade = interpolate(s, [t2 - 0.25, t2], [1, 0], clamp);
  const body = (
    <g>
      <path d="M-55,0 Q-45,-9 40,-6 Q58,0 40,6 Q-45,9 -55,0 Z" fill={INK} />
      <path d="M-5,-6 L-20,-62 L4,-62 L22,-6 Z M-5,6 L-20,62 L4,62 L22,6 Z" fill="#4a3c2c" stroke={INK} strokeWidth={3} />
      <circle cx={6} cy={-34} r={6} fill={L.color.accent} />
      <circle cx={6} cy={34} r={6} fill={L.color.accent} />
    </g>
  );
  return (
    <g opacity={fade}>
      <g transform={`translate(${x + 40},${y + 60}) rotate(${ang}) scale(${(size / 120) * pop})`} opacity={0.26} style={{ filter: "blur(4px)" }}>{body}</g>
      <g transform={`translate(${x},${y + Math.sin(f / 4) * 3}) rotate(${ang}) scale(${(size / 120) * pop})`}>{body}</g>
    </g>
  );
};

export const ShipIcon: React.FC<{ x: number; y: number; t: number; size?: number; flip?: boolean }> = ({
  x,
  y,
  t,
  size = 110,
  flip = false,
}) => {
  const { f } = useSec();
  const pop = usePop(t);
  if (pop <= 0) return null;
  return (
    <g transform={`translate(${x},${y + Math.sin(f / 6) * 2}) scale(${(flip ? -1 : 1) * (size / 120) * pop},${(size / 120) * pop})`}>
      <path d="M-60,0 L60,0 L48,16 L-50,16 Z" fill={INK} />
      <rect x={-30} y={-14} width={50} height={14} fill="#5b4a36" stroke={INK} strokeWidth={3} />
      <rect x={-8} y={-30} width={10} height={16} fill={INK} />
      <rect x={6} y={-26} width={10} height={12} fill={INK} />
    </g>
  );
};

export const BurstIcon: React.FC<{ x: number; y: number; t: number; size?: number }> = ({ x, y, t, size = 115 }) => {
  const { s } = useSec();
  const L = useLook();
  const pop = usePop(t);
  if (pop <= 0) return null;
  const fade = interpolate(s, [t + 0.5, t + 1.3], [1, 0], clamp);
  if (fade <= 0) return null;
  const star = (R: number, r: number, n = 10) =>
    Array.from({ length: n * 2 }, (_, i) => {
      const a = (i / (n * 2)) * Math.PI * 2;
      const rr = i % 2 ? r : R;
      return `${(Math.cos(a) * rr).toFixed(1)},${(Math.sin(a) * rr).toFixed(1)}`;
    }).join(" ");
  const k = size / 100;
  return (
    <g transform={`translate(${x},${y})`} opacity={fade}>
      <g transform={`scale(${k * pop})`}>
        <polygon points={star(60, 30)} fill={L.color.accent} stroke={INK} strokeWidth={4} strokeLinejoin="round" />
        <polygon points={star(34, 16, 8)} fill="#f0b45a" />
        <circle r={10} fill="#fff1c9" />
      </g>
    </g>
  );
};
