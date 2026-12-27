"""MOTION v1 engine-neutral scene contract and legacy Director translator.

Validation is dependency-free and deliberately rejects unknown top-level fields.
The translator preserves original legacy scene data under extensions instead of
inventing missing camera, environment, lighting, or causal details.
"""
from __future__ import annotations

import hashlib
import json
import math
from typing import Any

SCHEMA_VERSION = "1.0"
SCENE_KINDS = {"cinematic_3d", "motion_graphic", "diagram", "scientific_visual", "authored_3d"}
FPS_VALUES = {24, 25, 30, 50, 60}
TOP_LEVEL = {
    "schema_version", "scene_id", "sequence_index", "scene_kind", "duration_frames", "fps",
    "narration", "learning_objective", "key_claims", "subject", "action", "environment",
    "camera", "lighting", "style_profile", "assets", "layers", "transitions",
    "quality_requirements", "required_features", "engine_hints", "extensions",
}


def _obj(value: Any, name: str) -> dict:
    if not isinstance(value, dict):
        raise ValueError(f"{name} must be an object")
    return value


def _text(value: Any, name: str, allow_empty: bool = False) -> str:
    if not isinstance(value, str) or (not allow_empty and not value.strip()):
        raise ValueError(f"{name} must be a non-empty string")
    return value


def _list(value: Any, name: str, minimum: int = 0, maximum: int = 100) -> list:
    if not isinstance(value, list) or not minimum <= len(value) <= maximum:
        raise ValueError(f"{name} must contain {minimum}..{maximum} items")
    return value


def validate_scene(scene: dict) -> dict:
    _obj(scene, "scene")
    unknown = set(scene) - TOP_LEVEL
    if unknown:
        raise ValueError(f"unknown top-level fields: {', '.join(sorted(unknown))}")
    if scene.get("schema_version") != SCHEMA_VERSION:
        raise ValueError(f"schema_version must be {SCHEMA_VERSION}")
    _text(scene.get("scene_id"), "scene_id")
    for key in ("sequence_index", "duration_frames", "fps"):
        value = scene.get(key)
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError(f"{key} must be an integer")
    if scene["sequence_index"] < 0 or not 1 <= scene["duration_frames"] <= 1800:
        raise ValueError("sequence_index or duration_frames is out of range")
    if scene["fps"] not in FPS_VALUES:
        raise ValueError("unsupported fps")
    if scene.get("scene_kind") not in SCENE_KINDS:
        raise ValueError("unsupported scene_kind")
    narration = _obj(scene.get("narration"), "narration")
    _text(narration.get("segment_id"), "narration.segment_id")
    _text(narration.get("text"), "narration.text", allow_empty=True)
    _text(scene.get("learning_objective"), "learning_objective")
    for claim in _list(scene.get("key_claims"), "key_claims", maximum=20):
        _text(claim, "key_claim")
    subject = _obj(scene.get("subject"), "subject")
    for key in ("entity", "description"):
        _text(subject.get(key), f"subject.{key}")
    for item in _list(subject.get("required_attributes"), "subject.required_attributes", 1, 30):
        _text(item, "subject.required_attribute")
    action = _obj(scene.get("action"), "action")
    for key in ("description", "start_state", "end_state"):
        _text(action.get(key), f"action.{key}", allow_empty=(key != "description"))
    for item in _list(action.get("steps"), "action.steps", 1, 30):
        _text(item, "action.step")
    if "causal_links" in action:
        for item in _list(action["causal_links"], "action.causal_links", maximum=30):
            _text(item, "action.causal_link")
    environment = _obj(scene.get("environment"), "environment")
    _text(environment.get("setting"), "environment.setting")
    depth = environment.get("depth_layers")
    if isinstance(depth, bool) or not isinstance(depth, int) or not 1 <= depth <= 5:
        raise ValueError("environment.depth_layers must be 1..5")
    camera = _obj(scene.get("camera"), "camera")
    for key in ("shot", "angle", "movement", "focus_target"):
        _text(camera.get(key), f"camera.{key}")
    lighting = _obj(scene.get("lighting"), "lighting")
    for key in ("key", "fill", "rim", "exposure_intent"):
        _text(lighting.get(key), f"lighting.{key}")
    _text(scene.get("style_profile"), "style_profile")
    assets = _list(scene.get("assets"), "assets", maximum=100)
    asset_ids = set()
    for asset in assets:
        asset = _obj(asset, "asset")
        aid = _text(asset.get("asset_id"), "asset.asset_id")
        if aid in asset_ids:
            raise ValueError(f"duplicate asset_id: {aid}")
        asset_ids.add(aid)
        for key in ("source", "licence"):
            _text(asset.get(key), f"asset.{key}", allow_empty=True)
        digest = _text(asset.get("sha256"), "asset.sha256")
        if len(digest) != 64 or any(c not in "0123456789abcdefABCDEF" for c in digest):
            raise ValueError("asset.sha256 must be 64 hexadecimal characters")
        if asset.get("redistribution") not in {"allowed", "restricted", "unknown"}:
            raise ValueError("invalid asset.redistribution")
        if asset.get("fallback_policy", "fail") not in {"fail", "explicit_substitute"}:
            raise ValueError("invalid asset.fallback_policy")
    layers = _list(scene.get("layers"), "layers", 1, 100)
    layer_ids = set()
    for layer in layers:
        layer = _obj(layer, "layer")
        lid = _text(layer.get("layer_id"), "layer.layer_id")
        if lid in layer_ids:
            raise ValueError(f"duplicate layer_id: {lid}")
        layer_ids.add(lid)
        if layer.get("role") not in {"background", "subject", "label", "effect", "caption", "foreground", "midground"}:
            raise ValueError("unsupported layer role")
        z = layer.get("z_index")
        if isinstance(z, bool) or not isinstance(z, int):
            raise ValueError("layer.z_index must be an integer")
        for aid in layer.get("asset_ids", []):
            if aid not in asset_ids:
                raise ValueError(f"layer references unknown asset_id: {aid}")
    transitions = _obj(scene.get("transitions"), "transitions")
    for key in ("in", "out"):
        _text(transitions.get(key), f"transitions.{key}", allow_empty=True)
    _list(transitions.get("continuity"), "transitions.continuity", maximum=30)
    for requirement in _list(scene.get("quality_requirements"), "quality_requirements", 1, 30):
        _text(requirement, "quality_requirement")
    for requirement in _list(scene.get("required_features", []), "required_features", maximum=50):
        _text(requirement, "required_feature")
    for optional in ("engine_hints", "extensions"):
        if optional in scene:
            _obj(scene[optional], optional)
    return scene


def validate_adapter_compatibility(scene: dict, capabilities: dict) -> dict:
    """Return a structured compatibility result; never silently downgrade."""
    validate_scene(scene)
    _obj(capabilities, "adapter capabilities")
    _text(capabilities.get("adapter_id"), "adapter_id")
    supported_kinds = capabilities.get("supported_scene_kinds")
    supported_fps = capabilities.get("supported_fps")
    features = capabilities.get("features")
    if not isinstance(supported_kinds, list) or not isinstance(supported_fps, list) or not isinstance(features, list):
        raise ValueError("adapter capabilities require scene kinds, fps and features lists")
    reasons = []
    if scene["scene_kind"] not in supported_kinds:
        reasons.append("unsupported_scene_kind")
    if scene["fps"] not in supported_fps:
        reasons.append("unsupported_fps")
    maximum = capabilities.get("max_duration_frames")
    if isinstance(maximum, bool) or not isinstance(maximum, int) or maximum < 1:
        raise ValueError("max_duration_frames must be a positive integer")
    if scene["duration_frames"] > maximum:
        reasons.append("duration_exceeds_adapter_limit")
    missing = sorted(set(scene.get("required_features", [])) - set(features))
    if missing:
        reasons.append("missing_required_features")
    return {
        "compatible": not reasons,
        "adapter_id": capabilities["adapter_id"],
        "reasons": reasons,
        "missing_features": missing,
    }


def translate_legacy_director_scene(scene: dict, fps: int = 30) -> dict:
    """Losslessly wrap a legacy AI Director scene in the v1 contract.

    Legacy fields are retained verbatim in extensions. The adapter must not
    interpret absent semantic/camera/environment information as known facts.
    """
    scene = _obj(scene, "legacy scene")
    sid = scene.get("id")
    if isinstance(sid, bool) or not isinstance(sid, int) or sid < 1:
        raise ValueError("legacy scene requires a positive integer id")
    duration = scene.get("duration_sec", 4)
    if isinstance(duration, bool) or not isinstance(duration, (int, float)) or not math.isfinite(duration) or duration <= 0:
        raise ValueError("legacy duration_sec must be a positive finite number")
    title = _text(scene.get("title"), "legacy title")
    caption = _text(scene.get("caption"), "legacy caption")
    narration = _text(scene.get("narration", caption), "legacy narration")
    return validate_scene({
        "schema_version": SCHEMA_VERSION,
        "scene_id": f"legacy-scene-{sid}",
        "sequence_index": sid - 1,
        "scene_kind": "motion_graphic",
        "duration_frames": max(1, round(duration * fps)),
        "fps": fps,
        "narration": {"segment_id": f"legacy-narration-{sid}", "text": narration},
        "learning_objective": title,
        "key_claims": [caption],
        "subject": {"entity": title, "description": caption, "required_attributes": ["legacy_scene_content"]},
        "action": {"description": caption, "start_state": "unspecified_in_legacy_payload", "steps": ["preserve_legacy_scene_visuals"], "end_state": "unspecified_in_legacy_payload"},
        "environment": {"setting": "unspecified_in_legacy_payload", "depth_layers": 1},
        "camera": {"shot": "unspecified_in_legacy_payload", "angle": "unspecified_in_legacy_payload", "movement": "unspecified_in_legacy_payload", "focus_target": title},
        "lighting": {"key": "unspecified_in_legacy_payload", "fill": "unspecified_in_legacy_payload", "rim": "unspecified_in_legacy_payload", "exposure_intent": "preserve_legacy_renderer_defaults"},
        "style_profile": "legacy_ai_director_v1",
        "assets": [],
        "layers": [{"layer_id": "legacy-visuals", "role": "subject", "z_index": 0}],
        "transitions": {"in": "legacy_default", "out": "legacy_default", "continuity": []},
        "quality_requirements": ["preserve_existing_legacy_render_semantics"],
        "extensions": {"x-motion-legacy": scene}
    })


def canonical_json_sha256(scene: dict) -> str:
    validate_scene(scene)
    payload = json.dumps(scene, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()
