import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { CardFrame, useTheme } from "../theme";
import { hexWithAlpha } from "../utils/colorGuard";
import { FramedMedia } from "./FramedMedia";
import { SmartText } from "./SmartText";

export interface TimelineEvent {
  date: string;
  label: string;
}

export interface TimelineProps {
  title?: string;
  events?: TimelineEvent[];
  highlight?: number;
  imageUrl?: string;
}

export const Timeline: React.FC<TimelineProps> = ({
  title = "",
  events = [],
  highlight,
  imageUrl,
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
    <AbsoluteFill style={{ padding: theme.margin, justifyContent: "center" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 36, marginBottom: 42 }}>
        {title && (
          <div style={{ fontSize: 58, fontWeight: 800, color: theme.colors.ink, flex: 1 }}>
            <SmartText text={title} isDisplay />
          </div>
        )}
        {imageUrl && (
          <div style={{ width: 320, flexShrink: 0 }}>
            <FramedMedia imageUrl={imageUrl} height={190} />
          </div>
        )}
      </div>

      <div style={{ position: "relative", width: "100%", paddingTop: 32, paddingBottom: 32 }}>
        <div
          style={{
            position: "relative",
            width: "100%",
            height: Math.max(6, theme.stroke * 2),
            backgroundColor: hexWithAlpha(theme.colors.ink, 0.2),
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
                  tiltDeg={theme.world === "vintage_collage" ? (i % 2 === 0 ? -0.7 : 0.7) : 0}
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
                      fontWeight: 800,
                      color: isActive ? theme.colors.danger : theme.colors.accent2,
                    }}
                  >
                    {ev.date}
                  </div>
                  <div style={{ fontSize: 40, fontWeight: 600, lineHeight: 1.28, color: theme.colors.cardInk }}>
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
