import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { useTheme } from "../theme";
import { hexWithAlpha } from "../utils/colorGuard";
import { type CutoutStyle, FramedMedia, FullBleedBackdrop, RedMarkerOval, TornTapeBadge } from "./FramedMedia";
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

  // Staggered beats across the scene:
  // 0%: full-bleed backdrop + Z-depth ghost numeral
  // 10%: label badge drops in
  // 12%..56%: monumental counter sweeps up to target (syncs with mid-scene camera impact)
  // 48%: RedMarkerOval draws + comparison & citation pop in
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
  const targetFormatted = target.toLocaleString("en-US", {
    minimumFractionDigits: inferredDecimals,
    maximumFractionDigits: inferredDecimals,
  });

  const fgColor = theme.colors.isDark && imageUrl ? "#FFFFFF" : theme.colors.ink;
  const mutedFg = theme.colors.isDark && imageUrl ? "#CBD5E1" : hexWithAlpha(theme.colors.ink, 0.8);
  const accentNumberColor =
    theme.colors.isDark || theme.world !== "vintage_collage" ? theme.colors.accent1 : theme.colors.danger;

  const numberNode = (
    <div
      style={{
        fontFamily: theme.fonts.mono,
        fontSize: 184,
        fontWeight: 900,
        lineHeight: 0.94,
        color: accentNumberColor,
        fontVariantNumeric: "tabular-nums",
        textShadow: theme.colors.isDark
          ? `0 18px 48px ${hexWithAlpha(accentNumberColor, 0.34)}`
          : "0 12px 32px rgba(22,26,34,0.14)",
      }}
    >
      {formatted}
    </div>
  );

  return (
    <AbsoluteFill>
      <FullBleedBackdrop imageUrl={imageUrl} darkness={0.68} />

      {/* Z-depth monumental background numeral parallax layer */}
      <div
        style={{
          position: "absolute",
          right: theme.margin - 20,
          bottom: 40,
          fontFamily: theme.fonts.mono,
          fontSize: 340,
          fontWeight: 900,
          lineHeight: 0.85,
          color: hexWithAlpha(fgColor, 0.08),
          pointerEvents: "none",
          transform: `translateX(${interpolate(frame, [0, durationInFrames], [45, -45])}px)`,
        }}
      >
        {targetFormatted}
      </div>

      {/* Optional corner floating archival cutout synced late in the scene */}
      {imageUrl && (
        <div
          style={{
            position: "absolute",
            right: theme.margin,
            top: theme.margin,
            width: 390,
            transform: `rotate(2.4deg) translateY(${interpolate(compSp, [0, 1], [32, 0])}px) scale(${interpolate(compSp, [0, 1], [0.92, 1])})`,
            opacity: interpolate(compSp, [0, 0.4], [0, 0.95], { extrapolateRight: "clamp" }),
            zIndex: 2,
          }}
        >
          <FramedMedia imageUrl={imageUrl} height={240} cutoutStyle={cutoutStyle} scanner />
        </div>
      )}

      <AbsoluteFill
        style={{
          padding: theme.margin,
          justifyContent: "center",
          alignItems: "flex-start",
          gap: 28,
          zIndex: 3,
        }}
      >
        {label && (
          <div
            style={{
              opacity: interpolate(labelSp, [0, 0.35], [0, 1], { extrapolateRight: "clamp" }),
              transform: `translateY(${interpolate(labelSp, [0, 1], [22, 0])}px)`,
            }}
          >
            <TornTapeBadge text={label.toUpperCase()} />
          </div>
        )}

        <div
          style={{
            display: "flex",
            alignItems: "baseline",
            gap: 28,
            flexWrap: "wrap",
            maxWidth: imageUrl ? 1320 : 1680,
            opacity: interpolate(numSp, [0, 0.3], [0, 1], { extrapolateRight: "clamp" }),
            transform: `scale(${interpolate(numSp, [0, 1], [0.9, 1])})`,
          }}
        >
          {redCircle ? <RedMarkerOval delayFrac={0.44}>{numberNode}</RedMarkerOval> : numberNode}
          {unit && (
            <div
              style={{
                fontFamily: theme.fonts.display,
                fontSize: 64,
                fontWeight: 800,
                color: fgColor,
              }}
            >
              <SmartText text={unit} isDisplay />
            </div>
          )}
        </div>

        {(comparison || citation) && (
          <div
            style={{
              marginTop: 10,
              paddingTop: 22,
              borderTop: `2px solid ${hexWithAlpha(fgColor, 0.24)}`,
              maxWidth: 1280,
              display: "flex",
              flexDirection: "column",
              gap: 12,
              opacity: interpolate(compSp, [0, 0.4], [0, 1], { extrapolateRight: "clamp" }),
              transform: `translateY(${interpolate(compSp, [0, 1], [24, 0])}px)`,
            }}
          >
            {comparison && (
              <div style={{ fontSize: 44, fontWeight: 700, color: fgColor, lineHeight: 1.25 }}>
                <SmartText text={comparison} />
              </div>
            )}
            {citation && (
              <div
                style={{
                  fontFamily: theme.fonts.mono,
                  fontSize: 40,
                  fontWeight: 700,
                  color: mutedFg,
                }}
              >
                {citation}
              </div>
            )}
          </div>
        )}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
