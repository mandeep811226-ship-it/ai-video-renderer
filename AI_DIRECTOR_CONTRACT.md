# AI Director contract (Phase 5)

The AI Director returns a declarative JSON job, not code. The renderer accepts only
registered visual types and motion behaviours. Never execute model-generated code.

## Job shape
- `job_id`: `reel_app`
- `aspect_ratio`: `9:16`
- `quality`: `preview_720p` or `final_1080p`
- `scenes`: 2–12 scenes, each 2.5–15 seconds; total <= 90 seconds
- Each scene has a positive unique integer `id`, `title`, `caption`, 1–24 `visuals`, and optional timed `callouts`.
- Visual types: sun, plant, leaf, droplet, bubble, co2, oxygen, glucose, chloroplast,
  arrow, molecule, particle, label, shape, gear, bar_chart.
- Motion: pop, grow, pulse, rise, float, slide, orbit, breathe, sway, drift, fall, spring.
- Shape primitives: circle, ellipse, rect, rounded_rect, triangle, hexagon, line, diamond.

The validator rejects unknown types, executable-looking payloads, malformed geometry,
invalid chart data, duplicate IDs and invalid cue timing before renderer dispatch.
