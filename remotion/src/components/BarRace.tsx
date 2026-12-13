import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { CardFrame, useTheme } from "../theme";
import { hexWithAlpha } from "../utils/colorGuard";
import { FramedMedia } from "./FramedMedia";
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
  imageUrl?: string;
}

export const BarRace: React.FC<BarRaceProps> = ({
  title = "",
  unit = "",
  series = [],
  imageUrl,
}) => {
  const theme = useTheme();
  const frame = useCurrentFrame();

  const items = [...series].slice(0, 5);
  const maxVal = Math.max(1, ...items.map((s) => Number(s.value) || 0));

  return (
    <AbsoluteFill style={{ padding: theme.margin, justifyContent: "center" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 36, marginBottom: 38 }}>
        {title && (
          <div style={{ fontSize: 56, fontWeight: 800, color: theme.colors.ink, flex: 1 }}>
            <SmartText text={title} isDisplay />
          </div>
        )}
        {imageUrl && (
          <div style={{ width: 320, flexShrink: 0 }}>
            <FramedMedia imageUrl={imageUrl} height={190} />
          </div>
        )}
      </div>

      <CardFrame style={{ padding: "48px 56px", display: "flex", flexDirection: "column", gap: 34 }}>
        {items.map((item, i) => {
          const p = interpolate(frame, [i * 3, Math.max(18, i * 3 + 22)], [0, 1], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
            easing: theme.ease,
          });
          const pct = Math.max(4, (item.value / maxVal) * 100 * p);
          const isHl = item.highlight ?? i === 0;
          const barColor = isHl ? theme.colors.accent1 : theme.colors.accent2;
          const displayVal = Math.round(item.value * p * 10) / 10;

          return (
            <div key={i} style={{ display: "flex", alignItems: "center", gap: 28 }}>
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
                }}
              >
                <div
                  style={{
                    width: `${pct}%`,
                    height: "100%",
                    backgroundColor: barColor,
                    borderRadius: theme.radius,
                    boxShadow: theme.world === "dark_tactical_ui" && isHl ? `0 0 24px ${hexWithAlpha(barColor, 0.55)}` : "none",
                  }}
                />
              </div>

              <div
                style={{
                  width: 240,
                  textAlign: "right",
                  fontFamily: theme.fonts.mono,
                  fontSize: 42,
                  fontWeight: 700,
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
    </AbsoluteFill>
  );
};
