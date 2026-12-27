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
    print("Pillow RAQM:", "available" if RAQM_AVAILABLE else "UNAVAILABLE — basic layout fallback; complex Hindi shaping is not guaranteed")
    canvas = Image.new("RGB", (1800, 780), "white")
    draw = ImageDraw.Draw(canvas)
    missing = []
    for scene_id, category, sample in CASES:
        resolver = FontResolver(64)
        resolver.draw(draw, (20, 50 + (scene_id - 1) * 240), sample, scene_id, fill="black")
        missing.extend(resolver.missing_glyphs)
        print(f"Scene {scene_id} — {category}: rendered regression sample")
    if missing:
        for item in missing:
            print("MISSING GLYPH:", item)
        return 1
    output = Path("work/typography-regression.png")
    output.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(output)
    print("PASS: all regression strings have verified cmap coverage.")
    if not RAQM_AVAILABLE:
        print("LIMITATION: complex Devanagari shaping is not guaranteed without libraqm.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
