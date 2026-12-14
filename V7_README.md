# UNDERCURRENT V7 — 12 Radically Distinct Visual Styles Studio

## Root-Cause Bug Fixed From V6
- In V6, `useShotClock` subtracted `shot.start_s` from `useCurrentFrame()` INSIDE a Remotion `<Sequence from={fromF}>` (where `useCurrentFrame()` is ALREADY 0-based!). That caused every shot after Shot 0 to have a negative local clock and sit off-screen/invisible.
- **V7 fixes this completely (`useBeatClock` uses sequence-local frame directly)** AND adds an automated post-render Non-Blank Visual Verification gate (`--verify-sheet`) so blank/stuck renders can NEVER silently pass again!

## All 12 Completely Distinct Native Renderers
1. `whiteboard_sketch` — Bright whiteboard + live hand-drawn SVG marker strokes + animated marker pen + yellow sticky note
2. `kinetic_motion` — Deep electric navy + bold rotating geometric motion shapes + word-by-word kinetic text slams + live charts
3. `vector_character` — Illustrated daylight vector world + animated expressive 2D character (blinking, talking mouth, waving arm) + speech-bubble story board
4. `cinema_doc_broll` — 2.39:1 anamorphic cinema letterbox bars + full-bleed Ken Burns photography + subtle grain + documentary lower-third
5. `isometric_3d` — True CSS-3D perspective receding grid floor + rotating 3D extruded isometric monolith + floating glass telemetry panel
6. `dark_mood_edit` — Low-key obsidian cinematography + animated falling rain streaks + bokeh orbs + minimal centered glowing serif
7. `comic_manga` — Halftone dot newsprint + animated anime speed lines + bold slanted black comic panels + `Bangers` typography + starburst `BOOM!/FACT!` badges
8. `map_timeline` — Full-screen real GeoJSON cartography + glowing nations + animated route arrow + live bottom timeline scrubber rail
9. `ui_walkthrough` — Realistic macOS browser/dashboard chrome + live animated mouse cursor moving & clicking with ripple ring + interactive charts
10. `tactile_stopmotion` — True stepped 8fps stop-motion choppiness + torn paper cutouts + push-pins + masking tape + kraft paper texture
11. `retention_memecut` — Top rainbow retention progress bar + high-energy punch zooms + giant bold yellow/white word-pop outlined captions + sticker badges
12. `cozy_lofi` — Twilight window with drifting clouds & stars + glowing desk lamp + animated steaming coffee mug + calm journal card
