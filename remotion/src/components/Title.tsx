import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { useTheme } from "../theme";
import { hexWithAlpha } from "../utils/colorGuard";
import { FullBleedBackdrop, TornTapeBadge } from "./FramedMedia";
import { SmartText } from "./SmartText";

export interface TitleProps {
  text?: string;
  subtitle?: string;
  kicker?: string;
  number?: string | number;
  imageUrl?: string;
  watermark?: string;
}

export const Title: React.FC<TitleProps> = ({
  text = "Untitled Documentary",
  subtitle = "",
  kicker = "",
  number,
  imageUrl,
  watermark,
}) => {
  const theme = useTheme();
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  // Staggered sub-beats across the scene: 0% backdrop -> 15% kicker -> 25% giant headline -> 48% rule & subtitle
  const kickerSp = spring({ frame: Math.max(0, frame - Math.round(durationInFrames * 0.08)), fps, config: { damping: 12, stiffness: 240 } });
  const headSp = spring({ frame: Math.max(0, frame - Math.round(durationInFrames * 0.16)), fps, config: { damping: 13, stiffness: 210 } });
  const ruleP = interpolate(frame, [Math.round(durationInFrames * 0.34), Math.round(durationInFrames * 0.62)], [0, 100], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: theme.ease,
  });
  const subSp = spring({ frame: Math.max(0, frame - Math.round(durationInFrames * 0.44)), fps, config: { damping: 14, stiffness: 190 } });

  const fgColor = theme.colors.isDark && imageUrl ? "#FFFFFF" : theme.colors.ink;
  const subColor = theme.colors.isDark && imageUrl ? "#E2E8F0" : hexWithAlpha(theme.colors.ink, 0.84);

  return (
    <AbsoluteFill>
      <FullBleedBackdrop imageUrl={imageUrl} darkness={0.60} />

      {/* Giant Z-depth background watermark layered behind foreground headline */}
      {watermark && (
        <div
          style={{
            position: "absolute",
            top: 84,
            left: theme.margin,
            right: theme.margin,
            fontFamily: theme.fonts.display,
            fontSize: 210,
            fontWeight: 900,
            lineHeight: 0.92,
            color: hexWithAlpha(fgColor, 0.11),
            pointerEvents: "none",
            transform: `translateX(${interpolate(frame, [0, durationInFrames], [40, -60])}px)`,
          }}
        >
          {watermark}
        </div>
      )}

      <AbsoluteFill
        style={{
          padding: theme.margin,
          justifyContent: "flex-end",
          alignItems: "flex-start",
          paddingBottom: theme.margin + 40,
        }}
      >
        {(kicker || number !== undefined) && (
          <div
            style={{
              display: "flex",
              alignItems: "center",
              gap: 20,
              marginBottom: 28,
              transform: `scale(${interpolate(kickerSp, [0, 1], [0.78, 1])})`,
              opacity: interpolate(kickerSp, [0, 0.3], [0, 1], { extrapolateRight: "clamp" }),
            }}
          >
            {number !== undefined && (
              <span
                style={{
                  fontFamily: theme.fonts.mono,
                  fontSize: 40,
                  fontWeight: 800,
                  backgroundColor: theme.colors.accent1,
                  color: theme.colors.inkOnAccent1,
                  padding: "8px 22px",
                  borderRadius: theme.radius,
                }}
              >
                {String(number).padStart(2, "0")}
              </span>
            )}
            {kicker && <TornTapeBadge text={kicker} />}
          </div>
        )}

        <div
          style={{
            fontSize: 98,
            fontWeight: 900,
            lineHeight: 1.04,
            color: fgColor,
            maxWidth: 1580,
            textShadow: imageUrl ? "0 14px 42px rgba(0,0,0,0.88)" : "none",
            transform: `translateY(${interpolate(headSp, [0, 1], [48, 0])}px)`,
            opacity: interpolate(headSp, [0, 0.3], [0, 1], { extrapolateRight: "clamp" }),
          }}
        >
          <SmartText text={text} isDisplay />
        </div>

        <div
          style={{
            width: `${ruleP}%`,
            maxWidth: 580,
            height: Math.max(6, theme.stroke * 1.8),
            backgroundColor: theme.colors.accent1,
            marginTop: 32,
            marginBottom: subtitle ? 28 : 0,
            borderRadius: theme.radius,
          }}
        />

        {subtitle && (
          <div
            style={{
              fontSize: 46,
              fontWeight: 600,
              lineHeight: 1.32,
              color: subColor,
              maxWidth: 1440,
              textShadow: imageUrl ? "0 6px 24px rgba(0,0,0,0.9)" : "none",
              transform: `translateY(${interpolate(subSp, [0, 1], [30, 0])}px)`,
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
