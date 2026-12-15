// UNDERCURRENT V10 — True DeepSeek AI-Coded Whiteboard & Motion Documentary Engine

export type CharacterPoseId =
  | "idea"
  | "shocked"
  | "confused"
  | "smug"
  | "celebrate"
  | "stressed"
  | "none";

export type WhiteboardPropId =
  | "lightbulb"
  | "gears"
  | "chart_up_laptop"
  | "chart_crash"
  | "cobra_coins"
  | "keyboard_jam"
  | "mountain_peak"
  | "brain_sparks"
  | "iceberg"
  | "scales"
  | "magnifying_eye"
  | "clock_trap"
  | "rocket"
  | "dominoes"
  | "lock_chain"
  | "crowd_spotlight";

export type ThumbStyleId =
  | "wb_pinned_photo_doodle"
  | "wb_photo_to_sketch_split"
  | "wb_graph_breakout"
  | "wb_myth_vs_reality"
  | "wb_cork_mindmap_board"
  | "wb_3panel_comic";

export type SurfaceStyleId =
  | "warm_paper"
  | "crisp_whiteboard"
  | "dot_grid"
  | "graph_blue"
  | "dark_chalkboard"
  | "cork_editorial"
  | "blueprint";

export interface VerifiedAsset {
  id: string;
  colorSrc: string;
  sketchSrc: string;
  aspect: number;
  caption: string;
}

export interface SentenceTiming {
  text: string;
  start_s: number; // relative to scene start (0.0 .. sceneDuration)
  end_s: number;
}

export interface SceneMeta {
  id: string;               // e.g. "Scene_00"
  chapter_title: string;
  headline: string;
  visual_concept: string;
  surface: SurfaceStyleId;
  start_s: number;          // global start seconds
  end_s: number;            // global end seconds
  duration_s: number;
  startFrame: number;
  durationInFrames: number;
  transition: "slide_left" | "slide_up" | "zoom_punch" | "ink_wipe" | "crossfade";
  sentences: SentenceTiming[];
  assets: VerifiedAsset[];
}

export interface V10Palette {
  id: string;
  name: string;
  boardBg: string;
  ink: string;
  inkSoft: string;
  accent: string;
  accent2: string;
  gold: string;
  highlighter: string;
  darkBg: string;
}

export interface V10ThumbnailSpec {
  style: ThumbStyleId;
  badge: string;
  line1: string;
  line2: string;
  shock_number: string;
  word_yellow?: string;
  word_black?: string;
  word_red?: string;
  left_tag: string;
  right_tag: string;
  sticky_notes?: string[];
  curve_shape?: "peak_drop" | "hockey_stick" | "crash" | "wave";
  character_pose?: CharacterPoseId;
  prop_primary?: WhiteboardPropId;
  prop_secondary?: WhiteboardPropId;
  hero_asset?: VerifiedAsset;
  hero_asset2?: VerifiedAsset;
}

export interface V10Manifest {
  fps: number;
  durationInFrames: number;
  durationSeconds: number;
  episode_id: string;
  topic: string;
  angle: string;
  visual_world: string;
  language: string;
  palette: V10Palette;
  audioFile: string;
  scenes: SceneMeta[];
  thumbnail: V10ThumbnailSpec;
}

export interface SceneProps {
  meta: SceneMeta;
  palette: V10Palette;
  language: string;
}
