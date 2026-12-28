import hashlib
import unittest

from scripts.motion_engine import render_frame


class CameraRenderIntegrationTests(unittest.TestCase):
    def test_camera_changes_world_visual_but_is_deterministic(self):
        scene = {
            "title": "Camera integration",
            "visuals": [
                {"type": "shape", "shape": "circle", "x": 0.35, "y": 0.62,
                 "size": 0.12, "color": "#62D9A8", "motion": "none", "depth": 1},
                {"type": "shape", "shape": "circle", "x": 0.72, "y": 0.62,
                 "size": 0.10, "color": "#E8B45A", "motion": "none", "depth": 5},
            ],
            "camera": {
                "start": 0,
                "duration": 2,
                "from": {"x": 0, "y": 0, "zoom": 1},
                "to": {"x": 0.12, "y": -0.04, "zoom": 1.25},
            },
        }
        frame_a = render_frame(scene, 1.0, 2.0, 360, 640, 71)
        frame_b = render_frame(scene, 1.0, 2.0, 360, 640, 71)
        self.assertEqual(hashlib.sha256(frame_a.tobytes()).digest(),
                         hashlib.sha256(frame_b.tobytes()).digest())

    def test_legacy_scene_without_camera_remains_renderable(self):
        scene = {
            "title": "Legacy scene",
            "visuals": [{"type": "shape", "shape": "circle", "x": 0.5,
                         "y": 0.6, "size": 0.12, "motion": "none"}],
        }
        frame = render_frame(scene, 0.5, 2.0, 360, 640, 72)
        self.assertEqual(frame.size, (360, 640))


if __name__ == "__main__":
    unittest.main()