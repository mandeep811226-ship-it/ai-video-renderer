import json
import time
import urllib.parse
import urllib.request
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

JOB_PATH = Path("jobs/current_job.json")
IMG_DIR = Path("work/images")
IMG_DIR.mkdir(parents=True, exist_ok=True)


def quality_size(job: dict) -> tuple[int, int]:
    if job.get("quality") == "final_1080p":
        return 1080, 1920
    return 720, 1280


def make_fallback_image(out_path: Path, width: int, height: int, seed: int) -> None:
    img = Image.new("RGB", (width, height))
    draw = ImageDraw.Draw(img)
    palettes = [
        ((16, 22, 46), (56, 36, 94)),
        ((14, 40, 48), (32, 92, 78)),
        ((46, 22, 28), (94, 46, 38)),
    ]
    c1, c2 = palettes[seed % len(palettes)]
    for y in range(height):
        t = y / max(height - 1, 1)
        r = int(c1[0] + (c2[0] - c1[0]) * t)
        g = int(c1[1] + (c2[1] - c1[1]) * t)
        b = int(c1[2] + (c2[2] - c1[2]) * t)
        draw.line([(0, y), (width, y)], fill=(r, g, b))
    img.save(out_path, quality=92)


def download_url(url: str, out_path: Path, timeout: int = 60) -> bool:
    req = urllib.request.Request(url, headers={"User-Agent": "ai-video-renderer/1.1"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = resp.read()
        if len(data) < 2048:
            return False
        out_path.write_bytes(data)
        return True


def crop_watermark_and_fit(img_path: Path, width: int, height: int) -> None:
    img = Image.open(img_path).convert("RGB")
    w, h = img.size
    # Trim bottom ~9% watermark strip on fetched images
    if h > 200:
        img = img.crop((0, 0, w, int(h * 0.91)))
    # Overscan slightly so motion pans have clean margins
    target_w, target_h = int(width * 1.15), int(height * 1.15)
    img = img.resize((target_w, target_h), Image.Resampling.LANCZOS)
    img.save(img_path, quality=92)


def burn_caption(img_path: Path, caption: str, width: int, height: int, is_hook: bool) -> None:
    if not caption.strip():
        return
    base = Image.open(img_path).convert("RGBA")
    w, h = base.size

    # Soft bottom scrim (no heavy opaque box)
    scrim = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(scrim)
    scrim_top = int(h * 0.56)
    for y in range(scrim_top, h):
        t = (y - scrim_top) / max(h - scrim_top - 1, 1)
        alpha = int(195 * (t ** 1.4))
        sdraw.line([(0, y), (w, y)], fill=(0, 0, 0, alpha))
    base = Image.alpha_composite(base, scrim)

    draw = ImageDraw.Draw(base)
    font_size = int(width * (0.062 if is_hook else 0.052))
    font = None
    for candidate in [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
    ]:
        if Path(candidate).exists():
            font = ImageFont.truetype(candidate, font_size)
            break
    if font is None:
        font = ImageFont.load_default()

    max_text_w = int(w * 0.78)
    lines = []
    cur = ""
    for word in caption.split():
        test = f"{cur} {word}".strip()
        box = draw.textbbox((0, 0), test, font=font)
        if (box[2] - box[0]) <= max_text_w:
            cur = test
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)

    text_block = "\n".join(lines)
    bbox = draw.multiline_textbbox((0, 0), text_block, font=font, spacing=12, align="center")
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    x = (w - tw) // 2
    y = int(h * 0.70) - th // 2

    # Subtle drop shadow
    draw.multiline_text((x + 3, y + 4), text_block, font=font, fill=(0, 0, 0, 210), spacing=12, align="center")
    draw.multiline_text((x, y), text_block, font=font, fill=(255, 255, 255, 255), spacing=12, align="center")

    base.convert("RGB").save(img_path, quality=92)


def main() -> None:
    job = json.loads(JOB_PATH.read_text(encoding="utf-8"))
    width, height = quality_size(job)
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
            try:
                fetched = download_url(custom_url, out_path)
            except Exception as e:
                print(f"[Scene {sid}] Custom URL failed: {e}")

        if not fetched and prompt:
            if used_pollinations:
                time.sleep(25)
            encoded = urllib.parse.quote(prompt)
            url = f"https://image.pollinations.ai/prompt/{encoded}?width=576&height=1024&nologo=true"
            try:
                if download_url(url, out_path, timeout=75):
                    used_pollinations = True
                    fetched = True
            except Exception as e:
                print(f"[Scene {sid}] Pollinations failed: {e}")

        if not fetched:
            make_fallback_image(out_path, width, height, idx)
        else:
            crop_watermark_and_fit(out_path, width, height)

        burn_caption(out_path, caption, width, height, is_hook=(idx == 0))


if __name__ == "__main__":
    main()
