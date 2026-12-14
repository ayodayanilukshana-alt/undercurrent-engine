// UNDERCURRENT V6 — Multi-Engine Fast-Cut 2D/3D Documentary Studio Types

export type EngineId =
  | "CINE_CUT"       // MagnatesMedia full-bleed fast-cut business/power drama (NO desk)
  | "STAGE_3D"       // Kreelux/Fern true CSS-3D perspective dark room + Z-depth flythrough
  | "VOX_PAPER"      // Vox / Johnny Harris bright/tactical editorial paper, split wipes & live data
  | "DOSSIER_DESK"   // ProvenTube tactile archival desk upgraded with fast micro-cuts
  | "VECTOR_STORY";  // 2D layered illustrated/architectural parallax motion + Sinhala/museum elegance

export type TransitionId =
  | "whip_left"
  | "whip_up"
  | "zoom_punch"
  | "flash_burn"
  | "split_wipe"
  | "hard_cut";

export type ShotType =
  | "impact_hook"        // Full-bleed photo/3D backdrop + giant kinetic slam words
  | "zdepth_cutout"      // Giant bold typography LAYERED BEHIND focal photo/monolith
  | "stat_slam"          // Giant rolling counter + glowing progress/impact badge
  | "split_compare"      // Dynamic 50/50 split screen (Photo vs Stat / Before vs After)
  | "doc_highlighter"    // Archival/editorial excerpt with TRUE inline word-by-word highlighter
  | "bar_chart_live"     // Animated multi-bar data chart drawing in real time
  | "line_chart_surge"   // Animated stock/growth/timeline curve with glowing marker
  | "node_web_3d"        // Circular hub-and-spoke network graph in 2D/3D space
  | "geo_map_flight"     // Real projected GeoJSON map + glowing countries + route + moving vehicle
  | "blueprint_draw"     // Animated SVG line-draw schematic (tower/vault/circuit/gears/canal)
  | "newspaper_flash"    // Kinetic vintage/modern headline front-page drop + red circle
  | "quote_spotlight"    // Dramatic spotlight quote card with bold accent bar
  | "timeline_rail"      // Horizontal/vertical kinetic timeline zooming across dates
  | "photo_montage"      // Rapid multi-frame archival/editorial evidence showcase
  | "verdict_stamp";     // High-impact closing frame with verdict stamp + camera shake

export interface ChannelDNA {
  slug: string;
  name: string;
  language: string;
  engine: EngineId;
  palette: {
    bg: string;
    bg2: string;
    surface: string;
    paper: string;
    ink: string;
    text: string;
    muted: string;
    accent: string;
    accentRgb: string;
    accent2: string;
  };
  typography: {
    display: "oswald" | "baskerville" | "courier" | "sinhala";
    body: "baskerville" | "courier" | "sinhala";
    upper: boolean;
  };
  surface: {
    mode: "dark" | "light";
    grid: boolean;
    gridSize: number;
    gridOpacity: number;
    spotlight: boolean;
    grainOpacity: number;
    vignette: number;
    tapeAccent: boolean;
  };
  camera: {
    tilt3D: number;
    pushPct: number;
    shakeOnImpact: boolean;
  };
  audioBed: string;
}

export interface ShotPhoto {
  src: string;
  aspect: number;
  caption?: string;
}

export interface V6Shot {
  id: string;
  type: ShotType;
  start_s: number;
  end_s: number;
  transition: TransitionId;
  camera_move: "push_in" | "pull_out" | "pan_left" | "pan_right" | "orbit_3d" | "punch_zoom";
  photo?: ShotPhoto;
  photo2?: ShotPhoto;
  data: Record<string, any>;
}

export interface MapData {
  w: number;
  h: number;
  era_year?: number;
  proj: { lon0: number; latTop: number; c: number; k: number };
  shapes: Record<string, string>;
}

export interface V6Plan {
  fps: number;
  durationInFrames: number;
  durationSeconds: number;
  topic: string;
  channel: ChannelDNA;
  audioFile: string;
  shots: V6Shot[];
}
