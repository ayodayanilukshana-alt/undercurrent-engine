import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { CardFrame, useTheme } from "../theme";
import { hexWithAlpha } from "../utils/colorGuard";
import { type CutoutStyle, FramedMedia, TornTapeBadge } from "./FramedMedia";
import { SmartText } from "./SmartText";

export interface TitleProps {
  text?: string;
  subtitle?: string;
  kicker?: string;
  number?: string | number;
  imageUrl?: string;
  mediaBadge?: string;
  cutoutStyle?: CutoutStyle;
  scanner?: boolean;
  watermark?: string;
}

export const Title: React.FC<TitleProps> = ({
  text = "Untitled Documentary",
  subtitle = "",
  kicker = "",
  number,
  imageUrl,
  mediaBadge,
  cutoutStyle = "auto",
  scanner = false,
  watermark,
}) => {
  const theme = useTheme();
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const intro = interpolate(frame, [0, theme.durationFrames], [0, 1], {
    extrapolateRight: "clamp",
    easing: theme.ease,
  });
  const pop = spring({ frame, fps, config: { damping: 13, stiffness: 220 } });
  const ruleW = interpolate(frame, [4, Math.max(12, theme.durationFrames + 6)], [0, 100], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: theme.ease,
  });

  if (imageUrl) {
    return (
      <AbsoluteFill style={{ padding: theme.margin, justifyContent: "center" }}>
        {/* Giant layered editorial text BEHIND the focal cutout (Z-depth cinema look) */}
        {watermark && (
          <div
            style={{
              position: "absolute",
              top: 72,
              left: theme.margin,
              right: theme.margin,
              fontFamily: theme.fonts.display,
              fontSize: 168,
              fontWeight: 900,
              lineHeight: 0.95,
              color: hexWithAlpha(theme.colors.ink, theme.colors.isDark ? 0.14 : 0.11),
              zIndex: 1,
              pointerEvents: "none",
              transform: `translateY(${interpolate(intro, [0, 1], [30, 0])}px)`,
            }}
          >
            {watermark}
          </div>
        )}

        <div
          style={{
            display: "grid",
            gridTemplateColumns: "1.12fr 0.88fr",
            gap: 56,
            alignItems: "center",
            position: "relative",
            zIndex: 3,
          }}
        >
          <CardFrame
            accentBar
            tiltDeg={theme.world === "vintage_collage" ? -0.8 : 0}
            style={{
              padding: "54px 58px",
              transform: `translateY(${interpolate(intro, [0, 1], [36, 0])}px) scale(${interpolate(pop, [0, 1], [0.95, 1])})`,
              opacity: interpolate(intro, [0, 0.3], [0, 1], { extrapolateRight: "clamp" }),
            }}
          >
            {(kicker || number !== undefined) && (
              <div style={{ display: "flex", alignItems: "center", gap: 18, marginBottom: 24, flexWrap: "wrap" }}>
                {number !== undefined && (
                  <span
                    style={{
                      fontFamily: theme.fonts.mono,
                      fontSize: 40,
                      fontWeight: 800,
                      backgroundColor: theme.colors.accent1,
                      color: theme.colors.inkOnAccent1,
                      padding: "6px 20px",
                      borderRadius: theme.radius,
                    }}
                  >
                    {String(number).padStart(2, "0")}
                  </span>
                )}
                {kicker && <TornTapeBadge text={kicker} />}
              </div>
            )}

            <div style={{ fontSize: 80, fontWeight: 800, lineHeight: 1.08, color: theme.colors.cardInk }}>
              <SmartText text={text} isDisplay />
            </div>

            <div
              style={{
                width: `${ruleW}%`,
                maxWidth: 420,
                height: Math.max(5, theme.stroke * 1.6),
                backgroundColor: theme.colors.accent1,
                marginTop: 28,
                marginBottom: subtitle ? 26 : 0,
                borderRadius: theme.radius,
              }}
            />

            {subtitle && (
              <div style={{ fontSize: 42, fontWeight: 600, lineHeight: 1.32, color: theme.colors.cardMuted }}>
                <SmartText text={subtitle} />
              </div>
            )}
          </CardFrame>

          <FramedMedia
            imageUrl={imageUrl}
            badge={mediaBadge}
            height={660}
            cutoutStyle={cutoutStyle}
            scanner={scanner}
          />
        </div>
      </AbsoluteFill>
    );
  }

  return (
    <AbsoluteFill style={{ padding: theme.margin, justifyContent: "center", alignItems: "flex-start" }}>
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
          <div style={{ display: "flex", alignItems: "center", gap: 20, marginBottom: 26, flexWrap: "wrap" }}>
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
            {kicker && <TornTapeBadge text={kicker} />}
          </div>
        )}

        <div style={{ fontSize: 92, fontWeight: 800, lineHeight: 1.08, color: theme.colors.cardInk }}>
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
          <div style={{ fontSize: 46, fontWeight: 600, lineHeight: 1.32, color: theme.colors.cardMuted, maxWidth: 1420 }}>
            <SmartText text={subtitle} />
          </div>
        )}
      </CardFrame>
    </AbsoluteFill>
  );
};
