import type { LookFile } from "./types";

export const editorialCinemaLook: LookFile = {
  name: "editorial_cinema",
  label: "Editorial Museum Cinema",
  colors: {
    stage: "#e8e0cf",
    stageHighlight: "#f5efe2",
    paper: "#fbf8f1",
    paperEdge: "#ffffff",
    ink: "#142030",
    inkSoft: "rgba(20,32,48,0.76)",
    tape: "#142030",
    tapeText: "#fbf8f1",
    accent: "#d97706",
    accentSecondary: "#2c5d63",
    title: "#142030",
    grid: "rgba(20,32,48,0.06)",
    shadowColor: "rgba(20,24,32,0.28)",
  },
  fonts: {
    display: '"Playfair Display", "Noto Sans Sinhala", Georgia, serif',
    body: '"Inter", "Noto Sans Sinhala", system-ui, sans-serif',
    mono: '"IBM Plex Mono", monospace',
  },
  lighting: {
    spotlightColor: "rgba(255,244,214,0.34)",
    spotlightIntensity: 0.55,
    vignette: 0.34,
    grainOpacity: 0.08,
    flicker: 0.012,
    gradeFilter: "contrast(1.04) saturate(0.95)",
    showStageGrid: false,
    gridOpacity: 0,
    ambientGlowRgb: "245,198,110",
  },
  motion: {
    printSpring: { damping: 16, stiffness: 150, mass: 0.85 },
    snappySpring: { damping: 20, stiffness: 250, mass: 0.6 },
    cameraRollDeg: 1.0,
    gateWeavePx: 0.6,
  },
  shape: {
    printBorderRatio: 0.04,
    cornerRadius: 6,
    pinRadius: 8,
  },
};
