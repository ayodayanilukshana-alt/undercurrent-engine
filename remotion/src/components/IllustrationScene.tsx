import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { SvgAsset } from "../assets/svgKit";
import { CardFrame, useTheme } from "../theme";
import { SmartText } from "./SmartText";

export interface IllustrationLayer {
  asset: string;
  x?: number; // percentage 0..100 or px
  y?: number; // percentage 0..100 or px
  z?: number;
  scale?: number;
  motion?: "float" | "drift" | "pulse" | "static";
}

export interface IllustrationSceneProps {
  title?: string;
  caption?: string;
  layers?: IllustrationLayer[];
}

export const IllustrationScene: React.FC<IllustrationSceneProps> = ({
  title = "",
  caption = "",
  layers = [],
}) => {
  const theme = useTheme();
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const draw = interpolate(frame, [0, 22], [0, 1], { extrapolateRight: "clamp", easing: theme.ease });

  const sortedLayers = [...layers].sort((a, b) => (a.z ?? 0) - (b.z ?? 0));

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
