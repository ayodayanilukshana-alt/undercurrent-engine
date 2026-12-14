// UNDERCURRENT V6 — Core Fast-Cut Transitions, Fonts, Camera & Atmospheric Layers
// STRICT RULE: All hooks live at the top of every component before any early return.

import React from "react";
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
import { ChannelDNA, TransitionId, V6Shot } from "./types";

export const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
export const easeOut = Easing.bezier(0.16, 1, 0.3, 1);
export const easeInOut = Easing.bezier(0.65, 0, 0.35, 1);

export const V6Fonts: React.FC = () => (
  <style>{`
    @font-face { font-family: 'V6Display'; src: url('${staticFile("v6/fonts/Oswald-Bold.ttf")}') format('truetype'); font-weight: 700; }
    @font-face { font-family: 'V6Serif'; src: url('${staticFile("v6/fonts/LibreBaskerville-Regular.ttf")}') format('truetype'); font-weight: 400; }
    @font-face { font-family: 'V6Serif'; src: url('${staticFile("v6/fonts/LibreBaskerville-Bold.ttf")}') format('truetype'); font-weight: 700; }
    @font-face { font-family: 'V6Mono'; src: url('${staticFile("v6/fonts/CourierPrime-Regular.ttf")}') format('truetype'); font-weight: 400; }
    @font-face { font-family: 'V6Mono'; src: url('${staticFile("v6/fonts/CourierPrime-Bold.ttf")}') format('truetype'); font-weight: 700; }
    @font-face { font-family: 'V6Sinhala'; src: url('${staticFile("v6/fonts/NotoSansSinhala-Bold.ttf")}') format('truetype'); font-weight: 700; }
  `}</style>
);

export const hasSinhala = (txt?: string) => !!txt && /[\u0D80-\u0DFF]/.test(txt);

export const fontFor = (txt: string, kind: "display" | "body" | "mono", dna: ChannelDNA): string => {
  if (hasSinhala(txt) || dna.language === "si") return "'V6Sinhala', 'V6Display', sans-serif";
  if (kind === "mono") return "'V6Mono', 'Courier New', monospace";
  if (kind === "display") {
    if (dna.typography.display === "baskerville") return "'V6Serif', Georgia, serif";
    if (dna.typography.display === "courier") return "'V6Mono', 'Courier New', monospace";
    return "'V6Display', 'Oswald', Impact, sans-serif";
  }
  return dna.typography.body === "courier" ? "'V6Mono', monospace" : "'V6Serif', Georgia, serif";
};

export const safeImg = (src?: string): string | null => {
  if (!src) return null;
  const cleaned = src.replace(/^\/+/, "");
  if (!cleaned || cleaned.toLowerCase().endsWith(".json")) return null;
  return staticFile(cleaned);
};

export const useShotClock = (shot: V6Shot) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = f / fps;
  const localS = s - shot.start_s;
  const durS = Math.max(0.4, shot.end_s - shot.start_s);
  const progress = interpolate(localS, [0, durS], [0, 1], clamp);
  const localFrame = Math.max(0, f - Math.round(shot.start_s * fps));
  return { f, fps, s, localS, durS, progress, localFrame };
};

export const RollNum: React.FC<{
  from: number;
  to: number;
  localS: number;
  dur?: number;
  prefix?: string;
  suffix?: string;
  comma?: boolean;
}> = ({ from, to, localS, dur = 0.85, prefix = "", suffix = "", comma = true }) => {
  const val = Math.round(interpolate(localS, [0.06, Math.max(0.2, dur)], [from, to], { ...clamp, easing: easeOut }));
  const pop = interpolate(localS, [dur, dur + 0.18], [1.08, 1.0], clamp);
  const txt = comma ? val.toLocaleString("en-US") : String(val);
  return (
    <span style={{ display: "inline-block", transform: `scale(${localS >= dur ? pop.toFixed(3) : 1})` }}>
      {prefix}
      {txt}
      {suffix}
    </span>
  );
};

/** Fast-Cut Editorial Transition Wrapper (6 distinct transitions, 5-8 frames crisp) */
export const ShotTransitionShell: React.FC<{
  shot: V6Shot;
  dna: ChannelDNA;
  isFirst: boolean;
  children: React.ReactNode;
}> = ({ shot, dna, isFirst, children }) => {
  const { fps, localS, durS, localFrame } = useShotClock(shot);
  const trDur = 0.24; // ~6 frames @ 24fps — snappy viral cut!
  const enterP = isFirst ? 1 : interpolate(localS, [0, trDur], [0, 1], { ...clamp, easing: easeOut });
  const exitP = interpolate(localS, [durS - 0.14, durS], [0, 1], { ...clamp, easing: Easing.in(Easing.cubic) });

  // Micro impact shake on hard_cut / zoom_punch / verdict_stamp
  const doShake = dna.camera.shakeOnImpact && !isFirst && (shot.transition === "zoom_punch" || shot.type === "verdict_stamp" || shot.type === "stat_slam");
  const shakeK = doShake ? interpolate(localS, [0, 0.28], [1, 0], clamp) : 0;
  const sx = shakeK > 0 ? Math.sin(localFrame * 2.8) * 9 * shakeK * shakeK : 0;
  const sy = shakeK > 0 ? Math.cos(localFrame * 3.3) * 6 * shakeK * shakeK : 0;

  let tx = sx;
  let ty = sy;
  let sc = 1;
  let blur = 0;
  let clipPath: string | undefined = undefined;
  let flashOp = 0;

  const tr: TransitionId = isFirst ? "hard_cut" : shot.transition;
  if (enterP < 1) {
    if (tr === "whip_left") {
      tx += (1 - enterP) * 1920;
      blur = (1 - enterP) * 26;
    } else if (tr === "whip_up") {
      ty += (1 - enterP) * 1080;
      blur = (1 - enterP) * 24;
    } else if (tr === "zoom_punch") {
      sc = 1 + (1 - enterP) * 0.42;
      blur = (1 - enterP) * 18;
    } else if (tr === "split_wipe") {
      const pct = ((1 - enterP) * 100).toFixed(1);
      clipPath = `inset(0 ${pct}% 0 0)`;
    } else if (tr === "flash_burn") {
      flashOp = (1 - enterP) * 0.85;
      sc = 1 + (1 - enterP) * 0.08;
    }
  }

  // Subtle continuous background-safe camera motion so NO shot is EVER frozen!
  const camPush = dna.camera.pushPct / 100;
  const driftSc =
    shot.camera_move === "pull_out"
      ? interpolate(localS, [0, durS], [1 + camPush, 1.0], clamp)
      : shot.camera_move === "punch_zoom"
      ? 1 + spring({ frame: localFrame, fps, config: { damping: 14, stiffness: 180, mass: 0.7 } }) * (camPush * 0.7)
      : interpolate(localS, [0, durS], [1.0, 1 + camPush], clamp);

  const driftX =
    shot.camera_move === "pan_left"
      ? interpolate(localS, [0, durS], [18, -18], clamp)
      : shot.camera_move === "pan_right"
      ? interpolate(localS, [0, durS], [-18, 18], clamp)
      : 0;

  const orbitY =
    shot.camera_move === "orbit_3d"
      ? interpolate(localS, [0, durS], [-dna.camera.tilt3D, dna.camera.tilt3D], clamp)
      : 0;

  const outFade = exitP > 0 && tr === "flash_burn" ? 1 - exitP * 0.25 : 1;

  return (
    <AbsoluteFill
      style={{
        overflow: "hidden",
        perspective: 1600,
        opacity: outFade,
        clipPath,
        transform: `translate(${tx.toFixed(1)}px, ${ty.toFixed(1)}px) scale(${sc.toFixed(4)})`,
        filter: blur > 0.5 ? `blur(${blur.toFixed(1)}px)` : undefined,
      }}
    >
      <AbsoluteFill
        style={{
          transformStyle: "preserve-3d",
          transform: `translateX(${driftX.toFixed(1)}px) scale(${Math.min(1.045, driftSc).toFixed(4)}) rotateY(${orbitY.toFixed(2)}deg)`,
        }}
      >
        {children}
      </AbsoluteFill>
      {flashOp > 0.02 ? (
        <AbsoluteFill
          style={{
            background: `radial-gradient(circle at 50% 50%, rgba(255,235,200,${flashOp.toFixed(3)}), rgba(${dna.palette.accentRgb},${(flashOp * 0.45).toFixed(3)}) 65%, transparent)`,
            mixBlendMode: "screen",
            pointerEvents: "none",
          }}
        />
      ) : null}
    </AbsoluteFill>
  );
};

/** Engine-Specific Background & Atmospheric Surface */
export const EngineBackdrop: React.FC<{ dna: ChannelDNA }> = ({ dna }) => {
  const f = useCurrentFrame();
  const isLight = dna.surface.mode === "light";

  if (dna.engine === "STAGE_3D") {
    // True 3D perspective studio floor receding into darkness (Kreelux / Fern signature!)
    const floorDrift = (f * 3.5) % 110;
    return (
      <AbsoluteFill style={{ background: `radial-gradient(ellipse 85% 65% at 50% 28%, ${dna.palette.bg2} 0%, ${dna.palette.bg} 72%)`, perspective: 950, overflow: "hidden" }}>
        {/* Overhead volumetric spotlight cone */}
        <div
          style={{
            position: "absolute",
            left: "18%",
            top: "-18%",
            width: "64%",
            height: "78%",
            background: `radial-gradient(ellipse 55% 65% at 50% 10%, rgba(${dna.palette.accentRgb},0.22) 0%, rgba(255,232,195,0.12) 38%, transparent 75%)`,
            mixBlendMode: "screen",
          }}
        />
        {/* 3D Perspective Grid Floor */}
        <div
          style={{
            position: "absolute",
            left: "-40%",
            right: "-40%",
            bottom: "-42%",
            height: "92%",
            transformOrigin: "50% 100%",
            transform: "rotateX(68deg)",
            backgroundImage: `linear-gradient(rgba(255,255,255,0.11) 1.5px, transparent 1.5px), linear-gradient(90deg, rgba(255,255,255,0.11) 1.5px, transparent 1.5px)`,
            backgroundSize: "110px 110px",
            backgroundPosition: `0px ${floorDrift}px`,
            maskImage: "linear-gradient(180deg, transparent 0%, rgba(0,0,0,0.85) 55%, #000 100%)",
            WebkitMaskImage: "linear-gradient(180deg, transparent 0%, rgba(0,0,0,0.85) 55%, #000 100%)",
          }}
        />
      </AbsoluteFill>
    );
  }

  if (dna.engine === "VOX_PAPER") {
    // Bright/tactile editorial paper & crisp geometric grid (Vox / Johnny Harris signature!)
    return (
      <AbsoluteFill style={{ background: dna.palette.bg }}>
        <Img
          src={staticFile("v6/paper.jpg")}
          style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover", opacity: isLight ? 0.55 : 0.14, mixBlendMode: isLight ? "multiply" : "overlay" }}
        />
        {dna.surface.grid ? (
          <AbsoluteFill
            style={{
              backgroundImage: `linear-gradient(${isLight ? `rgba(20,25,35,${dna.surface.gridOpacity})` : `rgba(180,225,255,${dna.surface.gridOpacity})`} 1px, transparent 1px), linear-gradient(90deg, ${isLight ? `rgba(20,25,35,${dna.surface.gridOpacity})` : `rgba(180,225,255,${dna.surface.gridOpacity})`} 1px, transparent 1px)`,
              backgroundSize: `${dna.surface.gridSize}px ${dna.surface.gridSize}px`,
            }}
          />
        ) : null}
        {/* Editorial corner registration marks */}
        <div style={{ position: "absolute", left: 48, top: 44, width: 32, height: 3, background: dna.palette.accent }} />
        <div style={{ position: "absolute", left: 48, top: 44, width: 3, height: 32, background: dna.palette.accent }} />
        <div style={{ position: "absolute", right: 48, bottom: 44, width: 32, height: 3, background: dna.palette.accent }} />
        <div style={{ position: "absolute", right: 48, bottom: 44, width: 3, height: 32, background: dna.palette.accent }} />
      </AbsoluteFill>
    );
  }

  if (dna.engine === "VECTOR_STORY") {
    // Clean layered museum / flat-editorial vector backdrop with subtle floating geometric parallax rings
    const drift = Math.sin(f / 38) * 18;
    return (
      <AbsoluteFill style={{ background: `linear-gradient(140deg, ${dna.palette.bg} 0%, ${dna.palette.bg2} 100%)` }}>
        <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: 0.14 }}>
          <circle cx={1620 + drift} cy={220 - drift * 0.5} r={340} fill="none" stroke={dna.palette.accent} strokeWidth={2.5} strokeDasharray="16 12" />
          <circle cx={260 - drift} cy={880 + drift * 0.4} r={260} fill="none" stroke={dna.palette.accent2} strokeWidth={2} />
          <line x1={0} y1={140} x2={1920} y2={140} stroke={dna.palette.text} strokeWidth={1} opacity={0.35} />
          <line x1={0} y1={940} x2={1920} y2={940} stroke={dna.palette.text} strokeWidth={1} opacity={0.35} />
        </svg>
      </AbsoluteFill>
    );
  }

  // CINE_CUT or DOSSIER_DESK textured surface
  return (
    <AbsoluteFill style={{ background: `radial-gradient(circle at 50% 42%, ${dna.palette.bg2} 0%, ${dna.palette.bg} 78%)` }}>
      <Img
        src={staticFile("v6/desk.jpg")}
        style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover", opacity: dna.engine === "DOSSIER_DESK" ? 0.92 : 0.45 }}
      />
      {dna.surface.grid ? (
        <AbsoluteFill
          style={{
            backgroundImage: `linear-gradient(rgba(255,255,255,${dna.surface.gridOpacity}) 1.5px, transparent 1.5px), linear-gradient(90deg, rgba(255,255,255,${dna.surface.gridOpacity}) 1.5px, transparent 1.5px)`,
            backgroundSize: `${dna.surface.gridSize}px ${dna.surface.gridSize}px`,
          }}
        />
      ) : null}
    </AbsoluteFill>
  );
};

export const GlobalFilmOverlay: React.FC<{ dna: ChannelDNA }> = ({ dna }) => {
  const f = useCurrentFrame();
  const flick = 1 + (random(`f${f}`) - 0.5) * 0.035;
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      {dna.surface.spotlight ? (
        <AbsoluteFill
          style={{
            background: `linear-gradient(128deg, rgba(${dna.palette.accentRgb},0.13) 0%, transparent 52%)`,
            mixBlendMode: "screen",
          }}
        />
      ) : null}
      {dna.surface.vignette > 0 ? (
        <AbsoluteFill
          style={{
            background: `radial-gradient(ellipse 76% 72% at 50% 50%, rgba(0,0,0,0) 42%, rgba(0,0,0,${dna.surface.vignette}) 100%)`,
          }}
        />
      ) : null}
      {dna.surface.grainOpacity > 0 ? (
        <Img
          src={staticFile(`v6/grain${f % 4}.png`)}
          style={{
            position: "absolute",
            inset: 0,
            width: "100%",
            height: "100%",
            mixBlendMode: "overlay",
            opacity: dna.surface.grainOpacity,
          }}
        />
      ) : null}
      {dna.engine === "DOSSIER_DESK" ? (
        <AbsoluteFill style={{ background: `rgba(255,235,200,${(flick - 1) * 0.5 + 0.01})` }} />
      ) : null}
    </AbsoluteFill>
  );
};

export const TapeStrip: React.FC<{ x: number; y: number; w?: number; h?: number; rot?: number; color: string }> = ({
  x,
  y,
  w = 155,
  h = 36,
  rot = -8,
  color,
}) => (
  <div
    style={{
      position: "absolute",
      left: x - w / 2,
      top: y - h / 2,
      width: w,
      height: h,
      transform: `rotate(${rot}deg)`,
      background: color,
      opacity: 0.82,
      boxShadow: "0 4px 12px rgba(0,0,0,0.38)",
      borderLeft: "2px dashed rgba(255,255,255,0.28)",
      borderRight: "2px dashed rgba(255,255,255,0.28)",
      pointerEvents: "none",
    }}
  />
);
