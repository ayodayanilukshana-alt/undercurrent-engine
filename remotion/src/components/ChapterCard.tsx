import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { useTheme } from "../theme";
import { hexWithAlpha } from "../utils/colorGuard";
import { FullBleedBackdrop, TornTapeBadge } from "./FramedMedia";
import { SmartText } from "./SmartText";

export interface ChapterCardProps {
  text?: string;
  subtitle?: string;
  number?: string | number;
  imageUrl?: string;
}

export const ChapterCard: React.FC<ChapterCardProps> = ({
  text = "Chapter",
  subtitle = "",
  number = 1,
  imageUrl,
}) => {
  const theme = useTheme();
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  const badgeSp = spring({ frame: Math.max(0, frame - Math.round(durationInFrames * 0.08)), fps, config: { damping: 12, stiffness: 240 } });
  const headSp = spring({ frame: Math.max(0, frame - Math.round(durationInFrames * 0.18)), fps, config: { damping: 13, stiffness: 210 } });
  const subSp = spring({ frame: Math.max(0, frame - Math.round(durationInFrames * 0.42)), fps, config: { damping: 14, stiffness: 190 } });
  const lineW = interpolate(frame, [Math.round(durationInFrames * 0.24), Math.round(durationInFrames * 0.62)], [0, 100], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: theme.ease,
  });

  const fg = imageUrl ? "#FFFFFF" : theme.colors.ink;
  const subFg = imageUrl ? "#E2E8F0" : theme.colors.muted;

  return (
    <AbsoluteFill>
      <FullBleedBackdrop imageUrl={imageUrl} darkness={0.68} />

      {/* Rotating geometric focus rings */}
      <svg
        viewBox="0 0 900 900"
        style={{
          position: "absolute",
          width: 920,
          height: 920,
          top: "50%",
          left: "50%",
          marginLeft: -460,
          marginTop: -460,
          opacity: 0.24,
          transform: `rotate(${frame * 1.1}deg)`,
          pointerEvents: "none",
        }}
      >
        <circle cx="450" cy="450" r="270" fill="none" stroke={theme.colors.accent1} strokeWidth="5" strokeDasharray="48 26" />
        <circle cx="450" cy="450" r="390" fill="none" stroke={theme.colors.accent2} strokeWidth="3" strokeDasharray="90 38" />
      </svg>

      {/* Monumental Z-depth chapter numeral */}
      <div
        style={{
          position: "absolute",
          right: theme.margin,
          top: 30,
          fontFamily: theme.fonts.mono,
          fontSize: 360,
          fontWeight: 900,
          color: hexWithAlpha(theme.colors.accent1, 0.16),
          lineHeight: 1,
          pointerEvents: "none",
        }}
      >
        {String(number).padStart(2, "0")}
      </div>

      <AbsoluteFill style={{ padding: theme.margin, justifyContent: "center", alignItems: "flex-start" }}>
        <div
          style={{
            display: "flex",
            alignItems: "center",
            gap: 24,
            width: "100%",
            marginBottom: 32,
            transform: `scale(${interpolate(badgeSp, [0, 1], [0.8, 1])})`,
            opacity: interpolate(badgeSp, [0, 0.3], [0, 1], { extrapolateRight: "clamp" }),
          }}
        >
          <TornTapeBadge text={`CHAPTER ${String(number).padStart(2, "0")}`} />
          <div style={{ flex: 1, height: Math.max(5, theme.stroke), backgroundColor: hexWithAlpha(fg, 0.18), overflow: "hidden" }}>
            <div style={{ width: `${lineW}%`, height: "100%", backgroundColor: theme.colors.accent1 }} />
          </div>
        </div>

        <div
          style={{
            fontSize: 96,
            fontWeight: 900,
            lineHeight: 1.08,
            color: fg,
            maxWidth: 1520,
            textShadow: imageUrl ? "0 12px 36px rgba(0,0,0,0.9)" : "none",
            transform: `translateY(${interpolate(headSp, [0, 1], [44, 0])}px)`,
            opacity: interpolate(headSp, [0, 0.3], [0, 1], { extrapolateRight: "clamp" }),
          }}
        >
          <SmartText text={text} isDisplay />
        </div>

        {subtitle && (
          <div
            style={{
              marginTop: 28,
              fontSize: 46,
              fontWeight: 600,
              lineHeight: 1.35,
              color: subFg,
              maxWidth: 1400,
              borderLeft: `8px solid ${theme.colors.accent1}`,
              paddingLeft: 26,
              transform: `translateY(${interpolate(subSp, [0, 1], [28, 0])}px)`,
              opacity: interpolate(subSp, [0, 0.3], [0, 1], { extrapolateRight: "clamp" }),
            }}
          >
            <SmartText text={subtitle} />
          </div>
        )}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
