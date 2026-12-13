import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { CardFrame, useTheme } from "../theme";
import { hexWithAlpha } from "../utils/colorGuard";
import { SmartText } from "./SmartText";

export interface ChapterCardProps {
  text?: string;
  subtitle?: string;
  number?: string | number;
}

export const ChapterCard: React.FC<ChapterCardProps> = ({
  text = "Chapter",
  subtitle = "",
  number = 1,
}) => {
  const theme = useTheme();
  const frame = useCurrentFrame();
  const p = interpolate(frame, [0, theme.durationFrames], [0, 1], {
    extrapolateRight: "clamp",
    easing: theme.ease,
  });
  const lineW = interpolate(frame, [3, theme.durationFrames + 6], [0, 100], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: theme.ease,
  });

  return (
    <AbsoluteFill
      style={{
        padding: theme.margin,
        justifyContent: "center",
        alignItems: "center",
      }}
    >
      <CardFrame
        style={{
          width: "100%",
          padding: "68px 76px",
          display: "flex",
          flexDirection: "column",
          gap: 28,
          opacity: interpolate(p, [0, 0.3], [0, 1], { extrapolateRight: "clamp" }),
          transform: `translateY(${interpolate(p, [0, 1], [32, 0])}px)`,
        }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: 28 }}>
          <div
            style={{
              fontFamily: theme.fonts.mono,
              fontSize: 64,
              fontWeight: 700,
              color: theme.colors.inkOnAccent1,
              backgroundColor: theme.colors.accent1,
              padding: "10px 28px",
              borderRadius: theme.radius,
            }}
          >
            {String(number).padStart(2, "0")}
          </div>
          <div
            style={{
              flex: 1,
              height: Math.max(4, theme.stroke),
              backgroundColor: hexWithAlpha(theme.colors.ink, 0.16),
              position: "relative",
              overflow: "hidden",
            }}
          >
            <div
              style={{
                width: `${lineW}%`,
                height: "100%",
                backgroundColor: theme.colors.accent2,
              }}
            />
          </div>
        </div>

        <div style={{ fontSize: 82, fontWeight: 800, lineHeight: 1.12, color: theme.colors.ink }}>
          <SmartText text={text} isDisplay />
        </div>

        {subtitle && (
          <div style={{ fontSize: 44, fontWeight: 500, lineHeight: 1.35, color: theme.colors.muted }}>
            <SmartText text={subtitle} />
          </div>
        )}
      </CardFrame>
    </AbsoluteFill>
  );
};
