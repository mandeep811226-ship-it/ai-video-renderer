# MOTION reusable composition templates

## Current status

There are currently **no active HyperFrames composition templates** under this directory. The former `iteration-loop` experiment was moved intact to `archive/experiments/iteration-loop/` with its associated workflow during Stage 1 cleanup.

This directory retains the upstream MIT licence notice for provenance. Do not treat the archived composition as production-approved or as an active template.

## Rules for future templates

- Keep each composition self-contained and local-first.
- Use the renderer's 720x1280 canvas unless a separately approved aspect-ratio variant is required.
- Pin dependencies; no runtime CDN scripts, remote images or remote fonts.
- Use a paused GSAP timeline registered in `window.__timelines`; never use wall-clock timers, infinite repeats or unseeded randomness.
- Declare user-editable values and safe defaults.
- Record upstream repository, exact source path, commit, licence, licence-file path and material adaptations in `meta.json`.
- Every new template starts with `approved: false`. CI success is not visual approval.
- Promote only after render, media checks, contact-sheet review and real seek/preview inspection.

## Validation

When a new template is added, document its exact path and pinned dependencies here. Run its lint/check/render workflow from that template directory and inspect the actual MP4 and contact sheet before requesting approval.
