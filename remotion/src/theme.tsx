import React, { createContext, useContext } from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { resolveOfflineFont } from "./fonts/fontRegistry";
import { theQuietStandardDna } from "./themes/the-quiet-standard";
import type { CameraKind, CardKind, EasingKind, FillStyle, MapStyleKind, StyleDNA, TextureKind } from "./types";
import { ensureReadableText, ensureVividAccent, hexWithAlpha, inkOnColor, isDarkColor } from "./utils/colorGuard";

export interface ResolvedTheme {
  dna: StyleDNA;
  colors: {
    bg: string;
    ink: string;
    accent1: string;
    accent2: string;
    muted: string;
    cardBg: string;
    cardBorder: string;
    inkOnAccent1: string;
    inkOnAccent2: string;
    isDark: boolean;
  };
  fonts: {
    display: string;
    body: string;
    mono: string;
    textCase: "sentence" | "upper" | "title";
  };
  stroke: number;
  radius: number;
  fillStyle: FillStyle;
  easingName: EasingKind;
  ease: (t: number) => number;
  durationMs: number;
  durationFrames: number;
  card: CardKind;
  margin: number;
  texture: TextureKind;
  mapStyle: MapStyleKind;
  camera: CameraKind;
}

const EASINGS: Record<EasingKind, (t: number) => number> = {
  easeInOutCubic: Easing.inOut(Easing.cubic),
  easeOutExpo: Easing.out(Easing.exp),
  spring: Easing.out(Easing.back(1.35)),
  linear: Easing.linear,
};

export function buildTheme(dnaInput?: StyleDNA): ResolvedTheme {
  const dna = dnaInput || theQuietStandardDna;
  const bg = dna.palette.bg;
  const dark = isDarkColor(bg);
  const ink = ensureReadableText(dna.palette.ink, bg);
  const accent1 = ensureVividAccent(dna.palette.accent1, bg, dark ? "#F59E0B" : "#B45309");
  const accent2 = ensureVividAccent(dna.palette.accent2, bg, dark ? "#38BDF8" : "#1E40AF");
  const muted = ensureReadableText(dna.palette.muted, bg);
  const cardBg = dark ? hexWithAlpha("#FFFFFF", 0.06) : hexWithAlpha("#FFFFFF", 0.78);
  const cardBorder = hexWithAlpha(ink, dark ? 0.22 : 0.2);

  return {
    dna,
    colors: {
      bg,
      ink,
      accent1,
      accent2,
      muted,
      cardBg,
      cardBorder,
      inkOnAccent1: inkOnColor(accent1),
      inkOnAccent2: inkOnColor(accent2),
      isDark: dark,
    },
    fonts: {
      display: resolveOfflineFont(dna.typography.display, "display"),
      body: resolveOfflineFont(dna.typography.body, "body"),
      mono: resolveOfflineFont(dna.typography.mono_numbers, "mono"),
      textCase: dna.typography.case || "sentence",
    },
    stroke: Math.max(1.5, dna.illustration.stroke_width || 2.5),
    radius: dna.illustration.corner === "rounded" ? 16 : 0,
    fillStyle: dna.illustration.fill_style,
    easingName: dna.motion.easing,
    ease: EASINGS[dna.motion.easing] || EASINGS.easeInOutCubic,
    durationMs: dna.motion.default_ms,
    durationFrames: Math.max(4, Math.round((dna.motion.default_ms / 1000) * 24)),
    card: dna.layout.card,
    margin: Math.max(96, dna.layout.safe_margin_px || 96),
    texture: dna.texture,
    mapStyle: dna.map_style,
    camera: dna.camera,
  };
}

const ThemeContext = createContext<ResolvedTheme>(buildTheme(theQuietStandardDna));

export const ThemeProvider: React.FC<{ dna?: StyleDNA; children: React.ReactNode }> = ({ dna, children }) => {
  const theme = buildTheme(dna);
  return <ThemeContext.Provider value={theme}>{children}</ThemeContext.Provider>;
};

export function useTheme(): ResolvedTheme {
  return useContext(ThemeContext);
}

export const BackgroundLayer: React.FC = () => {
  const theme = useTheme();
  const frame = useCurrentFrame();
  const { colors, texture } = theme;
  const lineColor = hexWithAlpha(colors.ink, colors.isDark ? 0.08 : 0.07);
  const accentLine = hexWithAlpha(colors.accent2, colors.isDark ? 0.12 : 0.08);
  const drift = (frame * 0.15) % 48;

  return (
    <AbsoluteFill style={{ backgroundColor: colors.bg, overflow: "hidden" }}>
      <svg width="1920" height="1080" style={{ position: "absolute", inset: 0, pointerEvents: "none" }}>
        <defs>
          {texture === "grid" && (
            <pattern id="uc-grid" width="48" height="48" patternUnits="userSpaceOnUse">
              <path d="M 48 0 L 0 0 0 48" fill="none" stroke={lineColor} strokeWidth="1.2" />
            </pattern>
          )}
          {texture === "blueprint" && (
            <pattern id="uc-bp" width="64" height="64" patternUnits="userSpaceOnUse">
              <path d="M 64 0 L 0 0 0 64" fill="none" stroke={accentLine} strokeWidth="1.4" />
              <path d="M 16 0 L 16 64 M 32 0 L 32 64 M 48 0 L 48 64 M 0 16 L 64 16 M 0 32 L 64 32 M 0 48 L 64 48" fill="none" stroke={lineColor} strokeWidth="0.7" />
            </pattern>
          )}
          {texture === "halftone" && (
            <pattern id="uc-dots" width="28" height="28" patternUnits="userSpaceOnUse">
              <circle cx="14" cy="14" r="2.2" fill={lineColor} />
            </pattern>
          )}
          {(texture === "paper" || texture === "chalk") && (
            <pattern id="uc-paper" width="120" height="120" patternUnits="userSpaceOnUse">
              <line x1="0" y1="24" x2="120" y2="24" stroke={lineColor} strokeWidth="0.9" />
              <line x1="0" y1="60" x2="120" y2="60" stroke={lineColor} strokeWidth="0.7" />
              <line x1="0" y1="96" x2="120" y2="96" stroke={lineColor} strokeWidth="0.9" />
              <circle cx="28" cy="40" r="1.4" fill={lineColor} />
              <circle cx="88" cy="78" r="1.2" fill={lineColor} />
            </pattern>
          )}
        </defs>
        {texture === "grid" && <rect width="1920" height="1080" fill="url(#uc-grid)" />}
        {texture === "blueprint" && <rect width="1920" height="1080" fill="url(#uc-bp)" />}
        {texture === "halftone" && <rect width="1920" height="1080" fill="url(#uc-dots)" />}
        {(texture === "paper" || texture === "chalk") && <rect width="1920" height="1080" fill="url(#uc-paper)" />}
        {/* Subtle technical construction framing lines inside safe margin */}
        <rect
          x={theme.margin - 24}
          y={theme.margin - 24}
          width={1920 - (theme.margin - 24) * 2}
          height={1080 - (theme.margin - 24) * 2}
          rx={theme.radius}
          fill="none"
          stroke={hexWithAlpha(colors.ink, 0.12)}
          strokeWidth="1.5"
        />
        <line
          x1={theme.margin - 24}
          y1={theme.margin + 12}
          x2={theme.margin + 44 + drift * 0.1}
          y2={theme.margin + 12}
          stroke={colors.accent1}
          strokeWidth="3"
          opacity={0.75}
        />
      </svg>
    </AbsoluteFill>
  );
};

export const CameraRig: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const theme = useTheme();
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const p = durationInFrames > 1 ? interpolate(frame, [0, durationInFrames - 1], [0, 1], { extrapolateRight: "clamp" }) : 0;

  let transform = "none";
  if (theme.camera === "slow-push") {
    const sc = interpolate(p, [0, 1], [1.0, 1.035]);
    transform = `scale(${sc.toFixed(4)})`;
  } else if (theme.camera === "pan-drift") {
    const tx = interpolate(p, [0, 1], [10, -10]);
    const ty = interpolate(p, [0, 1], [6, -6]);
    transform = `scale(1.02) translate(${tx.toFixed(2)}px, ${ty.toFixed(2)}px)`;
  } else if (theme.camera === "parallax") {
    const tx = Math.sin(p * Math.PI) * -12;
    const sc = interpolate(p, [0, 1], [1.0, 1.025]);
    transform = `scale(${sc.toFixed(4)}) translateX(${tx.toFixed(2)}px)`;
  }

  return <AbsoluteFill style={{ transform, transformOrigin: "center center" }}>{children}</AbsoluteFill>;
};

export const CardFrame: React.FC<{
  children: React.ReactNode;
  style?: React.CSSProperties;
  accentBar?: boolean;
}> = ({ children, style, accentBar = false }) => {
  const theme = useTheme();
  const borderStyle =
    theme.card === "plain"
      ? "none"
      : theme.card === "sticky-note"
        ? `2px solid ${hexWithAlpha(theme.colors.accent1, 0.5)}`
        : `${Math.max(2, theme.stroke * 0.75)}px solid ${theme.colors.cardBorder}`;

  return (
    <div
      style={{
        backgroundColor: theme.card === "plain" ? "transparent" : theme.colors.cardBg,
        border: borderStyle,
        borderLeft: accentBar ? `10px solid ${theme.colors.accent1}` : borderStyle,
        borderRadius: theme.card === "sticky-note" ? 4 : theme.radius,
        boxShadow:
          theme.card === "poster" || theme.card === "sticky-note"
            ? `0 18px 44px ${hexWithAlpha("#000000", theme.colors.isDark ? 0.35 : 0.1)}`
            : "none",
        ...style,
      }}
    >
      {children}
    </div>
  );
};
