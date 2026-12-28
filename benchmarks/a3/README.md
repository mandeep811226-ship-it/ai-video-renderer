# A3 — Controlled visual benchmark

**Status:** benchmark specification, canonical scene briefs, and a repeated Three.js render pipeline are implemented. Cross-engine comparisons and visual scoring remain pending.

## Objective

Select an engine based on measured scene quality and execution cost, not framework popularity or a polished isolated demo. Each candidate must render the same canonical scene brief and obey the same delivery constraints.

## Fixed conditions

| Variable | Required value |
|---|---|
| Canvas | 720 × 1280, 9:16 |
| Frame rate | 30 FPS |
| Duration | 300 frames / 10 seconds per scene |
| Audio | Same supplied narration WAV for all candidates; muxed identically after scene rendering |
| Output | H.264 MP4, yuv420p, identical CRF/preset |
| Camera | Scene brief is authoritative; no candidate-specific reframing |
| Assets | Same asset IDs and source files; record hashes and licence |
| Randomness | Fixed seed; frame output must be seekable and deterministic |
| Machine | Same GitHub Actions runner class; record OS, CPU, RAM and GPU availability |
| Warm-up | One unscored warm-up render; then three scored runs per candidate/scene |

The 3 × 10-second scene briefs are in this folder. Candidate-specific scene files must retain the same subject, action, key claims, camera intent and quality requirements. A candidate may add implementation detail, but may not simplify the task or change the story.

## Candidate set

1. **Current Python/Pillow + FFmpeg** — baseline, not presumed winner.
2. **Three.js** — cinematic 3D and technical cutaway candidate.
3. **HTML/GSAP browser capture (HyperFrames pattern)** — composition, camera-like 2D/3D layering and motion-graphics candidate.
4. **Manim** — scientific/diagram specialist candidate; do not force it to compete as a character/environment engine if its role is narrower.
5. **Remotion** — benchmark only after commercial licence eligibility is confirmed.

Blender is a possible offline premium 3D follow-up, not in the first comparison matrix. MCP for Blender is not a renderer and is not a candidate engine.

## Scoring

Reviewers score each dimension 1–5 from the rendered video, not source-code claims.

| Dimension | Weight | What a 5 means |
|---|---:|---|
| Semantic recognisability | 25% | Subject and required parts are immediately identifiable |
| Action clarity / causal correctness | 20% | Motion makes the described process understandable and physically/technically coherent |
| Temporal coherence | 15% | No popping, sliding, jitter, broken continuity or inconsistent state |
| Composition, camera and lighting | 15% | Intentional framing, depth, readable subject, controlled light and visual hierarchy |
| Typography and narration alignment | 10% | Correct, readable labels; timing reinforces the narration |
| Reproducibility | 10% | Same inputs and seed produce equivalent frame output |
| Performance | 5% | Efficient wall time and peak resource use under the fixed runner |

Hard gates: semantic recognisability, action clarity and temporal coherence must each score at least 4/5; composition/camera/lighting must score at least 3.5/5. A weighted average cannot compensate for failure of a hard gate.

## Measurements per run

Record:
- total render wall time and per-stage time (scene setup, frame render/capture, encode, mux);
- mean, p95 and maximum frame render time;
- peak RSS memory and CPU time;
- GPU/backend and fallback reason, if applicable;
- output size, codec, resolution, FPS, duration and audio loudness;
- missing assets/glyphs, warnings, retries, dropped/duplicated frames;
- frame hashes at fixed timestamps (0, 2.5, 5, 7.5, 9.9 sec) for reproducibility.

Do not compare queue wait time as renderer performance. Report cold start separately from steady-state render time. Run three scored repetitions and report median plus range.

## Evaluation process

1. Validate candidate scene payload against the A2 contract.
2. Render all three scenes at fixed settings.
3. Run ffprobe and frame-count/audio checks.
4. Extract the same five timestamps and a contact sheet.
5. Score semantic and visual dimensions independently by two reviewers where possible.
6. Record score disagreements and reasons; do not average away a critical mechanical error.
7. Publish raw measurements and rejected candidates with reasons.

## Decision policy

- No engine selection until all applicable hard gates pass.
- A specialist can be selected for one scene kind without becoming the universal default.
- Prefer the smallest engine set that covers the required scene kinds.
- If two engines are within 5 weighted points, prefer the simpler/licence-cleared/cheaper-to-operate integration unless the higher-scoring engine materially improves a hard quality dimension.
- Licensing is a gate, not a weighted score. Remotion commercial terms and all asset/font/model licences must be checked separately.

## Current evidence

The Three.js workflow now performs one unscored warm-up and three scored repetitions for each of the three canonical scenes. It validates the nine scored MP4s and publishes per-run capture, encode and resource telemetry. This is still only one candidate implementation: Python baseline, HyperFrames/GSAP and Manim comparisons, independent visual scoring, reproducibility checks and any engine decision remain pending. The earlier single-pass smoke artifact is not a scored benchmark result.
