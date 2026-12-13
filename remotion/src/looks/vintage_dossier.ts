import type { LookFile } from "./types";

export const vintageDossierLook: LookFile = {
  name: "vintage_dossier",
  label: "Vintage Dossier Desk",
  colors: {
    stage: "#15120f",
    stageHighlight: "#342a21",
    paper: "#e6dcc6",
    paperEdge: "#f1e9d6",
    ink: "#1d1914",
    inkSoft: "rgba(40,31,22,0.78)",
    tape: "#0e0c0a",
    tapeText: "#efe6d2",
    accent: "#b8262b",
    accentSecondary: "#3a6ca8",
    title: "#efe6d2",
    grid: "rgba(235,220,190,0.06)",
    shadowColor: "rgba(0,0,0,0.62)",
  },
  fonts: {
    display: '"Playfair Display", Georgia, serif',
    body: '"Inter", system-ui, sans-serif',
    mono: '"IBM Plex Mono", "Courier New", monospace',
  },
  lighting: {
    spotlightColor: "rgba(255,226,178,0.20)",
    spotlightIntensity: 0.72,
    vignette: 0.84,
    grainOpacity: 0.20,
    flicker: 0.04,
    gradeFilter: "sepia(0.14) contrast(1.06)",
    showStageGrid: false,
    gridOpacity: 0,
    ambientGlowRgb: "255,224,175",
  },
  motion: {
    printSpring: { damping: 15, stiffness: 145, mass: 0.9 },
    snappySpring: { damping: 20, stiffness: 260, mass: 0.6 },
    cameraRollDeg: 1.6,
    gateWeavePx: 1.2,
  },
  shape: {
    printBorderRatio: 0.045,
    cornerRadius: 2,
    pinRadius: 9,
  },
};
