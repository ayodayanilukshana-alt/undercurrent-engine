import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { SvgAsset } from "../assets/svgKit";
import { SafeFrame, TYPE_SCALE, useTheme } from "../theme";
import { hexWithAlpha } from "../utils/colorGuard";
import { type CutoutStyle, FramedMedia, FullBleedBackdrop } from "./FramedMedia";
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
  mechanic?: "a4_fold" | "gears" | "auto";
}

/**
 * Animated SVG Folding/Halving 1:sqrt(2) Paper Geometry Mechanic.
 * Draws full A0 sheet -> cuts into A1 -> A2 -> A3 -> highlights A4 (210 x 297 mm) in real time.
 */
const AnimatedA4FoldMechanic: React.FC = () => {
  const theme = useTheme();
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();

  const outlineP = interpolate(frame, [2, Math.round(durationInFrames * 0.3)], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const cut1P = interpolate(frame, [Math.round(durationInFrames * 0.25), Math.round(durationInFrames * 0.45)], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const cut2P = interpolate(frame, [Math.round(durationInFrames * 0.40), Math.round(durationInFrames * 0.58)], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const cut3P = interpolate(frame, [Math.round(durationInFrames * 0.55), Math.round(durationInFrames * 0.74)], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const a4Glow = interpolate(frame, [Math.round(durationInFrames * 0.68), Math.round(durationInFrames * 0.85)], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  const ink = theme.colors.ink;
  const a1 = theme.colors.accent1;
  const a2 = theme.colors.accent2;

  return (
    <svg viewBox="0 0 920 620" style={{ width: "100%", height: 540 }}>
      {/* Outer A0 Sheet (800 x 566 -> exact 1.4142 ratio) */}
      <rect
        x="60"
        y="27"
        width="800"
        height="566"
        fill={hexWithAlpha(a2, 0.14)}
        stroke={ink}
        strokeWidth="5"
        strokeDasharray="2800"
        strokeDashoffset={2800 * (1 - outlineP)}
      />
      {/* Diagonal constant-ratio line */}
      <line
        x1="60"
        y1="593"
        x2="860"
        y2="27"
        stroke={hexWithAlpha(a1, 0.65)}
        strokeWidth="3"
        strokeDasharray="10 8"
        opacity={outlineP}
      />
      {/* Cut 1: A0 -> A1 (vertical midline x=460) */}
      <line x1="460" y1="27" x2="460" y2={27 + 566 * cut1P} stroke={a1} strokeWidth="5" />
      <text x="190" y="330" fill={ink} fontFamily={theme.fonts.mono} fontSize="48" fontWeight="800" opacity={cut1P}>
        A1
      </text>
      {/* Cut 2: A1 -> A2 (horizontal y=310 on right half) */}
      <line x1="460" y1="310" x2={460 + 400 * cut2P} y2="310" stroke={a1} strokeWidth="5" />
      <text x="615" y="185" fill={ink} fontFamily={theme.fonts.mono} fontSize="44" fontWeight="800" opacity={cut2P}>
        A2
      </text>
      {/* Cut 3: A2 -> A3 & A4 (x=660, y=451) */}
      <line x1="660" y1="310" x2="660" y2={310 + 283 * cut3P} stroke={a1} strokeWidth="5" />
      <line x1="660" y1="451" x2={660 + 200 * cut3P} y2="451" stroke={a1} strokeWidth="4" />
      <text x="530" y="470" fill={ink} fontFamily={theme.fonts.mono} fontSize="40" fontWeight="800" opacity={cut3P}>
        A3
      </text>
      {/* Highlighted A4 cell */}
      <rect
        x="660"
        y="451"
        width="200"
        height="142"
        fill={hexWithAlpha(a1, 0.35 * a4Glow)}
        stroke={theme.colors.danger}
        strokeWidth={5 * a4Glow}
      />
      <text x="720" y="536" fill={ink} fontFamily={theme.fonts.mono} fontSize="42" fontWeight="900" opacity={a4Glow}>
        A4
      </text>
    </svg>
  );
};

export const IllustrationScene: React.FC<IllustrationSceneProps> = ({
  title = "",
  caption = "",
  layers = [],
  imageUrl,
  mediaBadge,
  cutoutStyle = "auto",
  scanner = false,
  watermark,
  mechanic = "auto",
}) => {
  const theme = useTheme();
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  const draw = interpolate(frame, [4, Math.max(24, Math.round(durationInFrames * 0.65))], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: theme.ease,
  });
  const titleSp = spring({ frame: Math.max(0, frame - 3), fps, config: { damping: 13, stiffness: 210 } });
  const capSp = spring({ frame: Math.max(0, frame - Math.round(durationInFrames * 0.5)), fps, config: { damping: 14, stiffness: 190 } });

  const sortedLayers = [...layers].sort((a, b) => (a.z ?? 0) - (b.z ?? 0));
  const useA4Mechanic =
    mechanic === "a4_fold" ||
    (mechanic === "auto" && sortedLayers.some((l) => l.asset === "paper-sheet") && sortedLayers.some((l) => l.asset === "compass" || l.asset === "ruler"));

  return (
    <AbsoluteFill>
      <FullBleedBackdrop imageUrl={imageUrl} darkness={0.70} />

      {watermark && (
        <div
          style={{
            position: "absolute",
            bottom: 96,
            left: 128,
            fontFamily: theme.fonts.display,
            fontSize: 184,
            fontWeight: 900,
            color: hexWithAlpha(theme.colors.isDark && imageUrl ? "#FFFFFF" : theme.colors.ink, 0.1),
            pointerEvents: "none",
            zIndex: 1,
          }}
        >
          {watermark}
        </div>
      )}

      <SafeFrame style={{ justifyContent: "space-between" }}>
        {title && (
          <div
            style={{
              fontSize: TYPE_SCALE.sectionTitle.fontSize,
              fontWeight: TYPE_SCALE.sectionTitle.fontWeight,
              lineHeight: TYPE_SCALE.sectionTitle.lineHeight,
              maxWidth: TYPE_SCALE.sectionTitle.maxWidth,
              textWrap: "balance",
              color: theme.colors.isDark && imageUrl ? "#FFFFFF" : theme.colors.ink,
              textShadow: theme.colors.isDark && imageUrl ? "0 8px 28px rgba(0,0,0,0.88)" : "none",
              transform: `translateY(${interpolate(titleSp, [0, 1], [22, 0])}px)`,
              opacity: interpolate(titleSp, [0, 0.3], [0, 1], { extrapolateRight: "clamp" }),
            }}
          >
            <SmartText text={title} isDisplay />
          </div>
        )}

        <div style={{ flex: 1, display: "flex", alignItems: "center", justifyContent: "center", gap: 48, minHeight: 0 }}>
          {useA4Mechanic ? (
            <div style={{ display: "grid", gridTemplateColumns: imageUrl ? "1.15fr 0.85fr" : "1fr", gap: 44, width: "100%", alignItems: "center" }}>
              <AnimatedA4FoldMechanic />
              {imageUrl && (
                <FramedMedia
                  imageUrl={imageUrl}
                  badge={mediaBadge}
                  height={480}
                  cutoutStyle={cutoutStyle}
                  scanner={scanner}
                />
              )}
            </div>
          ) : imageUrl ? (
            <div style={{ position: "relative", width: "100%", height: 540, display: "flex", alignItems: "center", justifyContent: "center" }}>
              <div style={{ width: "76%" }}>
                <FramedMedia imageUrl={imageUrl} badge={mediaBadge} height={500} cutoutStyle={cutoutStyle} scanner={scanner} />
              </div>
              {sortedLayers.map((layer, idx) => {
                const sp = spring({ frame: Math.max(0, frame - Math.round(durationInFrames * 0.25) - idx * 5), fps, config: { damping: 14, stiffness: 190 } });
                const rot = layer.asset === "gears" ? frame * 1.4 : 0;
                return (
                  <div
                    key={`${layer.asset}-${idx}`}
                    style={{
                      position: "absolute",
                      left: idx % 2 === 0 ? "4%" : "78%",
                      top: idx % 2 === 0 ? "12%" : "52%",
                      transform: `scale(${(sp * (layer.scale ?? 0.9)).toFixed(3)}) rotate(${rot}deg)`,
                      zIndex: 6,
                    }}
                  >
                    <SvgAsset asset={layer.asset} theme={theme} size={210} draw={draw} />
                  </div>
                );
              })}
            </div>
          ) : (
            <div style={{ position: "relative", width: "100%", height: 540 }}>
              {sortedLayers.map((layer, idx) => {
                const sp = spring({ frame: Math.max(0, frame - idx * 6), fps, config: { damping: 14, stiffness: 190 } });
                const leftPct = `${layer.x ?? 50}%`;
                const topPct = `${layer.y ?? 50}%`;
                const dy = layer.motion === "float" ? Math.sin(frame * 0.08 + idx) * 12 : 0;
                const dx = layer.motion === "drift" ? Math.sin(frame * 0.05 + idx) * 18 : 0;
                const rot = layer.asset === "gears" ? frame * 1.4 : 0;
                return (
                  <div
                    key={`${layer.asset}-${idx}`}
                    style={{
                      position: "absolute",
                      left: leftPct,
                      top: topPct,
                      transform: `translate(-50%, -50%) translate(${dx.toFixed(1)}px, ${dy.toFixed(1)}px) scale(${(sp * (layer.scale ?? 1.1)).toFixed(3)}) rotate(${rot}deg)`,
                    }}
                  >
                    <SvgAsset asset={layer.asset} theme={theme} size={260} draw={draw} />
                  </div>
                );
              })}
            </div>
          )}
        </div>

        {caption && (
          <div
            style={{
              fontSize: TYPE_SCALE.caption.fontSize,
              fontWeight: TYPE_SCALE.caption.fontWeight,
              lineHeight: TYPE_SCALE.caption.lineHeight,
              color: theme.colors.isDark && imageUrl ? "#CBD5E1" : hexWithAlpha(theme.colors.ink, 0.8),
              textAlign: "center",
              textShadow: theme.colors.isDark && imageUrl ? "0 4px 16px rgba(0,0,0,0.9)" : "none",
              transform: `translateY(${interpolate(capSp, [0, 1], [18, 0])}px)`,
              opacity: interpolate(capSp, [0, 0.3], [0, 1], { extrapolateRight: "clamp" }),
            }}
          >
            <SmartText text={caption} />
          </div>
        )}
      </SafeFrame>
    </AbsoluteFill>
  );
};
