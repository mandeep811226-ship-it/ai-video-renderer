import asyncio
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

# Support both `python scripts/render_ffmpeg.py` and `python -m scripts.render_ffmpeg`.
REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import edge_tts

from scripts.motion_engine import render_animated_clip

JOB_PATH = Path("jobs/current_job.json")
IMG_DIR = Path("work/images")
AUDIO_DIR = Path("work/audio")
CLIP_DIR = Path("work/clips")
OUT_DIR = Path("output")
STATE_PATH = Path("work/manifest_state.json")
for folder in (AUDIO_DIR, CLIP_DIR, OUT_DIR):
    folder.mkdir(parents=True, exist_ok=True)


def run(cmd: list[str], capture: bool = False) -> subprocess.CompletedProcess[str]:
    print("RUN:", " ".join(cmd))
    return subprocess.run(cmd, check=True, text=True, capture_output=capture)


def probe(path: Path) -> dict:
    result = run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height", "-of", "json", str(path)], capture=True)
    return json.loads(result.stdout)


def probe_duration(path: Path) -> float:
    value = float(probe(path).get("format", {}).get("duration", 0))
    if value <= 0:
        raise ValueError(f"Invalid media duration: {path}")
    return value


def voice_candidates(text: str, preferred_voice: str) -> list[str]:
    """Return the requested voice first, then same-language Edge TTS fallbacks."""
    if re.search(r"[\\u0900-\\u097F]", text):
        fallbacks = ["hi-IN-SwaraNeural", "hi-IN-MadhurNeural"]
    else:
        fallbacks = ["en-US-GuyNeural", "en-US-JennyNeural"]
    return list(dict.fromkeys([preferred_voice, *fallbacks]))


async def synth_tts(
    text: str,
    voice: str,
    out_mp3: Path,
    attempts_per_voice: int = 2,
) -> bool:
    """Synthesize narration with bounded retries and same-language voice failover."""
    candidates = voice_candidates(text, voice)
    total_attempts = len(candidates) * attempts_per_voice
    attempt_number = 0
    for candidate in candidates:
        for voice_attempt in range(1, attempts_per_voice + 1):
            attempt_number += 1
            try:
                out_mp3.unlink(missing_ok=True)
                await edge_tts.Communicate(text=text, voice=candidate).save(str(out_mp3))
                if out_mp3.exists() and out_mp3.stat().st_size > 1024:
                    print(
                        f"TTS succeeded with voice={candidate} "
                        f"(attempt {attempt_number}/{total_attempts})"
                    )
                    return True
                raise RuntimeError("TTS returned an empty or invalid audio file")
            except Exception as exc:
                out_mp3.unlink(missing_ok=True)
                print(
                    f"TTS attempt {attempt_number}/{total_attempts} failed "
                    f"(voice={candidate}, voice_attempt={voice_attempt}/"
                    f"{attempts_per_voice}): {exc}"
                )
                if voice_attempt < attempts_per_voice:
                    await asyncio.sleep(2 ** voice_attempt)
        print(f"TTS primary/fallback voice exhausted: {candidate}")
    print(f"TTS failed for all {len(candidates)} candidate voices")
    return False


def scene_narration(scene: dict) -> str:
    """Prefer explicit narration, then the AI Director caption, then title."""
    return sanitize_narration(scene.get("narration") or scene.get("caption") or scene.get("title") or "")


def sanitize_narration(value: object) -> str:
    text = str(value or "")
    text = re.sub(r"<[^>]*>", " ", text)
    text = re.sub(r"[*_~#]+", "", text).replace(chr(96), "")
    text = re.sub(r"[\U0001F000-\U0001FAFF\U00002600-\U000027BF]", "", text)
    return re.sub(r"\s+", " ", text).strip()


def choose_voice(text: str, explicit_voice: str | None) -> str:
    if explicit_voice:
        return explicit_voice
    if re.search(r"[\u0900-\u097F]", text):
        return "hi-IN-MadhurNeural"
    return "en-US-AndrewNeural"


def build_motion_vf(width: int, height: int, duration: float, fps: int, index: int) -> str:
    total_frames = max(1, int(round(duration * fps)))
    zoom = "min(1.075,1+0.075*on/{})".format(total_frames)
    base = f"scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height}"
    x_expr = "iw/2-(iw/zoom/2)+sin(on/45)*8" if index % 2 else "iw/2-(iw/zoom/2)"
    return f"{base},zoompan=z='{zoom}':x='{x_expr}':y='ih/2-(ih/zoom/2)':d={total_frames}:s={width}x{height}:fps={fps},fade=t=in:st=0:d=0.35,format=yuv420p"


def measure_loudness(path: Path) -> float:
    result = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", str(path), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
        text=True, capture_output=True, check=True
    )
    matches = re.findall(r'"input_i"\s*:\s*"(-?\d+(?:\.\d+)?)"', result.stderr)
    if not matches:
        raise ValueError("Could not measure integrated audio loudness")
    return float(matches[-1])


def verify_final_video(path: Path) -> tuple[dict, float]:
    if not path.exists() or path.stat().st_size <= 1024:
        raise ValueError("Final MP4 is empty or missing")
    metadata = probe(path)
    duration = float(metadata.get("format", {}).get("duration", 0))
    streams = metadata.get("streams", [])
    video_stream = next((s for s in streams if s.get("codec_type") == "video"), None)
    audio_stream = next((s for s in streams if s.get("codec_type") == "audio"), None)
    if duration <= 0 or video_stream is None:
        raise ValueError("Final MP4 has no valid video stream or duration")
    if audio_stream is None:
        raise ValueError("Final MP4 is missing its audio stream")
    volume = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", str(path), "-af", "volumedetect", "-vn", "-sn", "-dn", "-f", "null", "-"],
        text=True, capture_output=True, check=True
    )
    mean_values = re.findall(r"mean_volume:\s*(-?\d+(?:\.\d+)?)\s*dB", volume.stderr)
    if not mean_values:
        raise ValueError("Could not verify final audio level; treating audio as silent/invalid")
    mean_volume = float(mean_values[-1])
    if mean_volume <= -60:
        raise ValueError(f"Final audio is silent (mean volume {mean_volume:.1f} dB)")
    if mean_volume > -5:
        raise ValueError(f"Final audio is unexpectedly loud (mean volume {mean_volume:.1f} dB)")
    return metadata, duration


def main() -> None:
    pipeline_started = time.perf_counter()
    stage_timings: list[dict] = []
    job = json.loads(JOB_PATH.read_text(encoding="utf-8"))
    width, height = (1080, 1920) if job.get("quality") == "final_1080p" else (720, 1280)
    fps = 30
    explicit_voice = job.get("voice")
    scenes = job.get("scenes", [])
    if not scenes:
        raise ValueError("Job contains no scenes")
    if not isinstance(scenes, list) or len(scenes) > 60:
        raise ValueError("Job scenes must be a list containing at most 60 scenes")

    state = json.loads(STATE_PATH.read_text(encoding="utf-8")) if STATE_PATH.exists() else {}
    warnings = list(state.get("warnings", []))
    fallback_scenes = list(state.get("fallback_scenes", []))
    clip_paths: list[Path] = []
    audio_paths: list[Path] = []
    voice_successes = 0
    silent_narration_scenes: list[int] = []
    seen_scene_ids = set()
    if not isinstance(scenes, list) or not scenes:
        raise ValueError("Job must contain a non-empty scenes list")

    for index, scene in enumerate(scenes):
        if not isinstance(scene, dict):
            raise ValueError(f"Scene {index + 1} must be an object")
        sid = scene.get("id", index + 1)
        if isinstance(sid, bool) or not isinstance(sid, int) or sid < 1 or sid in seen_scene_ids:
            raise ValueError(f"Invalid or duplicate scene id: {sid}")
        seen_scene_ids.add(sid)
        raw_duration = scene.get("duration_sec", 4)
        if isinstance(raw_duration, bool) or not isinstance(raw_duration, (int, float)) or not 2.5 <= raw_duration <= 60:
            raise ValueError(f"Scene {sid} duration must be between 2.5 and 60 seconds")
        duration = float(raw_duration)
        if scene.get("schema_version") is None:
            template = str(scene.get("template") or "hook_card").strip().lower()
            if template not in {"hook_card", "bullet_list", "diagram_card", "comparison"}:
                raise ValueError(f"Scene {sid} has unsupported template: {template}")
        else:
            from scripts.universal_scene import validate_universal_scene
            validate_universal_scene(scene)
        scene_started = time.perf_counter()
        spoken_text = scene_narration(scene)
        tts_started = time.perf_counter()
        voice_path = AUDIO_DIR / f"vo_{sid:02d}.mp3"
        has_voice = False
        if spoken_text:
            has_voice = asyncio.run(synth_tts(spoken_text, choose_voice(spoken_text, explicit_voice), voice_path))
            if has_voice:
                voice_successes += 1
                duration = max(duration, probe_duration(voice_path) + 0.35)
            else:
                silent_narration_scenes.append(sid)
                raise RuntimeError(
                    f"Scene {sid}: narration synthesis failed after {3} attempts; "
                    "refusing to publish a video with missing narration"
                )

        stage_timings.append({"stage": "tts", "scene_id": sid, "duration_sec": round(time.perf_counter() - tts_started, 3), "narration_present": bool(spoken_text)})
        image_path = IMG_DIR / f"scene_{sid:02d}.jpg"
        if not image_path.exists():
            raise FileNotFoundError(f"Scene image/card missing: {image_path}")
        clip_path = CLIP_DIR / f"clip_{sid:02d}.mp4"
        if scene.get("visuals"):
            render_animated_clip(scene, clip_path, width, height, duration, fps=fps, scene_id=sid)
        else:
            fade_out_start = max(0.0, duration - 0.28)
            legacy_vf = build_motion_vf(width, height, duration, fps, index)
            legacy_vf += f",fade=t=out:st={fade_out_start:.3f}:d=0.28"
            run([
                "ffmpeg", "-y", "-loop", "1", "-i", str(image_path),
                "-vf", legacy_vf,
                "-t", f"{duration:.2f}", "-r", str(fps),
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast",
                "-movflags", "+faststart", str(clip_path)
            ])
        stage_timings.append({"stage": "scene_video_render", "scene_id": sid, "duration_sec": round(time.perf_counter() - scene_started, 3)})
        clip_paths.append(clip_path)

        audio_started = time.perf_counter()
        scene_audio = AUDIO_DIR / f"scene_{sid:02d}.m4a"
        if has_voice:
            run([
                "ffmpeg", "-y", "-i", str(voice_path),
                "-af", f"apad=whole_dur={duration:.2f},aresample=44100",
                "-t", f"{duration:.2f}", "-c:a", "aac", "-b:a", "128k", str(scene_audio)
            ])
        else:
            run([
                "ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=channel_layout=mono:sample_rate=44100",
                "-t", f"{duration:.2f}", "-c:a", "aac", "-b:a", "128k", str(scene_audio)
            ])
        audio_paths.append(scene_audio)
        stage_timings.append({"stage": "scene_audio_prepare", "scene_id": sid, "duration_sec": round(time.perf_counter() - audio_started, 3)})

    concat_started = time.perf_counter()
    video_list = CLIP_DIR / "video_concat.txt"
    audio_list = AUDIO_DIR / "audio_concat.txt"
    video_list.write_text("\n".join(f"file '{p.resolve().as_posix()}'" for p in clip_paths), encoding="utf-8")
    audio_list.write_text("\n".join(f"file '{p.resolve().as_posix()}'" for p in audio_paths), encoding="utf-8")
    merged_video = CLIP_DIR / "merged_video.mp4"
    merged_audio = AUDIO_DIR / "merged_audio.m4a"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(video_list), "-c", "copy", str(merged_video)])
    # Decode and re-encode the concatenated AAC segments to remove per-file
    # encoder-delay timestamp discontinuities before the final mux.
    run([
        "ffmpeg", "-y", "-fflags", "+genpts", "-f", "concat", "-safe", "0",
        "-i", str(audio_list),
        "-af", "aresample=async=1:first_pts=0,asetpts=N/SR/TB",
        "-c:a", "pcm_s16le", str(AUDIO_DIR / "merged_audio.wav")
    ])
    merged_audio = AUDIO_DIR / "merged_audio.wav"
    stage_timings.append({"stage": "concat_audio_video", "duration_sec": round(time.perf_counter() - concat_started, 3)})

    mux_started = time.perf_counter()
    output = OUT_DIR / "output.mp4"
    run([
        "ffmpeg", "-y", "-i", str(merged_video), "-i", str(merged_audio),
        "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
        "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(output)
    ])

    stage_timings.append({"stage": "final_mux", "duration_sec": round(time.perf_counter() - mux_started, 3)})
    verify_started = time.perf_counter()
    metadata, final_duration = verify_final_video(output)
    loudness = measure_loudness(output)
    stage_timings.append({"stage": "verification_and_loudness", "duration_sec": round(time.perf_counter() - verify_started, 3)})
    video = next(s for s in metadata["streams"] if s.get("codec_type") == "video")
    manifest = {
        "request_id": os.environ.get("MOTION_REQUEST_ID") or None,
        "payload_sha256": os.environ.get("MOTION_PAYLOAD_SHA256") or None,
        "workflow_run_id": os.environ.get("MOTION_WORKFLOW_RUN_ID") or None,
        "renderer_commit": os.environ.get("MOTION_RENDERER_SHA") or None,
        "duration_sec": round(final_duration, 2),
        "resolution": f'{video.get("width", width)}x{video.get("height", height)}',
        "has_audio": True,
        "loudness_lufs": round(loudness, 1),
        "warnings": warnings,
        "fallback_scenes": fallback_scenes,
        "missing_glyphs": state.get("missing_glyphs", []),
        "silent_narration_scenes": silent_narration_scenes,
        "voice_scenes": voice_successes,
        "total_scenes": len(scenes),
        "animated_scenes": sum(1 for scene in scenes if scene.get("visuals")),
        "animated_visuals": sum(len(scene.get("visuals", [])) for scene in scenes),
        "timed_callouts": sum(len(scene.get("callouts", [])) for scene in scenes)
    }
    (OUT_DIR / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    timing_report = {
        "schema_version": 1,
        "request_id": os.environ.get("MOTION_REQUEST_ID") or None,
        "payload_sha256": os.environ.get("MOTION_PAYLOAD_SHA256") or None,
        "workflow_run_id": os.environ.get("MOTION_WORKFLOW_RUN_ID") or None,
        "renderer_commit": os.environ.get("MOTION_RENDERER_SHA") or None,
        "stage": "render",
        "total_duration_sec": round(time.perf_counter() - pipeline_started, 3),
        "scene_count": len(scenes),
        "output_bytes": output.stat().st_size,
        "stages": stage_timings,
    }
    (OUT_DIR / "render_timings.json").write_text(json.dumps(timing_report, indent=2), encoding="utf-8")
    print(f"Render timing: {timing_report['total_duration_sec']:.3f}s")
    print(f"Done! Rendered {output}; manifest={OUT_DIR / 'manifest.json'}; voice_scenes={voice_successes}")


if __name__ == "__main__":
    main()
