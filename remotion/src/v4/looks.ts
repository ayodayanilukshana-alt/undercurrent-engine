// UNDERCURRENT V4 — Multi-Channel Look Files (VintageDossier + Kreelux Single-Look System)
// Changing a channel's look changes surface physics, lighting rig, 3D camera feel,
// typography, accent discipline, and print toning — not just a hex swap.

export type LookId =
  | "vintage_dossier"
  | "noir_3d_archive"
  | "tactical_atlas"
  | "editorial_cinema";

export interface LookSpec {
  id: LookId;
  name: string;
  color: {
    desk: string;
    deskDarkRgb: [number, number, number];
    deskLightRgb: [number, number, number];
    paper: string;
    paperEdge: string;
    ink: string;
    inkSoft: string;
    tape: string;
    tapeText: string;
    accent: string;
    accentGlow: string;
    title: string;
    muted: string;
  };
  font: {
    mono: string;
    serif: string;
    display: string;
  };
  lighting: {
    spotlight: boolean;
    spotlightColor: string;
    spotlightOpacity: number;
    floorGrid: boolean;
    gridColor: string;
    vignette: number;
    grainOpacity: number;
    warmFlicker: boolean;
    dust: boolean;
  };
  shape: {
    printBorder: number;
    shadow: string;
    pin: number;
    paperMultiply: number;
  };
  motion: {
    printIn: { damping: number; stiffness: number; mass: number };
    snappy: { damping: number; stiffness: number; mass: number };
    cameraTilt3D: number;
  };
  map: {
    landDefault: string;
    landFocus: string;
    stroke: string;
    plateFilter: string;
    aggressor: string;
    defender: string;
    ally: string;
    neutral: string;
  };
}

export const LOOKS: Record<LookId, LookSpec> = {
  vintage_dossier: {
    id: "vintage_dossier",
    name: "Vintage Archival Dossier",
    color: {
      desk: "#15120f",
      deskDarkRgb: [14, 11, 9],
      deskLightRgb: [52, 42, 33],
      paper: "#e6dcc6",
      paperEdge: "#f1e9d6",
      ink: "#1d1914",
      inkSoft: "rgba(40,31,22,0.78)",
      tape: "#0e0c0a",
      tapeText: "#efe6d2",
      accent: "#b8262b",
      accentGlow: "184,38,43",
      title: "#efe6d2",
      muted: "rgba(239,230,210,0.68)",
    },
    font: {
      mono: "'V4Courier', 'Courier Prime', 'Courier New', monospace",
      serif: "'V4Serif', 'Libre Baskerville', Georgia, serif",
      display: "'V4Display', 'Oswald', Impact, sans-serif",
    },
    lighting: {
      spotlight: true,
      spotlightColor: "255,232,190",
      spotlightOpacity: 0.14,
      floorGrid: false,
      gridColor: "rgba(255,255,255,0.03)",
      vignette: 0.86,
      grainOpacity: 0.22,
      warmFlicker: true,
      dust: true,
    },
    shape: {
      printBorder: 0.045,
      shadow: "0 22px 48px rgba(0,0,0,0.62), 0 4px 10px rgba(0,0,0,0.52)",
      pin: 9,
      paperMultiply: 0.55,
    },
    motion: {
      printIn: { damping: 15, stiffness: 140, mass: 0.9 },
      snappy: { damping: 20, stiffness: 260, mass: 0.6 },
      cameraTilt3D: 1.4,
    },
    map: {
      landDefault: "rgba(214,196,150,0.54)",
      landFocus: "rgba(226,210,168,0.78)",
      stroke: "rgba(45,34,22,0.82)",
      plateFilter: "brightness(0.58) saturate(0.82)",
      aggressor: "168,44,40",
      defender: "58,108,168",
      ally: "64,138,84",
      neutral: "196,160,70",
    },
  },
  noir_3d_archive: {
    id: "noir_3d_archive",
    name: "Noir 3D Spotlight Archive",
    color: {
      desk: "#0b0c10",
      deskDarkRgb: [9, 10, 14],
      deskLightRgb: [28, 31, 40],
      paper: "#ddd7ca",
      paperEdge: "#e9e3d5",
      ink: "#141418",
      inkSoft: "rgba(28,28,34,0.78)",
      tape: "#090a0d",
      tapeText: "#f3efe6",
      accent: "#d12b2f",
      accentGlow: "209,43,47",
      title: "#f3efe6",
      muted: "rgba(243,239,230,0.62)",
    },
    font: {
      mono: "'V4Courier', 'Courier Prime', 'Courier New', monospace",
      serif: "'V4Serif', 'Libre Baskerville', Georgia, serif",
      display: "'V4Display', 'Oswald', 'Arial Narrow', sans-serif",
    },
    lighting: {
      spotlight: true,
      spotlightColor: "255,224,178",
      spotlightOpacity: 0.24,
      floorGrid: true,
      gridColor: "rgba(255,255,255,0.05)",
      vignette: 0.92,
      grainOpacity: 0.22,
      warmFlicker: true,
      dust: true,
    },
    shape: {
      printBorder: 0.042,
      shadow: "0 30px 70px rgba(0,0,0,0.82), 0 6px 16px rgba(0,0,0,0.68)",
      pin: 9,
      paperMultiply: 0.45,
    },
    motion: {
      printIn: { damping: 16, stiffness: 155, mass: 0.85 },
      snappy: { damping: 18, stiffness: 280, mass: 0.55 },
      cameraTilt3D: 3.8,
    },
    map: {
      landDefault: "rgba(182,178,168,0.42)",
      landFocus: "rgba(218,212,196,0.68)",
      stroke: "rgba(22,22,26,0.88)",
      plateFilter: "brightness(0.44) saturate(0.28) contrast(1.12)",
      aggressor: "209,43,47",
      defender: "82,132,196",
      ally: "72,158,108",
      neutral: "204,168,84",
    },
  },
  tactical_atlas: {
    id: "tactical_atlas",
    name: "Tactical Geopolitics Atlas",
    color: {
      desk: "#0b141a",
      deskDarkRgb: [9, 18, 24],
      deskLightRgb: [22, 40, 52],
      paper: "#d9e3e8",
      paperEdge: "#e6eef2",
      ink: "#0e1a22",
      inkSoft: "rgba(14,26,34,0.75)",
      tape: "#091117",
      tapeText: "#e6f2f8",
      accent: "#e55039",
      accentGlow: "229,80,57",
      title: "#eef6fa",
      muted: "rgba(214,232,242,0.68)",
    },
    font: {
      mono: "'V4Courier', 'Courier Prime', 'Courier New', monospace",
      serif: "'V4Serif', 'Libre Baskerville', Georgia, serif",
      display: "'V4Display', 'Oswald', Impact, sans-serif",
    },
    lighting: {
      spotlight: true,
      spotlightColor: "120,210,245",
      spotlightOpacity: 0.16,
      floorGrid: true,
      gridColor: "rgba(120,210,245,0.07)",
      vignette: 0.84,
      grainOpacity: 0.14,
      warmFlicker: false,
      dust: false,
    },
    shape: {
      printBorder: 0.036,
      shadow: "0 24px 56px rgba(0,0,0,0.72), 0 4px 12px rgba(0,0,0,0.55)",
      pin: 8,
      paperMultiply: 0.25,
    },
    motion: {
      printIn: { damping: 18, stiffness: 180, mass: 0.8 },
      snappy: { damping: 22, stiffness: 300, mass: 0.5 },
      cameraTilt3D: 2.6,
    },
    map: {
      landDefault: "rgba(110,148,168,0.42)",
      landFocus: "rgba(155,200,220,0.68)",
      stroke: "rgba(18,38,50,0.92)",
      plateFilter: "brightness(0.45) saturate(0.6) hue-rotate(175deg)",
      aggressor: "229,80,57",
      defender: "56,173,220",
      ally: "52,199,138",
      neutral: "240,185,72",
    },
  },
  editorial_cinema: {
    id: "editorial_cinema",
    name: "Editorial Museum Cinema",
    color: {
      desk: "#191714",
      deskDarkRgb: [22, 19, 16],
      deskLightRgb: [56, 48, 38],
      paper: "#f0e8d8",
      paperEdge: "#f8f2e6",
      ink: "#1c1814",
      inkSoft: "rgba(38,32,26,0.78)",
      tape: "#14110e",
      tapeText: "#f6efe0",
      accent: "#c89b3c",
      accentGlow: "200,155,60",
      title: "#f7f0e2",
      muted: "rgba(247,240,226,0.70)",
    },
    font: {
      mono: "'V4Courier', 'Courier Prime', 'Courier New', monospace",
      serif: "'V4Serif', 'Libre Baskerville', Georgia, serif",
      display: "'V4Display', 'Oswald', Georgia, serif",
    },
    lighting: {
      spotlight: true,
      spotlightColor: "255,236,196",
      spotlightOpacity: 0.18,
      floorGrid: false,
      gridColor: "rgba(255,255,255,0.03)",
      vignette: 0.80,
      grainOpacity: 0.18,
      warmFlicker: true,
      dust: true,
    },
    shape: {
      printBorder: 0.048,
      shadow: "0 24px 54px rgba(0,0,0,0.64), 0 4px 10px rgba(0,0,0,0.48)",
      pin: 8,
      paperMultiply: 0.42,
    },
    motion: {
      printIn: { damping: 16, stiffness: 135, mass: 0.95 },
      snappy: { damping: 20, stiffness: 240, mass: 0.65 },
      cameraTilt3D: 1.8,
    },
    map: {
      landDefault: "rgba(222,208,176,0.56)",
      landFocus: "rgba(240,226,192,0.82)",
      stroke: "rgba(48,38,26,0.80)",
      plateFilter: "brightness(0.62) saturate(0.75)",
      aggressor: "186,58,48",
      defender: "62,114,162",
      ally: "72,142,92",
      neutral: "200,155,60",
    },
  },
};

export function getLook(id?: string): LookSpec {
  if (id && id in LOOKS) return LOOKS[id as LookId];
  return LOOKS.vintage_dossier;
}
