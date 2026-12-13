import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { CardFrame, useTheme } from "../theme";
import { hexWithAlpha } from "../utils/colorGuard";
import { type CutoutStyle, FramedMedia, RedMarkerOval } from "./FramedMedia";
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
  claim_id,
  imageUrl,
  cutoutStyle = "auto",
  redCircle = false,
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

  const numberNode = (
    <div
      style={{
        fontFamily: theme.fonts.mono,
        fontSize: imageUrl ? 128 : 156,
        fontWeight: 700,
        lineHeight: 1.0,
        color: theme.colors.isDark || theme.world === "gallery_spotlight" || theme.world === "dark_tactical_ui" || theme.world === "editorial_luxury" ? theme.colors.accent1 : theme.colors.danger,
        fontVariantNumeric: "tabular-nums",
      }}
    >
      {formatted}
    </div>
  );

  const card = (
    <CardFrame
      accentBar
      style={{
        width: "100%",
        padding: imageUrl ? "52px 54px" : "72px 80px",
        display: "flex",
        flexDirection: "column",
        gap: 26,
        transform: `scale(${interpolate(sp, [0, 1], [0.95, 1])})`,
        opacity: interpolate(sp, [0, 0.3], [0, 1], { extrapolateRight: "clamp" }),
      }}
    >
      {label && (
        <div style={{ fontSize: 46, fontWeight: 700, color: theme.colors.cardMuted }}>
          <SmartText text={label} />
        </div>
      )}

      <div style={{ display: "flex", alignItems: "baseline", gap: 24, flexWrap: "wrap" }}>
        {redCircle ? <RedMarkerOval>{numberNode}</RedMarkerOval> : numberNode}
        {unit && (
          <div style={{ fontFamily: theme.fonts.display, fontSize: imageUrl ? 52 : 64, fontWeight: 700, color: theme.colors.cardInk }}>
            <SmartText text={unit} isDisplay />
          </div>
        )}
      </div>

      {(comparison || claim_id) && (
        <div
          style={{
            marginTop: 10,
            paddingTop: 22,
            borderTop: `2px solid ${hexWithAlpha(theme.colors.cardInk, 0.16)}`,
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            gap: 24,
            flexWrap: "wrap",
          }}
        >
          {comparison && (
            <div style={{ fontSize: 42, fontWeight: 600, color: theme.colors.cardInk }}>
              <SmartText text={comparison} />
            </div>
          )}
          {claim_id && (
            <div style={{ fontFamily: theme.fonts.mono, fontSize: 40, fontWeight: 700, color: theme.colors.accent2 }}>
              [{claim_id}]
            </div>
          )}
        </div>
      )}
    </CardFrame>
  );

  if (imageUrl) {
    return (
      <AbsoluteFill style={{ padding: theme.margin, justifyContent: "center" }}>
        <div style={{ display: "grid", gridTemplateColumns: "1.12fr 0.88fr", gap: 48, alignItems: "center" }}>
          {card}
          <FramedMedia imageUrl={imageUrl} height={600} cutoutStyle={cutoutStyle} />
        </div>
      </AbsoluteFill>
    );
  }

  return (
    <AbsoluteFill style={{ padding: theme.margin, justifyContent: "center", alignItems: "center" }}>
      {card}
    </AbsoluteFill>
  );
};
