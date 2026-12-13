import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { SafeFrame, TYPE_SCALE, useTheme } from "../theme";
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

  // High-contrast ink selection: NEVER white text on light vintage parchment/map background
  const isLightBackdrop = !theme.colors.isDark;
  const fg = isLightBackdrop ? "#142030" : "#FFFFFF";
  const subFg = isLightBackdrop ? "#273649" : "#E2E8F0";

  return (
    <AbsoluteFill>
      <FullBleedBackdrop imageUrl={imageUrl} darkness={isLightBackdrop ? 0.52 : 0.72} />

      {/* Rotating geometric focus rings */}
      <svg
        viewBox="0 0 900 900"
        style={{
          position: "absolute",
          width: 860,
          height: 860,
          top: "50%",
          left: "50%",
          marginLeft: -430,
          marginTop: -430,
          opacity: 0.2,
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
          right: 128,
          top: 40,
          fontFamily: theme.fonts.mono,
          fontSize: 320,
          fontWeight: 900,
          color: hexWithAlpha(isLightBackdrop ? "#142030" : theme.colors.accent1, 0.14),
          lineHeight: 1,
          pointerEvents: "none",
        }}
      >
        {String(number).padStart(2, "0")}
      </div>

      <SafeFrame style={{ justifyContent: "center", alignItems: "flex-start" }}>
        <div
          style={{
            backgroundColor: isLightBackdrop ? "rgba(245,239,224,0.82)" : "rgba(10,12,18,0.68)",
            backdropFilter: "blur(10px)",
            padding: "42px 48px",
            borderRadius: theme.radius + 4,
            border: `2px solid ${hexWithAlpha(isLightBackdrop ? "#142030" : theme.colors.accent1, 0.22)}`,
            maxWidth: 1420,
            width: "100%",
          }}
        >
          <div
            style={{
              display: "flex",
              alignItems: "center",
              gap: 24,
              width: "100%",
              marginBottom: 28,
              transform: `scale(${interpolate(badgeSp, [0, 1], [0.85, 1])})`,
              opacity: interpolate(badgeSp, [0, 0.3], [0, 1], { extrapolateRight: "clamp" }),
            }}
          >
            <TornTapeBadge text={`CHAPTER ${String(number).padStart(2, "0")}`} />
            <div style={{ flex: 1, height: Math.max(4, theme.stroke), backgroundColor: hexWithAlpha(fg, 0.18), overflow: "hidden" }}>
              <div style={{ width: `${lineW}%`, height: "100%", backgroundColor: theme.colors.accent1 }} />
            </div>
          </div>

          <div
            style={{
              fontSize: TYPE_SCALE.heroTitle.fontSize,
              fontWeight: TYPE_SCALE.heroTitle.fontWeight,
              lineHeight: TYPE_SCALE.heroTitle.lineHeight,
              maxWidth: TYPE_SCALE.heroTitle.maxWidth,
              textWrap: "balance",
              color: fg,
              transform: `translateY(${interpolate(headSp, [0, 1], [34, 0])}px)`,
              opacity: interpolate(headSp, [0, 0.3], [0, 1], { extrapolateRight: "clamp" }),
            }}
          >
            <SmartText text={text} isDisplay />
          </div>

          {subtitle && (
            <div
              style={{
                marginTop: 24,
                fontSize: TYPE_SCALE.body.fontSize,
                fontWeight: TYPE_SCALE.body.fontWeight,
                lineHeight: TYPE_SCALE.body.lineHeight,
                maxWidth: TYPE_SCALE.body.maxWidth,
                textWrap: "balance",
                color: subFg,
                borderLeft: `6px solid ${theme.colors.accent1}`,
                paddingLeft: 24,
                transform: `translateY(${interpolate(subSp, [0, 1], [22, 0])}px)`,
                opacity: interpolate(subSp, [0, 0.3], [0, 1], { extrapolateRight: "clamp" }),
              }}
            >
              <SmartText text={subtitle} />
            </div>
          )}
        </div>
      </SafeFrame>
    </AbsoluteFill>
  );
};
