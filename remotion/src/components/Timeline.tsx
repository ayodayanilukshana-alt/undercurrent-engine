import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { CardFrame, SafeFrame, TYPE_SCALE, useTheme } from "../theme";
import { hexWithAlpha } from "../utils/colorGuard";
import { FramedMedia, FullBleedBackdrop } from "./FramedMedia";
import { HandDrawnCircle } from "./HandDrawnCircle";
import { SmartText } from "./SmartText";

export interface TimelineEvent {
  date: string;
  label: string;
}

export interface TimelineProps {
  title?: string;
  events?: TimelineEvent[];
  highlight?: number;
  citation?: string;
  imageUrl?: string;
}

export const Timeline: React.FC<TimelineProps> = ({
  title = "",
  events = [],
  highlight,
  citation = "",
  imageUrl,
}) => {
  const theme = useTheme();
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  const items = events.slice(0, 5);
  const trackEnd = Math.max(20, Math.round(durationInFrames * 0.72));
  const trackProgress = interpolate(frame, [Math.round(durationInFrames * 0.06), trackEnd], [0, 100], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: theme.ease,
  });

  const titleSp = spring({
    frame: Math.max(0, frame - Math.round(durationInFrames * 0.04)),
    fps,
    config: { damping: 14, stiffness: 210 },
  });
  const fgColor = theme.colors.isDark && imageUrl ? "#FFFFFF" : theme.colors.ink;
  const mutedFg = theme.colors.isDark && imageUrl ? "#CBD5E1" : hexWithAlpha(theme.colors.ink, 0.78);

  return (
    <AbsoluteFill>
      <FullBleedBackdrop imageUrl={imageUrl} darkness={0.72} />

      <SafeFrame style={{ justifyContent: "center", gap: 36 }}>
        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            gap: 36,
            opacity: interpolate(titleSp, [0, 0.35], [0, 1], { extrapolateRight: "clamp" }),
            transform: `translateY(${interpolate(titleSp, [0, 1], [18, 0])}px)`,
          }}
        >
          {title && (
            <div
              style={{
                fontFamily: theme.fonts.display,
                fontSize: TYPE_SCALE.sectionTitle.fontSize,
                fontWeight: TYPE_SCALE.sectionTitle.fontWeight,
                lineHeight: TYPE_SCALE.sectionTitle.lineHeight,
                maxWidth: TYPE_SCALE.sectionTitle.maxWidth,
                textWrap: "balance",
                color: fgColor,
                flex: 1,
              }}
            >
              <SmartText text={title} isDisplay />
            </div>
          )}
          {imageUrl && (
            <div style={{ width: 280, flexShrink: 0, transform: "rotate(-1.5deg)" }}>
              <FramedMedia imageUrl={imageUrl} height={160} />
            </div>
          )}
        </div>

        <div style={{ position: "relative", width: "100%", paddingTop: 28, paddingBottom: 18 }}>
          <div
            style={{
              position: "relative",
              width: "100%",
              height: Math.max(8, theme.stroke * 2),
              backgroundColor: hexWithAlpha(fgColor, 0.22),
              borderRadius: theme.radius,
              marginBottom: 44,
            }}
          >
            <div
              style={{
                width: `${trackProgress}%`,
                height: "100%",
                backgroundColor: theme.colors.accent1,
                borderRadius: theme.radius,
                boxShadow: `0 0 20px ${hexWithAlpha(theme.colors.accent1, 0.45)}`,
              }}
            />
          </div>

          <div
            style={{
              display: "grid",
              gridTemplateColumns: `repeat(${Math.max(1, items.length)}, minmax(0, 1fr))`,
              gap: 28,
            }}
          >
            {items.map((ev, i) => {
              const stepFrac = 0.1 + (i / Math.max(1, items.length)) * 0.55;
              const sp = spring({
                frame: Math.max(0, frame - Math.round(durationInFrames * stepFrac)),
                fps,
                config: { damping: 13, stiffness: 215 },
              });
              const isActive = highlight === i || (highlight === undefined && i === items.length - 1);
              const datePill = (
                <span
                  style={{
                    fontFamily: theme.fonts.mono,
                    fontSize: 34,
                    fontWeight: 800,
                    color: isActive
                      ? theme.world === "vintage_collage"
                        ? theme.colors.danger
                        : theme.colors.accent1
                      : theme.colors.accent2,
                  }}
                >
                  {ev.date}
                </span>
              );

              return (
                <div
                  key={i}
                  style={{
                    transform: `translateY(${interpolate(sp, [0, 1], [34, 0])}px)`,
                    opacity: interpolate(sp, [0, 0.35], [0, 1], { extrapolateRight: "clamp" }),
                  }}
                >
                  <div
                    style={{
                      width: 26,
                      height: 26,
                      borderRadius: 999,
                      backgroundColor: isActive ? theme.colors.accent1 : theme.colors.accent2,
                      border: `4px solid ${theme.colors.bg}`,
                      marginTop: -60,
                      marginBottom: 24,
                      boxShadow: isActive ? `0 0 18px ${theme.colors.accent1}` : "none",
                    }}
                  />
                  <CardFrame
                    accentBar={isActive}
                    tiltDeg={theme.world === "vintage_collage" ? (i % 2 === 0 ? -0.6 : 0.6) : 0}
                    style={{
                      padding: "28px 28px",
                      minHeight: 220,
                      display: "flex",
                      flexDirection: "column",
                      alignItems: "flex-start",
                      gap: 18,
                    }}
                  >
                    {isActive ? <HandDrawnCircle delayFrac={Math.min(0.82, stepFrac + 0.18)}>{datePill}</HandDrawnCircle> : datePill}
                    <div style={{ fontSize: 32, fontWeight: 700, lineHeight: 1.32, color: theme.colors.cardInk }}>
                      <SmartText text={ev.label} />
                    </div>
                  </CardFrame>
                </div>
              );
            })}
          </div>
        </div>

        {citation && (
          <div
            style={{
              fontFamily: theme.fonts.mono,
              fontSize: TYPE_SCALE.caption.fontSize,
              fontWeight: TYPE_SCALE.caption.fontWeight,
              color: mutedFg,
            }}
          >
            {citation}
          </div>
        )}
      </SafeFrame>
    </AbsoluteFill>
  );
};
