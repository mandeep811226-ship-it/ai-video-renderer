"""Verify an immutable Android render request before handing it to the legacy renderer."""
from __future__ import annotations

import hashlib
import json
import shutil
import uuid
from pathlib import Path


def verify_request(request_id: str, job_path: str, expected_sha256: str, quality: str, repo_root: Path) -> dict:
    try:
        canonical_id = str(uuid.UUID(request_id))
    except (ValueError, AttributeError, TypeError) as exc:
        raise ValueError("request_id must be a canonical UUID") from exc
    if canonical_id != request_id.lower():
        raise ValueError("request_id must use canonical UUID format")
    expected_path = f"jobs/requests/{canonical_id}.json"
    if job_path != expected_path:
        raise ValueError("job_path does not match request_id")
    if quality not in {"preview_720p", "final_1080p"}:
        raise ValueError("unsupported quality")
    if len(expected_sha256) != 64 or any(c not in "0123456789abcdefABCDEF" for c in expected_sha256):
        raise ValueError("payload_sha256 must be a 64-character hexadecimal digest")

    source = (repo_root / expected_path).resolve()
    allowed_root = (repo_root / "jobs" / "requests").resolve()
    if source.parent != allowed_root:
        raise ValueError("request payload path escaped the request directory")
    if not source.is_file():
        raise ValueError(f"immutable request payload not found: {expected_path}")
    raw = source.read_bytes()
    actual = hashlib.sha256(raw).hexdigest()
    if actual.lower() != expected_sha256.lower():
        raise ValueError("payload SHA-256 mismatch; refusing to render")
    try:
        job = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"request payload is not valid UTF-8 JSON: {exc}") from exc
    if not isinstance(job, dict):
        raise ValueError("request payload must be a JSON object")
    if job.get("request_id") != canonical_id:
        raise ValueError("payload request_id mismatch")
    if job.get("quality") != quality:
        raise ValueError("payload quality does not match dispatch input")
    shutil.copyfile(source, repo_root / "jobs" / "current_job.json")
    return {"request_id": canonical_id, "payload_sha256": actual, "job": job}


def main() -> None:
    import os

    root = Path(__file__).resolve().parent.parent
    result = verify_request(
        os.environ["REQUEST_ID"],
        os.environ["JOB_PATH"],
        os.environ["PAYLOAD_SHA256"],
        os.environ["QUALITY_INPUT"],
        root,
    )
    print(f"Verified request_id={result['request_id']} sha256={result['payload_sha256']}")


if __name__ == "__main__":
    main()
