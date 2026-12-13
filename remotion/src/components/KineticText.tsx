import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { useTheme } from "../theme";
import { hexWithAlpha } from "../utils/colorGuard";
import { containsSinhala } from "../utils/unicodeToFm";
import { type CutoutStyle, FramedMedia, RedMarkerOval } from "./FramedMedia";

export interface KineticTextProps {
  text?: string;
  emphasisWords?: string[];
  style?: "highlight" | "editorial" | "typewriter";
  align?: "left" | "center";
  imageUrl?: string;
  cutoutStyle?: CutoutStyle;
  redCircle?: string;
}

export const KineticText: React.FC<KineticTextProps> = ({
  text = "",
  emphasisWords = [],
  style = "highlight",
  align = "center",
  imageUrl,
  cutoutStyle = "auto",
  redCircle,
}) => {
  const theme = useTheme();
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const words = text.trim().split(/\s+/).filter(Boolean);
  const emphasisSet = new Set(emphasisWords.map((w) => w.toLowerCase().replace(/[.,!?;:"'()]/g, "")));
  const isSi = containsSinhala(text);

  const kineticBlock = (
    <div
      style={{
        display: "flex",
        flexWrap: "wrap",
        justifyContent: imageUrl || align === "left" ? "flex-start" : "center",
        alignItems: "baseline",
        columnGap: isSi ? 20 : 22,
        rowGap: 18,
        maxWidth: imageUrl ? 980 : 1620,
        lineHeight: isSi ? 1.35 : 1.15,
      }}
    >
      {words.map((w, i) => {
        const delay = Math.min(20, i * 2);
        const fLocal = Math.max(0, frame - delay);
        const sp = spring({ frame: fLocal, fps, config: { damping: 12, stiffness: 320, mass: 0.45 } });
        const clean = w.toLowerCase().replace(/[.,!?;:"'()]/g, "");
        const isEmph =
          clean.length >= 2 && (emphasisSet.has(clean) || emphasisWords.some((e) => e.toLowerCase() === clean));
        const sweep = interpolate(fLocal, [0, 8], [0, 100], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

        const fontSize = style === "editorial" ? (isSi ? 62 : 70) : isEmph ? (isSi ? 70 : 82) : isSi ? 60 : 68;
        const visibleOpacity =
          style === "typewriter" ? (frame >= delay ? 1 : 0) : interpolate(sp, [0, 0.35], [0, 1], { extrapolateRight: "clamp" });

        return (
          <span
            key={i}
            style={{
              display: "inline-block",
              position: "relative",
              fontFamily: isSi ? '"Noto Sans Sinhala", sans-serif' : isEmph ? theme.fonts.display : theme.fonts.body,
              fontSize,
              fontWeight: isEmph ? 800 : 700,
              color: isEmph ? theme.colors.highlightInk : theme.colors.ink,
              padding: isEmph ? "4px 18px" : "0 2px",
              borderRadius: theme.radius,
              transform:
                style === "typewriter"
                  ? "none"
                  : `translateY(${interpolate(sp, [0, 1], [28, 0])}px) scale(${interpolate(sp, [0, 1], [0.82, 1])})`,
              opacity: visibleOpacity,
              overflow: "hidden",
            }}
          >
            {isEmph && (
              <span
                style={{
                  position: "absolute",
                  inset: 0,
                  width: `${sweep}%`,
                  backgroundColor: theme.colors.highlightBg,
                  borderRadius: theme.radius,
                  zIndex: -1,
                }}
              />
            )}
            {w}
          </span>
        );
      })}
    </div>
  );

  return (
    <AbsoluteFill
      style={{
        padding: theme.margin,
        justifyContent: "center",
        alignItems: imageUrl ? "stretch" : align === "center" ? "center" : "flex-start",
      }}
    >
      {/* Subtle spotlight halo behind kinetic typography */}
      <div
        style={{
          position: "absolute",
          top: "50%",
          left: imageUrl ? "32%" : "50%",
          width: 680,
          height: 680,
          marginLeft: -340,
          marginTop: -340,
          borderRadius: "50%",
          background: hexWithAlpha(theme.colors.accent1, 0.14),
          border: `2.5px solid ${hexWithAlpha(theme.colors.accent1, 0.35)}`,
          pointerEvents: "none",
        }}
      />

      {imageUrl ? (
        <div style={{ display: "grid", gridTemplateColumns: "1.15fr 0.85fr", gap: 48, alignItems: "center", position: "relative", zIndex: 2 }}>
          <div style={{ display: "flex", flexDirection: "column", gap: 32 }}>
            {kineticBlock}
            {redCircle && (
              <div>
                <RedMarkerOval>
                  <span style={{ fontFamily: theme.fonts.mono, fontSize: 52, fontWeight: 900, color: theme.colors.ink }}>
                    {redCircle}
                  </span>
                </RedMarkerOval>
              </div>
            )}
          </div>
          <FramedMedia imageUrl={imageUrl} height={600} cutoutStyle={cutoutStyle} />
        </div>
      ) : (
        <div style={{ display: "flex", flexDirection: "column", alignItems: align === "center" ? "center" : "flex-start", gap: 36, position: "relative", zIndex: 2 }}>
          {kineticBlock}
          {redCircle && (
            <RedMarkerOval>
              <span style={{ fontFamily: theme.fonts.mono, fontSize: 56, fontWeight: 900, color: theme.colors.ink }}>
                {redCircle}
              </span>
            </RedMarkerOval>
          )}
        </div>
      )}
    </AbsoluteFill>
  );
};
