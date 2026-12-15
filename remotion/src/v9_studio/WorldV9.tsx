// UNDERCURRENT V9 — Infinite AI-Directed Whiteboard Canvas
import React, { useMemo } from "react";
import { AbsoluteFill, Audio, Easing, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import PLAN_RAW from "./v9_plan.json";
import { CamKey, V9Plan } from "./types";
import { TimedStroke, ptsToPath, samplePolyline } from "./vector_engine";
import { V9BeatOverlay, buildV9BeatStrokes, clamp } from "./Scenes";
import { MarkerHand } from "./HandRig";

const PLAN = PLAN_RAW as unknown as V9Plan;
const easeInOut = Easing.bezier(0.62, 0, 0.38, 1);

const V9Fonts: React.FC = () => (
  <style>{`
    @font-face { font-family: 'V9Impact'; src: url('${staticFile("v9/fonts/Oswald-Bold.ttf")}') format('truetype'); font-weight: 700; }
    @font-face { font-family: 'V9Hand'; src: url('${staticFile("v9/fonts/PatrickHand-Regular.ttf")}') format('truetype'); font-weight: 400; }
    @font-face { font-family: 'V9Brush'; src: url('${staticFile("v9/fonts/Caveat-Bold.ttf")}') format('truetype'); font-weight: 700; }
    @font-face { font-family: 'V9Sinhala'; src: url('${staticFile("v9/fonts/NotoSansSinhala-Bold.ttf")}') format('truetype'); font-weight: 700; }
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

export const WorldV9: React.FC = () => {
  const f = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const s = f / fps;
  const totalS = durationInFrames / fps;
  const pal = PLAN.palette;
  const beats = PLAN.beats || [];
  const boardW = PLAN.boardSize?.width || 11000;
  const boardH = PLAN.boardSize?.height || 6800;

  const allStrokes: TimedStroke[] = useMemo(() => {
    const list: TimedStroke[] = [];
    beats.forEach((b, idx) => {
      list.push(...buildV9BeatStrokes(b, pal, (idx + 1) * 137));
    });
    return list.sort((a, b) => a.tStart - b.tStart);
  }, []);

  const cx = sampleCam(PLAN.camera, s, "x", 1250);
  const cy = sampleCam(PLAN.camera, s, "y", 820);
  const cz = sampleCam(PLAN.camera, s, "z", 1.0);
  const cr = sampleCam(PLAN.camera, s, "r", 0);

  let handX = cx + 400;
  let handY = cy + 320;
  let handColor = pal.ink;
  let handLifted = true;
  let handOp = 0;

  for (let i = 0; i < allStrokes.length; i++) {
    const st = allStrokes[i];
    if (s >= st.tStart && s <= st.tEnd) {
      const u = (s - st.tStart) / Math.max(0.01, st.tEnd - st.tStart);
      const pos = samplePolyline(st.points, u);
      handX = pos.x;
      handY = pos.y;
      handColor = st.color === "rgba(0,0,0,0)" ? pal.ink : st.color;
      handLifted = false;
      handOp = 1;
      break;
    }
    if (s < st.tStart) {
      const prev = i > 0 ? allStrokes[i - 1] : null;
      const gap = prev ? st.tStart - prev.tEnd : 1.0;
      const startPt = st.points[0];
      if (prev && gap < 0.65) {
        const u = Math.max(0, Math.min(1, (s - prev.tEnd) / Math.max(0.04, gap)));
        const endPt = prev.points[prev.points.length - 1];
        handX = endPt[0] + (startPt[0] - endPt[0]) * u;
        handY = endPt[1] + (startPt[1] - endPt[1]) * u;
        handColor = st.color === "rgba(0,0,0,0)" ? pal.ink : st.color;
        handLifted = true;
        handOp = 1;
      } else if (st.tStart - s < 0.28) {
        const u = 1 - (st.tStart - s) / 0.28;
        handX = startPt[0] + (1 - u) * 240;
        handY = startPt[1] + (1 - u) * 200;
        handColor = st.color === "rgba(0,0,0,0)" ? pal.ink : st.color;
        handLifted = true;
        handOp = u;
      }
      break;
    }
    if (i === allStrokes.length - 1 && s > st.tEnd && s - st.tEnd < 0.4) {
      const u = (s - st.tEnd) / 0.4;
      const lastPt = st.points[st.points.length - 1];
      handX = lastPt[0] + u * 280;
      handY = lastPt[1] + u * 220;
      handLifted = true;
      handOp = 1 - u;
    }
  }

  if (cz < 0.52) {
    handOp *= interpolate(cz, [0.38, 0.52], [0, 1], clamp);
  }

  const fadeStart = Math.max(0, totalS - 0.5);
  const fadeOut = interpolate(s, [fadeStart, Math.max(fadeStart + 0.05, totalS)], [0, 1], clamp);

  return (
    <AbsoluteFill style={{ background: pal.boardBg, overflow: "hidden" }}>
      <V9Fonts />
      <div
        style={{
          position: "absolute",
          left: 0,
          top: 0,
          transformOrigin: "0 0",
          transform: `translate(960px,540px) rotate(${cr.toFixed(2)}deg) scale(${cz.toFixed(4)}) translate(${(-cx).toFixed(1)}px, ${(-cy).toFixed(1)}px)`,
        }}
      >
        <div
          style={{
            position: "absolute",
            left: -2600,
            top: -2600,
            width: boardW + 5200,
            height: boardH + 5200,
            background: pal.boardBg,
          }}
        >
          <Img
            src={staticFile("v9/whiteboard_tex.jpg")}
            style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover", opacity: 0.48 }}
          />
        </div>

        {beats.map((b) => {
          // Viewport culling for 9-26 min murals: when zoomed in, skip far off-screen beats for 5x faster render!
          if (cz > 0.55 && (Math.abs(b.x - cx) > 3200 || Math.abs(b.y - cy) > 2200)) return null;
          return <V9BeatOverlay key={b.id} beat={b} pal={pal} s={s} fps={fps} language={PLAN.language || "en"} />;
        })}

        <svg
          width={boardW + 1400}
          height={boardH + 1400}
          style={{ position: "absolute", left: 0, top: 0, overflow: "visible", pointerEvents: "none" }}
        >
          {allStrokes.map((st, idx) => {
            if (s < st.tStart || st.color === "rgba(0,0,0,0)") return null;
            if (cz > 0.55 && st.points.length > 0) {
              const p0 = st.points[0];
              if (Math.abs(p0[0] - cx) > 3300 || Math.abs(p0[1] - cy) > 2300) return null;
            }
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
          <MarkerHand x={handX} y={handY} inkColor={handColor} lifted={handLifted} opacity={handOp} />
        </svg>
      </div>

      <AbsoluteFill
        style={{
          background: "radial-gradient(ellipse 84% 80% at 50% 48%, rgba(255,255,255,0) 64%, rgba(20,24,34,0.11) 100%)",
          pointerEvents: "none",
        }}
      />
      <AbsoluteFill style={{ background: "#000", opacity: fadeOut, pointerEvents: "none" }} />
      <Audio src={staticFile(PLAN.audioFile || "v9/mix.wav")} />
    </AbsoluteFill>
  );
};
