"""Regression tests for renderer job validation and narration handling."""
import unittest

from scripts.generate_images import validate_job
from scripts.render_ffmpeg import sanitize_narration, choose_voice, scene_narration, voice_candidates, synth_tts
from PIL import ImageChops
from scripts.motion_engine import render_frame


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

    def test_accepts_animated_visuals_and_timed_callouts(self):
        job = valid_job()
        job["scenes"][0]["visuals"] = [
            {"type": "sun", "x": 0.8, "y": 0.2, "start": 0.0, "duration": 1.0},
            {"type": "plant", "x": 0.5, "y": 0.8, "size": 0.4, "start": 0.2, "duration": 2.0}
        ]
        job["scenes"][0]["callouts"] = [
            {"text": "Light reaches the leaf", "start": 0.2, "end": 3.5, "x": 0.5, "y": 0.9}
        ]
        self.assertEqual(len(validate_job(job)), 1)

    def test_rejects_unsupported_visual_type(self):
        job = valid_job()
        job["scenes"][0]["visuals"] = [{"type": "spaceship", "x": 0.5, "y": 0.5}]
        with self.assertRaisesRegex(ValueError, "unsupported visual type"):
            validate_job(job)

    def test_rejects_visual_coordinate_outside_canvas(self):
        job = valid_job()
        job["scenes"][0]["visuals"] = [{"type": "sun", "x": 1.5, "y": 0.5}]
        with self.assertRaisesRegex(ValueError, "between 0 and 1"):
            validate_job(job)

    def test_rejects_unsupported_motion_behaviour(self):
        job = valid_job()
        job["scenes"][0]["visuals"] = [{"type": "sun", "motion": "teleport", "x": .5, "y": .5}]
        with self.assertRaisesRegex(ValueError, "unsupported motion"):
            validate_job(job)

    def test_rejects_non_integer_motion_seed(self):
        job = valid_job()
        job["scenes"][0]["visuals"] = [{"type": "particle", "motion": "drift", "seed": 1.5}]
        with self.assertRaisesRegex(ValueError, "seed must be an integer"):
            validate_job(job)

    def test_rejects_invalid_callout_timing(self):
        job = valid_job()
        job["scenes"][0]["callouts"] = [{"text": "Too late", "start": 8, "end": 9}]
        with self.assertRaisesRegex(ValueError, "invalid timing"):
            validate_job(job)

    def test_motion_engine_changes_frames_over_time(self):
        scene = {
            "title": "A plant grows",
            "visuals": [
                {"type": "sun", "x": 0.78, "y": 0.2, "size": 0.1, "start": 0, "duration": 0.8},
                {"type": "plant", "x": 0.5, "y": 0.84, "size": 0.42, "start": 0, "duration": 2.5}
            ],
            "callouts": [{"text": "Sunlight", "start": 0.2, "end": 3.8, "x": 0.5, "y": 0.9}]
        }
        first = render_frame(scene, 0.2, 4.0, 360, 640, 1)
        later = render_frame(scene, 2.8, 4.0, 360, 640, 1)
        self.assertIsNotNone(ImageChops.difference(first, later).getbbox())

    def test_callout_joins_two_lines_with_real_newline(self):
        from unittest.mock import Mock
        from PIL import Image, ImageDraw
        from scripts.motion_engine import _draw_callouts

        image = Image.new("RGBA", (360, 640), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image, "RGBA")
        font = Mock()
        font.size = 20
        font.wrap.return_value = ["First caption line", "Second caption line"]
        font.measure.side_effect = lambda _draw, line, _scene_id: len(line) * 8

        _draw_callouts(
            draw,
            [{"text": "First caption line Second caption line", "start": 0, "end": 2}],
            1.0, 360, 640, font, 1,
        )

        rendered_text = font.draw.call_args.args[2]
        self.assertEqual(rendered_text, "First caption line\nSecond caption line")
        self.assertEqual(rendered_text.count("\n"), 1)

    def test_generic_visual_shapes_render(self):
        from scripts.motion_engine import render_frame
        for shape in ("circle", "ellipse", "rect", "rounded_rect", "triangle", "hexagon", "line", "diamond"):
            scene = {"visuals": [{"type": "shape", "shape": shape, "x": .5, "y": .5,
                                  "size": .12, "start": 0, "duration": 1, "motion": "grow"}]}
            first = render_frame(scene, .1, 2, 240, 426, 3)
            later = render_frame(scene, 1.2, 2, 240, 426, 3)
            self.assertIsNotNone(ImageChops.difference(first, later).getbbox())

    def test_semantic_mountain_person_and_bridge_render(self):
        scene = {"title": "Climb to the summit", "visuals": [
            {"type": "mountain", "x": .52, "y": .43, "size": .24, "start": 0, "duration": 5},
            {"type": "person", "x": .47, "y": .78, "size": .16, "start": 0, "duration": 5, "motion": "sway"},
            {"type": "bridge", "x": .5, "y": .67, "size": .16, "start": 0, "duration": 5}
        ]}
        frame = render_frame(scene, 1.2, 5, 360, 640, 7)
        self.assertEqual(frame.size, (360, 640))
        self.assertGreater(len(set(frame.getdata())), 100)

    def test_gear_and_bar_chart_render(self):
        from scripts.motion_engine import render_frame
        scene = {"visuals": [
            {"type": "gear", "x": .32, "y": .5, "size": .12, "spin": 1.2, "start": 0, "duration": 1},
            {"type": "bar_chart", "x": .7, "y": .5, "size": .1, "values": [2, 5, 3, 8], "start": 0, "duration": 1}
        ]}
        first = render_frame(scene, .1, 2, 360, 640, 4)
        later = render_frame(scene, 1.3, 2, 360, 640, 4)
        self.assertIsNotNone(ImageChops.difference(first, later).getbbox())

    def test_rejects_unsupported_generic_shape(self):
        job = valid_job()
        job["scenes"][0]["visuals"] = [{"type": "shape", "shape": "starburst"}]
        with self.assertRaisesRegex(ValueError, "unsupported shape"):
            validate_job(job)

    def test_rejects_invalid_bar_chart_values(self):
        job = valid_job()
        job["scenes"][0]["visuals"] = [{"type": "bar_chart", "values": [1, -2, 3]}]
        with self.assertRaisesRegex(ValueError, "bar_chart values"):
            validate_job(job)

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


    def test_motion_primitives_are_deterministic_and_seekable(self):
        from scripts.motion_rules import seeded, segment, track, wave
        self.assertEqual(seeded(7, 3), seeded(7, 3))
        self.assertEqual(segment(-1, 0, 1), 0)
        self.assertEqual(segment(2, 0, 1), 1)
        self.assertAlmostEqual(track(.5, [(0, 0), (1, 10)], "linear"), 5)
        self.assertAlmostEqual(wave(0, 2), wave(2, 2))

    def test_flow_passes_through_key_poses_without_overshoot(self):
        from scripts.motion_rules import flow
        keys = [(0, 0), (1, 10), (2, 15), (3, 30)]
        self.assertAlmostEqual(flow(1, keys), 10)
        values = [flow(i / 10, keys) for i in range(31)]
        self.assertTrue(all(a <= b for a, b in zip(values, values[1:])))
        self.assertGreaterEqual(min(values), 0)
        self.assertLessEqual(max(values), 30)

    def test_motion_primitives_reject_invalid_timing(self):
        from scripts.motion_rules import segment, track, wave
        with self.assertRaises(ValueError):
            segment(0, 1, 1)
        with self.assertRaises(ValueError):
            track(0, [(1, 0), (1, 2)])
        with self.assertRaises(ValueError):
            wave(0, 0)

    def test_new_motion_behaviours_render_distinct_frames(self):
        from scripts.motion_engine import render_frame
        for behaviour in ("breathe", "sway", "drift", "fall", "spring", "grow"):
            scene = {"visuals": [{"type": "particle", "x": .5, "y": .3, "size": .08,
                                  "start": 0, "duration": 1, "motion": behaviour, "seed": 19}]}
            first = render_frame(scene, .1, 2, 240, 426, 2)
            later = render_frame(scene, 1.4, 2, 240, 426, 2)
            self.assertIsNotNone(ImageChops.difference(first, later).getbbox())

    def test_ai_director_caption_is_used_as_narration_fallback(self):
        self.assertEqual(scene_narration({"caption": "Explain this clearly", "title": "Short title"}), "Explain this clearly")
        self.assertEqual(scene_narration({"title": "Title only"}), "Title only")
        self.assertEqual(scene_narration({"narration": "Explicit voiceover", "caption": "Caption"}), "Explicit voiceover")

    def test_sanitizes_narration_markup(self):
        self.assertEqual(sanitize_narration("**Hello** <b>world</b>"), "Hello world")

    def test_selects_hindi_voice_for_devanagari(self):
        self.assertEqual(choose_voice("नमस्ते दुनिया", None), "hi-IN-MadhurNeural")

    def test_selects_english_voice_for_latin_text(self):
        self.assertEqual(choose_voice("Hello world", None), "en-US-AndrewNeural")

    def test_voice_candidates_keep_language_and_preferred_voice_first(self):
        self.assertEqual(
            voice_candidates("Hello world", "en-US-AndrewNeural"),
            ["en-US-AndrewNeural", "en-US-GuyNeural", "en-US-JennyNeural"],
        )
        self.assertEqual(
            voice_candidates("नमस्ते दुनिया", "hi-IN-MadhurNeural"),
            ["hi-IN-MadhurNeural", "hi-IN-SwaraNeural"],
        )





class TtsFailoverTests(unittest.IsolatedAsyncioTestCase):
    async def test_falls_back_to_next_voice_after_primary_retries_fail(self):
        import tempfile
        from pathlib import Path
        from unittest.mock import patch

        calls = []

        class FakeCommunicate:
            def __init__(self, text, voice):
                self.voice = voice
                calls.append(voice)

            async def save(self, destination):
                if self.voice == "en-US-AndrewNeural":
                    raise ConnectionError("simulated websocket close 1006")
                Path(destination).write_bytes(b"x" * 2048)

        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "voice.mp3"
            with patch("scripts.render_ffmpeg.edge_tts.Communicate", FakeCommunicate), \\
                 patch("scripts.render_ffmpeg.asyncio.sleep", return_value=None):
                success = await synth_tts(
                    "Hello world", "en-US-AndrewNeural", output, attempts_per_voice=2
                )

            self.assertTrue(success)
            self.assertEqual(
                calls,
                ["en-US-AndrewNeural", "en-US-AndrewNeural", "en-US-GuyNeural"],
            )
            self.assertGreater(output.stat().st_size, 1024)

    async def test_removes_partial_audio_after_failed_attempts(self):
        import tempfile
        from pathlib import Path
        from unittest.mock import patch

        class BrokenCommunicate:
            def __init__(self, text, voice):
                pass

            async def save(self, destination):
                Path(destination).write_bytes(b"partial")
                raise ConnectionError("simulated connection reset")

        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "voice.mp3"
            with patch("scripts.render_ffmpeg.edge_tts.Communicate", BrokenCommunicate), \\
                 patch("scripts.render_ffmpeg.asyncio.sleep", return_value=None):
                success = await synth_tts(
                    "Hello world", "en-US-AndrewNeural", output, attempts_per_voice=1
                )

            self.assertFalse(success)
            self.assertFalse(output.exists())

if __name__ == "__main__":
    unittest.main(verbosity=2)
