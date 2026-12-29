"""Canonical MOTION edit-plan-v1 validation and legacy compatibility adapters.

The contract is declarative: it describes timeline edits and never accepts executable
renderer instructions. Source-media clips reference immutable media IDs; legacy
scene jobs are wrapped as generated-scene clips without pretending they edit footage.
"""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
from typing import Any

SCHEMA_VERSION = "edit-plan-v1"
PROFILE_FPS = {24, 25, 30, 50, 60}
ASPECT_RATIOS = {"9:16", "16:9", "1:1", "4:5"}
TOP_LEVEL = {"schema_version", "project_id", "profile", "source_media", "tracks",
             "transitions", "captions", "audio", "metadata"}


def _object(value: Any, name: str) -> dict:
    if not isinstance(value, dict):
        raise ValueError(f"{name} must be an object")
    return value


def _string(value: Any, name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must be a non-empty string")
    return value


def _number(value: Any, name: str, minimum: float | None = None,
            maximum: float | None = None, exclusive_min: bool = False) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f"{name} must be a finite number")
    if minimum is not None and (value <= minimum if exclusive_min else value < minimum):
        op = ">" if exclusive_min else ">="
        raise ValueError(f"{name} must be {op} {minimum}")
    if maximum is not None and value > maximum:
        raise ValueError(f"{name} must be <= {maximum}")
    return float(value)


def _unique(values: list[str], name: str) -> None:
    if len(values) != len(set(values)):
        raise ValueError(f"duplicate {name}")


def validate_edit_plan(plan: dict) -> dict:
    _object(plan, "edit plan")
    unknown = set(plan) - TOP_LEVEL
    if unknown:
        raise ValueError(f"unknown edit-plan fields: {', '.join(sorted(unknown))}")
    if plan.get("schema_version") != SCHEMA_VERSION:
        raise ValueError(f"schema_version must be {SCHEMA_VERSION}")
    _string(plan.get("project_id"), "project_id")

    profile = _object(plan.get("profile"), "profile")
    for key in ("width", "height"):
        value = profile.get(key)
        if isinstance(value, bool) or not isinstance(value, int) or value not in {720, 1080, 1280, 1920}:
            raise ValueError(f"profile.{key} is unsupported")
    fps = profile.get("fps")
    if isinstance(fps, bool) or not isinstance(fps, int) or fps not in PROFILE_FPS:
        raise ValueError("profile.fps is unsupported")
    if profile.get("aspect_ratio") not in ASPECT_RATIOS:
        raise ValueError("profile.aspect_ratio is unsupported")

    media = plan.get("source_media")
    if not isinstance(media, list) or len(media) > 100:
        raise ValueError("source_media must be a list with at most 100 items")
    media_by_id = {}
    for item in media:
        item = _object(item, "source media item")
        mid = _string(item.get("media_id"), "media_id")
        if mid in media_by_id:
            raise ValueError(f"duplicate media_id: {mid}")
        if item.get("kind") not in {"video", "audio", "image"}:
            raise ValueError(f"media {mid} has unsupported kind")
        _string(item.get("uri"), f"media {mid} uri")
        digest = _string(item.get("sha256"), f"media {mid} sha256")
        if len(digest) != 64 or any(c not in "0123456789abcdefABCDEF" for c in digest):
            raise ValueError(f"media {mid} sha256 must be 64 hexadecimal characters")
        if "duration_sec" in item:
            _number(item["duration_sec"], f"media {mid} duration_sec", 0, exclusive_min=True)
        for key in ("width", "height"):
            if key in item and (isinstance(item[key], bool) or not isinstance(item[key], int) or item[key] < 1):
                raise ValueError(f"media {mid} {key} must be a positive integer")
        media_by_id[mid] = item

    tracks = plan.get("tracks")
    if not isinstance(tracks, list) or not 1 <= len(tracks) <= 20:
        raise ValueError("tracks must contain 1..20 items")
    track_ids, clip_ids = [], {}
    for track in tracks:
        track = _object(track, "track")
        tid = _string(track.get("track_id"), "track_id")
        track_ids.append(tid)
        kind = track.get("kind")
        if kind not in {"video", "audio", "overlay"}:
            raise ValueError(f"track {tid} has unsupported kind")
        clips = track.get("clips")
        if not isinstance(clips, list) or len(clips) > 500:
            raise ValueError(f"track {tid} clips must be a list with at most 500 items")
        for clip in clips:
            clip = _object(clip, f"track {tid} clip")
            cid = _string(clip.get("clip_id"), "clip_id")
            if cid in clip_ids:
                raise ValueError(f"duplicate clip_id: {cid}")
            clip_ids[cid] = (tid, clip)
            clip_kind = clip.get("kind")
            if clip_kind not in {"source_media", "generated_scene", "text_overlay"}:
                raise ValueError(f"clip {cid} has unsupported kind")
            start = _number(clip.get("timeline_start_sec"), f"clip {cid} timeline_start_sec", 0)
            duration = _number(clip.get("duration_sec"), f"clip {cid} duration_sec", 0, 3600, True)
            if "speed" in clip:
                _number(clip["speed"], f"clip {cid} speed", .25, 4)
            if "volume" in clip:
                _number(clip["volume"], f"clip {cid} volume", 0, 4)
            if "muted" in clip and not isinstance(clip["muted"], bool):
                raise ValueError(f"clip {cid} muted must be boolean")
            if clip_kind == "source_media":
                mid = _string(clip.get("media_id"), f"clip {cid} media_id")
                if mid not in media_by_id:
                    raise ValueError(f"clip {cid} references unknown media_id: {mid}")
                source = media_by_id[mid]
                if source["kind"] not in {"video", "audio", "image"}:
                    raise ValueError(f"clip {cid} references unsupported media kind")
                if "source_in_sec" not in clip or "source_out_sec" not in clip:
                    raise ValueError(f"source clip {cid} requires source_in_sec and source_out_sec")
                source_in = _number(clip["source_in_sec"], f"clip {cid} source_in_sec", 0)
                source_out = _number(clip["source_out_sec"], f"clip {cid} source_out_sec", 0, exclusive_min=True)
                if source_out <= source_in:
                    raise ValueError(f"clip {cid} source_out_sec must exceed source_in_sec")
                if "duration_sec" in source and source_out > source["duration_sec"] + .001:
                    raise ValueError(f"clip {cid} exceeds source media duration")
                if track["kind"] == "audio" and source["kind"] == "image":
                    raise ValueError(f"audio track clip {cid} cannot use image media")
            elif clip_kind == "text_overlay":
                if track["kind"] != "overlay":
                    raise ValueError(f"text overlay clip {cid} must be on overlay track")
                _string(clip.get("text"), f"clip {cid} text")
            elif clip_kind == "generated_scene":
                if track["kind"] != "video":
                    raise ValueError(f"generated scene clip {cid} must be on video track")
                _object(clip.get("legacy_payload"), f"clip {cid} legacy_payload")
            if track["kind"] == "audio" and clip_kind == "text_overlay":
                raise ValueError(f"text overlay clip {cid} cannot be on audio track")
    _unique(track_ids, "track_id")

    transitions = plan.get("transitions")
    if not isinstance(transitions, list) or len(transitions) > 500:
        raise ValueError("transitions must be a list with at most 500 items")
    for transition in transitions:
        transition = _object(transition, "transition")
        a = _string(transition.get("from_clip_id"), "transition.from_clip_id")
        b = _string(transition.get("to_clip_id"), "transition.to_clip_id")
        if a not in clip_ids or b not in clip_ids:
            raise ValueError("transition references an unknown clip_id")
        if clip_ids[a][0] != clip_ids[b][0]:
            raise ValueError("transition clips must belong to the same track")
        if transition.get("type") not in {"cut", "crossfade", "fade_black", "fade_white", "dissolve"}:
            raise ValueError("unsupported transition type")
        _number(transition.get("duration_sec"), "transition.duration_sec", 0, 10)

    captions = plan.get("captions")
    if not isinstance(captions, list) or len(captions) > 2000:
        raise ValueError("captions must be a list with at most 2000 items")
    caption_ids = []
    for caption in captions:
        caption = _object(caption, "caption")
        caption_ids.append(_string(caption.get("caption_id"), "caption_id"))
        _string(caption.get("text"), "caption.text")
        start = _number(caption.get("start_sec"), "caption.start_sec", 0)
        end = _number(caption.get("end_sec"), "caption.end_sec", 0, exclusive_min=True)
        if end <= start:
            raise ValueError("caption end_sec must exceed start_sec")
        if "style" in caption:
            _object(caption["style"], "caption.style")
    _unique(caption_ids, "caption_id")

    audio = _object(plan.get("audio"), "audio")
    for key, limit in (("music", 50), ("voiceover", 200)):
        values = audio.get(key)
        if not isinstance(values, list) or len(values) > limit:
            raise ValueError(f"audio.{key} must be a list with at most {limit} items")
        for item in values:
            _object(item, f"audio.{key} item")
    _number(audio.get("master_gain"), "audio.master_gain", 0, 4)
    if "duck_music_under_voice" in audio and not isinstance(audio["duck_music_under_voice"], bool):
        raise ValueError("audio.duck_music_under_voice must be boolean")

    metadata = _object(plan.get("metadata"), "metadata")
    _string(metadata.get("created_by"), "metadata.created_by")
    _string(metadata.get("intent"), "metadata.intent")
    if "warnings" in metadata:
        if not isinstance(metadata["warnings"], list) or any(not isinstance(x, str) for x in metadata["warnings"]):
            raise ValueError("metadata.warnings must be a list of strings")
    if "extensions" in metadata:
        _object(metadata["extensions"], "metadata.extensions")
    return plan


def translate_legacy_director_job(job: dict, project_id: str | None = None) -> dict:
    """Wrap legacy Director scenes as generated-scene clips; no source footage is implied."""
    _object(job, "legacy Director job")
    scenes = job.get("scenes")
    if not isinstance(scenes, list) or not scenes:
        raise ValueError("legacy Director job requires scenes")
    clips = []
    cursor = 0.0
    for index, scene in enumerate(scenes):
        scene = _object(scene, f"legacy scene {index + 1}")
        duration = _number(scene.get("duration_sec", 4), "legacy duration_sec", 0, 90, True)
        sid = scene.get("id", index + 1)
        if isinstance(sid, bool) or not isinstance(sid, int) or sid < 1:
            raise ValueError("legacy scene id must be a positive integer")
        clips.append({
            "clip_id": f"legacy-scene-{sid}", "kind": "generated_scene",
            "timeline_start_sec": cursor, "duration_sec": duration,
            "legacy_payload": scene,
        })
        cursor += duration
    plan = {
        "schema_version": SCHEMA_VERSION,
        "project_id": project_id or str(job.get("request_id") or job.get("job_id") or "legacy-director-project"),
        "profile": {"width": 720, "height": 1280, "fps": 30, "aspect_ratio": job.get("aspect_ratio", "9:16")},
        "source_media": [],
        "tracks": [{"track_id": "legacy-video", "kind": "video", "clips": clips}],
        "transitions": [], "captions": [],
        "audio": {"music": [], "voiceover": [], "master_gain": 1.0, "duck_music_under_voice": True},
        "metadata": {"created_by": "legacy-director-adapter", "intent": "legacy generated-scene compatibility",
                     "warnings": ["This legacy plan generates scenes; it does not edit existing source footage."]},
    }
    return validate_edit_plan(plan)


def translate_legacy_universal_job(job: dict, project_id: str | None = None) -> dict:
    """Wrap legacy universal scenes as generated-scene clips without losing payloads."""
    _object(job, "legacy universal job")
    scenes = job.get("scenes")
    if not isinstance(scenes, list) or not scenes:
        raise ValueError("legacy universal job requires scenes")
    clips, cursor = [], 0.0
    for index, scene in enumerate(scenes):
        scene = _object(scene, f"universal scene {index + 1}")
        duration = _number(scene.get("duration_sec", 4), "universal duration_sec", 0, 90, True)
        sid = scene.get("id", index + 1)
        if isinstance(sid, bool) or not isinstance(sid, int) or sid < 1:
            raise ValueError("universal scene id must be a positive integer")
        clips.append({
            "clip_id": f"legacy-universal-{sid}", "kind": "generated_scene",
            "timeline_start_sec": cursor, "duration_sec": duration,
            "legacy_payload": scene,
        })
        cursor += duration
    plan = {
        "schema_version": SCHEMA_VERSION,
        "project_id": project_id or "legacy-universal-project",
        "profile": {"width": 720, "height": 1280, "fps": 30, "aspect_ratio": "9:16"},
        "source_media": [],
        "tracks": [{"track_id": "legacy-universal-video", "kind": "video", "clips": clips}],
        "transitions": [], "captions": [],
        "audio": {"music": [], "voiceover": [], "master_gain": 1.0, "duck_music_under_voice": True},
        "metadata": {"created_by": "legacy-universal-adapter", "intent": "legacy universal-scene compatibility",
                     "warnings": ["This legacy plan generates scenes; it does not edit existing source footage."]},
    }
    return validate_edit_plan(plan)


def canonical_edit_plan_sha256(plan: dict) -> str:
    validate_edit_plan(plan)
    payload = json.dumps(plan, ensure_ascii=False, sort_keys=True,
                         separators=(",", ":"), allow_nan=False).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def load_edit_plan(path: str | Path) -> dict:
    try:
        plan = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"invalid edit-plan JSON: {exc}") from exc
    return validate_edit_plan(plan)
