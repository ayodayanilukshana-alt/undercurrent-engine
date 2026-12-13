import type { LookFile } from "./types";

export const noir3dArchiveLook: LookFile = {
  name: "noir_3d_archive",
  label: "Noir 3D Archive Void",
  colors: {
    stage: "#07090d",
    stageHighlight: "#181d27",
    paper: "#ebe7de",
    paperEdge: "#f4f1ea",
    ink: "#111318",
    inkSoft: "rgba(17,19,24,0.78)",
    tape: "#0c0e13",
    tapeText: "#f8fafc",
    accent: "#dc2626",
    accentSecondary: "#e5a93c",
    title: "#f8f6f1",
    grid: "rgba(148,163,184,0.08)",
    shadowColor: "rgba(0,0,0,0.82)",
  },
  fonts: {
    display: '"Space Grotesk", "Inter", sans-serif',
    body: '"Inter", system-ui, sans-serif',
    mono: '"IBM Plex Mono", monospace',
  },
  lighting: {
    spotlightColor: "rgba(255,236,204,0.22)",
    spotlightIntensity: 0.92,
    vignette: 0.90,
    grainOpacity: 0.16,
    flicker: 0.025,
    gradeFilter: "grayscale(0.75) contrast(1.18) brightness(0.95)",
    showStageGrid: true,
    gridOpacity: 0.16,
    ambientGlowRgb: "255,215,170",
  },
  motion: {
    printSpring: { damping: 16, stiffness: 155, mass: 0.85 },
    snappySpring: { damping: 18, stiffness: 280, mass: 0.55 },
    cameraRollDeg: 1.2,
    gateWeavePx: 0.8,
  },
  shape: {
    printBorderRatio: 0.036,
    cornerRadius: 4,
    pinRadius: 8,
  },
};
