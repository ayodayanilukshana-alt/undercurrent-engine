---
name: remotion-scene-components
description: Use when creating or changing Remotion components, themes, scene JSON handling, or the render and stitch process.
---

# Remotion scene components
## Rules
- Components are pure functions of (props, frame, theme). No network access, no Date.now(), no Math.random() without a seeded PRNG.
- Colors, fonts, strokes, easing and margins come only from useTheme(). Hard-coded styles are a bug.
- Keep text inside the 96 px safe margin; minimum text size 40 px at 1080p.
- Maps use bundled GeoJSON only. No external tiles, fonts or images; fonts are bundled woff2.
- Every component has a Storybook-like still test in remotion/test/ that renders frame 0, middle, last.
## Render
- Composition id LongForm, 24 fps, 1920x1080, props from work/props.json.
- Chunk rendering uses --frames=START-END (END inclusive, so pass frame_end - 1). All chunks must use identical codec, crf, pixel format and fps so `ffmpeg -c copy` concat is seamless.
- After any change measure seconds-of-render per second-of-video on a 4 vCPU machine and update RENDER_RATIO in engine/render_planner.py.
## Scene JSON
Validate against schemas/scene.schema.json before rendering. Reject scenes that exceed 14 s or reference unknown asset ids.
