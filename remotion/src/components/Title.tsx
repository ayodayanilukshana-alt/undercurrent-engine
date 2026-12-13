import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { CardFrame, useTheme } from "../theme";
import { hexWithAlpha } from "../utils/colorGuard";
import { SmartText } from "./SmartText";

export interface TitleProps {
  text?: string;
  subtitle?: string;
  kicker?: string;
  number?: string | number;
}

export const Title: React.FC<TitleProps> = ({
  text = "Untitled Documentary",
  subtitle = "",
  kicker = "",
  number,
}) => {
  const theme = useTheme();
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const intro = interpolate(frame, [0, theme.durationFrames], [0, 1], {
    extrapolateRight: "clamp",
    easing: theme.ease,
  });
  const pop = spring({ frame, fps, config: { damping: 14, stiffness: 200 } });
  const ruleW = interpolate(frame, [4, Math.max(12, theme.durationFrames + 6)], [0, 100], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: theme.ease,
  });

  return (
    <AbsoluteFill
      style={{
        padding: theme.margin,
        justifyContent: "center",
        alignItems: "flex-start",
      }}
    >
      <CardFrame
        accentBar
        style={{
          width: "100%",
          padding: "64px 72px",
          transform: `translateY(${interpolate(intro, [0, 1], [36, 0])}px) scale(${interpolate(pop, [0, 1], [0.97, 1])})`,
          opacity: interpolate(intro, [0, 0.35], [0, 1], { extrapolateRight: "clamp" }),
        }}
      >
        {(kicker || number !== undefined) && (
          <div style={{ display: "flex", alignItems: "center", gap: 20, marginBottom: 26 }}>
            {number !== undefined && (
              <span
                style={{
                  fontFamily: theme.fonts.mono,
                  fontSize: 40,
                  fontWeight: 700,
                  backgroundColor: theme.colors.accent1,
                  color: theme.colors.inkOnAccent1,
                  padding: "8px 22px",
                  borderRadius: theme.radius,
                }}
              >
                {String(number).padStart(2, "0")}
              </span>
            )}
            {kicker && (
              <span
                style={{
                  fontFamily: theme.fonts.mono,
                  fontSize: 40,
                  fontWeight: 700,
                  color: theme.colors.accent2,
                  letterSpacing: 1.5,
                }}
              >
                {kicker}
              </span>
            )}
          </div>
        )}

        <div
          style={{
            fontSize: 92,
            fontWeight: 800,
            lineHeight: 1.08,
            color: theme.colors.ink,
          }}
        >
          <SmartText text={text} isDisplay />
        </div>

        <div
          style={{
            width: `${ruleW}%`,
            maxWidth: 520,
            height: Math.max(4, theme.stroke * 1.6),
            backgroundColor: theme.colors.accent1,
            marginTop: 34,
            marginBottom: subtitle ? 30 : 0,
            borderRadius: theme.radius,
          }}
        />

        {subtitle && (
          <div
            style={{
              fontSize: 46,
              fontWeight: 600,
              lineHeight: 1.32,
              color: hexWithAlpha(theme.colors.ink, 0.84),
              maxWidth: 1420,
              opacity: interpolate(frame, [6, 16], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }),
            }}
          >
            <SmartText text={subtitle} />
          </div>
        )}
      </CardFrame>
    </AbsoluteFill>
  );
};
