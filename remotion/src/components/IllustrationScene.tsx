import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { SvgAsset } from "../assets/svgKit";
import { CardFrame, useTheme } from "../theme";
import { hexWithAlpha } from "../utils/colorGuard";
import { type CutoutStyle, FramedMedia } from "./FramedMedia";
import { SmartText } from "./SmartText";

export interface IllustrationLayer {
  asset: string;
  x?: number;
  y?: number;
  z?: number;
  scale?: number;
  motion?: "float" | "drift" | "pulse" | "static";
}

export interface IllustrationSceneProps {
  title?: string;
  caption?: string;
  layers?: IllustrationLayer[];
  imageUrl?: string;
  mediaBadge?: string;
  cutoutStyle?: CutoutStyle;
  scanner?: boolean;
  watermark?: string;
}

export const IllustrationScene: React.FC<IllustrationSceneProps> = ({
  title = "",
  caption = "",
  layers = [],
  imageUrl,
  mediaBadge,
  cutoutStyle = "auto",
  scanner = false,
  watermark,
}) => {
  const theme = useTheme();
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const draw = interpolate(frame, [0, 22], [0, 1], { extrapolateRight: "clamp", easing: theme.ease });

  const sortedLayers = [...layers].sort((a, b) => (a.z ?? 0) - (b.z ?? 0));

  if (imageUrl) {
    return (
      <AbsoluteFill style={{ padding: theme.margin, justifyContent: "space-between" }}>
        {/* Giant layered display type behind focal archival plate */}
        {watermark && (
          <div
            style={{
              position: "absolute",
              bottom: 130,
              left: theme.margin,
              fontFamily: theme.fonts.display,
              fontSize: 184,
              fontWeight: 900,
              color: hexWithAlpha(theme.colors.ink, theme.colors.isDark ? 0.14 : 0.11),
              pointerEvents: "none",
              zIndex: 1,
            }}
          >
            {watermark}
          </div>
        )}

        {title && (
          <div style={{ fontSize: 56, fontWeight: 800, color: theme.colors.ink, zIndex: 4 }}>
            <SmartText text={title} isDisplay />
          </div>
        )}

        <div
          style={{
            display: "grid",
            gridTemplateColumns: sortedLayers.length > 0 ? "1.2fr 0.8fr" : "1fr",
            gap: 44,
            alignItems: "center",
            flex: 1,
            position: "relative",
            zIndex: 3,
          }}
        >
          <FramedMedia
            imageUrl={imageUrl}
            badge={mediaBadge}
            height={580}
            cutoutStyle={cutoutStyle}
            scanner={scanner}
          />

          {sortedLayers.length > 0 && (
            <CardFrame
              style={{
                height: 520,
                position: "relative",
                overflow: "hidden",
                display: "flex",
                justifyContent: "center",
                alignItems: "center",
              }}
            >
              {sortedLayers.map((layer, idx) => {
                const sp = spring({ frame: Math.max(0, frame - idx * 4), fps, config: { damping: 14, stiffness: 190 } });
                const dy = layer.motion === "float" ? Math.sin(frame * 0.08 + idx) * 10 : 0;
                const dx = layer.motion === "drift" ? Math.sin(frame * 0.05 + idx) * 14 : 0;
                const xPct = sortedLayers.length === 1 ? 50 : 28 + (idx % 2) * 44;
                const yPct = sortedLayers.length <= 2 ? 50 : 30 + Math.floor(idx / 2) * 40;
                return (
                  <div
                    key={`${layer.asset}-${idx}`}
                    style={{
                      position: "absolute",
                      left: `${xPct}%`,
                      top: `${yPct}%`,
                      transform: `translate(-50%, -50%) translate(${dx.toFixed(1)}px, ${dy.toFixed(1)}px) scale(${(sp * (layer.scale ?? 0.9)).toFixed(3)})`,
                    }}
                  >
                    <SvgAsset asset={layer.asset} theme={theme} size={200} draw={draw} />
                  </div>
                );
              })}
            </CardFrame>
          )}
        </div>

        {caption && (
          <div style={{ fontSize: 44, fontWeight: 700, color: theme.colors.ink, textAlign: "center", zIndex: 4 }}>
            <SmartText text={caption} />
          </div>
        )}
      </AbsoluteFill>
    );
  }

  return (
    <AbsoluteFill style={{ padding: theme.margin, justifyContent: "space-between" }}>
      {title && (
        <div style={{ fontSize: 56, fontWeight: 800, color: theme.colors.ink, zIndex: 5 }}>
          <SmartText text={title} isDisplay />
        </div>
      )}

      <CardFrame
        style={{
          flex: 1,
          marginTop: title ? 28 : 0,
          marginBottom: caption ? 28 : 0,
          position: "relative",
          overflow: "hidden",
        }}
      >
        {sortedLayers.map((layer, idx) => {
          const sp = spring({ frame: Math.max(0, frame - idx * 4), fps, config: { damping: 14, stiffness: 190 } });
          const xPos = layer.x ?? 50;
          const yPos = layer.y ?? 50;
          const leftPct = xPos <= 100 ? `${xPos}%` : `${(xPos / 1920) * 100}%`;
          const topPct = yPos <= 100 ? `${yPos}%` : `${(yPos / 1080) * 100}%`;

          let dx = 0;
          let dy = 0;
          let mScale = 1;
          if (layer.motion === "float") {
            dy = Math.sin(frame * 0.08 + idx) * 10;
          } else if (layer.motion === "drift") {
            dx = Math.sin(frame * 0.05 + idx) * 18;
          } else if (layer.motion === "pulse") {
            mScale = 1 + Math.sin(frame * 0.14 + idx) * 0.04;
          }

          const baseScale = layer.scale ?? 1;
          return (
            <div
              key={`${layer.asset}-${idx}`}
              style={{
                position: "absolute",
                left: leftPct,
                top: topPct,
                zIndex: layer.z ?? idx,
                transform: `translate(-50%, -50%) translate(${dx.toFixed(1)}px, ${dy.toFixed(1)}px) scale(${(
                  sp *
                  baseScale *
                  mScale
                ).toFixed(4)})`,
                opacity: interpolate(sp, [0, 0.3], [0, 1], { extrapolateRight: "clamp" }),
              }}
            >
              <SvgAsset asset={layer.asset} theme={theme} size={260} draw={draw} />
            </div>
          );
        })}
      </CardFrame>

      {caption && (
        <div style={{ fontSize: 44, fontWeight: 600, color: theme.colors.ink, textAlign: "center" }}>
          <SmartText text={caption} />
        </div>
      )}
    </AbsoluteFill>
  );
};
