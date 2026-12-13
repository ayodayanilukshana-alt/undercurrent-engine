import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { CardFrame, useTheme } from "../theme";
import { hexWithAlpha } from "../utils/colorGuard";
import { SmartText } from "./SmartText";

export interface QuoteCardProps {
  text?: string;
  attribution?: string;
  sourceId?: string;
  year?: string;
}

export const QuoteCard: React.FC<QuoteCardProps> = ({
  text = "",
  attribution = "",
  sourceId = "",
  year = "",
}) => {
  const theme = useTheme();
  const frame = useCurrentFrame();
  const p = interpolate(frame, [0, theme.durationFrames], [0, 1], {
    extrapolateRight: "clamp",
    easing: theme.ease,
  });

  return (
    <AbsoluteFill style={{ padding: theme.margin, justifyContent: "center" }}>
      <CardFrame
        accentBar
        style={{
          padding: "64px 76px",
          display: "flex",
          flexDirection: "column",
          gap: 32,
          opacity: interpolate(p, [0, 0.35], [0, 1], { extrapolateRight: "clamp" }),
          transform: `translateY(${interpolate(p, [0, 1], [28, 0])}px)`,
        }}
      >
        <div
          style={{
            fontFamily: theme.fonts.display,
            fontSize: 112,
            lineHeight: 0.7,
            color: theme.colors.accent1,
            fontWeight: 800,
          }}
        >
          “
        </div>

        <div
          style={{
            fontSize: 58,
            fontWeight: 700,
            lineHeight: 1.28,
            color: theme.colors.ink,
          }}
        >
          <SmartText text={text} isDisplay />
        </div>

        <div
          style={{
            paddingTop: 24,
            borderTop: `2px solid ${hexWithAlpha(theme.colors.ink, 0.16)}`,
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            gap: 24,
            flexWrap: "wrap",
          }}
        >
          <div style={{ fontSize: 42, fontWeight: 700, color: theme.colors.accent2 }}>
            <SmartText text={attribution ? `— ${attribution}${year ? ` (${year})` : ""}` : ""} />
          </div>
          {sourceId && (
            <div style={{ fontFamily: theme.fonts.mono, fontSize: 40, fontWeight: 700, color: theme.colors.muted }}>
              SOURCE {sourceId.toUpperCase()}
            </div>
          )}
        </div>
      </CardFrame>
    </AbsoluteFill>
  );
};
