import json
import time
import urllib.parse
import urllib.request
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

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


def burn_caption(img_path: Path, caption: str) -> None:
    if not caption.strip():
        return
    img = Image.open(img_path).convert("RGB").resize((720, 1280), Image.Resampling.LANCZOS)
    draw = ImageDraw.Draw(img, "RGBA")

    font = None
    for candidate in [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
    ]:
        if Path(candidate).exists():
            font = ImageFont.truetype(candidate, 40)
            break
    if font is None:
        font = ImageFont.load_default()

    lines = []
    words = caption.split()
    cur = ""
    for w in words:
        test = f"{cur} {w}".strip()
        box = draw.textbbox((0, 0), test, font=font)
        if box[2] - box[0] <= 620:
            cur = test
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)

    text_block = "\n".join(lines)
    bbox = draw.multiline_textbbox((0, 0), text_block, font=font, spacing=10, align="center")
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    x = (720 - tw) // 2
    y = int(1280 * 0.72) - th // 2

    pad_x, pad_y = 24, 16
    draw.rounded_rectangle(
        [x - pad_x, y - pad_y, x + tw + pad_x, y + th + pad_y],
        radius=16,
        fill=(0, 0, 0, 175),
    )
    draw.multiline_text((x, y), text_block, font=font, fill=(255, 255, 255, 255), spacing=10, align="center")
    img.save(img_path, quality=92)


def main() -> None:
    job = json.loads(JOB_PATH.read_text(encoding="utf-8"))
    scenes = job.get("scenes", [])
    used_pollinations = False

    for idx, scene in enumerate(scenes):
        sid = scene["id"]
        out_path = IMG_DIR / f"scene_{sid:02d}.jpg"
        custom_url = (scene.get("image_url") or "").strip()
        prompt = (scene.get("image_prompt") or "").strip()
        caption = (scene.get("caption") or "").strip()

        fetched = False
        if custom_url:
            print(f"[Scene {sid}] Downloading custom image_url...")
            try:
                fetched = download_url(custom_url, out_path)
            except Exception as e:
                print(f"[Scene {sid}] Custom URL failed: {e}")

        if not fetched and prompt:
            if used_pollinations:
                print(f"[Scene {sid}] Waiting 46s for free image rate limit...")
                time.sleep(46)
            encoded = urllib.parse.quote(prompt)
            url = f"https://image.pollinations.ai/prompt/{encoded}?width=432&height=768"
            print(f"[Scene {sid}] Fetching image from Pollinations Classic...")
            try:
                if download_url(url, out_path, timeout=90):
                    used_pollinations = True
                    fetched = True
            except Exception as e:
                print(f"[Scene {sid}] Pollinations fetch failed: {e}")

        if not fetched:
            print(f"[Scene {sid}] Using fallback gradient background.")
            make_fallback_image(out_path, 720, 1280, idx)

        burn_caption(out_path, caption)


if __name__ == "__main__":
    main()
