// UNDERCURRENT V9 — True AI-Directed Fast-Cut Whiteboard & Motion Graphics Studio

export type SceneLayoutId =
  | "custom_doodle_stage"     // AI-authored custom multi-path SVG illustration + dynamic labels
  | "sketch_to_color_hero"    // Real photo converted to ink sketch, drawn on board, then revealed in vivid color
  | "kinetic_stat_burst"      // Fast-cut motion graphics giant rolling counter + animated bar/gauge + marker circle
  | "split_contrast_board"    // Fast split-screen comparison (Myth vs Reality / Before vs After) with custom sketches
  | "comic_action_panels"     // 3 rapid comic-strip panels snapping in left -> center -> right
  | "flow_chain_arrows"       // 3-step cause -> mechanism -> breakthrough linked by curved marker arrows
  | "radial_mind_explosion"   // Central circled idea exploding outward into 4 illustrated nodes
  | "iceberg_depth_reveal"    // Surface vs. Deep Underwater/Hidden Reality cross-section diagram
  | "bold_motion_statement"   // High-impact kinetic typography + highlighter marker sweeps + animated icon
  | "mural_zoom_finale";      // Classic RSA Animate pullback revealing the whole hand-drawn canvas

export type ThumbStyleId =
  | "wb_pinned_photo_doodle"    // Real taped photo on whiteboard + red Sharpie circles/arrows + sticky note + bold marker title
  | "wb_photo_to_sketch_split"  // Dramatic diagonal split: vivid real photo <-> hand-drawn ink sketch + bold circled stat
  | "wb_graph_breakout"         // Giant hand-drawn curve/bar graph on whiteboard + pinned photo + red circle on turning point
  | "wb_myth_vs_reality"        // Jagged hand-drawn divider: dark/muted Illusion vs bright yellow-highlighted Reality + photo/prop
  | "wb_cork_mindmap_board"     // Central circled photo/stat exploding with curved arrows to 3 sticky notes & doodles
  | "wb_3panel_comic";          // 3-panel comic strip (mixes real photo + crisp doodle + character — NEVER cloned twice!)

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

export interface ThumbPanelSpec {
  mode: "character_prop" | "diagram_center";
  character: CharacterPoseId;
  prop: WhiteboardPropId;
  svg_elements?: string;
}

export interface AIDrawPath {
  d: string;                  // Valid SVG path string inside 0..400 x 0..400 local coordinate space!
  color?: "ink" | "accent" | "accent2" | "gold";
  width?: number;
  fill?: string;
}

export interface BeatPhotoAsset {
  sketchSrc: string;
  colorSrc: string;
  aspect: number;
  caption?: string;
}

export interface V9Beat {
  id: string;
  layout: SceneLayoutId;
  x: number;
  y: number;
  start_s: number;
  end_s: number;
  kicker?: string;
  headline: string;
  subtext?: string;
  highlight_words?: string[];
  custom_paths?: AIDrawPath[];
  fallback_icon?: string;
  fallback_icon2?: string;
  fallback_icon3?: string;
  stat_from?: number;
  stat_to?: number;
  stat_prefix?: string;
  stat_suffix?: string;
  stat_unit?: string;
  bars?: { label: string; value: number; display?: string; highlight?: boolean }[];
  panels?: { title: string; sub?: string; icon?: string }[];
  left_box?: { title: string; points: string[]; icon?: string };
  right_box?: { title: string; points: string[]; icon?: string };
  spokes?: { label: string; icon?: string }[];
  asset?: BeatPhotoAsset;
  reveal_color?: boolean;
}

export interface CamKey {
  t: number;
  x: number;
  y: number;
  z: number;
  r?: number;
}

export interface V9Palette {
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

export interface V9ThumbnailSpec {
  style: ThumbStyleId;
  word_yellow?: string;
  word_black?: string;
  word_red?: string;
  panels?: ThumbPanelSpec[];
  sticky_notes?: string[];
  curve_shape?: "peak_drop" | "hockey_stick" | "crash" | "wave";
  character_pose?: CharacterPoseId;
  prop_primary?: WhiteboardPropId;
  prop_secondary?: WhiteboardPropId;
  badge: string;
  line1: string;
  line2: string;
  shock_number: string;
  left_tag: string;
  right_tag: string;
  hero_icon: string;
  custom_paths?: AIDrawPath[];
  hero_svg_elements?: string;
  hero_art_src?: string;
  hero_asset?: BeatPhotoAsset;
  hero_asset2?: BeatPhotoAsset;
}

export interface V9Plan {
  fps: number;
  durationInFrames: number;
  durationSeconds: number;
  episode_id: string;
  topic: string;
  angle: string;
  language: string;
  palette: V9Palette;
  audioFile: string;
  boardSize: { width: number; height: number };
  camera: CamKey[];
  beats: V9Beat[];
  thumbnail: V9ThumbnailSpec;
}
