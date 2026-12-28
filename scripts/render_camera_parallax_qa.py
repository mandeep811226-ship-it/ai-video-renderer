"""Render dedicated 9:16 and 16:9 camera-parallax QA samples."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from scripts.motion_engine import render_animated_clip, render_frame

OUT = Path("output")
DURATION = 4.0
FPS = 24

SCENE = {
    "title": "One Camera. Multiple Depths.",
    "camera": {
        "start": 0.0,
        "duration": 4.0,
        "from": {"x": -0.015, "y": 0.0, "zoom": 1.0},
        "to": {"x": 0.12, "y": -0.035, "zoom": 1.28},
    },
    "visuals": [
        {"type": "mountain", "x": 0.48, "y": 0.49, "size": 0.30,
         "depth": 5, "motion": "none", "start": 0, "duration": 4,
         "color": "#607D9B"},
        {"type": "shape", "shape": "circle", "x": 0.18, "y": 0.58,
         "size": 0.075, "depth": 4, "motion": "none", "start": 0, "duration": 4,
         "color": "#69A9C7"},
        {"type": "shape", "shape": "rounded_rect", "x": 0.78, "y": 0.60,
         "size": 0.095, "scale_x": 1.35, "scale_y": 0.7, "depth": 1,
         "motion": "none", "start": 0, "duration": 4, "color": "#E7A85B"},
        {"type": "arrow", "x": 0.18, "y": 0.70, "x2": 0.78, "y2": 0.70,
         "depth": 2, "motion": "none", "start": 0, "duration": 4,
         "color": "#8BE0C2"},
        {"type": "label", "x": 0.18, "y": 0.79, "label": "FAR LAYER",
         "size": 0.035, "depth": 5, "motion": "none", "start": 0, "duration": 4,
         "color": "#B8D9E8"},
        {"type": "label", "x": 0.78, "y": 0.79, "label": "NEAR LAYER",
         "size": 0.035, "depth": 1, "motion": "none", "start": 0, "duration": 4,
         "color": "#FFD19A"},
    ],
    "callouts": [
        {"text": "Foreground shifts more than the distant background",
         "start": 0.25, "end": 3.8, "x": 0.5, "y": 0.91}
    ],
}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    outputs = []
    for name, width, height in (
        ("camera-parallax-9x16", 720, 1280),
        ("camera-parallax-16x9", 1280, 720),
    ):
        video = OUT / f"{name}.mp4"
        render_animated_clip(SCENE, video, width, height, DURATION, FPS, 901)
        # A mid-move still makes framing and overlay placement reviewable.
        frame = render_frame(SCENE, 2.0, DURATION, width, height, 901)
        frame.save(OUT / f"{name}-midpoint.png")
        outputs.append({
            "file": video.name,
            "width": width,
            "height": height,
            "duration_sec": DURATION,
            "fps": FPS,
            "bytes": video.stat().st_size,
            "midpoint_sha256": hashlib.sha256(frame.tobytes()).hexdigest(),
        })

    # Render timestamps in opposite orders; absolute-time sampling must match.
    forward = [0.5, 1.5, 2.5, 3.5]
    reverse = list(reversed(forward))
    hashes_forward = {
        t: hashlib.sha256(render_frame(SCENE, t, DURATION, 360, 640, 901).tobytes()).hexdigest()
        for t in forward
    }
    hashes_reverse = {
        t: hashlib.sha256(render_frame(SCENE, t, DURATION, 360, 640, 901).tobytes()).hexdigest()
        for t in reverse
    }
    if hashes_forward != hashes_reverse:
        raise SystemExit("Camera render is not deterministic across timestamp order")

    manifest = {"scene": "camera-parallax-qa", "outputs": outputs,
                "reverse_timestamp_hashes_match": True}
    (OUT / "camera-parallax-qa.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
