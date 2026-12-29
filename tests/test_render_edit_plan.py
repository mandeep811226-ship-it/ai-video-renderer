import hashlib
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.render_edit_plan import compile_supported_subset, resolve_media


def plan_for(path, digest):
    return {
        "schema_version": "edit-plan-v1", "project_id": "render-test",
        "profile": {"width": 720, "height": 1280, "fps": 30, "aspect_ratio": "9:16"},
        "source_media": [{"media_id": "m1", "kind": "video", "uri": "media/source.mp4",
                          "sha256": digest, "duration_sec": 12.0}],
        "tracks": [{"track_id": "v1", "kind": "video", "clips": [
            {"clip_id": "c1", "kind": "source_media", "media_id": "m1",
             "source_in_sec": 2.0, "source_out_sec": 7.0,
             "timeline_start_sec": 0.0, "duration_sec": 5.0,
             "speed": 1.0, "volume": 1.0, "fit": "cover"}
        ]}],
        "transitions": [], "captions": [],
        "audio": {"music": [], "voiceover": [], "master_gain": 1.0,
                  "duck_music_under_voice": True},
        "metadata": {"created_by": "test", "intent": "Trim a source clip"},
    }


class RenderEditPlanTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / "media").mkdir()
        self.media = self.root / "media" / "source.mp4"
        self.media.write_bytes(b"source-video-test-bytes")
        self.digest = hashlib.sha256(self.media.read_bytes()).hexdigest()

    def tearDown(self):
        self.temp.cleanup()

    def test_resolves_media_only_inside_media_directory(self):
        self.assertEqual(resolve_media("media/source.mp4", self.root), self.media)

    def test_rejects_path_traversal(self):
        with self.assertRaisesRegex(ValueError, "inside the media"):
            resolve_media("media/../../outside.mp4", self.root)

    def test_rejects_hash_mismatch(self):
        plan = plan_for(self.media, "0" * 64)
        with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
            compile_supported_subset(plan, self.root)

    @patch("scripts.render_edit_plan.probe_media")
    def test_compiles_verified_source_clip(self, probe):
        probe.return_value = {"format": {"duration": "12.0"},
                              "streams": [{"codec_type": "video"}]}
        clips, profile = compile_supported_subset(plan_for(self.media, self.digest), self.root)
        self.assertEqual(clips[0]["clip_id"], "c1")
        self.assertEqual(clips[0]["duration_sec"], 5.0)
        self.assertEqual(profile["fps"], 30)

    def test_rejects_unimplemented_captions(self):
        plan = plan_for(self.media, self.digest)
        plan["captions"] = [{"caption_id": "cap", "text": "Not silently ignored",
                             "start_sec": 0, "end_sec": 1}]
        with self.assertRaisesRegex(ValueError, "does not yet support captions"):
            compile_supported_subset(plan, self.root)

    @patch("scripts.render_edit_plan.probe_media")
    def test_rejects_source_range_duration_mismatch(self, probe):
        probe.return_value = {"format": {"duration": "12.0"},
                              "streams": [{"codec_type": "video"}]}
        plan = plan_for(self.media, self.digest)
        plan["tracks"][0]["clips"][0]["duration_sec"] = 4.0
        with self.assertRaisesRegex(ValueError, "must equal its selected source range"):
            compile_supported_subset(plan, self.root)


if __name__ == "__main__":
    unittest.main(verbosity=2)
