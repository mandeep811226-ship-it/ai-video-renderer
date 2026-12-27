"""Versioned, topic-neutral scene data contract for renderer jobs.

Schema v2 describes what is in a scene, not how a topic should look.
Rendering support can grow independently while old template-based jobs remain valid.
"""
from __future__ import annotations

import re
from typing import Any

SCHEMA_VERSION = 2
ELEMENT_TYPES = {"text", "rect", "ellipse", "line", "arrow", "image"}
CONNECTION_TYPES = {"line", "arrow"}
HEX_COLOR = re.compile(r"^#[0-9A-Fa-f]{6}$")


def _number(value: Any, label: str, low: float, high: float) -> None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{label} must be a number")
    if not low <= value <= high:
        raise ValueError(f"{label} must be between {low} and {high}")


def _color(value: Any, label: str) -> None:
    if not isinstance(value, str) or not HEX_COLOR.fullmatch(value):
        raise ValueError(f"{label} must be a six-digit hex colour")


def validate_v2_job(job: dict[str, Any]) -> list[dict[str, Any]]:
    """Validate the v2 scene contract and return its scenes."""
    if not isinstance(job, dict):
        raise ValueError("Job must be a JSON object")
    if job.get("schema_version") != SCHEMA_VERSION:
        raise ValueError(f"schema_version must be {SCHEMA_VERSION}")

    scenes = job.get("scenes")
    if not isinstance(scenes, list) or not scenes:
        raise ValueError("Job must contain a non-empty scenes list")
    if len(scenes) > 60:
        raise ValueError("Job exceeds the 60-scene safety limit")

    scene_ids: set[int] = set()
    for index, scene in enumerate(scenes):
        if not isinstance(scene, dict):
            raise ValueError(f"Scene {index + 1} must be an object")
        sid = scene.get("id")
        if isinstance(sid, bool) or not isinstance(sid, int) or not 1 <= sid <= 9999:
            raise ValueError(f"Scene {index + 1} has an invalid id")
        if sid in scene_ids:
            raise ValueError(f"Duplicate scene id: {sid}")
        scene_ids.add(sid)
        _number(scene.get("duration_sec", 4), f"Scene {sid} duration_sec", 2.5, 60)

        elements = scene.get("elements", [])
        if not isinstance(elements, list) or len(elements) > 100:
            raise ValueError(f"Scene {sid} elements must be a list of at most 100 items")
        element_ids: set[str] = set()
        for pos, element in enumerate(elements):
            if not isinstance(element, dict):
                raise ValueError(f"Scene {sid} element {pos + 1} must be an object")
            eid = element.get("id")
            if not isinstance(eid, str) or not eid.strip() or len(eid) > 64:
                raise ValueError(f"Scene {sid} element {pos + 1} needs a non-empty id (max 64 chars)")
            if eid in element_ids:
                raise ValueError(f"Scene {sid} has duplicate element id: {eid}")
            element_ids.add(eid)
            kind = element.get("type")
            if kind not in ELEMENT_TYPES:
                raise ValueError(f"Scene {sid} element {eid} has unsupported type: {kind}")
            for key in ("x", "y"):
                _number(element.get(key), f"Scene {sid} element {eid} {key}", 0, 1)
            if kind not in {"line", "arrow"}:
                for key in ("width", "height"):
                    _number(element.get(key), f"Scene {sid} element {eid} {key}", 0.001, 1)
            else:
                for key in ("x2", "y2"):
                    _number(element.get(key), f"Scene {sid} element {eid} {key}", 0, 1)
            _number(element.get("opacity", 1), f"Scene {sid} element {eid} opacity", 0, 1)
            _number(element.get("rotation", 0), f"Scene {sid} element {eid} rotation", -3600, 3600)
            z = element.get("z_index", 0)
            if isinstance(z, bool) or not isinstance(z, int) or not -1000 <= z <= 1000:
                raise ValueError(f"Scene {sid} element {eid} z_index must be an integer from -1000 to 1000")
            style = element.get("style", {})
            if not isinstance(style, dict):
                raise ValueError(f"Scene {sid} element {eid} style must be an object")
            if "fill" in style:
                _color(style["fill"], f"Scene {sid} element {eid} fill")
            if "stroke" in style:
                _color(style["stroke"], f"Scene {sid} element {eid} stroke")
            if "stroke_width" in style:
                _number(style["stroke_width"], f"Scene {sid} element {eid} stroke_width", 0, 0.1)
            if kind == "text" and (not isinstance(element.get("text"), str) or not element["text"].strip()):
                raise ValueError(f"Scene {sid} text element {eid} needs non-empty text")
            if kind == "image" and (not isinstance(element.get("asset"), str) or not element["asset"].strip()):
                raise ValueError(f"Scene {sid} image element {eid} needs an asset key")

        connections = scene.get("connections", [])
        if not isinstance(connections, list) or len(connections) > 150:
            raise ValueError(f"Scene {sid} connections must be a list of at most 150 items")
        connection_ids: set[str] = set()
        for pos, connection in enumerate(connections):
            if not isinstance(connection, dict):
                raise ValueError(f"Scene {sid} connection {pos + 1} must be an object")
            cid = connection.get("id")
            if not isinstance(cid, str) or not cid.strip() or cid in connection_ids:
                raise ValueError(f"Scene {sid} connection {pos + 1} needs a unique non-empty id")
            connection_ids.add(cid)
            if connection.get("type", "arrow") not in CONNECTION_TYPES:
                raise ValueError(f"Scene {sid} connection {cid} has unsupported type")
            source, target = connection.get("from"), connection.get("to")
            if source not in element_ids or target not in element_ids:
                raise ValueError(f"Scene {sid} connection {cid} references an unknown element")
            if source == target:
                raise ValueError(f"Scene {sid} connection {cid} cannot connect an element to itself")
            style = connection.get("style", {})
            if not isinstance(style, dict):
                raise ValueError(f"Scene {sid} connection {cid} style must be an object")
            if "stroke" in style:
                _color(style["stroke"], f"Scene {sid} connection {cid} stroke")
            if "stroke_width" in style:
                _number(style["stroke_width"], f"Scene {sid} connection {cid} stroke_width", 0, 0.1)
    return scenes
