import React, { createContext, useContext } from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { resolveOfflineFont } from "./fonts/fontRegistry";
import { theQuietStandardDna } from "./themes/the-quiet-standard";
import type {
  CameraKind,
  CardKind,
  EasingKind,
  FillStyle,
  MapStyleKind,
  StyleDNA,
  TextureKind,
  VisualWorldKind,
} from "./types";
import {
  ensureHighlightFill,
  ensureReadableText,
  ensureVividAccent,
  hexWithAlpha,
  inkOnColor,
  isDarkColor,
} from "./utils/colorGuard";

export interface ResolvedTheme {
  dna: StyleDNA;
  world: VisualWorldKind;
  colors: {
    bg: string;
    ink: string;
    accent1: string;
    accent2: string;
    danger: string;
    muted: string;
    cardSurface: string;
    cardInk: string;
    cardMuted: string;
    cardBorder: string;
    inkOnAccent1: string;
    inkOnAccent2: string;
    highlightBg: string;
    highlightInk: string;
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

const WORLD_PALETTE_DEFAULTS: Record<
  VisualWorldKind,
  { bg: string; ink: string; accent1: string; accent2: string; danger: string; cardSurface: string; cardInk: string }
> = {
  gallery_spotlight: {
    bg: "#0A0C10",
    ink: "#F8F4EC",
    accent1: "#F59E0B",
    accent2: "#60A5FA",
    danger: "#EF4444",
    cardSurface: "#131722",
    cardInk: "#F8F4EC",
  },
  vintage_collage: {
    bg: "#EAE2D0",
    ink: "#161A22",
    accent1: "#FDE047",
    accent2: "#0E7490",
    danger: "#DC2626",
    cardSurface: "#FFFDF8",
    cardInk: "#161A22",
  },
  dark_tactical_ui: {
    bg: "#070B14",
    ink: "#F8FAFC",
    accent1: "#F9735B",
    accent2: "#38BDF8",
    danger: "#FF334B",
    cardSurface: "#0F172A",
    cardInk: "#F8FAFC",
  },
  editorial_luxury: {
    bg: "#14100D",
    ink: "#F7EEDB",
    accent1: "#E0A43B",
    accent2: "#7FB085",
    danger: "#E11D48",
    cardSurface: "#1E1814",
    cardInk: "#F7EEDB",
  },
};

export function inferWorld(dna: StyleDNA): VisualWorldKind {
  if (dna.world) return dna.world;
  if (dna.texture === "grid" || dna.texture === "blueprint") return "dark_tactical_ui";
  if (dna.texture === "paper") return "vintage_collage";
  if (dna.texture === "chalk") return "editorial_luxury";
  return isDarkColor(dna.palette.bg) ? "gallery_spotlight" : "vintage_collage";
}

export function buildTheme(dnaInput?: StyleDNA, worldOverride?: VisualWorldKind): ResolvedTheme {
  const dna = dnaInput || theQuietStandardDna;
  const world = worldOverride || inferWorld(dna);
  const preset = WORLD_PALETTE_DEFAULTS[world];
  const usePresetColors = Boolean(worldOverride);

  const bg = usePresetColors ? preset.bg : dna.palette.bg;
  const dark = isDarkColor(bg);
  const ink = ensureReadableText(usePresetColors ? preset.ink : dna.palette.ink, bg);
  const accent1 = ensureVividAccent(usePresetColors ? preset.accent1 : dna.palette.accent1, bg, preset.accent1);
  const accent2 = ensureVividAccent(usePresetColors ? preset.accent2 : dna.palette.accent2, bg, preset.accent2);
  const danger = preset.danger;
  const muted = ensureReadableText(dna.palette.muted, bg);

  const cardSurface = usePresetColors
    ? preset.cardSurface
    : dark
      ? "#121826"
      : "#FFFDF8";
  const cardInk = ensureReadableText(usePresetColors ? preset.cardInk : ink, cardSurface);
  const cardMuted = ensureReadableText(muted, cardSurface);
  const cardBorder = hexWithAlpha(cardInk, dark ? 0.22 : 0.25);
  const hl = ensureHighlightFill(accent1, ink, bg);

  return {
    dna,
    world,
    colors: {
      bg,
      ink,
      accent1,
      accent2,
      danger,
      muted,
      cardSurface,
      cardInk,
      cardMuted,
      cardBorder,
      inkOnAccent1: inkOnColor(accent1),
      inkOnAccent2: inkOnColor(accent2),
      highlightBg: hl.fill,
      highlightInk: hl.ink,
      isDark: dark,
    },
    fonts: {
      display: resolveOfflineFont(dna.typography.display, "display"),
      body: resolveOfflineFont(dna.typography.body, "body"),
      mono: resolveOfflineFont(dna.typography.mono_numbers, "mono"),
      textCase: dna.typography.case || "sentence",
    },
    stroke: Math.max(2, dna.illustration.stroke_width || 2.5),
    radius: world === "vintage_collage" ? 6 : dna.illustration.corner === "rounded" ? 18 : 6,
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

export const ThemeProvider: React.FC<{
  dna?: StyleDNA;
  worldOverride?: VisualWorldKind;
  children: React.ReactNode;
}> = ({ dna, worldOverride, children }) => {
  const theme = buildTheme(dna, worldOverride);
  return <ThemeContext.Provider value={theme}>{children}</ThemeContext.Provider>;
};

export function useTheme(): ResolvedTheme {
  return useContext(ThemeContext);
}

/**
 * Cinema Background + Volumetric Lighting + Animated Film Grain + Edge Vignette.
 */
export const BackgroundLayer: React.FC<{ watermarkText?: string }> = ({ watermarkText = "UNDERCURRENT" }) => {
  const theme = useTheme();
  const frame = useCurrentFrame();
  const { colors, world } = theme;
  const gridCol = hexWithAlpha(colors.ink, colors.isDark ? 0.065 : 0.08);
  const accentGlow = hexWithAlpha(colors.accent1, world === "gallery_spotlight" ? 0.24 : 0.16);
  const driftX = (frame * 0.75) % 52;
  const driftY = (frame * 0.35) % 52;
  const wmShift = interpolate(frame % 240, [0, 240], [60, -140]);
  const grainOffsetX = (frame * 37) % 128;
  const grainOffsetY = (frame * 53) % 128;
  const spotSweep = Math.sin(frame * 0.04) * 90;

  return (
    <AbsoluteFill style={{ backgroundColor: colors.bg, overflow: "hidden" }}>
      {/* 1. World-specific surface pattern */}
      {world === "vintage_collage" && (
        <AbsoluteFill
          style={{
            backgroundImage: `linear-gradient(to right, rgba(14,116,144,0.12) 1.5px, transparent 1.5px), linear-gradient(to bottom, rgba(14,116,144,0.12) 1.5px, transparent 1.5px)`,
            backgroundSize: "52px 52px",
            backgroundPosition: `${driftX}px ${driftY}px`,
          }}
        />
      )}
      {world === "dark_tactical_ui" && (
        <AbsoluteFill
          style={{
            backgroundImage: `linear-gradient(to right, ${gridCol} 1.5px, transparent 1.5px), linear-gradient(to bottom, ${gridCol} 1.5px, transparent 1.5px)`,
            backgroundSize: "56px 56px",
            backgroundPosition: `${driftX}px ${driftY}px`,
          }}
        />
      )}
      {(world === "gallery_spotlight" || world === "editorial_luxury") && (
        <AbsoluteFill
          style={{
            backgroundImage: `radial-gradient(${hexWithAlpha(colors.ink, 0.09)} 1.6px, transparent 1.6px)`,
            backgroundSize: "38px 38px",
            backgroundPosition: `${driftX * 0.5}px ${driftY * 0.5}px`,
          }}
        />
      )}

      {/* 2. Overhead Volumetric Spotlight Cone (gallery_spotlight) or Marble Rim Glow (editorial_luxury / tactical) */}
      {world === "gallery_spotlight" ? (
        <div
          style={{
            position: "absolute",
            inset: 0,
            background: `radial-gradient(ellipse 68% 72% at ${50 + spotSweep * 0.05}% 18%, ${accentGlow}, transparent 68%)`,
            pointerEvents: "none",
          }}
        />
      ) : (
        <div
          style={{
            position: "absolute",
            top: -220,
            right: -180 + spotSweep,
            width: 820,
            height: 820,
            borderRadius: "50%",
            background: `radial-gradient(circle, ${accentGlow} 0%, transparent 68%)`,
            filter: "blur(38px)",
            pointerEvents: "none",
          }}
        />
      )}

      {/* 3. Giant Drifting Semi-Transparent Watermark Typography for Z-Depth */}
      <div
        style={{
          position: "absolute",
          top: 90,
          left: -120,
          fontFamily: theme.fonts.display,
          fontSize: 220,
          fontWeight: 900,
          color: "transparent",
          WebkitTextStroke: `2.5px ${hexWithAlpha(colors.ink, colors.isDark ? 0.08 : 0.07)}`,
          whiteSpace: "nowrap",
          transform: `translateX(${wmShift}px)`,
          letterSpacing: -5,
          pointerEvents: "none",
        }}
      >
        {watermarkText} • {watermarkText}
      </div>

      {/* 4. Editorial Viewfinder / Architectural Corner Brackets */}
      {[
        { top: 44, left: 44, borderTop: `3px solid ${hexWithAlpha(colors.accent1, 0.55)}`, borderLeft: `3px solid ${hexWithAlpha(colors.accent1, 0.55)}` },
        { top: 44, right: 44, borderTop: `3px solid ${hexWithAlpha(colors.accent1, 0.55)}`, borderRight: `3px solid ${hexWithAlpha(colors.accent1, 0.55)}` },
        { bottom: 44, left: 44, borderBottom: `3px solid ${hexWithAlpha(colors.accent1, 0.55)}`, borderLeft: `3px solid ${hexWithAlpha(colors.accent1, 0.55)}` },
        { bottom: 44, right: 44, borderBottom: `3px solid ${hexWithAlpha(colors.accent1, 0.55)}`, borderRight: `3px solid ${hexWithAlpha(colors.accent1, 0.55)}` },
      ].map((pos, idx) => (
        <div key={idx} style={{ position: "absolute", width: 32, height: 32, pointerEvents: "none", ...pos }} />
      ))}

      {/* 5. Deterministic Procedural Film Grain Overlay */}
      <svg
        width="1920"
        height="1080"
        style={{
          position: "absolute",
          inset: 0,
          opacity: colors.isDark ? 0.055 : 0.045,
          pointerEvents: "none",
        }}
      >
        <defs>
          <pattern id="uc-grain" width="96" height="96" patternUnits="userSpaceOnUse" patternTransform={`translate(${grainOffsetX}, ${grainOffsetY})`}>
            <circle cx="12" cy="18" r="1.1" fill={colors.ink} />
            <circle cx="44" cy="11" r="0.9" fill={colors.ink} />
            <circle cx="77" cy="34" r="1.2" fill={colors.ink} />
            <circle cx="24" cy="61" r="1.0" fill={colors.ink} />
            <circle cx="62" cy="79" r="1.1" fill={colors.ink} />
            <circle cx="88" cy="86" r="0.8" fill={colors.ink} />
          </pattern>
        </defs>
        <rect width="1920" height="1080" fill="url(#uc-grain)" />
      </svg>

      {/* 6. Cinematic Edge Vignette */}
      <AbsoluteFill
        style={{
          background: colors.isDark
            ? "radial-gradient(ellipse at center, transparent 54%, rgba(0,0,0,0.62) 100%)"
            : "radial-gradient(ellipse at center, transparent 58%, rgba(20,16,12,0.22) 100%)",
          pointerEvents: "none",
        }}
      />
    </AbsoluteFill>
  );
};

/**
 * Continuous 3D CSS Perspective Camera Rig (NEVER static!).
 */
export const CameraRig: React.FC<{ sceneIndex?: number; children: React.ReactNode }> = ({
  sceneIndex = 0,
  children,
}) => {
  const theme = useTheme();
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const p = durationInFrames > 1 ? interpolate(frame, [0, durationInFrames - 1], [0, 1], { extrapolateRight: "clamp" }) : 0;

  const dir = sceneIndex % 2 === 0 ? 1 : -1;
  let scale = interpolate(p, [0, 1], [1.0, 1.045]);
  let rotY = Math.sin(p * Math.PI) * 1.4 * dir;
  let rotX = Math.cos(p * Math.PI * 0.8) * 0.9;
  let tx = 0;
  let ty = Math.sin(frame * 0.08 + sceneIndex) * 4;

  if (theme.camera === "pan-drift" || theme.world === "dark_tactical_ui") {
    tx = interpolate(p, [0, 1], [14 * dir, -14 * dir]);
    rotY = interpolate(p, [0, 1], [-1.8 * dir, 1.4 * dir]);
  } else if (theme.camera === "parallax" || theme.world === "editorial_luxury") {
    scale = interpolate(p, [0, 1], [1.04, 1.0]);
    tx = Math.sin(p * Math.PI) * -16 * dir;
    rotY = Math.cos(p * Math.PI) * 1.6 * dir;
  }

  return (
    <AbsoluteFill
      style={{
        transform: `perspective(1200px) rotateX(${rotX.toFixed(2)}deg) rotateY(${rotY.toFixed(2)}deg) scale(${scale.toFixed(4)}) translate3d(${tx.toFixed(2)}px, ${ty.toFixed(2)}px, 0)`,
        transformOrigin: "center center",
      }}
    >
      {children}
    </AbsoluteFill>
  );
};

export const CardFrame: React.FC<{
  children: React.ReactNode;
  style?: React.CSSProperties;
  accentBar?: boolean;
  tiltDeg?: number;
}> = ({ children, style, accentBar = false, tiltDeg = 0 }) => {
  const theme = useTheme();
  const { world, colors } = theme;

  const border =
    world === "vintage_collage"
      ? `3px solid ${colors.cardInk}`
      : world === "dark_tactical_ui"
        ? `2.5px solid ${hexWithAlpha(colors.accent2, 0.5)}`
        : world === "editorial_luxury"
          ? `2px solid ${hexWithAlpha(colors.accent1, 0.55)}`
          : `2px solid ${hexWithAlpha(colors.accent1, 0.4)}`;

  return (
    <div
      style={{
        backgroundColor: world === "dark_tactical_ui" ? hexWithAlpha(colors.cardSurface, 0.86) : colors.cardSurface,
        color: colors.cardInk,
        border,
        borderLeft: accentBar ? `10px solid ${colors.accent1}` : border,
        borderRadius: theme.radius,
        boxShadow:
          world === "dark_tactical_ui"
            ? `0 26px 65px rgba(0,0,0,0.55), 0 0 36px ${hexWithAlpha(colors.accent2, 0.16)}`
            : world === "vintage_collage"
              ? "0 24px 55px rgba(22,20,16,0.22)"
              : "0 30px 72px rgba(0,0,0,0.55)",
        transform: tiltDeg !== 0 ? `rotate(${tiltDeg}deg)` : undefined,
        ...style,
      }}
    >
      {children}
    </div>
  );
};
