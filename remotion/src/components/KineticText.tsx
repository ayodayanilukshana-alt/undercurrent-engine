import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { SafeFrame, TYPE_SCALE, useTheme } from "../theme";
import { hexWithAlpha } from "../utils/colorGuard";
import { containsSinhala } from "../utils/unicodeToFm";
import { FullBleedBackdrop } from "./FramedMedia";
import { HandDrawnCircle } from "./HandDrawnCircle";

export interface KineticTextProps {
  text?: string;
  emphasisWords?: string[];
  style?: "highlight" | "editorial" | "typewriter";
  align?: "left" | "center";
  imageUrl?: string;
  redCircle?: string;
}

export const KineticText: React.FC<KineticTextProps> = ({
  text = "",
  emphasisWords = [],
  style = "highlight",
  align = "center",
  imageUrl,
  redCircle,
}) => {
  const theme = useTheme();
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  const words = text.trim().split(/\s+/).filter(Boolean);
  const emphasisSet = new Set(emphasisWords.map((w) => w.toLowerCase().replace(/[.,!?;:"'()]/g, "")));
  const isSi = containsSinhala(text);
  const fg = theme.colors.isDark && imageUrl ? "#FFFFFF" : theme.colors.ink;

  const spreadFrames = Math.max(10, Math.round(durationInFrames * 0.62));
  const stepF = words.length > 1 ? spreadFrames / words.length : 2;

  return (
    <AbsoluteFill>
      <FullBleedBackdrop imageUrl={imageUrl} darkness={0.72} />

      <div
        style={{
          position: "absolute",
          top: "50%",
          left: "50%",
          width: 680,
          height: 680,
          marginLeft: -340,
          marginTop: -340,
          borderRadius: "50%",
          background: hexWithAlpha(theme.colors.accent1, 0.14),
          border: `3px solid ${hexWithAlpha(theme.colors.accent1, 0.35)}`,
          transform: `scale(${(0.85 + 0.16 * Math.sin(frame * 0.05)).toFixed(3)})`,
          pointerEvents: "none",
        }}
      />

      <SafeFrame
        style={{
          justifyContent: "center",
          alignItems: align === "center" ? "center" : "flex-start",
        }}
      >
        <div
          style={{
            display: "flex",
            flexWrap: "wrap",
            justifyContent: align === "center" ? "center" : "flex-start",
            alignItems: "baseline",
            columnGap: isSi ? 18 : 22,
            rowGap: 18,
            maxWidth: TYPE_SCALE.heroTitle.maxWidth,
            textWrap: "balance",
            lineHeight: isSi ? 1.35 : 1.18,
          }}
        >
          {words.map((w, i) => {
            const delay = Math.round(i * stepF);
            const fLocal = Math.max(0, frame - delay);
            const sp = spring({ frame: fLocal, fps, config: { damping: 11, stiffness: 320, mass: 0.45 } });
            const clean = w.toLowerCase().replace(/[.,!?;:"'()]/g, "");
            const isEmph =
              clean.length >= 2 && (emphasisSet.has(clean) || emphasisWords.some((e) => e.toLowerCase() === clean));
            const sweep = interpolate(fLocal, [0, 8], [0, 100], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

            const fontSize =
              style === "editorial"
                ? TYPE_SCALE.sectionTitle.fontSize
                : isEmph
                  ? 62
                  : TYPE_SCALE.sectionTitle.fontSize;
            const visibleOpacity =
              style === "typewriter"
                ? frame >= delay
                  ? 1
                  : 0
                : interpolate(sp, [0, 0.3], [0, 1], { extrapolateRight: "clamp" });

            return (
              <span
                key={i}
                style={{
                  display: "inline-block",
                  position: "relative",
                  fontFamily: isSi ? '"Noto Sans Sinhala", sans-serif' : isEmph ? theme.fonts.display : theme.fonts.body,
                  fontSize,
                  fontWeight: isEmph ? 900 : 700,
                  color: isEmph ? theme.colors.highlightInk : fg,
                  padding: isEmph ? "4px 18px" : "0 2px",
                  borderRadius: theme.radius,
                  transform:
                    style === "typewriter"
                      ? "none"
                      : `translateY(${interpolate(sp, [0, 1], [30, 0])}px) scale(${interpolate(sp, [0, 1], [0.78, 1])})`,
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

        {redCircle && (
          <div style={{ marginTop: 48 }}>
            <HandDrawnCircle delayFrac={0.5}>
              <span
                style={{
                  fontFamily: theme.fonts.mono,
                  fontSize: TYPE_SCALE.sectionTitle.fontSize,
                  fontWeight: 800,
                  color: fg,
                }}
              >
                {redCircle}
              </span>
            </HandDrawnCircle>
          </div>
        )}
      </SafeFrame>
    </AbsoluteFill>
  );
};
