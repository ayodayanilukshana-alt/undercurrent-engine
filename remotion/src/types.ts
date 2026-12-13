export type TextureKind = "paper" | "grid" | "blueprint" | "halftone" | "clean" | "chalk";
export type FillStyle = "flat" | "hatched" | "duotone" | "outline";
export type EasingKind = "easeInOutCubic" | "easeOutExpo" | "spring" | "linear";
export type CardKind = "sticky-note" | "ledger" | "poster" | "plain";
export type MapStyleKind = "none" | "flat-political" | "topographic" | "blueprint" | "night";
export type CameraKind = "static" | "slow-push" | "pan-drift" | "parallax";
export type VisualWorldKind = "gallery_spotlight" | "vintage_collage" | "dark_tactical_ui" | "editorial_luxury";

export interface StyleDNA {
  palette: {
    bg: string;
    ink: string;
    accent1: string;
    accent2: string;
    muted: string;
  };
  typography: {
    display: string;
    body: string;
    mono_numbers: string;
    case?: "sentence" | "upper" | "title";
  };
  texture: TextureKind;
  illustration: {
    stroke_width: number;
    corner: "sharp" | "rounded";
    fill_style: FillStyle;
  };
  motion: {
    easing: EasingKind;
    default_ms: number;
  };
  layout: {
    card: CardKind;
    safe_margin_px: number;
  };
  pacing: {
    avg_scene_s: number;
    pattern_interrupt_every_s: number;
  };
  map_style: MapStyleKind;
  camera: CameraKind;
  world?: VisualWorldKind;
}

export type ComponentName =
  | "Title"
  | "ChapterCard"
  | "KineticText"
  | "Timeline"
  | "MapReveal"
  | "DiagramFlow"
  | "StatCounter"
  | "BarRace"
  | "QuoteCard"
  | "SourceCard"
  | "IllustrationScene";

export interface SceneItem {
  id: string;
  start_s: number;
  end_s: number;
  chapter: number;
  weight?: "simple" | "standard" | "heavy";
  component: ComponentName;
  props: Record<string, unknown>;
  narration_ids: string[];
}

export interface ScenesData {
  fps: number;
  width: number;
  height: number;
  scenes: SceneItem[];
}

export interface LongFormProps {
  style_dna: StyleDNA;
  scenes_data: ScenesData;
  audio_path?: string;
}
