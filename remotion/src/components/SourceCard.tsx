import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { SvgAsset } from "../assets/svgKit";
import { CardFrame, useTheme } from "../theme";
import { hexWithAlpha } from "../utils/colorGuard";
import { SmartText } from "./SmartText";

export interface SourceCardProps {
  text?: string;
  attribution?: string;
  sourceId?: string;
  date?: string;
}

export const SourceCard: React.FC<SourceCardProps> = ({
  text = "",
  attribution = "",
  sourceId = "",
  date = "",
}) => {
  const theme = useTheme();
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const sp = spring({ frame, fps, config: { damping: 14, stiffness: 200 } });
  const draw = interpolate(frame, [0, 18], [0, 1], { extrapolateRight: "clamp", easing: theme.ease });

  return (
    <AbsoluteFill style={{ padding: theme.margin, justifyContent: "center" }}>
      <CardFrame
        style={{
          padding: "56px 64px",
          display: "flex",
          alignItems: "center",
          gap: 52,
          transform: `translateY(${interpolate(sp, [0, 1], [28, 0])}px)`,
          opacity: interpolate(sp, [0, 0.3], [0, 1], { extrapolateRight: "clamp" }),
        }}
      >
        <div
          style={{
            padding: 24,
            borderRadius: theme.radius,
            backgroundColor: hexWithAlpha(theme.colors.accent2, 0.12),
            border: `2px solid ${hexWithAlpha(theme.colors.accent2, 0.35)}`,
            flexShrink: 0,
          }}
        >
          <SvgAsset asset="archive-doc" theme={theme} size={180} draw={draw} />
        </div>

        <div style={{ flex: 1, display: "flex", flexDirection: "column", gap: 22 }}>
          <div style={{ display: "flex", alignItems: "center", gap: 20, flexWrap: "wrap" }}>
            <span
              style={{
                fontFamily: theme.fonts.mono,
                fontSize: 40,
                fontWeight: 700,
                backgroundColor: theme.colors.accent2,
                color: theme.colors.inkOnAccent2,
                padding: "6px 20px",
                borderRadius: theme.radius,
              }}
            >
              PRIMARY RECORD
            </span>
            {sourceId && (
              <span style={{ fontFamily: theme.fonts.mono, fontSize: 40, fontWeight: 700, color: theme.colors.accent1 }}>
                [{sourceId}]
              </span>
            )}
            {date && (
              <span style={{ fontFamily: theme.fonts.mono, fontSize: 40, color: theme.colors.muted }}>
                {date}
              </span>
            )}
          </div>

          <div style={{ fontSize: 48, fontWeight: 700, lineHeight: 1.28, color: theme.colors.ink }}>
            <SmartText text={text} />
          </div>

          {attribution && (
            <div style={{ fontSize: 40, fontWeight: 600, color: theme.colors.muted }}>
              <SmartText text={attribution} />
            </div>
          )}
        </div>
      </CardFrame>
    </AbsoluteFill>
  );
};
