# AI Video Studio — Project Status Ledger

Last updated: 2026-12-27

This file is the working source of truth for implementation status. Update it in the same PR as meaningful project changes. Do not create parallel roadmaps or silently renumber phases.

## Repository map

- Android app: `mandeep811226-ship-it/ai-video-studio-app`
- Python renderer: `mandeep811226-ship-it/ai-video-renderer`

## Legacy implementation phases 1–5

These phase names are taken from existing PR titles and descriptions where available. This ledger records actual repository status, not aspirational completion.

| Phase | Scope | Status at this update | Evidence / remaining work |
|---|---|---|---|
| 1 | Universal scene foundation / renderer schema | Foundation PR #1 was reported merged before the current audit | Re-verify schema and renderer compatibility as part of final integration |
| 2 | Android studio integration and UI redesign | Not complete | Android PR #2 is open; UI APK CI passed, but device-to-renderer E2E remains unverified. Newer Phase 5 app work overlaps with this PR and must be consolidated |
| 3 | Deterministic motion engine integration | Merged | Renderer PR #4 merged as commit `c27587e57523f19af9fd316cf0f9a18a47e05809`; CI passed on the PR head |
| 4 | Generic visual / asset library | Consolidation in progress | Original renderer PR #5 overlaps Phase 3 history and became non-mergeable after Phase 3 merge. Its content is being transplanted onto current main in renderer PR #7 |
| 5 | AI Director structured scene contract | Consolidation in progress | Original renderer PR #6 overlaps earlier phase history. Its content is included in renderer PR #7. Android PRs #3 and #4 remain to be consolidated and verified |

## Current GitHub pull requests

### Renderer

- PR #4 — Phase 3 motion integration: merged.
- PR #5 — Phase 4 generic visual library: open draft, superseded by consolidated PR #7.
- PR #6 — Phase 5 AI Director contract: open draft, superseded by consolidated PR #7.
- PR #7 — Consolidated Phase 4–5 integration: open; CI and mergeability must be verified before merge.

### Android

- PR #2 — Phase 2 UI and renderer integration: open draft; APK CI passed; device E2E not verified.
- PR #3 — Phase 5 AI Director output contract: open draft; no PR workflow run was returned in the audit.
- PR #4 — Phase 5 AI Director studio integration: open draft; APK CI passed. It currently targets renderer branch `phase-5-ai-director-contract`; this must be changed to renderer `main` after Phase 4–5 renderer integration is merged and verified.

## Observed product defects from the user-tested MP4

- Topic-specific objects are absent (example: car-engine topic produces generic shapes/gears/charts rather than a recognisable car and engine mechanism).
- Scene composition is repetitive and does not communicate a clear educational sequence.
- Environment and lighting lack semantic context (day/night, indoor/outdoor, scene-specific setting).
- Repeated decorative progress/timeline strip appears in scenes without adding explanatory value.
- Visual asset vocabulary is too limited for many real-world topics.
- AI plan generation took approximately 2.5–3 minutes in the user's test.
- Android UI uses one shared busy state for plan generation and rendering, producing misleading status/button feedback.
- Provider fallback is sequential (Gemini, Groq, OpenRouter); slow or failed earlier providers can delay the response.
- Provider-level progress, timeout and actionable error reporting need improvement.

## Required acceptance gates before calling legacy Phases 1–5 complete

1. Renderer unit/regression tests pass on the exact merged commit.
2. A workflow-dispatch render of a real AI Director job completes successfully.
3. The manifest confirms expected scenes, animation and narration; output MP4 is non-empty and playable.
4. The actual MP4 is inspected for topic-specific visuals, coherent scene progression, lighting/context, typography, transitions and absence of redundant per-scene progress UI.
5. Android app builds from the final branch and points to renderer `main`, not a temporary phase branch.
6. Android device E2E verifies plan generation → upload → workflow dispatch → run matching → artifact selection/download → export → preview/share.
7. UI status accurately distinguishes plan generation, upload, queueing, rendering, downloading, completion and failure.
8. User reviews the output and accepts it. CI success alone is not product acceptance.

## Merge policy

- Merge dependencies in order; never merge overlapping draft PRs blindly.
- Renderer Phase 3 is already merged.
- Use consolidated renderer PR #7 for Phase 4–5; do not merge superseded PRs #5 and #6 separately.
- Consolidate Android PRs #2, #3 and #4 before merging. Avoid merging two competing versions of `AiRouter.kt`.
- Preserve existing branches and commits; no force-push or destructive reset.
- Do not report an end-to-end feature as complete until the acceptance gates above pass.

## Next roadmap

After legacy Phases 1–5 are verified and merged, create a new versioned roadmap beginning at Phase 1, based on the capabilities that actually exist at that point. Keep the legacy phase history archived above. Do not invent or start new phase work until the current foundation is integrated and verified.

The user has asked for this ledger to be maintained as the project progresses.
