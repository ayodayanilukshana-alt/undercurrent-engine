// UNDERCURRENT V7 — Core Utilities, Fonts, FIXED Local Sequence Clock & Fast Transitions
// CRITICAL FIX FROM V6: Inside Remotion <Sequence from={fromF}>, useCurrentFrame() ALREADY returns
// the local frame starting at 0! NEVER subtract beat.start_s!

import React from "react";
import {
  AbsoluteFill,
  Easing,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { StyleTheme, TransitionId, V7Beat } from "./types";

export const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
export const easeOut = Easing.bezier(0.16, 1, 0.3, 1);
export const easeInOut = Easing.bezier(0.65, 0, 0.35, 1);

export const V7Fonts: React.FC = () => (
  <style>{`
    @font-face { font-family: 'V7Display'; src: url('${staticFile("v7/fonts/Oswald-Bold.ttf")}') format('truetype'); font-weight: 700; }
    @font-face { font-family: 'V7Serif'; src: url('${staticFile("v7/fonts/LibreBaskerville-Regular.ttf")}') format('truetype'); font-weight: 400; }
    @font-face { font-family: 'V7Serif'; src: url('${staticFile("v7/fonts/LibreBaskerville-Bold.ttf")}') format('truetype'); font-weight: 700; }
    @font-face { font-family: 'V7Mono'; src: url('${staticFile("v7/fonts/CourierPrime-Regular.ttf")}') format('truetype'); font-weight: 400; }
    @font-face { font-family: 'V7Mono'; src: url('${staticFile("v7/fonts/CourierPrime-Bold.ttf")}') format('truetype'); font-weight: 700; }
    @font-face { font-family: 'V7Hand'; src: url('${staticFile("v7/fonts/PatrickHand-Regular.ttf")}') format('truetype'); font-weight: 400; }
    @font-face { font-family: 'V7Comic'; src: url('${staticFile("v7/fonts/Bangers-Regular.ttf")}') format('truetype'); font-weight: 400; }
    @font-face { font-family: 'V7Sinhala'; src: url('${staticFile("v7/fonts/NotoSansSinhala-Bold.ttf")}') format('truetype'); font-weight: 700; }
  `}</style>
);

export const hasSinhala = (txt?: string) => !!txt && /[\u0D80-\u0DFF]/.test(txt);

export const pickFont = (
  txt: string,
  family: "display" | "serif" | "mono" | "hand" | "comic",
  lang?: string
): string => {
  if (hasSinhala(txt) || lang === "si") return "'V7Sinhala', 'V7Display', sans-serif";
  if (family === "hand") return "'V7Hand', 'Comic Sans MS', cursive";
  if (family === "comic") return "'V7Comic', 'V7Display', Impact, sans-serif";
  if (family === "mono") return "'V7Mono', 'Courier New', monospace";
  if (family === "serif") return "'V7Serif', Georgia, serif";
  return "'V7Display', 'Oswald', Impact, sans-serif";
};

export const safeImg = (src?: string): string | null => {
  if (!src) return null;
  const cleaned = src.replace(/^\/+/, "");
  if (!cleaned || cleaned.toLowerCase().endsWith(".json")) return null;
  return staticFile(cleaned);
};

/** FIXED Sequence-Local Clock: localFrame starts at 0 for EVERY beat inside <Sequence>! */
export const useBeatClock = (beat: V7Beat, stepFrames = 1) => {
  const rawFrame = useCurrentFrame(); // 0 .. durationInFrames inside <Sequence>!
  const { fps } = useVideoConfig();
  const localFrame = stepFrames > 1 ? Math.floor(rawFrame / stepFrames) * stepFrames : rawFrame;
  const localS = localFrame / fps;
  const durS = Math.max(0.5, beat.end_s - beat.start_s);
  const progress = interpolate(localS, [0, durS], [0, 1], clamp);
  return { rawFrame, localFrame, fps, localS, durS, progress };
};

export const RollNum: React.FC<{
  from?: number;
  to?: number;
  localS: number;
  dur?: number;
  prefix?: string;
  suffix?: string;
}> = ({ from = 0, to = 100, localS, dur = 0.85, prefix = "", suffix = "" }) => {
  const val = Math.round(
    interpolate(localS, [0.06, Math.max(0.25, dur)], [from, to], { ...clamp, easing: easeOut })
  );
  const land = interpolate(localS, [dur, dur + 0.16], [1.08, 1.0], clamp);
  return (
    <span style={{ display: "inline-block", transform: `scale(${localS >= dur ? land.toFixed(3) : 1})` }}>
      {prefix}
      {val.toLocaleString("en-US")}
      {suffix}
    </span>
  );
};

/** Fast, guaranteed-visible transition shell (NEVER hides content after enterP!) */
export const BeatTransitionShell: React.FC<{
  beat: V7Beat;
  style: StyleTheme;
  isFirst: boolean;
  children: React.ReactNode;
}> = ({ beat, style, isFirst, children }) => {
  const { localS, localFrame } = useBeatClock(beat);
  const trDur = style.id === "cozy_lofi" ? 0.35 : style.id === "retention_memecut" ? 0.14 : 0.22;
  const enterP = isFirst ? 1 : interpolate(localS, [0, trDur], [0, 1], { ...clamp, easing: easeOut });
  const tr: TransitionId = isFirst ? "hard_cut" : beat.transition;

  // Impact micro-shake only for dramatic cuts (clamped tightly to first 0.25s)
  const shakeEligible =
    !isFirst &&
    (style.id === "comic_manga" || style.id === "retention_memecut" || style.id === "kinetic_motion") &&
    (tr === "zoom_punch" || beat.role === "verdict" || beat.role === "stat_shock");
  const sk = shakeEligible ? interpolate(localS, [0, 0.24], [1, 0], clamp) : 0;
  const sx = sk > 0 ? Math.sin(localFrame * 2.9) * 8 * sk * sk : 0;
  const sy = sk > 0 ? Math.cos(localFrame * 3.4) * 6 * sk * sk : 0;

  let tx = sx;
  let ty = sy;
  let sc = 1;
  let blur = 0;
  let clipPath: string | undefined = undefined;
  let flashOp = 0;

  if (enterP < 1) {
    if (tr === "whip_left") {
      tx += (1 - enterP) * 1920;
      blur = (1 - enterP) * 20;
    } else if (tr === "whip_up") {
      ty += (1 - enterP) * 1080;
      blur = (1 - enterP) * 18;
    } else if (tr === "zoom_punch") {
      sc = 1 + (1 - enterP) * 0.34;
      blur = (1 - enterP) * 12;
    } else if (tr === "wipe_right") {
      clipPath = `inset(0 ${((1 - enterP) * 100).toFixed(1)}% 0 0)`;
    } else if (tr === "flash_burn") {
      flashOp = (1 - enterP) * 0.72;
      sc = 1 + (1 - enterP) * 0.06;
    }
  }

  return (
    <AbsoluteFill
      style={{
        overflow: "hidden",
        clipPath,
        transform: `translate(${tx.toFixed(1)}px, ${ty.toFixed(1)}px) scale(${sc.toFixed(4)})`,
        filter: blur > 0.5 ? `blur(${blur.toFixed(1)}px)` : undefined,
      }}
    >
      {children}
      {flashOp > 0.02 ? (
        <AbsoluteFill
          style={{
            background: `radial-gradient(circle at 50% 50%, rgba(255,245,220,${flashOp.toFixed(3)}), rgba(${style.accentRgb},${(flashOp * 0.35).toFixed(3)}) 65%, transparent)`,
            mixBlendMode: "screen",
            pointerEvents: "none",
          }}
        />
      ) : null}
    </AbsoluteFill>
  );
};
