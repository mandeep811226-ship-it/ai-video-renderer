"""AI Director contract helpers.

The Director emits declarative scene plans only. Renderer execution remains in
trusted, versioned Python code; model output is validated before rendering.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

SUPPORTED_VISUALS = {
    "sun", "plant", "leaf", "droplet", "bubble", "co2", "oxygen",
    "glucose", "chloroplast", "arrow", "molecule", "particle", "label",
    "shape", "gear", "bar_chart", "mountain", "person", "bridge",
}
SUPPORTED_MOTIONS = {
    "pop", "grow", "pulse", "rise", "float", "slide", "orbit",
    "breathe", "sway", "drift", "fall", "spring",
}
SUPPORTED_SHAPES = {"circle", "ellipse", "rect", "rounded_rect", "triangle", "hexagon", "line", "diamond"}


def validate_director_job(job: dict) -> dict:
    if not isinstance(job, dict):
        raise ValueError("Director output must be a JSON object")
    if job.get("job_id") != "reel_app":
        raise ValueError("job_id must be reel_app")
    if job.get("aspect_ratio") != "9:16":
        raise ValueError("aspect_ratio must be 9:16")
    if job.get("quality", "preview_720p") not in {"preview_720p", "final_1080p"}:
        raise ValueError("unsupported quality")
    scenes = job.get("scenes")
    if not isinstance(scenes, list) or not 2 <= len(scenes) <= 12:
        raise ValueError("scenes must contain 2 to 12 scenes")
    ids = set()
    total = 0.0
    for index, scene in enumerate(scenes):
        if not isinstance(scene, dict):
            raise ValueError(f"scene {index + 1} must be an object")
        sid = scene.get("id")
        if isinstance(sid, bool) or not isinstance(sid, int) or sid < 1 or sid in ids:
            raise ValueError(f"scene {index + 1} has invalid or duplicate id")
        ids.add(sid)
        duration = scene.get("duration_sec")
        if isinstance(duration, bool) or not isinstance(duration, (int, float)) or not 2.5 <= duration <= 15:
            raise ValueError(f"scene {sid} duration_sec must be 2.5..15")
        total += float(duration)
        for field in ("title", "caption"):
            if not isinstance(scene.get(field), str) or not scene[field].strip():
                raise ValueError(f"scene {sid} requires {field}")
        visuals = scene.get("visuals")
        if not isinstance(visuals, list) or not 1 <= len(visuals) <= 24:
            raise ValueError(f"scene {sid} visuals must contain 1..24 objects")
        for vi, visual in enumerate(visuals):
            if not isinstance(visual, dict):
                raise ValueError(f"scene {sid} visual {vi + 1} must be an object")
            kind = visual.get("type")
            if kind not in SUPPORTED_VISUALS:
                raise ValueError(f"scene {sid} unsupported visual type: {kind}")
            if visual.get("motion", "pop") not in SUPPORTED_MOTIONS:
                raise ValueError(f"scene {sid} unsupported motion")
            for key in ("x", "y", "x2", "y2", "start", "duration", "size"):
                if key in visual:
                    value = visual[key]
                    if isinstance(value, bool) or not isinstance(value, (int, float)):
                        raise ValueError(f"scene {sid} visual {key} must be numeric")
                    if key in {"x", "y", "x2", "y2"} and not 0 <= value <= 1:
                        raise ValueError(f"scene {sid} visual {key} must be 0..1")
                    if key in {"start", "duration"} and value < 0:
                        raise ValueError(f"scene {sid} visual {key} cannot be negative")
            if kind == "shape" and visual.get("shape", "circle") not in SUPPORTED_SHAPES:
                raise ValueError(f"scene {sid} unsupported shape")
            if kind == "bar_chart":
                values = visual.get("values")
                if not isinstance(values, list) or not 1 <= len(values) <= 8:
                    raise ValueError(f"scene {sid} bar_chart requires 1..8 values")
                if any(isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or v < 0 for v in values) or max(values) <= 0:
                    raise ValueError(f"scene {sid} bar_chart values must be non-negative and not all zero")
        callouts = scene.get("callouts", [])
        if not isinstance(callouts, list) or len(callouts) > 12:
            raise ValueError(f"scene {sid} callouts must contain at most 12 items")
        for callout in callouts:
            if not isinstance(callout, dict) or not isinstance(callout.get("text"), str) or not callout["text"].strip():
                raise ValueError(f"scene {sid} callout requires text")
            start, end = callout.get("start", 0), callout.get("end", 2)
            if any(isinstance(v, bool) or not isinstance(v, (int, float)) for v in (start, end)) or start < 0 or end <= start or start >= duration:
                raise ValueError(f"scene {sid} callout has invalid timing")
    if total > 90:
        raise ValueError("total duration cannot exceed 90 seconds")
    return job


def load_director_job(path: str | Path) -> dict:
    try:
        job = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"invalid Director JSON: {exc}") from exc
    return validate_director_job(job)
