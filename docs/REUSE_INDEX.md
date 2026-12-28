# Explainer Video Reuse Index

Purpose: identify existing explainer-ready visuals before creating a new one. This is an inventory only; **no source assets or code have been copied into MOTION**.

## How to use this index

1. Check this file before creating any diagram, process, map, timeline, chart, character, or natural-motion visual.
2. Open the upstream source and inspect its implementation, dependencies, and licence notices.
3. Copy/adapt an item only when the current video actually needs it.
4. Adapt it to the target canvas and renderer, then render a preview and inspect motion, timing, clipping, labels, and audio sync.
5. Change **Tested** to **Yes** only after a successful render and visual inspection in MOTION. A source repository's own preview does not count as a MOTION test.

**Tested = No** for every entry below: none has yet been validated in the MOTION renderer. Paths are upstream repository-relative paths, not local MOTION paths.

## 1. heygen-com/hyperframes — registry

Repository: https://github.com/heygen-com/hyperframes  
Licence: Apache-2.0 at repository root unless an item lists additional terms. Registry items may bundle third-party assets; preserve and review their per-item notices.

| Name | What it does | Upstream path | Licence | Aspect ratio | Tested |
|---|---|---|---|---|---|
| Flowchart | Animated decision tree; SVG connectors, node cards, cursor interaction and typed correction. | `registry/blocks/flowchart/flowchart.html` | Apache-2.0 | 16:9 (1920×1080) | No |
| Flowchart Vertical | Portrait decision tree with animated connectors and nodes. | `registry/blocks/flowchart-vertical/flowchart-vertical.html` | Apache-2.0 | 9:16 (1440×2560) | No |
| Hand-Drawn Flowchart / Pipeline | Handwritten boxes and curved connectors draw on in sequence. | `registry/blocks/hw-pipeline/hw-pipeline.html` | Apache-2.0; bundled Caveat font must retain its font licence | 16:9 (1920×1080) | No |
| Bar Chart Race | Ranked bars change size and overtake as a time series advances. | `registry/blocks/bar-chart-race/bar-chart-race.html` | Apache-2.0 | 16:9 (1920×1080) | No |
| Data Chart | Data/chart visual block; inspect source for the supported chart configuration before use. | `registry/blocks/data-chart/` | Apache-2.0 | Verify source canvas; registry listing does not declare dimensions | No |
| World Map | Country-by-country choropleth reveal, labels and rotating globe inset. | `registry/blocks/world-map/world-map.html` | Apache-2.0 AND ISC | 16:9 (1920×1080) | No |
| US Map | Geographic map visual for location-based explainers. | `registry/blocks/us-map/` | Apache-2.0 unless item metadata adds terms | Verify source canvas | No |
| US Map Flow | Map with animated flow between geographic locations. | `registry/blocks/us-map-flow/` | Apache-2.0 unless item metadata adds terms | Verify source canvas | No |
| US Map Bubble | Map with location bubbles for magnitude or distribution. | `registry/blocks/us-map-bubble/` | Apache-2.0 unless item metadata adds terms | Verify source canvas | No |
| Lottie Character Walk | Jointed character walks in, plants feet, stops and points to a card; includes a Lottie mascot asset. | `registry/blocks/lottie-character-walk/` (HTML and `assets/mascot.json`) | Apache-2.0 | 16:9 (1920×1080) | No |
| Mascot Rig | Layered SVG mascot with expression, glance, blink, point, wave, cheer and droop/perk actions. | `registry/components/mascot-rig/mascot-rig.html` | Apache-2.0 | Host-defined; component metadata has no fixed canvas | No |
| Animated Bar Chart | Compact data card with deterministic bar growth and value callouts. | `registry/components/animated-bar-chart/animated-bar-chart.html` | Apache-2.0 | Host-defined; component metadata has no fixed canvas | No |
| Beat Timeline | Orchestrates titled beat rows on named timeline labels. | `registry/components/beat-timeline/beat-timeline.html` | Apache-2.0 | Host-defined; component metadata has no fixed canvas | No |
| Offset Path Traveler | Object follows an authored SVG path with tangent rotation and curved entry/exit. | `registry/components/offset-path-traveler/offset-path-traveler.html` | Apache-2.0 | Host-defined; path viewBox is 1000×500 (2:1), host canvas independent | No |
| Onboarding Stepper Flow | Milestone rail, active step card and next-action cue. | `registry/components/onboarding-stepper-flow/onboarding-stepper-flow.html` | Apache-2.0 | Host-defined; component metadata has no fixed canvas | No |
| Chart Story | Chart-oriented narrative component for explaining data changes. | `registry/components/chart-story/` | Apache-2.0 | Host-defined; inspect demo/source | No |
| Arc Motion Path | Curved path motion primitive useful for moving objects through a diagram. | `registry/components/arc-motion-path/` | Apache-2.0 | Host-defined; inspect demo/source | No |

## 2. nutllwhy/hyperframes-motion-library

Repository: https://github.com/nutllwhy/hyperframes-motion-library  
Licence: MIT (repository `LICENSE`).  
Default source canvas: 1920×1080 (16:9). Only entries with a documented portrait variant are listed as supporting 9:16.

| Name | What it does | Upstream path | Licence | Aspect ratio | Tested |
|---|---|---|---|---|---|
| Bar Chart Grow | 3–7 vertical bars grow from a baseline with value labels and grid lines. | `templates/bar-chart-grow/` | MIT | 16:9 | No |
| Number Counter | Large number rolls from zero to a target; optional circular progress. | `templates/number-counter/` | MIT | 16:9 | No |
| Line Chart Draw | Trend line draws across a time axis; data points pop in. | `templates/line-chart-draw/` | MIT | 16:9 | No |
| Metric Pulse | Single KPI / milestone emphasis card. | `templates/metric-pulse/` | MIT | 16:9 | No |
| Big Number Card | Large number and concise explanatory conclusion. | `templates/big-number-card/` | MIT | 16:9 | No |
| Before–After Stat | Compares old/new or past/present numeric values. | `templates/before-after-stat/` | MIT | 16:9 | No |
| Horizontal Bar Compare | Side-by-side horizontal bar comparison. | `templates/horizontal-bar-compare/` | MIT | 16:9 | No |
| Turning Point Line | Trend line draws and highlights a key turning point. | `templates/turning-point-line/` | MIT | 16:9 | No |
| Three-Step Flow | Three steps reveal in sequence along a progress rail. | `templates/three-step-flow/` | MIT | 16:9 | No |
| Timeline Scan | Three timeline milestones illuminate along a path. | `templates/timeline-scan/` | MIT | 16:9 | No |
| Cause Chain | Cause → mechanism → result chain for explaining why/how. | `templates/cause-chain/` | MIT | 16:9 | No |
| Iteration Loop | Four-stage repeating loop for feedback or iterative processes. | `templates/iteration-loop/` | MIT | 16:9 | No |
| Donut Progress | Animated donut percentage with synchronized central number and label. | `templates/donut-progress/` | MIT | 16:9 and 9:16 (`portrait/` variant) | No |
| Chapter Title | Chapter number and title reveal for section transitions. | `templates/chapter-title/` | MIT | 16:9 and 9:16 (`portrait/` variant) | No |
| Mode Choice Compare | Two equally weighted options compared side by side. | `templates/mode-choice-compare/` | MIT | 16:9 | No |
| Checklist Pop | Three checklist items wipe in and tick on sequentially. | `templates/checklist-pop/` | MIT | 16:9 | No |
| Concept Spotlight | Definition card for a term, concept or method. | `templates/concept-spotlight/` | MIT | 16:9 | No |
| Status Split | Two states (e.g. old/new or normal/exception) reveal as a contrast. | `templates/status-split/` | MIT | 16:9 | No |

## 3. justintse-cal/hyperframe-templates

Repository: https://github.com/justintse-cal/hyperframe-templates  
Licence: MIT (repository `LICENSE`). The README notes some templates are adapted from the HyperFrames registry; review upstream notices if reusing embedded third-party material.  
Default canvas: 1920×1080, 30 fps (16:9). The repository documents a white typographic design system and deterministic, entrance-only motion. No portrait variant is claimed here.

| Name | What it does | Upstream path | Licence | Aspect ratio | Tested |
|---|---|---|---|---|---|
| Core Definition | Large term, one-line definition and three supporting pillars. | `compositions/core-definition.html` | MIT | 16:9 (1920×1080) | No |
| Mechanism Walkthrough | Three numbered steps linked by connector bars to explain how something works. | `compositions/mechanism-walkthrough.html` | MIT | 16:9 (1920×1080) | No |
| Term Explanation | Introduces a term and definition with staged text reveal. | `compositions/term-explanation.html` | MIT | 16:9 (1920×1080) | No |
| Milestone Timeline | Dated milestone cards connected by a growing rail. | `compositions/milestone-timeline.html` | MIT | 16:9 (1920×1080) | No |
| Decision Tree | Branching condition with labelled outcomes. | `compositions/decision-tree.html` | MIT | 16:9 (1920×1080) | No |
| Feedback Loop | Three labelled stages arranged on a cycling dashed ring. | `compositions/feedback-loop.html` | MIT | 16:9 (1920×1080) | No |
| Hand-Drawn Flowchart | Sketch-style boxes and arrows draw on in sequence. | `compositions/handdrawn-flowchart.html` | MIT | 16:9 (1920×1080) | No |
| Progress Steps | Four numbered rings activate in sequence along a rail. | `compositions/progress-steps.html` | MIT | 16:9 (1920×1080) | No |
| Flowchart | Decision path with connectors drawing between nodes. | `compositions/flowchart.html` | MIT | 16:9 (1920×1080) | No |
| Architecture Stack | Three labelled layers stack from bottom to top. | `compositions/architecture-stack.html` | MIT | 16:9 (1920×1080) | No |
| Network Node Map | Central hub connects to four surrounding nodes. | `compositions/network-node-map.html` | MIT | 16:9 (1920×1080) | No |
| Radial Surround | Labelled elements assemble around a central subject. | `compositions/radial-surround.html` | MIT | 16:9 (1920×1080) | No |
| Grid Card Assemble | Icon cards rise into a structured feature grid. | `compositions/grid-card-assemble.html` | MIT | 16:9 (1920×1080) | No |
| Specs List | Label/value rows reveal one at a time. | `compositions/specs-list.html` | MIT | 16:9 (1920×1080) | No |
| Metric Highlight | One KPI receives a large-number reveal with context/source. | `compositions/metric-highlight.html` | MIT | 16:9 (1920×1080) | No |
| Bar Chart Growth | Bars grow from a baseline with values and category labels. | `compositions/barchart-growth.html` | MIT | 16:9 (1920×1080) | No |
| Line Chart Trend | Trend line draws across a dated axis and highlights a peak. | `compositions/linechart-trend.html` | MIT | 16:9 (1920×1080) | No |
| Pie / Donut Share | Donut segments fill in sequence with a matching legend. | `compositions/pie-donut-share.html` | MIT | 16:9 (1920×1080) | No |
| Unit Chart | Dot grid fills to visualize an “x out of 100” proportion. | `compositions/unit-chart.html` | MIT | 16:9 (1920×1080) | No |
| Progress Stat | Number counts up while a proportional progress track fills. | `compositions/progress-stat.html` | MIT | 16:9 (1920×1080) | No |

## Compatibility and reuse guardrails

- An upstream item being listed does **not** mean it is compatible with MOTION's Python/Pillow/FFmpeg renderer. Treat HTML/GSAP/HyperFrames compositions as reference implementations until a port or execution path is tested.
- Preserve the source licence and any bundled font, icon, Lottie, shader, map-data or other third-party notices. Per-item licence metadata overrides a repository-wide assumption where it adds terms.
- Do not copy a whole repository or batch-import templates. Select only the minimum required item for the current video.
- For every adopted item, record the exact upstream revision, local destination, dependency changes and any modifications in the relevant implementation PR.
- Portrait adaptation is not just resizing: reflow labels, connectors, chart axes and safe areas for 9:16, then render and inspect.
- No character movement is approved by this index. In particular, the existing mascot walk remains **approved: false** until its own render and movement QA pass.


## 4. Additional repositories selected from creator research

These repositories were selected because they add capabilities missing or underrepresented in the three original template catalogs: documentary visual grammar, characters/props, maps, 2.5D depth, camera language, style direction, and render/review discipline. This is a selective source list, not a recommendation to install another video engine.

| Repository | Useful parts to study/reuse | Relevant upstream paths | Licence / decision | MOTION fit |
|---|---|---|---|---|
| [mr-obito-dev/claude-animation-skills](https://github.com/mr-obito-dev/claude-animation-skills) | Reusable 3D cartoon explainer scenes, stick-figure staging, map-route animation, exploded-view diagrams, minimal line-art motion, chart animation; especially useful movement and scene examples. | `skills/zach-d-films/`, `skills/stick-figure/`, `skills/map-route/`, `skills/breakdown/`, `skills/graph/`, shared `kit/anim.py` | MIT; bundled fonts are OFL-1.1. Adopt selectively; keep font notices. | Strong: source already uses Python specs + HTML/GSAP/Three.js; port ideas and small assets, not its renderer wholesale. |
| [doorlessai/stickman-video-director](https://github.com/doorlessai/stickman-video-director) | Character-driven story beats, 20+ visual styles, storyboard-to-scene workflow, voiceover/caption/SFX alignment, whiteboard drawing and prop interaction. | `skills/directing-stickman-videos/`, `assets/`, `docs/` | MIT. Inspect asset-level notices before copying individual art/audio. | Strong for character/prop library and scene grammar; adapt timing and rendering to MOTION. |
| [AmeerBashaK/claude-skills](https://github.com/AmeerBashaK/claude-skills) | Documentary structure, cold opens, scene planning, Vox-style collage design, paper textures/cutouts, camera moves, composition, lens language, transitions, kinetic type and sound design. | `skills/explainer-documentary/`, `skills/vox-collage-design/`, `skills/cinematography-for-ai/`, `skills/reel-craft/`, `skills/typography/`, `skills/layout-composition/` | Mixed MIT and GPL-3.0 files. Verify each skill's directory/notice before copying; keep GPL material separate unless we intentionally accept its obligations. | Strong as production/design guidance. Do not assume After Effects expressions can run in Pillow; translate visual intent. |
| [pandeymynk/map-history-video-skill](https://github.com/pandeymynk/map-history-video-skill) | History/economics map storytelling, map camera moves, route/territory reveals, research-to-chapter pipeline, public-domain photo sourcing, subtitle/Shorts packaging. | `README.md`, `skills/` (inspect exact skill files before adopting) | MIT repository licence; verify data imagery and downloaded-media licences individually. | Strong for map-storyboard patterns and sourcing checklist. NASA/Wikimedia data/media rights remain item-specific. |
| [nexu-io/openmotion](https://github.com/nexu-io/openmotion) | Reference-video breakdown, shot/transition sequencing, editable shot descriptions, reusable template library, asset/brand-kit organization, import/export workflow. | `skills/`, `template-library/`, `templates/`, `docs/project-archives.md`, `docs/` | Apache-2.0. Check bundled templates and media for separate terms. | Study its project/shot schema and review UX only. It is a large TypeScript/HTML studio; do not migrate MOTION to it. |
| [givemotion/givemotion](https://github.com/givemotion/givemotion) | Demonstrated visual styles: paper-cut, isometric, 3D explainer, 3D data chart, cartoon explainer, math diagram, blueprint, Bauhaus, data story, vertical short; examples include prompts and experiment records. | `examples/`, `docs/experiments/data/2026-12-styles/`, `docs/experiments/` | MIT. | Strong as a style/motion reference and test corpus. Do not replace MOTION's Python/Pillow/FFmpeg engine with this engine. |
| [imMamdouhaboammar/motion-graphics-skills](https://github.com/imMamdouhaboammar/motion-graphics-skills) | Public demos illustrate editorial collage, kinetic type, 2D/3D sequences, director gates, review loops and camera/scene craft. | README demos and project showcase only. | **Proprietary / all rights reserved. Excluded from copying, adapting, ingesting or production use without written permission.** | Inspiration is not a licence. Do not copy skills, prompts, assets, project files or architecture. Use independently licensed alternatives above. |

## 5. What MOTION should build as reusable primitives

Prioritize the following reusable visual families. They are visual capabilities, not a new renderer or a batch of fixed templates.

| Priority | Reusable family | Concrete movement / visual behaviours | Best source references | MOTION implementation direction |
|---|---|---|---|---|
| P0 | Editorial 2.5D scene | Foreground/midground/background parallax; slow push/pull; pan across a layered collage; paper cutout enters with a slight settle; spotlight/dim surrounding context. | AmeerBashaK collage/cinematography; givemotion paper-cut; doorlessai styles | Pillow layers + depth offsets + deterministic camera transform; support alpha assets and subtle shadows. |
| P0 | Character + prop acting | Idle breathe/blink; look-at; point; pick up/drop; walk-in and stop; reaction/pose hold; character interacts with a labelled prop. | mr-obito stick-figure/zach-d-films; doorlessai | Define character rigs/poses and prop anchors as data; use seeded, deterministic motion. Do not mark mascot walk approved until a dedicated foot-contact/loop QA passes. |
| P0 | Map storytelling | Globe-to-region zoom; map pan; route draw-on; pin drop; territory highlight; labels anchored to geography; date/location callouts. | mr-obito map-route; pandey map-history; HyperFrames world-map registry | Separate map data/geometry from labels and camera. Keep attribution/source metadata with each map dataset. |
| P0 | Evidence / archive collage | Photo/document cut-ins; crop-and-pan; newspaper clipping; date stamp; source label; highlighted quote; connector lines; layered evidence board. | AmeerBashaK Vox collage; givemotion paper-cut; map-history workflow | Use sourced media only; store creator, source URL, licence, and crop/derivative notes in asset metadata. |
| P1 | Exploded view / mechanism | Object separates into layers; leader lines grow; labels attach; components rotate/slide into an assembly; camera orbit or controlled isometric view. | mr-obito breakdown; givemotion isometric/3D explainer | Start with 2D layered diagrams; use 3D only when depth explains the mechanism better. |
| P1 | Kinetic typography | Word/phrase emphasis, staggered lines, type mask reveal, scale/weight change, directional wipe, beat-synced title; keep captions readable. | AmeerBashaK reel-craft/typography; motion-graphics-skills public demos (reference only) | Reuse text layout and timing primitives; support word-level timing and safe areas. |
| P1 | Data storytelling | Line draw, bar race/growth, unit/dot chart, chart highlight, annotation, camera follow along trend, number count-up. | Existing sections 1–3; givemotion data story/3D data chart | Keep chart data separate from render; add annotation and camera-follow behaviours to existing chart primitives. |
| P1 | Transitions and scene grammar | Match cut by shape/position; whip pan; paper wipe; object-to-diagram morph; push through a frame; chapter reset; parallax handoff. | AmeerBashaK reel-craft/cinematography; doorlessai | Build a small tested transition set with explicit duration/easing; avoid transition effects that obscure meaning. |
| P2 | Sound-aware motion | Voiceover word/phrase timing; beat markers; impact accents; ambience/SFX ducking; caption timing. | doorlessai; AmeerBashaK reel-craft; existing beat-timeline item | Use one shared timeline for audio cues, captions and motion events; never hardcode timing independently per layer. |

## 6. Recommended adoption order

1. **Study first, copy nothing yet:** inspect the exact source implementation and asset provenance for map-route, exploded-view, stick-figure, collage, and camera/parallax examples.
2. **Port low-risk primitives first:** layered parallax/camera, route draw-on, map pin/label anchoring, evidence-card crop/pan, and character pose/gesture data. These complement the current Pillow renderer.
3. **Build one representative test scene per family:** short duration, fixed seed, known output dimensions, contact sheet, and visual review. Record render time and any dependency added.
4. **Only then promote to reusable library:** each promoted item needs source URL + commit SHA, licence/attribution, local path, input schema, supported aspect ratios, test video/frame, and known limitations.
5. **Do not import another engine or entire skill pack.** HyperFrames, OpenMotion and givemotion are references for techniques and workflow; MOTION remains the renderer.

## 7. Research notes and boundaries

- The creator research trail includes Caffeinated Blogger's public video, *25 Free GitHub Skills That Make Claude INSANE at Motion Graphics & Animation* (7 Dec 2026). Its framing spans documentary, cartoon, motion-graphics and animation repositories; this index supplements the original three registry/template sources with repositories that map to those visual needs.
- The creator's public demonstrations are useful evidence of visual patterns, not permission to copy assets. Repository licences govern code/assets, and individual media can carry separate terms.
- No newly listed repository has been run inside MOTION. All new entries remain **research-only / Tested: No** until we port and render a controlled test.
- Do not use the proprietary motion-graphics-skills repository as a source of copied or adapted material. Its root licence explicitly restricts copying and derivative use without written permission.
