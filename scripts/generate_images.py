import json
import os
import time
import urllib.parse
import urllib.request
from pathlib import Path
from PIL import Image, ImageDraw

JOB_PATH = Path("jobs/current_job.json")
IMG_DIR = Path("work/images")
IMG_DIR.mkdir(parents=True, exist_ok=True)


def make_fallback_image(out_path: Path, width: int, height: int, seed: int) -> None:
    """Creates a clean dark vertical gradient if the free image API times out."""
    img = Image.new("RGB", (width, height))
    draw = ImageDraw.Draw(img)
    base_colors = [
        ((18, 24, 48), (58, 36, 92)),
        ((16, 42, 48), (34, 88, 76)),
        ((48, 24, 28), (92, 48, 38)),
    ]
    c1, c2 = base_colors[seed % len(base_colors)]
    for y in range(height):
        t = y / max(height - 1, 1)
        r = int(c1[0] + (c2[0] - c1[0]) * t)
        g = int(c1[1] + (c2[1] - c1[1]) * t)
        b = int(c1[2] + (c2[2] - c1[2]) * t)
        draw.line([(0, y), (width, y)], fill=(r, g, b))
    img.save(out_path, quality=92)


def download_url(url: str, out_path: Path, timeout: int = 60) -> bool:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "ai-video-renderer/1.0"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = resp.read()
        if len(data) < 2048:
            return False
        out_path.write_bytes(data)
        return True


def main() -> None:
    job = json.loads(JOB_PATH.read_text(encoding="utf-8"))
    scenes = job.get("scenes", [])
    used_pollinations = False

    for idx, scene in enumerate(scenes):
        sid = scene["id"]
        out_path = IMG_DIR / f"scene_{sid:02d}.jpg"
        custom_url = (scene.get("image_url") or "").strip()
        prompt = (scene.get("image_prompt") or "").strip()

        if custom_url:
            print(f"[Scene {sid}] Downloading custom image_url...")
            try:
                if download_url(custom_url, out_path):
                    continue
            except Exception as e:
                print(f"[Scene {sid}] Custom URL failed: {e}")

        if prompt:
            # Pollinations Free API Classic allows ~1 image / 45s per IP
            if used_pollinations:
                print(f"[Scene {sid}] Waiting 46s for free image rate limit...")
                time.sleep(46)
            encoded = urllib.parse.quote(prompt)
            url = f"https://image.pollinations.ai/prompt/{encoded}?width=432&height=768"
            print(f"[Scene {sid}] Fetching image from Pollinations Classic...")
            try:
                if download_url(url, out_path, timeout=90):
                    used_pollinations = True
                    continue
            except Exception as e:
                print(f"[Scene {sid}] Pollinations fetch failed: {e}")

        print(f"[Scene {sid}] Using fallback gradient background.")
        make_fallback_image(out_path, 720, 1280, idx)


if __name__ == "__main__":
    main()
    
