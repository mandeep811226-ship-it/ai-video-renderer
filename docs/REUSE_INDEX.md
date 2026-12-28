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
