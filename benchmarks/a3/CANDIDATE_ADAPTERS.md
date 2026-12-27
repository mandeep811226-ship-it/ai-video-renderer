# A3 candidate adapters

## Shared execution contract

Every adapter consumes one canonical scene brief and emits a 720×1280, 30 FPS, 300-frame H.264/yuv420p MP4. Three scored repetitions are required after an unscored warm-up. Adapters must not change the scene subject, action, required attributes, narration claims, or camera intent.

Each run must emit machine-readable JSON containing: candidate, scene, repetition, output path, frame count, FPS, capture/render wall time, encode/mux wall time, output bytes, peak RSS, frame-sequence hash, warnings, retries and toolchain versions. A candidate that cannot implement a scene must report a scoped exclusion with a reason; it must not emit a fake success or a zero quality score.

## Candidate scopes

| Candidate | Scope | Current status |
|---|---|---|
| Python/Pillow + FFmpeg | Deterministic 2D baseline for all three briefs | Initial renderer added; visual hard gates not yet scored |
| Three.js | 3D environment, character and mechanical cutaway | Repeated render implementation exists; output evidence pending |
| HTML/GSAP | Deterministic browser motion-graphics candidate | Adapter implementation in progress |
| Manim | Technical diagram specialist | Engine-cycle scene added; rendering/runtime validation pending |
| Remotion | Potential general-purpose renderer | Licence eligibility remains a gate |

## Fairness rules

- Use the same brief, dimensions, frame rate, duration, narration source, output codec and runner class.
- Report cold start separately from steady-state measurements.
- Do not compare queue wait time as renderer performance.
- Score rendered media, not source code or framework reputation.
- Record per-frame or fixed-timestamp hashes and compare repeated runs.
- Manim may be evaluated only on technical/diagram scenes if its declared scope excludes cinematic environments.
- No engine selection until independent visual scoring confirms every applicable hard gate.
