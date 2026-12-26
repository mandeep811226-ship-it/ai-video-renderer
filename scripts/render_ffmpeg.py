import asyncio
import json
import re
import subprocess
from pathlib import Path
import edge_tts

JOB_PATH = Path("jobs/current_job.json")
IMG_DIR = Path("work/images")
AUDIO_DIR = Path("work/audio")
CLIP_DIR = Path("work/clips")
OUT_DIR = Path("output")
AUDIO_DIR.mkdir(parents=True, exist_ok=True)
CLIP_DIR.mkdir(parents=True, exist_ok=True)
OUT_DIR.mkdir(parents=True, exist_ok=True)


def run(cmd: list[str]) -> None:
    print("RUN:", " ".join(cmd))
    subprocess.run(cmd, check=True)


def probe_duration(path: Path) -> float:
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(path)
    ], text=True).strip()
    return max(0.5, float(out))


async def synth_tts(text: str, voice: str, out_mp3: Path) -> bool:
    try:
        comm = edge_tts.Communicate(text=text, voice=voice)
        await comm.save(str(out_mp3))
        return out_mp3.exists() and out_mp3.stat().st_size > 1024
    except Exception as e:
        print(f"TTS fallback ({voice}): {e}")
        return False


def choose_voice(text: str, explicit_voice: str | None) -> str:
    if explicit_voice:
        return explicit_voice
    if re.search(r"[\u0900-\u097F]", text):
        return "hi-IN-MadhurNeural"
    return "en-US-AndrewNeural"


def build_motion_vf(motion: str, width: int, height: int, duration: float, fps: int) -> str:
    total_frames = max(1, int(round(duration * fps)))
    # Input image is already ~1.15x oversized; fit into output with smooth motion
    base = f"scale={int(width*1.15)}:{int(height*1.15)}:force_original_aspect_ratio=increase,crop={int(width*1.15)}:{int(height*1.15)},fps={fps}"
    if motion == "pan_right":
        max_dx = int(width * 0.14)
        vf = f"{base},crop={width}:{height}:x='min({max_dx},t/{max(duration,0.1)}*{max_dx})':y='({int(height*1.15)}-{height})/2'"
    elif motion == "zoom_out":
        vf = f"scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height},zoompan=z='max(1.0,1.14-0.14*on/{total_frames})':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={total_frames}:s={width}x{height}:fps={fps}"
    else:
        vf = f"scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height},zoompan=z='min(1.14,1.0+0.14*on/{total_frames})':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={total_frames}:s={width}x{height}:fps={fps}"

    if motion == "fade_in":
        vf += ",fade=t=in:st=0:d=0.45"
    return f"{vf},format=yuv420p"


def main() -> None:
    job = json.loads(JOB_PATH.read_text(encoding="utf-8"))
    width, height = (1080, 1920) if job.get("quality") == "final_1080p" else (720, 1280)
    fps = 30
    explicit_voice = job.get("voice")

    clip_paths: list[Path] = []
    audio_paths: list[Path] = []

    for scene in job.get("scenes", []):
        sid = int(scene["id"])
        fallback_dur = max(2.5, float(scene.get("duration_sec", 3.5)))
        spoken_text = (scene.get("narration") or scene.get("caption") or "").strip()
        motion = (scene.get("motion") or "zoom_in").strip()

        img_path = IMG_DIR / f"scene_{sid:02d}.jpg"
        tts_mp3 = AUDIO_DIR / f"vo_{sid:02d}.mp3"
        has_voice = False
        duration = fallback_dur

        if spoken_text:
            voice = choose_voice(spoken_text, explicit_voice)
            has_voice = asyncio.run(synth_tts(spoken_text, voice, tts_mp3))
            if has_voice:
                duration = max(fallback_dur, probe_duration(tts_mp3) + 0.35)

        clip_path = CLIP_DIR / f"clip_{sid:02d}.mp4"
        vf = build_motion_vf(motion, width, height, duration, fps)
        run([
            "ffmpeg", "-y",
            "-loop", "1", "-i", str(img_path),
            "-vf", vf,
            "-t", f"{duration:.2f}",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast",
            "-movflags", "+faststart",
            str(clip_path),
        ])
        clip_paths.append(clip_path)

        # Normalize per-scene audio (TTS or silent pad) so concat stays in sync
        norm_aac = AUDIO_DIR / f"scene_{sid:02d}.m4a"
        if has_voice:
            run([
                "ffmpeg", "-y",
                "-i", str(tts_mp3),
                "-af", f"apad=whole_dur={duration:.2f},aresample=44100",
                "-c:a", "aac", "-b:a", "128k",
                str(norm_aac),
            ])
        else:
            run([
                "ffmpeg", "-y",
                "-f", "lavfi", "-i", "anullsrc=channel_layout=mono:sample_rate=44100",
                "-t", f"{duration:.2f}",
                "-c:a", "aac", "-b:a", "128k",
                str(norm_aac),
            ])
        audio_paths.append(norm_aac)

    v_concat = CLIP_DIR / "video_concat.txt"
    v_concat.write_text("\n".join(f"file '{p.resolve().as_posix()}'" for p in clip_paths), encoding="utf-8")

    a_concat = AUDIO_DIR / "audio_concat.txt"
    a_concat.write_text("\n".join(f"file '{p.resolve().as_posix()}'" for p in audio_paths), encoding="utf-8")

    merged_video = CLIP_DIR / "merged_video.mp4"
    merged_audio = AUDIO_DIR / "merged_audio.m4a"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(v_concat), "-c", "copy", str(merged_video)])
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(a_concat), "-c", "copy", str(merged_audio)])

    out_mp4 = OUT_DIR / "output.mp4"
    run([
        "ffmpeg", "-y",
        "-i", str(merged_video),
        "-i", str(merged_audio),
        "-c:v", "copy",
        "-c:a", "aac", "-b:a", "128k",
        "-movflags", "+faststart",
        str(out_mp4),
    ])
    print(f"Done! Rendered {out_mp4}")


if __name__ == "__main__":
    main()
