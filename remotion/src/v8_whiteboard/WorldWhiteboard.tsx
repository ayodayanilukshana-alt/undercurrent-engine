// UNDERCURRENT V8 — Infinite Whiteboard World Composition (RSA Animate / After Skool Grade)
// ONE continuous infinite whiteboard canvas: drawings STAY permanently inked on the board,
// MarkerHand physically traces EVERY stroke in real time, and WorldCam glides smoothly from
// sketch to sketch before pulling way back at the finale to reveal the entire hand-drawn mural!

import React, { useMemo } from "react";
import {
  AbsoluteFill,
  Audio,
  Easing,
  Img,
  interpolate,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import PLAN_RAW from "./v8_plan.json";
import { CamKey, V8Plan } from "./types";
import { TimedStroke, ptsToPath, samplePolyline } from "./rough";
import { BeatOverlay, buildBeatStrokes, clamp } from "./Compositions";
import { MarkerHand } from "./HandRig";

const PLAN = PLAN_RAW as unknown as V8Plan;
const easeInOut = Easing.bezier(0.62, 0, 0.38, 1);

const V8Fonts: React.FC = () => (
  <style>{`
    @font-face { font-family: 'V8Hand'; src: url('${staticFile("v8/fonts/PatrickHand-Regular.ttf")}') format('truetype'); font-weight: 400; }
    @font-face { font-family: 'V8Brush'; src: url('${staticFile("v8/fonts/Caveat-Bold.ttf")}') format('truetype'); font-weight: 700; }
    @font-face { font-family: 'V8Sinhala'; src: url('${staticFile("v8/fonts/NotoSansSinhala-Bold.ttf")}') format('truetype'); font-weight: 700; }
  `}</style>
);

function sampleCam(keys: CamKey[], s: number, prop: "x" | "y" | "z" | "r", def = 0): number {
  if (!keys || keys.length === 0) return def;
  if (keys.length === 1) return keys[0][prop] ?? def;
  const sorted = [...keys].sort((a, b) => a.t - b.t);
  const ts: number[] = [];
  const vs: number[] = [];
  for (let i = 0; i < sorted.length; i++) {
    const tv = i > 0 && sorted[i].t <= ts[i - 1] ? ts[i - 1] + 0.001 : sorted[i].t;
    ts.push(tv);
    vs.push(sorted[i][prop] ?? def);
  }
  return interpolate(s, ts, vs, { ...clamp, easing: easeInOut });
}

export const WorldWhiteboard: React.FC = () => {
  const f = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const s = f / fps;
  const totalS = durationInFrames / fps;
  const theme = PLAN.theme;
  const beats = PLAN.beats || [];
  const boardW = PLAN.boardSize?.width || 9600;
  const boardH = PLAN.boardSize?.height || 5400;

  // Precompute ALL timed ink strokes across the entire whiteboard once (deterministic & fast!)
  const allStrokes: TimedStroke[] = useMemo(() => {
    const list: TimedStroke[] = [];
    beats.forEach((b, idx) => {
      list.push(...buildBeatStrokes(b, theme, (idx + 1) * 131));
    });
    return list.sort((a, b) => a.tStart - b.tStart);
  }, []);

  // Camera state (pure global time `s` — ZERO Sequence clock bugs!)
  const cx = sampleCam(PLAN.camera, s, "x", 1100);
  const cy = sampleCam(PLAN.camera, s, "y", 700);
  const cz = sampleCam(PLAN.camera, s, "z", 1.0);
  const cr = sampleCam(PLAN.camera, s, "r", 0);

  // Compute exact Artist Hand position (tracks active stroke, lifts & glides cleanly between strokes!)
  let handX = cx + 400;
  let handY = cy + 320;
  let handColor = theme.ink;
  let handLifted = true;
  let handOp = 0;

  for (let i = 0; i < allStrokes.length; i++) {
    const st = allStrokes[i];
    if (s >= st.tStart && s <= st.tEnd) {
      const u = (s - st.tStart) / Math.max(0.01, st.tEnd - st.tStart);
      const pos = samplePolyline(st.points, u);
      handX = pos.x;
      handY = pos.y;
      handColor = st.color === "rgba(0,0,0,0)" ? theme.ink : st.color;
      handLifted = false;
      handOp = 1;
      break;
    }
    if (s < st.tStart) {
      const prev = i > 0 ? allStrokes[i - 1] : null;
      const gap = prev ? st.tStart - prev.tEnd : 1.0;
      const startPt = st.points[0];
      if (prev && gap < 0.75) {
        // Quick lifted travel between consecutive strokes
        const u = Math.max(0, Math.min(1, (s - prev.tEnd) / Math.max(0.05, gap)));
        const endPt = prev.points[prev.points.length - 1];
        handX = endPt[0] + (startPt[0] - endPt[0]) * u;
        handY = endPt[1] + (startPt[1] - endPt[1]) * u;
        handColor = st.color === "rgba(0,0,0,0)" ? theme.ink : st.color;
        handLifted = true;
        handOp = 1;
      } else if (st.tStart - s < 0.35) {
        // Hand glides smoothly into frame just before starting the next beat
        const u = 1 - (st.tStart - s) / 0.35;
        handX = startPt[0] + (1 - u) * 260;
        handY = startPt[1] + (1 - u) * 220;
        handColor = st.color === "rgba(0,0,0,0)" ? theme.ink : st.color;
        handLifted = true;
        handOp = u;
      }
      break;
    }
    // Just after the very last stroke: hand lifts away smoothly
    if (i === allStrokes.length - 1 && s > st.tEnd && s - st.tEnd < 0.45) {
      const u = (s - st.tEnd) / 0.45;
      const lastPt = st.points[st.points.length - 1];
      handX = lastPt[0] + u * 300;
      handY = lastPt[1] + u * 240;
      handLifted = true;
      handOp = 1 - u;
    }
  }

  // Hide hand once zoomed way out for big-picture pullback
  if (cz < 0.55) {
    handOp *= interpolate(cz, [0.42, 0.55], [0, 1], clamp);
  }

  const fadeStart = Math.max(0, totalS - 0.55);
  const fadeOut = interpolate(s, [fadeStart, Math.max(fadeStart + 0.05, totalS)], [0, 1], clamp);

  return (
    <AbsoluteFill style={{ background: theme.boardBg, overflow: "hidden" }}>
      <V8Fonts />

      {/* Gliding Infinite Whiteboard Camera World */}
      <div
        style={{
          position: "absolute",
          left: 0,
          top: 0,
          transformOrigin: "0 0",
          transform: `translate(960px,540px) rotate(${cr.toFixed(2)}deg) scale(${cz.toFixed(4)}) translate(${(-cx).toFixed(1)}px, ${(-cy).toFixed(1)}px)`,
        }}
      >
        {/* Subtle Warm Whiteboard Paper Texture Covering Whole Mural */}
        <div
          style={{
            position: "absolute",
            left: -2400,
            top: -2400,
            width: boardW + 4800,
            height: boardH + 4800,
            background: theme.boardBg,
          }}
        >
          <Img
            src={staticFile("v8/whiteboard_tex.jpg")}
            style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover", opacity: 0.45 }}
          />
        </div>

        {/* Layer 1: Handwritten Typography & Real Pexels Ink-Sketch Artwork (permanent on board!) */}
        {beats.map((b) => (
          <BeatOverlay key={b.id} beat={b} theme={theme} s={s} language={PLAN.language || "en"} />
        ))}

        {/* Layer 2: ALL Live-Sketched Hand-Drawn SVG Ink Strokes (permanent on board!) */}
        <svg
          width={boardW + 1200}
          height={boardH + 1200}
          style={{ position: "absolute", left: 0, top: 0, overflow: "visible", pointerEvents: "none" }}
        >
          {allStrokes.map((st, idx) => {
            if (s < st.tStart || st.color === "rgba(0,0,0,0)") return null;
            const safeEnd = Math.max(st.tStart + 0.008, st.tEnd);
            const prog = interpolate(s, [st.tStart, safeEnd], [0, 1], clamp);
            return (
              <path
                key={idx}
                d={ptsToPath(st.points)}
                fill="none"
                stroke={st.color}
                strokeWidth={st.width}
                strokeLinecap="round"
                strokeLinejoin="round"
                pathLength={1}
                strokeDasharray="1 1"
                strokeDashoffset={1 - prog}
              />
            );
          })}

          {/* Layer 3: Realistic Illustrated Artist Hand Holding Marker Pen */}
          <MarkerHand x={handX} y={handY} inkColor={handColor} lifted={handLifted} opacity={handOp} />
        </svg>
      </div>

      {/* Subtle Soft Studio Overhead Whiteboard Vignette */}
      <AbsoluteFill
        style={{
          background: "radial-gradient(ellipse 84% 80% at 50% 48%, rgba(255,255,255,0) 64%, rgba(20,24,34,0.12) 100%)",
          pointerEvents: "none",
        }}
      />
      <AbsoluteFill style={{ background: "#000", opacity: fadeOut, pointerEvents: "none" }} />
      <Audio src={staticFile(PLAN.audioFile || "v8/mix.wav")} />
    </AbsoluteFill>
  );
};
