import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { SafeFrame, TYPE_SCALE, useTheme } from "../theme";
import { hexWithAlpha } from "../utils/colorGuard";
import { type CutoutStyle, FramedMedia, FullBleedBackdrop, TornTapeBadge } from "./FramedMedia";
import { HandDrawnCircle } from "./HandDrawnCircle";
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
  citation?: string;
  imageUrl?: string;
  cutoutStyle?: CutoutStyle;
  redCircle?: boolean;
}

export const StatCounter: React.FC<StatCounterProps> = ({
  value,
  from = 0,
  to,
  unit = "",
  label = "",
  comparison = "",
  decimals,
  claim_id: _claimId,
  citation = "",
  imageUrl,
  cutoutStyle = "auto",
  redCircle = false,
}) => {
  const theme = useTheme();
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  const target = to !== undefined ? to : value !== undefined ? value : 0;

  const countEnd = Math.max(18, Math.round(durationInFrames * 0.54));
  const p = interpolate(frame, [Math.round(durationInFrames * 0.08), countEnd], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: theme.ease,
  });

  const labelSp = spring({
    frame: Math.max(0, frame - Math.round(durationInFrames * 0.06)),
    fps,
    config: { damping: 14, stiffness: 220 },
  });
  const numSp = spring({
    frame: Math.max(0, frame - Math.round(durationInFrames * 0.12)),
    fps,
    config: { damping: 13, stiffness: 190 },
  });
  const compSp = spring({
    frame: Math.max(0, frame - Math.round(durationInFrames * 0.46)),
    fps,
    config: { damping: 14, stiffness: 200 },
  });

  const current = from + (target - from) * p;
  const inferredDecimals =
    decimals !== undefined ? decimals : Number.isInteger(target) && Number.isInteger(from) ? 0 : 1;
  const formatted = current.toLocaleString("en-US", {
    minimumFractionDigits: inferredDecimals,
    maximumFractionDigits: inferredDecimals,
  });

  const fgColor = theme.colors.isDark && imageUrl ? "#FFFFFF" : theme.colors.ink;
  const mutedFg = theme.colors.isDark && imageUrl ? "#CBD5E1" : hexWithAlpha(theme.colors.ink, 0.78);
  const accentNumberColor =
    theme.colors.isDark || theme.world !== "vintage_collage" ? theme.colors.accent1 : theme.colors.danger;

  const numberNode = (
    <span
      style={{
        fontFamily: theme.fonts.mono,
        fontSize: TYPE_SCALE.giantStat.fontSize,
        fontWeight: TYPE_SCALE.giantStat.fontWeight,
        lineHeight: TYPE_SCALE.giantStat.lineHeight,
        fontVariantNumeric: TYPE_SCALE.giantStat.fontVariantNumeric,
        color: accentNumberColor,
        textShadow: theme.colors.isDark
          ? `0 16px 40px ${hexWithAlpha(accentNumberColor, 0.3)}`
          : "0 10px 26px rgba(22,26,34,0.14)",
      }}
    >
      {formatted}
    </span>
  );

  return (
    <AbsoluteFill>
      <FullBleedBackdrop imageUrl={imageUrl} darkness={0.72} />

      <SafeFrame style={{ justifyContent: "center" }}>
        <div
          style={{
            display: "grid",
            gridTemplateColumns: imageUrl ? "1.28fr 0.72fr" : "1fr",
            gap: 56,
            alignItems: "center",
            width: "100%",
          }}
        >
          {/* Left / Main Stat Column — zero absolute overlapping spans */}
          <div style={{ display: "flex", flexDirection: "column", alignItems: "flex-start", gap: 28, minWidth: 0 }}>
            {label && (
              <div
                style={{
                  opacity: interpolate(labelSp, [0, 0.35], [0, 1], { extrapolateRight: "clamp" }),
                  transform: `translateY(${interpolate(labelSp, [0, 1], [18, 0])}px)`,
                }}
              >
                <TornTapeBadge text={label} />
              </div>
            )}

            {/* Strict non-overlapping flex baseline row for giant numeral + unit */}
            <div
              style={{
                display: "flex",
                alignItems: "baseline",
                gap: "24px",
                flexWrap: "wrap",
                width: "100%",
                opacity: interpolate(numSp, [0, 0.3], [0, 1], { extrapolateRight: "clamp" }),
                transform: `translateY(${interpolate(numSp, [0, 1], [20, 0])}px)`,
              }}
            >
              {redCircle ? <HandDrawnCircle delayFrac={0.44}>{numberNode}</HandDrawnCircle> : numberNode}
              {unit && (
                <span
                  style={{
                    fontFamily: theme.fonts.display,
                    fontSize: 48,
                    fontWeight: 800,
                    lineHeight: 1.15,
                    color: fgColor,
                  }}
                >
                  <SmartText text={unit} isDisplay />
                </span>
              )}
            </div>

            {(comparison || citation) && (
              <div
                style={{
                  marginTop: 8,
                  paddingTop: 22,
                  borderTop: `2px solid ${hexWithAlpha(fgColor, 0.24)}`,
                  maxWidth: TYPE_SCALE.body.maxWidth,
                  width: "100%",
                  display: "flex",
                  flexDirection: "column",
                  gap: 12,
                  opacity: interpolate(compSp, [0, 0.4], [0, 1], { extrapolateRight: "clamp" }),
                  transform: `translateY(${interpolate(compSp, [0, 1], [18, 0])}px)`,
                }}
              >
                {comparison && (
                  <div
                    style={{
                      fontSize: TYPE_SCALE.body.fontSize,
                      fontWeight: TYPE_SCALE.body.fontWeight,
                      lineHeight: TYPE_SCALE.body.lineHeight,
                      color: fgColor,
                      textWrap: "balance",
                    }}
                  >
                    <SmartText text={comparison} />
                  </div>
                )}
                {citation && (
                  <div
                    style={{
                      fontFamily: theme.fonts.mono,
                      fontSize: TYPE_SCALE.caption.fontSize,
                      fontWeight: TYPE_SCALE.caption.fontWeight,
                      lineHeight: TYPE_SCALE.caption.lineHeight,
                      color: mutedFg,
                    }}
                  >
                    {citation}
                  </div>
                )}
              </div>
            )}
          </div>

          {/* Right: Dedicated non-overlapping framed media column */}
          {imageUrl && (
            <div
              style={{
                transform: `rotate(1.8deg) translateY(${interpolate(compSp, [0, 1], [24, 0])}px)`,
                opacity: interpolate(compSp, [0, 0.4], [0, 1], { extrapolateRight: "clamp" }),
              }}
            >
              <FramedMedia imageUrl={imageUrl} height={420} cutoutStyle={cutoutStyle} scanner />
            </div>
          )}
        </div>
      </SafeFrame>
    </AbsoluteFill>
  );
};
