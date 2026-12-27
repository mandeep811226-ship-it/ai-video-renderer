"""Phase 2 universal scene schema and rendering regression tests."""
import tempfile
import unittest
from pathlib import Path
from PIL import Image

from scripts.universal_scene import validate_universal_scene, render_universal_scene


def valid_scene():
    return {
        "schema_version": 1,
        "id": 1,
        "duration_sec": 5,
        "background": "#101820",
        "elements": [
            {"id": "title", "type": "text", "x": 0.08, "y": 0.08,
             "width": 0.84, "height": 0.16, "text": "Gearbox",
             "style": {"fill": "#FFFFFF", "font_size": 48, "bold": True}},
            {"id": "gear-a", "type": "ellipse", "x": 0.20, "y": 0.40,
             "width": 0.20, "height": 0.20,
             "style": {"fill": "#38BDF8", "stroke": "#FFFFFF", "stroke_width": 3}},
            {"id": "gear-link", "type": "arrow", "x": 0.42, "y": 0.50,
             "x2": 0.62, "y2": 0.50, "style": {"stroke": "#F59E0B", "stroke_width": 4}},
            {"id": "gear-b", "type": "rect", "x": 0.66, "y": 0.40,
             "width": 0.20, "height": 0.20, "style": {"fill": "#22C55E"}}
        ]
    }


class UniversalSceneValidationTests(unittest.TestCase):
    def test_accepts_valid_scene(self):
        self.assertIs(validate_universal_scene(valid_scene()), valid_scene() if False else valid_scene()) if False else self.assertEqual(validate_universal_scene(valid_scene())["schema_version"], 1)

    def test_rejects_unknown_schema_version(self):
        scene = valid_scene()
        scene["schema_version"] = 2
        with self.assertRaisesRegex(ValueError, "schema_version"):
            validate_universal_scene(scene)

    def test_rejects_duplicate_element_ids(self):
        scene = valid_scene()
        scene["elements"].append(dict(scene["elements"][0]))
        with self.assertRaisesRegex(ValueError, "duplicate element id"):
            validate_universal_scene(scene)

    def test_rejects_unknown_component_type(self):
        scene = valid_scene()
        scene["elements"][0]["type"] = "video"
        with self.assertRaisesRegex(ValueError, "unsupported type"):
            validate_universal_scene(scene)

    def test_rejects_out_of_bounds_geometry(self):
        scene = valid_scene()
        scene["elements"][0]["x"] = 0.5
        with self.assertRaisesRegex(ValueError, "extends beyond"):
            validate_universal_scene(scene)

    def test_rejects_bad_colour(self):
        scene = valid_scene()
        scene["elements"][1]["style"]["fill"] = "blue"
        with self.assertRaisesRegex(ValueError, "six-digit hex"):
            validate_universal_scene(scene)

    def test_rejects_boolean_coordinates(self):
        scene = valid_scene()
        scene["elements"][0]["x"] = True
        with self.assertRaisesRegex(ValueError, "must be a number"):
            validate_universal_scene(scene)

    def test_rejects_empty_elements(self):
        scene = valid_scene()
        scene["elements"] = []
        with self.assertRaisesRegex(ValueError, "non-empty"):
            validate_universal_scene(scene)

    def test_renders_all_supported_components(self):
        scene = valid_scene()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "scene.jpg"
            image = render_universal_scene(scene, 720, 1280, path)
            self.assertTrue(path.exists())
            self.assertEqual(image.size, (720, 1280))
            self.assertNotEqual(image.getpixel((360, 640)), (16, 24, 32))

    def test_render_is_deterministic(self):
        scene = valid_scene()
        with tempfile.TemporaryDirectory() as tmp:
            first = Path(tmp) / "a.png"
            second = Path(tmp) / "b.png"
            render_universal_scene(scene, 360, 640, first)
            render_universal_scene(scene, 360, 640, second)
            self.assertEqual(first.read_bytes(), second.read_bytes())


if __name__ == "__main__":
    unittest.main(verbosity=2)
