import json
import subprocess
from pathlib import Path

JOB_PATH = Path("jobs/current_job.json")
IMG_DIR = Path("work/images")
CLIP_DIR = Path("work/clips")
OUT_DIR = Path("output")
CLIP_DIR.mkdir(parents=True, exist_ok=True)
OUT_DIR.mkdir(parents=True, exist_ok=True)


def run(cmd: list[str]) -> None:
    print("RUN:", " ".join(cmd))
    subprocess.run(cmd, check=True)


def main() -> None:
    job = json.loads(JOB_PATH.read_text(encoding="utf-8"))
    quality = job.get("quality", "preview_720p")

    if quality == "final_1080p":
        width, height = 1080, 1920
    else:
        width, height = 720, 1280

    fps = 30
    clip_paths: list[Path] = []

    for scene in job.get("scenes", []):
        sid = scene["id"]
        duration = max(1, int(scene.get("duration_sec", 4)))
        frames = duration * fps
        motion = scene.get("motion", "zoom_in")

        img_path = IMG_DIR / f"scene_{sid:02d}.jpg"
        clip_path = CLIP_DIR / f"clip_{sid:02d}.mp4"
        clip_paths.append(clip_path)

        if motion == "zoom_out":
            z_expr = "if(eq(on,1),1.15,max(1.0,zoom-0.0015))"
        else:
            z_expr = "min(zoom+0.0015,1.15)"

        vf = (
            f"scale={width}:{height}:force_original_aspect_ratio=increase,"
            f"crop={width}:{height},"
            f"zoompan=z='{z_expr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
            f"d={frames}:s={width}x{height}:fps={fps}"
        )

        run([
            "ffmpeg", "-y",
            "-loop", "1",
            "-i", str(img_path),
            "-vf", vf,
            "-t", str(duration),
            "-c:v", "libx264",
            "-pix_fmt", "yuv420p",
            "-preset", "veryfast",
            "-movflags", "+faststart",
            str(clip_path),
        ])

    concat_file = CLIP_DIR / "concat.txt"
    concat_file.write_text(
        "\n".join(f"file '{p.resolve().as_posix()}'" for p in clip_paths),
        encoding="utf-8",
    )

    output_mp4 = OUT_DIR / "output.mp4"
    run([
        "ffmpeg", "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", str(concat_file),
        "-c", "copy",
        str(output_mp4),
    ])
    print(f"Done! Rendered {output_mp4}")


if __name__ == "__main__":
    main()
