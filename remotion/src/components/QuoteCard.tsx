import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { CardFrame, useTheme } from "../theme";
import { hexWithAlpha } from "../utils/colorGuard";
import { type CutoutStyle, FramedMedia } from "./FramedMedia";
import { SmartText } from "./SmartText";

export interface QuoteCardProps {
  text?: string;
  attribution?: string;
  sourceId?: string;
  year?: string;
  imageUrl?: string;
  cutoutStyle?: CutoutStyle;
}

export const QuoteCard: React.FC<QuoteCardProps> = ({
  text = "",
  attribution = "",
  sourceId = "",
  year = "",
  imageUrl,
  cutoutStyle = "auto",
}) => {
  const theme = useTheme();
  const frame = useCurrentFrame();
  const p = interpolate(frame, [0, theme.durationFrames], [0, 1], {
    extrapolateRight: "clamp",
    easing: theme.ease,
  });

  const quoteCard = (
    <CardFrame
      accentBar
      style={{
        padding: imageUrl ? "50px 56px" : "64px 76px",
        display: "flex",
        flexDirection: "column",
        gap: 28,
        opacity: interpolate(p, [0, 0.35], [0, 1], { extrapolateRight: "clamp" }),
        transform: `translateY(${interpolate(p, [0, 1], [28, 0])}px)`,
      }}
    >
      <div
        style={{
          fontFamily: theme.fonts.display,
          fontSize: 108,
          lineHeight: 0.7,
          color: theme.colors.accent1,
          fontWeight: 800,
        }}
      >
        “
      </div>

      <div
        style={{
          fontSize: imageUrl ? 50 : 58,
          fontWeight: 700,
          lineHeight: 1.28,
          color: theme.colors.cardInk,
        }}
      >
        <SmartText text={text} isDisplay />
      </div>

      <div
        style={{
          paddingTop: 22,
          borderTop: `2px solid ${hexWithAlpha(theme.colors.cardInk, 0.16)}`,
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
          <div style={{ fontFamily: theme.fonts.mono, fontSize: 40, fontWeight: 700, color: theme.colors.cardMuted }}>
            SOURCE {sourceId.toUpperCase()}
          </div>
        )}
      </div>
    </CardFrame>
  );

  if (imageUrl) {
    return (
      <AbsoluteFill style={{ padding: theme.margin, justifyContent: "center" }}>
        <div style={{ display: "grid", gridTemplateColumns: "0.75fr 1.25fr", gap: 48, alignItems: "center" }}>
          <FramedMedia imageUrl={imageUrl} caption={attribution || undefined} height={540} cutoutStyle={cutoutStyle} />
          {quoteCard}
        </div>
      </AbsoluteFill>
    );
  }

  return <AbsoluteFill style={{ padding: theme.margin, justifyContent: "center" }}>{quoteCard}</AbsoluteFill>;
};
