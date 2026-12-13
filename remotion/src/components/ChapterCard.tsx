import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { CardFrame, useTheme } from "../theme";
import { hexWithAlpha } from "../utils/colorGuard";
import { type CutoutStyle, FramedMedia, TornTapeBadge } from "./FramedMedia";
import { SmartText } from "./SmartText";

export interface ChapterCardProps {
  text?: string;
  subtitle?: string;
  number?: string | number;
  imageUrl?: string;
  cutoutStyle?: CutoutStyle;
  scanner?: boolean;
}

export const ChapterCard: React.FC<ChapterCardProps> = ({
  text = "Chapter",
  subtitle = "",
  number = 1,
  imageUrl,
  cutoutStyle = "auto",
  scanner = false,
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

  const numBadge = `CH ${String(number).padStart(2, "0")}`;

  return (
    <AbsoluteFill style={{ padding: theme.margin, justifyContent: "center", alignItems: "center" }}>
      {/* Giant translucent numeral behind card for editorial depth */}
      <div
        style={{
          position: "absolute",
          right: theme.margin + 20,
          top: 40,
          fontFamily: theme.fonts.mono,
          fontSize: 320,
          fontWeight: 900,
          color: hexWithAlpha(theme.colors.accent1, theme.colors.isDark ? 0.12 : 0.14),
          lineHeight: 1,
          pointerEvents: "none",
          zIndex: 1,
        }}
      >
        {String(number).padStart(2, "0")}
      </div>

      <div
        style={{
          width: "100%",
          display: imageUrl ? "grid" : "block",
          gridTemplateColumns: imageUrl ? "1.1fr 0.9fr" : undefined,
          gap: 48,
          alignItems: "center",
          position: "relative",
          zIndex: 3,
        }}
      >
        <CardFrame
          accentBar
          style={{
            width: "100%",
            padding: "62px 68px",
            display: "flex",
            flexDirection: "column",
            gap: 26,
            opacity: interpolate(p, [0, 0.3], [0, 1], { extrapolateRight: "clamp" }),
            transform: `translateY(${interpolate(p, [0, 1], [32, 0])}px)`,
          }}
        >
          <div style={{ display: "flex", alignItems: "center", gap: 24 }}>
            <TornTapeBadge text={numBadge} />
            <div
              style={{
                flex: 1,
                height: Math.max(4, theme.stroke),
                backgroundColor: hexWithAlpha(theme.colors.cardInk, 0.16),
                overflow: "hidden",
              }}
            >
              <div style={{ width: `${lineW}%`, height: "100%", backgroundColor: theme.colors.accent2 }} />
            </div>
          </div>

          <div style={{ fontSize: imageUrl ? 72 : 84, fontWeight: 800, lineHeight: 1.12, color: theme.colors.cardInk }}>
            <SmartText text={text} isDisplay />
          </div>

          {subtitle && (
            <div style={{ fontSize: 44, fontWeight: 600, lineHeight: 1.35, color: theme.colors.cardMuted }}>
              <SmartText text={subtitle} />
            </div>
          )}
        </CardFrame>

        {imageUrl && <FramedMedia imageUrl={imageUrl} height={580} cutoutStyle={cutoutStyle} scanner={scanner} />}
      </div>
    </AbsoluteFill>
  );
};
