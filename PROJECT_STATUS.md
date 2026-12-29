# AI Video Studio — Project Status Ledger

Last updated: 2026-12-27

This file is the working source of truth for implementation status. Update it as meaningful project changes occur. Do not create parallel roadmaps or silently renumber phases.

## Governing roadmap — canonical MOTION 11 stages

This 11-stage roadmap is the sole active roadmap and supersedes the previous 10-stage sequence. Historical phase tables below remain implementation history and evidence; they do not define current stage order. The plan covers both repositories: `mandeep811226-ship-it/ai-video-renderer` (renderer/backend) and `mandeep811226-ship-it/ai-video-studio-app` (Android app).

1. **Architecture and Cleanup — completed.** Repository structure and legacy experiments cleaned up. Stage 1 completion does not imply Android device-to-renderer E2E acceptance.
2. **Edit Plan Foundation (`edit-plan-v1`) — in progress.** Stabilize the edit-plan contract, validation, hashing, renderer execution, secure source-media handoff, Android integration, and real source-video tests.
3. **UI/UX and Project Workspace — next, after Stage 2 acceptance.** Build the complete foundational Light Mode Android experience: navigation, project lifecycle, persistent project workspace, media import/library, editing-studio shell, preview/player, timeline foundation, settings, export screens, storage/recovery, and reusable UI/state/data components. Make the UI functional against capabilities that actually exist in Stage 2. Define stable contracts so later stages extend the workspace rather than replace it. Do not present future-stage features as working controls or fake completed functionality.
4. **Gemini AI Director.** Add AI editing instructions, preferences, plan generation, review and revision controls; keep AI output declarative and schema-validated.
5. **Media Intelligence.** Add speech/transcription, scene, visual, silence and audio analysis, with user-visible analysis status and review.
6. **Media Discovery.** Add asset/media search, ranking, approved selection, retrieval and management, with corresponding Android browsing and selection UI.
7. **Visual and Motion Library.** Add reusable visual components, animations, transitions and effects, with browse/preview/configuration UI.
8. **Audio Intelligence.** Add audio analysis and processing, tracks, mixing, ducking, synchronization, fades and sound effects, with real Android audio editing controls.
9. **Preview and AI Revision.** Add advanced preview, timeline-aware AI revision, revision comparison, undo/redo and review/apply flows.
10. **QA and Android Integration.** Complete cross-repository integration, device compatibility, error handling, accessibility/usability checks and full end-to-end acceptance.
11. **Performance and Scale.** Optimize responsiveness, rendering throughput, storage/network behavior, reliability and scalability based on measurements.

### Cross-stage UI, integration and testing rules

- UI/UX is not postponed until Stage 10. Stage 3 establishes the complete foundational workspace; each later stage adds its real feature-specific UI alongside its engine/backend implementation.
- Develop across both repositories wherever a feature crosses the Android/backend boundary. Neither repository is an isolated implementation track.
- Every stage must define scope, repository ownership, dependencies, deliverables, acceptance criteria and tests before implementation.
- Apply appropriate unit tests, schema/contract tests, integration tests, Android UI tests, end-to-end tests, and actual MP4/audio/frame inspection. A successful compile or CI run alone is not product acceptance.
- Test each feature against the real user workflow as soon as a usable interface and supported backend capability exist. Use focused test harnesses for lower-level work before the full UI exists.
- Keep Light Mode only; Dark Mode is out of scope unless the user explicitly changes this requirement.
- Do not silently claim unsupported functionality, hide fallbacks, or mark a stage complete without evidence and user acceptance where required.

**Execution controls:** Stage 1 is completed. Stage 2 is currently in progress and must be sufficiently validated before Stage 3 begins. Work one step at a time and do not jump ahead. Preserve the existing Python + Pillow + FFmpeg renderer and Kotlin Android foundation unless measured evidence and an authorised stage justify a change. Avoid unnecessary dependency/version changes. Do not force-push, merge PRs, or make irreversible production changes without explicit approval.

## Repository map

- Android app: `mandeep811226-ship-it/ai-video-studio-app`
- Python renderer: `mandeep811226-ship-it/ai-video-renderer`

## Legacy implementation phases 1–5

Phase numbering below follows the original renderer PR titles. Android work is recorded as integration, not as a replacement phase definition.

| Phase | Scope | Status | Evidence / remaining work |
|---|---|---|---|
| 1 | Reliable motion renderer and audio pipeline | Merged; needs final regression and media acceptance | Renderer PR #1 merged as `44f89144ea291a49515b0e69d848c5238de6b12b`. Its PR description explicitly left a fresh regression workflow, preview review and final 1080p render as validation items |
| 2 | Universal scene foundation | Merged; needs final schema/media acceptance | Renderer PR #3 merged as `3ea252b2fc4c1e1b4509a4c6b97d13f81f01bb98`. Universal scene schema and renderer are present; visual output review remains |
| 3 | Animated educational motion engine | Merged; automated checks passed on consolidated follow-on work | Renderer PR #4 merged as `c27587e57523f19af9fd316cf0f9a18a47e05809`; renderer CI on consolidated Phase 4–5 branch passed |
| 4 | Procedural visual library across domains | Merged; automated checks passed | Consolidated renderer PR #7 merged as `ceebc86a44594c96b8648a1dd825cba3e6a10967`; CI run #82/#83 passed. These are procedural vector components, not a broad library of photorealistic topic assets |
| 5 | Validated AI Director scene contract | Code merged; automated checks passed; real job acceptance pending | Renderer PR #7 merged as `ceebc86a44594c96b8648a1dd825cba3e6a10967`; Android PR #5 merged as `3a2439a8cdc69f5994745484d5f387ff6d11c7ac`. A workflow-dispatch render of an actual AI Director job has not yet been verified |

### Android integration status

- Android PR #2 (earlier Phase 2 integration), #3 (Phase 5 output contract), and #4 (Phase 5 studio integration) were closed as superseded.
- Consolidated Android PR #5 merged as `3a2439a8cdc69f5994745484d5f387ff6d11c7ac`.
- Post-merge main workflow run #45 (ID `52116864665`) passed, including Build Debug APK and Upload Debug APK.
- Main-branch APK artifact `17978299074` (`app-debug`) was uploaded 2026-12-27 and expires 2026-12-28T13:40:28Z.
- Device-to-renderer E2E remains unverified. The current APK was downloaded and verified at 8,500,245 bytes (SHA-256 `fd3e0ef890754dedef59bda6fe1433241219ee1896ce4aff0c9018e799382b0f`).

## Current renderer CI

- The renderer workflow previously did not run on pushes to `main`, so the exact merged main commit was not getting a fresh push regression run.
- Fixed in commit `4c0044edd9525b29ae0ffa95f2fce65d2a2e8bad` by adding `main` to the workflow push branches.
- New main push run #84 (ID `52117294252`) completed successfully on commit `4c0044edd9525b29ae0ffa95f2fce65d2a2e8bad`. Typography regression, renderer regression tests, universal gearbox demo, legacy render, animated demo, generic visual library demo, final MP4/audio verification and artifact upload all passed. The AI Director workflow-dispatch render step was skipped because this was a push event; that acceptance gate remains open.

## Observed product defects from user and CI sample MP4 inspection

- Topic-specific objects are absent (example: car-engine topic produces generic shapes/gears/charts rather than a recognisable car and engine mechanism).
- Scene composition is repetitive and does not communicate a clear educational sequence.
- Environment and lighting lack semantic context (day/night, indoor/outdoor, scene-specific setting).
- Repeated decorative progress/timeline strip appears in scenes without adding explanatory value.
- Visual asset vocabulary is too limited for many real-world topics.
- AI plan generation took approximately 2.5–3 minutes in the user's test.
- Android UI previously used one shared busy state for plan generation and rendering; consolidated PR #5 separates those states.
- Provider fallback is sequential (Gemini, Groq, OpenRouter); slow or failed earlier providers can delay the response.
- Provider-level progress, timeout and actionable error reporting need improvement.

## Required acceptance gates before calling legacy Phases 1–5 complete

1. Renderer unit/regression tests pass on the exact merged main commit.
2. A workflow-dispatch render of a real AI Director job completes successfully.
3. The generic visual demo and legacy render manifests confirm scenes, animation and narration; MP4 files are non-empty and contain H.264 video plus AAC audio. The sample renders had no warnings, fallback scenes, missing glyphs or silent narration. However, these are demo jobs, not a real AI Director-submitted job.
4. Sample MP4s were inspected. They confirm rendering works, but also show repeated title/layout composition, generic gear/shape imagery, and a decorative progress strip. Topic-specific mechanism illustration and scene variety are not yet acceptable.
5. Android app builds from final `main` and points to renderer `main`. Main APK CI run #45 now passes.
6. Android device E2E verifies plan generation → upload → workflow dispatch → run matching → artifact selection/download → export → preview/share.
7. UI status accurately distinguishes plan generation, upload, queueing, rendering, downloading, completion and failure.
8. User reviews the output and accepts it. CI success alone is not product acceptance.

## Improvement track after legacy implementation verification

Complete and validate these quality areas before opening a new versioned roadmap:

1. Semantic visual scenes — recognisable, topic-specific objects and mechanisms instead of generic decorative shapes.
2. Scene intelligence — coherent explanatory sequence, meaningful progression and less repetition.
3. Environment and lighting — context-appropriate settings, atmosphere, time-of-day and lighting.
4. Emotional / cinematic quality — stronger storytelling, composition, pacing and transitions without sacrificing instructional clarity.
5. Rendering performance — reduce plan/render latency; improve provider timeouts, fallback strategy, progress and actionable failures.
6. Android experience — verify and improve the full workflow, status, artifact handling, export, preview and sharing.

These are not yet implemented. Validate each with representative real renders and device tests. Build a fresh APK after Android changes and rerun the complete acceptance flow.

## Merge policy

- Renderer PR #1 (Phase 1), #3 (Phase 2), #4 (Phase 3), and #7 (Phases 4–5 consolidated) are merged.
- Original renderer PRs #5 and #6 were closed as superseded by #7.
- Android PRs #2–#4 were closed as superseded by consolidated PR #5.
- Preserve existing branches and commits; no force-push or destructive reset.
- Do not report an end-to-end feature as complete until all acceptance gates pass.

## Historical roadmap note — superseded

The older instruction to create a new roadmap after legacy Phases 1–5 and the six-area improvement track is superseded by the canonical ten-stage MOTION roadmap at the top of this file. The legacy phase history and improvement-track entries remain historical context and acceptance evidence only. They must not be used to redefine or reorder the canonical stages.

Maintain this ledger as implementation evidence, updating stage status only when supported by repository, CI, artifact, or user-device verification.


## CI artifact inspection — 2026-12-27

- Renderer main run #84 uploaded artifact `17978962607` (`reel-output`).
- Legacy sample: 5 scenes, 22.2 seconds, 720x1280, audio present, 5 voice scenes, 5 animated scenes, 13 animated visuals, no warnings/fallbacks/missing glyphs/silent narration.
- Generic visual library sample: 3 scenes, 15.2 seconds, 720x1280, audio present, 3 voice scenes, 3 animated scenes, 12 animated visuals, no warnings/fallbacks/missing glyphs/silent narration.
- Universal gearbox sample: 1 scene, 5.1 seconds, 720x1280, audio present, no warnings/fallbacks/missing glyphs/silent narration.
- `ffprobe` confirmed H.264 video and AAC audio in all three MP4 samples.
- Visual frame inspection found the same title/layout repeated across the generic visual library sample and legacy engine-cycle sample; gear/vector primitives remain visually generic. The existing product-quality defects are therefore confirmed, not resolved.
- The workflow-dispatch AI Director render remains untested. Run #84 was triggered by push and correctly skipped that step.


## User device validation and video review — 2026-12-27

### Android provider fix validation
- User installed the APK built from Android PR #10 and confirmed script-plan generation now completes in approximately 3–4 seconds with only a Gemini API key configured.
- This is direct device evidence that the Gemini model correction works for plan generation in the user's environment.
- The final source on Android main contains `gemini-3.5-flash-lite` and Groq `openai/gpt-oss-120b`; retired Gemini 2.5 Flash and Groq Llama model strings are absent.
- Groq live generation remains unverified on-device; the user has only confirmed Gemini.
- Android renderer E2E is not yet accepted.

### User-supplied render sample review
- Uploaded sample duration: approximately 24.7 seconds; 720x1280 H.264 video with AAC audio.
- The sample shows an engine explainer with sections labelled “Inside the Engine”, “Intake & Compression”, “Combustion & Power”, “Exhaust Stroke”, and “Infinite Power”.
- The visual language is predominantly simple vector primitives/gears, lines and circles. It does not yet depict a recognisable engine assembly, piston/crankshaft/valve motion, or a coherent cutaway mechanism. This confirms the semantic visual vocabulary and scene-intelligence quality gaps.
- Scene layouts remain sparse and repetitive, with large unused areas and recurring bottom progress/timeline decoration. Section titles provide some progression, but the visuals do not explain the engine cycle sufficiently.
- Media container inspection confirms H.264 video and AAC audio. A media stream check does not establish narration intelligibility, visual acceptance, or timing quality.
- Brief black frames occur at scene boundaries and at the start/end (about 0.03–0.07 seconds each); these appear consistent with transition/frame sampling and should be checked in playback before treating as a defect.
- The supplied video does not contain renderer timing telemetry. It cannot identify whether the user's long wait is caused by queueing, render CPU, voiceover, encoding, upload, or download.

### Current completion assessment
- Legacy renderer Phases 1–5: all implementation PRs are merged. They are NOT 100% complete as product phases because the real AI Director workflow-dispatch render, full Android device-to-renderer E2E, final visual acceptance, and user acceptance gates remain open.
- Android legacy integration PR #5 and subsequent provider fixes PRs #8, #9, and #10 are merged. Gemini plan generation is device-confirmed; Groq live call and full render/export/share E2E remain unverified.
- The six improvement areas are NOT complete. Current status:
  1. Semantic visual scenes — incomplete; sample still uses generic gears/lines/circles rather than recognisable engine mechanisms.
  2. Scene intelligence — partially present in section labels, but explanatory progression and non-repetitive composition remain incomplete.
  3. Environment and lighting — incomplete; sample uses a mostly uniform dark background without meaningful contextual environment/lighting.
  4. Emotional/cinematic quality — incomplete; needs stronger visual storytelling, composition, pacing and transitions.
  5. Rendering performance — incomplete; user reports rendering takes too long, but no per-stage timing instrumentation is available yet. Plan generation is now ~3–4 seconds on device.
  6. Android experience — partially improved (branding, logs, timeouts, model fixes); full upload/dispatch/run matching/artifact/export/preview/share E2E and accurate live stage progress remain unverified.

### Immediate next work
1. Add stage-level timestamps and user-visible progress for upload, workflow dispatch/queue, renderer execution, voiceover, encoding, artifact download and export.
2. Capture a real device render's workflow ID and correlate it with renderer workflow/job logs before optimizing performance.
3. Improve semantic asset coverage for engine mechanisms and build topic-specific scene compositions.
4. Remove or justify the recurring decorative progress strip; increase visual density and purposeful scene variation.
5. Run an actual AI Director workflow-dispatch render and verify its manifest, narration, MP4 streams and visual output.
6. Complete Android device E2E from generated plan through upload, dispatch, run matching, artifact selection/download, export, preview and share.
7. Reassess all six improvement areas against representative real renders and user acceptance before starting a new app/roadmap.

Do not mark the legacy phases or six improvement areas 100% complete until their acceptance evidence exists.

## Execution plan — next validation sprint (2026-12-27)

This is the active execution order. It is deliberately not a new phase numbering system. Close evidence gaps first, then improve product quality, then make the completion decision.

### Workstream A — close legacy Phases 1–5 acceptance

| Gate | Required action | Evidence required | Status |
|---|---|---|---|
| L1 — renderer regression | Run the renderer regression workflow on current renderer `main`; investigate failures | Successful run URL and commit SHA | Open; latest push CI #84 passed, but repeat against the current head before sign-off |
| L2 — real AI Director job | Trigger a workflow-dispatch render using a real AI Director-generated job/scene contract | Workflow run, job logs, manifest, output MP4 | Open |
| L3 — media and narration | Inspect the real job manifest and MP4 streams; verify narration and scene timing | Manifest checks, ffprobe output, playback review | Open |
| L4 — visual acceptance | Review representative scenes for semantic accuracy, continuity, layout variety and transitions | Timestamped frame/contact-sheet review and user acceptance | Open |
| L5 — Android build and E2E | Build from current Android `main`; run plan → upload → dispatch → run match → artifact download → export → preview/share on device | APK artifact identity, workflow ID, device evidence, successful exported video | Open |
| L6 — user acceptance | User reviews the final end-to-end output and accepts it | Explicit user sign-off | Open |

**Legacy phase mapping:** Phase 1 = reliable motion renderer/audio; Phase 2 = universal scene foundation; Phase 3 = animated educational motion engine; Phase 4 = procedural visual library; Phase 5 = validated AI Director scene contract. Implementation PRs are merged, but the phases remain acceptance-open until the gates above pass. Do not confuse merged code with completed product acceptance.

### Workstream B — six product-quality improvements

| Priority | Improvement | Concrete implementation target | Definition of done | Status |
|---|---|---|---|---|
| P0 | Rendering performance | Instrument Android and renderer stages: plan, upload, dispatch, queue, render, voiceover, encode, artifact download and export. Correlate app events with workflow/job IDs before optimizing. | Stage timings captured for at least 3 real device renders; bottleneck identified; progress states truthful; measured improvement demonstrated without quality regression. | Open — plan generation is ~3–4s on device; render latency not yet decomposed |
| P0 | Android experience | Verify workflow state machine, run matching, artifact selection, download integrity, export, preview and share; make failures actionable. | Full device E2E passes on a fresh APK from current main; no stale/wrong-run artifact; each stage reports correct status. | Open |
| P1 | Semantic visual scenes | Build topic-aware visual primitives and compositions; first acceptance benchmark should include engine cutaway, piston, crankshaft, valves and combustion cycle rather than generic gears/circles. | At least 3 representative topics produce recognisable, accurate subject-specific visuals; user accepts sample frames. | Open |
| P1 | Scene intelligence | Improve planning so each scene advances one explanatory idea, uses purposeful transitions and avoids repeated title/layout templates. | Multi-scene samples show a coherent beginning-to-end explanation, low repetition and accurate visual-to-narration alignment. | Open |
| P2 | Environment and lighting | Add scene-specific context, depth, surfaces, atmosphere and lighting appropriate to the subject and setting. | Representative indoor/outdoor/mechanical/abstract topics use distinct, meaningful environments; no generic background reused by default. | Open |
| P2 | Emotional/cinematic quality | Improve composition, focal hierarchy, camera movement, pacing and transitions while preserving educational clarity. | User accepts a representative render for visual polish and pacing; effects support rather than obscure the explanation. | Open |

### Execution sequence and dependencies

1. **Instrument first (P0 performance).** Do not guess at render bottlenecks or optimize based on elapsed wall-clock time alone. Add correlated timestamps and workflow/job IDs at every boundary.
2. **Close the real renderer job gate (L2–L4).** Trigger an actual AI Director workflow-dispatch render, inspect logs/manifests/media and record visual defects against specific timestamps.
3. **Close Android E2E (L5).** Build from current main and test the full workflow on device. Keep release signing/versioning deferred; use the current debug-build path for this validation sprint.
4. **Fix semantic visuals and scene intelligence (P1).** Use the engine sample as the first benchmark; then test at least two other distinct topics to avoid overfitting.
5. **Improve environment and cinematic quality (P2).** Apply only after semantic correctness and explanatory sequence are sound.
6. **Re-run all legacy gates and six-area definitions of done.** Record evidence and user acceptance. Only then mark the six areas complete and begin a separate new-app roadmap.

### Evidence and change-control rules

- Every completed item must include a commit/PR, CI or workflow run, artifact/manifest evidence, and device/user evidence where applicable.
- Keep each work item small enough to review and test independently. Prefer focused PRs; do not bundle unrelated renderer and Android changes.
- Do not mark a workstream complete based only on a successful build or unit tests.
- Preserve existing history and branches; no destructive resets or force-pushes.
- Do not begin the next app until all five legacy phases have passed acceptance and all six improvement definitions of done have evidence and user sign-off.
- This plan is a prioritized execution checklist, not a promise of delivery dates. Estimate duration only after the first instrumented render identifies actual bottlenecks.


## Research-driven architecture update — 2026-12-27

Source inspection changes the architecture direction. The earlier plan treated candidate repositories as competing renderer replacements. That assumption is incorrect: they solve different layers and must be evaluated by role.

### New architecture decision (provisional)

MOTION will be evaluated as a modular scene-production system:

1. Android remains an engine-agnostic client: submit one job, track a correlated workflow/job ID, download one verified MP4 plus manifest, export/preview/share.
2. AI Director produces a validated, versioned, engine-neutral scene specification describing subject, action, environment, camera, lighting, narration alignment, assets and quality requirements.
3. Scene compiler/router selects a specialist adapter by scene kind. Candidates include Three.js for cinematic 3D, HTML/GSAP through HyperFrames or Remotion for motion graphics/composition, Manim for scientific diagrams, and optional Blender batch rendering for high-fidelity authored 3D.
4. Composition/timeline aligns scene outputs, transitions, narration, captions, music and sound effects.
5. FFmpeg remains the initial final encode/mux/probe/verification layer.
6. QA evaluates semantic correctness, subject recognisability, action clarity, continuity, typography, narration alignment, render timing and media integrity.
7. REA Video is considered an offline reference-analysis tool; Claude Animation Skills and Claude Animated Shorts are implementation/style references. MCP for Blender is an authoring/control bridge, not the production renderer.

This is a proposed architecture, not approval to integrate all engines. The minimum viable candidate is existing Python job orchestration plus a shared scene contract and one benchmark-winning new scene adapter.

### Architecture diagram and full plan

See [docs/ARCHITECTURE_AND_MIGRATION_PLAN.md](docs/ARCHITECTURE_AND_MIGRATION_PLAN.md). It contains the system map, responsibilities, proposed scene contract, candidate placement, staged roadmap, benchmark scorecard, CI/performance constraints, licensing gates, risks and open decisions.

### Revised execution sequence

| Stage | Work | Exit evidence | Status |
|---|---|---|---|
| A0 | Finish file-level source audit for all candidate repositories; record commit/file coverage, tests, dependencies and licences | Coverage matrix with exact files/SHAs and unresolved items clearly marked | In progress |
| A1 | Freeze existing renderer baseline with a real AI Director workflow-dispatch job | Workflow, manifest, MP4, contact sheet and correlated timing report | Open |
| A2 | Draft and validate engine-neutral scene specification and adapter capability contract | Schema, fixtures, compatibility tests and legacy-job translation | Proposed |
| A3 | Build controlled prototypes for mountain climb, cinematic environment and technical explainer | Same scripts/duration/resolution/audio, visual review and timing/resource measurements | Proposed |
| A4 | Select smallest viable engine set using scorecard and licence review | Written decision record with evidence and rejected alternatives | Blocked on A0–A3 |
| A5 | Implement one adapter behind existing job orchestration | New-engine sample plus legacy regression and verified manifest/MP4 | Not started |
| A6 | Upgrade AI Director semantic planning and narration/visual alignment | Three distinct topics pass semantic and explanatory QA | Not started |
| A7 | Performance hardening and Android E2E | Three real device renders pass full workflow with stage telemetry | Not started |
| A8 | Final product acceptance | Regression, visual, media, device and user sign-off evidence | Not started |

### New non-negotiable architecture rules

- Do not integrate every researched repository. Add engines only when a benchmark proves a distinct need.
- Do not replace the Android job/artifact contract with engine-specific APIs.
- Do not choose an engine before the controlled benchmark and licence review.
- Use deterministic frame/time-driven animation, seeded randomness and pinned assets.
- Every asset must have provenance, licence, version/hash and redistribution status.
- No silent fallback for missing subjects/assets; report structured warnings or fail clearly.
- Browser engines require cached/pinned Chromium and fonts covering English, Devanagari/Hindi and common mathematical symbols.
- Render concurrency must be selected from measured CPU/RAM limits, not maximum parallelism.
- Keep FFmpeg as final mux/verification until a measured alternative is demonstrably better.
- No production rewrite during research; no Android signing/versioning work (still deferred).
- Do not close legacy acceptance gates or start the next app until real workflow, Android E2E, visual and user acceptance evidence is complete.

### Research evidence currently available

- Eight primary repositories have been tree-inventoried and pinned in docs/SOURCE_CODE_AUDIT_LOG.md.
- Initial implementation files have been fetched from each smaller repository and selected core files from HyperFrames/Remotion/Three.js. The file-level audit remains incomplete.
- The source audit log records reviewed paths and pending review status. Tree counts are not treated as completed source coverage.
- PR #10 remains documentation-only and must not be merged without explicit user approval.


## Research checkpoint — 2026-12-27 (eighth audit pass)

- Verified renderer timing PR #8 is merged: `c6939aad2610cd57ee820c306c5761f96cd1b3c2`.
- Verified Android timing PR #11 is merged: `4f96d05bc004aa3e265856728aea7ab34f5b6d2f`.
- Source audit log updated in commit `1ed58634560fb2cc83e9555e3e066b5900e9bb26`.
- HyperFrames findings: conditional streaming encode can avoid frame disk writes but is disabled for distributed jobs and some parallel configurations; adaptive retry, browser lease lifecycle, deterministic BeginFrame/screenshot capture and separate encode/audio/assembly stages are documented. Broad render test inventory is extensive; no test suite was run as part of source research.
- Remotion findings: mature bounded frame scheduling, retries, cancellation and FFmpeg delivery. Current `LICENSE.md` is custom eligibility-based; commercial eligibility must be confirmed before adoption. No assumption of free use for an unknown company/team.
- REA Video findings: retain as optional offline QA/reference analysis. Its VLM is budgeted by uncertainty; shot detection preserves VFR PTS. Optional OCR/ASR extras should not enter the critical render path. Root `tests/` presence is unresolved despite pyproject configuration.
- Blender MCP current code is GPL-3.0-or-later; historical MIT licence only covers releases through v2.3.4. Exclude current code reuse absent licence review.
- Decision remains: no engine selection, no production rewrite. Proceed with remaining source/test/licence inventory, then baseline real workflow dispatch and controlled prototypes before final architecture recommendation.


## Research checkpoint — ninth pass (2026-12-27)

- Source audit log updated: `ca86e56a47843792f0efbd6c37a5defd6f40b0bc`.
- Renderer CI invokes typography, renderer, universal-scene and AI Director contract tests. The explicit contract suite checks accepted jobs and rejects unknown visuals, invalid timing, duplicate IDs and non-finite chart values.
- Android CI currently builds a debug APK; repository tree has no separately named test files/directories. This does not prove device or Android-to-renderer E2E.
- Renderer `build-reel.yml` dispatch branch reads `jobs/current_job.json`; push/PR branch renders fixed demos instead. The dispatch branch also enforces minimum scene count, at least one animated scene and no silent narration scenes.
- Reference inventory: HyperFrames and Remotion have broad unit/E2E suites; Manim includes GPU readback and scene/render tests. Root MIT licence confirmed for Manim, Three.js and both Claude reference repos. Remotion custom commercial licence and Blender MCP GPL restriction remain adoption gates.
- A real AI Director dispatch remains unrun: available GitHub connector actions here have no workflow-dispatch write capability. Do not mark L2 or Android E2E acceptance complete based on demo CI.
- Next action requires a permitted workflow-dispatch mechanism and a confirmed payload path into `jobs/current_job.json`; then capture run timings, manifest, MP4 and visual QA evidence. No production code changed.


## Handoff correctness finding — tenth pass (2026-12-27)

- Reviewed Android `GitHubRenderClient.kt` and render orchestration in `StudioScreen.kt` against renderer `build-reel.yml`.
- Confirmed Android writes all requests to shared mutable `jobs/current_job.json` on `main`, then dispatches a workflow with only a quality input. Concurrent requests can overwrite the payload before checkout.
- Run matching uses event plus a timestamp lower bound, not a unique request ID. It can associate a request with another nearby dispatch. The artifact is selected by matched run ID, but that does not prove that the run rendered the initiating payload.
- Source audit updated in commit `168536342718fc0f2e460cb5be167383fd0342c1`.
- This is a production correctness blocker. Required direction: immutable per-job payload transport, unique request ID and checksum propagated through workflow, manifest and artifact, exact run correlation, and concurrency tests. Do not patch the shared-file race with workflow serialization alone.
- No production code changed. Legacy real-render and Android E2E acceptance remain open.


## Job identity and credential security — eleventh pass (2026-12-27)

- Current contract hard-codes `job_id = reel_app`; this is not a unique request identity. Manifest and render timing reports currently omit request ID, payload digest and source commit, so artifacts cannot independently prove which payload they rendered.
- Candidate GitHub-native prototype: UUID per request; immutable `jobs/requests/<uuid>.json`; capture upload commit SHA; dispatch against that exact SHA with request ID/path/SHA-256 inputs; renderer verifies digest and writes identity into manifest/timing; Android matches run by exact SHA + request ID and verifies artifact manifest. This requires controlled validation of workflow_dispatch SHA-ref behavior and inputs before implementation.
- Android stores GitHub PAT and provider keys in ordinary app-private SharedPreferences. This is not encrypted credential storage. A distributed app holding a long-lived repository Contents-write + Actions-dispatch PAT is a major security risk; public distribution should move privileged GitHub access behind a backend or narrowly scoped short-lived credential system. Keystore encryption alone does not solve shared PAT exposure.
- Source audit updated in commit `489d833e1e80db8a0e3f47c8e253116621824462`.
- No production code changed. Next research step: verify GitHub dispatch API ref/input semantics and prototype the immutable payload/run-correlation path in isolation, with overlapping-request tests. Credential boundary is a separate pre-public-release gate.


## Dispatch API validation — twelfth pass (2026-12-27)

- Corrected prior design assumption: GitHub workflow_dispatch `ref` is documented as a branch or tag, not a raw commit SHA. Candidate GitHub-native isolation therefore uses a unique immutable request branch created from the exact payload commit, then dispatches against that branch. Per-request branches add cleanup/retention overhead; compare against backend queue/object storage before choosing.
- Current GitHub REST docs (API version `2026-03-10`) specify HTTP 200 and a response containing `workflow_run_id`, `run_url`, and `html_url`. Android currently discards the dispatch response and polls latest runs by timestamp. But Android pins API version `2022-11-28`; verify the response contract under the actual version before replacing polling with the returned run ID.
- Fine-grained dispatch permission is Actions: write; uploading request files additionally requires Contents: write. Keep privileged credentials out of distributed clients.
- Audit update: `1a7c31a3b33d426d736b666386a3a5a91fec0047`.
- No production code changed. Next: controlled test of per-request branch checkout and dispatch response semantics; compare against backend transport; then concurrency stress tests.


## Request queue design refinement — twelfth pass (2026-12-27)

- Android currently overwrites shared `jobs/current_job.json`, dispatches without request identity, then guesses the run by recent timestamp. Renderer reads that shared file. The race is confirmed in current main source.
- Preferred first prototype (no separate backend): immutable `jobs/requests/<uuid>.json` per request on main; dispatch inputs include `request_id`, `job_path`, `payload_sha256`, and quality. Workflow validates path, ID and digest; renders exact payload without rewriting shared current_job.json; manifest records identity; Android polls exact workflow run and verifies manifest before export.
- Preserve contract `job_id: "reel_app"`; add separate `request_id`.
- GitHub workflow concurrency must use `queue: max`, not default single-pending behavior (which cancels/replaces an older pending run). Current docs permit up to 100 pending. However ordering is based on when runs start waiting on concurrency, not exact dispatch time; strict submission FIFO is not guaranteed. Do not promise strict FIFO until an explicit dispatcher/sequence coordinator is implemented.
- Current GitHub dispatch docs specify a response with `workflow_run_id`; Android pins API `2022-11-28`, so verify response compatibility before depending on it.
- Source audit update commit: `2fa37622a17f22a1c5467146ae16807a54a65328`.
- No production code changed. Next: prototype and test unique payload file + digest + exact run ID + queued concurrency; then interleaved multi-request test. User's "Go on" authorizes continued planning/research, not merge or production deployment.


## Per-request branch prototype plan — twelfth pass (2026-12-27)

- Preferred design: UUID request ID + temporary branch `render-request/<uuid>` from captured main SHA + immutable `jobs/requests/<uuid>.json` + SHA-256. Dispatch against branch ref with ID/path/digest inputs; workflow validates all identity data and renders only that file.
- Per-request branches avoid concurrent app clients racing to update one shared main branch. Delete branch after terminal state and verified artifact; cleanup failure is retryable.
- Workflow-level shared concurrency group with `queue: max` gives one active render and up to 100 pending. GitHub ordering is FIFO by when runs start waiting, not dispatch time; strict submission FIFO needs a central dispatcher and durable sequence. Don't promise strict FIFO from concurrency alone.
- Current dispatch docs show response workflow_run_id under API version 2026-03-10; app pins 2022-11-28. Test/upgrade deliberately; otherwise correlate using branch/head SHA plus request input, never timestamps alone.
- Research record commit: `e955033d0c5368441dc1aacfc6bde3743e78bd47`.
- No production code changed and no real workflow dispatch launched; current connector lacks workflow-dispatch write action.
- Next permitted work: create an isolated prototype branch and test contract changes only after explicit implementation approval; don't merge or deploy without authorization.


## Unified research-driven phases and job handoff — 2026-12-27

The six job-management concerns are integrated into the A0–A8 architecture roadmap, not tracked as a disconnected backend project. No paid backend is planned for the current private/small-use direction. The job/API contract, immutable payload, exact run correlation and artifact identity are prerequisites to A1 and required again in A7/A8.

### Job identity and queue design

- Confirmed current Android code overwrites shared `jobs/current_job.json`, dispatches only quality, then guesses the run by event/timestamp. Renderer reads the same shared file. This is a correctness blocker for concurrent requests.
- Target: UUID `request_id` separate from existing contract marker `job_id = "reel_app"`; immutable `jobs/requests/<request_id>.json`; SHA-256; workflow inputs for request ID/path/digest/quality; workflow validates and renders exact payload; manifest/timings record request ID, digest, renderer commit and run ID; Android polls exact run and verifies manifest before export.
- Preferred GitHub-only prototype: unique temporary branch per request from a captured main commit, containing its immutable request file. Dispatch `ref` is branch/tag, not raw SHA. Clean branch only after terminal status and verified delivery.
- Use GitHub concurrency `queue: max` for one active render and pending runs. Do not promise strict submission FIFO: GitHub documents order by when runs begin waiting, not exact submit time. Strict FIFO would need durable sequencing and a central dispatcher.
- Test dispatch response under Android's pinned API version before using returned `workflow_run_id`; exact branch/ref and request input are fallback correlation fields. Timestamp/event are secondary only.
- Acceptance: single job, 2/3 concurrent jobs, duplicate/retry, invalid path/digest/ID, failure/timeout/cancel/cleanup, exact manifest/artifact match and Android device E2E.

### A0–A8 phase status (truthful snapshot)

| Stage | Status | Evidence already available | Remaining work |
|---|---|---|---|
| A0 Source audit | In progress | Eight repos pinned/inventoried; selected implementation subsystems, tests/CI inventories and licence risks inspected | Finish file-level relevant source/test/dependency/CI coverage, especially large HyperFrames, Remotion and Three.js |
| A1 Real baseline | In progress — implementation PRs open | Confirmed shared-payload race and timestamp-only run matching; draft Android PR #14 and renderer PR #11 introduce immutable UUID payload branches, SHA-256 validation, exact dispatch run ID, and manifest/timing correlation | CI; controlled dispatch; verify MP4/manifest; one-, two-, three-request interleaving; device E2E and measured baseline |
| A2 Scene contract | Proposed | Engine-neutral field set and example documented | Formal schema, fixtures, validator, legacy translation and capability/error tests |
| A3 Controlled prototypes | Not started | Three benchmark scene briefs and candidates selected | Build comparable prototypes and measure quality/performance/resources |
| A4 Engine decision | Blocked | Candidate roles, licence gates and scorecard documented | A0/A3 evidence and written decision |
| A5 Adapter integration | Not started | Adapter boundaries proposed | Integrate only benchmark-selected adapter; retain legacy contract |
| A6 AI Director intelligence | Not started | Semantic/causal/narration requirements documented | Three-topic semantic QA |
| A7 Performance + Android E2E | Partially prepared | Timing instrumentation merged; current handoff defect identified | Implement identity/queue, run correlation, manifest verification, concurrency/device tests and measured optimization |
| A8 Product acceptance | Not started | Acceptance checklist and visual scorecard documented | Regression, media, visual, multi-request, device and user sign-off |

No reliable overall percentage: stages have unequal scope and most are not complete. Planning/research documents do not count as implementation or acceptance.

### Immediate execution order

1. Finish A0's remaining relevant source/test/licence coverage.
2. Implement the smallest safe job-identity and immutable-payload change in a reviewable PR; include workflow inputs, validation and manifest identity.
3. Add exact dispatch/run correlation and serialized concurrency with truthful FIFO caveat.
4. Run CI and then real one-, two- and three-request workflow tests; verify artifacts and Android delivery.
5. Close A1 only after real baseline evidence exists.
6. Continue A2–A4 prototypes and engine decision; do not begin production adapter migration before benchmark/licence gates.

### Updated plan source

- Architecture and migration plan: `docs/ARCHITECTURE_AND_MIGRATION_PLAN.md` (includes Sections 14–15 for job handoff and phase ledger).
- Source audit: `docs/SOURCE_CODE_AUDIT_LOG.md`.
- No production code changed in this documentation update. New production PRs remain subject to CI and review; no merge without explicit user approval.



## A1 real Android-to-renderer handoff — 2026-12-27

- Renderer A1 PR #11 merged as `5548a874a4d1a8731a4b5ee14ff858bacaba4f64`; renderer main push run #127 (ID `52135754605`) passed.
- Android A1 PR #14 merged as `1ce7f987d0c96dc993aeb90ca3edd824f7f7817b`; branch-head Android CI run #66 (ID `52134249855`) passed before merge.
- User device run completed successfully: workflow run ID `52135968766`; request ID `3e9144cc-3d8d-4385-aff2-9fd78115c248`; payload SHA-256 `607617c72d89c15c6b5943d383922a9c954b5ffe11280cdfc7f426d572f4b656`.
- Device log confirms exact workflow run ID returned, successful renderer conclusion, artifact download, manifest request/run identity verification, MP4 extraction/export and request-branch cleanup. Total pipeline duration 100.073 seconds.
- User-provided MP4: 720x1280, 30 FPS, approximately 17.5 seconds, H.264/AAC. This confirms one real end-to-end request, not multi-request concurrency correctness or visual product acceptance.
- A1 remains open for two-/three-request interleaving, duplicate/retry/failure/cancel/cleanup scenarios, measured stage-level baseline and user visual acceptance. Do not mark A1 fully accepted yet.

## A2 scene contract implementation — 2026-12-27

- Draft PR #12: https://github.com/mandeep811226-ship-it/ai-video-renderer/pull/12
- Branch `a2-scene-contract`; head `680418f1626685a2aa4cb9bf5ddd4c7a52ee691b`.
- Added JSON Schema v1, dependency-free validator, canonical scene hash, legacy Director scene translator, adapter capability compatibility checks, engine-intake fixture and unit tests.
- Translator preserves the full legacy scene verbatim under `extensions.x-motion-legacy`; missing camera/environment/lighting semantics are explicitly marked unspecified rather than invented.
- New contract is not connected to production rendering. No engine selected and no production output changed.
- CI run is pending. A2 is draft/in progress, not complete; exit requires CI green, schema/validator/compatibility tests, and legacy workflow regression evidence.



## A3 controlled visual benchmark inputs — 2026-12-27

- Draft PR #13: https://github.com/mandeep811226-ship-it/ai-video-renderer/pull/13
- Added canonical scene briefs for mountain climb, cinematic environment and four-stroke engine cutaway.
- All three briefs use A2 scene contract v1, 300 frames at 30 FPS, same 9:16 canvas and required feature declarations.
- Added fixed-condition benchmark protocol, candidate matrix, weighted visual scorecard, hard quality gates, reproducibility and performance telemetry requirements.
- Added CI tests validating manifest consistency, scene contract validity and unique IDs.
- No candidate engine has been benchmarked yet. No engine selection or visual quality claim is made. A3 remains in progress until candidate renders, measurements and reviews exist.



## A3 prototype implementation started — 2026-12-27

- PR #13 now also contains an isolated Three.js browser prototype and a dedicated Playwright/Chromium benchmark workflow.
- Prototype scenes cover mountain climb, layered forest environment and four-stroke engine cutaway. Each is captured at 720x1280, 30 FPS, 300 frames and encoded to H.264.
- The dedicated workflow caches the Chromium browser, installs English/Devanagari/math font coverage, captures all frames, records per-frame capture statistics and encode time, and uploads MP4/JSON artifacts.
- This is a first prototype implementation, not a completed engine comparison. Visual scoring, mechanical correctness review, repeated-run measurements and HyperFrames/GSAP and Manim comparison remain pending.

## MOTION asset library — categorized delivery plan (2026-12-28)

The asset library is a reusable, local-first SVG collection for HyperFrames scenes. Each asset must have catalog metadata, documented actions, a stable anchor/pivot, source and licence provenance, and `approved: false` until visual review. Production scenes may use only approved assets. Preview scenes may exercise unapproved assets. Missing names or unsupported actions must fail loudly; no generic substitute is permitted.

### Batch 1 — Core story primitives (implemented; visual correction in progress)
- People: man, woman (idle and walk)
- Animals: bird (fly)
- Nature: tree (sway), sun (glow)
- Weather: cloud (drift)
- Buildings: house (static)
- UI: arrow (draw), label (appear)

### Batch 2 — People and everyday roles
- People: child, teenager, older adult, teacher, student, doctor, nurse, farmer, worker, engineer, scientist, driver, police officer, firefighter, shopkeeper, presenter, family group
- Actions: idle, walk, run, point, wave, sit, stand, carry, read, write, talk, work
- Variants: front/side/three-quarter only where needed; inclusive body silhouettes and clothing without caricature.

### Batch 3 — Landscapes, terrain and natural environments
- Terrain: mountain, hill, valley, cliff, cave, island, riverbank, lake, waterfall, ocean, beach, desert, snowfield
- Vegetation: grass patch, bush, flower, crop row, pine tree, palm tree, deciduous tree, cactus
- Environment layers: foreground/midground/background terrain, rocks, soil cross-section, sky gradient and horizon
- Actions: water flow, leaf flutter, plant grow, terrain reveal, parallax-ready static layers.

### Batch 4 — Buildings, rooms and civic places
- Homes: hut, apartment block, house variants, school, classroom, hospital, clinic
- Civic/commercial: office, factory, shop, market, bank, station, airport, bridge, road, temple/gurdwara/church/mosque as neutral architectural structures
- Interiors: room, desk, chair, table, bed, shelf, window, door, stairs, whiteboard
- Actions: door open, lights on/off, construction reveal, smoke/steam only when scene-appropriate.

### Batch 5 — Transport and machines
- Road: bicycle, motorcycle, car, bus, truck, tractor, ambulance, fire engine
- Rail/air/water: train, metro, airplane, helicopter, boat, ship
- Mechanisms: wheel, gear, axle, lever, pulley, crankshaft, piston, valve, belt, motor, battery, generator
- Actions: wheel rotate, piston reciprocate, gear rotate, vehicle travel, propeller spin; mechanical relationships must be geometrically coherent.

### Batch 6 — Science, education and lab equipment
- Lab: beaker, test tube, flask, dropper, microscope, telescope, thermometer, balance, magnet, battery, bulb, switch, wire
- Biology: cell, nucleus, mitochondrion, chloroplast, leaf cross-section, flower anatomy, human heart, lungs, brain, skeleton, digestive tract
- Physics/chemistry: atom, molecule, circuit, wave, ray, force vectors, reaction vessel, periodic-table tile
- Maths: axes, graph, geometric solids, compass, ruler, protractor, fraction tiles, number line
- Actions: pour, bubble, glow, rotate, connect, pulse, grow, reveal.

### Batch 7 — Daily objects, tools and materials
- Furniture and household: lamp, fan, clock, phone, laptop, book, cup, bottle, plate, cooking pot, refrigerator, washing machine
- Tools: hammer, screwdriver, wrench, saw, spanner, shovel, plough, scissors, paintbrush
- Materials: wood, metal, glass, plastic, fabric, paper, soil, stone, water, oil
- Actions: open/close, switch, rotate, cut, pour, assemble, disassemble.

### Batch 8 — Food, agriculture and commerce
- Food: grain, wheat, rice, bread, fruit set, vegetable set, milk, egg, water glass, meal plate
- Agriculture: seed, sprout, crop, irrigation channel, field, silo, livestock, dairy tools
- Commerce: coin, banknote, wallet, cash register, shopping basket, parcel, delivery box, storefront sign
- Actions: plant, grow, harvest, weigh, exchange, pack, deliver.

### Batch 9 — Animals and ecosystems
- Domestic: dog, cat, cow, buffalo, goat, sheep, horse, hen, duck, fish
- Wild: elephant, tiger, lion, deer, monkey, bear, snake, frog, turtle
- Birds/insects: pigeon, crow, sparrow, eagle, butterfly, bee, ant, mosquito
- Ecosystem: nest, hive, web, burrow, pond life, food-chain arrows
- Actions: walk, run, fly, swim, flap, hop, graze; gait and wing pivots require frame-by-frame review.

### Batch 10 — Weather, space and earth systems
- Weather: rain cloud, storm cloud, lightning, raindrop, snowflake, wind, rainbow, fog
- Space: moon, stars, planets, earth, satellite, rocket, orbit path, constellation
- Earth systems: volcano, tectonic plates, water cycle set, atmosphere layers, sun-earth-moon system
- Actions: orbit, rotate, rain, drift, erupt, flow, illuminate.

### Batch 11 — UI, diagrams and data storytelling
- UI: speech bubble, thought bubble, card, badge, pointer, cursor, button, panel, timeline, progress marker
- Diagram: bracket, connector, dashed path, callout, numbered marker, legend, divider, comparison frame
- Data: bar chart, line chart, pie chart, table, axis, grid, trend arrow
- Actions: draw, appear, highlight, count-up, trace, reveal.

### Batch 12 — Advanced cinematic and specialist sets
- Scene kits: city street, village, classroom, hospital ward, farm, forest, mountain trail, factory floor, laboratory, road junction
- Effects: dust, steam, smoke, sparks, glow, shadow, light beam, reflection, water ripple, debris
- Characters/props: crowd silhouettes, audience, team group, stage, podium, camera, microphone
- Specialist topic packs added only against real use cases and with provenance review.

### Delivery gates for every batch
1. Add SVGs under `hyperframes/assets/<category>/<name>.svg`; no remote runtime asset URLs.
2. Add catalog entries with name, category, tags, actions, size, anchor, source, licence and `approved: false`.
3. Separate articulated parts and define real pivots; character limbs must have shoulder, elbow, hip, knee and foot control points where the action needs them.
4. Use one consistent palette, outline width and visual language within the core library; specialist packs may extend only through a documented design-system decision.
5. Add a preview page showing every new asset and each supported action; add deterministic test scenes for interactions.
6. Render contact sheets at 0.5-second intervals; check clipping, overlap, joint integrity, foot/ground contact, semantic recognisability and seeking determinism.
7. Run lint, composition checks, media decode and workflow CI. Inspect actual frames and watch representative videos before marking a batch visually accepted.
8. Keep assets unapproved until explicit review; do not enable production use by default.
9. Merge each batch only after CI and visual acceptance. Do not bundle unfinished batches into a single giant merge.

### Status
- Batch 1 files and preview/test compositions exist; first full CI run passed. Contact-sheet review found a walk-scene layout collision (character intersects tree). Corrected scene layout is being rerun. Articulation and planted-foot quality remain an explicit acceptance gate, not yet claimed complete.
- Batches 2–12 are a planned inventory, not implemented assets. Their entries must not be marked complete or production-approved.


## Stage 2 update — local-only media decision (2026-12-29)

### Storage architecture decision
- The product owner selected **local-only storage**.
- Original source videos and project media must remain on the Android device.
- Do not upload source media to Backblaze B2, Cloudflare, GitHub Actions artifacts, or another remote storage service.
- Do not use a remote renderer path that requires transferring original media off-device.
- GitHub Actions remains a development CI/test environment only; it is not the production media storage or render backend.
- Future rendering architecture must execute locally on Android (or another explicitly user-controlled local device). Evaluate device capability and implementation constraints honestly; do not claim local rendering is complete until actual-device tests pass.

### Verified Stage 2 test results
- Stage 2 test workflow run #4 passed: contract tests, edit-plan renderer tests, render-request tests, and full Python test suite.
- Stage 2 test workflow run #5 passed after adding an actual FFmpeg integration test.
- The new integration test generates a temporary source video with audio, renders a selected five-second source range through edit-plan-v1, and verifies MP4 video/audio streams, duration, and manifest with ffprobe.
- This validates the renderer subset in CI only. It does not establish Android-to-renderer integration or on-device rendering.

### Next implementation direction
- Replace the prior remote-media handoff assumption with a local Android project-media repository.
- Import source videos via Android content URI into app-private project storage; compute SHA-256 and probe duration/dimensions.
- Keep edit-plan media references bound to local project media IDs and verified local file identities.
- Add Android picker/workspace integration and local preview/render execution in subsequent steps.
- Keep existing remote GitHub renderer code isolated as development/test infrastructure; do not send source media to it.
