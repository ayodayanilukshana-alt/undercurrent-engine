// UNDERCURRENT V5 — 6 Completely Distinct Channel Visual Worlds
// Mapped across our 15-channel media network + MagnatesMedia / ProvenTube / Kreelux / Vox references.

export type WorldId =
  | "magnates_crimson"
  | "wealth_emerald"
  | "vintage_dossier"
  | "noir_3d_archive"
  | "tactical_atlas"
  | "editorial_cinema";

export interface WorldStyle {
  id: WorldId;
  label: string;
  channels: string[];
  color: {
    bg: string;
    bgDarkRgb: [number, number, number];
    bgLightRgb: [number, number, number];
    paper: string;
    paperEdge: string;
    cardBg: string;
    ink: string;
    inkSoft: string;
    tape: string;
    tapeText: string;
    accent: string;
    accentRgb: string;
    accent2: string;
    title: string;
    muted: string;
  };
  font: {
    mono: string;
    serif: string;
    display: string;
    sinhala: string;
  };
  surface: {
    grid: boolean;
    gridSize: number;
    gridColor: string;
    spotlight: boolean;
    spotlightColor: string;
    spotlightOpacity: number;
    diagonalBeam: boolean;
    vignette: number;
    grainOpacity: number;
    warmFlicker: boolean;
    dust: boolean;
    hardware: "pin" | "tape_green" | "tape_red" | "frame_clean";
  };
  motion: {
    spring: { damping: number; stiffness: number; mass: number };
    cameraTilt3D: number;
    headlineStyle: "condensed_impact" | "editorial_serif" | "typewriter_bar";
  };
  map: {
    landDefault: string;
    stroke: string;
    plateFilter: string;
    aggressor: string;
    defender: string;
    ally: string;
    neutral: string;
  };
  audioBed: "magnates_pulse" | "wealth_beat" | "projector" | "noir_drone" | "tactical_pulse" | "editorial_warm";
}

export const WORLDS: Record<WorldId, WorldStyle> = {
  magnates_crimson: {
    id: "magnates_crimson",
    label: "Magnates Crimson Business Drama",
    channels: ["the-price-then", "second-draft"],
    color: {
      bg: "#1a0507",
      bgDarkRgb: [18, 4, 6],
      bgLightRgb: [118, 14, 18],
      paper: "#f0e7d8",
      paperEdge: "#f7f1e6",
      cardBg: "#12090b",
      ink: "#161112",
      inkSoft: "rgba(32,20,22,0.78)",
      tape: "#0c0708",
      tapeText: "#ffffff",
      accent: "#e32626",
      accentRgb: "227,38,38",
      accent2: "#22d462",
      title: "#ffffff",
      muted: "rgba(255,240,240,0.74)",
    },
    font: {
      mono: "'V5Courier', 'Courier New', monospace",
      serif: "'V5Serif', Georgia, serif",
      display: "'V5Display', 'Oswald', Impact, sans-serif",
      sinhala: "'V5Sinhala', 'V5Display', sans-serif",
    },
    surface: {
      grid: true,
      gridSize: 84,
      gridColor: "rgba(255,255,255,0.12)",
      spotlight: true,
      spotlightColor: "255,70,70",
      spotlightOpacity: 0.16,
      diagonalBeam: true,
      vignette: 0.88,
      grainOpacity: 0.20,
      warmFlicker: false,
      dust: true,
      hardware: "tape_red",
    },
    motion: {
      spring: { damping: 13, stiffness: 210, mass: 0.72 },
      cameraTilt3D: 3.4,
      headlineStyle: "condensed_impact",
    },
    map: {
      landDefault: "rgba(220,198,170,0.58)",
      stroke: "rgba(35,12,12,0.85)",
      plateFilter: "brightness(0.48) saturate(0.75) contrast(1.12)",
      aggressor: "227,38,38",
      defender: "34,212,98",
      ally: "242,188,66",
      neutral: "196,160,90",
    },
    audioBed: "magnates_pulse",
  },

  wealth_emerald: {
    id: "wealth_emerald",
    label: "Dark Money Emerald Graph",
    channels: ["forecast-autopsy", "small-math"],
    color: {
      bg: "#05140d",
      bgDarkRgb: [5, 18, 12],
      bgLightRgb: [16, 62, 38],
      paper: "#dce3dd",
      paperEdge: "#e9efe9",
      cardBg: "#0a1610",
      ink: "#0c140f",
      inkSoft: "rgba(18,34,24,0.78)",
      tape: "#07100b",
      tapeText: "#f3fff7",
      accent: "#19c964",
      accentRgb: "25,201,100",
      accent2: "#f5c542",
      title: "#f4fff7",
      muted: "rgba(218,244,228,0.72)",
    },
    font: {
      mono: "'V5Courier', 'Courier New', monospace",
      serif: "'V5Serif', Georgia, serif",
      display: "'V5Display', 'Oswald', Impact, sans-serif",
      sinhala: "'V5Sinhala', 'V5Display', sans-serif",
    },
    surface: {
      grid: true,
      gridSize: 64,
      gridColor: "rgba(25,201,100,0.09)",
      spotlight: true,
      spotlightColor: "25,201,100",
      spotlightOpacity: 0.14,
      diagonalBeam: true,
      vignette: 0.90,
      grainOpacity: 0.18,
      warmFlicker: false,
      dust: false,
      hardware: "tape_green",
    },
    motion: {
      spring: { damping: 14, stiffness: 225, mass: 0.68 },
      cameraTilt3D: 3.2,
      headlineStyle: "condensed_impact",
    },
    map: {
      landDefault: "rgba(140,185,155,0.44)",
      stroke: "rgba(10,32,20,0.92)",
      plateFilter: "brightness(0.40) saturate(0.55) hue-rotate(95deg)",
      aggressor: "25,201,100",
      defender: "245,197,66",
      ally: "80,190,235",
      neutral: "160,185,165",
    },
    audioBed: "wealth_beat",
  },

  vintage_dossier: {
    id: "vintage_dossier",
    label: "Vintage Archival Dossier",
    channels: ["the-quiet-standard", "warnings-filed"],
    color: {
      bg: "#15120f",
      bgDarkRgb: [14, 11, 9],
      bgLightRgb: [52, 42, 33],
      paper: "#e6dcc6",
      paperEdge: "#f1e9d6",
      cardBg: "#1b1612",
      ink: "#1d1914",
      inkSoft: "rgba(40,31,22,0.78)",
      tape: "#0e0c0a",
      tapeText: "#efe6d2",
      accent: "#b8262b",
      accentRgb: "184,38,43",
      accent2: "#d99b38",
      title: "#efe6d2",
      muted: "rgba(239,230,210,0.68)",
    },
    font: {
      mono: "'V5Courier', 'Courier New', monospace",
      serif: "'V5Serif', Georgia, serif",
      display: "'V5Display', 'Oswald', Impact, sans-serif",
      sinhala: "'V5Sinhala', 'V5Serif', sans-serif",
    },
    surface: {
      grid: false,
      gridSize: 100,
      gridColor: "rgba(255,255,255,0.03)",
      spotlight: true,
      spotlightColor: "255,232,190",
      spotlightOpacity: 0.15,
      diagonalBeam: false,
      vignette: 0.86,
      grainOpacity: 0.22,
      warmFlicker: true,
      dust: true,
      hardware: "pin",
    },
    motion: {
      spring: { damping: 15, stiffness: 145, mass: 0.9 },
      cameraTilt3D: 1.5,
      headlineStyle: "typewriter_bar",
    },
    map: {
      landDefault: "rgba(214,196,150,0.55)",
      stroke: "rgba(45,34,22,0.82)",
      plateFilter: "brightness(0.56) saturate(0.82)",
      aggressor: "168,44,40",
      defender: "58,108,168",
      ally: "64,138,84",
      neutral: "196,160,70",
    },
    audioBed: "projector",
  },

  noir_3d_archive: {
    id: "noir_3d_archive",
    label: "Noir 3D Spotlight Forensic",
    channels: ["cold-case-ledger", "signal-lost"],
    color: {
      bg: "#090a0e",
      bgDarkRgb: [8, 9, 13],
      bgLightRgb: [28, 32, 42],
      paper: "#dcd7cc",
      paperEdge: "#e8e3d8",
      cardBg: "#0d0f15",
      ink: "#131418",
      inkSoft: "rgba(28,30,38,0.78)",
      tape: "#07080b",
      tapeText: "#f3efe6",
      accent: "#d92b32",
      accentRgb: "217,43,50",
      accent2: "#e8b44c",
      title: "#f4f1ea",
      muted: "rgba(232,230,224,0.65)",
    },
    font: {
      mono: "'V5Courier', 'Courier New', monospace",
      serif: "'V5Serif', Georgia, serif",
      display: "'V5Display', 'Oswald', Impact, sans-serif",
      sinhala: "'V5Sinhala', 'V5Serif', sans-serif",
    },
    surface: {
      grid: true,
      gridSize: 120,
      gridColor: "rgba(255,255,255,0.048)",
      spotlight: true,
      spotlightColor: "255,222,175",
      spotlightOpacity: 0.25,
      diagonalBeam: true,
      vignette: 0.93,
      grainOpacity: 0.23,
      warmFlicker: true,
      dust: true,
      hardware: "pin",
    },
    motion: {
      spring: { damping: 16, stiffness: 165, mass: 0.85 },
      cameraTilt3D: 4.2,
      headlineStyle: "editorial_serif",
    },
    map: {
      landDefault: "rgba(182,178,168,0.44)",
      stroke: "rgba(22,22,26,0.90)",
      plateFilter: "brightness(0.42) saturate(0.25) contrast(1.14)",
      aggressor: "217,43,50",
      defender: "82,132,196",
      ally: "72,158,108",
      neutral: "204,168,84",
    },
    audioBed: "noir_drone",
  },

  tactical_atlas: {
    id: "tactical_atlas",
    label: "Tactical Geopolitics Atlas",
    channels: ["chokepoint-atlas", "how-a-city-drinks", "the-maintenance-files"],
    color: {
      bg: "#09131a",
      bgDarkRgb: [8, 18, 25],
      bgLightRgb: [22, 46, 62],
      paper: "#dce6ec",
      paperEdge: "#eaf1f5",
      cardBg: "#0d1b24",
      ink: "#0c1820",
      inkSoft: "rgba(14,28,38,0.78)",
      tape: "#071016",
      tapeText: "#eaf6fc",
      accent: "#ff5a36",
      accentRgb: "255,90,54",
      accent2: "#2ec4f1",
      title: "#f0f8fc",
      muted: "rgba(205,230,242,0.72)",
    },
    font: {
      mono: "'V5Courier', 'Courier New', monospace",
      serif: "'V5Serif', Georgia, serif",
      display: "'V5Display', 'Oswald', Impact, sans-serif",
      sinhala: "'V5Sinhala', 'V5Display', sans-serif",
    },
    surface: {
      grid: true,
      gridSize: 96,
      gridColor: "rgba(46,196,241,0.08)",
      spotlight: true,
      spotlightColor: "46,196,241",
      spotlightOpacity: 0.16,
      diagonalBeam: false,
      vignette: 0.84,
      grainOpacity: 0.12,
      warmFlicker: false,
      dust: false,
      hardware: "frame_clean",
    },
    motion: {
      spring: { damping: 18, stiffness: 195, mass: 0.78 },
      cameraTilt3D: 2.8,
      headlineStyle: "condensed_impact",
    },
    map: {
      landDefault: "rgba(115,158,180,0.44)",
      stroke: "rgba(14,34,46,0.92)",
      plateFilter: "brightness(0.44) saturate(0.62) hue-rotate(175deg)",
      aggressor: "255,90,54",
      defender: "46,196,241",
      ally: "52,211,148",
      neutral: "240,185,72",
    },
    audioBed: "tactical_pulse",
  },

  editorial_cinema: {
    id: "editorial_cinema",
    label: "Editorial Museum & Sinhala Cinema",
    channels: ["built-for-centuries", "evolved-engineering", "nopenena-lowa"],
    color: {
      bg: "#181512",
      bgDarkRgb: [22, 18, 14],
      bgLightRgb: [62, 50, 38],
      paper: "#f2eadb",
      paperEdge: "#faf4e8",
      cardBg: "#201b16",
      ink: "#1c1814",
      inkSoft: "rgba(40,34,26,0.78)",
      tape: "#14110e",
      tapeText: "#f9f3e6",
      accent: "#d4a038",
      accentRgb: "212,160,56",
      accent2: "#c74838",
      title: "#fbf5e8",
      muted: "rgba(247,238,220,0.72)",
    },
    font: {
      mono: "'V5Courier', 'Courier New', monospace",
      serif: "'V5Serif', Georgia, serif",
      display: "'V5Display', 'Oswald', Georgia, serif",
      sinhala: "'V5Sinhala', 'V5Serif', sans-serif",
    },
    surface: {
      grid: false,
      gridSize: 100,
      gridColor: "rgba(255,255,255,0.03)",
      spotlight: true,
      spotlightColor: "255,232,184",
      spotlightOpacity: 0.20,
      diagonalBeam: true,
      vignette: 0.80,
      grainOpacity: 0.16,
      warmFlicker: true,
      dust: true,
      hardware: "frame_clean",
    },
    motion: {
      spring: { damping: 16, stiffness: 145, mass: 0.92 },
      cameraTilt3D: 2.0,
      headlineStyle: "editorial_serif",
    },
    map: {
      landDefault: "rgba(226,210,176,0.58)",
      stroke: "rgba(48,38,26,0.80)",
      plateFilter: "brightness(0.60) saturate(0.76)",
      aggressor: "199,72,56",
      defender: "62,118,168",
      ally: "72,148,96",
      neutral: "212,160,56",
    },
    audioBed: "editorial_warm",
  },
};

export function getWorld(id?: string): WorldStyle {
  if (id && id in WORLDS) return WORLDS[id as WorldId];
  return WORLDS.vintage_dossier;
}
