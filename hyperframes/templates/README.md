# MOTION reusable composition templates

This directory contains complete, deterministic HyperFrames compositions adapted from reviewed upstream examples.

## Rules

- Keep each composition self-contained and local-first.
- Use the renderer's 720x1280 canvas unless a separately approved aspect-ratio variant is required.
- Pin dependencies; no runtime CDN scripts, remote images or remote fonts.
- Use a paused GSAP timeline registered in `window.__timelines`; never use wall-clock timers, infinite repeats or unseeded randomness.
- Declare user-editable values in `data-composition-variables` and read them through the HyperFrames variable API with safe defaults.
- Record the upstream repository, exact source path, commit, licence, licence-file path and all material adaptations in `meta.json`.
- Every new template starts with `approved: false`. CI success is not visual approval.
- A template may be promoted only after render, media checks, contact-sheet review and a real seek/preview inspection.

## Current template

| ID | Purpose | Source | Status |
|---|---|---|---|
| `motion-iteration-loop` | Four-step process with a return path and conclusion | HyperFrames Motion Library `iteration-loop` (MIT) | Implemented; visual approval pending |

## Validation

From this repository root, install the template's pinned dependencies and run:

```bash
cd hyperframes/templates/iteration-loop
npm install
npx --yes hyperframes lint .
npx --yes hyperframes check .
npx --yes hyperframes render --output output/iteration-loop.mp4
```
