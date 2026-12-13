import type { StyleDNA } from "../types";

export const nopenenaLowaDna: StyleDNA = {
  palette: {
    bg: "#15100D",
    ink: "#F7EEDB",
    accent1: "#E0A43B",
    accent2: "#7FB085",
    muted: "#B8A896",
  },
  typography: {
    display: "Noto Sans Sinhala",
    body: "Noto Sans Sinhala",
    mono_numbers: "IBM Plex Mono",
    case: "sentence",
  },
  texture: "chalk",
  illustration: {
    stroke_width: 2.5,
    corner: "rounded",
    fill_style: "outline",
  },
  motion: {
    easing: "spring",
    default_ms: 520,
  },
  layout: {
    card: "plain",
    safe_margin_px: 96,
  },
  pacing: {
    avg_scene_s: 9.0,
    pattern_interrupt_every_s: 40,
  },
  map_style: "flat-political",
  camera: "parallax",
  world: "editorial_luxury",
};
