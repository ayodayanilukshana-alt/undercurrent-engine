import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { CardFrame, useTheme } from "../theme";
import { hexWithAlpha } from "../utils/colorGuard";
import { FramedMedia, FullBleedBackdrop, TornTapeBadge } from "./FramedMedia";
import { SmartText } from "./SmartText";

export interface BarSeriesItem {
  label: string;
  value: number;
  highlight?: boolean;
}

export interface BarRaceProps {
  title?: string;
  unit?: string;
  series?: BarSeriesItem[];
  citation?: string;
  imageUrl?: string;
}

export const BarRace: React.FC<BarRaceProps> = ({
  title = "",
  unit = "",
  series = [],
  citation = "",
  imageUrl,
}) => {
  const theme = useTheme();
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  const items = [...series].slice(0, 5);
  const maxVal = Math.max(1, ...items.map((s) => Number(s.value) || 0));

  const titleSp = spring({
    frame: Math.max(0, frame - Math.round(durationInFrames * 0.04)),
    fps,
    config: { damping: 14, stiffness: 210 },
  });
  const citeSp = spring({
    frame: Math.max(0, frame - Math.round(durationInFrames * 0.60)),
    fps,
    config: { damping: 14, stiffness: 200 },
  });

  const fgColor = theme.colors.isDark && imageUrl ? "#FFFFFF" : theme.colors.ink;
  const mutedFg = theme.colors.isDark && imageUrl ? "#CBD5E1" : hexWithAlpha(theme.colors.ink, 0.78);

  return (
    <AbsoluteFill>
      <FullBleedBackdrop imageUrl={imageUrl} darkness={0.72} />

      <AbsoluteFill style={{ padding: theme.margin, justifyContent: "center", gap: 32, zIndex: 2 }}>
        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "flex-end",
            gap: 36,
            opacity: interpolate(titleSp, [0, 0.35], [0, 1], { extrapolateRight: "clamp" }),
            transform: `translateY(${interpolate(titleSp, [0, 1], [24, 0])}px)`,
          }}
        >
          <div style={{ display: "flex", flexDirection: "column", gap: 14, flex: 1 }}>
            {unit && <TornTapeBadge text={unit.toUpperCase()} />}
            {title && (
              <div style={{ fontFamily: theme.fonts.display, fontSize: 60, fontWeight: 900, color: fgColor }}>
                <SmartText text={title} isDisplay />
              </div>
            )}
          </div>
          {imageUrl && (
            <div style={{ width: 320, flexShrink: 0, transform: "rotate(1.6deg)" }}>
              <FramedMedia imageUrl={imageUrl} height={180} />
            </div>
          )}
        </div>

        <CardFrame style={{ padding: "44px 52px", display: "flex", flexDirection: "column", gap: 30 }}>
          {items.map((item, i) => {
            // Stagger bar races across 14%..68% of the scene so rows race into view sequentially
            const startF = Math.round(durationInFrames * (0.12 + i * 0.08));
            const endF = Math.max(startF + 16, Math.round(durationInFrames * (0.44 + i * 0.08)));
            const p = interpolate(frame, [startF, endF], [0, 1], {
              extrapolateLeft: "clamp",
              extrapolateRight: "clamp",
              easing: theme.ease,
            });
            const rowSp = spring({
              frame: Math.max(0, frame - Math.round(durationInFrames * (0.08 + i * 0.06))),
              fps,
              config: { damping: 14, stiffness: 200 },
            });
            const pct = Math.max(4, (item.value / maxVal) * 100 * p);
            const isHl = item.highlight ?? i === 0;
            const barColor = isHl ? theme.colors.accent1 : theme.colors.accent2;
            const displayVal = Math.round(item.value * p * 10) / 10;

            return (
              <div
                key={i}
                style={{
                  display: "flex",
                  alignItems: "center",
                  gap: 28,
                  opacity: interpolate(rowSp, [0, 0.35], [0, 1], { extrapolateRight: "clamp" }),
                  transform: `translateX(${interpolate(rowSp, [0, 1], [-24, 0])}px)`,
                }}
              >
                <div
                  style={{
                    width: 340,
                    fontSize: 42,
                    fontWeight: 700,
                    color: theme.colors.cardInk,
                    flexShrink: 0,
                  }}
                >
                  <SmartText text={item.label} />
                </div>

                <div
                  style={{
                    flex: 1,
                    height: 58,
                    backgroundColor: hexWithAlpha(theme.colors.cardInk, 0.12),
                    borderRadius: theme.radius,
                    overflow: "hidden",
                    position: "relative",
                  }}
                >
                  <div
                    style={{
                      width: `${pct}%`,
                      height: "100%",
                      backgroundColor: barColor,
                      borderRadius: theme.radius,
                      boxShadow: isHl ? `0 0 26px ${hexWithAlpha(barColor, 0.55)}` : "none",
                    }}
                  />
                </div>

                <div
                  style={{
                    width: 260,
                    textAlign: "right",
                    fontFamily: theme.fonts.mono,
                    fontSize: 42,
                    fontWeight: 800,
                    color: isHl ? (theme.world === "vintage_collage" ? theme.colors.danger : theme.colors.accent1) : theme.colors.cardInk,
                    fontVariantNumeric: "tabular-nums",
                    flexShrink: 0,
                  }}
                >
                  {Number.isInteger(item.value) ? Math.round(displayVal) : displayVal.toFixed(1)}
                  {unit ? ` ${unit}` : ""}
                </div>
              </div>
            );
          })}
        </CardFrame>

        {citation && (
          <div
            style={{
              fontFamily: theme.fonts.mono,
              fontSize: 40,
              fontWeight: 700,
              color: mutedFg,
              opacity: interpolate(citeSp, [0, 0.4], [0, 1], { extrapolateRight: "clamp" }),
            }}
          >
            {citation}
          </div>
        )}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
