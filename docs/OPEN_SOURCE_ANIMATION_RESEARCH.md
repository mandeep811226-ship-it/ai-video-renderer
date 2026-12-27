# Open-source animation stack research

**Date:** 2026-12-27  
**Status:** Initial source inspection; implementation decision pending benchmarks.

## Objective

Improve MOTION's output quality by adopting proven open-source animation and video-production systems where they solve real gaps. The current renderer is Python + FFmpeg, with an AI Director JSON contract and a GitHub Actions workflow. The goal is not to preserve that renderer at all costs: replace or extend components when evidence shows a better result.

## Evidence from the current MOTION pipeline

- `scripts/render_ffmpeg.py` synthesizes narration with Edge TTS, calls the existing motion engine, concatenates clips, muxes audio, and verifies the final MP4.
- `.github/workflows/build-reel.yml` runs the Python renderer on Ubuntu; the workflow-dispatch path runs image generation and FFmpeg rendering.
- The current workflow already installs FFmpeg and Noto/DejaVu/STIX font packages.
- The measured Android run 52126338366 completed successfully, but the submitted mountain story was visually poor. Android reported 78.279 seconds queue+render wait; renderer telemetry reported 32.556 seconds total renderer time. This proves pipeline completion, not visual acceptance.

## Initial repository findings

### Tier A: direct visual-production candidates

| Repository | Verified project direction | Potential MOTION use | Licence / caveat |
|---|---|---|---|
| [Claude Animation Skills](https://github.com/artemnovitckii/claude-animation-skills) | 16 reusable visual-style skills. README describes a pipeline using skill specs, HTML templates, GSAP or Three.js, HyperFrames, Playwright and FFmpeg. | Strong source for style-specific scene templates, visual kits and story-to-scene rules. Inspect the 3D and character kits first. | MIT. Preserve copyright and licence notice. |
| [Claude Animated Shorts](https://github.com/mromidev/claude-animated-shorts) | 2D characters in a colourful 3D world, Three.js inside Remotion; includes shot planning, camera curves, character walk cycles, lighting, outlines, depth-of-field, sound and QA tooling. | Best direct reference for the missing person + environment + camera language in the mountain test. Build a small independent proof scene. | Code/docs MIT. README says reference frames are for style study only; do not redistribute or copy those frames. |
| [Three.js](https://github.com/mrdoob/three.js) | General-purpose JavaScript 3D library with WebGL/WebGPU renderers. | Candidate 3D scene engine for environments, characters, props, cameras and lighting. | MIT. |
| [MCP for Blender](https://github.com/ahujasid/mcp-for-blender) | MCP integration for prompt-assisted Blender modeling, scene creation and manipulation. | Useful for authoring assets and testing agent-directed Blender scene construction. It is not automatically the production renderer; evaluate Blender headless rendering separately. | GPL-3.0. Keep process/service boundaries and distribution obligations under review; do not casually vendor GPL code into the app. |
| [Manim](https://github.com/3b1b/manim) | Precise programmatic explanatory/math animation engine. | Use for mathematical, scientific and diagrammatic scenes where its object/animation model is a better fit than 3D. | MIT. |
| [Remotion](https://github.com/remotion-dev/remotion) | React-based programmatic video system with compositions, effects, captions, sound, and rendering APIs. | Candidate composition/timeline backend or a dedicated renderer for HTML/React scenes. | Special licence; inspect current commercial terms before product integration. Do not assume MIT/open-source terms. |
| [HyperFrames](https://github.com/heygen-com/hyperframes) | HTML/CSS/JS/media into deterministic MP4; agent/CLI oriented; Node >=22.19 shown in README. | Strong candidate for a lightweight composition/render layer and for reusing the HyperFrames-based animation-skill workflow. | Apache-2.0. Check current runtime requirements and workflow cost. |
| [REA Video](https://github.com/JuneYaooo/rea-video) | Shot-by-shot reverse engineering; outputs structured VIDEO.md and reports, including animation/code/template classifications. | Use as a research/QA tool to analyse reference videos and convert shot design into a reproducible remake plan. | Apache-2.0. Confirm current model integration and output accuracy; its benchmark notes that pilot reference answers are AI-written and not human-reviewed. |

### Tier B: useful supporting systems

| Repository | Potential use |
|---|---|
| [Video Shotcraft](https://github.com/Vincentwei1021/video-shotcraft) | Shot recipes, motion previews, beat sync and sound design. Apache-2.0 per repository metadata. |
| [Anatomy](https://github.com/wheresryan22/anatomy) | Detailed isometric SVG illustrations and complex systems; useful for educational technical visuals. Repository metadata reports MIT. |
| [React Three Rapier](https://github.com/pmndrs/react-three-rapier) | Physics in React Three Fiber scenes; only needed when physical interactions materially improve a scene. MIT. |
| [React Postprocessing](https://github.com/pmndrs/react-postprocessing) | Bloom, depth and postprocessing for React Three Fiber; use selectively to avoid slow renders. MIT. |
| [PixelFX](https://github.com/patch-gg/pixelfx) | Small reusable pixel-art effects; style-specific, not a universal renderer. MIT. |
| [ClaudeAnimationBase](https://github.com/JohnHeibel/ClaudeAnimationBase) | Hand-painted cartoon characters and emotion/pose patterns. MIT. |
| [Stickman Video Director](https://github.com/kaomei/stickman-video-director) | Evaluate for stick-figure direction and scene choreography; README/source review still required. |
| [SRT Whiteboard Animation](https://github.com/geeklee/srt-whiteboard-animation) | Timed whiteboard/ink animation for explainers. MIT per repository metadata. |
| [MoneyPrinterTurbo](https://github.com/harry0703/MoneyPrinterTurbo) | Study automation pipeline and orchestration, not a first-choice visual engine. MIT. |
| [OpenScreen](https://github.com/getopenscreen/openscreen) | Screen recording/demo capture; not core scene generation. MIT. |

### Tier C: audio, voice and music

- [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS): expressive/streaming TTS; Apache-2.0.
- [Voicebox](https://github.com/jamiepine/voicebox): open-source voice studio; MIT.
- [Earshot](https://github.com/Leonxlnx/earshot): code-generated sound effects; MIT.
- [YuE](https://github.com/multimodal-art-projection/YuE): music generation; Apache-2.0.
- [ACE-Step 1.5](https://github.com/ACE-Music/ACE-Step-1.5): local music generation; MIT.
- [ACE-Step UI](https://github.com/fspecii/ace-step-ui): UI for ACE-Step; verify its own licence before reuse.

### Tier D: example and prompt collections

- [Awesome Opus 5.5 Videos](https://github.com/yihui-dev/awesome-opus5-5-videos)
- [Opus Video Prompts](https://github.com/joeseesun/opus-video-prompts)

Use these to discover shot patterns and prompts. Treat examples as references, not proof of code quality or permission to reuse third-party video assets.

## Key architectural conclusion

Do not integrate all repositories into one runtime. They solve different jobs.

Proposed modular direction:

1. **AI Director / scene planner:** preserve the existing job contract initially, but enrich it with explicit scene type, visual subject, action, camera, environment, lighting, style and asset references.
2. **Scene engines (pluggable):**
   - Three.js for 3D environments, characters, props and camera animation.
   - HyperFrames for HTML/CSS/JS motion graphics and deterministic composition.
   - Manim for math/science/diagram scenes.
   - Blender for high-quality authored or generated 3D assets when its cost is justified.
3. **Composition/audio/export:** retain FFmpeg as the final mux/verification layer until a benchmark demonstrates a better end-to-end alternative. Evaluate Remotion and HyperFrames as composition backends, not automatic replacements.
4. **Reference analysis:** REA Video to produce shot breakdowns and QA targets for selected reference videos.
5. **Android:** continue submitting a single job and receiving one MP4 artifact; avoid coupling the Android app to every scene engine.

## Important technical constraints

- Current renderer is Python + FFmpeg on GitHub Actions Ubuntu. Adding Three.js/HyperFrames introduces Node/Chromium/browser dependencies, cold-start time, caching, font packaging and memory pressure.
- A renderer migration must preserve 720p/1080p outputs, 9:16 composition, audio, Hindi/Devanagari and mathematical glyph coverage, artifact manifests, deterministic output and current Android upload/dispatch/download contract.
- Browser/Chromium must be cached in GitHub Actions if used; bundle/cache fonts for English, Devanagari/Hindi and common mathematical symbols.
- Keep existing workflow and renderer regression tests. Add tests for each new scene engine and a real workflow_dispatch render.
- Do not call an engine integrated because a local demo renders. Require CI, artifact inspection, visual QA at multiple scene timestamps, timing telemetry and Android E2E.

## Licence and asset policy

- MIT/Apache-2.0 code may generally be modified and reused subject to notices and licence terms.
- Remotion has a special commercial licence; obtain a clear determination before shipping it as part of a commercial product.
- Blender MCP is GPL-3.0; do not vendor it into a proprietary distributed component without a licence review.
- Do not reuse private-study reference frames from Claude Animated Shorts. Its README explicitly restricts those frames to style study.
- Review every dependency and asset separately. A repository's code licence does not automatically license its bundled fonts, models, textures, videos or example assets.

## Benchmark plan before selecting the production stack

Create the same three scenes in candidate engines, using the same script, duration, output size and audio:

1. **Mountain climb:** recognisable mountain, full-body hiker, visible walking/climbing cycle, environmental depth, camera tracking and coherent progression.
2. **Cinematic environment:** layered landscape/town, foreground/midground/background, lighting changes, camera move and transitions.
3. **Technical explainer:** detailed mechanical/scientific object, clear causal animation, labels only where useful.

Measure:

- Human visual acceptance (subject recognisability, motion coherence, scene composition, temporal consistency).
- Cold and warm render time.
- CPU/RAM peak and artifact size.
- Dependency install and workflow complexity.
- Reproducibility and failure rate.
- Hindi/English font and caption correctness.
- Ease of AI Director integration.

Suggested first prototype candidates:
- Three.js + HyperFrames for a cinematic 3D short.
- Manim for a technical explainer.
- Existing Python/FFmpeg pipeline as baseline.
- Blender headless as a separate high-quality option only if Three.js cannot meet asset/lighting quality.

## Decision gates

**Gate A — research:** source files, examples, dependency graph and licence reviewed for each candidate.  
**Gate B — prototype:** three benchmark scenes rendered and inspected.  
**Gate C — architecture:** select engine(s) based on measured quality, runtime and maintainability.  
**Gate D — integration:** add a renderer adapter behind the existing job contract.  
**Gate E — acceptance:** regression suite, workflow_dispatch, artifact QA and Android E2E pass.

No repository is approved for production integration solely because of star count or demo quality.
