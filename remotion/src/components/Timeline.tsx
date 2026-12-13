import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { CardFrame, useTheme } from "../theme";
import { hexWithAlpha } from "../utils/colorGuard";
import { FramedMedia, FullBleedBackdrop, RedMarkerOval } from "./FramedMedia";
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

      <AbsoluteFill style={{ padding: theme.margin, justifyContent: "center", gap: 36, zIndex: 2 }}>
        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            gap: 36,
            opacity: interpolate(titleSp, [0, 0.35], [0, 1], { extrapolateRight: "clamp" }),
            transform: `translateY(${interpolate(titleSp, [0, 1], [22, 0])}px)`,
          }}
        >
          {title && (
            <div style={{ fontFamily: theme.fonts.display, fontSize: 60, fontWeight: 900, color: fgColor, flex: 1 }}>
              <SmartText text={title} isDisplay />
            </div>
          )}
          {imageUrl && (
            <div style={{ width: 320, flexShrink: 0, transform: "rotate(-1.8deg)" }}>
              <FramedMedia imageUrl={imageUrl} height={180} />
            </div>
          )}
        </div>

        <div style={{ position: "relative", width: "100%", paddingTop: 32, paddingBottom: 24 }}>
          <div
            style={{
              position: "relative",
              width: "100%",
              height: Math.max(8, theme.stroke * 2),
              backgroundColor: hexWithAlpha(fgColor, 0.22),
              borderRadius: theme.radius,
              marginBottom: 48,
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
              // Stagger milestone pop-ins evenly across 10%..65% of the scene
              const stepFrac = 0.1 + (i / Math.max(1, items.length)) * 0.55;
              const sp = spring({
                frame: Math.max(0, frame - Math.round(durationInFrames * stepFrac)),
                fps,
                config: { damping: 13, stiffness: 215 },
              });
              const isActive = highlight === i || (highlight === undefined && i === items.length - 1);
              const datePill = (
                <div
                  style={{
                    fontFamily: theme.fonts.mono,
                    fontSize: 42,
                    fontWeight: 800,
                    color: isActive
                      ? theme.world === "vintage_collage"
                        ? theme.colors.danger
                        : theme.colors.accent1
                      : theme.colors.accent2,
                  }}
                >
                  {ev.date}
                </div>
              );

              return (
                <div
                  key={i}
                  style={{
                    transform: `translateY(${interpolate(sp, [0, 1], [44, 0])}px) scale(${interpolate(sp, [0, 1], [0.92, 1])})`,
                    opacity: interpolate(sp, [0, 0.35], [0, 1], { extrapolateRight: "clamp" }),
                  }}
                >
                  <div
                    style={{
                      width: 28,
                      height: 28,
                      borderRadius: 999,
                      backgroundColor: isActive ? theme.colors.accent1 : theme.colors.accent2,
                      border: `4px solid ${theme.colors.bg}`,
                      marginTop: -64,
                      marginBottom: 28,
                      boxShadow: isActive ? `0 0 18px ${theme.colors.accent1}` : "none",
                    }}
                  />
                  <CardFrame
                    accentBar={isActive}
                    tiltDeg={theme.world === "vintage_collage" ? (i % 2 === 0 ? -0.7 : 0.7) : 0}
                    style={{
                      padding: "28px 26px",
                      minHeight: 240,
                      display: "flex",
                      flexDirection: "column",
                      gap: 16,
                    }}
                  >
                    {isActive ? <RedMarkerOval delayFrac={Math.min(0.82, stepFrac + 0.18)}>{datePill}</RedMarkerOval> : datePill}
                    <div style={{ fontSize: 40, fontWeight: 700, lineHeight: 1.24, color: theme.colors.cardInk }}>
                      <SmartText text={ev.label} />
                    </div>
                  </CardFrame>
                </div>
              );
            })}
          </div>
        </div>

        {citation && (
          <div style={{ fontFamily: theme.fonts.mono, fontSize: 40, fontWeight: 700, color: mutedFg }}>
            {citation}
          </div>
        )}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
