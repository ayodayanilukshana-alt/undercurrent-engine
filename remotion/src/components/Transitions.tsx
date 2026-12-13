import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { useTheme } from "../theme";
import { hexWithAlpha } from "../utils/colorGuard";

export type TransitionKind = "WhipPan" | "ZoomThrough" | "ShutterFlash" | "PaperSlide";

const ROTATION: TransitionKind[] = ["WhipPan", "ZoomThrough", "ShutterFlash", "PaperSlide"];

export function pickTransition(index: number, explicit?: string): TransitionKind {
  if (explicit === "WhipPan" || explicit === "ZoomThrough" || explicit === "ShutterFlash" || explicit === "PaperSlide") {
    return explicit;
  }
  return ROTATION[index % ROTATION.length];
}

/**
 * 1. WhipPan: fast motion-blurred horizontal/vertical camera whip (8 frames in, 4 frames out).
 */
export const WhipPan: React.FC<{ direction?: "left" | "up"; children: React.ReactNode }> = ({
  direction = "left",
  children,
}) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();

  const inP = interpolate(frame, [0, 8], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
  const outStart = Math.max(10, durationInFrames - 5);
  const outP = interpolate(frame, [outStart, durationInFrames], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.in(Easing.cubic) });

  const tx = direction === "left" ? interpolate(inP, [0, 1], [680, 0]) - interpolate(outP, [0, 1], [0, 420]) : 0;
  const ty = direction === "up" ? interpolate(inP, [0, 1], [440, 0]) - interpolate(outP, [0, 1], [0, 260]) : 0;
  const blur = (1 - inP) * 10 + outP * 8;

  return (
    <AbsoluteFill
      style={{
        transform: `translate3d(${tx.toFixed(1)}px, ${ty.toFixed(1)}px, 0) skewX(${((1 - inP) * -4).toFixed(2)}deg)`,
        filter: blur > 0.4 ? `blur(${blur.toFixed(1)}px)` : undefined,
        opacity: interpolate(inP, [0, 0.25], [0.25, 1], { extrapolateRight: "clamp" }),
      }}
    >
      {children}
    </AbsoluteFill>
  );
};

/**
 * 2. ZoomThrough: fast punch-zoom blur transition (8 frames in, 4 frames out).
 */
export const ZoomThrough: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();

  const inP = interpolate(frame, [0, 8], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.exp) });
  const outStart = Math.max(10, durationInFrames - 5);
  const outP = interpolate(frame, [outStart, durationInFrames], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.in(Easing.cubic) });

  const sc = interpolate(inP, [0, 1], [1.26, 1.0]) + interpolate(outP, [0, 1], [0, 0.14]);
  const blur = (1 - inP) * 8 + outP * 7;

  return (
    <AbsoluteFill
      style={{
        transform: `scale(${sc.toFixed(4)})`,
        filter: blur > 0.4 ? `blur(${blur.toFixed(1)}px)` : undefined,
        opacity: interpolate(inP, [0, 0.3], [0, 1], { extrapolateRight: "clamp" }) * (1 - outP * 0.65),
      }}
    >
      {children}
    </AbsoluteFill>
  );
};

/**
 * 3. ShutterFlash: archival camera shutter blades + brief warm light-leak flash (6 frames).
 */
export const ShutterFlash: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const frame = useCurrentFrame();
  const theme = useTheme();
  const openP = interpolate(frame, [0, 6], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
  const flashOpacity = interpolate(frame, [0, 2, 6], [0.55, 0.42, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const bladeH = Math.round((1 - openP) * 540);

  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ transform: `scale(${interpolate(openP, [0, 1], [1.06, 1.0]).toFixed(4)})` }}>
        {children}
      </AbsoluteFill>
      {bladeH > 2 && (
        <>
          <div style={{ position: "absolute", top: 0, left: 0, right: 0, height: bladeH, backgroundColor: "#090B10", pointerEvents: "none", zIndex: 40 }} />
          <div style={{ position: "absolute", bottom: 0, left: 0, right: 0, height: bladeH, backgroundColor: "#090B10", pointerEvents: "none", zIndex: 40 }} />
        </>
      )}
      {flashOpacity > 0.01 && (
        <AbsoluteFill
          style={{
            background: `radial-gradient(circle at 30% 40%, ${hexWithAlpha(theme.colors.accent1, flashOpacity)}, rgba(255,248,230,${flashOpacity * 0.65}) 55%, transparent 85%)`,
            pointerEvents: "none",
            zIndex: 41,
          }}
        />
      )}
    </AbsoluteFill>
  );
};

/**
 * 4. PaperSlide: tactile layered torn-paper wipe with cast shadow (10 frames).
 */
export const PaperSlide: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const frame = useCurrentFrame();
  const theme = useTheme();
  const p = interpolate(frame, [0, 10], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
  const tx = interpolate(p, [0, 1], [1920, 0]);
  const stripX = interpolate(p, [0, 1], [-120, -2100]);

  return (
    <AbsoluteFill>
      <AbsoluteFill
        style={{
          transform: `translate3d(${(tx * 0.38).toFixed(1)}px, 0, 0)`,
          boxShadow: "-30px 0 60px rgba(0,0,0,0.45)",
          opacity: interpolate(p, [0, 0.2], [0.4, 1], { extrapolateRight: "clamp" }),
        }}
      >
        {children}
      </AbsoluteFill>
      {p < 0.99 && (
        <div
          style={{
            position: "absolute",
            top: -40,
            bottom: -40,
            left: stripX,
            width: 220,
            backgroundColor: theme.colors.accent1,
            clipPath: "polygon(12% 0%, 100% 2%, 86% 24%, 98% 48%, 84% 72%, 96% 100%, 4% 98%, 0% 0%)",
            boxShadow: "24px 0 48px rgba(0,0,0,0.45)",
            pointerEvents: "none",
            zIndex: 42,
          }}
        />
      )}
    </AbsoluteFill>
  );
};

export const SceneTransition: React.FC<{
  kind: TransitionKind;
  sceneIndex: number;
  children: React.ReactNode;
}> = ({ kind, sceneIndex, children }) => {
  if (sceneIndex === 0) {
    return <ZoomThrough>{children}</ZoomThrough>;
  }
  if (kind === "WhipPan") {
    return <WhipPan direction={sceneIndex % 2 === 0 ? "left" : "up"}>{children}</WhipPan>;
  }
  if (kind === "ZoomThrough") {
    return <ZoomThrough>{children}</ZoomThrough>;
  }
  if (kind === "ShutterFlash") {
    return <ShutterFlash>{children}</ShutterFlash>;
  }
  return <PaperSlide>{children}</PaperSlide>;
};
