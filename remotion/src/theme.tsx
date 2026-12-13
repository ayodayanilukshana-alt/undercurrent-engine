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

export const TYPE_SCALE = {
  eyebrow: { fontSize: 21, fontWeight: 600, letterSpacing: "0.14em", textTransform: "uppercase" as const, lineHeight: 1.2 },
  heroTitle: { fontSize: 76, fontWeight: 800, lineHeight: 1.08, maxWidth: 1350 },
  sectionTitle: { fontSize: 52, fontWeight: 800, lineHeight: 1.15, maxWidth: 1350 },
  body: { fontSize: 34, fontWeight: 500, lineHeight: 1.35, maxWidth: 1200 },
  caption: { fontSize: 23, fontWeight: 600, lineHeight: 1.35 },
  giantStat: { fontSize: 124, fontWeight: 900, lineHeight: 0.96, fontVariantNumeric: "tabular-nums" as const },
} as const;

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

  const cardSurface = usePresetColors ? preset.cardSurface : dark ? "#121826" : "#FFFDF8";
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

// Deterministic floating dust/bokeh seeds (no Math.random())
const DUST_PARTICLES = Array.from({ length: 14 }, (_, i) => ({
  x0: (i * 149) % 1920,
  y0: (i * 97 + 60) % 1080,
  r: 2 + (i % 4) * 1.4,
  vx: ((i % 3) - 1) * 0.9 + 0.5,
  vy: -0.6 - (i % 5) * 0.25,
  phase: i * 0.7,
}));

/**
 * Cinema Background + Volumetric Lighting + Floating Bokeh Dust + Animated Film Grain + Edge Vignette.
 */
export const BackgroundLayer: React.FC<{ watermarkText?: string }> = ({ watermarkText = "UNDERCURRENT" }) => {
  const theme = useTheme();
  const frame = useCurrentFrame();
  const { colors, world } = theme;
  const gridCol = hexWithAlpha(colors.ink, colors.isDark ? 0.065 : 0.08);
  const accentGlow = hexWithAlpha(colors.accent1, world === "gallery_spotlight" ? 0.26 : 0.16);
  const driftX = (frame * 1.1) % 52;
  const driftY = (frame * 0.55) % 52;
  const wmShift = interpolate(frame % 240, [0, 240], [80, -180]);
  const grainOffsetX = (frame * 41) % 128;
  const grainOffsetY = (frame * 67) % 128;
  const spotSweep = Math.sin(frame * 0.055) * 110;

  return (
    <AbsoluteFill style={{ backgroundColor: colors.bg, overflow: "hidden" }}>
      {world === "vintage_collage" && (
        <AbsoluteFill
          style={{
            backgroundImage:
              "linear-gradient(to right, rgba(14,116,144,0.12) 1.5px, transparent 1.5px), linear-gradient(to bottom, rgba(14,116,144,0.12) 1.5px, transparent 1.5px)",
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
            backgroundImage: `radial-gradient(${hexWithAlpha(colors.ink, 0.095)} 1.6px, transparent 1.6px)`,
            backgroundSize: "38px 38px",
            backgroundPosition: `${driftX * 0.5}px ${driftY * 0.5}px`,
          }}
        />
      )}

      {/* Overhead Volumetric Spotlight Cone or Marble Rim Glow */}
      {world === "gallery_spotlight" ? (
        <div
          style={{
            position: "absolute",
            inset: 0,
            background: `radial-gradient(ellipse 68% 72% at ${50 + spotSweep * 0.06}% 16%, ${accentGlow}, transparent 70%)`,
            pointerEvents: "none",
          }}
        />
      ) : (
        <div
          style={{
            position: "absolute",
            top: -220,
            right: -180 + spotSweep,
            width: 840,
            height: 840,
            borderRadius: "50%",
            background: `radial-gradient(circle, ${accentGlow} 0%, transparent 68%)`,
            filter: "blur(38px)",
            pointerEvents: "none",
          }}
        />
      )}

      {/* Giant Drifting Semi-Transparent Watermark Typography */}
      <div
        style={{
          position: "absolute",
          top: 90,
          left: -140,
          fontFamily: theme.fonts.display,
          fontSize: 224,
          fontWeight: 900,
          color: "transparent",
          WebkitTextStroke: `2.5px ${hexWithAlpha(colors.ink, colors.isDark ? 0.085 : 0.075)}`,
          whiteSpace: "nowrap",
          transform: `translateX(${wmShift}px)`,
          letterSpacing: -5,
          pointerEvents: "none",
        }}
      >
        {watermarkText} • {watermarkText}
      </div>

      {/* Subtle Floating Cinematic Dust / Bokeh Particles */}
      <svg width="1920" height="1080" style={{ position: "absolute", inset: 0, pointerEvents: "none" }}>
        {DUST_PARTICLES.map((p, idx) => {
          const cx = (p.x0 + frame * p.vx + 1920) % 1920;
          const cy = (p.y0 + frame * p.vy + 1080) % 1080;
          const op = (0.14 + 0.1 * Math.sin(frame * 0.08 + p.phase)) * (colors.isDark ? 1 : 0.55);
          return <circle key={idx} cx={cx} cy={cy} r={p.r} fill={idx % 3 === 0 ? colors.accent1 : colors.ink} opacity={op} />;
        })}
      </svg>

      {/* Corner Viewfinder Brackets */}
      {[
        { top: 44, left: 44, borderTop: `3px solid ${hexWithAlpha(colors.accent1, 0.55)}`, borderLeft: `3px solid ${hexWithAlpha(colors.accent1, 0.55)}` },
        { top: 44, right: 44, borderTop: `3px solid ${hexWithAlpha(colors.accent1, 0.55)}`, borderRight: `3px solid ${hexWithAlpha(colors.accent1, 0.55)}` },
        { bottom: 44, left: 44, borderBottom: `3px solid ${hexWithAlpha(colors.accent1, 0.55)}`, borderLeft: `3px solid ${hexWithAlpha(colors.accent1, 0.55)}` },
        { bottom: 44, right: 44, borderBottom: `3px solid ${hexWithAlpha(colors.accent1, 0.55)}`, borderRight: `3px solid ${hexWithAlpha(colors.accent1, 0.55)}` },
      ].map((pos, idx) => (
        <div key={idx} style={{ position: "absolute", width: 32, height: 32, pointerEvents: "none", ...pos }} />
      ))}

      {/* Deterministic Animated Film Grain */}
      <svg width="1920" height="1080" style={{ position: "absolute", inset: 0, opacity: colors.isDark ? 0.065 : 0.05, pointerEvents: "none" }}>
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

      {/* Edge Vignette */}
      <AbsoluteFill
        style={{
          background: colors.isDark
            ? "radial-gradient(ellipse at center, transparent 52%, rgba(0,0,0,0.64) 100%)"
            : "radial-gradient(ellipse at center, transparent 58%, rgba(20,16,12,0.22) 100%)",
          pointerEvents: "none",
        }}
      />
    </AbsoluteFill>
  );
};

/**
 * Strict 1920x1080 Safe Frame Container keeping all foreground typography & UI well inside edges.
 */
export const SafeFrame: React.FC<{
  children: React.ReactNode;
  style?: React.CSSProperties;
}> = ({ children, style }) => (
  <div
    style={{
      position: "absolute",
      inset: 0,
      padding: "96px 128px",
      boxSizing: "border-box",
      width: "100%",
      height: "100%",
      maxWidth: 1920,
      maxHeight: 1080,
      overflow: "hidden",
      display: "flex",
      flexDirection: "column",
      zIndex: 4,
      ...style,
    }}
  >
    {children}
  </div>
);

/**
 * Separated Camera Motion:
 * - "foreground": strictly capped scale <= 1.016 so typography NEVER clips viewport edges
 * - "media": full cinema zoom/pan/3D-tilt for background plates & artwork
 */
export const CameraRig: React.FC<{
  sceneIndex?: number;
  impact?: boolean;
  variant?: "foreground" | "media";
  children: React.ReactNode;
}> = ({ sceneIndex = 0, impact = false, variant = "foreground", children }) => {
  const theme = useTheme();
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const dur = Math.max(2, durationInFrames);
  const p = interpolate(frame, [0, dur - 1], [0, 1], { extrapolateRight: "clamp" });

  const dir = sceneIndex % 2 === 0 ? 1 : -1;

  if (variant === "foreground") {
    // Strictly capped <= 1.016 scale & tiny vertical float only — zero left/right viewport clipping
    const fgScale = interpolate(p, [0, 1], [1.0, 1.015]);
    const fgTy = Math.sin(frame * 0.08 + sceneIndex) * 2.5;
    const shakeY = impact && frame < 7 ? Math.cos(frame * 4.0) * (7 - frame) * 0.35 : 0;
    return (
      <AbsoluteFill
        style={{
          maxWidth: 1920,
          maxHeight: 1080,
          overflow: "hidden",
          transform: `scale(${fgScale.toFixed(4)}) translate3d(0px, ${(fgTy + shakeY).toFixed(2)}px, 0)`,
          transformOrigin: "center center",
        }}
      >
        {children}
      </AbsoluteFill>
    );
  }

  // Deep 3D cinema camera motion for background/media layers
  const baseScale = interpolate(p, [0, 1], [1.0, 1.045]);
  const punchIn = interpolate(p, [0.35, 0.50, 0.85, 1.0], [0, 0.065, 0.08, 0.085], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.inOut(Easing.cubic),
  });
  const scale = baseScale + punchIn;

  let rotY = Math.sin(p * Math.PI) * 1.8 * dir;
  const rotX = Math.cos(p * Math.PI * 0.85) * 1.1;
  let tx = Math.sin(p * Math.PI) * -14 * dir;
  const ty = Math.sin(frame * 0.09 + sceneIndex) * 4.5;

  if (theme.camera === "pan-drift" || theme.world === "dark_tactical_ui") {
    tx = interpolate(p, [0, 1], [18 * dir, -18 * dir]);
    rotY = interpolate(p, [0, 1], [-2.1 * dir, 1.7 * dir]);
  }

  const shakeX = impact && frame < 9 ? Math.sin(frame * 3.6) * (9 - frame) * 0.65 : 0;
  const shakeY = impact && frame < 9 ? Math.cos(frame * 4.1) * (9 - frame) * 0.45 : 0;

  return (
    <AbsoluteFill
      style={{
        transform: `perspective(1400px) rotateX(${rotX.toFixed(2)}deg) rotateY(${rotY.toFixed(2)}deg) scale(${scale.toFixed(4)}) translate3d(${(tx + shakeX).toFixed(2)}px, ${(ty + shakeY).toFixed(2)}px, 0)`,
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
        ? `2.5px solid ${hexWithAlpha(colors.accent2, 0.55)}`
        : world === "editorial_luxury"
          ? `2px solid ${hexWithAlpha(colors.accent1, 0.58)}`
          : `2px solid ${hexWithAlpha(colors.accent1, 0.44)}`;

  return (
    <div
      style={{
        backgroundColor: world === "dark_tactical_ui" ? hexWithAlpha(colors.cardSurface, 0.84) : colors.cardSurface,
        color: colors.cardInk,
        border,
        borderLeft: accentBar ? `10px solid ${colors.accent1}` : border,
        borderRadius: theme.radius,
        boxShadow:
          world === "dark_tactical_ui"
            ? `0 26px 65px rgba(0,0,0,0.55), 0 0 36px ${hexWithAlpha(colors.accent2, 0.18)}`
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
