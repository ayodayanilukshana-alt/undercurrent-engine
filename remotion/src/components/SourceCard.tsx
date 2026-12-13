import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { SvgAsset } from "../assets/svgKit";
import { CardFrame, SafeFrame, TYPE_SCALE, useTheme } from "../theme";
import { hexWithAlpha } from "../utils/colorGuard";
import { type CutoutStyle, FramedMedia, FullBleedBackdrop, TornTapeBadge } from "./FramedMedia";
import { HandDrawnCircle } from "./HandDrawnCircle";
import { SmartText } from "./SmartText";

export interface SourceCardProps {
  text?: string;
  attribution?: string;
  sourceId?: string;
  citation?: string;
  date?: string;
  imageUrl?: string;
  cutoutStyle?: CutoutStyle;
  scanner?: boolean;
}

export const SourceCard: React.FC<SourceCardProps> = ({
  text = "",
  attribution = "",
  sourceId: _sourceId = "",
  citation = "",
  date = "",
  imageUrl,
  cutoutStyle = "auto",
  scanner = true,
}) => {
  const theme = useTheme();
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  const mediaSp = spring({
    frame: Math.max(0, frame - Math.round(durationInFrames * 0.08)),
    fps,
    config: { damping: 13, stiffness: 210 },
  });
  const textSp = spring({
    frame: Math.max(0, frame - Math.round(durationInFrames * 0.24)),
    fps,
    config: { damping: 14, stiffness: 195 },
  });
  const citeSp = spring({
    frame: Math.max(0, frame - Math.round(durationInFrames * 0.48)),
    fps,
    config: { damping: 14, stiffness: 200 },
  });
  const draw = interpolate(frame, [4, Math.max(18, Math.round(durationInFrames * 0.5))], [0, 1], {
    extrapolateRight: "clamp",
    easing: theme.ease,
  });

  const fgColor = theme.colors.isDark && imageUrl ? "#FFFFFF" : theme.colors.ink;
  const mutedColor = theme.colors.isDark && imageUrl ? "#CBD5E1" : hexWithAlpha(theme.colors.ink, 0.78);
  const displayCitation = citation || attribution;

  return (
    <AbsoluteFill>
      <FullBleedBackdrop imageUrl={imageUrl} darkness={0.76} />

      <SafeFrame style={{ justifyContent: "center" }}>
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "0.82fr 1.18fr",
            gap: 56,
            alignItems: "center",
            width: "100%",
          }}
        >
          {/* Left: Prominent tilted archival plate with sweeping red scanner */}
          <div
            style={{
              transform: `rotate(${theme.world === "vintage_collage" ? "-1.5deg" : "-0.8deg"}) translateY(${interpolate(mediaSp, [0, 1], [34, 0])}px)`,
              opacity: interpolate(mediaSp, [0, 0.35], [0, 1], { extrapolateRight: "clamp" }),
            }}
          >
            {imageUrl ? (
              <FramedMedia imageUrl={imageUrl} height={500} cutoutStyle={cutoutStyle} scanner={scanner} />
            ) : (
              <CardFrame style={{ padding: 56, display: "flex", justifyContent: "center", alignItems: "center", height: 460 }}>
                <SvgAsset asset="archive-doc" theme={theme} size={240} draw={draw} />
              </CardFrame>
            )}
          </div>

          {/* Right: Editorial hierarchy inside SafeFrame */}
          <div style={{ display: "flex", flexDirection: "column", alignItems: "flex-start", gap: 26, minWidth: 0 }}>
            <div
              style={{
                display: "flex",
                alignItems: "center",
                gap: 24,
                flexWrap: "wrap",
                opacity: interpolate(textSp, [0, 0.35], [0, 1], { extrapolateRight: "clamp" }),
              }}
            >
              <TornTapeBadge text="PRIMARY RECORD" />
              {date && (
                <HandDrawnCircle delayFrac={0.44}>
                  <span style={{ fontFamily: theme.fonts.mono, fontSize: 32, fontWeight: 800, color: fgColor }}>
                    {date}
                  </span>
                </HandDrawnCircle>
              )}
            </div>

            <div
              style={{
                fontFamily: theme.fonts.display,
                fontSize: TYPE_SCALE.sectionTitle.fontSize,
                fontWeight: TYPE_SCALE.sectionTitle.fontWeight,
                lineHeight: TYPE_SCALE.sectionTitle.lineHeight,
                maxWidth: TYPE_SCALE.sectionTitle.maxWidth,
                textWrap: "balance",
                color: fgColor,
                opacity: interpolate(textSp, [0, 0.4], [0, 1], { extrapolateRight: "clamp" }),
                transform: `translateY(${interpolate(textSp, [0, 1], [22, 0])}px)`,
              }}
            >
              <SmartText text={text} isDisplay />
            </div>

            {displayCitation && (
              <div
                style={{
                  paddingTop: 18,
                  borderTop: `2px solid ${hexWithAlpha(fgColor, 0.25)}`,
                  fontFamily: theme.fonts.mono,
                  fontSize: TYPE_SCALE.caption.fontSize,
                  fontWeight: TYPE_SCALE.caption.fontWeight,
                  lineHeight: TYPE_SCALE.caption.lineHeight,
                  color: mutedColor,
                  opacity: interpolate(citeSp, [0, 0.4], [0, 1], { extrapolateRight: "clamp" }),
                  transform: `translateY(${interpolate(citeSp, [0, 1], [16, 0])}px)`,
                }}
              >
                <SmartText text={displayCitation} />
              </div>
            )}
          </div>
        </div>
      </SafeFrame>
    </AbsoluteFill>
  );
};
