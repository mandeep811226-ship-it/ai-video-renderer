# MOTION AI Video Editor — Source Reuse Research (Initial Code-Level Audit)

Date: 2026-12-29
Target product: Android-first, local-first AI-assisted video editor with editable timeline, conversational revisions, optional AI APIs, and local rendering.

## Executive decision

Do not copy any of the six projects wholesale. Build one MOTION-owned, versioned edit-plan/command contract and selectively adapt reusable algorithms and workflows.

Best immediate technical reference and permissive-code candidate: **MakeMyClip/editor (MIT)**.
Best AI editing orchestration reference: **FireRed-OpenStoryline (Apache-2.0)**.
Strong architecture references but copyleft constraints: **OpenChatCut (AGPL-3.0-or-later)** and **Pireel (AGPL-3.0-only)**.
Do not incorporate into a commercial MOTION codebase without a separate written commercial licence: **BaoCut**.
Do not use in a commercial product: **SeeCut (PolyForm Noncommercial 1.0.0)**.

The six repositories are desktop/web/CLI/agent systems, not drop-in Android libraries. Their commands, schemas, prompts, test cases and editing workflows are more reusable than their full applications.

## Inventory and audit scope

GitHub recursive trees were retrieved for each repository's default branch. Counts below are repository-tree file counts, not counts of source files alone.

| Repository | Default branch | Files in tree | Approx. tracked size | Main technologies / layout |
|---|---|---:|---:|---|
| FireRedTeam/FireRed-OpenStoryline | main | 141 | 1.2 MB | Python, FastAPI, LangChain-style agent nodes, prompts, web UI, FFmpeg |
| 0xsline/OpenChatCut | main | 3,159 | 89 MB | TypeScript/React, Electron, Remotion, WebGL/GLSL, MCP, FFmpeg, local model assets |
| JimLiu/baocut | main | 13,834 | 245 MB | TypeScript, Rust workspace, desktop app, WASM/native media, model runtime |
| pireel/pireel | main | 992 | 9.7 MB | TypeScript/React packages, editor engine/UI, timeline, captions, ONNX Runtime Web |
| MakeMyClip/editor | main | 404 | 5.7 MB | TypeScript, FFmpeg CLI, local whisper.cpp, MCP, browser timeline |
| YeJe-cpu/SeeCut | main | 47 | 0.36 MB | Agent skill, Markdown specs, Python/Node scripts, HyperFrames, external video judge |

Important scope qualification: this is a repository-wide inventory plus targeted source inspection of the critical modules and manifests. It is **not yet a line-by-line audit of every source file** in the two very large monorepos (OpenChatCut and BaoCut) or all transitive dependencies. Those require staged subsystem audits before any code is copied. Tree contents and default branches can change; pin exact commit SHAs before integration.

## Repository findings

### 1. MakeMyClip/editor — MIT — strongest direct-reuse candidate

Source paths inspected:
- `src/timeline/schema.ts`, `ops.ts`, `composition.ts`, `document-store.ts`, `run-plan.ts`
- `src/tools/add-captions.ts`, `silence-remove.ts`, `trim.ts`, `zoom-pan.ts`, `adjust.ts`, `transition.ts`, `overlay.ts`
- `src/transcribe/whisper.ts`
- `src/ffmpeg/args/render.ts`
- `skills/editor/SKILL.md`, `skills/editor/references/captions.md`, `effects.md`, `timeline.md`
- `tests/` includes timeline, captions, silence, transitions, color, interchange and safety coverage.

What it provides:
- Command-driven editing rather than UI automation.
- Timeline/document operations with undoable steps.
- Local word-level transcription through whisper.cpp.
- Silence removal, transcript cuts, repeated-take removal, captions, reframe, zoom/pan, color adjustment, transitions, overlays, audio and export.
- MCP/CLI tool surface and a browser timeline UI.
- Tests and explicit safety/tool-registry patterns.

MOTION reuse:
- **Adapt** the command taxonomy, operation boundaries, timeline validation ideas, edit receipts/undo semantics, test cases and skill instructions.
- **Potentially port** small pure timeline algorithms after checking their dependencies and tests.
- **Do not embed the Node application or its CLI unchanged in Android.** Its Node/FFmpeg/whisper.cpp runtime is not a native Android integration.
- Keep MOTION's Kotlin app and Python/FFmpeg renderer as execution targets; translate the shared edit contract into Kotlin and renderer adapters.

Improvements for MOTION:
- Define a language-neutral JSON schema with integer frame/timebase representation, stable IDs, preconditions, operation receipts and reversible patches.
- Add Hindi/English mixed-language transcript tests, Devanagari shaping, word-boundary-safe cuts and low-memory Android tests.
- Separate preview-quality rendering from final export.
- Add per-operation visual QA snapshots and audio loudness checks.

Status: **A — prototype from patterns / candidate algorithms after file-level review.** MIT permits reuse subject to retaining copyright and licence notices. Audit bundled fonts, sample media and transitive dependencies separately.

### 2. FireRedTeam/FireRed-OpenStoryline — Apache-2.0 — strongest AI-director reference

Source paths inspected:
- `src/open_storyline/nodes/core_nodes/plan_timeline.py`
- `speech_rough_cut.py`, `search_media.py`, `render_video.py`, `recommend_effects.py`
- `node_schema.py`, `node_manager.py`, `agent.py`
- `prompts/tasks/` and `.storyline/skills/`
- `requirements.txt`, `agent_fastapi.py`, `config.toml`

What it provides:
- Node-based workflow orchestration for loading media, ASR, clip understanding, filtering/grouping shots, timeline planning, BGM selection, effects recommendations and rendering.
- Explicit input schemas and node state.
- Speech rough-cut logic that converts model suggestions into cut ranges and recalibrates transcript times after removed ranges.
- Media search and clip-understanding prompts.
- Editing skills for default workflows, speech rough cuts, subtitle imitation and style profiles.
- Apache-2.0 project licence.

MOTION reuse:
- **Adapt concepts and selected prompt/algorithm code** for AI analysis stages and explainable planning.
- Rebuild the orchestration around MOTION's own typed edit-plan schema; do not transplant the 150 KB FastAPI monolith or full Python dependency graph into Android.
- Reuse node separation ideas: ingest → probe → transcribe → understand → suggest → validate → preview → execute.
- Keep external media downloads and API calls behind explicit provider interfaces and user approval.

Improvements:
- Require provenance for each B-roll recommendation (source URL, licence/usage rights, matching transcript range, relevance score).
- Separate model suggestions from deterministic timeline execution.
- Make each node restartable and idempotent; cache results by media hash/model version.
- Add confidence thresholds and human approval for destructive cuts.
- Ensure no generated transition or remote model call is silently assumed free.

Status: **A for architecture/prompt research; B for code extraction pending dependency and function-level tests.** Apache-2.0 requires licence/NOTICE preservation and change notices for modified files.

### 3. 0xsline/OpenChatCut — AGPL-3.0-or-later — excellent architecture reference, do not copy into proprietary app without licence decision

Source inventory highlights:
- `src/editor/`, `src/agent/`, `src/library/`, `src/transcript/`, `src/captions/`, `src/gl/`
- `remotion/`, `server/`, `desktop/`, `cli/`, `skills/`, `tests/`
- README architecture describes immutable timeline state, command layer, proposal-based application, agent tools, MCP, Remotion preview/render, WebGL/GLSL, local project storage and export to MP4/FCPXML/SRT.
- Package manifest requires Node >=24.22.1 and uses React/Electron/Remotion; project licence is AGPL-3.0-or-later.

What is useful:
- Shared editor core independent of UI and LLM.
- Immutable timeline and command/proposal application model.
- Agent tools mapped to real timeline operations.
- Motion graphics/effects/LUT/sound library organization.
- WebGL shader-based effects and extensive tests.
- Strong examples for agent approval, undo, transcript-aware editing and local-first project storage.

MOTION reuse:
- **Reference architecture and behaviour only** unless MOTION deliberately adopts AGPL obligations or obtains another licence.
- Independently implement the same general ideas in Kotlin/Python; do not copy source code, assets, shaders, tests or substantial text.
- Study the operation categories and validation patterns to improve our own schema.

Status: **B — architecture reference only pending legal/product licensing decision.** AGPL is a strong copyleft licence; network use and distribution implications require legal review for the intended product.

### 4. JimLiu/baocut — BaoCut Community License — do not incorporate code into MOTION without written commercial licence

Source inventory:
- 13,834 files; TypeScript monorepo plus substantial Rust crates, WASM/native components, models, templates and desktop app.
- README describes a video editor built for agents: CLI, MCP and skill share a command catalogue; the agent edits a real timeline; human and agent share transactions/undo; explicit scope, access mode and budget; local ASR and media workflows.
- Workspace includes video engine, compositor, media core, motion, caption scene, audio DSP, model runtime and render graph.
- License text says personal research/learning and internal business use are permitted, and content creation is permitted; commercial distribution of BaoCut or incorporating its code/engine into a commercial product/library/SDK/service requires a separate written commercial licence.

What is useful:
- Excellent product design: one command gateway shared by AI and human editor.
- Capability/status doctor, explicit approval scopes, transaction/undo, receipts and incremental render cache.
- Rust media engine and model-runtime architecture are useful study references.
- Local speech/audio model packaging and capability checks.

MOTION reuse:
- **Do not copy or adapt code, binaries, templates or bundled original materials into MOTION** for a commercial product without written permission.
- We can independently implement general concepts and interoperable behaviours; avoid copying expressive code or distinctive docs/templates.
- Consider asking the author for a commercial licence if a specific subsystem proves uniquely valuable.

Status: **C — reference only; code reuse blocked absent written commercial licence.**

### 5. pireel/pireel — AGPL-3.0-only — rich editor-engine reference, avoid code reuse unless licensing strategy changes

Source paths inspected:
- `packages/studio-engine/src/agent-timeline.ts`
- `caption-animations.ts`, `caption-presets.ts`, caption layout/Fx/highlight modules
- `editor-document/`, `agent-surface-v3/`, `nle-export/`, `video-edit/render.ts`
- `packages/studio-ui/`, `packages/studio-engine/`, `apps/studio-oss/`
- README describes embeddable editor with canvas, timeline, transcript, captions, assets, AI chat and editing tools; host supplies model/transcription/generation/persistence providers.
- Runtime includes ONNX Runtime Web, MediaPipe, Mediabunny, React and browser-oriented services.
- Root and studio-engine licences are AGPL-3.0-only.

What is useful:
- Strong editor document model and pure agent timeline executor.
- Typed commands and receipts.
- Caption animation, presets, layout metrics and document edit operations.
- Provider abstraction and embeddable editor boundaries.
- ONNX/MediaPipe-based optional visual processing.
- Timeline interchange/export concepts.

MOTION reuse:
- **Reference architecture only** unless a separate compatible licensing path is approved.
- Not a drop-in Android UI; it is a TypeScript/React/browser stack.
- Reimplement desired contracts in Kotlin/JSON and use native Android/FFmpeg executors.

Status: **B — architecture reference only; AGPL legal review required before any copying.**

### 6. YeJe-cpu/SeeCut — PolyForm Noncommercial 1.0.0 — no commercial reuse

Source paths inspected:
- `skill/seecut/SKILL.md`
- `references/00-总纲.md` through `11-无据段画法参考.md`
- `scripts/agy_judge.py`, `geom-check.mjs`, `render.mjs`, `sfx.py`, `sfx_ledger.py`, `jianying_plan.py`
- `assets/hf-hw/hf-hw.js`, CSS and JSON schemas.
- README says it is a talking-head → high-energy short-form workflow using direct video understanding, pairwise review, iterative improvement, real evidence and a style system (design tokens → component library → decision table → shotbook).
- It reports macOS-only testing and a 20–30 second sample can take about an hour due to repeated AI review loops.
- Licence is PolyForm Noncommercial 1.0.0; README states commercial licensing contact is available.

What is useful conceptually:
- Pairwise comparison can be more reliable than asking a model for an absolute quality score.
- Hard-fail visual checks before subjective review.
- Design tokens and shot-by-shot plans.
- Evidence-first B-roll rather than fabricated UI.
- Delivery report and bounded iteration.

MOTION reuse:
- **Do not copy code, scripts, skill text, assets or templates into a commercial product.**
- Independently implement general QA ideas (pairwise review, geometry checks, evidence provenance) without copying protected expression.
- Not suitable as a direct Android pipeline: relies on Claude/Antigravity CLI, HyperFrames and macOS-tested setup; reported review loop is slow.

Status: **C — concept reference only; commercial code reuse blocked by noncommercial licence.**

## Cross-project synthesis: what MOTION should build

### Common architecture worth adopting independently

1. One canonical editable project document and JSON edit-plan schema.
2. A command gateway shared by AI and manual UI operations.
3. Immutable or transaction-based changes with undo/redo and operation receipts.
4. Proposal mode: AI suggests a patch; user approves/rejects; executor applies only validated changes.
5. Pluggable analysis nodes: media probe, ASR, shot detection, speaker/face tracking, silence detection, semantic search, B-roll matching.
6. Pluggable render adapters: Android Media3/native effects for preview and phone export; existing Python/FFmpeg renderer for supported complex exports.
7. A reusable skill/template library: editing recipes, caption presets, colour looks, transitions, audio chains and B-roll rules.
8. Quality gates: timeline validity, no missing media, subtitle safe areas, text overflow, audio peak/loudness, export integrity, sampled-frame review.
9. Provenance and rights: record source, creator, licence, permitted usage, download time and attribution for every external B-roll/music/font asset.
10. Local-first by default; optional AI APIs for tasks that exceed on-device capability.

### What not to build

- Do not integrate several complete desktop editors into the Android app.
- Do not make GitHub Actions the per-video rendering service.
- Do not execute arbitrary model-generated shell/FFmpeg commands.
- Do not assume an AI API can fetch arbitrary online footage legally.
- Do not bulk-copy assets, fonts, sounds or templates without checking their individual licences.
- Do not start by porting a 3,000–14,000-file desktop codebase to Android.

### Recommended first proof of concept

Use MakeMyClip's MIT-licensed workflow patterns plus FireRed's Apache-licensed planning ideas to implement a small MOTION-owned plan:
- ingest one local talking-head video;
- generate transcript with word timestamps;
- propose silence/retake cuts (never auto-apply destructive cuts without preview/approval);
- generate captions;
- add one configurable punch-in;
- render via the existing renderer;
- save a reversible edit report and verify the MP4/audio.

Only after this passes on a real sample should B-roll retrieval and advanced visual effects be added.

## Current MOTION repository cleanup assessment

The current `ai-video-renderer` main branch still contains legacy animation/motion-generation material (HyperFrames prototypes, animation demos, old research/status docs, scene schemas and asset catalogues). However, **none of these files has been proven useless merely by its name**. Some contain useful reusable rendering code, font handling, FFmpeg integration, QA workflows or licences. The camera-parallax work is on a separate unmerged draft PR and is not part of main.

No files have been deleted in this research branch. Before deletion, prepare an exact candidate list with:
- path;
- last reference/import/workflow use;
- whether it contains reusable code or unique assets;
- replacement or archive destination;
- risk if removed.

Delete only confirmed obsolete files after explicit path-level approval. Prefer moving old prototypes to an archive branch/tag or a clearly named archive directory before permanent deletion. Do not delete user footage, licences, shared assets or files still referenced by workflows.

## Source links

- https://github.com/MakeMyClip/editor
- https://github.com/FireRedTeam/FireRed-OpenStoryline
- https://github.com/0xsline/OpenChatCut
- https://github.com/JimLiu/baocut
- https://github.com/pireel/pireel
- https://github.com/YeJe-cpu/SeeCut

## Research status

- [x] Recursive repository trees inventoried.
- [x] Key manifests, licences, README architecture and selected core source modules inspected.
- [x] Initial reuse classification and integration risks documented.
- [ ] Remaining source files in large monorepos audited subsystem-by-subsystem.
- [ ] Full dependency/SBOM and bundled-asset licence audit.
- [ ] Reproducible builds/tests run for candidate repositories.
- [ ] Candidate algorithms independently prototyped in MOTION.
- [ ] Legacy-file deletion candidates approved path-by-path.
