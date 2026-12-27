# MOTION HyperFrames asset library — Batch 1

## Style contract
All nine assets use the same flat storybook palette and dark navy outline. SVGs use local geometry authored for this repository; there are no remote images, fonts, or runtime asset dependencies. Original asset files are dedicated under CC0-1.0. Each catalog entry starts with `approved: false`; do not use it in a production scene until the owner approves it.

## Local paths
The loader expects a HyperFrames project rooted at `hyperframes/<project>/` and resolves:
- catalog: `../assets/catalog.json`
- SVG: `../assets/<category>/<name>.svg`
- loader script: `../shared/assets.js`

Keep these repository-relative paths intact in CI. Do not download or substitute assets at render time.

## API
Load `../shared/assets.js` after GSAP, then create one paused timeline per composition. Wait for asset loads before registering the timeline:

```js
const tl = gsap.timeline({ paused: true });
await MotionAssets.add(tl, {
  name: "man", x: 80, y: 360, size: 160,
  facing: "right", action: "walk", start: 0, duration: 5
});
window.__timelines = window.__timelines || {};
window.__timelines["scene-id"] = tl;
```

Arguments: `name, x, y, size, facing, action, start, duration`. Coordinates and size are CSS pixels in the composition. `facing` is `left` or `right`. Supported actions are declared per asset in catalog.json. Missing files, catalog entries, required moving parts, or unsupported actions throw errors with the asset name. IDs are namespaced for every instance, so multiple copies cannot collide.

Actions are finite GSAP tweens on the supplied paused timeline. Do not add timers, CSS animation, unseeded randomness, or infinite repeats. HyperFrames owns the playhead and seeks the registered timeline; never drive motion from wall-clock time.

## Batch 1 inventory

| Asset | Actions | Catalog approval |
|---|---|---|
| man | idle, walk | false |
| woman | idle, walk | false |
| bird | fly | false |
| tree | sway | false |
| sun | glow | false |
| cloud | drift | false |
| house | static | false |
| arrow | draw | false |
| label | appear | false |

## Production approval gate
The preview composition may render unapproved assets and visibly labels each one. Production scenes must call the loader only after checking catalog approval. Never replace a missing asset with a generic shape. Record approval changes in catalog.json only after explicit owner approval.

## QA
Use `npx hyperframes lint .`, `npx hyperframes check .`, and snapshots at explicit times. Inspect the rendered contact sheets for limb continuity, ground contact, SVG bounds, clipping and unintended overlaps.
