import copy
import unittest

from scripts.motion_scene_contract import canonical_json_sha256, translate_legacy_director_scene, validate_adapter_compatibility, validate_scene


def valid_scene():
    import json
    from pathlib import Path
    return json.loads((Path(__file__).parent.parent / "fixtures" / "scene_v1_engine_intake.json").read_text(encoding="utf-8"))


class MotionSceneContractTests(unittest.TestCase):
    def test_accepts_canonical_fixture(self):
        self.assertEqual(validate_scene(valid_scene())["schema_version"], "1.0")

    def test_rejects_unknown_top_level_field(self):
        scene = valid_scene()
        scene["renderer_private_flag"] = True
        with self.assertRaisesRegex(ValueError, "unknown top-level"):
            validate_scene(scene)

    def test_rejects_boolean_frame_count(self):
        scene = valid_scene()
        scene["duration_frames"] = True
        with self.assertRaisesRegex(ValueError, "duration_frames"):
            validate_scene(scene)

    def test_rejects_duplicate_layer_ids(self):
        scene = valid_scene()
        scene["layers"].append(copy.deepcopy(scene["layers"][0]))
        with self.assertRaisesRegex(ValueError, "duplicate layer_id"):
            validate_scene(scene)

    def test_rejects_unknown_asset_reference(self):
        scene = valid_scene()
        scene["layers"][0]["asset_ids"] = ["missing"]
        with self.assertRaisesRegex(ValueError, "unknown asset_id"):
            validate_scene(scene)

    def test_rejects_bad_asset_digest(self):
        scene = valid_scene()
        scene["assets"] = [{"asset_id": "mesh", "source": "local", "licence": "MIT", "sha256": "bad", "redistribution": "allowed"}]
        with self.assertRaisesRegex(ValueError, "64 hexadecimal"):
            validate_scene(scene)

    def test_legacy_translation_preserves_original_payload(self):
        legacy = {"id": 1, "duration_sec": 5, "title": "Gears", "caption": "Two gears rotate in opposite directions.", "visuals": [{"type": "gear", "x": 0.4, "y": 0.5}]}
        canonical = translate_legacy_director_scene(legacy)
        self.assertEqual(canonical["extensions"]["x-motion-legacy"], legacy)
        self.assertEqual(canonical["duration_frames"], 150)

    def test_rejects_adapter_missing_required_feature(self):
        scene = valid_scene()
        scene["required_features"] = ["camera_motion", "depth_layers"]
        result = validate_adapter_compatibility(scene, {"adapter_id": "flat", "supported_scene_kinds": ["scientific_visual"], "supported_fps": [30], "max_duration_frames": 300, "features": ["camera_motion"]})
        self.assertFalse(result["compatible"])
        self.assertEqual(result["missing_features"], ["depth_layers"])

    def test_accepts_compatible_adapter(self):
        scene = valid_scene()
        scene["required_features"] = ["camera_motion"]
        result = validate_adapter_compatibility(scene, {"adapter_id": "3d", "supported_scene_kinds": ["scientific_visual"], "supported_fps": [30], "max_duration_frames": 300, "features": ["camera_motion"]})
        self.assertTrue(result["compatible"])

    def test_canonical_hash_is_stable(self):
        scene = valid_scene()
        self.assertEqual(canonical_json_sha256(scene), canonical_json_sha256(copy.deepcopy(scene)))


if __name__ == "__main__":
    unittest.main(verbosity=2)
