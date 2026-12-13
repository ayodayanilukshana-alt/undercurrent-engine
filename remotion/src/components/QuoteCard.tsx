import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { CardFrame, useTheme } from "../theme";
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

  // Staggered editorial beats:
  // 0%: full-bleed backdrop + giant Z-depth quotation mark
  // 14%: quote typography sweeps in
  // 36%: optional portrait cutout tilts/swings into view
  // 52%: attribution & clean human-readable citation reveal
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

  const fgColor = theme.colors.isDark && imageUrl ? "#FFFFFF" : theme.colors.ink;
  const swayDeg = Math.sin(frame * 0.06) * 1.4 - 2.2;
  const attributionLine = attribution ? `— ${attribution}${year ? ` (${year})` : ""}` : "";

  return (
    <AbsoluteFill>
      <FullBleedBackdrop imageUrl={imageUrl} darkness={0.72} />

      {/* Giant Z-depth background quotation mark */}
      <div
        style={{
          position: "absolute",
          left: theme.margin - 24,
          top: 24,
          fontFamily: theme.fonts.display,
          fontSize: 420,
          lineHeight: 0.75,
          fontWeight: 900,
          color: hexWithAlpha(theme.colors.accent1, 0.2),
          pointerEvents: "none",
          transform: `translateY(${interpolate(frame, [0, durationInFrames], [18, -28])}px)`,
        }}
      >
        “
      </div>

      {/* Optional tilted floating archival portrait */}
      {imageUrl && (
        <div
          style={{
            position: "absolute",
            right: theme.margin,
            top: 130,
            width: 470,
            transform: `rotate(${swayDeg.toFixed(2)}deg) translateY(${interpolate(mediaSp, [0, 1], [48, 0])}px)`,
            opacity: interpolate(mediaSp, [0, 0.35], [0, 1], { extrapolateRight: "clamp" }),
            zIndex: 2,
          }}
        >
          <FramedMedia
            imageUrl={imageUrl}
            caption={attribution || undefined}
            height={490}
            cutoutStyle={cutoutStyle}
          />
        </div>
      )}

      <AbsoluteFill
        style={{
          padding: theme.margin,
          justifyContent: "center",
          alignItems: "flex-start",
          zIndex: 3,
        }}
      >
        <div
          style={{
            maxWidth: imageUrl ? 1140 : 1580,
            display: "flex",
            flexDirection: "column",
            gap: 32,
          }}
        >
          {year && (
            <div
              style={{
                opacity: interpolate(quoteSp, [0, 0.35], [0, 1], { extrapolateRight: "clamp" }),
              }}
            >
              <TornTapeBadge text={`ARCHIVE · ${year}`} />
            </div>
          )}

          <CardFrame
            accentBar
            tiltDeg={theme.world === "vintage_collage" ? -0.5 : 0}
            style={{
              padding: "48px 56px",
              opacity: interpolate(quoteSp, [0, 0.35], [0, 1], { extrapolateRight: "clamp" }),
              transform: `translateY(${interpolate(quoteSp, [0, 1], [32, 0])}px)`,
            }}
          >
            <div
              style={{
                fontSize: imageUrl ? 50 : 58,
                fontWeight: 700,
                lineHeight: 1.28,
                color: theme.colors.cardInk,
              }}
            >
              <SmartText text={`“${text}”`} isDisplay />
            </div>

            {(attributionLine || citation) && (
              <div
                style={{
                  marginTop: 28,
                  paddingTop: 22,
                  borderTop: `2px solid ${hexWithAlpha(theme.colors.cardInk, 0.18)}`,
                  display: "flex",
                  justifyContent: "space-between",
                  alignItems: "center",
                  gap: 24,
                  flexWrap: "wrap",
                  opacity: interpolate(attrSp, [0, 0.4], [0, 1], { extrapolateRight: "clamp" }),
                  transform: `translateY(${interpolate(attrSp, [0, 1], [16, 0])}px)`,
                }}
              >
                {attributionLine && (
                  <div
                    style={{
                      fontSize: 42,
                      fontWeight: 700,
                      color: theme.colors.cardInk,
                    }}
                  >
                    <SmartText text={attributionLine} />
                  </div>
                )}
                {citation && (
                  <div
                    style={{
                      fontFamily: theme.fonts.mono,
                      fontSize: 40,
                      fontWeight: 700,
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

        {/* Subtle editorial frame tag at bottom-left */}
        {!imageUrl && attribution && (
          <div
            style={{
              position: "absolute",
              left: theme.margin,
              bottom: 56,
              fontFamily: theme.fonts.mono,
              fontSize: 40,
              fontWeight: 600,
              color: hexWithAlpha(fgColor, 0.55),
            }}
          >
            {attribution}
          </div>
        )}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
