# Deterministic Camera and Parallax

MOTION supports an optional scene-level `camera` object in the legacy animated-scene payload. It moves the world-space visuals through one virtual camera; it does not independently drift each layer.

## Example

```json
{
  "camera": {
    "start": 0,
    "duration": 5,
    "from": { "x": 0, "y": 0, "zoom": 1.0 },
    "to": { "x": 0.035, "y": -0.015, "zoom": 1.12 }
  },
  "visuals": [
    { "type": "mountain", "x": 0.5, "y": 0.58, "size": 0.22, "depth": 5 },
    { "type": "person", "x": 0.5, "y": 0.72, "size": 0.08, "depth": 1 }
  ]
}
```

## Contract

- `camera` is optional. When omitted, existing scene rendering is unchanged.
- `start` and `duration` are seconds; duration must be positive.
- `from` and `to` accept normalized camera offsets `x`/`y` in `[-0.5, 0.5]` and `zoom` in `[0.5, 2.0]`.
- Camera interpolation uses smoothstep and is sampled from absolute scene time. Seeking and retrying therefore produce the same frame.
- Each visual may set `depth` from 1 (nearest) to 5 (farthest). Default depth is 1. Near layers move and scale more than far layers.
- Both endpoints of line/arrow geometry are transformed together. Callouts and titles remain screen-space overlays.
- This is 2.5D camera parallax, not depth estimation, occlusion reconstruction, or a true 3D camera.

## Review requirements

1. Render the same timestamps in forward and reverse order and compare frame hashes.
2. Check that near layers move more than far layers, with no relative-direction contradictions.
3. Check line/arrow endpoints, labels attached to visuals, and crop boundaries at the strongest zoom.
4. Verify titles and callouts remain stable in screen space.
5. Render both 9:16 and 16:9 samples before marking this feature production-ready.

Do not set a reuse-index item to Tested: Yes until these checks pass in MOTION.