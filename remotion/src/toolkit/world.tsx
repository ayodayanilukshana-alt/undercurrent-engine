import React, { createContext, useContext } from "react";
import {
  AbsoluteFill,
  Easing,
  Img,
  interpolate,
  random,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { getLookFile, type LookFile, type LookName } from "../looks";

const LookContext = createContext<LookFile>(getLookFile("vintage_dossier"));

export const LookProvider: React.FC<{
  look?: LookName | LookFile;
  children: React.ReactNode;
}> = ({ look, children }) => {
  const resolved = typeof look === "string" || !look ? getLookFile(look) : look;
  return <LookContext.Provider value={resolved}>{children}</LookContext.Provider>;
};

export const useLook = (): LookFile => useContext(LookContext);

export const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
export const ease = Easing.bezier(0.22, 1, 0.36, 1);
export const easeInOut = Easing.bezier(0.65, 0, 0.35, 1);

export type FrameLike = number | { f: number };
export type SecLike = number | { s: number; f?: number; fps?: number };

export const resolveFrame = (frame: FrameLike | undefined, currentFrame: number): number => {
  if (typeof frame === "number") return frame;
  if (frame && typeof frame === "object" && typeof frame.f === "number") return frame.f;
  return currentFrame;
};

export const resolveSec = (val: SecLike | undefined, fallback = 0): number => {
  if (typeof val === "number") return val;
  if (val && typeof val === "object" && typeof val.s === "number") return val.s;
  return fallback;
};

export const useSec = () => {
  const f = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  return {
    f,
    fps,
    s: f / fps,
    durationS: durationInFrames / fps,
    fr: (t: SecLike) => Math.round(resolveSec(t, 0) * fps),
  };
};

export const useProg = (t: SecLike, dur: number, e = ease) => {
  const { s } = useSec();
  const t0 = resolveSec(t, 0);
  return interpolate(s, [t0, t0 + Math.max(0.01, dur)], [0, 1], { ...clamp, easing: e });
};

export type K = {
  t: SecLike;
  x: number;
  y: number;
  s?: number;
  r?: number;
  z?: number;
  rx?: number;
  ry?: number;
};

/** Continuous keyframe sampler across world coordinates. */
export const kf = (keys: K[], s: number, p: "x" | "y" | "s" | "r" | "z" | "rx" | "ry", def = 0): number => {
  if (!keys || keys.length === 0) return def;
  if (keys.length === 1) return Number(keys[0][p] ?? def);
  const ts = keys.map((k) => resolveSec(k.t, 0));
  const vs = keys.map((k) => Number(k[p] ?? def));
  return interpolate(s, ts, vs, { ...clamp, easing: easeInOut });
};

/**
 * Continuous 2.5D/3D virtual camera over a large world canvas.
 * Adds automatic speed-based motion blur during glides and subtle CSS perspective tilt.
 */
export const CameraWorld: React.FC<{
  keys: K[];
  children: React.ReactNode;
  maxBlur?: number;
}> = ({ keys, children, maxBlur = 3.5 }) => {
  const { s, fps } = useSec();
  const d = 1 / Math.max(1, fps);
  const x = kf(keys, s, "x", 960);
  const y = kf(keys, s, "y", 540);
  const z = kf(keys, s, "z", 1);
  const r = kf(keys, s, "r", 0);
  const rx = kf(keys, s, "rx", 0);
  const ry = kf(keys, s, "ry", 0);

  const vx = (x - kf(keys, s - d, "x", x)) * z;
  const vy = (y - kf(keys, s - d, "y", y)) * z;
  const vz = Math.abs(z - kf(keys, s - d, "z", z)) * 1200;
  const blur = Math.min(maxBlur, Math.hypot(vx, vy, vz) / 34);

  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <div
        style={{
          position: "absolute",
          left: 0,
          top: 0,
          transformOrigin: "0 0",
          transform: `perspective(1800px) translate3d(960px, 540px, 0) rotateX(${rx.toFixed(2)}deg) rotateY(${ry.toFixed(2)}deg) rotate(${r.toFixed(2)}deg) scale(${z.toFixed(4)}) translate3d(${(-x).toFixed(1)}px, ${(-y).toFixed(1)}px, 0)`,
          filter: blur > 0.4 ? `blur(${blur.toFixed(2)}px)` : undefined,
        }}
      >
        {children}
      </div>
    </AbsoluteFill>
  );
};

/**
 * 3D Perspective Stage / Desk Surface with volumetric overhead spotlight cone and horizon depth.
 */
export const ThreeStage: React.FC<{
  w?: number;
  h?: number;
  deskSrc?: string;
  children?: React.ReactNode;
}> = ({ w = 6400, h = 4200, deskSrc, children }) => {
  const look = useLook();
  const { s } = useSec();
  const spotX = 50 + Math.sin(s * 0.25) * 6;

  const safeDeskSrc = (() => {
    const clean = String(deskSrc || "").trim();
    if (!clean) return "";
    const fixed = /\.json$/i.test(clean) ? clean.replace(/\.json$/i, ".png") : clean;
    return fixed.startsWith("/") || fixed.startsWith("data:") ? fixed : staticFile(fixed);
  })();

  return (
    <div
      style={{
        position: "absolute",
        left: -1400,
        top: -1200,
        width: w + 2800,
        height: h + 2400,
        background: `radial-gradient(ellipse 68% 58% at ${spotX.toFixed(1)}% 38%, ${look.colors.stageHighlight} 0%, ${look.colors.stage} 74%)`,
      }}
    >
      {safeDeskSrc ? (
        <Img
          src={safeDeskSrc}
          style={{
            position: "absolute",
            inset: 0,
            width: "100%",
            height: "100%",
            objectFit: "cover",
            opacity: 0.76,
          }}
        />
      ) : null}

      {/* Tactical / Noir 3D perspective stage grid */}
      {look.lighting.showStageGrid && (
        <div
          style={{
            position: "absolute",
            inset: 0,
            backgroundImage: `linear-gradient(${look.colors.grid} 1.5px, transparent 1.5px), linear-gradient(90deg, ${look.colors.grid} 1.5px, transparent 1.5px)`,
            backgroundSize: "96px 96px",
            opacity: look.lighting.gridOpacity,
          }}
        />
      )}

      {/* Volumetric overhead cone wash */}
      <div
        style={{
          position: "absolute",
          inset: 0,
          background: `radial-gradient(ellipse 52% 45% at ${spotX.toFixed(1)}% 32%, ${look.lighting.spotlightColor} 0%, transparent 72%)`,
          opacity: look.lighting.spotlightIntensity,
          pointerEvents: "none",
        }}
      />

      {children}
    </div>
  );
};

/** Gate weave + optional impact shake impulses (seconds). */
export const Gate: React.FC<{ shakes?: SecLike[]; frame?: FrameLike; children: React.ReactNode }> = ({
  shakes = [],
  frame,
  children,
}) => {
  const look = useLook();
  const { f: curF, fps } = useSec();
  const f = resolveFrame(frame, curF);
  const s = f / fps;
  let dx = (random(`wx${f}`) - 0.5) * look.motion.gateWeavePx;
  let dy = (random(`wy${f}`) - 0.5) * look.motion.gateWeavePx;
  for (const tLike of shakes) {
    const t = resolveSec(tLike, 0);
    const k = interpolate(s, [t, t + 0.45], [1, 0], clamp);
    if (s >= t && k > 0) {
      dx += Math.sin(f * 2.1) * 12 * k * k;
      dy += Math.cos(f * 2.7) * 9 * k * k;
    }
  }
  return (
    <AbsoluteFill style={{ transform: `translate(${dx.toFixed(2)}px, ${dy.toFixed(2)}px)` }}>
      {children}
    </AbsoluteFill>
  );
};

/** Cinema finish layer: vignette, procedural grain, subtle exposure flicker, dust & film scratch. */
export const FilmLayer: React.FC<{ vignette?: number; grainPrefix?: string }> = ({
  vignette,
  grainPrefix,
}) => {
  const look = useLook();
  const { f } = useSec();
  const vig = vignette ?? look.lighting.vignette;
  const flick = 1 + (random(`fl${f}`) - 0.5) * look.lighting.flicker;
  const dust = Array.from({ length: 4 }, (_, i) => ({
    on: random(`d${f}${i}`) > 0.7,
    x: random(`dx${f}${i}`) * 1920,
    y: random(`dy${f}${i}`) * 1080,
    r: 1 + random(`dr${f}${i}`) * 2.4,
  }));
  const scratch = random(`sc${Math.floor(f / 3)}`) > 0.88 ? random(`sx${Math.floor(f / 3)}`) * 1920 : -10;
  const gx = (f * 37) % 128;
  const gy = (f * 53) % 128;

  return (
    <AbsoluteFill style={{ pointerEvents: "none", zIndex: 40 }}>
      <AbsoluteFill
        style={{
          background: `radial-gradient(ellipse 72% 68% at 50% 48%, rgba(0,0,0,0) 38%, rgba(0,0,0,${vig}) 100%)`,
        }}
      />
      {grainPrefix ? (
        <Img
          src={staticFile(`${grainPrefix}${f % 4}.png`)}
          style={{
            position: "absolute",
            inset: 0,
            width: "100%",
            height: "100%",
            mixBlendMode: "overlay",
            opacity: look.lighting.grainOpacity,
          }}
        />
      ) : (
        <svg width={1920} height={1080} style={{ position: "absolute", opacity: look.lighting.grainOpacity * 0.45 }}>
          <defs>
            <pattern id="uc-v3-grain" width="128" height="128" patternUnits="userSpaceOnUse" patternTransform={`translate(${gx},${gy})`}>
              <circle cx="18" cy="24" r="1.2" fill={look.colors.title} />
              <circle cx="64" cy="14" r="1.0" fill={look.colors.title} />
              <circle cx="96" cy="52" r="1.3" fill={look.colors.title} />
              <circle cx="38" cy="88" r="1.1" fill={look.colors.title} />
              <circle cx="110" cy="108" r="0.9" fill={look.colors.title} />
            </pattern>
          </defs>
          <rect width={1920} height={1080} fill="url(#uc-v3-grain)" />
        </svg>
      )}
      <AbsoluteFill
        style={{
          background: `rgba(${look.lighting.ambientGlowRgb},${Math.max(0, (flick - 1) * 0.55 + 0.01).toFixed(4)})`,
        }}
      />
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        {dust.map((d, i) =>
          d.on ? <circle key={i} cx={d.x} cy={d.y} r={d.r} fill={`rgba(${look.lighting.ambientGlowRgb},0.32)`} /> : null
        )}
        {scratch >= 0 && (
          <line x1={scratch} y1={0} x2={scratch + 4} y2={1080} stroke={`rgba(${look.lighting.ambientGlowRgb},0.09)`} strokeWidth={1.5} />
        )}
      </svg>
    </AbsoluteFill>
  );
};

/** Hidden cut: volumetric light-burn flash. */
export const BurnFlash: React.FC<{ t: SecLike; dur?: number; color?: string }> = ({
  t,
  dur = 0.4,
  color = "255,226,180",
}) => {
  const { s } = useSec();
  const t0 = resolveSec(t, 0);
  const o = interpolate(s, [t0 - dur * 0.4, t0, t0 + dur], [0, 0.92, 0], clamp);
  if (o <= 0.01) return null;
  return (
    <AbsoluteFill
      style={{
        background: `radial-gradient(ellipse at 42% 48%, rgba(${color},${o}) 0%, rgba(${color},${o * 0.5}) 52%, rgba(0,0,0,0) 100%)`,
        mixBlendMode: "screen",
        pointerEvents: "none",
        zIndex: 45,
      }}
    />
  );
};

/** Hidden cut: 2-frame mechanical camera shutter blackout. */
export const ShutterCut: React.FC<{ t: SecLike }> = ({ t }) => {
  const { s } = useSec();
  const t0 = resolveSec(t, 0);
  if (s < t0 - 0.06 || s >= t0 + 0.03) return null;
  return <AbsoluteFill style={{ backgroundColor: "#050608", pointerEvents: "none", zIndex: 45 }} />;
};

/** Hidden cut: fast tactile layered paper sweep across screen. */
export const PaperSweepTransition: React.FC<{ t: SecLike; dur?: number }> = ({ t, dur = 0.45 }) => {
  const look = useLook();
  const { s } = useSec();
  const t0 = resolveSec(t, 0);
  if (s < t0 - dur * 0.5 || s > t0 + dur * 0.5) return null;
  const p = interpolate(s, [t0 - dur * 0.5, t0 + dur * 0.5], [0, 1], { ...clamp, easing: easeInOut });
  const x = interpolate(p, [0, 1], [1980, -2100]);
  return (
    <div
      style={{
        position: "absolute",
        top: -120,
        left: x,
        width: 2150,
        height: 1320,
        backgroundColor: look.colors.paperEdge,
        boxShadow: "-40px 0 80px rgba(0,0,0,0.65)",
        transform: "rotate(-4deg)",
        pointerEvents: "none",
        zIndex: 46,
      }}
    />
  );
};

/** Hidden cut: soft atmospheric cloud / fog veil across transitions. */
export const CloudVeilTransition: React.FC<{ t: SecLike; dur?: number }> = ({ t, dur = 0.7 }) => {
  const look = useLook();
  const { s } = useSec();
  const t0 = resolveSec(t, 0);
  if (s < t0 - dur * 0.5 || s > t0 + dur * 0.5) return null;
  const o = interpolate(s, [t0 - dur * 0.5, t0, t0 + dur * 0.5], [0, 0.88, 0], clamp);
  return (
    <AbsoluteFill
      style={{
        background: `radial-gradient(ellipse 85% 75% at 50% 50%, rgba(${look.lighting.ambientGlowRgb},${(o * 0.45).toFixed(3)}) 0%, rgba(12,14,18,${o.toFixed(3)}) 85%)`,
        pointerEvents: "none",
        zIndex: 46,
      }}
    />
  );
};
