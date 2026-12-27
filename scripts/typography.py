"""Coverage-aware, grapheme-safe font fallback for Pillow scene cards."""
from __future__ import annotations
import subprocess
import unicodedata
from functools import lru_cache
from pathlib import Path
import regex
from fontTools.ttLib import TTFont
from PIL import ImageFont, features

FONT_FAMILIES = ("Noto Sans Devanagari", "Noto Sans", "STIX Two Math", "STIXGeneral", "DejaVu Sans")
RAQM_AVAILABLE = bool(features.check_feature("raqm"))
MISSING_GLYPHS: list[dict[str, str]] = []

def _font_path(family: str, bold: bool = False) -> str | None:
    style = "Bold" if bold else "Regular"
    try:
        result = subprocess.run(["fc-match", "-f", "%{file}", f"{family}:style={style}"],
                                check=True, capture_output=True, text=True, timeout=5)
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

class FontResolver:
    def __init__(self, size: int, bold: bool = False):
        self.size = size
        layout = ImageFont.Layout.RAQM if RAQM_AVAILABLE else ImageFont.Layout.BASIC
        self.fonts = []
        for family in FONT_FAMILIES:
            path = _font_path(family, bold)
            if path:
                try:
                    cmap = load_cmap(path)
                    self.fonts.append((family, path, cmap,
                                       ImageFont.truetype(path, size=size, layout_engine=layout)))
                except (OSError, Exception):
                    pass
        self.missing_glyphs: list[dict[str, str]] = []
        if not self.fonts:
            raise RuntimeError("No usable font files found; install Noto fonts and fontconfig")

    def _cluster_font(self, cluster: str, scene_id: int):
        cps = {ord(ch) for ch in cluster if ch not in "\n\r\t" and not unicodedata.category(ch).startswith("C")}
        for _, _, cmap, font in self.fonts:
            if cps.issubset(cmap):
                return font
        for ch in cluster:
            if ch in "\n\r\t" or unicodedata.category(ch).startswith("C"):
                continue
            if not any(ord(ch) in cmap for _, _, cmap, _ in self.fonts):
                item = {"scene_id": str(scene_id), "char": ch,
                        "codepoint": f"U+{ord(ch):04X}",
                        "font_tried": ", ".join(path for _, path, _, _ in self.fonts)}
                if item not in self.missing_glyphs:
                    self.missing_glyphs.append(item)
                    MISSING_GLYPHS.append(item)
        return self.fonts[0][3]

    def runs(self, text: str, scene_id: int):
        runs = []
        for cluster in regex.findall(r"\X", text):
            font = self._cluster_font(cluster, scene_id)
            if runs and runs[-1][0] is font:
                runs[-1] = (font, runs[-1][1] + cluster)
            else:
                runs.append((font, cluster))
        return runs

    def measure(self, draw, text: str, scene_id: int) -> float:
        return sum(draw.textlength(chunk, font=font) for font, chunk in self.runs(text, scene_id))

    def wrap(self, draw, text: str, max_width: int, scene_id: int):
        lines, current = [], ""
        for word in text.split():
            candidate = f"{current} {word}".strip()
            if self.measure(draw, candidate, scene_id) <= max_width or not current:
                current = candidate
            else:
                lines.append(current)
                current = word
        if current:
            lines.append(current)
        return lines or [""]

    def draw(self, draw, xy, text: str, scene_id: int, fill, spacing: int = 4, anchor=None, align="left"):
        x, y = xy
        for i, line in enumerate(text.split("\n")):
            runs = self.runs(line, scene_id)
            width = sum(draw.textlength(chunk, font=font) for font, chunk in runs)
            cursor = x - width / 2 if anchor in {"ma", "mm"} else x - width if anchor == "ra" else x
            for font, chunk in runs:
                draw.text((cursor, y), chunk, font=font, fill=fill)
                cursor += draw.textlength(chunk, font=font)
            if i < len(text.split("\n")) - 1:
                y += max((font.getbbox("Ag")[3] - font.getbbox("Ag")[1] for font, _ in runs), default=self.size) + spacing
        return y
