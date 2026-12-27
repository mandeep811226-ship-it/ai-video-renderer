# Source-code audit log

**Started:** 2026-12-27  
**Status:** In progress. No production integration authorized or performed.

## Audit method

- Pin each repository to the commit SHA recorded below before reviewing source.
- Inventory the complete recursive tree and separate first-party code, tests, configuration, generated output, vendored code and binary assets.
- Inspect implementation in full-file or bounded line-range batches; trace call paths across modules rather than infer behaviour from filenames.
- Record reviewed file paths and blob SHAs. A repository is not complete until its relevant first-party code and tests have been covered and the coverage matrix is updated.
- Large repositories (Three.js, HyperFrames, Remotion) require subsystem-by-subsystem coverage. Their full tree counts are not equivalent to reviewed-file counts.

## Repository baselines

| Repository | Branch | Tree commit | Code files identified | Audit status |
|---|---|---|---:|---|
| [Claude Animation Skills](https://github.com/artemnovitckii/claude-animation-skills) | main | e225238a715e5533c0c8f1579eb159a2b849760a | 36 | In progress |
| [Claude Animated Shorts](https://github.com/mromidev/claude-animated-shorts) | main | e3b817b6afc6cd413466d43f11ba31209e034bbf | 26 | In progress |
| [Three.js](https://github.com/mrdoob/three.js) | dev | 9f75186752b0f456519e854f49f326e368bfa956 | 1,775 | In progress |
| [MCP for Blender](https://github.com/ahujasid/mcp-for-blender) | main | ed60f22a78d1a30e57178622092dcb6bda0fa9e6 | 65 | In progress |
| [HyperFrames](https://github.com/heygen-com/hyperframes) | main | dab047359998ab4202982707096d40d4f28e1cd0 | 7,303 | In progress |
| [Remotion](https://github.com/remotion-dev/remotion) | main | 0af97f6829df0c7291a9381e55fc94fee4737ad1 | 11,490 | In progress |
| [Manim (3Blue1Brown)](https://github.com/3b1b/manim) | master | fafa083a4fb274bba9cabde0b6e2f50ba6da0622 | 138 | In progress |
| [REA Video](https://github.com/JuneYaooo/rea-video) | main | 00bd88621d248bbef7660c76bf4b9f902ab3140e | 82 | In progress |

Counts are source-like files identified by extension from recursive Git trees. They include some build, docs and test files and are not counts of production modules.

## Files fetched for initial implementation inspection

The following files were fetched from the pinned repository branches. This is an initial subset, not a claim that the repositories are fully audited.

### Claude Animation Skills
- `kit/anim.py` — shared build orchestration, template materialization, HyperFrames CLI, snapshots and FFmpeg contact sheets.
- `kit/words.py` — Parakeet/sherpa-onnx local word recognition and script alignment.
- `skills/zach-d-films/engine/render.mjs` — Playwright Chromium frame capture and FFmpeg video pipe.
- `skills/zach-d-films/engine/src/anim.js` — deterministic interpolation, camera helpers, shake and two-bone arm IK.
- `skills/zach-d-films/engine/src/main.js` — Three.js scene renderer and post-processing entry point.

### Claude Animated Shorts
- `templates/bridge/Bridge.tsx` — Remotion composition, per-frame world update, depth-of-field, ink, bloom, tone mapping and grade.
- `templates/bridge/build.ts` — world geometry construction, static batching and dynamic strands.
- `templates/bridge/cast.ts` — character-card and actor construction (fetched; detailed pass still pending).
- `templates/bridge/grade.ts` — grading (fetched; detailed pass still pending).
- `templates/bridge/ink.ts` — custom depth/normal edge-outline post-processing.
- `templates/bridge/lensblur.ts` — deterministic depth-of-field and grain effects.
- `templates/bridge/lights.ts` — day/golden-hour lighting and world look presets.
- `templates/bridge/story.ts` — story/shot timing and camera/depth-of-field timeline (fetched in the initial batch; detailed pass pending).
- `templates/bridge/shade.ts`, `paint.ts`, `world.ts` — shading, texture/paint and world update modules (tree inventoried; detailed pass pending).

### Three.js
- `src/animation/AnimationMixer.js` — action/binding cache, activation, update, and uncache lifecycle.
- `examples/jsm/loaders/GLTFLoader.js` — GLTF/GLB loader implementation.
- `src/renderers/WebGLRenderer.js` — renderer implementation (fetched; detailed pass pending).
- `src/core/BufferGeometry.js` — geometry attributes, bounds, tangent/normal computation, serialization, cloning and disposal.
- `package.json` — package exports, build/test/lint scripts, version and MIT licence.

### MCP for Blender
- `src/blender_mcp/server.py` — MCP server, Blender socket bridge, tool dispatch and lifecycle (3,211 lines; detailed review pending).
- `src/blender_mcp/generation.py` — generation adapters (fetched; detailed review pending).
- `src/blender_mcp/renderboy.py` — cloud render integration (fetched; detailed review pending).
- `src/blender_mcp/safe_mode.py` — AST allowlist/denylist validation for generated Blender Python (fetched; detailed review pending).
- `pyproject.toml` — Python version, dependencies, entry point and GPL-3.0-or-later package licence.

### Manim
- `manimlib/scene/scene.py` — scene lifecycle, camera/file-writer setup, mobject graph, time progression and animation playback (948 lines; detailed review pending).
- `manimlib/animation/animation.py` — animation base and interpolation (fetched; detailed review pending).
- `manimlib/camera/camera.py` — camera and capture implementation (fetched; detailed review pending).

### REA Video
- `rea_video/cli.py` — command-line entry point (fetched; detailed review pending).
- `rea_video/media.py` — media probing/handling (fetched; detailed review pending).
- `rea_video/classify.py` — shot/content classification (fetched; detailed review pending).
- `rea_video/camera_track.py` — feature tracking, optical-flow motion estimation, background grouping, confidence/unknown handling and timed camera-path summary.

### HyperFrames and Remotion
- Recursive trees and package layouts inventoried. Their source-level inspection has not yet been completed. Next work is to isolate the actual runtime packages and trace composition → timeline/frame evaluation → browser renderer → encoding, including tests and CI.

## Initial technical observations (not final recommendations)

1. The animation skills use two different browser render paths: a HyperFrames CLI wrapper for HTML/GSAP/Three scenes, and a custom Playwright frame-capture loop that streams PNG frames to FFmpeg.
2. The animated-shorts project is a detailed, deterministic Three.js/Remotion scene system, not merely a prompt template. Its post stack includes custom ink, thin-lens depth-of-field, bloom, tone mapping and grading.
3. Three.js exposes reusable 3D and animation primitives, but does not provide MOTION's story planning, audio production or complete short-video workflow.
4. Blender MCP is an orchestration/control layer for a live Blender process. Its server uses a serialized socket command/response bridge and includes explicit code-validation/safe-mode logic. It must not be mistaken for a standalone rendering engine.
5. Manim is a scene/mobject animation framework with explicit scene time progression and frame writing; it is a specialist option for diagrammatic/explanatory scenes.
6. REA Video is a video analysis and reconstruction-planning system. Its camera tracking estimates timed motion from optical flow and preserves unknown intervals rather than forcing a guess.
7. Licence metadata currently reports MIT for Three.js, Claude Animation Skills, Claude Animated Shorts and Manim; Apache-2.0 for HyperFrames and REA Video; GPL-3.0 for MCP for Blender. Remotion's repository metadata is NOASSERTION and its current commercial terms need separate legal review.

## Next audit batches

1. Complete the small repositories (Claude Animation Skills, Claude Animated Shorts, Manim, REA Video, MCP for Blender), including all first-party source modules, tests and dependency manifests.
2. Audit Three.js by subsystem: WebGL/WebGPU renderers, animation, scene graph, geometry, materials, loaders, postprocessing examples, tests and package exports.
3. Audit HyperFrames by package: core scene/timeline model, engine/player, producer/renderer, CLI, browser/Chromium lifecycle, FFmpeg/media, tests and CI.
4. Audit Remotion by package: core composition model, bundler, browser, renderer/compositor, audio/media, CLI, tests, licence and CI.
5. Update the engineering plan only after the above source findings and benchmark feasibility are established.

## Guardrails

- No production code changes during the research stage.
- No engine is selected based on repository popularity or demo appearance alone.
- No claim of complete line-by-line review until file coverage is demonstrable.
- Do not merge the research PR without the user's explicit approval.
