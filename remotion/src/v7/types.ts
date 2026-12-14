// UNDERCURRENT V7 — 12 Radically Distinct Visual Styles Studio

export type StyleId =
  | "whiteboard_sketch"
  | "kinetic_motion"
  | "vector_character"
  | "cinema_doc_broll"
  | "isometric_3d"
  | "dark_mood_edit"
  | "comic_manga"
  | "map_timeline"
  | "ui_walkthrough"
  | "tactile_stopmotion"
  | "retention_memecut"
  | "cozy_lofi";

export type BeatRole =
  | "hook"
  | "story_visual"
  | "concept_diagram"
  | "stat_shock"
  | "comparison"
  | "quote_doc"
  | "map_journey"
  | "timeline"
  | "verdict";

export type TransitionId =
  | "whip_left"
  | "whip_up"
  | "zoom_punch"
  | "flash_burn"
  | "wipe_right"
  | "hard_cut";

export interface StyleTheme {
  id: StyleId;
  label: string;
  bg: string;
  bg2: string;
  surface: string;
  text: string;
  muted: string;
  accent: string;
  accentRgb: string;
  accent2: string;
  ink: string;
  audioBed: string;
}

export interface BeatPhoto {
  src: string;
  aspect: number;
  caption?: string;
}

export interface V7Beat {
  id: string;
  role: BeatRole;
  start_s: number;
  end_s: number;
  transition: TransitionId;
  headline: string;
  subtext: string;
  caption: string;
  badge?: string;
  metric_from?: number;
  metric_to?: number;
  metric_prefix?: string;
  metric_suffix?: string;
  metric_unit?: string;
  items?: { label: string; value: number; display?: string; highlight?: boolean }[];
  highlight_phrase?: string;
  character_mood?: "curious" | "shocked" | "explaining" | "confident";
  map_origin?: { name: string; lon: number; lat: number };
  map_dest?: { name: string; lon: number; lat: number };
  focus_keys?: string[];
  photo?: BeatPhoto;
  photo2?: BeatPhoto;
}

export interface MapData {
  w: number;
  h: number;
  era_year?: number;
  proj: { lon0: number; latTop: number; c: number; k: number };
  shapes: Record<string, string>;
}

export interface V7Plan {
  fps: number;
  durationInFrames: number;
  durationSeconds: number;
  topic: string;
  channel_slug: string;
  channel_name: string;
  language: string;
  style: StyleTheme;
  audioFile: string;
  beats: V7Beat[];
}
