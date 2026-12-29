# MOTION Edit Plan Contract — edit-plan-v1

**Status:** Stage 2 foundation, initial contract implementation.  
**Purpose:** Describe an edit to existing media in a renderer-neutral, validated JSON format.  
**This is not:** An AI prompt format, an executable script, or a claim that Android source-media import/rendering is already integrated.

## Core model

An edit plan contains:

- `project_id` and output `profile` (dimensions, frame rate, aspect ratio).
- `source_media[]`: immutable media identities, media kind, URI, SHA-256, and optional probe metadata.
- `tracks[]`: ordered video, audio, and overlay tracks.
- `clips[]`: timeline placement and duration. Source-media clips additionally specify `media_id`, `source_in_sec`, and `source_out_sec`; generated-scene clips are reserved for legacy compatibility.
- `transitions[]`: explicit clip-to-clip transition declarations.
- `captions[]`: timed text overlays.
- `audio`: music and voiceover declarations plus master gain and ducking intent.
- `metadata`: authoring intent, warnings, and namespaced extensions.

## Source-media identity and timing

A source-media clip must reference a declared `media_id`. The validator rejects unknown media IDs, duplicate IDs, invalid source ranges, source ranges beyond known media duration, invalid timeline values, and unsupported track/clip combinations.

`duration_sec` is the intended timeline duration. `source_in_sec` and `source_out_sec` define the selected source range. Playback speed is explicit and bounded. The contract does not silently infer media availability from a URI: the URI must be resolvable by a later media acquisition/runtime stage.

Every source media record includes a SHA-256 digest. A future upload/import layer must compute and verify this digest against the exact bytes before rendering.

## Compatibility adapters

- `translate_legacy_director_job()` wraps existing AI Director scenes as `generated_scene` clips.
- `translate_legacy_universal_job()` wraps existing universal-scene payloads as `generated_scene` clips.
- Both adapters preserve the original scene object under `legacy_payload` and add a warning that this compatibility path generates scenes and does not edit existing source footage.

These adapters preserve current legacy behavior without misrepresenting it as the new source-video editing workflow.

## Validation

The dependency-free validator is `scripts/edit_plan_contract.py`. It rejects unknown top-level fields, invalid or duplicate identities, bad source references/ranges, invalid timing, unsupported clip/track combinations, invalid transitions, malformed captions, and invalid audio/metadata containers.

The JSON Schema is `schemas/edit-plan-v1.schema.json`. Python validation additionally enforces cross-reference and timing rules that JSON Schema alone cannot express conveniently.

## Example

See `fixtures/edit_plan_v1_source_video.json` for a source-video edit that selects two ranges from one existing video, places them sequentially, adds a title and timed caption, and keeps the original media reference explicit.

## Boundaries and remaining integration

This Stage 2 contract does not yet:
- add Android video picking or upload;
- resolve Android content URIs into renderer-accessible immutable media;
- probe, download, cache, or verify actual source bytes at render time;
- compile edit-plan-v1 into FFmpeg filter graphs;
- change Gemini output to edit-plan-v1.

Those are separate implementation tasks in later stages or follow-on Stage 2 integration work. Do not claim a real source-video render until those paths exist and are tested.

