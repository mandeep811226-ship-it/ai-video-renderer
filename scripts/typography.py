"""Coverage-aware, grapheme-safe font fallback for Pillow scene cards."""
from __future__ import annotations

import subprocess
from functools import lru_cache
from pathlib import Path

import regex
from fontTools.ttLib import TTFont
from PIL import ImageFont, features

FONT_FAMILIES = ("Noto Sans Devanagari", "Noto Sans", "STIX Two Math", "STIXGeneral", "DejaVu Sans")
RAQM_AVAILABLE = bool(features.check_feature("raqm"))
MISSING_GLYPHS: list[dict[str, str]] = []


def _font_path(family: str, bold: bool = False) -> str | None:
    pattern = "%{file}"
    style = "Bold" if bold else "Regular"
    try:
        result = subprocess.run(
            ["fc-match", "-f", pattern, f"{family}:style={style}"],
            check=True, capture_output=True, text=True, timeout=5,
        )
        path = result.stdout.strip()
        return path if path and Path(path).is_file() else None
    except (OSError, subprocess.SubprocessError):
        return None


@lru_cache(maxsize=64)
def load_cmap(font_path: str) -> frozenset[int]:
    font = TTFont(font_path, fontNumber=0)
    try:
        return frozenset((font.getBestCmap() or {}).keys())
    finally:
        font.close()


def missing_codepoints(text: str, cmap: set[int] | frozenset[int]) -> list[tuple[str, str]]:
    return [(ch, f"U+{ord(ch):04X}") for ch in text if ch not in "\\n\\r\\t" and ord(ch) not in cmap]


class FontResolver:
    def __init__(self, size: int, bold: bool = False):
        self.size = size
        self.bold = bold
        self.fonts: list[tuple[str, str, frozenset[int], ImageFont.FreeTypeFont]] = []
        layout = ImageFont.Layout.RAQM if RAQM_AVAILABLE else ImageFont.Layout.BASIC
        for family in FONT_FAMILIES:
            path = _font_path(family, bold)
            if not path:
                continue
            try:
                cmap = load_cmap(path)
                font = ImageFont.truetype(path, size=size, layout_engine=layout)
                self.fonts.append((family, path, cmap, font))
            except (OSError, Exception):
                continue
        self.missing_glyphs: list[dict[str, str]] = []
        if not self.fonts:
            raise RuntimeError("No verified TrueType/OpenType fonts found via fontconfig")

    def _cluster_font(self, cluster: str, scene_id: int) -> ImageFont.FreeTypeFont:
        codepoints = {ord(ch) for ch in cluster if ch not in "\\n\\r\\t" and not __import__("unicodedata").category(ch).startswith("C")}
        for _family, _path, cmap, font in self.fonts:
            if codepoints.issubset(cmap):
                return font
        # Do not silently pretend the fallback glyph is correct. Record every
        # uncovered code point and render a visible replacement marker.
        for ch in cluster:
            if ch in "\\n\\r\\t":
                continue
            if not any(ord(ch) in cmap for _, _, cmap, _ in self.fonts):
                entry = {
                    "scene_id": str(scene_id), "char": ch,
                    "codepoint": f"U+{ord(ch):04X}",
                    "font_tried": ", ".join(path for _, path, _, _ in self.fonts),
                }
                if entry not in self.missing_glyphs:
                    self.missing_glyphs.append(entry)
                    MISSING_GLYPHS.append(entry)
        return self.fonts[0][3]

    def runs(self, text: str, scene_id: int):
        result = []
        for cluster in regex.findall(r"\\X", text):
            font = self._cluster_font(cluster, scene_id)
            if result and result[-1][0] is font:
                result[-1] = (font, result[-1][1] + cluster)
            else:
                result.append((font, cluster))
        return result

    def measure(self, draw, text: str, scene_id: int) -> float:
        return sum(draw.textlength(chunk, font=font) for font, chunk in self.runs(text, scene_id))

    def draw(self, draw, xy, text: str, scene_id: int, fill, spacing: int = 4, anchor=None, align="left"):
        x, y = xy
        lines = text.split("\\n")
        for line_index, line in enumerate(lines):
            runs = self.runs(line, scene_id)
            line_width = sum(draw.textlength(chunk, font=font) for font, chunk in runs)
            cursor = x
            if anchor in {"ma", "mm", "ra"}:
                cursor = x - line_width / 2 if anchor in {"ma", "mm"} else x - line_width
            for font, chunk in runs:
                draw.text((cursor, y), chunk, font=font, fill=fill)
                cursor += draw.textlength(chunk, font=font)
            if line_index < len(lines) - 1:
                heights = [font.getbbox("Ag")[3] - font.getbbox("Ag")[1] for font, _ in runs] or [self.size]
                y += max(heights) + spacing
        return y

    def wrap(self, draw, text: str, max_width: int, scene_id: int) -> list[str]:
        words = text.split()
        lines, current = [], ""
        for word in words:
            test = f"{current} {word}".strip()
            if self.measure(draw, test, scene_id) <= max_width or not current:
                current = test
            else:
                lines.append(current)
                current = word
        if current:
            lines.append(current)
        return lines or [""]

    def missing(self) -> list[dict[str, str]]:
        return self.missing_glyphs
