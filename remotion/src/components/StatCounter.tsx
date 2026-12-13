import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { CardFrame, useTheme } from "../theme";
import { hexWithAlpha } from "../utils/colorGuard";
import { SmartText } from "./SmartText";

export interface StatCounterProps {
  value?: number;
  from?: number;
  to?: number;
  unit?: string;
  label?: string;
  comparison?: string;
  decimals?: number;
  claim_id?: string;
}

export const StatCounter: React.FC<StatCounterProps> = ({
  value,
  from = 0,
  to,
  unit = "",
  label = "",
  comparison = "",
  decimals,
  claim_id,
}) => {
  const theme = useTheme();
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const target = to !== undefined ? to : value !== undefined ? value : 0;
  const p = interpolate(frame, [2, Math.max(20, theme.durationFrames + 14)], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: theme.ease,
  });
  const sp = spring({ frame, fps, config: { damping: 14, stiffness: 180 } });
  const current = from + (target - from) * p;
  const inferredDecimals =
    decimals !== undefined ? decimals : Number.isInteger(target) && Number.isInteger(from) ? 0 : 1;
  const formatted = current.toLocaleString("en-US", {
    minimumFractionDigits: inferredDecimals,
    maximumFractionDigits: inferredDecimals,
  });

  return (
    <AbsoluteFill style={{ padding: theme.margin, justifyContent: "center", alignItems: "center" }}>
      <CardFrame
        accentBar
        style={{
          width: "100%",
          padding: "72px 80px",
          display: "flex",
          flexDirection: "column",
          gap: 28,
          transform: `scale(${interpolate(sp, [0, 1], [0.95, 1])})`,
          opacity: interpolate(sp, [0, 0.3], [0, 1], { extrapolateRight: "clamp" }),
        }}
      >
        {label && (
          <div style={{ fontSize: 48, fontWeight: 700, color: theme.colors.muted }}>
            <SmartText text={label} />
          </div>
        )}

        <div style={{ display: "flex", alignItems: "baseline", gap: 28, flexWrap: "wrap" }}>
          <div
            style={{
              fontFamily: theme.fonts.mono,
              fontSize: 156,
              fontWeight: 700,
              lineHeight: 1.0,
              color: theme.colors.accent1,
              fontVariantNumeric: "tabular-nums",
            }}
          >
            {formatted}
          </div>
          {unit && (
            <div style={{ fontFamily: theme.fonts.display, fontSize: 64, fontWeight: 700, color: theme.colors.ink }}>
              <SmartText text={unit} isDisplay />
            </div>
          )}
        </div>

        {(comparison || claim_id) && (
          <div
            style={{
              marginTop: 12,
              paddingTop: 24,
              borderTop: `2px solid ${hexWithAlpha(theme.colors.ink, 0.16)}`,
              display: "flex",
              justifyContent: "space-between",
              alignItems: "center",
              gap: 24,
              flexWrap: "wrap",
            }}
          >
            {comparison && (
              <div style={{ fontSize: 42, fontWeight: 600, color: theme.colors.ink }}>
                <SmartText text={comparison} />
              </div>
            )}
            {claim_id && (
              <div
                style={{
                  fontFamily: theme.fonts.mono,
                  fontSize: 40,
                  fontWeight: 700,
                  color: theme.colors.accent2,
                }}
              >
                [{claim_id}]
              </div>
            )}
          </div>
        )}
      </CardFrame>
    </AbsoluteFill>
  );
};
