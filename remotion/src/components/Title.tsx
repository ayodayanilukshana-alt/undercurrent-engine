import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { SafeFrame, TYPE_SCALE, useTheme } from "../theme";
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

  const kickerSp = spring({ frame: Math.max(0, frame - Math.round(durationInFrames * 0.08)), fps, config: { damping: 12, stiffness: 240 } });
  const headSp = spring({ frame: Math.max(0, frame - Math.round(durationInFrames * 0.16)), fps, config: { damping: 13, stiffness: 210 } });
  const ruleP = interpolate(frame, [Math.round(durationInFrames * 0.34), Math.round(durationInFrames * 0.62)], [0, 100], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: theme.ease,
  });
  const subSp = spring({ frame: Math.max(0, frame - Math.round(durationInFrames * 0.44)), fps, config: { damping: 14, stiffness: 190 } });

  const useDarkScrim = Boolean(imageUrl) || theme.colors.isDark;
  const fgColor = useDarkScrim ? "#FFFFFF" : theme.colors.ink;
  const subColor = useDarkScrim ? "#E2E8F0" : hexWithAlpha(theme.colors.ink, 0.84);

  return (
    <AbsoluteFill>
      <FullBleedBackdrop imageUrl={imageUrl} darkness={0.62} />

      {/* Strong directional dark gradient scrim behind the text zone */}
      {useDarkScrim && (
        <AbsoluteFill
          style={{
            background: "linear-gradient(90deg, rgba(10,12,18,0.86) 0%, rgba(10,12,18,0.68) 65%, rgba(10,12,18,0.35) 100%)",
            pointerEvents: "none",
            zIndex: 1,
          }}
        />
      )}

      {/* Giant Z-depth background watermark layered behind foreground headline */}
      {watermark && (
        <div
          style={{
            position: "absolute",
            top: 88,
            left: 128,
            right: 128,
            fontFamily: theme.fonts.display,
            fontSize: 200,
            fontWeight: 900,
            lineHeight: 0.92,
            color: hexWithAlpha(fgColor, 0.09),
            pointerEvents: "none",
            transform: `translateX(${interpolate(frame, [0, durationInFrames], [30, -40])}px)`,
            zIndex: 2,
          }}
        >
          {watermark}
        </div>
      )}

      <SafeFrame style={{ justifyContent: "flex-end", alignItems: "flex-start" }}>
        {(kicker || number !== undefined) && (
          <div
            style={{
              display: "flex",
              alignItems: "center",
              gap: 18,
              marginBottom: 24,
              transform: `scale(${interpolate(kickerSp, [0, 1], [0.85, 1])})`,
              opacity: interpolate(kickerSp, [0, 0.3], [0, 1], { extrapolateRight: "clamp" }),
            }}
          >
            {number !== undefined && (
              <span
                style={{
                  fontFamily: theme.fonts.mono,
                  fontSize: TYPE_SCALE.eyebrow.fontSize,
                  fontWeight: TYPE_SCALE.eyebrow.fontWeight,
                  letterSpacing: TYPE_SCALE.eyebrow.letterSpacing,
                  textTransform: "uppercase",
                  backgroundColor: theme.colors.accent1,
                  color: theme.colors.inkOnAccent1,
                  padding: "7px 16px",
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
            fontSize: TYPE_SCALE.heroTitle.fontSize,
            fontWeight: TYPE_SCALE.heroTitle.fontWeight,
            lineHeight: TYPE_SCALE.heroTitle.lineHeight,
            maxWidth: TYPE_SCALE.heroTitle.maxWidth,
            textWrap: "balance",
            color: fgColor,
            textShadow: useDarkScrim ? "0 10px 32px rgba(0,0,0,0.85)" : "none",
            transform: `translateY(${interpolate(headSp, [0, 1], [38, 0])}px)`,
            opacity: interpolate(headSp, [0, 0.3], [0, 1], { extrapolateRight: "clamp" }),
          }}
        >
          <SmartText text={text} isDisplay />
        </div>

        <div
          style={{
            width: `${ruleP}%`,
            maxWidth: 480,
            height: Math.max(5, theme.stroke * 1.6),
            backgroundColor: theme.colors.accent1,
            marginTop: 28,
            marginBottom: subtitle ? 24 : 0,
            borderRadius: theme.radius,
          }}
        />

        {subtitle && (
          <div
            style={{
              fontSize: TYPE_SCALE.body.fontSize,
              fontWeight: TYPE_SCALE.body.fontWeight,
              lineHeight: TYPE_SCALE.body.lineHeight,
              maxWidth: TYPE_SCALE.body.maxWidth,
              textWrap: "balance",
              color: subColor,
              textShadow: useDarkScrim ? "0 4px 18px rgba(0,0,0,0.85)" : "none",
              transform: `translateY(${interpolate(subSp, [0, 1], [24, 0])}px)`,
              opacity: interpolate(subSp, [0, 0.3], [0, 1], { extrapolateRight: "clamp" }),
            }}
          >
            <SmartText text={subtitle} />
          </div>
        )}
      </SafeFrame>
    </AbsoluteFill>
  );
};
