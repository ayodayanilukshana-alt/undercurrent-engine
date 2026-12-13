import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { CardFrame, SafeFrame, TYPE_SCALE, useTheme } from "../theme";
import { hexWithAlpha } from "../utils/colorGuard";
import { type CutoutStyle, FramedMedia, FullBleedBackdrop, TornTapeBadge } from "./FramedMedia";
import { SmartText } from "./SmartText";

export interface QuoteCardProps {
  text?: string;
  attribution?: string;
  sourceId?: string;
  citation?: string;
  year?: string;
  imageUrl?: string;
  cutoutStyle?: CutoutStyle;
}

export const QuoteCard: React.FC<QuoteCardProps> = ({
  text = "",
  attribution = "",
  sourceId: _sourceId = "",
  citation = "",
  year = "",
  imageUrl,
  cutoutStyle = "auto",
}) => {
  const theme = useTheme();
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  const quoteSp = spring({
    frame: Math.max(0, frame - Math.round(durationInFrames * 0.12)),
    fps,
    config: { damping: 14, stiffness: 200 },
  });
  const mediaSp = spring({
    frame: Math.max(0, frame - Math.round(durationInFrames * 0.30)),
    fps,
    config: { damping: 13, stiffness: 185 },
  });
  const attrSp = spring({
    frame: Math.max(0, frame - Math.round(durationInFrames * 0.48)),
    fps,
    config: { damping: 14, stiffness: 200 },
  });

  const swayDeg = Math.sin(frame * 0.06) * 1.2 - 1.8;
  const attributionLine = attribution ? `— ${attribution}${year ? ` (${year})` : ""}` : "";

  return (
    <AbsoluteFill>
      <FullBleedBackdrop imageUrl={imageUrl} darkness={0.72} />

      {/* Giant Z-depth background quotation mark */}
      <div
        style={{
          position: "absolute",
          left: 112,
          top: 28,
          fontFamily: theme.fonts.display,
          fontSize: 360,
          lineHeight: 0.75,
          fontWeight: 900,
          color: hexWithAlpha(theme.colors.accent1, 0.16),
          pointerEvents: "none",
          transform: `translateY(${interpolate(frame, [0, durationInFrames], [14, -22])}px)`,
        }}
      >
        “
      </div>

      <SafeFrame style={{ justifyContent: "center" }}>
        <div
          style={{
            display: "grid",
            gridTemplateColumns: imageUrl ? "1.18fr 0.82fr" : "1fr",
            gap: 52,
            alignItems: "center",
            width: "100%",
          }}
        >
          <div style={{ display: "flex", flexDirection: "column", alignItems: "flex-start", gap: 26, minWidth: 0 }}>
            {year && (
              <div style={{ opacity: interpolate(quoteSp, [0, 0.35], [0, 1], { extrapolateRight: "clamp" }) }}>
                <TornTapeBadge text={`ARCHIVE · ${year}`} />
              </div>
            )}

            <CardFrame
              accentBar
              tiltDeg={theme.world === "vintage_collage" ? -0.4 : 0}
              style={{
                padding: "44px 48px",
                width: "100%",
                boxSizing: "border-box",
                opacity: interpolate(quoteSp, [0, 0.35], [0, 1], { extrapolateRight: "clamp" }),
                transform: `translateY(${interpolate(quoteSp, [0, 1], [26, 0])}px)`,
              }}
            >
              <div
                style={{
                  fontSize: 36,
                  fontWeight: 700,
                  lineHeight: TYPE_SCALE.body.lineHeight,
                  maxWidth: TYPE_SCALE.body.maxWidth,
                  textWrap: "balance",
                  color: theme.colors.cardInk,
                }}
              >
                <SmartText text={`“${text}”`} isDisplay />
              </div>

              {(attributionLine || citation) && (
                <div
                  style={{
                    marginTop: 26,
                    paddingTop: 20,
                    borderTop: `2px solid ${hexWithAlpha(theme.colors.cardInk, 0.18)}`,
                    display: "flex",
                    justifyContent: "space-between",
                    alignItems: "baseline",
                    gap: 20,
                    flexWrap: "wrap",
                    opacity: interpolate(attrSp, [0, 0.4], [0, 1], { extrapolateRight: "clamp" }),
                    transform: `translateY(${interpolate(attrSp, [0, 1], [14, 0])}px)`,
                  }}
                >
                  {attributionLine && (
                    <div style={{ fontSize: 30, fontWeight: 700, color: theme.colors.cardInk }}>
                      <SmartText text={attributionLine} />
                    </div>
                  )}
                  {citation && (
                    <div
                      style={{
                        fontFamily: theme.fonts.mono,
                        fontSize: TYPE_SCALE.caption.fontSize,
                        fontWeight: TYPE_SCALE.caption.fontWeight,
                        color: theme.colors.cardMuted,
                      }}
                    >
                      {citation}
                    </div>
                  )}
                </div>
              )}
            </CardFrame>
          </div>

          {imageUrl && (
            <div
              style={{
                transform: `rotate(${swayDeg.toFixed(2)}deg) translateY(${interpolate(mediaSp, [0, 1], [36, 0])}px)`,
                opacity: interpolate(mediaSp, [0, 0.35], [0, 1], { extrapolateRight: "clamp" }),
              }}
            >
              <FramedMedia imageUrl={imageUrl} caption={attribution || undefined} height={460} cutoutStyle={cutoutStyle} />
            </div>
          )}
        </div>
      </SafeFrame>
    </AbsoluteFill>
  );
};
