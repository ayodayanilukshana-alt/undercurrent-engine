import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { SvgAsset } from "../assets/svgKit";
import { CardFrame, useTheme } from "../theme";
import { hexWithAlpha } from "../utils/colorGuard";
import { type CutoutStyle, FramedMedia, TornTapeBadge } from "./FramedMedia";
import { SmartText } from "./SmartText";

export interface SourceCardProps {
  text?: string;
  attribution?: string;
  sourceId?: string;
  date?: string;
  imageUrl?: string;
  cutoutStyle?: CutoutStyle;
  scanner?: boolean;
}

export const SourceCard: React.FC<SourceCardProps> = ({
  text = "",
  attribution = "",
  sourceId = "",
  date = "",
  imageUrl,
  cutoutStyle = "auto",
  scanner = true,
}) => {
  const theme = useTheme();
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const sp = spring({ frame, fps, config: { damping: 14, stiffness: 200 } });
  const draw = interpolate(frame, [0, 18], [0, 1], { extrapolateRight: "clamp", easing: theme.ease });

  return (
    <AbsoluteFill style={{ padding: theme.margin, justifyContent: "center" }}>
      <CardFrame
        tiltDeg={theme.world === "vintage_collage" ? -0.6 : 0}
        style={{
          padding: "50px 56px",
          display: "flex",
          alignItems: "center",
          gap: 48,
          transform: `translateY(${interpolate(sp, [0, 1], [28, 0])}px)`,
          opacity: interpolate(sp, [0, 0.3], [0, 1], { extrapolateRight: "clamp" }),
        }}
      >
        {imageUrl ? (
          <div style={{ width: 420, flexShrink: 0 }}>
            <FramedMedia imageUrl={imageUrl} height={420} cutoutStyle={cutoutStyle} scanner={scanner} />
          </div>
        ) : (
          <div
            style={{
              padding: 24,
              borderRadius: theme.radius,
              backgroundColor: hexWithAlpha(theme.colors.accent2, 0.14),
              border: `2px solid ${hexWithAlpha(theme.colors.accent2, 0.4)}`,
              flexShrink: 0,
            }}
          >
            <SvgAsset asset="archive-doc" theme={theme} size={180} draw={draw} />
          </div>
        )}

        <div style={{ flex: 1, display: "flex", flexDirection: "column", gap: 22 }}>
          <div style={{ display: "flex", alignItems: "center", gap: 20, flexWrap: "wrap" }}>
            <TornTapeBadge text="PRIMARY RECORD" />
            {sourceId && (
              <span style={{ fontFamily: theme.fonts.mono, fontSize: 40, fontWeight: 700, color: theme.colors.danger }}>
                [{sourceId}]
              </span>
            )}
            {date && (
              <span style={{ fontFamily: theme.fonts.mono, fontSize: 40, color: theme.colors.cardMuted }}>
                {date}
              </span>
            )}
          </div>

          <div style={{ fontSize: 46, fontWeight: 700, lineHeight: 1.28, color: theme.colors.cardInk }}>
            <SmartText text={text} />
          </div>

          {attribution && (
            <div style={{ fontSize: 40, fontWeight: 600, color: theme.colors.cardMuted }}>
              <SmartText text={attribution} />
            </div>
          )}
        </div>
      </CardFrame>
    </AbsoluteFill>
  );
};
