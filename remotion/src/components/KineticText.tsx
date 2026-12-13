import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { useTheme } from "../theme";
import { containsSinhala } from "../utils/unicodeToFm";

export interface KineticTextProps {
  text?: string;
  emphasisWords?: string[];
  style?: "highlight" | "editorial" | "typewriter";
  align?: "left" | "center";
}

export const KineticText: React.FC<KineticTextProps> = ({
  text = "",
  emphasisWords = [],
  style = "highlight",
  align = "center",
}) => {
  const theme = useTheme();
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const words = text.trim().split(/\s+/).filter(Boolean);
  const emphasisSet = new Set(emphasisWords.map((w) => w.toLowerCase().replace(/[.,!?;:"'()]/g, "")));
  const isSi = containsSinhala(text);

  return (
    <AbsoluteFill
      style={{
        padding: theme.margin,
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
          columnGap: isSi ? 20 : 22,
          rowGap: 18,
          maxWidth: 1620,
          lineHeight: isSi ? 1.35 : 1.15,
        }}
      >
        {words.map((w, i) => {
          const delay = Math.min(20, i * 2);
          const fLocal = Math.max(0, frame - delay);
          const sp = spring({ frame: fLocal, fps, config: { damping: 12, stiffness: 320, mass: 0.45 } });
          const clean = w.toLowerCase().replace(/[.,!?;:"'()]/g, "");
          const isEmph = clean.length >= 2 && (emphasisSet.has(clean) || emphasisWords.some((e) => e.toLowerCase() === clean));
          const sweep = interpolate(fLocal, [0, 8], [0, 100], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

          const fontSize = style === "editorial" ? (isSi ? 64 : 74) : isEmph ? (isSi ? 72 : 84) : isSi ? 62 : 70;
          const visibleOpacity =
            style === "typewriter"
              ? frame >= delay
                ? 1
                : 0
              : interpolate(sp, [0, 0.35], [0, 1], { extrapolateRight: "clamp" });

          return (
            <span
              key={i}
              style={{
                display: "inline-block",
                position: "relative",
                fontFamily: isSi ? '"Noto Sans Sinhala", sans-serif' : isEmph ? theme.fonts.display : theme.fonts.body,
                fontSize,
                fontWeight: isEmph ? 800 : 700,
                color: isEmph ? theme.colors.inkOnAccent1 : theme.colors.ink,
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
                    backgroundColor: theme.colors.accent1,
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
    </AbsoluteFill>
  );
};
