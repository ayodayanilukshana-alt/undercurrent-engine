export type LookName =
  | "vintage_dossier"
  | "noir_3d_archive"
  | "tactical_atlas"
  | "editorial_cinema";

export interface LookFile {
  name: LookName;
  label: string;
  colors: {
    stage: string;
    stageHighlight: string;
    paper: string;
    paperEdge: string;
    ink: string;
    inkSoft: string;
    tape: string;
    tapeText: string;
    accent: string;
    accentSecondary: string;
    title: string;
    grid: string;
    shadowColor: string;
  };
  fonts: {
    display: string;
    body: string;
    mono: string;
  };
  lighting: {
    spotlightColor: string;
    spotlightIntensity: number;
    vignette: number;
    grainOpacity: number;
    flicker: number;
    gradeFilter: string;
    showStageGrid: boolean;
    gridOpacity: number;
    ambientGlowRgb: string;
  };
  motion: {
    printSpring: { damping: number; stiffness: number; mass: number };
    snappySpring: { damping: number; stiffness: number; mass: number };
    cameraRollDeg: number;
    gateWeavePx: number;
  };
  shape: {
    printBorderRatio: number;
    cornerRadius: number;
    pinRadius: number;
  };
}
