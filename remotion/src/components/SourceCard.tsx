import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { SvgAsset } from "../assets/svgKit";
import { CardFrame, useTheme } from "../theme";
import { hexWithAlpha } from "../utils/colorGuard";
import { type CutoutStyle, FramedMedia, FullBleedBackdrop, RedMarkerOval, TornTapeBadge } from "./FramedMedia";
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

  // Staggered beats across scene:
  // 0%: full-bleed darkened archival backdrop + desk/gallery vignette
  // 10%: framed primary document card slams in with live red scanner sweep
  // 28%: "PRIMARY RECORD" badge + text headline reveal
  // 52%: clean editorial citation & date stamp pop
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
      <FullBleedBackdrop imageUrl={imageUrl} darkness={0.74} />

      {/* Z-depth architectural background grid/index */}
      {date && (
        <div
          style={{
            position: "absolute",
            right: theme.margin,
            top: 48,
            fontFamily: theme.fonts.mono,
            fontSize: 220,
            fontWeight: 900,
            color: hexWithAlpha(fgColor, 0.09),
            pointerEvents: "none",
            transform: `translateX(${interpolate(frame, [0, durationInFrames], [30, -30])}px)`,
          }}
        >
          {date}
        </div>
      )}

      <AbsoluteFill
        style={{
          padding: theme.margin,
          justifyContent: "center",
          zIndex: 2,
        }}
      >
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "0.82fr 1.18fr",
            gap: 56,
            alignItems: "center",
          }}
        >
          {/* Left: Prominent tilted archival plate with sweeping red scanner */}
          <div
            style={{
              transform: `rotate(${theme.world === "vintage_collage" ? "-1.8deg" : "-1.0deg"}) translateY(${interpolate(mediaSp, [0, 1], [44, 0])}px) scale(${interpolate(mediaSp, [0, 1], [0.92, 1])})`,
              opacity: interpolate(mediaSp, [0, 0.35], [0, 1], { extrapolateRight: "clamp" }),
            }}
          >
            {imageUrl ? (
              <FramedMedia imageUrl={imageUrl} height={540} cutoutStyle={cutoutStyle} scanner={scanner} />
            ) : (
              <CardFrame style={{ padding: 56, display: "flex", justifyContent: "center", alignItems: "center", height: 480 }}>
                <SvgAsset asset="archive-doc" theme={theme} size={260} draw={draw} />
              </CardFrame>
            )}
          </div>

          {/* Right: Full editorial headline + staggered verified citation (never raw internal IDs!) */}
          <div style={{ display: "flex", flexDirection: "column", gap: 26 }}>
            <div
              style={{
                display: "flex",
                alignItems: "center",
                gap: 20,
                flexWrap: "wrap",
                opacity: interpolate(textSp, [0, 0.35], [0, 1], { extrapolateRight: "clamp" }),
              }}
            >
              <TornTapeBadge text="PRIMARY RECORD" />
              {date && (
                <RedMarkerOval delayFrac={0.44}>
                  <span style={{ fontFamily: theme.fonts.mono, fontSize: 42, fontWeight: 800, color: fgColor }}>
                    {date}
                  </span>
                </RedMarkerOval>
              )}
            </div>

            <div
              style={{
                fontFamily: theme.fonts.display,
                fontSize: 56,
                fontWeight: 800,
                lineHeight: 1.22,
                color: fgColor,
                opacity: interpolate(textSp, [0, 0.4], [0, 1], { extrapolateRight: "clamp" }),
                transform: `translateY(${interpolate(textSp, [0, 1], [28, 0])}px)`,
              }}
            >
              <SmartText text={text} isDisplay />
            </div>

            {displayCitation && (
              <div
                style={{
                  paddingTop: 22,
                  borderTop: `2px solid ${hexWithAlpha(fgColor, 0.25)}`,
                  fontFamily: theme.fonts.mono,
                  fontSize: 42,
                  fontWeight: 700,
                  color: mutedColor,
                  opacity: interpolate(citeSp, [0, 0.4], [0, 1], { extrapolateRight: "clamp" }),
                  transform: `translateY(${interpolate(citeSp, [0, 1], [20, 0])}px)`,
                }}
              >
                <SmartText text={displayCitation} />
              </div>
            )}
          </div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
