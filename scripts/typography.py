"""Coverage-aware grapheme font fallback for Pillow scene cards."""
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
MISSING_GLYPHS = []


def _font_path(family, bold=False):
    style = "Bold" if bold else "Regular"
    try:
        result = subprocess.run(["fc-match", "-f", "%{family}|%{file}", f"{family}:style={style}"],
                                check=True, capture_output=True, text=True, timeout=5)
        actual, path = result.stdout.strip().split("|", 1)
        if family.lower() not in actual.lower() or not Path(path).is_file():
            return None
        return path
    except (OSError, subprocess.SubprocessError, ValueError):
        return None


@lru_cache(maxsize=64)
def load_cmap(font_path):
    font = TTFont(font_path, fontNumber=0)
    try:
        return frozenset((font.getBestCmap() or {}).keys())
    finally:
        font.close()


def missing_codepoints(text, fonts):
    covered = set().union(*(cmap for _, _, cmap, _ in fonts)) if fonts else set()
    return [ch for ch in text if not ch.isspace() and ord(ch) not in covered]


class FontResolver:
    def __init__(self, size, bold=False):
        self.size = size
        layout = ImageFont.Layout.RAQM if RAQM_AVAILABLE else ImageFont.Layout.BASIC
        self.fonts = []
        for family in FONT_FAMILIES:
            path = _font_path(family, bold)
            if not path:
                continue
            try:
                cmap = load_cmap(path)
                self.fonts.append((family, path, cmap, ImageFont.truetype(path, size=size, layout_engine=layout)))
            except (OSError, ValueError):
                continue
        self.missing_glyphs = []
        if not self.fonts:
            raise RuntimeError("No verified font files found; install Noto, STIX and DejaVu fonts")

    def _ordered_fonts(self, cluster):
        if any("\u0900" <= ch <= "\u097F" for ch in cluster):
            order = ("Noto Sans Devanagari", "Noto Sans", "DejaVu Sans", "STIXGeneral")
        elif any(unicodedata.category(ch) == "Sm" or ch in "αβγπΣ√∞≤≥≠∑" for ch in cluster):
            order = ("STIX Two Math", "STIXGeneral", "Noto Sans", "DejaVu Sans")
        else:
            order = ("Noto Sans", "DejaVu Sans", "STIXGeneral", "Noto Sans Devanagari")
        return sorted(self.fonts, key=lambda item: order.index(item[0]) if item[0] in order else 99)

    def _cluster_font(self, cluster, scene_id):
        cps = {ord(ch) for ch in cluster if ch not in "\n\r\t" and not unicodedata.category(ch).startswith("C")}
        ordered = self._ordered_fonts(cluster)
        for _, _, cmap, font in ordered:
            if cps.issubset(cmap):
                return font, True
        tried = ", ".join(path for _, path, _, _ in ordered)
        item_chars = [ch for ch in cluster if ch not in "\n\r\t" and not unicodedata.category(ch).startswith("C")]
        for ch in item_chars:
            item = {"scene_id": int(scene_id), "char": ch, "codepoint": f"U+{ord(ch):04X}", "font_tried": tried}
            if item not in self.missing_glyphs:
                self.missing_glyphs.append(item)
                MISSING_GLYPHS.append(item)
        return ordered[0][3], False

    def runs(self, text, scene_id):
        runs = []
        for cluster in regex.findall(r"\X", text):
            font, covered = self._cluster_font(cluster, scene_id)
            visible = cluster if covered else "\uFFFD"
            if runs and runs[-1][0] is font:
                runs[-1] = (font, runs[-1][1] + visible)
            else:
                runs.append((font, visible))
        return runs

    def measure(self, draw, text, scene_id):
        return sum(draw.textlength(chunk, font=font) for font, chunk in self.runs(text, scene_id))

    def wrap(self, draw, text, max_width, scene_id):
        if max_width <= 0:
            raise ValueError("max_width must be positive")
        lines, current = [], ""
        for word in str(text).split():
            candidate = f"{current} {word}".strip()
            if self.measure(draw, candidate, scene_id) <= max_width:
                current = candidate
                continue
            if current:
                lines.append(current)
                current = ""
            # Split oversized tokens by grapheme, so URLs/long identifiers
            # cannot silently extend beyond the card.
            chunk = ""
            for cluster in regex.findall(r"\X", word):
                trial = chunk + cluster
                if chunk and self.measure(draw, trial, scene_id) > max_width:
                    lines.append(chunk)
                    chunk = cluster
                else:
                    chunk = trial
            current = chunk
        if current:
            lines.append(current)
        return lines or [""]

    def draw(self, draw, xy, text, scene_id, fill, spacing=4, anchor=None, align="left"):
        x, y = xy
        lines = text.split("\n")
        line_heights = []
        line_runs = []
        for line in lines:
            runs = self.runs(line, scene_id)
            line_runs.append(runs)
            line_heights.append(max((font.getbbox("Ag")[3]-font.getbbox("Ag")[1] for font, _ in runs), default=self.size))
        # "mm" centers the entire text block around xy, both horizontally and vertically.
        if anchor == "mm":
            total_height = sum(line_heights) + max(0, len(lines)-1)*spacing
            y -= total_height / 2
        for i, runs in enumerate(line_runs):
            width = sum(draw.textlength(chunk, font=font) for font, chunk in runs)
            cursor = x-width/2 if anchor in {"ma", "mm"} else x-width if anchor == "ra" else x
            for font, chunk in runs:
                draw.text((cursor, y), chunk, font=font, fill=fill)
                cursor += draw.textlength(chunk, font=font)
            if i < len(lines)-1:
                y += line_heights[i] + spacing
        return y
