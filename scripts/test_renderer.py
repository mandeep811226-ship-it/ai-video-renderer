"""Regression tests for renderer job validation and narration handling."""
import unittest

from scripts.generate_images import validate_job
from scripts.render_ffmpeg import sanitize_narration, choose_voice


def valid_job():
    return {
        "theme": {"accent": "#38BDF8"},
        "scenes": [{
            "id": 1,
            "duration_sec": 4,
            "template": "hook_card",
            "title": "A valid title",
            "bullets": [],
            "narration": "A valid narration."
        }]
    }


class RendererValidationTests(unittest.TestCase):
    def test_accepts_valid_job(self):
        self.assertEqual(len(validate_job(valid_job())), 1)

    def test_rejects_duplicate_scene_ids(self):
        job = valid_job()
        job["scenes"].append(dict(job["scenes"][0]))
        with self.assertRaisesRegex(ValueError, "Duplicate scene id"):
            validate_job(job)

    def test_rejects_duration_outside_limits(self):
        job = valid_job()
        job["scenes"][0]["duration_sec"] = 2
        with self.assertRaisesRegex(ValueError, "duration"):
            validate_job(job)

    def test_rejects_unsupported_template(self):
        job = valid_job()
        job["scenes"][0]["template"] = "unknown_template"
        with self.assertRaisesRegex(ValueError, "unsupported template"):
            validate_job(job)

    def test_rejects_non_list_bullets(self):
        job = valid_job()
        job["scenes"][0]["bullets"] = "not a list"
        with self.assertRaisesRegex(ValueError, "bullets"):
            validate_job(job)

    def test_rejects_invalid_theme_colour(self):
        job = valid_job()
        job["theme"]["accent"] = "blue"
        with self.assertRaisesRegex(ValueError, "hex colour"):
            validate_job(job)

    def test_rejects_more_than_sixty_scenes(self):
        job = valid_job()
        job["scenes"] = [dict(job["scenes"][0], id=i) for i in range(1, 62)]
        with self.assertRaisesRegex(ValueError, "60-scene"):
            validate_job(job)

    def test_sanitizes_narration_markup(self):
        self.assertEqual(sanitize_narration("**Hello** <b>world</b>"), "Hello world")

    def test_selects_hindi_voice_for_devanagari(self):
        self.assertEqual(choose_voice("नमस्ते दुनिया", None), "hi-IN-MadhurNeural")

    def test_selects_english_voice_for_latin_text(self):
        self.assertEqual(choose_voice("Hello world", None), "en-US-AndrewNeural")


if __name__ == "__main__":
    unittest.main(verbosity=2)
