import type { StyleDNA } from "../types";

export const theQuietStandardDna: StyleDNA = {
  palette: {
    bg: "#EAE2D0",
    ink: "#16243B",
    accent1: "#D97706",
    accent2: "#335C67",
    muted: "#57534E",
  },
  typography: {
    display: "Playfair Display",
    body: "Inter",
    mono_numbers: "IBM Plex Mono",
    case: "title",
  },
  texture: "paper",
  illustration: {
    stroke_width: 3,
    corner: "sharp",
    fill_style: "hatched",
  },
  motion: {
    easing: "easeInOutCubic",
    default_ms: 480,
  },
  layout: {
    card: "ledger",
    safe_margin_px: 96,
  },
  pacing: {
    avg_scene_s: 6.5,
    pattern_interrupt_every_s: 35,
  },
  map_style: "none",
  camera: "slow-push",
  world: "vintage_collage",
};
