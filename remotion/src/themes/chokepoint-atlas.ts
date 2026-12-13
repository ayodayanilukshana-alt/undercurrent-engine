import type { StyleDNA } from "../types";

export const chokepointAtlasDna: StyleDNA = {
  palette: {
    bg: "#0E1726",
    ink: "#EFE7D6",
    accent1: "#F9735B",
    accent2: "#38BDF8",
    muted: "#7C8EA6",
  },
  typography: {
    display: "Space Grotesk",
    body: "Inter",
    mono_numbers: "IBM Plex Mono",
    case: "upper",
  },
  texture: "grid",
  illustration: {
    stroke_width: 3.5,
    corner: "rounded",
    fill_style: "duotone",
  },
  motion: {
    easing: "easeOutExpo",
    default_ms: 420,
  },
  layout: {
    card: "poster",
    safe_margin_px: 96,
  },
  pacing: {
    avg_scene_s: 5.0,
    pattern_interrupt_every_s: 30,
  },
  map_style: "topographic",
  camera: "pan-drift",
};
