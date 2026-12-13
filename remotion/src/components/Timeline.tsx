import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { CardFrame, useTheme } from "../theme";
import { hexWithAlpha } from "../utils/colorGuard";
import { SmartText } from "./SmartText";

export interface TimelineEvent {
  date: string;
  label: string;
}

export interface TimelineProps {
  title?: string;
  events?: TimelineEvent[];
  highlight?: number;
}

export const Timeline: React.FC<TimelineProps> = ({
  title = "",
  events = [],
  highlight,
}) => {
  const theme = useTheme();
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const items = events.slice(0, 5);
  const trackProgress = interpolate(frame, [2, Math.max(18, items.length * 6)], [0, 100], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: theme.ease,
  });

  return (
    <AbsoluteFill
      style={{
        padding: theme.margin,
        justifyContent: "center",
      }}
    >
      {title && (
        <div style={{ fontSize: 58, fontWeight: 800, color: theme.colors.ink, marginBottom: 56 }}>
          <SmartText text={title} isDisplay />
        </div>
      )}

      <div style={{ position: "relative", width: "100%", paddingTop: 40, paddingBottom: 40 }}>
        {/* Horizontal axis track */}
        <div
          style={{
            position: "relative",
            width: "100%",
            height: Math.max(6, theme.stroke * 2),
            backgroundColor: hexWithAlpha(theme.colors.ink, 0.16),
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
            }}
          />
        </div>

        {/* Milestone cards */}
        <div
          style={{
            display: "grid",
            gridTemplateColumns: `repeat(${Math.max(1, items.length)}, minmax(0, 1fr))`,
            gap: 28,
          }}
        >
          {items.map((ev, i) => {
            const sp = spring({ frame: Math.max(0, frame - i * 4), fps, config: { damping: 13, stiffness: 220 } });
            const isActive = highlight === i || (highlight === undefined && i === items.length - 1);
            return (
              <div
                key={i}
                style={{
                  transform: `translateY(${interpolate(sp, [0, 1], [36, 0])}px)`,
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
                  }}
                />
                <CardFrame
                  accentBar={isActive}
                  style={{
                    padding: "28px 26px",
                    minHeight: 230,
                    display: "flex",
                    flexDirection: "column",
                    gap: 16,
                  }}
                >
                  <div
                    style={{
                      fontFamily: theme.fonts.mono,
                      fontSize: 44,
                      fontWeight: 700,
                      color: isActive ? theme.colors.accent1 : theme.colors.accent2,
                    }}
                  >
                    {ev.date}
                  </div>
                  <div style={{ fontSize: 40, fontWeight: 600, lineHeight: 1.28, color: theme.colors.ink }}>
                    <SmartText text={ev.label} />
                  </div>
                </CardFrame>
              </div>
            );
          })}
        </div>
      </div>
    </AbsoluteFill>
  );
};
