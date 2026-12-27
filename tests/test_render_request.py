import hashlib
import json
import tempfile
import unittest
import uuid
from pathlib import Path

from scripts.verify_render_request import verify_request


class RenderRequestVerificationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.request_id = str(uuid.uuid4())
        self.path = f"jobs/requests/{self.request_id}.json"
        self.source = self.root / self.path
        self.source.parent.mkdir(parents=True)
        self.payload = {
            "job_id": "reel_app",
            "request_id": self.request_id,
            "quality": "preview_720p",
            "scenes": [],
        }
        self.raw = json.dumps(self.payload, separators=(",", ":")).encode()
        self.source.write_bytes(self.raw)
        self.digest = hashlib.sha256(self.raw).hexdigest()

    def tearDown(self):
        self.tmp.cleanup()

    def verify(self, **overrides):
        args = {
            "request_id": self.request_id,
            "job_path": self.path,
            "expected_sha256": self.digest,
            "quality": "preview_720p",
            "repo_root": self.root,
        }
        args.update(overrides)
        return verify_request(**args)

    def test_accepts_exact_payload_and_copies_legacy_input(self):
        result = self.verify()
        self.assertEqual(result["request_id"], self.request_id)
        self.assertEqual((self.root / "jobs/current_job.json").read_bytes(), self.raw)

    def test_rejects_tampered_payload(self):
        self.source.write_bytes(self.raw + b" ")
        with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
            self.verify()

    def test_rejects_path_for_another_request(self):
        with self.assertRaisesRegex(ValueError, "job_path"):
            self.verify(job_path="jobs/requests/other.json")

    def test_rejects_noncanonical_request_id(self):
        with self.assertRaisesRegex(ValueError, "canonical UUID"):
            self.verify(request_id="../" + self.request_id)

    def test_rejects_payload_request_id_mismatch(self):
        self.payload["request_id"] = str(uuid.uuid4())
        self.raw = json.dumps(self.payload).encode()
        self.source.write_bytes(self.raw)
        self.digest = hashlib.sha256(self.raw).hexdigest()
        with self.assertRaisesRegex(ValueError, "request_id mismatch"):
            self.verify()

    def test_rejects_quality_mismatch(self):
        with self.assertRaisesRegex(ValueError, "quality"):
            self.verify(quality="final_1080p")


if __name__ == "__main__":
    unittest.main()
