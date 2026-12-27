import json
import re
import unicodedata
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

JOB_PATH = Path("jobs/current_job.json")
IMG_DIR = Path("work/images")
STATE_PATH = Path("work/manifest_state.json")
IMG_DIR.mkdir(parents=True, exist_ok=True)


def quality_size(job: dict) -> tuple[int, int]:
    return (1080, 1920) if job.get("quality") == "final_1080p" else (720, 1280)


def sanitize_text(value: object) -> str:
    text = str(value or "")
    text = re.sub(r"<[^>]*>", " ", text)
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)|\[[^\]]+\]\([^)]*\)", " ", text)
    text = re.sub(r"[*_~#]+", "", text).replace(chr(96), "")
    text = re.sub(r"[\U0001F000-\U0001FAFF\U00002600-\U000027BF]", "", text)
    text = "".join(ch for ch in text if unicodedata.category(ch) not in {"Cc", "Cf"} or ch in "\n\t")
    return re.sub(r"\s+", " ", text).strip()


def load_font(size: int, bold: bool = False, devanagari: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    latin = [
        "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    hindi = [
        "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Bold.ttf" if bold else "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf",
        "/usr/share/fonts/truetype/noto/NotoSansDevanagariUI-Bold.ttf" if bold else "/usr/share/fonts/truetype/noto/NotoSansDevanagariUI-Regular.ttf",
    ]
    candidates = hindi + latin if devanagari else latin
    for candidate in candidates:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size=size)
    return ImageFont.load_default()


def wrap_text(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont, max_width: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        test = f"{current} {word}".strip()
        if draw.textbbox((0, 0), test, font=font)[2] <= max_width or not current:
            current = test
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines or [""]


def draw_background(width: int, height: int) -> Image.Image:
    image = Image.new("RGB", (width, height))
    pixels = image.load()
    top = (9, 15, 31)
    bottom = (15, 35, 59)
    for y in range(height):
        t = y / max(1, height - 1)
        color = tuple(int(top[i] * (1 - t) + bottom[i] * t) for i in range(3))
        for x in range(width):
            pixels[x, y] = color
    draw = ImageDraw.Draw(image, "RGBA")
    draw.ellipse((int(width * .62), -int(height * .08), int(width * 1.18), int(height * .38)), fill=(56, 189, 248, 18))
    draw.ellipse((-int(width * .25), int(height * .68), int(width * .35), int(height * 1.15)), fill=(56, 189, 248, 12))
    return image


def render_scene(scene: dict, out_path: Path, width: int, height: int, index: int) -> None:
    accent = str(scene.get("_theme", {}).get("accent") or "#38BDF8")
    image = draw_background(width, height)
    draw = ImageDraw.Draw(image, "RGBA")
    margin = int(width * .09)
    title = sanitize_text(scene.get("title") or scene.get("caption") or "Key idea")
    bullets = [sanitize_text(item) for item in (scene.get("bullets") or [])]
    bullets = [item for item in bullets if item]
    template = str(scene.get("template") or "hook_card").strip().lower()
    has_hindi_title = any("\\u0900" <= ch <= "\\u097F" for ch in title)
    title_font = load_font(int(width * (.075 if template == "hook_card" else .062)), True, has_hindi_title)
    body_font = load_font(int(width * .039), False)
    small_font = load_font(int(width * .026), True, False)

    draw.rounded_rectangle((margin, int(height * .075), margin + int(width * .17), int(height * .083)), radius=8, fill=accent)
    draw.text((margin, int(height * .105)), f"IDEA {index + 1:02d}", font=small_font, fill=(160, 190, 215, 255))
    title_y = int(height * .20)
    title_lines = wrap_text(draw, title, title_font, int(width * .82))
    draw.multiline_text((margin, title_y), "\n".join(title_lines), font=title_font, fill=(248, 250, 252, 255), spacing=int(width * .018))

    content_top = title_y + len(title_lines) * int(width * .095) + int(height * .045)
    card_left, card_right = margin, width - margin
    card_bottom = int(height * .88)
    draw.rounded_rectangle((card_left, content_top, card_right, card_bottom), radius=int(width * .035), fill=(12, 25, 43, 220), outline=(90, 150, 185, 75), width=2)

    if template == "diagram_card":
        labels = bullets[:3] or ["Input", "Process", "Result"]
        node_w = int(width * .68)
        node_h = int(height * .105)
        gap = int(height * .045)
        total_h = len(labels) * node_h + max(0, len(labels) - 1) * gap
        y = content_top + max(24, (card_bottom - content_top - total_h) // 2)
        for i, label in enumerate(labels):
            x = (width - node_w) // 2
            draw.rounded_rectangle((x, y, x + node_w, y + node_h), radius=22, fill=(24, 53, 77, 255), outline=accent, width=3)
            label_font = load_font(int(width * .039), False, any("\\u0900" <= ch <= "\\u097F" for ch in label))
            lines = wrap_text(draw, label, label_font, node_w - 42)
            bbox = draw.multiline_textbbox((0, 0), "\n".join(lines), font=label_font, spacing=5, align="center")
            th = bbox[3] - bbox[1]
            draw.multiline_text((width // 2, y + (node_h - th) // 2), "\n".join(lines), font=label_font, fill=(245, 249, 252, 255), anchor="ma", align="center", spacing=5)
            if i < len(labels) - 1:
                cx = width // 2
                draw.line((cx, y + node_h + 4, cx, y + node_h + gap - 8), fill=accent, width=5)
                draw.polygon([(cx - 10, y + node_h + gap - 18), (cx + 10, y + node_h + gap - 18), (cx, y + node_h + gap - 4)], fill=accent)
            y += node_h + gap
    elif template in {"bullet_list", "comparison"}:
        items = bullets[:5] or ["A clear idea", "A practical next step"]
        if template == "comparison" and len(items) < 2:
            items = ["Before: old approach", "After: improved approach"]
        row_h = max(int(height * .105), (card_bottom - content_top - int(height * .07)) // max(1, len(items)))
        y = content_top + int(height * .045)
        for item in items:
            draw.ellipse((margin + 24, y + 10, margin + 48, y + 34), fill=accent)
            lines = wrap_text(draw, item, body_font, int(width * .68))
            draw.multiline_text((margin + 75, y), "\n".join(lines), font=body_font, fill=(235, 242, 248, 255), spacing=8)
            y += row_h
    else:
        draw.text((margin + 30, content_top + int(height * .09)), "REMEMBER THIS", font=small_font, fill=accent)
        short_lines = wrap_text(draw, title, body_font, int(width * .72))
        draw.multiline_text((margin + 30, content_top + int(height * .16)), "\n".join(short_lines), font=body_font, fill=(235, 242, 248, 255), spacing=10)

    draw.text((margin, int(height * .93)), "AI VIDEO STUDIO", font=small_font, fill=(145, 165, 185, 220))
    image.save(out_path, quality=94)


def main() -> None:
    job = json.loads(JOB_PATH.read_text(encoding="utf-8"))
    width, height = quality_size(job)
    scenes = job.get("scenes", [])
    if not scenes:
        raise ValueError("Job contains no scenes")

    fallback_scenes: list[int] = []
    warnings: list[str] = []
    for index, scene in enumerate(scenes):
        sid = int(scene.get("id", index + 1))
        out_path = IMG_DIR / f"scene_{sid:02d}.jpg"
        scene["_theme"] = job.get("theme", {})
        try:
            template = str(scene.get("template") or "hook_card").strip().lower()
            if template not in {"hook_card", "bullet_list", "diagram_card", "comparison"}:
                raise ValueError(f"Unsupported template: {template}")
            render_scene(scene, out_path, width, height, index)
        except Exception as exc:
            fallback_scenes.append(sid)
            warnings.append(f"Scene {sid} used fallback card: {exc}")
            fallback_scene = {"id": sid, "template": "hook_card", "title": sanitize_text(scene.get("title")) or "Key idea", "bullets": [], "_theme": job.get("theme", {})}
            render_scene(fallback_scene, out_path, width, height, index)

    STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    STATE_PATH.write_text(json.dumps({"warnings": warnings, "fallback_scenes": fallback_scenes}, indent=2), encoding="utf-8")
    print(f"Rendered {len(scenes)} scene cards at {width}x{height}; fallbacks={fallback_scenes}")


if __name__ == "__main__":
    main()
