import json
import unittest
from pathlib import Path

from scripts.motion_scene_contract import validate_scene


ROOT = Path(__file__).resolve().parent.parent
BENCH = ROOT / "benchmarks" / "a3"


class A3BenchmarkInputTests(unittest.TestCase):
    def test_manifest_has_three_controlled_scenes(self):
        manifest = json.loads((BENCH / "benchmark_manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(len(manifest["scenes"]), 3)
        self.assertEqual(manifest["canvas"], {"width": 720, "height": 1280, "aspect_ratio": "9:16"})
        self.assertEqual(manifest["fps"], 30)
        self.assertEqual(manifest["duration_frames"], 300)

    def test_all_scene_briefs_validate_against_a2_contract(self):
        manifest = json.loads((BENCH / "benchmark_manifest.json").read_text(encoding="utf-8"))
        for filename in manifest["scenes"]:
            with self.subTest(scene=filename):
                scene = json.loads((BENCH / filename).read_text(encoding="utf-8"))
                validate_scene(scene)
                self.assertEqual(scene["duration_frames"], manifest["duration_frames"])
                self.assertEqual(scene["fps"], manifest["fps"])
                self.assertTrue(scene["required_features"])

    def test_scene_ids_are_unique(self):
        manifest = json.loads((BENCH / "benchmark_manifest.json").read_text(encoding="utf-8"))
        ids = [json.loads((BENCH / name).read_text(encoding="utf-8"))["scene_id"] for name in manifest["scenes"]]
        self.assertEqual(len(ids), len(set(ids)))


if __name__ == "__main__":
    unittest.main(verbosity=2)
