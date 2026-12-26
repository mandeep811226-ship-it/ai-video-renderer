import json
import subprocess
import textwrap
from pathlib import Path

JOB_PATH = Path("jobs/current_job.json")
IMG_DIR = Path("work/images")
CLIP_DIR = Path("work/clips")
OUT_DIR = Path("output")
CLIP_DIR.mkdir(parents=True, exist_ok=True)
OUT_DIR.mkdir(parents=True, exist_ok=True)

FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def escape_drawtext(text: str) -> str:
    return (
        text.replace("\\", "\\\\")
        .replace(":", "\\:")
        .replace("'", "\\'")
        .replace("%", "\\%")
    )


def run(cmd: list[str]) -> None:
    print("RUN:", " ".join(cmd))
    subprocess.run(cmd, check=True)


def main() -> None:
    job = json.loads(JOB_PATH.read_text(encoding="utf-8"))
    quality = job.get("quality", "preview_720p")
    theme = job.get("theme", {})
    font_color = theme.get("font_color", "white")
    box_color = theme.get("box_color", "black@0.65")

    if quality == "final_1080p":
        width, height, font_size = 1080, 1920, 56
    else:
        width, height, font_size = 720, 1280, 40

    fps = 30
    clip_paths: list[Path] = []

    for scene in job.get("scenes", []):
        sid = scene["id"]
        duration = max(1, int(scene.get("duration_sec", 4)))
        frames = duration * fps
        motion = scene.get("motion", "zoom_in")
        caption = (scene.get("caption") or "").strip()

        img_path = IMG_DIR / f"scene_{sid:02d}.jpg"
        clip_path = CLIP_DIR / f"clip_{sid:02d}.mp4"
        clip_paths.append(clip_path)

        # Zoompan expression
        if motion == "zoom_out":
            z_expr = "if(eq(on,1),1.15,max(1.0,zoom-0.0015))"
        else:
            z_expr = "min(zoom+0.0015,1.15)"

        vf_parts = [
            f"scale={width}:{height}:force_original_aspect_ratio=increase",
            f"crop={width}:{height}",
            f"zoompan=z='{z_expr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s={width}x{height}:fps={fps}",
        ]

        if caption:
            wrapped = "\n".join(textwrap.wrap(caption, width=22))
            text_file = CLIP_DIR / f"caption_{sid:02d}.txt"
            text_file.write_text(wrapped, encoding="utf-8")
            vf_parts.append(
                f"drawtext=fontfile={FONT_PATH}"
                f":textfile={text_file.as_posix()}"
                f":fontcolor={font_color}"
                f":fontsize={font_size}"
                f":line_spacing=10"
                f":box=1:boxcolor={box_color}:boxborderw=22"
                f":x=(w-text_w)/2:y=h*0.72-(text_h/2)"
            )

        vf = ",".join(vf_parts)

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
  
