import type { LookFile } from "./types";

export const tacticalAtlasLook: LookFile = {
  name: "tactical_atlas",
  label: "Tactical Atlas Command Table",
  colors: {
    stage: "#08101c",
    stageHighlight: "#13233b",
    paper: "#111c2e",
    paperEdge: "#182840",
    ink: "#f1f5f9",
    inkSoft: "rgba(226,232,240,0.78)",
    tape: "#060b14",
    tapeText: "#f8fafc",
    accent: "#f9735b",
    accentSecondary: "#38bdf8",
    title: "#f8fafc",
    grid: "rgba(56,189,248,0.12)",
    shadowColor: "rgba(0,0,0,0.75)",
  },
  fonts: {
    display: '"Space Grotesk", "Inter", sans-serif',
    body: '"Inter", system-ui, sans-serif',
    mono: '"IBM Plex Mono", monospace',
  },
  lighting: {
    spotlightColor: "rgba(56,189,248,0.18)",
    spotlightIntensity: 0.78,
    vignette: 0.82,
    grainOpacity: 0.10,
    flicker: 0.01,
    gradeFilter: "contrast(1.14) saturate(0.92)",
    showStageGrid: true,
    gridOpacity: 0.24,
    ambientGlowRgb: "56,189,248",
  },
  motion: {
    printSpring: { damping: 17, stiffness: 190, mass: 0.75 },
    snappySpring: { damping: 18, stiffness: 300, mass: 0.5 },
    cameraRollDeg: 0.8,
    gateWeavePx: 0.4,
  },
  shape: {
    printBorderRatio: 0.028,
    cornerRadius: 8,
    pinRadius: 8,
  },
};
