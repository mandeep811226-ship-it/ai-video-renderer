# Phase 2 — Universal Scene Foundation

## Goal
Move beyond fixed card templates by introducing an explicit scene-description contract that can represent unrelated visual stories with the same renderer.

## Schema v1
A job still contains a top-level scenes array. A universal scene opts in with schema_version: 1 and contains:

- id: positive integer (keeps filenames and narration pipeline compatible)
- duration_sec: 2.5–60 seconds
- background: six-digit hex colour
- elements: 1–100 visual elements

Every element has a unique string id, a type, normalized x and y coordinates in [0, 1], optional z_index, and an optional style object.

Supported element types:
- text: width, height, text; style supports fill, font_size, bold, align
- rect and ellipse: width, height; style supports fill, stroke, stroke_width
- line and arrow: normalized endpoint x2, y2; style supports stroke, stroke_width

Elements render in stable ascending z_index order; original list order breaks ties. Geometry is validated before drawing. Unsupported types and invalid values are rejected rather than silently replaced by a legacy card.

## Example
See jobs/universal_gearbox_demo.json for a non-photosynthesis example.

## Backward compatibility
Scenes without schema_version continue through the Phase 1 legacy template renderer. Universal scenes use the same image generation, narration, FFmpeg encoding and manifest pipeline.

## Current limitations
- No external image loading, SVG, gradients, masks, groups, reusable symbols or nested transforms yet.
- No object-to-object constraints or attachment points yet.
- No scene transitions or animation timeline in this phase; those belong to the motion layer.
- Text uses the existing typography resolver when rendered through the application pipeline.
- The schema is versioned; incompatible future changes require a new version and migration strategy.

## Phase 2 acceptance checks
1. Existing Phase 1 jobs still validate and render.
2. Universal scenes validate and render text, rectangles, ellipses, lines and arrows.
3. Invalid schema versions, duplicate IDs, unsupported types, bad colours and out-of-bounds geometry fail validation.
4. Repeated renders of identical input produce identical image bytes.
5. A gearbox example can be rendered using the same pipeline as the legacy scene cards.
