# MOTION Scene Contract v1

Status: implemented as an isolated A2 draft; not yet used by production rendering.

## Purpose

The contract describes what a scene must communicate without binding the AI Director to a renderer. It separates educational intent and visible action from engine-specific implementation. The current legacy Director contract remains unchanged.

## Canonical scene fields

- Identity and timing: `schema_version`, `scene_id`, `sequence_index`, `duration_frames`, `fps`.
- Scene classification: `scene_kind` (`cinematic_3d`, `motion_graphic`, `diagram`, `scientific_visual`, `authored_3d`).
- Narration and meaning: narration segment, learning objective and key claims.
- Subject and action: entity, required visible attributes, start state, ordered steps, end state and causal links.
- Art direction: environment/depth, camera shot/angle/movement/focus, lighting, style profile.
- Asset governance: stable asset IDs, source, licence, SHA-256, redistribution and fallback policy.
- Composition: ordered layers, transitions and explicit quality requirements.
- Optional engine hints and namespaced extensions.

The JSON Schema is `schemas/scene-v1.schema.json`. The dependency-free Python validator and canonical hash helper are `scripts/motion_scene_contract.py`.

## Validation rules

- Unknown top-level keys fail closed.
- Scene IDs and layer IDs must be unique within their scope.
- Timing is integer frames at an explicitly supported FPS.
- Asset hashes are 64 hexadecimal characters; layer asset references must resolve.
- Asset redistribution state is explicit; unknown is not silently treated as allowed.
- Required attributes, action steps and quality requirements cannot be empty.
- Adapter-only fields belong under `engine_hints`; portable vendor extensions belong under `extensions`.

## Legacy compatibility

`translate_legacy_director_scene` wraps a current AI Director scene in the new envelope and stores the original scene verbatim at `extensions.x-motion-legacy`. It marks absent camera, environment and lighting facts as unspecified. It does not invent causal animation or claim the legacy renderer already supports the new semantics.

The translator is a compatibility boundary for later adapters; it is not wired into `render_ffmpeg.py` or the Android request path in A2.

## Adapter capability handshake (contract)

An adapter should publish a static capability document before routing:

```json
{
  "adapter_id": "example-adapter",
  "adapter_version": "1.0.0",
  "supported_scene_kinds": ["scientific_visual"],
  "supported_fps": [30],
  "max_duration_frames": 1800,
  "features": ["camera_motion", "layer_depth", "asset_hash_verification"],
  "unsupported_required_features": [],
  "deterministic": true,
  "asset_licence_policy": "reject_unknown"
}
```

Routing must reject a scene when its required features are not supported. Optional unsupported features may be omitted only when the scene contract explicitly marks them optional; otherwise return a structured capability error. Do not silently downgrade a cinematic scene to a generic card.

## Exit criteria

A2 is not complete until:
1. Schema parses and validates the canonical fixture.
2. Validator rejects malformed timing, duplicate IDs, unknown fields and unresolved asset references.
3. Legacy translation preserves source data exactly.
4. CI executes the contract tests on the branch.
5. A documented adapter capability mismatch test passes.
6. Existing legacy demo and AI Director render paths remain unchanged.

