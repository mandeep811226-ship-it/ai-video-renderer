# MOTION repository reuse catalogue

Last reviewed: 2026-12-28

This is an adoption queue, not a list of approved third-party files. A source is reusable only after its exact file, licence, dependency graph, renderer compatibility and rendered output have been checked. Source-level permission does not automatically clear bundled images, fonts, footage, samples or upstream-derived subcomponents.

## Adoption decisions

| Priority | Source | Reusable value | Licence / provenance | MOTION decision |
|---|---|---|---|---|
| P0 | [HyperFrames Motion Library](https://github.com/nutllwhy/hyperframes-motion-library) | Parameterized information templates, process loops, comparisons, timelines, chart reveals, presets and motion-plan concepts | Repository MIT; retain attribution and licence. Verify any bundled sub-assets separately. | **One adaptation added:** `iteration-loop`, rebuilt for 720×1280, local GSAP and MOTION's palette. Next candidates: `mode-choice-compare`, `bar-chart-grow`, `line-chart-draw`, `chapter-title`. |
| P1 | [HyperFrames Editorial Templates](https://github.com/justintse-cal/hyperframe-templates) | Mechanism walkthroughs, decision trees, feedback loops, architecture diagrams, timelines, charts and UI/artifact compositions | Repository MIT, but README states some templates are adapted from HyperFrames Registry and React Video Editor; those upstream components have separate terms. Google-hosted Noto Sans imports are not acceptable for deterministic offline rendering. | Use as a composition reference. Before copying any template, verify file-level origin and upstream component terms; rebuild with local fonts and 9:16 layout. Candidate patterns: `mechanism-walkthrough`, `decision-tree`, `feedback-loop`, `architecture-stack`. |
| P1 | [Claude Animation Skills](https://github.com/artemnovitckii/claude-animation-skills) | Character kits, stick-figure rigging, map routes, exploded views, graph animation, low-poly/voxel/3D workflows, contact sheets and build recipes | MIT for repository code; bundled fonts use SIL OFL. Third-party datasets/assets retain their own terms. | Reuse implementation patterns and selected original code only after file-level dependency review. Do not import the full skill runner or its TTS/model setup into the renderer. |
| P2 | [Claude Animated Shorts](https://github.com/mromidev/claude-animated-shorts) | Character/world separation, camera staging, painted/outline treatment, parallax, lighting and shot-level visual QA | Verify current repository licence and every reference image/texture before copying. Reference frames are not automatically reusable assets. | Motion and art-direction reference only for now; translate techniques into MOTION-native primitives. |
| P2 | [Three.js](https://github.com/mrdoob/three.js) | 3D scenes, camera, lighting, geometry, particles and shaders | MIT; bundled examples and external assets may carry separate licences. | Optional isolated 3D backend for scenes that genuinely require depth. Do not make it a dependency of 2D templates. |
| P2 | [Manim Community](https://github.com/ManimCommunity/manim) | Mathematical notation, graphing, geometry and explanatory transformations | MIT; fonts and external assets require separate checks. | Use selectively for math/science scenes. Keep the current renderer as the default path. |
| P3 | [Remotion](https://github.com/remotion-dev/remotion) | Render orchestration, browser lifecycle, retries, cancellation, progress and deterministic composition patterns | Source-available licence with commercial terms; review the current licence before any adoption. | Borrow architecture patterns only; do not migrate the renderer or copy licensed code without a separate legal review. |
| P3 | [MCP for Blender](https://github.com/ahujasid/mcp-for-blender) | AI-assisted Blender scene authoring and iteration | GPL-3.0; dependency and distribution implications need review. | Optional authoring bridge, not a runtime dependency. |
| P3 | [REA Video](https://github.com/) | Reference-video breakdown and storyboard/remake planning workflow | Verify exact repository and licence before implementation. | Planning-stage workflow only; not a rendering engine. |

## What was actually adopted in this PR

### `motion-iteration-loop`

- Upstream: `nutllwhy/hyperframes-motion-library/templates/iteration-loop/index.html`.
- Pinned source commit: `98c40ca18f23d7dc021a5d84308ab10599482cff`.
- Licence: MIT; local copy at `hyperframes/templates/licenses/HYPERFRAMES-MOTION-LIBRARY-MIT.txt`.
- Adaptation: rebuilt as a 720×1280 composition, using local GSAP 3.14.2, MOTION's visual palette, editable title/step/takeaway/accent variables and a paused, seekable timeline.
- Deliberately not copied: upstream style runtime, remote font/CDN imports, presets/workbench, or unrelated app code.
- Status: `approved: false` until CI render and contact-sheet review pass and the owner approves the visual result.

## Next implementation queue

1. **Comparison template** — adapt `mode-choice-compare` after testing its layout with short and long labels in 9:16. Avoid adding claims or labels not supplied by the scene brief.
2. **Chart templates** — adapt one bar and one line chart only after the data schema, units, axes and missing-value behaviour are mapped to MOTION's scene contract.
3. **Mechanism walkthrough** — inspect the Editorial template's file-level provenance and rebuild its best explanatory staging using MOTION-native SVG/GSAP primitives.
4. **Character motion recipes** — translate walk/idle/gesture/pivot ideas into the existing `MotionAssets` loader. Do not add a second character runtime unless the current loader demonstrably cannot support the action.

## Compatibility gates before any import

- Confirm the exact file is covered by the stated licence; separately clear fonts, images, footage, textures, datasets and embedded upstream blocks.
- Pin the source commit and preserve the required copyright/licence notices.
- Replace remote dependencies with local pinned dependencies; no network fetches at render time.
- Map to 720×1280 first. A landscape template is not considered vertically compatible just because it can be scaled down.
- Use the renderer's paused timeline and deterministic seek model. No timers, live clocks, infinite repeats or uncontrolled randomness.
- Declare editable variables and safe defaults; reject unsupported actions rather than silently substituting generic visuals.
- Render at explicit timestamps, inspect contact sheets and watch the actual MP4 before changing `approved` to `true`.

## Non-goals

- Do not replace the Python/Pillow/FFmpeg renderer with HyperFrames, Remotion, Three.js or Manim.
- Do not import whole repositories, agent runtimes, model weights, reference galleries or demo videos.
- Do not mark an asset/template approved based on source licence or CI success alone.
- Do not create a new branch or pull request for this reuse work; keep it on the existing renderer PR #17 branch.
