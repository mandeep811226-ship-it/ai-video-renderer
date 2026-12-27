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


## Additional source inspection — fourth pass (2026-12-27)

| Repository | File | Blob SHA | Findings |
|---|---|---|---|
| Three.js | `src/renderers/WebGLRenderer.js` | `868713fe5bafc82db4f2bcd22af88d777d95baff` | WebGL2 renderer is a substantial subsystem composed of explicit managers for attributes, backgrounds, bindings, capabilities, clipping, environments, geometry, morph targets, output, programs, render lists/states, shadows, textures and uniforms. This is evidence for using Three.js as a scene adapter/library, not importing it as a video pipeline. |
| Three.js | `src/animation/AnimationMixer.js` | `20581b4b4f740d60b62fd1df457c86e2f66c5349` | AnimationMixer caches actions and property bindings, reference-counts active bindings, and restores original state on deactivation. Any adapter must explicitly stop/uncache actions and dispose scene resources between jobs to avoid retained memory. |
| Three.js | `examples/jsm/loaders/GLTFLoader.js` | `c02f06a7ef5971d48ac07214c1a1230c4e29b901` | GLTFLoader supports skeletal/morph animation, cameras, lights, physical materials, and compression/texture extensions. It also documents ImageBitmap lifecycle/disposal requirements. Asset pipeline should validate and dispose loaded assets. |
| Remotion | `packages/renderer/src/get-concurrency.ts` | `5336a5c92efab7a8d1fa10c7b837dfe6324ab52e` | Default concurrency is half detected CPUs, clamped to 1–8; explicit concurrency is bounded by CPU count. This is CPU-derived, not memory/GPU-aware, so MOTION must measure and cap concurrency for its actual scene types. |
| Remotion | `packages/renderer/src/pool.ts` | `e891d1f3de6d3bd7d22dfa6a6661b7fc17477b59` | Small FIFO page-resource pool; closed pages are not returned. The broader renderer handles crash replacement and retry. Pool is a useful simple concept, not an architecture to copy wholesale. |
| Remotion | `packages/renderer/src/render-media.ts` | `1b5b4d0ae6c7787415726bf33704bf3ec7eead9d` | Main media pipeline combines frame rendering, FFmpeg stitching, progress, cancellation, shared-memory capture, audio, asset downloads, and licensing internals. Licence enforcement is part of runtime architecture, not merely a package metadata footnote; terms must be reviewed before any dependency decision. |
| REA Video | `AGENTS.md` | `48fef4a593611520ed7fb4ed90be4500bbc237c6` | Repository separates agent skill, CLI/analysis logic, capabilities, integrations, docs and evaluation. Tests and eval fixtures are intentionally local/ignored; public repo alone does not expose full test/eval coverage. CLI expects Python 3.10+ and FFmpeg. |
| MCP for Blender | `README.md` | `83576526bcdcf1535cef432baa02b2676a11ba19` | Current README describes a Blender addon socket server plus MCP server, direct Python execution, visual verification, external asset/model providers and video services. README declares GPLv3. This is a control/authoring bridge with external service and security implications, not a self-contained render backend. |

### Refined architecture decisions

- Three.js is the strongest browser-side 3D building block in this audit: WebGL2 renderer, glTF asset loading, animation mixing, materials, lights and postprocessing ecosystem. Build a bounded Three.js adapter only if the prototype demonstrates higher semantic/visual quality at acceptable render cost.
- Treat each render job as a fresh isolated scene lifecycle: deterministic frame/time stepping, stop actions, uncache mixers, dispose geometries/materials/textures/render targets, close browser/context, and verify no retained worker/page state.
- GLB/glTF should be the preferred interchange format for reusable authored assets, subject to asset provenance, compression, size limits and loader compatibility. Do not let AI Director invent unverified asset URLs or assume every GLB is safe/valid.
- Remotion's CPU-only concurrency default is not suitable as MOTION's final policy. Use benchmarked per-engine limits based on peak RSS, GPU availability, frame dimensions and concurrent browser count.
- Remotion licensing must be treated as a blocker until the current commercial terms and applicable deployment/use case are reviewed. The source imports licensing internals; do not assume the repository's open-source visibility implies unrestricted production use.
- MCP for Blender is currently excluded from the production hot path. It may assist offline asset authoring/prototyping, but GPLv3, direct code execution, external APIs and live Blender process requirements need isolation and a separate licence/security decision.
- REA Video's evaluation set is not fully available in the public source tree, so its quality claims cannot be independently reproduced from this repository alone. Treat it as optional reference-analysis inspiration until we have a representative local benchmark set.

### Pending work after this pass

- Inspect Three.js WebGPU renderer and postprocessing examples, plus relevant tests and package/dependency versions.
- Inspect Remotion browser lifecycle, server/bundler, audio/mux, cancellation, tests, and exact current licence terms.
- Inspect REA Video `rea_video/` modules and CLI, plus capabilities and schema validation.
- Inspect MCP for Blender `server.py`, addon socket dispatch, safe-mode validation, process lifecycle and dependency/licence split.
- Complete remaining Claude Animation Skills and Claude Animated Shorts module/test/asset reviews.
- No repository in this table should be called fully audited; these are targeted source inspections, not exhaustive line-by-line reviews.


## Additional source inspection — fifth pass (2026-12-27)

| Repository | File | Blob SHA | Findings |
|---|---|---|---|
| Three.js | `src/renderers/webgpu/WebGPURenderer.js` | `5c36491866b8aa0c32599c85253d1b93ec0083c3` | WebGPURenderer is an asynchronous renderer with a WebGPU backend and WebGL2 fallback. Initialization must complete before direct rendering; fallback should be surfaced in telemetry rather than silently assumed to be equivalent. It can use half-float output for quality, with unsigned-byte output trading quality for memory/bandwidth. |
| Three.js | `src/renderers/webgpu/WebGPUBackend.js` | `57611b97d44cf5894a10e5342ba5b6ba94632fed` | Backend has separate capability, pipeline, texture, binding, attribute and WGSL node-building subsystems. The source is a substantial GPU backend, not a simple drop-in speed flag. GPU availability, initialization, device limits and compatibility mode need explicit handling. |
| Three.js | `examples/jsm/postprocessing/EffectComposer.js` | `0cb7d729f8fae1583328535f2de45610afb08a84` | Legacy EffectComposer manages an ordered render-pass chain and ping-pong render targets, and is WebGLRenderer-only. Current docs direct modern screen-space effects to WebGPURenderer with RenderPipeline. Do not mix old WebGL-only passes into a WebGPU adapter without checking compatibility. |
| Three.js | `examples/jsm/postprocessing/UnrealBloomPass.js` | `ab847c27366d8b5d4e6437b2837e6d1e535a45b2` | Bloom uses a bright-pass and five-level mip chain with horizontal/vertical blur targets. This is multiple intermediate render targets and bandwidth; effects need per-scene budgets and should be disabled where they do not improve subject/action clarity. |
| REA Video | `rea_video/cli.py` | `c8144bbb35b49f1fc6a8e61a4622440a2f53f8bb` | CLI exposes decomposition, survey and review-oriented flows; supports optional VLM, OCR, ASR, stems, speaker detection and shot-level uncertainty. It explicitly marks shots not inspected by an image model as unconfirmed. Good principle for MOTION QA: preserve uncertainty and require human/vision verification rather than claim certainty from weak signals. |
| REA Video | `pyproject.toml` | `f5e77dcda12c54ba4a1af8d6018df585ccb1cf1a` | Apache-2.0 package; Python >=3.10; core dependencies include OpenCV, Pillow, PyYAML, videomd and onnxruntime; optional OCR and ASR add substantial model/runtime dependencies. Avoid putting this stack in the render hot path. |
| MCP for Blender | `src/blender_mcp/server.py` | `5801a804b653dc2d0b55d8a730f5565ca4315b6e` | MCP server connects to a local Blender addon via TCP socket; uses a serializing lock to prevent interleaved request/response traffic, bounded connect/response timeouts and addon handshake/version checks. Server includes direct script execution and telemetry/consent components. The socket/Blender main-thread model introduces a separate process and operational dependency; it is not a stateless batch renderer. |

### Additional conclusions

- WebGPU is worth prototyping, but not as a guaranteed speed improvement. The Three.js renderer can fall back to WebGL2; MOTION must record the selected backend, GPU/device capabilities, init time, frame time, output precision and fallback reason for every benchmark run.
- A WebGPU implementation is a larger engineering commitment than a renderer constructor change. It has a separate backend and shader-node/pipeline ecosystem. Start with a feature-limited scene prototype and deterministic frame capture, then compare against WebGL2.
- Avoid defaulting to bloom/DOF/post effects. Multi-pass effects consume render targets and memory bandwidth. First benchmark clean physically lit scenes; add effects only where blinded visual review shows improvement.
- REA Video's uncertainty handling is a reusable QA idea: every automated scene judgement should carry confidence and unresolved status. A low-confidence visual match must not be promoted to a pass.
- REA Video's VLM/OCR/ASR and source-separation dependencies are optional but materially increase installation/model footprint. If used, run it as an offline analysis job, not on every render.
- MCP for Blender's socket bridge has useful serialization and timeout controls, but it still depends on a live Blender process and can execute authored code. Keep it isolated from untrusted job inputs and outside production rendering until security and licensing are resolved.

### Remaining audit items

- Three.js: inspect WebGPU RenderPipeline and tests, renderer disposal/device-loss paths, WebGL2/WebGPU parity and relevant example tests.
- REA Video: inspect `pipeline.py`, shot detection, media/audio, VLM/OCR/ASR adapters, capability validation and CLI tests. Confirm public test visibility limitation.
- MCP for Blender: inspect addon socket server and dispatch, generation/render paths, safe-mode boundary, package licence files and test coverage. README says GPLv3; pyproject and all distribution files must be reconciled before reuse.
- Remotion: browser launch/reuse/cleanup, bundler/server, audio and FFmpeg stitching, tests and current commercial terms remain open.
- HyperFrames: capture module line-range review, browser process management, distributed workers, tests/CI and dependency cycle remediation remain open.
- Claude Animation Skills / Claude Animated Shorts / Manim: complete targeted test, asset, licence and lifecycle review.
- Audit remains in progress; source sampling is not exhaustive review, and no engine is selected.


## Additional source inspection — sixth pass (2026-12-27)

| Repository | File | Blob SHA | Findings |
|---|---|---|---|
| HyperFrames | `packages/engine/src/services/browserManager.ts` | `e3c8be546d61ae433c7731637abe03e2cdfb7baf` | Browser manager resolves Chrome, configures launch environment/sandbox/network restrictions, probes hardware WebGL, and uses pooled browser leases. It distinguishes software WebGL implementations and has GPU probe timeout handling. This is materially more operationally mature than a bare Puppeteer launch, but host-specific GPU and sandbox branches increase support surface. |
| HyperFrames | `packages/engine/src/services/browserLeasePool.ts` | `f2e37af5fd1342a42fd29905cc1c07985447783c` | Browser leases are keyed by a launch fingerprint including executable, args, timeouts, capture mode and network profile. Refcounts, abortable acquisition, drain/close and force-close handling reduce accidental browser teardown and leaks. This is a strong reusable lifecycle pattern. |
| HyperFrames | `packages/engine/src/services/beginFramePlatform.ts` | `3a90242071e3fa549180a1a6bdcf3b80377afab0` | BeginFrame is enabled on Linux and conditionally on Windows; other platforms require a different capture path. MOTION CI should pin Linux Chromium and explicitly test fallback behavior rather than assume BeginFrame universally works. |
| HyperFrames | `packages/producer/src/services/render/stages/captureStage.ts` | `bed0054cb03963be28f5a34d174123a8b1c74d87` | Capture stage supports sequential capture, multi-worker adaptive retry, fresh-session recovery from first missing frame, progress reporting and capture attempt metrics. It documents a dependency cycle where the stage imports adaptive retry helpers from the orchestrator; this remains a maintainability concern. |
| Remotion | `packages/renderer/src/pool.ts` | `e891d1f3de6d3bd7d22dfa6a6661b7fc17477b59` | Simple FIFO page pool hands free browser pages to waiters and avoids returning closed pages. This is only one layer of scheduling; browser crash replacement and frame retry live in the higher-level render loop. |
| Remotion | `packages/renderer/src/prepare-server.ts` | `f524c9ab0721f0cbc9133df8c41d656bc178ac85` | Prepares local or remote bundle serving, download maps, source maps, compositor and cleanup. It closes resources and cleans temporary download maps on server shutdown, with cleanup on startup failure. The renderer lifecycle includes asset-serving and compositor resources, not just page rendering. |
| Remotion | `packages/renderer/src/preprocess-audio-track.ts` | `c117e6025366a8f7c530e533b6b07afc05a57dc1` | Audio is preprocessed as part of the renderer pipeline; audio asset preparation is a distinct stage from frame capture and final mux. Further line-level review is still required before adopting its exact strategy. |
| Remotion | `packages/renderer/src/stitch-frames-to-video.ts` | `89ab6e699284ff4619fcb90b57fc8126e2c1ee7f` | Stitching has explicit codec, pixel format, hardware acceleration, audio, cancellation, bitrate, metadata and output options. It wraps FFmpeg delivery as a configurable stage. This overlaps with MOTION's existing FFmpeg layer; reuse should be limited to validated ideas rather than wholesale adoption. |
| REA Video | `rea_video/pipeline.py` | `6e891775856ba8ccb23d007bc5933dc5926ab77b` | End-to-end analysis combines source hashing, shot-level features, audio, OCR, face/entity tracking, motion, optional VLM and report/plan generation. VLM calls are budgeted and prioritised toward uncertain shots rather than simply processing the first N. This is an analysis/forensics pipeline, not a rendering engine. |
| REA Video | `rea_video/shots.py` | `642126accc955671d5f4daa0863027be7dec246a` | Shot detection combines thumbnail colour-histogram distance and pixel difference, with adaptive local thresholds and explicit fade/dissolve/wipe handling. It tracks actual per-frame PTS for variable-frame-rate footage and distinguishes short shots/jump cuts. Useful for post-render scene-boundary and transition QA, but not a substitute for semantic scene planning. |
| Blender MCP | `src/blender_mcp/renderboy.py` | `18ca26763cc890541d08b3f03123af85175c3b32` | RenderBoy integration submits cloud Cycles jobs with idempotency keys, resumable handles, spend/GPU limits and polling. It is a third-party paid cloud dependency, not local Blender batch rendering; exclude from MOTION core unless cost, data handling and provider terms are separately approved. |
| Blender MCP | `src/blender_mcp/blender_scripts.py` | `5ff22b3648a47c7d79d6229e6d7737f0b218c643` | Observation tools are generated as Python scripts and executed inside Blender through `execute_code`, with JSON arguments and a result marker. This confirms that the integration is a code-execution bridge and reinforces the requirement to keep it isolated from untrusted user/job content. |

### Additional conclusions

- HyperFrames is currently the strongest browser-capture reference for MOTION: deterministic BeginFrame capture, browser leases, adaptive recovery and explicit GPU/sandbox diagnostics. It is still a large, complex framework; benchmark a narrow adapter, not a wholesale migration.
- HyperFrames' BeginFrame platform support is not universal. Our first benchmark target should be Linux CI with pinned Chromium and bundled fonts; fallback capture must be reported and scored separately.
- Remotion offers a cohesive rendering control plane, asset-serving/compositor lifecycle and configurable FFmpeg delivery. It remains a candidate, but no evidence yet proves it outperforms our current renderer or HyperFrames for our scenes.
- REA Video can inform QA tooling: shot boundaries, transition classification, actual PTS handling, uncertain-shot prioritisation and source provenance. Its large CV/ASR/VLM stack should stay offline and optional.
- Blender MCP is useful for interactive authoring/inspection and may inform a separate Blender batch adapter. Its RenderBoy cloud feature is out of scope for the core design because it introduces paid external GPU infrastructure and separate data/cost considerations.

### Remaining audit items

- HyperFrames: inspect capture lifecycle's remaining implementation sections, streaming encode gate, worker distribution, test fixtures/CI and dependency-cycle boundaries.
- Remotion: inspect browser creation/reuse, frame manager and retry tests, FFmpeg audio mux, licensing terms in current docs/package metadata and test matrix.
- REA Video: inspect VLM/OCR/ASR adapter boundaries, `tests/` inventory and representative tests; determine which dependencies are truly required for a minimal offline analysis mode.
- Blender MCP: inspect bundled addon socket listener/dispatch, safe-mode invocation coverage, test inventory and exact scope of `LICENSE` versus `LICENSE-MIT`.
- Other repositories: finish targeted lifecycle, asset provenance, tests and licence checks for Claude Animation Skills, Claude Animated Shorts, Manim and candidate alternatives.
- No engine has been selected; no production code has been changed.


## Additional source inspection — seventh pass (2026-12-27)

| Repository | File | Blob SHA | Findings |
|---|---|---|---|
| Blender MCP | `src/blender_mcp/bundled/addon.py` | `e19ab5c8a3aacc969d3842f392daf100cfc74600` | The bundled Blender addon explicitly carries `SPDX-License-Identifier: GPL-3.0-or-later`. This is the actual code packaged for Blender, not merely a wrapper package. The root `LICENSE-MIT` clarifies MIT applies only through v2.3.4 / commit `6105436`; v2.4.0 onward is GPL-3.0-or-later. Current code reuse therefore requires GPL-compatible distribution decisions; do not assume MIT permission from the presence of `LICENSE-MIT`. |
| Blender MCP | `pyproject.toml` | `ca9d9e86f9b319f0e9ea942675821ce98f3f6e97` | Package metadata independently declares GPL-3.0-or-later and includes both historical MIT and current GPL licence files. |
| Blender MCP | `tests/` inventory | multiple file SHAs listed in GitHub tree | Tests cover addon startup/compatibility, connection/socket threading, safe mode, image-input security, generation, scene snapshots/animation, cloud rendering and tool schemas. This is a substantial integration test suite, but it does not change the GPL restriction or make the MCP server a hardened execution sandbox. |
| Manim | `manimlib/camera/camera.py` | `cc4cb8d9ce350cf057394fcaad547723d9914306` | Current camera uses wgpu and includes a pipelined `FrameStream`: GPU texture copy is requested while the next frame is drawn, and a prior frame is read/written on a later step. It explicitly accounts for 256-byte row alignment and allocates multiple readback buffers; 4K buffers are large. This is a useful asynchronous readback pattern, but not a drop-in video encoder. |
| Manim | `manimlib/camera/camera_frame.py` | `49c67a65253b4f28ee2f02c52ebb0788f68a416f` | Camera frame is itself an animatable mobject; orientation and field of view are interpolated as scene state and converted to view matrices. This is a strong conceptual pattern for deterministic camera choreography. |
| Three.js | `src/renderers/webgpu/WebGPURenderer.js` | `5c36491866b8aa0c32599c85253d1b93ec0083c3` | WebGPURenderer selects WebGPU when supported and otherwise falls back to WebGL2; initialization is asynchronous and must complete before direct render calls. Device limits can trigger fallback. Benchmarks must record the actual selected backend and initialization time. |
| Claude Animated Shorts | `templates/bridge/world.ts` | `8a1a433902f6e39a8ca01e1b1f5f4c1f3ca5cfdf` | The sample world is a coherent authored environment (bridge, river, town, park, sky, water, foliage, props and cast), with story-physics-driven geometry. GLTF assets are loaded as a kit; failed asset loads are silently converted to null and filtered, which can degrade the scene without a hard error. MOTION should surface missing asset fallbacks in manifests/QA rather than silently omit required props. |
| Claude Animated Shorts | `templates/bridge/paint.ts` | `2634aa20663299b3c2fdee4d2094ef5c9c0f50be` | Procedural cached canvas textures and seeded variation add surface detail and reduce repetitive tiling. Deterministic per-key pseudo-randomness is a reusable way to make generated materials repeatable. |
| Claude Animated Shorts | `templates/bridge/shade.ts` | `2866d9abda2334cac511807219a67979f7ad7d7a` | Stylized two-tone shading integrates shadow visibility, sun direction, sky response, bounce and saturation at the material-lighting level. It modifies Three.js shader chunks and asserts an expected shader snippet, which is powerful but version-sensitive; any equivalent MOTION adapter needs pinned Three.js and shader regression tests. |
| Claude Animation Skills | `kit/words.py` | `879268230292d50eabe894c452416c7feb932328` | Local Parakeet/sherpa-onnx word timing is aligned back to a supplied script with sequence matching; missing words receive interpolated timestamps. Normalization is ASCII-only (`a-z0-9`), so Devanagari/Hindi script alignment is not established. Hindi narration needs a separate multilingual alignment test or another aligner. |
| Claude Animation Skills | `kit/anim.py` | `5f664fd31ad8c8d974b8d0d3fcfbd85a795c4fd5` | Builder helper pins HyperFrames CLI 0.8.34, creates 1080x1920/30fps work folders, copies fonts/GSAP/Three assets and invokes npx. This is a practical lightweight authoring workflow, but external npx resolution and runtime dependency downloads are unsuitable for reproducible production unless pinned, cached and integrity-checked. |

### Additional conclusions

- Blender MCP's current code is GPL-3.0-or-later; the MIT file is explicitly historical. Exclude direct code reuse from MOTION unless a qualified licence review approves the distribution model. A clean-room protocol-level integration or Blender's own scripting interface is a separate option.
- Manim's GPU readback pipeline and camera-as-animatable-state are useful patterns for a specialist technical-diagram engine. It remains a narrow engine, not a general cinematic scene system.
- Three.js WebGPU fallback is convenient but can conceal backend changes. Capture actual backend and GPU renderer in every benchmark manifest; compare WebGPU and WebGL2 independently.
- The animated-shorts example demonstrates that strong visual quality comes from authored environments, props, materials, lighting and story-driven motion—not from post effects alone. Its asset loader currently suppresses individual asset errors, so MOTION must improve fallback visibility.
- Hindi/Devanagari word alignment is a real product requirement, not an optional typography detail. The reviewed skill's ASCII normalization is insufficient evidence for Hindi support.

### Remaining audit items

- Complete HyperFrames frame-capture implementation, streaming encode and distributed worker control paths; inventory representative tests and CI/browser setup.
- Complete Remotion browser pool/frame manager and mux/audio implementation; inspect `LICENSE.md` and package-specific licensing/terms before considering use.
- Inspect REA Video tests under its actual repository layout (the guessed `tests/` root does not exist); enumerate root and package scripts and inspect relevant test fixtures.
- Finish Claude Animation Skills builder/skill inventory and Claude Animated Shorts test/dependency inventory.
- Inspect Manim GPU pipeline, writer/encoder and tests beyond the camera surface.
- No production code changed; engine choice remains open.


## Render orchestration, licensing and QA audit — eighth pass (2026-12-27)

| Repository | File | Blob SHA | Findings |
|---|---|---|---|
| HyperFrames | `packages/producer/src/services/render/stages/captureStreamingStage.ts` | `b256bdc9dcbe3a6804cf31b7be724c76139da737` | Streaming encode fuses capture and FFmpeg encoding, sending frame buffers directly to encoder stdin to avoid disk writes. It is gated off for PNG sequences, distributed jobs and some calibrated parallel paths; failed encoder startup can fall back to disk capture. A no-frame-progress watchdog is designed to fail stalled capture before long CDP timeouts. Streaming is therefore a conditional optimization, not the universal path. |
| HyperFrames | `packages/producer/src/services/render/stages/captureStage.ts` | `bed0054cb03963be28f5a34d174123a8b1c74d87` | SDR capture supports sequential and parallel modes, adaptive retry, missing-frame detection and fresh-session resume after transient browser failure. The stage imports retry helpers from `renderOrchestrator.ts`, which imports the stage, creating an acknowledged module cycle. |
| HyperFrames | `packages/producer/src/services/render/stages/encodeStage.ts` | `89001a07c665098c38eea400d34bad397508ae2b` | PNG sequence, two-pass GIF palette encoding and MP4/WebM/MOV encoding have distinct paths. Chunked concat is optional; if streaming encode already produced video, the stage is skipped. |
| HyperFrames | `packages/producer/src/services/render/stages/assembleStage.ts` | `97973bfa6348c84d2b0b0abb5d94a27a960bda00` | Final assembly muxes audio or applies MP4 faststart; HLS is separately packaged. Audio normalization and frame-exact AAC handling occur before packaging. |
| HyperFrames | `packages/producer/src/services/render/stages/audioStage.ts` | `39161223d3d2868d431c4a5e106af0023d9321cc` | Audio mixing is skipped when no tracks exist; otherwise it has explicit failure diagnostics, scratch cleanup, delivery-peak limiting and phase timings. |
| HyperFrames | `packages/engine/src/services/browserLeasePool.ts` | `f2e37af5fd1342a42fd29905cc1c07985447783c` | Browser leases are keyed by launch fingerprint, reference-counted and abort-aware; drain/close has a bounded force-close path. This is a strong lifecycle pattern to study, but adopting it wholesale would bring substantial complexity. |
| HyperFrames | `packages/engine/src/services/frameCapture.ts` | `d41a0b228347669c6e086fda14340d873c665106` | Capture uses Puppeteer and a deterministic `window.__hf` seek protocol, preferring Chrome BeginFrame where supported and screenshot fallback elsewhere. The 300 KB implementation is split into focused modules for browser management, screenshot, draw-element, motion blur, risk-frame planning and diagnostics. This file was inspected at its import/architecture surface, not line-by-line. |
| HyperFrames | `packages/engine/src/services/beginFramePlatform.ts` | `3a90242071e3fa549180a1a6bdcf3b80377afab0` | BeginFrame is selected on Linux and on Windows only when the Windows capability flag is enabled; other platforms use fallback. Benchmark records must include capture mode. |
| Remotion | `packages/renderer/src/render-frames.ts` | `9dfcde2c8f20930fdc3e0f029ab060145ba479c3` | Frame rendering uses bounded concurrency, page/browser reuse, frame ranges, cancellation, progress and retry handling for target-close/browser-crash failures. This is a robust reference for control-plane behavior, not proof of better visual quality or speed. |
| Remotion | `packages/renderer/src/stitch-frames-to-video.ts` | `89ab6e699284ff4619fcb90b57fc8126e2c1ee7f` | Final media stitching has codec/pixel-format validation, audio mux, hardware-acceleration probing, metadata and cancellation controls. It is a separate delivery subsystem from frame capture. |
| Remotion | `LICENSE.md` | `b0ad889f2b3eaee020de507ca6e98f1f1b664c9d` | Current repository licence is a custom eligibility-based licence, not a conventional permissive OSI licence. Individuals and qualifying organisations (including for-profit organisations up to three employees) may create commercial videos; larger for-profit organisations require a Company License. It prohibits copying/modifying Remotion code to sell, rent, license, relicense or sublicense a derivative of Remotion. MOTION must verify its legal entity/team eligibility and the current terms before choosing Remotion. This is a product/legal gate, not legal advice. |
| REA Video | `pyproject.toml` | `f5e77dcda12c54ba4a1af8d6018df585ccb1cf1a` | Core dependencies include NumPy, headless OpenCV, Pillow, PyYAML, videomd and ONNX Runtime; OCR and ASR are optional extras. OCR has Python-version-specific package choices; ASR adds sherpa-onnx and model downloads. Keep heavy OCR/ASR/VLM analysis optional and offline rather than on every render. |
| REA Video | `rea_video/pipeline.py` | `6e891775856ba8ccb23d007bc5933dc5926ab77b` | Pipeline hashes source media, combines deterministic visual/audio/shot features and optionally invokes VLM. VLM calls are budgeted and prioritised by uncertainty; shot grouping can merge jump-cut pieces from a single take. This is a useful offline QA/forensics pattern, not a runtime renderer dependency. |
| REA Video | `rea_video/shots.py` | `642126accc955671d5f4daa0863027be7dec246a` | Shot detection uses thumbnail histograms and pixel differences, adaptive local activity thresholds, transition handling and actual frame PTS for variable-frame-rate inputs. Preserve PTS-aware inspection in QA rather than assuming constant FPS. |

### Test and repository inventory observations

- HyperFrames' `packages/producer/src/services/render/` contains extensive focused unit and integration tests for capture planning, GPU choice, retries, missing frames, frame windows, cancellation, audio delivery, segment queues, worker capture, mux and output integrity. CI workflow is large (about 106 KB), indicating broad coverage; individual test execution was not performed in this source audit.
- Blender MCP test inventory covers socket/threading, safe-mode validation, image-input security, generation, scene snapshots/animation, cloud rendering and schemas. Its current addon is GPL-3.0-or-later; `LICENSE-MIT` explicitly applies only through v2.3.4.
- REA Video's `pyproject.toml` configures pytest to use `tests/`, but the current recursive repository tree did not expose a root `tests/` directory. Treat test availability as unresolved; do not claim its tests were reviewed or passed.
- Remotion's current custom licence materially affects commercial adoption. Its rendering architecture remains a candidate for comparison, but licensing must be cleared before implementation.

### Updated assessment

- HyperFrames remains the strongest reference for deterministic browser capture and sophisticated render orchestration, but its large engine, adaptive paths, worker complexity and module cycles argue for a narrow adapter or selective pattern reuse rather than wholesale adoption.
- Remotion has mature frame scheduling and delivery controls, but licence eligibility must be established before it can be a viable dependency.
- REA Video belongs in an optional offline QA/reference-analysis layer. Its shot/PTS and uncertainty-aware VLM ideas can be adopted conceptually without importing its full dependency stack.
- No engine is selected. The decision still requires controlled prototypes and performance/quality measurements on the same workload.


## Repository test inventory and workflow acceptance — ninth pass (2026-12-27)

- Renderer repository tree has 33 entries and one explicit test module, `tests/test_ai_director_contract.py`. It checks valid jobs, unknown visual rejection, invalid timing, duplicate scene IDs and non-finite chart data. CI additionally invokes `scripts.test_typography`, `scripts.test_renderer` and `scripts.test_universal_scene`.
- Android repository tree has 32 entries and no separately named test files/directories. Its workflow builds and uploads a debug APK; this is not UI, device or renderer end-to-end coverage.
- Renderer `build-reel.yml` has a `workflow_dispatch` input with `preview_720p` and `final_1080p`. The dispatch branch renders the checked-out `jobs/current_job.json`, then requires at least two scenes, one animated scene and no silent narration scenes. Push/PR CI instead renders fixed demos and skips the submitted AI Director branch. A green push/PR run therefore cannot establish app-submitted job acceptance.
- Android `build-apk.yml` manual dispatch only builds and uploads a debug APK; it does not exercise the renderer.
- HyperFrames has a broad package test inventory covering capture, browser, retries, audio, encoding, worker transport and AWS Lambda. Remotion has broad package unit and browser E2E tests. Manim tests include readback, render comparison, coordinate systems and scene behavior. These are inventory observations, not test runs.
- Manim, Three.js, Claude Animation Skills and Claude Animated Shorts root licences are MIT. Per-asset/font/model/shader provenance still needs review. Remotion remains under a custom eligibility-based commercial licence. REA Video configures pytest under `tests/`, but the current recursive tree did not expose that root path; no test result is claimed.

### Baseline dispatch blocker

The renderer dispatch workflow and its gating behavior are understood, but the available GitHub connector actions in this session expose workflow/run/artifact reads and no workflow-dispatch write action. No real AI Director render was launched in this pass. Do not substitute a push/PR demo run and call it a submitted-job test.

The next valid baseline must dispatch `build-reel.yml` with the intended AI Director payload actually present in `jobs/current_job.json` at the checked-out commit (or an explicit audited job-input transport), record dispatch time and commit, then collect timing JSON, manifest and MP4. Associate a run only when `event == workflow_dispatch` and `created_at >= afterEpochMs - 5000`.

No production code changed in this pass.


## Android-to-renderer handoff race analysis — tenth pass (2026-12-27)

Reviewed current Android main at `4f96d05bc004aa3e265856728aea7ab34f5b6d2f` and renderer workflow at current main.

### Confirmed data path

1. Android serializes the generated job and calls GitHub Contents API to overwrite `jobs/current_job.json` on renderer `main`.
2. Android dispatches `.github/workflows/build-reel.yml` against ref `main`, passing only the quality input.
3. The dispatched workflow checks out the branch and reads the shared `jobs/current_job.json` from that checkout.
4. Android polls recent workflow runs and accepts the first run whose event is `workflow_dispatch` and whose created time is within its broad timestamp threshold.
5. Android waits for that run and downloads the `reel-output` artifact associated with the selected run ID.

### Correctness risks (release-blocking for multi-user/concurrent use)

- **Shared mutable input race:** every request writes the same `jobs/current_job.json` on `main`. Two clients can overwrite each other's payload between upload and workflow checkout. The workflow receives no immutable job identifier or payload reference in dispatch inputs. A run can therefore render a different request from the one that initiated it.
- **Run correlation is not unique:** Android's `waitForLatestRunId` filters only by event and `created_at >= afterEpochMs - 5000`, then returns the first qualifying run. It does not match a unique request ID, exact head SHA, or dispatch input. Concurrent or nearby manual dispatches can be misattributed.
- **Upload errors are not classified:** `uploadJobJson` treats any unsuccessful GET as if the target file did not exist, then attempts a PUT without a SHA. A 401/403/5xx can therefore be misreported later as an upload/contents failure rather than handled distinctly.
- **No durable job identity:** the generated job's identity is not propagated end-to-end through upload, dispatch, manifest, artifact and Android export. Workflow run ID is used after run matching, but it does not prove payload identity.
- **No server-side queue/lock:** workflow concurrency is not configured as a per-job isolation mechanism; a GitHub Actions concurrency group alone would serialize jobs but would not fix the shared-file overwrite before checkout.

### Required design before production E2E acceptance

- Give every render a cryptographically random request/job ID and validate it in the Android client and renderer contract.
- Stop using a shared mutable `jobs/current_job.json` as the production transport. Preferred prototype: immutable per-job payload path or content-addressed object, with the exact job ID/path/SHA passed as workflow_dispatch inputs; alternatively use a backend job API/object store with immutable payloads and scoped access.
- Workflow must load the exact immutable payload named by its dispatch input, verify its checksum, and write the job ID plus payload digest into manifest and timing reports.
- Android must match the workflow run by a unique request identifier carried through a supported correlation channel, then verify manifest job ID and digest before accepting the MP4. Timestamp/event filtering remains only a secondary guard.
- Add concurrency tests with two overlapping requests and deliberately interleaved upload/dispatch/checkout; prove each run renders its own payload and downloads its own artifact.
- Classify GitHub Contents GET outcomes: 200 means update with SHA; 404 means create; other statuses fail immediately. Add bounded retry/backoff only for transient failures and avoid silent fallback.
- Keep a real end-to-end acceptance gate separate from CI demo renders.

### Scope decision

This is an architecture/correctness finding, not a production change. Do not patch the current shared-file workflow as a quick fix without agreeing the immutable job transport and trust boundary. No production code changed in this pass.


## Job identity, payload integrity and credential boundary — eleventh pass (2026-12-27)

### Additional contract findings

- Current AI Director validator hard-requires `job_id == "reel_app"`; this is an application marker, not a unique render request ID. It must not be repurposed as a per-run correlation ID without a schema-versioned contract change.
- Current final `output/manifest.json` records duration, resolution, audio/loudness, warnings, fallbacks, missing glyphs and scene counts, but no request ID, payload digest, source commit or renderer version. The render timing JSON likewise has stage durations and output bytes but no job identity. The current artifacts therefore cannot independently prove payload-to-output identity.
- The renderer currently reads a job from a path constant in `generate_images.py` / `render_ffmpeg.py`; the workflow mutates the shared file's quality in place. Both the path and mutation need to become explicit dispatch parameters or immutable job metadata.

### Safer GitHub-native prototype (design only)

A viable low-infrastructure prototype can avoid the shared-file race without introducing a server immediately:

1. Generate a UUID request ID in Android and validate the job JSON locally.
2. Upload JSON to a unique immutable path such as `jobs/requests/<request-id>.json`; never overwrite an existing request path.
3. Capture the exact Git commit SHA returned by the upload commit. Dispatch `build-reel.yml` with `ref` set to that exact commit SHA (after confirming GitHub workflow-dispatch SHA-ref behavior in a controlled test), and inputs `request_id`, `job_path`, and `payload_sha256`.
4. Workflow checks out the exact SHA, validates that the path is under the approved request directory, recomputes SHA-256, and fails if the ID/path/digest disagree. Quality should be part of the immutable payload or an explicitly validated dispatch input; avoid rewriting the checked-out request file.
5. Workflow writes request ID, payload digest, source commit SHA, renderer commit SHA/version, and run ID to manifest and timing reports, and names or labels the artifact with the request ID.
6. Android polls for a run whose event is `workflow_dispatch`, whose head SHA matches the uploaded commit, and whose `inputs.request_id` matches the UUID; it then downloads that run's artifact and verifies manifest ID/digest before export.
7. Retain request payloads/artifacts only as long as needed; define cleanup and privacy policy. Do not log API keys or user-sensitive script content.

This is a candidate prototype, not a claim that SHA refs and workflow input propagation have been tested. If GitHub API/permissions or workflow semantics make it unsuitable, use a backend queue/object store with immutable payloads and scoped credentials.

### Credential security finding

- Android `KeyVault.kt` stores the GitHub personal access token and provider keys in ordinary app-private SharedPreferences. App-private storage reduces casual access but is not encrypted storage. The settings UI itself labels this a prototype and warns that privileged GitHub access should move behind a secure backend.
- The app currently needs repository Contents write and Actions workflow-dispatch permissions on a personal token. A distributed client containing a long-lived repository-write PAT is a significant compromise/blast-radius risk. Do not treat obfuscation or local preference storage as a security boundary.
- Before public distribution, move GitHub write/dispatch credentials to a backend or use a narrowly scoped, short-lived credential issuance design; separate user/provider secrets from service credentials; document retention, revocation and abuse limits. Android Keystore-backed encryption is only a local-storage mitigation, not a substitute for removing shared privileged credentials from the client.

No production code changed. These items are added to the architecture acceptance gates.


## Workflow dispatch semantics correction — twelfth pass (2026-12-27)

### Dispatch ref constraint

- Current GitHub REST documentation defines workflow-dispatch `ref` as a branch or tag name, not an arbitrary commit SHA. The earlier idea to dispatch directly using the uploaded commit SHA is unsupported by the documented API contract and is withdrawn.
- Revised GitHub-native isolation candidate: upload a unique immutable request file, create a unique branch pointing at the exact payload commit, then dispatch against that branch. The branch must not be reused or force-updated; the workflow must verify the requested path and payload digest. Validate branch creation permissions, workflow availability on default branch, checkout ref behavior, cleanup and retention before production use.
- A backend queue/object store remains the cleaner long-term option because per-request branches add Git refs, repository history and cleanup overhead.

### Direct workflow run correlation

- Current GitHub REST docs (API version shown as `2026-03-10`) specify HTTP 200 for workflow dispatch and return `workflow_run_id`, `run_url` and `html_url`. The current Android `dispatchBuildReel` treats any successful response as success but discards the body, then polls recent runs by event and timestamp.
- This presents a simpler correlation path: after verifying behavior against the API version actually used by the app, parse and return `workflow_run_id` from the dispatch response and remove the ambiguous latest-run search. Current Android sends `X-GitHub-Api-Version: 2022-11-28`, while current docs sample `2026-03-10`; do not assume the new response body is available under the old pinned version. Test before changing the client.
- Fine-grained PAT permission documented for dispatch is Actions: write. Current Android also uses Contents API write to upload jobs. This reinforces the need for a backend or narrowly scoped service credential rather than shipping a user's long-lived PAT.

### Updated design sequence

1. Prototype unique request payload path and checksum.
2. Create a disposable per-request branch from the payload commit; verify exact checked-out SHA and payload bytes.
3. Dispatch by branch and capture returned workflow run ID where supported by the pinned API version.
4. Add manifest/artifact identity and client verification.
5. Stress with interleaved concurrent requests; confirm each branch/run/artifact maps to its own payload.
6. Compare operational cost and cleanup complexity against a minimal backend queue/object store before selecting production transport.

No production code changed.


## Queue design refinement — twelfth pass (2026-12-27)

### Existing Android handoff confirmed

- Android main `GitHubRenderClient.kt` currently uploads to shared `jobs/current_job.json`, then dispatches `build-reel.yml` with only `quality`, then searches the latest five workflow runs by event and timestamp. It does not pass a request ID, job path or payload digest.
- Renderer workflow checks out the dispatch ref and reads shared `jobs/current_job.json`; it mutates the file to apply quality. This confirms the overwrite race is real in the current implementation.
- AI Director contract requires `job_id == "reel_app"`; keep that field as the app/contract marker. Introduce a separate `request_id` rather than changing its meaning.

### Simpler GitHub-only candidate (preferred prototype)

1. Android creates a cryptographically random request ID (UUID) and immutable payload file, e.g. `jobs/requests/<request_id>.json`, committed to the existing main branch. Never update or reuse a request path.
2. Compute SHA-256 over exact UTF-8 payload bytes. Include request ID, path, digest and quality as workflow_dispatch inputs. Keep quality out of any shared mutable rewrite; pass as an input and use as a validated render override.
3. Workflow checks out the dispatched ref, validates that the path is under `jobs/requests/`, verifies payload SHA-256 and that payload request_id matches input, then renders that exact file. Do not copy it into or mutate `jobs/current_job.json`.
4. Add workflow-level concurrency group for the renderer with `queue: max` (current GitHub docs support up to 100 pending runs). This serializes renders and avoids two runners consuming the same render resources. GitHub documents ordering by time runs start waiting on the concurrency group, not exact dispatch timestamp; strict FIFO by client submission sequence is therefore not guaranteed. For typical low-volume 2–3 user usage, this may be adequate if we expose queue position as approximate, but do not promise strict FIFO without an explicit sequence/dispatcher.
5. Dispatch API current docs (2026-03-10) specify a response containing `workflow_run_id`, `run_url`, and `html_url`. Android currently pins API version `2022-11-28`; verify response under that version or deliberately upgrade after compatibility test. Store returned run ID, then poll that exact run; do not guess from recent timestamps.
6. Workflow writes request ID, digest, renderer commit and run ID into manifest/timing metadata. Android accepts MP4 only if manifest identity matches the submitted request.
7. Keep request files immutable and add retention/cleanup policy only after artifact/manifest verification and terminal status are safely recorded.

### Important GitHub concurrency finding

- Do not use default concurrency behavior: GitHub documents only one pending run per group by default, with newer pending runs replacing older pending runs.
- `queue: max` allows up to 100 pending runs. GitHub notes order is based on when each run started waiting on the concurrency group, not when dispatched, so dispatch-time strict FIFO is not guaranteed.
- This is a better first prototype than per-request branches: one immutable path per request on main plus explicit inputs avoids branch proliferation. Each workflow's event SHA snapshots the branch at dispatch; validate exact payload presence in the run before rendering.

No production code changed. This is a prototype design, not yet runtime-tested.


## Per-request branch prototype refinement — twelfth pass (2026-12-27)

### Preferred isolation variant

- Prefer one temporary branch per request over concurrent writes to a shared `main` branch. Generate a UUID request ID and branch such as `render-request/<uuid>` from a captured main commit SHA; upload `jobs/requests/<uuid>.json` to that branch; compute and retain exact payload SHA-256 and upload commit SHA; dispatch workflow with that branch as `ref` and request ID/path/digest as inputs.
- This avoids two concurrent Contents API writes racing to advance the same branch. It also ensures each workflow checks out a branch containing only its own immutable payload. The workflow file must already exist on the default branch for workflow_dispatch; the dispatched ref selects the code/payload checkout. Validate this behavior in a controlled test before relying on it.
- Do not dispatch against the raw commit SHA: documented workflow_dispatch ref is branch or tag.
- After terminal status and verified artifact, delete the temporary branch. Retain job identity and outcome in app-side history. If deletion fails, cleanup is retryable and must not invalidate completed video delivery.

### Queue and ordering caveat

- Set workflow-level concurrency to one shared renderer group with `queue: max`, and do not combine with `cancel-in-progress: true`. This caps active renders at one and permits up to 100 pending runs.
- GitHub documents FIFO by the time runs start waiting on concurrency, not dispatch/submission time. Therefore this is serialized processing but not strict user-submission FIFO. If strict FIFO is a hard product requirement, implement a central dispatcher with a durable monotonic sequence and dispatch only the next job after the previous completes; that coordinator is a backend-like service and cannot be guaranteed by independent Android clients alone.
- For initial private/small-group use, recommend queue:max and display the actual state from each workflow run. Do not claim exact queue position or strict order.

### Dispatch correlation

- Upgrade/test GitHub API version deliberately: current docs show HTTP 200 with `workflow_run_id`, `run_url`, and `html_url`; app currently sends `X-GitHub-Api-Version: 2022-11-28`. If supported under the selected API version, store the returned run ID immediately and poll that run. If not, use exact branch/head SHA + request input matching as a fallback, not timestamp-only matching.

### No implementation yet

- This remains a design/research prototype. No repository production files were modified. Workflow dispatch write action is not exposed by the currently available GitHub connector, so no real dispatch/concurrency experiment was launched in this pass.
