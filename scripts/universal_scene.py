"""Universal, deterministic scene schema and Pillow renderer.

Coordinates are normalized to the scene canvas (0..1). This module deliberately
supports a small, explicit component vocabulary; unsupported component types fail
validation instead of silently falling back to a card.
"""
from __future__ import annotations

from PIL import Image, ImageDraw, ImageFont

SCHEMA_VERSION = 1
MAX_ELEMENTS = 100
ELEMENT_TYPES = {"text", "rect", "ellipse", "line", "arrow"}


def _number(value, field, minimum=None, maximum=None):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{field} must be a number")
    if minimum is not None and value < minimum:
        raise ValueError(f"{field} must be >= {minimum}")
    if maximum is not None and value > maximum:
        raise ValueError(f"{field} must be <= {maximum}")
    return float(value)


def validate_universal_scene(scene):
    if not isinstance(scene, dict):
        raise ValueError("Universal scene must be an object")
    if scene.get("schema_version") != SCHEMA_VERSION:
        raise ValueError(f"Universal scene schema_version must be {SCHEMA_VERSION}")
    if isinstance(scene.get("id"), bool) or not isinstance(scene.get("id"), int) or scene["id"] < 1:
        raise ValueError("Universal scene requires a positive integer id")
    if not isinstance(scene.get("duration_sec", 4), (int, float)) or isinstance(scene.get("duration_sec", 4), bool):
        raise ValueError("Universal scene duration_sec must be numeric")
    duration = _number(scene.get("duration_sec", 4), "duration_sec", 2.5, 60)
    background = scene.get("background", "#0F172A")
    if not isinstance(background, str) or not _valid_colour(background):
        raise ValueError("background must be a six-digit hex colour")
    elements = scene.get("elements")
    if not isinstance(elements, list) or not elements:
        raise ValueError("Universal scene requires a non-empty elements list")
    if len(elements) > MAX_ELEMENTS:
        raise ValueError(f"Universal scene exceeds {MAX_ELEMENTS} elements")
    ids = set()
    for index, element in enumerate(elements):
        prefix = f"element {index + 1}"
        if not isinstance(element, dict):
            raise ValueError(f"{prefix} must be an object")
        eid = element.get("id")
        if not isinstance(eid, str) or not eid.strip():
            raise ValueError(f"{prefix} requires a non-empty string id")
        if eid in ids:
            raise ValueError(f"duplicate element id: {eid}")
        ids.add(eid)
        kind = element.get("type")
        if kind not in ELEMENT_TYPES:
            raise ValueError(f"{prefix} has unsupported type: {kind}")
        for key in ("x", "y"):
            _number(element.get(key), f"{prefix}.{key}", 0, 1)
        if kind in {"text", "rect", "ellipse"}:
            _number(element.get("width"), f"{prefix}.width", 0.001, 1)
            _number(element.get("height"), f"{prefix}.height", 0.001, 1)
            if element["x"] + element["width"] > 1.000001 or element["y"] + element["height"] > 1.000001:
                raise ValueError(f"{prefix} extends beyond normalized canvas")
        if kind in {"line", "arrow"}:
            _number(element.get("x2"), f"{prefix}.x2", 0, 1)
            _number(element.get("y2"), f"{prefix}.y2", 0, 1)
        if kind == "text" and not isinstance(element.get("text"), str):
            raise ValueError(f"{prefix}.text must be a string")
        style = element.get("style", {})
        if not isinstance(style, dict):
            raise ValueError(f"{prefix}.style must be an object")
        for colour_key in ("fill", "stroke"):
            if colour_key in style and not _valid_colour(style[colour_key]):
                raise ValueError(f"{prefix}.style.{colour_key} must be a six-digit hex colour")
        if "stroke_width" in style:
            _number(style["stroke_width"], f"{prefix}.style.stroke_width", 0, 64)
        if "font_size" in style:
            _number(style["font_size"], f"{prefix}.style.font_size", 8, 256)
        if "z_index" in element:
            _number(element["z_index"], f"{prefix}.z_index")
    return scene


def _valid_colour(value):
    if not isinstance(value, str):
        return False
    import re
    return re.fullmatch(r"#[0-9A-Fa-f]{6}", value) is not None


def _rgb(value, default):
    value = value or default
    return tuple(int(value[i:i + 2], 16) for i in (1, 3, 5))


def render_universal_scene(scene, width, height, out_path, font_resolver=None):
    """Render a validated scene in stable z-order using normalized coordinates."""
    validate_universal_scene(scene)
    image = Image.new("RGB", (width, height), _rgb(scene.get("background"), "#0F172A"))
    draw = ImageDraw.Draw(image, "RGBA")
    elements = sorted(enumerate(scene["elements"]),
                      key=lambda pair: (pair[1].get("z_index", 0), pair[0]))
    for _, element in elements:
        kind = element["type"]
        x, y = round(element["x"] * width), round(element["y"] * height)
        style = element.get("style", {})
        fill = _rgb(style.get("fill"), "#FFFFFF")
        stroke = _rgb(style.get("stroke"), "#FFFFFF")
        sw = round(style.get("stroke_width", 0))
        if kind in {"rect", "ellipse", "text"}:
            x2 = round((element["x"] + element["width"]) * width)
            y2 = round((element["y"] + element["height"]) * height)
        if kind == "rect":
            draw.rectangle((x, y, x2, y2), fill=(*fill, 255), outline=(*stroke, 255) if sw else None, width=sw)
        elif kind == "ellipse":
            draw.ellipse((x, y, x2, y2), fill=(*fill, 255), outline=(*stroke, 255) if sw else None, width=sw)
        elif kind == "line":
            x2, y2 = round(element["x2"] * width), round(element["y2"] * height)
            draw.line((x, y, x2, y2), fill=(*stroke, 255), width=max(1, sw or 2))
        elif kind == "arrow":
            x2, y2 = round(element["x2"] * width), round(element["y2"] * height)
            draw.line((x, y, x2, y2), fill=(*stroke, 255), width=max(1, sw or 3))
            import math
            angle = math.atan2(y2 - y, x2 - x)
            length = max(10, 4 * max(1, sw))
            left = (x2 - length * math.cos(angle - math.pi / 6), y2 - length * math.sin(angle - math.pi / 6))
            right = (x2 - length * math.cos(angle + math.pi / 6), y2 - length * math.sin(angle + math.pi / 6))
            draw.polygon([(x2, y2), left, right], fill=(*stroke, 255))
        elif kind == "text":
            size = round(style.get("font_size", 42) * width / 720)
            if font_resolver is not None:
                resolver = font_resolver(size, bool(style.get("bold", False)))
                text = element["text"]
                max_width = max(1, x2 - x)
                lines = resolver.wrap(draw, text, max_width, int(scene.get("id", 0)) if isinstance(scene.get("id"), int) else 0)
                line_height = max(1, round(size * 1.25))
                max_lines = max(1, (y2 - y) // line_height)
                lines = lines[:max_lines]
                if lines and len(resolver.wrap(draw, text, max_width, 0)) > max_lines:
                    lines[-1] = lines[-1].rstrip() + "…"
                resolver.draw(draw, (x, y), "\n".join(lines), 0, fill=(*fill, 255), align=style.get("align", "left"))
            else:
                font = ImageFont.load_default()
                draw.text((x, y), element["text"], font=font, fill=(*fill, 255))
    image.save(out_path, quality=94)
    return image
