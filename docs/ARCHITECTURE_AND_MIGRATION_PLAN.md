# MOTION — Proposed Architecture and Research-Driven Migration Plan

**Date:** 2026-12-27  
**Status:** Proposed architecture. Research is incomplete; engine selection is provisional.  
**Scope:** Design only. No production renderer or Android implementation changes are authorized by this document.

## 1. Why the architecture is changing

The initial plan treated candidate renderers as if they were alternatives. Source inspection shows they occupy different layers:

- Three.js is a 3D scene/rendering library.
- Manim is a specialist scene and animation system for mathematical, scientific and diagrammatic content.
- Blender is a full 3D authoring and rendering application; MCP for Blender is an agent-control bridge, not a renderer replacement.
- HyperFrames is an HTML/CSS/JS composition and deterministic capture/render system with a modular producer.
- Remotion is a React composition and rendering framework with browser capture, native compositor and audio/media pipelines.
- Claude Animation Skills and Claude Animated Shorts are implementation references and reusable style/scene systems, not general-purpose orchestration platforms.
- REA Video is a reference-video analysis and shot-planning tool, not a production scene renderer.

Therefore, MOTION should be designed as a modular scene-production system, not a monolithic renderer migration and not a collection of all candidate repositories.

## 2. Target architecture map

```mermaid
flowchart TD
    A[Android MOTION App] --> B[Job API / Upload / Dispatch]
    B --> C[AI Director]
    C --> D[Validated Story Plan]
    D --> E[Scene Compiler and Router]
    E --> F[Scene Specification Contract]
    F --> G{Scene Type}
    G -->|Cinematic 3D| H[Three.js Scene Adapter]
    G -->|2D / Motion Graphics| I[HTML / GSAP Adapter]
    G -->|Math / Science Diagram| J[Manim Adapter]
    G -->|Premium Authored 3D| K[Blender Batch Adapter]
    H --> L[Rendered Scene Assets]
    I --> L
    J --> L
    K --> L
    L --> M[Composition and Timeline]
    M --> N[Voice / Music / SFX / Captions]
    N --> O[FFmpeg Encode, Mux and Verify]
    O --> P[Manifest + MP4 Artifact]
    P --> Q[Android Download / Export / Preview / Share]
    R[Reference Analysis: REA Video] -. shot/style requirements .-> C
    S[Style Kits: Animation Skills / Animated Shorts] -. templates / visual rules .-> E
    T[QA: frames, contact sheets, semantic and timing checks] -. feedback .-> C
    O --> T
```

This is the target logical architecture, not a claim that all adapters should be implemented. The first production version may use only the existing renderer plus one proven new engine.

## 3. Responsibility boundaries

| Layer | Owns | Must not own |
|---|---|---|
| Android client | User input, job submission, workflow ID, truthful progress, artifact download, export, preview/share | Scene rendering internals or engine-specific dependencies |
| Job/API contract | Versioned request, validation, idempotency/correlation IDs, artifact contract | Storyboard creativity |
| AI Director | Narrative structure, factual/educational intent, scene sequence, narration alignment, scene type selection | Direct low-level renderer code or unvalidated arbitrary scripts |
| Scene compiler/router | Convert validated scene specs into engine-specific requests; validate assets and capabilities | Narrative facts |
| Scene engines | Produce deterministic visual frames/clips for a scene | App lifecycle, upload or final job state |
| Composition/timeline | Timing, aspect ratio, frame rate, transitions, track ordering, caption placement | Generate scene content |
| Audio subsystem | TTS, narration timing, music, ambience, SFX, loudness and synchronization | Alter scene meaning independently |
| Export/verification | Encode, mux, probe streams, verify duration/resolution/audio, write manifest | Hide engine failures |
| QA/evaluation | Sample frames, contact sheets, scene-boundary checks, semantic review, timing and regression scores | Auto-accept output without evidence |
| Reference analysis | Extract shot grammar, camera/motion cues and scene breakdown | Copy protected assets or guarantee AI interpretation |

## 4. Shared scene specification contract

The central design decision is a versioned engine-neutral scene description. Engine adapters translate this into Three.js, HTML/GSAP, Manim or Blender instructions.

Proposed fields:

| Field | Purpose |
|---|---|
| schema_version | Compatibility and migration |
| scene_id / sequence_index | Stable identity and order |
| scene_kind | cinematic_3d, motion_graphic, diagram, scientific_visual, authored_3d |
| duration_frames / fps | Exact deterministic timing |
| narration_segment_id / narration_text | Link visual scene to correct voice segment |
| learning_objective / key_claims | What the scene must explain; factual checks |
| subject | Primary entity and required recognisable attributes |
| action | Start state, action, end state and causal relationship |
| environment | Setting, foreground/midground/background, surfaces and atmosphere |
| camera | Shot size, angle, focal target, movement curve and constraints |
| lighting | Key/fill/rim, colour temperature, time-of-day and exposure intent |
| style_profile | Palette, material language, outline/shading, typography and reference rules |
| assets | Stable asset IDs, source, licence, hash and fallback policy |
| layers | Background, subject, labels, effects, captions and depth order |
| transitions | Explicit in/out transition and continuity constraints |
| quality_requirements | Required subject visibility, motion, labels, safe margins |
| engine_hints | Optional adapter-specific tuning; never required for basic validity |

The contract must be validated before dispatch. Engine-specific extensions must be namespaced and optional. Unknown required fields must fail clearly rather than silently degrade.

### Example (illustrative, not implemented)

```json
{
  "schema_version": "1.0",
  "scene_id": "engine-intake-01",
  "scene_kind": "scientific_visual",
  "sequence_index": 1,
  "duration_frames": 150,
  "fps": 30,
  "learning_objective": "Show how the intake valve admits the air-fuel mixture",
  "subject": {
    "type": "four_stroke_engine_cutaway",
    "required_parts": ["cylinder", "piston", "intake_valve", "crankshaft"]
  },
  "action": {
    "start_state": "piston_near_top",
    "steps": ["intake_valve_opens", "piston_moves_down", "mixture_enters_cylinder"],
    "end_state": "cylinder_filled"
  },
  "environment": {"setting": "technical_studio", "depth_layers": 3},
  "camera": {"shot": "medium_cutaway", "movement": "slow_push_in"},
  "lighting": {"key": "soft_cool", "rim": "subtle"},
  "style_profile": "motion_technical_cinematic_v1",
  "narration_segment_id": "narration-01"
}
```

## 5. Candidate technology placement

| Candidate | Correct role | Provisional decision | What must be proven |
|---|---|---|---|
| Three.js | Real-time 3D scene adapter | First 3D prototype candidate | Subject fidelity, lighting, animation, deterministic capture, CI cost and memory |
| HyperFrames | HTML/GSAP composition and render infrastructure | Strong motion-graphics/browser candidate | Minimal runtime path, Chromium determinism, fonts, startup time, integration and licence review |
| Remotion | React composition/timeline and render backend | Benchmark against HyperFrames; do not adopt both by default | Commercial licensing, native compositor packaging, cold start, frame throughput, audio/media fit |
| Manim | Specialist scientific/diagram scene adapter | Use only where precise diagrams/math justify it | Integration contract, render cost, typography, style and compositing |
| Blender | Offline/high-quality authored 3D adapter | Optional premium path, not default | Headless reliability, render time, memory/GPU, asset pipeline and orchestration |
| MCP for Blender | Asset authoring / agent control | Keep outside production critical path initially | Security, safe-mode coverage, process lifecycle, GPL implications |
| Claude Animation Skills | Style recipes, templates and workflow patterns | Reuse ideas or selectively port MIT code | Dependencies, code quality, asset/font licences and maintenance |
| Claude Animated Shorts | Character, toon shading, world, camera and post-processing reference | High-value technical reference | Asset availability, runtime cost, portability and style limitations |
| REA Video | Reference-video analysis and shot decomposition | Optional offline research tool | Accuracy, model/API dependencies and reproducibility |
| FFmpeg | Final encode, mux, probe and verification | Retain initially | Replace only with measured evidence |

Do not integrate every repository. The likely minimum viable architecture is AI Director + shared scene contract + existing Python job/orchestration + one benchmark-winning scene adapter + FFmpeg.

## 6. Design principles

1. One contract, multiple engines. AI Director describes what the scene must communicate; adapters decide how to render it.
2. Deterministic time. Every scene renders from frame/time inputs without wall-clock drift. Seed randomness.
3. Asset provenance. Every model, texture, font, sound and image has source, licence, version/hash and permitted-use record.
4. No silent fallback. Unsupported required subjects/assets cause a structured diagnostic or explicit approved fallback.
5. Narration-to-visual alignment. Every scene links to a narration segment and required visual claims.
6. Engine isolation. A crash or timeout in one adapter must not corrupt other scenes or the overall artifact.
7. One final export contract. All engines produce outputs that can be composed, muxed and verified consistently.
8. Quality before effects. Subject recognisability, correct action and composition outrank bloom, blur and decoration.
9. Measured performance. Record cold/warm start, per-scene render time, frame throughput, peak RAM/CPU/GPU and artifact size.
10. Android remains engine-agnostic. The app submits one job and receives one validated MP4 plus manifest.

## 7. Proposed execution roadmap

### Stage 0 — Complete source audit (current)
- Review source and tests for all eight primary repositories.
- Trace call paths, dependency manifests, browser/renderer lifecycle, audio, encoding, caching, cancellation and error handling.
- Inspect CI, sample projects, asset directories and licences.
- Add OpenVideoHarness, Motion Canvas, Revideo, WinkLore/cartoon-shorts-kit and other candidates only when source inspection shows a distinct advantage.
- Produce file coverage matrix with exact commit SHAs.
- Exit: no major recommendation based only on README or repository tree.

### Stage 1 — Freeze existing baseline
- Run existing renderer's real AI Director workflow-dispatch path.
- Record timing telemetry and one canonical test job.
- Save baseline MP4, manifest, contact sheet, stage timings and workflow details.
- Keep current Android-to-renderer contract unchanged.
- Exit: reproducible baseline and identified quality/performance profile.

### Stage 2 — Define and validate scene contract
- Draft JSON schema and compatibility rules.
- Build validator and fixtures for all scene types.
- Create adapter capability negotiation and structured error types.
- Map current AI Director output into the contract without changing production rendering.
- Exit: legacy job translates without loss; invalid/unsupported requests fail predictably.

### Stage 3 — Independent benchmark prototypes
Build the same three scenes in isolated prototypes:

A. Mountain climb: recognisable human, terrain, walk/climb cycle, camera tracking and layered depth.  
B. Cinematic environment: foreground/midground/background, lighting and camera motion.  
C. Technical explainer: recognisable mechanism and correct causal animation, e.g. piston/valve/crankshaft.

Candidates: existing Python/FFmpeg baseline; Three.js with browser capture (compare HyperFrames and Remotion only where useful); Manim for technical diagrams; Blender headless for one high-fidelity comparison if feasible.

Use identical script, duration, frame rate, resolution and audio. Measure visual quality and runtime on the same machine/workflow.

### Stage 4 — Select smallest viable engine set
Score on human visual acceptance, semantic correctness, temporal consistency, cold/warm render time, CPU/RAM/GPU, CI reliability, asset pipeline, licence burden, adapter complexity, Hindi/English/math typography and cost per finished minute.

Exit: written decision record with evidence and rejected alternatives.

### Stage 5 — Build adapters and shared composition
- Implement one adapter first.
- Keep Python orchestration and existing Android API boundary.
- Render deterministic scene outputs.
- Compose tracks, transitions, narration, captions, music and SFX.
- Add stage telemetry and structured errors.
- Exit: one new-engine sample produces valid MP4/manifest without breaking legacy jobs.

### Stage 6 — Upgrade AI Director and scene intelligence
- Plan around learning objective, subject, action and causal progression.
- Add asset retrieval/provenance and subject-specific visual requirements.
- Add camera/environment/lighting intent only when relevant.
- Enforce visual-to-narration alignment and scene diversity.
- Exit: three distinct topics pass semantic and explanatory QA.

### Stage 7 — Performance and Android integration
- Profile cold start, warm render, queue and each pipeline stage.
- Cache browser binaries and dependencies in GitHub Actions.
- Bundle/cache English, Devanagari/Hindi and common mathematical fonts.
- Set concurrency from measured memory/CPU limits.
- Maintain engine-neutral Android job contract and truthful progress.
- Exit: three device renders pass full upload/dispatch/run-match/download/export/preview/share E2E with measured performance.

### Stage 8 — Product acceptance
- Run regression suite and real workflow-dispatch render.
- Inspect beginning, middle, end and scene boundaries; do not rely only on first-second montages.
- Verify audio, captions, Hindi glyphs, timing, manifest and media streams.
- User reviews representative outputs and explicitly accepts.
- Exit: all legacy gates and new quality definitions of done are evidenced.

## 8. Benchmark scorecard

Use a 1–5 human-reviewed scale; no aggregate score can hide a fatal weakness.

| Dimension | Weight | Minimum gate |
|---|---:|---:|
| Subject recognisability / semantic accuracy | 25% | 4/5 |
| Action and explanatory clarity | 20% | 4/5 |
| Temporal coherence / continuity | 15% | 4/5 |
| Composition / camera / lighting | 15% | 3.5/5 |
| Typography / narration alignment | 10% | 4/5 |
| Reproducibility / render reliability | 10% | 4/5 |
| Performance / resource efficiency | 5% | Report measured values; no absolute gate before baseline |

A prototype failing subject recognisability or action clarity cannot win solely by being fast or visually flashy.

## 9. Performance and CI constraints

- Keep Node/Bun/browser installation isolated to the adapter that needs it.
- Cache exact Chromium/browser versions and verify the executable.
- Install/cache fonts explicitly: English, Devanagari/Hindi and common mathematical symbols.
- Capture per-stage timing JSON linked to Android workflow ID, GitHub run ID, renderer job ID and scene IDs.
- Set bounded concurrency based on measured memory pressure.
- Use timeouts, cancellation and process cleanup for every child process and engine worker.
- Record warnings, missing assets, font fallbacks, failed scenes and dropped/black frames in the manifest.
- Retain FFmpeg stream verification and add frame-level checks for black/duplicate frames and scene-boundary timing.

## 10. Licence and asset gate

- MIT/Apache code still requires preserving notices and checking transitive dependencies.
- Remotion package licence files and current commercial terms require review before commercial integration; package metadata alone is insufficient.
- MCP for Blender is GPL-3.0. Keep it outside a distributed proprietary app and obtain legal review before bundling/modifying it in a way that creates distribution obligations.
- Review every font, GLB/GLTF, texture, HDRI, sound, video and reference image independently.
- Do not copy style-study frames or third-party showcase media into shipped assets.
- Maintain asset manifest with licence, attribution, source URL, hash, version and redistribution status.

## 11. Risks and mitigations

| Risk | Impact | Mitigation |
|---|---|---|
| Too many engines | Slow delivery, complex CI | Start with one new adapter; add specialist engines only from benchmark evidence |
| Browser cold-start and memory | Slow/flaky Actions | Cache pinned browser/fonts; cap concurrency; measure cold vs warm |
| Weak 3D assets | Pretty but semantically wrong output | Curated licensed assets, provenance, required-part checks and human QA |
| AI produces impossible actions | Misleading content | Structured action states, domain checks and scene review |
| Engine lock-in | Costly migration | Versioned engine-neutral contract and adapter boundary |
| Licence/asset infringement | Commercial/legal exposure | Per-dependency and per-asset licence gate |
| Nondeterministic animation | Inconsistent frames/tests | Frame-index updates, seeded randomness and pinned assets |
| Audio/video drift | Poor output | One timeline clock, frame-quantized durations and final mux checks |
| Opaque failures | Long waits and weak diagnostics | Correlated telemetry, structured diagnostics and failure manifests |

## 12. Explicit non-goals

- No production renderer rewrite during research.
- No bulk migration to Remotion or HyperFrames.
- No Blender MCP service in production critical path.
- No Android release signing/versioning changes.
- No new app or parallel roadmap.
- No claim of complete audit before file-level coverage and tests are reviewed.

## 13. Open decisions

1. HyperFrames vs Remotion vs custom Playwright capture as browser composition/capture infrastructure.
2. Three.js vs Blender for the first cinematic 3D adapter.
3. Whether Manim is a dedicated adapter or separate pre-rendered clip generator.
4. AI-generated vs curated licensed vs procedural assets by topic class.
5. Scene types supported in contract v1.
6. Whether REA Video adds enough value for routine analysis or remains optional.

These decisions remain open until source audit and controlled prototypes are complete.
