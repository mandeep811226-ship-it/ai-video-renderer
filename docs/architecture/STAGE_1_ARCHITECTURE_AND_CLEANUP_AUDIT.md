# MOTION Stage 1 — Architecture and Cleanup Audit

**Status:** Stage 1 cleanup applied; residual-file classification and regression verification completed on the working branch  
**Scope:** `ai-video-renderer` and `ai-video-studio-app` default branches as inspected on 2026-12-29  
**Working branch:** `stage-1/architecture-cleanup`  
**Rule:** Preserve existing render behaviour. No destructive deletion, bulk rename, dependency upgrade, merge, or production integration in this audit.

## 1. Executive decision

MOTION should remain a Python + Pillow + FFmpeg renderer controlled by the existing Kotlin Android app. The next architecture should separate responsibilities, but the current scripts must not be moved until import paths, workflow references, request handling, and tests are migrated together.

The highest-risk issue is not a lack of folders. It is contract fragmentation:

- The legacy AI Director contract describes a small, fixed visual vocabulary and scene structure.
- The universal scene contract supports a different element-based representation.
- `motion_scene_contract.py` defines a richer engine-neutral scene representation, but its integration with the current job pipeline must be established before treating it as the canonical contract.
- The Android `AiRouter.kt` contains a parallel Kotlin-side validation layer.

Stage 1 therefore recommends one future project/edit-plan contract in Stage 2, with explicit adapters for the existing formats. Stage 1 does not implement that new contract.

## 2. Repositories and current boundaries

### Renderer

Repository: `mandeep811226-ship-it/ai-video-renderer`

The inspected `main` tree contains 114 entries (files and directories). Its production path is currently centred on:

1. `jobs/current_job.json` or an immutable request under `jobs/requests/`
2. `scripts/verify_render_request.py` for Android request verification
3. `scripts/generate_images.py` for scene validation and image/frame preparation
4. `scripts/motion_engine.py` for animated visuals
5. `scripts/render_ffmpeg.py` for narration, clip assembly, audio verification and MP4 output
6. `.github/workflows/build-reel.yml` for orchestration and artifact upload

The workflow also runs legacy, universal-scene, animated-scene and generic-visual demos on non-dispatch events. Those fixtures are active regression coverage, not disposable clutter.

### Android app

Repository: `mandeep811226-ship-it/ai-video-studio-app`

The inspected `main` tree contains the Android app, build workflow and branding. The current boundary is:

- `StudioScreen.kt`: user interface and render state.
- `AiRouter.kt`: AI request and current plan validation.
- `GitHubRenderClient.kt`: creates immutable request branches, writes request JSON, dispatches the renderer workflow, polls the run, downloads and verifies artifacts.
- `KeyVault.kt`: API key and export configuration.
- `ExportHelper.kt`: Android export handling.
- `EventLogger.kt`: operational logging.
- `.github/workflows/build-apk.yml`: APK build.

The Android app should remain a thin project client. Do not move media discovery, orchestration, or renderer logic into the Android UI.

## 3. Current renderer file map and decisions

| Current path | Current role / evidence | Stage 1 decision | Target location |
|---|---|---|---|
| `scripts/motion_engine.py` | Imported by image generation and renderer; renders animated visuals | Keep; migrate only with import compatibility | `engine/motion/motion_engine.py` |
| `scripts/motion_rules.py` | Motion functions used by motion engine | Keep | `engine/motion/motion_rules.py` |
| `scripts/typography.py` | Font resolver used by renderer and tests | Keep | `engine/visuals/typography.py` |
| `scripts/universal_scene.py` | Universal scene validation and Pillow drawing; called by image generation and FFmpeg path | Keep; backward-compatible adapter required | `engine/visuals/universal_scene.py` |
| `scripts/generate_images.py` | Validates job, creates scene visuals and manifest state | Keep; later split orchestration from drawing | `engine/pipeline/prepare_job.py` |
| `scripts/render_ffmpeg.py` | Reads current job, creates narration, assembles clips and final video | Keep; later split audio/render/export | `engine/render/render_ffmpeg.py` |
| `scripts/verify_render_request.py` | Verifies request UUID, path, digest and quality; copies payload to current job | Keep; request boundary is production-critical | `app/jobs/verify_request.py` |
| `scripts/ai_director_contract.py` | Validates current Director JSON | Keep for legacy compatibility; future adapter | `contracts/adapters/legacy_director.py` |
| `scripts/motion_scene_contract.py` | Defines engine-neutral scene v1 and legacy translation | Keep; classify as experimental/parallel until integration is proven | `contracts/scene_v1.py` |
| `schemas/scene-v1.schema.json` | Universal scene JSON schema | Keep; do not overwrite | `schemas/scene-v1.schema.json` |
| `assets/registry.json` | Existing asset registry | Keep | `assets/registry.json` |
| `hyperframes/assets/` | Reusable SVG/Lottie-style assets, catalogue and licence records | Keep; audit each asset and approval status | `assets/library/` (future) |
| `hyperframes/shared/` | Shared CSS/JS runtime helpers | Keep while HyperFrames projects depend on it | `assets/runtimes/hyperframes/shared/` |
| `hyperframes/templates/` | Template documentation and retained licence provenance; the iteration-loop composition is archived | Keep documentation accurate; preserve licence record | `assets/templates/hyperframes/` (future) |
| `hyperframes/engine/` | Four-stroke engine demo project | Archived with its workflow; retained as experiment evidence | `archive/experiments/hyperframes-engine/` |
| `hyperframes/asset-preview/` | Asset library preview project | Archived with its workflow; retained for reference | `archive/experiments/asset-preview/` |
| `hyperframes/asset-walk/` | Character walk experiment | Archived with its workflow; mascot walk remains unapproved | `archive/experiments/asset-walk/` |
| `prototypes/a3/browser/` | Three.js/Playwright benchmark prototype | Archived; benchmark evidence remains under `benchmarks/a3/` | `archive/experiments/a3-browser/` |
| `benchmarks/a3/` | Benchmark scenes, manifest and results template | Keep as evidence; do not delete with prototype | `benchmarks/a3/` |
| `jobs/current_job.json` | Active renderer input and workflow staging destination | Keep; not obsolete | `jobs/current_job.json` until Stage 2 |
| `jobs/*.json` demos | Workflow regression/demo inputs | Keep until workflow tests are redesigned | `jobs/examples/` (future) |
| `fixtures/` | Scene contract fixture | Keep | `tests/fixtures/` (future) |
| `tests/`, `scripts/test_*.py` | Regression coverage | Keep; later consolidate test discovery | `tests/` |
| `docs/REUSE_INDEX.md` | Existing source reuse index | Keep; do not repeat old repository audit | `docs/research/REUSE_INDEX.md` (future) |
| `docs/OPEN_SOURCE_ANIMATION_RESEARCH.md` | Earlier source research | Keep as historical record | `docs/research/` |
| `docs/SOURCE_CODE_AUDIT_LOG.md` | Existing source audit log | Keep as historical record; avoid duplicating | `docs/research/` |
| `PROJECT_STATUS.md` | Large status/history document | Consolidation candidate, not deletion | `docs/operations/PROJECT_STATUS.md` |
| `docs/ARCHITECTURE_AND_MIGRATION_PLAN.md` | Existing architecture plan | Reconcile with this architecture before replacing | `docs/architecture/` |
| `README.md` | Current minimal README | Replace later with a concise project entry point | `README.md` |

**Important:** target module paths are proposed for later stages. The five experiment directories and four associated workflows listed in Section 11 have been archived on this branch; no production module was renamed or moved.

## 4. Workflow dependency audit

### Keep as core

- `.github/workflows/build-reel.yml` is the main renderer workflow. It tests and renders the legacy path, universal gearbox demo, animated demo and generic visual demo. It also handles Android workflow-dispatch requests and publishes the artifact consumed by the app.
- `ai-video-studio-app/.github/workflows/build-apk.yml` remains the Android build workflow.

### Experimental workflows — archived and disabled

| Workflow | References | Decision |
|---|---|---|
| `a3-browser-prototype.yml` | `prototypes/a3/browser/` | Archived under `archive/experiments/workflows/`; benchmark evidence retained |
| `hyperframes-assets-batch-1.yml` | `hyperframes/asset-preview/`, `hyperframes/asset-walk/`, `hyperframes/shared/`, `hyperframes/assets/` | Archived with its two demo projects; shared runtime/assets retained |
| `hyperframes-engine.yml` | `archive/experiments/hyperframes-engine/`, `hyperframes/shared/`, archived frame-check helper | Archived with engine project and its helper scripts |
| `hyperframes-reuse-template.yml` | `archive/experiments/iteration-loop/` | Archived with the iteration-loop composition; licence notice retained |

The four workflows below have been moved out of `.github/workflows/` into `archive/experiments/workflows/`. They are preserved but are no longer active GitHub Actions workflows. `hyperframes/shared/` and `hyperframes/assets/` remain retained for future reuse and provenance.

## 5. Android-to-renderer contract map

Current request flow:

1. Android builds a JSON job and calculates SHA-256.
2. `GitHubRenderClient.createRenderRequest()` creates a unique request branch and writes `jobs/requests/{uuid}.json`.
3. `dispatchBuildReel()` starts `build-reel.yml` with request ID, path, quality and digest.
4. `verify_render_request.py` verifies identity, exact path, digest and quality.
5. Verified payload is copied to `jobs/current_job.json`.
6. Existing Python generation and FFmpeg scripts render it.
7. Android downloads the artifact and checks request ID, digest and workflow run ID before export.

This boundary must be preserved throughout Stage 1. The temporary `jobs/current_job.json` staging mechanism is not dead code: both renderer scripts currently read it. A later change may replace it with an explicit job path, but only after an end-to-end compatibility test.

## 6. Contract decisions for the next stages

Do not create another competing contract in Stage 1.

| Existing contract | Current purpose | Decision |
|---|---|---|
| `AI_DIRECTOR_CONTRACT.md` + `scripts/ai_director_contract.py` | Legacy Director JSON validation | Preserve as legacy input contract |
| `UNIVERSAL_SCENE_SCHEMA.md` + `schemas/scene-v1.schema.json` + `scripts/universal_scene.py` | Basic element-based scene | Preserve as scene-v1 |
| `scripts/motion_scene_contract.py` | Richer engine-neutral scene structure | Keep isolated pending integration proof |
| Android `AiRouter.kt` validation | Client-side validation | Keep aligned with backend; avoid duplicating business rules long term |

Stage 2 should define `edit-plan-v1` as the project-level canonical contract, with explicit adapters for existing legacy and universal scene inputs. Scene-level schemas can remain specialised payloads referenced by the edit plan. The renderer must reject unsupported features explicitly rather than silently degrade them.

## 7. Proposed target structure

This is the destination after staged migration, not a request to create empty folders now.

```text
ai-video-renderer/
├── app/
│   └── jobs/
│       └── request_handler.py
├── contracts/
│   ├── edit_plan.py
│   ├── scene_v1.py
│   └── adapters/
│       ├── legacy_director.py
│       └── universal_scene.py
├── director/
│   ├── director.py
│   ├── prompts/
│   ├── agents/
│   ├── skills/
│   └── tools/
├── media/
│   ├── analysis/
│   ├── discovery/
│   ├── providers/
│   ├── rights/
│   └── library/
├── editing/
│   ├── timeline.py
│   ├── operations.py
│   ├── transitions.py
│   └── captions.py
├── engine/
│   ├── motion/
│   ├── visuals/
│   ├── audio/
│   └── render/
├── qa/
├── schemas/
├── assets/
│   ├── library/
│   ├── templates/
│   ├── fonts/
│   └── audio/
├── jobs/
│   ├── requests/
│   └── examples/
├── tests/
│   ├── contracts/
│   ├── engine/
│   ├── pipeline/
│   └── fixtures/
├── benchmarks/
├── archive/
│   └── experiments/
└── docs/
    ├── architecture/
    ├── contracts/
    ├── research/
    └── operations/
```

Do not create all modules in advance. Add each file only when its owning Stage introduces working behaviour.

## 8. Exact cleanup proposal

### Keep

- Core Python renderer scripts and all current tests.
- Main renderer and Android workflows.
- Request verification and request payload handling.
- Scene schemas and existing demo jobs while they are part of regression coverage.
- Asset registry, provenance and licence files.
- Existing research and audit records.

### Archived together (completed)

1. `prototypes/a3/browser/` with `.github/workflows/a3-browser-prototype.yml`.
2. `hyperframes/asset-preview/` and `hyperframes/asset-walk/` with `.github/workflows/hyperframes-assets-batch-1.yml`.
3. `hyperframes/engine/` with `.github/workflows/hyperframes-engine.yml`.
4. `hyperframes/templates/iteration-loop/` with `.github/workflows/hyperframes-reuse-template.yml`.

Retain benchmark evidence, reusable source, licence files and asset provenance. The mascot walk remains unapproved and must not be promoted to the production asset library.

### Consolidate later, not delete

- Historical status and architecture documents.
- Research indexes and source audit logs.
- Repeated setup/usage documentation after checking all links and references.

### Rename/move later

Move Python modules in small groups with compatibility imports or wrappers. Update tests, workflows and Android assumptions in the same change. Do not rename `jobs/current_job.json` until request handling no longer depends on it.

## 9. Risks and unresolved checks

1. The repository has multiple scene contracts and duplicated validation between Kotlin and Python. This is the main architectural risk.
2. `build-reel.yml` has a broad regression/demo path as well as the Android dispatch path. Cleanup must preserve both until equivalent tests exist.
3. HyperFrames experiments and their workflows are archived and disabled. Their reusable code/assets remain available for deliberate later adoption.
4. The A3 prototype has its own Playwright/Three.js toolchain. Its code is not part of the production Python render path; its benchmark findings may still be useful.
5. `jobs/current_job.json` is an active staging file and must not be deleted.
6. `motion_scene_contract.py` needs an explicit integration decision before it is merged into the canonical contract.
7. The initial remote source audit did not run a local build. Subsequent branch-head GitHub Actions regression/demo runs provide CI evidence; the Android workflow-dispatch path remains unverified.
8. The Android app's current UI and render client are tightly coupled in a relatively large `StudioScreen.kt`; splitting that is not Stage 1 cleanup and should be done only when a later stage requires it.

## 10. Stage 1 completion checklist

- [x] Inspect current renderer and Android repository trees.
- [x] Identify current production render path.
- [x] Identify workflow dependencies for experimental directories.
- [x] Map core files to future modules.
- [x] Identify contract fragmentation and compatibility requirements.
- [x] Produce exact keep/archive/consolidate/move recommendations.
- [x] Obtain approval for the exact archive/move list (user approved the four groups on 2026-12-29).
- [x] Apply the approved archive in a separate, reviewable change; no permanent deletion.
- [x] Run renderer regression/demo workflow on the final Stage 1 branch head and inspect the resulting MP4 and manifest.

**Stage 1 audit result:** The approved experimental projects and workflows are archived, the production renderer path is preserved, and final-branch CI plus MP4/manifest inspection passed. No production renderer or Android implementation was changed. Stage 1 does not claim that every historical document or every archived experiment is useless; residual items are classified in Section 12. Stage 2 remains a separate next step and is not started by this PR.


## 11. Stage 1 archive execution

**Executed on:** 2026-12-29  
**Commit:** `529ee7b269fb80f7eb4f34e984f2d47723e4867a`

The following experimental projects were moved intact into `archive/experiments/` on the Stage 1 branch. Their contents, source files and project-local metadata were preserved:

- `prototypes/a3/browser/` → `archive/experiments/a3-browser/`
- `hyperframes/asset-preview/` → `archive/experiments/asset-preview/`
- `hyperframes/asset-walk/` → `archive/experiments/asset-walk/`
- `hyperframes/engine/` → `archive/experiments/hyperframes-engine/`
- `hyperframes/templates/iteration-loop/` → `archive/experiments/iteration-loop/`

The associated experimental GitHub Actions workflows were moved out of the active `.github/workflows/` directory and preserved under `archive/experiments/workflows/`:

- `a3-browser-prototype.yml`
- `hyperframes-assets-batch-1.yml`
- `hyperframes-engine.yml`
- `hyperframes-reuse-template.yml`

Moving workflow files out of `.github/workflows/` disables their automatic/manual dispatch from the active repository workflow list while preserving their contents for reference. The production `build-reel.yml` workflow was not changed.

The following were deliberately retained:
- `hyperframes/assets/`, including asset catalogue and licence records.
- `hyperframes/shared/`, because retained assets and future experiments may depend on it.
- `hyperframes/templates/licenses/`.
- `benchmarks/a3/` and its benchmark evidence.
- Core renderer scripts, tests, schemas, jobs and Android request boundary.
- `jobs/current_job.json`, which remains an active staging input.

No files were permanently deleted. No production renderer code, Android code, dependency versions or main-branch files were changed.

**Verification completed:** final-head CI run `52416071942` passed the active `build-reel` regression/demo path. The run produced a non-empty MP4 and manifest; inspection confirmed 720×1280, 30 fps, 15.2 seconds, AAC audio, `has_audio: true`, approximately -14.5 LUFS, no warnings, no fallback scenes and no missing glyphs. The four archived workflow files are outside `.github/workflows/`. This was a push/PR regression run, not a `workflow_dispatch` Android request test; the latter remains an explicit unverified acceptance gate.


## 12. Residual-file audit and disposition

The remaining files were checked against the current branch tree, the active production workflow, archived workflow references, project documentation and asset provenance. Disposition is conservative: no file is deleted merely because it is old or not currently imported.

| Item | Disposition | Evidence / reason |
|---|---|---|
| `scripts/hyperframes_frame_checks.py` | ARCHIVE with HyperFrames engine experiment | Its only identified workflow caller is the archived `hyperframes-engine.yml`; active `build-reel.yml` does not call it. Preserve as reusable experiment QA code, not active production code. |
| `scripts/validate_hyperframes_timing.py` | ARCHIVE with HyperFrames engine experiment | Hard-codes `hyperframes/engine/index.html`, now moved under `archive/experiments/hyperframes-engine/`; it is stale at its active path. |
| `hyperframes/templates/README.md` | KEEP, reconcile wording | The template composition is archived, but the README and MIT notice preserve reuse policy/provenance. The README must state no active template currently exists. |
| `hyperframes/templates/licenses/HYPERFRAMES-MOTION-LIBRARY-MIT.txt` | KEEP | Required upstream licence/provenance record for the archived iteration-loop adaptation. |
| `hyperframes/assets/ROADMAP.md` | KEEP | Defines the future asset inventory and explicitly distinguishes planned batches from implemented/unapproved assets. Not production code. |
| `hyperframes/assets/USAGE.md` | KEEP | Documents the retained asset loader API, repository-relative paths, supported actions and approval gates. |
| `hyperframes/REUSE_CATALOG.md` | KEEP | Tracks candidate/adopted upstream reuse and file-level licence gates; distinct from the general source reuse index. |
| `docs/REUSE_INDEX.md` | KEEP | Broader source-repository reuse findings; not a duplicate of the in-repository template/asset catalogue. |
| `docs/OPEN_SOURCE_ANIMATION_RESEARCH.md` | KEEP | Historical source research record; consolidate only after preserving citations and decisions. |
| `docs/SOURCE_CODE_AUDIT_LOG.md` | KEEP | Records pinned upstream commits, inspected files and audit limitations; not safe to delete. |
| `docs/ARCHITECTURE_AND_MIGRATION_PLAN.md` | KEEP | Contains broader target architecture and migration constraints; reconcile as Stage 2 design work, not Stage 1 cleanup. |
| `PROJECT_STATUS.md` | KEEP / CONSOLIDATE LATER | Working status ledger includes legacy phase evidence and explicit open acceptance gates. It overlaps with research documents but is not a disposable duplicate. |
| `hyperframes/shared/` and `hyperframes/assets/` | KEEP | Retained runtime helpers, SVG assets, catalogue and licence/provenance data. Archived workflows are disabled, but these files remain useful source material for later asset/engine work. |
| `benchmarks/a3/` | KEEP | Benchmark inputs and evidence are deliberately separate from the archived browser prototype. |
| `jobs/current_job.json`, schemas, fixtures, tests and core renderer scripts | KEEP | Active workflow staging input and regression/compatibility surface. |

### Final cleanup boundary

- No production Python renderer module, test, schema, job fixture, Android integration file or main workflow was removed.
- No dependencies or versions were changed.
- No remaining file is classified DELETE. The evidence supports archiving two stale HyperFrames helper scripts; it does not support permanent deletion of the historical documentation, licence records, reusable assets or regression fixtures.
- The archived HyperFrames helper scripts remain preserved with the archived engine project. Their archived workflow references are historical and are not expected to run from the active repository paths.
- A complete proof that every line of every historical research document is still useful is not possible or necessary for Stage 1. Their retention is deliberate because they contain provenance and decisions that future stages depend on.

## 13. Canonical roadmap alignment

This audit is the detailed evidence record for **canonical Stage 1 — Architecture and cleanup**. The project's governing roadmap is the user's confirmed ten-stage MOTION roadmap, not the older A0–A8/A1–A8, legacy Phase 1–5, or research-driven stage sequences quoted in earlier documents.

The canonical sequence is:

1. Architecture and cleanup
2. Edit Plan Foundation (`edit-plan-v1`)
3. Gemini AI Director
4. Media Intelligence
5. Media Discovery
6. Visual and Motion Library
7. Audio Intelligence
8. Preview and AI Revision
9. QA and Android Integration
10. Performance and Scale

### Stage 1 status and boundary

- The approved archive/cleanup was merged to renderer `main` in commit `8a78d6a0b6c5672ce063f2a07d7b5bd5d40b44a6`.
- Post-merge renderer regression/demo workflow run `52417252668` completed successfully against that merge commit.
- Renderer CI success is not equivalent to full Android device-to-renderer E2E acceptance. The Android-submitted request, exact run matching, artifact download, export and playback still require device verification.
- The Android AI plan-generation hardening commit `695c7f96ab4ef126a689deae86c444fac481d` is a separate Android reliability fix and does not change the canonical stage order or establish Stage 1 E2E acceptance.

### Stage 2 boundary

Stage 2 is **Edit Plan Foundation (`edit-plan-v1`)**. It has not been started by this documentation update. Its scope is to define the canonical project-level edit-plan contract and compatibility adapters for existing Director/universal scene formats. Do not implement Stage 2 until the user explicitly authorises it and Stage 1 acceptance is addressed.

Older target module layouts, engine comparisons, and phase breakdowns in this audit are historical design notes only. They do not authorise implementation or override the canonical ten-stage roadmap.
