from PIL import Image, ImageDraw, ImageFont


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
