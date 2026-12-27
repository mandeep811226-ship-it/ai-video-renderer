import unittest

from scripts.ai_director_contract import validate_director_job


def sample():
    return {
        "job_id": "reel_app",
        "aspect_ratio": "9:16",
        "quality": "preview_720p",
        "scenes": [{
            "id": 1, "duration_sec": 5, "title": "How gears work",
            "caption": "Motion transfers through teeth",
            "visuals": [
                {"type": "gear", "x": .35, "y": .55, "size": .12, "motion": "orbit"},
                {"type": "gear", "x": .62, "y": .55, "size": .12, "motion": "orbit", "spin": -1}
            ],
            "callouts": [{"text": "Two gears rotate in opposite directions", "start": 1, "end": 4}]
        }, {
            "id": 2, "duration_sec": 4, "title": "Transfer",
            "caption": "The teeth keep the motion connected",
            "visuals": [{"type": "shape", "shape": "hexagon", "x": .5, "y": .5, "size": .1, "motion": "pulse"}]
        }]
    }


class DirectorContractTests(unittest.TestCase):
    def test_valid_job(self):
        self.assertEqual(validate_director_job(sample())["job_id"], "reel_app")

    def test_rejects_unknown_visual(self):
        job = sample()
        job["scenes"][0]["visuals"][0]["type"] = "execute_python"
        with self.assertRaisesRegex(ValueError, "unsupported visual"):
            validate_director_job(job)

    def test_rejects_bad_timing(self):
        job = sample()
        job["scenes"][0]["callouts"][0]["end"] = 0
        with self.assertRaisesRegex(ValueError, "invalid timing"):
            validate_director_job(job)

    def test_rejects_duplicate_scene_ids(self):
        job = sample()
        job["scenes"][1]["id"] = 1
        with self.assertRaisesRegex(ValueError, "duplicate id"):
            validate_director_job(job)

    def test_rejects_non_finite_chart_data(self):
        job = sample()
        job["scenes"][0]["visuals"] = [{"type": "bar_chart", "values": [1, float("inf")]}]
        with self.assertRaises(ValueError):
            validate_director_job(job)


if __name__ == "__main__":
    unittest.main()
