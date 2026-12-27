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


## Additional source inspection — HyperFrames and Remotion

### HyperFrames
- `package.json` — Bun 1.4.4 monorepo; workspace build and test graph; lint gates include package cycles, workspace contracts, CLI process ownership, cache paths and tracked-artifact checks.
- `packages/core/package.json` — core package exposes a large modular API for composition contracts, timelines, browser/runtime safety, media processing, audio mixing, parallel rendering, FFmpeg execution, HDR and cache/ownership utilities.
- `packages/producer/src/index.ts` — exports render orchestration, compile, capture session, media localization, file server and distributed plan/chunk/assemble APIs.
- The producer package describes itself as framework-agnostic HTML-to-video using Chrome BeginFrame API, with hooks for GSAP, Lottie, Three.js, CSS and arbitrary web content.
- The package export surface shows an engineering focus on deterministic capture, parallel/distributed rendering, font localization, media extraction, cancellation, process ownership, cache lifecycle, GPU parity and render observability. These need to be traced into implementation and tests before adoption.
- The full core package manifest is 1,603 lines; it was fetched but requires a dedicated dependency/export review. Do not treat a manifest fetch as review of every exported implementation.

### Remotion
- `packages/renderer/src/render-media.ts` — 1,223-line render entry/orchestrator. It validates codec/bitrate/pixel-format settings, resolves concurrency, prepares a working directory, probes shared-memory support, manages cancellation, reports progress and coordinates frame rendering/FFmpeg stitching.
- `packages/renderer/src/render-frames.ts` — frame capture implementation fetched; detailed line-by-line pass pending.
- `packages/renderer/src/get-concurrency.ts` — default concurrency is bounded to max(1, min(8, CPU count / 2)); explicit numeric or percentage settings are validated against available CPU count.
- `packages/core/src/Composition.tsx` — typed React composition registration, metadata calculation, lazy component loading and separate Studio/render environment paths.
- `packages/licensing/src/index.ts` — exposes usage registration and usage-query APIs; licensing is an active product subsystem, not a simple static licence header.
- `packages/renderer/package.json` — renderer is version 4.0.551, has its own package licence file, React peer dependencies and platform-specific native compositor optional dependencies.
- Remotion's render pipeline is not just screenshot capture followed by a single FFmpeg command: it has frame scheduling, browser lifecycle, parallel encoding, optional shared-memory capture, asset downloading, audio and muxing. A full adoption decision must include the native compositor and licence dependencies.

## Next targeted work

- HyperFrames: trace `packages/core/src` composition/timeline model; `packages/engine` runtime and browser contracts; `packages/producer/src/services/renderOrchestrator.ts`, `frameCapture.ts`, `compileProject.ts`; CLI render/snapshot commands; FFmpeg/media paths; representative tests and CI workflows.
- Remotion: inspect complete `render-media.ts` and `render-frames.ts` in line chunks; browser pool/FrameManager; bundle pipeline; audio mixing and FFmpeg stitch; native compositor; tests and exact licence documents.
- Finish full source and test coverage for the five smaller repositories before marking any one complete.


## Additional source inspection — second pass (2026-12-27)

### Newly inspected files and exact blob SHAs

| Repository | File | Blob SHA | Review result |
|---|---|---|---|
| Claude Animation Skills | `skills/zach-d-films/SKILL.md` | `3cf0a282eec535267e018696520bf0cf5523acae` | Concrete 9:16 Three.js shot workflow; procedural characters/props; per-shot update function; deterministic time requirement; still review before full render; browser capture and FFmpeg delivery. |
| Claude Animation Skills | `kit/anim.py` | `5f664fd31ad8c8d974b8d0d3fcfbd85a795c4fd5` | Shared helper materializes HTML templates, fonts and GSAP/Three assets; invokes pinned HyperFrames CLI 0.8.34; snapshot/contact-sheet and FFmpeg helpers. |
| Claude Animation Skills | `kit/words.py` | `879268230292d50eabe894c452416c7feb932328` | Local Parakeet/sherpa-onnx word recognition; script respelling aligns recognized words and interpolates missing timestamps. Script normalization is ASCII-only, so multilingual/Hindi alignment needs explicit testing before reuse. |
| Claude Animated Shorts | `templates/bridge/Bridge.tsx` | `a487a69d7e16c1bbac226473f410887e43101240` | Remotion frame-driven world; Three.js; React Three Fiber; custom ink, thin-lens DOF, bloom, tone mapping and grade. Effects have explicit order and output-resolution scaling. |
| Claude Animated Shorts | `templates/bridge/lights.ts` | `524e477afd5abec7853028a4565c164a78503b73` | Explicit day/golden-hour lighting presets cover camera-relative sun, colour/shadow response, sky, fog, ground and character tint. Lighting is authored as a scene system, not a generic post-effect. |
| Manim | `manimlib/scene/scene.py` | `2c9b98092e6d608ef27177789ab3e9a98d5ea603` | Scene owns camera, file writer, mobject graph and time; frame update advances mobjects then captures; fixed random seeds are set at scene initialization. Interactive window timing remains distinct from offline deterministic capture. |
| MCP for Blender | `src/blender_mcp/safe_mode.py` | `5a7ca0d668ac04439db35b4f228d0fe1ba3b2e4c` | Opt-in AST validator is explicitly not a sandbox; raw socket path remains arbitrary code execution. Safe mode protects only MCP dispatch and must not be treated as a production security boundary. |
| MCP for Blender | `pyproject.toml` | `ca9d9e86f9b319f0e9ea942675821ce98f3f6e97` | Python >=3.10; MCP and httpx dependencies; GPL-3.0-or-later project licence. |
| HyperFrames | `packages/producer/src/services/renderOrchestrator.ts` | `200e79d41c7a6377f060a64542ea6c5363ad913c` | 300 KB orchestration module documents six-stage compile/probe, video extraction, audio, capture, encode and assemble pipeline; tracks child resources in try/finally and records per-stage performance/diagnostics. Needs decomposition into stage implementations and tests; not line-by-line audited yet. |
| HyperFrames | `packages/producer/src/services/frameCapture.ts` | `341c5823a57f86f683d41a035aaceaee25acf896` | Producer re-exports capture lifecycle and metrics from engine package; actual implementation lives under engine and remains to be traced. |
| HyperFrames | `packages/producer/src/services/compileProject.ts` | `45be5266ec6a9462211f0cb1a9e5b1e9da1fb06a` | Compile-only API creates a synthetic 30fps MP4 job and calls compile stage with abort checkpoints, fail-closed font fetch and system-font capture disabled. |
| Remotion | `packages/renderer/src/get-concurrency.ts` | `5336a5c92efab7a8d1fa10c7b837dfe6324ab52e` | Default concurrency is round(min(8,max(1,CPU/2))); explicit values/percentages are bounded by CPU count. This is a starting heuristic, not a substitute for MOTION memory-based measurements. |
| Remotion | `packages/core/src/Composition.tsx` | `f04d7b63ff67f3828af1c0ea28e067f5dfbe87a1` | Typed composition registration supports lazy components, schemas, metadata calculation and environment-aware registration. |

### Findings that change the evaluation

1. The Claude Animation Skills examples are unusually concrete: the 3D explainer workflow defines shot boundaries, procedural assets, keyframe helpers, camera constraints, caption-safe regions, still-frame review and final encode. Its per-frame update guidance reinforces that scenes must be seekable and independent of render order.
2. The Claude Animated Shorts example is a complete authored visual language: world geometry/material batching, per-shot lighting, camera/DOF, outlines and colour grade. It is a high-value style/implementation reference, but the bundled world/asset and rendering cost need independent evaluation.
3. The HyperFrames producer orchestrator is substantially larger than a thin browser screenshot wrapper. Its stage lifecycle, process cleanup, diagnostics, media extraction, parallel capture and encoding require a subsystem audit before any adoption decision. The 300 KB orchestrator must be split into focused line-range reviews.
4. Remotion's concurrency heuristic is CPU-based. MOTION must benchmark actual memory/CPU/GPU pressure and use measured safe concurrency rather than copy this default.
5. Blender MCP safe mode is opt-in and explicitly does not sandbox Blender or its socket interface. It is unsuitable as a security boundary for untrusted production workloads.
6. Manim's scene model has an explicit time/frame writer and deterministic seed, but it is a specialist authoring model with its own camera and mobject lifecycle. Adapter feasibility and typography still need testing.
7. The local word-timing path has a potential multilingual limitation: script matching strips non-ASCII characters. Hindi/Devanagari alignment must be tested or replaced before reuse.

### Repository path validation notes

Some anticipated paths from the initial inventory were not present at the pinned branch paths (for example a guessed builder inside the zach-d-films skill and guessed audio/STYLE_BIBLE paths under templates/bridge). Those paths are not counted as inspected. Future review must enumerate the actual tree and fetch exact paths before recording coverage.

### Updated remaining work

- Claude Animation Skills: enumerate and inspect actual per-skill builders, stick-figure engine, setup scripts, manifests and tests; do not infer missing files from conventional names.
- Claude Animated Shorts: enumerate actual bridge files; inspect story, cast, world, paint, shade, audio, scripts, asset manifests and tests.
- HyperFrames: inspect engine frame-capture implementation, all render stages, browser/BeginFrame session lifecycle, FFmpeg encode/assembly, distributed render and representative tests/CI.
- Remotion: inspect renderer frame scheduling, browser pool/FrameManager, bundler, audio/mux, native compositor, tests and exact package licence terms.
- Three.js: inspect WebGL/WebGPU renderers, animation, materials, loaders, postprocessing and relevant tests.
- Manim, REA Video and MCP for Blender: inspect remaining modules and tests; current entries above are partial.
- Keep audit status "in progress" until the file-coverage matrix and tests substantiate completion.


## Additional source inspection — third pass (2026-12-27)

### Newly inspected implementation files and exact blob SHAs

| Repository | File | Blob SHA | Review result |
|---|---|---|---|
| HyperFrames | `packages/engine/src/services/frameCapture.ts` | `d41a0b228347669c6e086fda14340d873c665106` | Puppeteer capture uses the `window.__hf` seek protocol; prefers Chrome BeginFrame and falls back to Page.captureScreenshot. Includes browser leasing, GPU/WebGPU checks, page responsiveness, motion blur and capture diagnostics. This is a large 301 KB module; only its architecture/import surface was sampled, not line-by-line audited. |
| HyperFrames | `packages/producer/src/services/render/stages/captureStage.ts` | `bed0054cb03963be28f5a34d174123a8b1c74d87` | SDR disk capture supports sequential or multi-worker capture, adaptive retry, missing-frame detection and transient browser recovery. Contains a noted dependency cycle back into renderOrchestrator. |
| HyperFrames | `packages/producer/src/services/render/stages/encodeStage.ts` | `89001a07c665098c38eea400d34bad397508ae2b` | Supports PNG sequence, GIF palette encoding and MP4/WebM/MOV frame encoding; chunked concat and encode-while-capturing paths; streaming path may skip this stage. |
| HyperFrames | `packages/producer/src/services/render/stages/assembleStage.ts` | `97973bfa6348c84d2b0b0abb5d94a27a960bda00` | Separate final audio mux/faststart or HLS packaging stage; audio peak guarding and frame-exact delivery handling. |
| HyperFrames | `packages/producer/src/services/render/stages/audioStage.ts` | `39161223d3d2868d431c4a5e106af0023d9321cc` | Mixes composition audio against exact frame count/fps, uses FFmpeg, handles scratch cleanup and delivery peak limiting; no-audio path avoids unnecessary FFmpeg call. |
| Remotion | `packages/renderer/src/render-frames.ts` | `9dfcde2c8f20930fdc3e0f029ab060145ba479c3` | Frame scheduler uses browser/server reuse, bounded pool, explicit frame ranges, frame retry on target close, browser crash replacement, cancellation and progress callbacks. This is a 25 KB file; detailed control-flow review remains. |
| REA Video | `README.md` | `88ecec85cacfbb14e00b0481949d282e26fa075a` | Positions itself as shot-by-shot reverse engineering and remake planning, outputs VIDEO.md; requires FFmpeg and Python 3.10+. It is an analysis/planning tool, not a render engine. |

### New architecture conclusions

- HyperFrames has a compelling deterministic capture foundation: `window.__hf` seek protocol plus Chrome BeginFrame. It also has fallback screenshot capture, browser leasing, adaptive worker retry and distinct audio/encode/assemble stages. This is a serious candidate for browser-native motion/3D scenes, but its very large engine modules, dependency cycles and capture complexity create a meaningful adoption and maintenance cost.
- HyperFrames can encode while capturing and can fall back to a later encode path. This could reduce disk I/O and wall time, but the streaming path must be benchmarked for reliability and memory before use.
- Remotion's frame renderer has a robust control plane (bounded pool, browser reuse, cancellation, crash replacement, retries and progress). It remains a candidate for React-authored compositions, but no evidence yet shows it beats HyperFrames on MOTION's scene workload.
- The strongest lesson is not to import either full renderer. MOTION should adopt a small engine-neutral scene contract and benchmark a narrow adapter. Keep the existing FFmpeg output contract until measured evidence says otherwise.
- REA Video's role remains pre-production: shot decomposition and reference analysis can inform AI Director planning, but it should not be placed in the hot render path.

### Important audit limitations

- The HyperFrames frameCapture and renderOrchestrator modules are unusually large (approximately 300 KB each). Import surfaces and key stages have been sampled; a full source audit requires targeted line-range reviews and test mapping. Do not label these files fully reviewed yet.
- Remotion render-frames was inspected at the module entry/import and core types level; its full control flow and associated browser pool/server lifecycle still require targeted review.
- Three.js branch is `dev`, not `main`; initial guessed refs using `main` returned 404 and were not treated as source evidence. Re-fetch using the actual branch and exact file paths.
- REA Video's README was inspected; CLI and analysis pipeline modules remain pending.
- Audit completion still requires tests/CI, dependency and licence verification, and prototype benchmarks. Inventory counts are not code-review coverage.
