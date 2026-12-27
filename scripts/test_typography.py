"""Exactly three multilingual typography regression scenes."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
from scripts.typography import FontResolver, RAQM_AVAILABLE

CASES = [
    (1, "English/Latin", "AI VIDEO STUDIO: Technology, Innovation and 2026"),
    (2, "Mixed Hindi and English", "आज AI is changing the world. शिक्षा और Technology का भविष्य।"),
    (3, "Mathematical symbols", "∑, √, ≠, ≤, ≥, ∞, π, α, β, x²"),
]


def main():
    print("Pillow RAQM:", "available" if RAQM_AVAILABLE else "UNAVAILABLE")
    if not RAQM_AVAILABLE:
        print("FAIL: RAQM is required for reliable Devanagari shaping.")
        return 1
    canvas = Image.new("RGB", (1800, 780), "white")
    draw = ImageDraw.Draw(canvas)
    missing = []
    for scene_id, category, sample in CASES:
        resolver = FontResolver(64)
        resolver.draw(draw, (20, 50 + (scene_id - 1) * 240), sample, scene_id, fill="black")
        missing.extend(resolver.missing_glyphs)
        # Exercise long unbroken tokens and assert every wrapped line fits.
        probe = "EXTREMELY_LONG_UNBROKEN_TOKEN_0123456789"
        wrapped = resolver.wrap(draw, probe, 360, scene_id)
        if any(draw.textlength(line, font=resolver.fonts[0][3]) > 360 for line in wrapped):
            print(f"FAIL: wrapping overflow in {category}")
            return 1
        print(f"Scene {scene_id} — {category}: rendered regression sample")
    if missing:
        for item in missing:
            print("MISSING GLYPH:", item)
        return 1
    output = Path("work/typography-regression.png")
    output.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(output)
    print("PASS: all regression strings have verified cmap coverage.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
