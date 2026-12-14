// UNDERCURRENT V8 — Flagship Whiteboard / Sketch Animation Studio (RSA Animate / After Skool Grade)

export type CompositionId =
  | "center_metaphor"       // Large hand-drawn centerpiece + radiating curved arrows & handwritten labels
  | "character_scene"       // Expressive animated doodle characters + speech bubbles & props
  | "sketch_strip_3"        // 3 progressive quick-sketch comic frames drawn left -> right
  | "ink_sketch_reveal"     // Real Pexels photo converted to pure-white ink sketch drawn onto board (+ optional color reveal)
  | "cause_effect_flow"     // 3-4 hand-sketched icons linked by wobbly curved arrows (horizontal flow)
  | "rough_graph"           // Hand-sketched XY axis + marker bar/line chart + red-pen peak circle
  | "balance_compare"       // Hand-drawn vertical split or balance scale comparing 2 opposing forces
  | "brush_statement"       // Bold hand-lettered focal statement + translucent neon highlighter sweeps
  | "mind_map"              // Circled central concept branching out to 4-5 sketched spokes
  | "big_picture_pullback"; // Classic RSA Animate finale: camera zooms WAY out to reveal the entire mural!

export interface SketchAsset {
  sketchSrc: string;      // Pure-white-background black-ink sketch PNG/JPG (blended via multiply!)
  colorSrc?: string;      // Optional original Pexels photo for dramatic sketch-to-reality reveal
  aspect: number;
  caption?: string;
}

export interface CustomStroke {
  points: [number, number][]; // Coordinates in 0..400 local box
  color?: "ink" | "accent" | "accent2";
  width?: number;
}

export interface WhiteboardBeat {
  id: string;
  composition: CompositionId;
  x: number;              // World center X on the infinite whiteboard
  y: number;              // World center Y on the infinite whiteboard
  start_s: number;
  end_s: number;
  title: string;
  subtitle?: string;
  highlight_words?: string[];
  icon?: string;          // Key from hand-drawn icon library
  icon2?: string;
  icon3?: string;
  character_mood?: "curious" | "aha" | "worried" | "confident" | "pointing";
  speech_left?: string;
  speech_right?: string;
  steps?: { icon: string; label: string; sub?: string }[];
  bars?: { label: string; value: number; display?: string; highlight?: boolean }[];
  metric_value?: string;
  metric_label?: string;
  compare_left?: { title: string; icon: string; points: string[] };
  compare_right?: { title: string; icon: string; points: string[] };
  spokes?: { icon: string; label: string }[];
  custom_strokes?: CustomStroke[];
  asset?: SketchAsset;
  reveal_color?: boolean;
}

export interface CamKey {
  t: number;
  x: number;
  y: number;
  z: number;
  r?: number;
}

export interface V8Theme {
  id: string;
  name: string;
  boardBg: string;
  ink: string;
  inkSoft: string;
  accent: string;        // Primary marker color (e.g. crimson red #d62828)
  accent2: string;       // Secondary marker color (e.g. royal cobalt #1d4ed8)
  highlighter: string;   // Translucent highlighter color (e.g. #fde047)
  paperTint: string;
}

export interface V8Plan {
  fps: number;
  durationInFrames: number;
  durationSeconds: number;
  topic: string;
  channel_name: string;
  language: string;
  theme: V8Theme;
  audioFile: string;
  boardSize: { width: number; height: number };
  camera: CamKey[];
  beats: WhiteboardBeat[];
}
