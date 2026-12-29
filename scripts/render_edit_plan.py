"""Render the first supported edit-plan-v1 subset using FFmpeg.

Supported: sequential source-video clips, hard cuts, speed 1.0, source audio
preservation (or generated silence), and deterministic output profile. Features
not implemented by this adapter are rejected rather than silently ignored.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

from scripts.edit_plan_contract import load_edit_plan, validate_edit_plan

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "output" / "output.mp4"
MANIFEST = ROOT / "output" / "manifest.json"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def resolve_media(uri: str, root: Path = ROOT) -> Path:
    candidate = Path(uri)
    if candidate.is_absolute():
        raise ValueError("source media URI must be a repository-relative path")
    resolved = (root / candidate).resolve()
    media_root = (root / "media").resolve()
    if resolved != media_root and media_root not in resolved.parents:
        raise ValueError("source media URI must resolve inside the media/ directory")
    if not resolved.is_file():
        raise FileNotFoundError(f"source media file not found: {uri}")
    return resolved


def probe_media(path: Path) -> dict:
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries",
         "format=duration:stream=codec_type,width,height",
         "-of", "json", str(path)],
        check=True, capture_output=True, text=True,
    )
    return json.loads(result.stdout)


def compile_supported_subset(plan: dict, root: Path = ROOT) -> tuple[list[dict], dict]:
    validate_edit_plan(plan)
    if plan["captions"]:
        raise ValueError("edit-plan renderer v1 does not yet support captions")
    if plan["audio"]["music"] or plan["audio"]["voiceover"]:
        raise ValueError("edit-plan renderer v1 does not yet support separate music/voiceover tracks")
    if plan["audio"]["master_gain"] != 1:
        raise ValueError("edit-plan renderer v1 requires audio.master_gain=1")
    if plan["audio"].get("duck_music_under_voice", True) is not True:
        raise ValueError("edit-plan renderer v1 does not support disabling audio ducking")
    if any(t["kind"] != "video" for t in plan["tracks"]):
        raise ValueError("edit-plan renderer v1 supports video tracks only")
    clips = []
    for track in plan["tracks"]:
        for clip in track["clips"]:
            if clip["kind"] != "source_media":
                raise ValueError(f"clip {clip['clip_id']} kind {clip['kind']} is not supported by source renderer")
            if clip.get("speed", 1) != 1:
                raise ValueError(f"clip {clip['clip_id']} requires unsupported playback speed")
            if clip.get("muted", False) or clip.get("volume", 1) != 1:
                raise ValueError(f"clip {clip['clip_id']} requires unsupported audio gain/mute")
            if clip.get("fit", "cover") != "cover":
                raise ValueError(f"clip {clip['clip_id']} requires unsupported fit mode")
            media = next(x for x in plan["source_media"] if x["media_id"] == clip["media_id"])
            source_path = resolve_media(media["uri"], root)
            actual_hash = sha256_file(source_path)
            if actual_hash.lower() != media["sha256"].lower():
                raise ValueError(f"SHA-256 mismatch for media_id {media['media_id']}")
            metadata = probe_media(source_path)
            duration = float(metadata.get("format", {}).get("duration", 0))
            if duration <= 0 or clip["source_out_sec"] > duration + .001:
                raise ValueError(f"clip {clip['clip_id']} exceeds probed source duration")
            video = next((s for s in metadata.get("streams", []) if s.get("codec_type") == "video"), None)
            if video is None:
                raise ValueError(f"media_id {media['media_id']} has no video stream")
            selected_duration = clip["source_out_sec"] - clip["source_in_sec"]
            if abs(clip["duration_sec"] - selected_duration) > .001:
                raise ValueError(f"clip {clip['clip_id']} duration_sec must equal its selected source range when playback speed is 1.0")
            clips.append({
                "clip_id": clip["clip_id"], "path": source_path,
                "source_in_sec": clip["source_in_sec"],
                "source_out_sec": clip["source_out_sec"],
                "duration_sec": clip["source_out_sec"] - clip["source_in_sec"],
                "has_audio": any(s.get("codec_type") == "audio" for s in metadata.get("streams", [])),
                "timeline_start_sec": clip["timeline_start_sec"],
            })
    if not clips:
        raise ValueError("edit plan has no source-video clips")
    clips.sort(key=lambda item: (item["timeline_start_sec"], item["clip_id"]))
    cursor = 0.0
    for clip in clips:
        if abs(clip["timeline_start_sec"] - cursor) > .001:
            raise ValueError("v1 source renderer requires gap-free sequential clips starting at timeline zero")
        cursor += clip["duration_sec"]
    for transition in plan["transitions"]:
        if transition["type"] != "cut" or transition["duration_sec"] != 0:
            raise ValueError("v1 source renderer supports hard cuts only")
    return clips, plan["profile"]


def render_edit_plan(plan: dict, root: Path = ROOT, output: Path = OUTPUT) -> dict:
    clips, profile = compile_supported_subset(plan, root)
    output.parent.mkdir(parents=True, exist_ok=True)
    width, height, fps = profile["width"], profile["height"], profile["fps"]
    command = ["ffmpeg", "-y"]
    for clip in clips:
        command += ["-i", str(clip["path"])]
    filters = []
    concat_inputs = []
    for index, clip in enumerate(clips):
        start, end = clip["source_in_sec"], clip["source_out_sec"]
        filters.append(
            f"[{index}:v:0]trim=start={start:.6f}:end={end:.6f},"
            f"setpts=PTS-STARTPTS,scale={width}:{height}:force_original_aspect_ratio=increase,"
            f"crop={width}:{height},fps={fps},setsar=1,format=yuv420p[v{index}]"
        )
        if clip["has_audio"]:
            filters.append(
                f"[{index}:a:0]atrim=start={start:.6f}:end={end:.6f},"
                f"asetpts=PTS-STARTPTS,aresample=44100,apad,atrim=duration={clip['duration_sec']:.6f}[a{index}]"
            )
        else:
            filters.append(
                f"anullsrc=channel_layout=stereo:sample_rate=44100,"
                f"atrim=duration={clip['duration_sec']:.6f}[a{index}]"
            )
        concat_inputs.append(f"[v{index}][a{index}]")
    filters.append("".join(concat_inputs) + f"concat=n={len(clips)}:v=1:a=1[outv][outa]")
    command += [
        "-filter_complex", ";".join(filters),
        "-map", "[outv]", "-map", "[outa]",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
        "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart",
        str(output),
    ]
    subprocess.run(command, cwd=root, check=True)
    manifest = {
        "schema_version": "edit-plan-v1",
        "project_id": plan["project_id"],
        "request_id": __import__("os").environ.get("MOTION_REQUEST_ID"),
        "payload_sha256": __import__("os").environ.get("MOTION_PAYLOAD_SHA256"),
        "workflow_run_id": __import__("os").environ.get("MOTION_WORKFLOW_RUN_ID"),
        "renderer_commit": __import__("os").environ.get("MOTION_RENDERER_SHA"),
        "render_mode": "source_media_edit",
        "clip_count": len(clips),
        "duration_sec": round(sum(x["duration_sec"] for x in clips), 3),
        "resolution": f"{width}x{height}",
        "fps": fps,
        "has_audio": True,
        "warnings": [],
        "unsupported_features": [],
    }
    MANIFEST_PATH = output.parent / "manifest.json"
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest


def main() -> None:
    import os
    plan_path = Path(os.environ.get("MOTION_EDIT_PLAN_PATH", "jobs/current_job.json"))
    plan = load_edit_plan(plan_path)
    manifest = render_edit_plan(plan)
    print("Source edit render complete: " + json.dumps(manifest))


if __name__ == "__main__":
    main()
