import copy
import unittest

from scripts.edit_plan_contract import (
    canonical_edit_plan_sha256,
    translate_legacy_director_job,
    translate_legacy_universal_job,
    validate_edit_plan,
)


def valid_plan():
    return {
        "schema_version": "edit-plan-v1",
        "project_id": "project-test-01",
        "profile": {"width": 720, "height": 1280, "fps": 30, "aspect_ratio": "9:16"},
        "source_media": [{
            "media_id": "source-video-01", "kind": "video",
            "uri": "media/source-video-01.mp4",
            "sha256": "a" * 64, "duration_sec": 42.0,
            "width": 1080, "height": 1920, "has_audio": True,
        }],
        "tracks": [{
            "track_id": "main-video", "kind": "video",
            "clips": [{
                "clip_id": "clip-a", "kind": "source_media",
                "media_id": "source-video-01", "source_in_sec": 3.0,
                "source_out_sec": 13.0, "timeline_start_sec": 0.0,
                "duration_sec": 10.0, "speed": 1.0, "fit": "cover",
            }],
        }, {
            "track_id": "titles", "kind": "overlay",
            "clips": [{
                "clip_id": "title-a", "kind": "text_overlay",
                "timeline_start_sec": 1.0, "duration_sec": 3.0,
                "text": "A clear title",
                "style": {"font_size": 48, "position": "safe_top"},
            }],
        }],
        "transitions": [],
        "captions": [{
            "caption_id": "caption-a", "text": "Original source footage",
            "start_sec": 1.0, "end_sec": 2.5,
        }],
        "audio": {"music": [], "voiceover": [], "master_gain": 1.0,
                  "duck_music_under_voice": True},
        "metadata": {"created_by": "test", "intent": "Trim and title source footage"},
    }


class EditPlanContractTests(unittest.TestCase):
    def test_accepts_source_video_edit_plan(self):
        plan = valid_plan()
        self.assertIs(validate_edit_plan(plan), plan)

    def test_rejects_unknown_top_level_fields(self):
        plan = valid_plan()
        plan["ffmpeg_command"] = "arbitrary"
        with self.assertRaisesRegex(ValueError, "unknown edit-plan fields"):
            validate_edit_plan(plan)

    def test_rejects_clip_reference_to_unknown_media(self):
        plan = valid_plan()
        plan["tracks"][0]["clips"][0]["media_id"] = "missing"
        with self.assertRaisesRegex(ValueError, "unknown media_id"):
            validate_edit_plan(plan)

    def test_rejects_source_out_before_source_in(self):
        plan = valid_plan()
        plan["tracks"][0]["clips"][0]["source_out_sec"] = 2
        with self.assertRaisesRegex(ValueError, "must exceed source_in_sec"):
            validate_edit_plan(plan)

    def test_rejects_source_range_past_media_duration(self):
        plan = valid_plan()
        plan["tracks"][0]["clips"][0]["source_out_sec"] = 50
        with self.assertRaisesRegex(ValueError, "exceeds source media duration"):
            validate_edit_plan(plan)

    def test_rejects_duplicate_clip_ids(self):
        plan = valid_plan()
        plan["tracks"][1]["clips"][0]["clip_id"] = "clip-a"
        with self.assertRaisesRegex(ValueError, "duplicate clip_id"):
            validate_edit_plan(plan)

    def test_rejects_transition_with_unknown_clip(self):
        plan = valid_plan()
        plan["transitions"] = [{
            "from_clip_id": "clip-a", "to_clip_id": "missing",
            "type": "crossfade", "duration_sec": .5,
        }]
        with self.assertRaisesRegex(ValueError, "unknown clip_id"):
            validate_edit_plan(plan)

    def test_rejects_caption_with_invalid_timing(self):
        plan = valid_plan()
        plan["captions"][0]["end_sec"] = .5
        with self.assertRaisesRegex(ValueError, "caption end_sec"):
            validate_edit_plan(plan)

    def test_legacy_director_adapter_preserves_scene_payload_and_marks_legacy(self):
        legacy_scene = {"id": 1, "duration_sec": 5, "title": "A title",
                        "caption": "A caption", "visuals": [{"type": "gear"}]}
        plan = translate_legacy_director_job({"job_id": "reel_app", "scenes": [legacy_scene]})
        clip = plan["tracks"][0]["clips"][0]
        self.assertEqual(clip["legacy_payload"], legacy_scene)
        self.assertEqual(clip["kind"], "generated_scene")
        self.assertEqual(plan["source_media"], [])
        self.assertIn("does not edit existing source footage", plan["metadata"]["warnings"][0])

    def test_legacy_universal_adapter_preserves_payload(self):
        scene = {"schema_version": 1, "id": 2, "duration_sec": 4,
                 "elements": [{"id": "title", "type": "text", "x": 0, "y": 0,
                               "width": .5, "height": .2, "text": "Hello"}]}
        plan = translate_legacy_universal_job({"scenes": [scene]})
        self.assertEqual(plan["tracks"][0]["clips"][0]["legacy_payload"], scene)

    def test_canonical_hash_is_stable(self):
        plan = valid_plan()
        self.assertEqual(canonical_edit_plan_sha256(plan),
                         canonical_edit_plan_sha256(copy.deepcopy(plan)))


if __name__ == "__main__":
    unittest.main(verbosity=2)
