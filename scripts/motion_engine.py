"""Time-based vector animation engine for educational short videos.

Frames are a pure function of scene data and timestamp. Visual elements enter,
move and exit independently; captions reveal on a separate timeline. The
implementation is native Python/Pillow + FFmpeg so it runs in the existing
GitHub Actions renderer without a browser or a video-generation API.
"""
from __future__ import annotations

import math
import subprocess
from functools import lru_cache
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw

try:
    from scripts.motion_rules import ease_out as rule_ease_out, seeded, spring, wave
except ModuleNotFoundError:
    from motion_rules import ease_out as rule_ease_out, seeded, spring, wave

try:
    from scripts.typography import FontResolver
except ModuleNotFoundError:  # Support imports when the script directory is sys.path[0].
    from typography import FontResolver

SUPPORTED_VISUALS = {
    "sun", "plant", "leaf", "droplet", "bubble", "co2", "oxygen",
    "glucose", "chloroplast", "arrow", "molecule", "particle", "label", "shape", "gear", "bar_chart",
    "mountain", "person", "bridge",
}
SUPPORTED_SHAPES = {"circle", "ellipse", "rect", "rounded_rect", "triangle", "hexagon", "line", "diamond"}
SUPPORTED_MOTIONS = {
    "pop", "grow", "pulse", "rise", "float", "slide", "orbit",
    "breathe", "sway", "drift", "fall", "spring",
}


@lru_cache(maxsize=12)
def _font(size: int, bold: bool) -> FontResolver:
    return FontResolver(size, bold)


def clamp(value: float, low: float = 0.0, high: float = 1.0) -> float:
    return max(low, min(high, value))


def ease_out(value: float) -> float:
    return rule_ease_out(value)


def rgba(hex_color: str, alpha: int = 255) -> tuple[int, int, int, int]:
    raw = str(hex_color or "#FFFFFF").lstrip("#")
    if len(raw) != 6:
        raw = "FFFFFF"
    try:
        return (int(raw[0:2], 16), int(raw[2:4], 16), int(raw[4:6], 16), alpha)
    except ValueError:
        return (255, 255, 255, alpha)


def point(item: dict[str, Any], key: str, default: float, extent: int) -> int:
    return int(clamp(float(item.get(key, default))) * extent)


def _draw_leaf(draw: ImageDraw.ImageDraw, cx: float, cy: float, size: float,
               angle: float, fill: tuple[int, int, int, int]) -> None:
    length = max(10, size)
    half = length * 0.34
    dx, dy = math.cos(angle), math.sin(angle)
    px, py = -dy, dx
    tip = (cx + dx * length * 0.58, cy + dy * length * 0.58)
    base = (cx - dx * length * 0.48, cy - dy * length * 0.48)
    upper = (cx + px * half, cy + py * half)
    lower = (cx - px * half, cy - py * half)
    draw.polygon([base, upper, tip, lower], fill=fill)
    draw.line([base, tip], fill=(205, 255, 185, 200), width=max(1, int(size * .035)))


def _draw_sun(draw: ImageDraw.ImageDraw, item: dict, local: float,
              t: float, width: int, height: int) -> None:
    cx, cy = point(item, "x", .5, width), point(item, "y", .22, height)
    radius = max(12, int(width * float(item.get("size", .10)) * (.35 + .65 * ease_out(local))))
    color = rgba(item.get("color", "#FFC857"))
    for layer, alpha in ((2.1, 28), (1.65, 45)):
        rr = int(radius * layer)
        draw.ellipse((cx-rr, cy-rr, cx+rr, cy+rr), fill=(255, 190, 55, alpha))
    ray_inner, ray_outer = radius * 1.32, radius * (1.62 + .06 * math.sin(t * 2.5))
    for i in range(12):
        angle = t * .65 + i * math.tau / 12
        p1 = (cx + math.cos(angle) * ray_inner, cy + math.sin(angle) * ray_inner)
        p2 = (cx + math.cos(angle) * ray_outer, cy + math.sin(angle) * ray_outer)
        draw.line((p1, p2), fill=(255, 213, 110, 230), width=max(2, width // 180))
    draw.ellipse((cx-radius, cy-radius, cx+radius, cy+radius), fill=color,
                 outline=(255, 245, 195, 255), width=max(2, width // 160))


def _draw_plant(draw: ImageDraw.ImageDraw, item: dict, local: float,
                t: float, width: int, height: int) -> None:
    x = point(item, "x", .51, width)
    base_y = point(item, "y", .83, height)
    max_height = height * float(item.get("size", .42))
    growth = ease_out(local)
    top_y = base_y - max_height * growth
    stem_color = rgba(item.get("color", "#56C271"))
    stem_width = max(5, int(width * .018))
    pts = []
    for i in range(18):
        p = i / 17
        yy = base_y - (base_y - top_y) * p
        xx = x + math.sin(p * 2.2 + t * .8) * width * .012 * p
        pts.append((xx, yy))
    draw.line(pts, fill=(22, 92, 62, 255), width=stem_width + 5)
    draw.line(pts, fill=stem_color, width=stem_width)
    # Roots branch below the soil surface; water droplets can visibly travel up from here.
    root_color = (171, 129, 86, 235)
    root_y = base_y
    root_paths = [
        [(x, root_y-2), (x-width*.035, root_y+height*.025), (x-width*.075, root_y+height*.06)],
        [(x, root_y-2), (x+width*.035, root_y+height*.026), (x+width*.085, root_y+height*.065)],
        [(x, root_y+height*.01), (x-width*.012, root_y+height*.045), (x-width*.025, root_y+height*.08)],
        [(x, root_y+height*.012), (x+width*.012, root_y+height*.05), (x+width*.03, root_y+height*.08)]
    ]
    for root in root_paths:
        draw.line(root, fill=root_color, width=max(2, width//190), joint="curve")
    for index, fraction in enumerate((.28, .48, .68, .86)):
        leaf_progress = clamp((growth - fraction * .42) / .32)
        if leaf_progress <= 0:
            continue
        anchor = base_y - (base_y - top_y) * fraction
        sway = math.sin(t * 1.8 + index) * .12
        side = -1 if index % 2 == 0 else 1
        size = width * (.085 + .025 * leaf_progress) * leaf_progress
        angle = (-.35 if side < 0 else math.pi + .35) + sway
        _draw_leaf(draw, x + side * width * .025, anchor, size, angle,
                   (45, 164 + index * 9, 83, 255))
    if growth > .82:
        tip_r = width * .017 * clamp((growth - .82) / .18)
        draw.ellipse((x-tip_r, top_y-tip_r, x+tip_r, top_y+tip_r),
                     fill=(159, 224, 106, 255))


def _draw_droplet(draw: ImageDraw.ImageDraw, cx: float, cy: float, radius: int,
                  color: tuple[int, int, int, int]) -> None:
    draw.ellipse((cx-radius*.72, cy-radius*.15, cx+radius*.72, cy+radius*1.28), fill=color)
    draw.polygon([(cx, cy-radius), (cx-radius*.72, cy+radius*.35),
                  (cx+radius*.72, cy+radius*.35)], fill=color)
    draw.ellipse((cx-radius*.38, cy+radius*.18, cx-radius*.12, cy+radius*.52),
                 fill=(235, 255, 255, 170))


def _draw_bubble(draw: ImageDraw.ImageDraw, cx: int, cy: int, radius: int,
                 color: tuple[int, int, int, int], label: str | None,
                 font: FontResolver, scene_id: int) -> None:
    draw.ellipse((cx-radius, cy-radius, cx+radius, cy+radius),
                 fill=(color[0], color[1], color[2], 48),
                 outline=(color[0], color[1], color[2], 235), width=max(2, radius // 12))
    draw.ellipse((cx-radius*.52, cy-radius*.55, cx-radius*.15, cy-radius*.18),
                 fill=(255, 255, 255, 185))
    if label:
        font.draw(draw, (cx, cy-radius*.20), label, scene_id,
                  fill=(245, 250, 255, 255), anchor="mm")


def _draw_chloroplast(draw: ImageDraw.ImageDraw, cx: int, cy: int,
                      width: int, height: int, local: float) -> None:
    scale = .5 + .5 * ease_out(local)
    rx, ry = width * .21 * scale, height * .115 * scale
    draw.ellipse((cx-rx, cy-ry, cx+rx, cy+ry), fill=(25, 99, 68, 255),
                 outline=(131, 226, 135, 255), width=max(3, width//180))
    for i in range(5):
        gx = cx - rx*.58 + i*rx*.28
        draw.ellipse((gx-rx*.075, cy-ry*.48, gx+rx*.075, cy+ry*.48),
                     fill=(113, 211, 105, 230))
        for j in range(3):
            yy = cy - ry*.32 + j*ry*.32
            draw.line((gx-rx*.06, yy, gx+rx*.06, yy),
                      fill=(213, 248, 137, 230), width=max(2, width//360))


def _draw_arrow(draw: ImageDraw.ImageDraw, item: dict, local: float,
                width: int, height: int) -> None:
    x1, y1 = point(item, "x", .2, width), point(item, "y", .5, height)
    x2, y2 = point(item, "x2", .8, width), point(item, "y2", .5, height)
    end_x = x1 + (x2-x1) * ease_out(local)
    end_y = y1 + (y2-y1) * ease_out(local)
    color = rgba(item.get("color", "#8B7CFF"))
    draw.line((x1, y1, end_x, end_y), fill=color, width=max(3, width//150))
    if local > .45:
        angle = math.atan2(y2-y1, x2-x1)
        size = width * .022
        p1 = (end_x-size*math.cos(angle-.55), end_y-size*math.sin(angle-.55))
        p2 = (end_x-size*math.cos(angle+.55), end_y-size*math.sin(angle+.55))
        draw.polygon([(end_x, end_y), p1, p2], fill=color)


def _draw_molecule(draw: ImageDraw.ImageDraw, cx: int, cy: int, radius: int,
                   t: float, font: FontResolver, scene_id: int,
                   label: str | None) -> None:
    atoms = 3
    for i in range(atoms):
        angle = t * .8 + i * math.tau / atoms
        ax, ay = cx + math.cos(angle)*radius*.62, cy + math.sin(angle)*radius*.62
        draw.line((cx, cy, ax, ay), fill=(170, 214, 236, 230), width=max(3, radius//10))
        ar = radius*.26
        draw.ellipse((ax-ar, ay-ar, ax+ar, ay+ar), fill=(82, 190, 230, 255),
                     outline=(220, 250, 255, 255), width=2)
    draw.ellipse((cx-radius*.32, cy-radius*.32, cx+radius*.32, cy+radius*.32),
                 fill=(244, 248, 255, 255))
    if label:
        font.draw(draw, (cx, cy+radius*1.18), label, scene_id,
                  fill=(225, 239, 248, 255), anchor="mm")


def _rotate_points(points: list[tuple[float, float]], cx: float, cy: float, angle: float) -> list[tuple[float, float]]:
    ca, sa = math.cos(angle), math.sin(angle)
    return [(cx + (x-cx)*ca - (y-cy)*sa, cy + (x-cx)*sa + (y-cy)*ca) for x, y in points]


def _draw_generic_shape(draw: ImageDraw.ImageDraw, item: dict, x: int, y: int,
                        size: int, color: tuple[int, int, int, int], t: float) -> None:
    kind = str(item.get("shape", "circle")).lower()
    scale_x = max(.05, min(4.0, float(item.get("scale_x", 1.0))))
    scale_y = max(.05, min(4.0, float(item.get("scale_y", 1.0))))
    rx, ry = size * scale_x, size * scale_y
    angle = math.radians(float(item.get("rotation", 0))) + t * float(item.get("spin", 0))
    if kind == "circle":
        draw.ellipse((x-rx, y-ry, x+rx, y+ry), fill=color, outline=(245, 250, 255, 230), width=2)
    elif kind == "ellipse":
        draw.ellipse((x-rx, y-ry, x+rx, y+ry), fill=color, outline=(245, 250, 255, 230), width=2)
    elif kind in {"rect", "rounded_rect"}:
        pts = _rotate_points([(x-rx,y-ry),(x+rx,y-ry),(x+rx,y+ry),(x-rx,y+ry)], x, y, angle)
        if kind == "rounded_rect" and abs(angle) < 1e-6:
            draw.rounded_rectangle((x-rx,y-ry,x+rx,y+ry), radius=max(4,int(size*.16)), fill=color,
                                   outline=(245,250,255,230), width=2)
        else:
            draw.polygon(pts, fill=color, outline=(245,250,255,230))
    else:
        sides = {"triangle": 3, "hexagon": 6, "diamond": 4, "line": 2}.get(kind, 6)
        points = [(x + math.cos(angle + math.tau*i/sides - math.pi/2)*rx,
                   y + math.sin(angle + math.tau*i/sides - math.pi/2)*ry) for i in range(sides)]
        if kind == "line":
            draw.line(points, fill=color, width=max(3,int(size*.12)))
        else:
            draw.polygon(points, fill=color, outline=(245,250,255,230))


def _draw_gear(draw: ImageDraw.ImageDraw, x: int, y: int, size: int,
               color: tuple[int, int, int, int], t: float, spin: float) -> None:
    points = []
    teeth = 12
    angle = t * spin
    for i in range(teeth * 4):
        radius = size * (1.0 if i % 4 in (0, 1) else .78)
        a = angle + math.tau * i / (teeth * 4)
        points.append((x + math.cos(a)*radius, y + math.sin(a)*radius))
    draw.polygon(points, fill=color, outline=(245,250,255,230))
    hole = max(4, int(size*.22))
    draw.ellipse((x-hole,y-hole,x+hole,y+hole), fill=(10,25,42,255), outline=(245,250,255,220), width=2)


def _draw_bar_chart(draw: ImageDraw.ImageDraw, item: dict, x: int, y: int,
                    size: int, color: tuple[int, int, int, int], local: float,
                    width: int, height: int) -> None:
    values = item.get("values", [3, 5, 4, 8])
    if not isinstance(values, list) or not values or len(values) > 8:
        raise ValueError("bar_chart values must contain 1 to 8 numbers")
    nums = [float(v) for v in values]
    if any(not math.isfinite(v) or v < 0 for v in nums) or max(nums, default=0) <= 0:
        raise ValueError("bar_chart values must be finite, non-negative, and not all zero")
    chart_w, chart_h = size * 3.2, size * 2.2
    left, bottom = x-chart_w/2, y+chart_h/2
    draw.line((left,bottom,left+chart_w,bottom), fill=(220,235,245,220), width=3)
    gap = chart_w * .035
    bar_w = (chart_w - gap*(len(nums)+1)) / len(nums)
    max_value = max(nums)
    for i, value in enumerate(nums):
        bar_h = (chart_h*.88) * (value/max_value) * ease_out(local)
        bx = left + gap + i*(bar_w+gap)
        draw.rounded_rectangle((bx,bottom-bar_h,bx+bar_w,bottom), radius=max(2,int(bar_w*.12)),
                               fill=color, outline=(245,250,255,200), width=1)


def _draw_mountain(draw: ImageDraw.ImageDraw, item: dict, x: int, y: int,
                  size: int, width: int, height: int, t: float) -> None:
    """Layered mountain range with snow caps, rock faces and atmospheric depth."""
    base_y = min(height - 80, y + int(size * 1.55))
    peak_x = x
    peak_y = max(int(height * .18), y - int(size * 1.15))
    half = int(size * 1.55)
    # Distant ridges establish scale and depth before the hero peak.
    for offset, color, scale in ((-int(size*.95), (53, 83, 111, 255), .82),
                                  (int(size*1.05), (43, 72, 99, 255), .9)):
        px = peak_x + offset
        py = peak_y + int(size*.42)
        draw.polygon([(px-int(half*scale), base_y), (px, py),
                      (px+int(half*scale), base_y)], fill=color)
    left = (peak_x-half, base_y)
    right = (peak_x+half, base_y)
    summit = (peak_x, peak_y)
    draw.polygon([left, summit, right], fill=(91, 119, 145, 255))
    draw.polygon([left, summit, (peak_x-int(half*.08), base_y)],
                 fill=(119, 145, 165, 255))
    draw.polygon([summit, (peak_x+int(half*.08), base_y), right],
                 fill=(52, 78, 105, 255))
    snow = [(peak_x-int(size*.30), peak_y+int(size*.38)),
            (peak_x-int(size*.12), peak_y+int(size*.12)),
            summit, (peak_x+int(size*.18), peak_y+int(size*.28)),
            (peak_x+int(size*.08), peak_y+int(size*.48)),
            (peak_x-int(size*.03), peak_y+int(size*.35))]
    draw.polygon(snow, fill=(226, 239, 247, 255))
    # Ridge highlights make the mountain read as a solid landform, not a triangle.
    draw.line((peak_x-int(size*.72), peak_y+int(size*.95),
               peak_x-int(size*.18), peak_y+int(size*.48)),
              fill=(177, 199, 215, 210), width=max(2, width//360))
    draw.line((peak_x+int(size*.22), peak_y+int(size*.55),
               peak_x+int(size*.78), base_y-int(size*.15)),
              fill=(35, 58, 81, 220), width=max(2, width//360))


def _draw_person(draw: ImageDraw.ImageDraw, item: dict, x: int, y: int,
                 size: int, t: float, color: tuple[int, int, int, int],
                 width: int) -> None:
    """Draw a readable full-body hiker silhouette with backpack and animated stride."""
    stride = math.sin(t * 5.2) * size * .12
    head_r = max(7, int(size * .13))
    head_y = y - int(size * .72)
    draw.ellipse((x-head_r, head_y-head_r, x+head_r, head_y+head_r),
                 fill=(226, 185, 145, 255), outline=(35, 43, 54, 255), width=2)
    shoulder_y = y - int(size * .48)
    hip_y = y - int(size * .08)
    torso_w = max(12, int(size * .25))
    # Backpack behind the torso.
    draw.rounded_rectangle((x-torso_w-int(size*.12), shoulder_y+int(size*.04),
                            x-torso_w+int(size*.08), hip_y-int(size*.02)),
                           radius=max(4, int(size*.05)), fill=(35, 65, 82, 255),
                           outline=(180, 204, 216, 230), width=2)
    draw.line((x, shoulder_y, x, hip_y), fill=color, width=max(8, int(size*.22)))
    draw.line((x, shoulder_y+int(size*.08), x-int(size*.27), hip_y-int(size*.03)),
              fill=(31, 48, 63, 255), width=max(4, int(size*.07)))
    # Arms swing opposite to the legs.
    arm_swing = math.sin(t * 5.2 + math.pi) * size * .13
    draw.line((x, shoulder_y+int(size*.08), x-int(size*.25)+arm_swing,
               shoulder_y+int(size*.42)), fill=(226, 185, 145, 255),
              width=max(5, int(size*.075)))
    draw.line((x, shoulder_y+int(size*.08), x+int(size*.24)-arm_swing,
               shoulder_y+int(size*.38)), fill=(226, 185, 145, 255),
              width=max(5, int(size*.075)))
    # Alternating legs create a clear walking/climbing cycle.
    knee_y = hip_y + int(size*.27)
    foot_y = y
    draw.line((x, hip_y, x-int(size*.15)+stride, knee_y,
               x-int(size*.27)+stride, foot_y),
              fill=(31, 48, 63, 255), width=max(6, int(size*.09)), joint="curve")
    draw.line((x, hip_y, x+int(size*.15)-stride, knee_y,
               x+int(size*.28)-stride, foot_y-int(size*.04)),
              fill=(31, 48, 63, 255), width=max(6, int(size*.09)), joint="curve")
    draw.line((x-int(size*.34)+stride, foot_y, x-int(size*.17)+stride, foot_y),
              fill=(24, 31, 42, 255), width=max(5, int(size*.10)))
    draw.line((x+int(size*.20)-stride, foot_y-int(size*.04),
               x+int(size*.38)-stride, foot_y-int(size*.04)),
              fill=(24, 31, 42, 255), width=max(5, int(size*.10)))


def _draw_bridge(draw: ImageDraw.ImageDraw, item: dict, x: int, y: int,
                 size: int, width: int, height: int) -> None:
    """Suspension footbridge with deck, towers and cable geometry."""
    span = int(size * 2.8)
    deck_y = y + int(size * .42)
    left, right = x-span//2, x+span//2
    tower_h = int(size * 1.25)
    cable = (190, 205, 216, 255)
    draw.line((left, deck_y, right, deck_y), fill=(112, 76, 51, 255),
              width=max(8, int(size*.12)))
    for tx in (left+int(span*.18), right-int(span*.18)):
        draw.line((tx, deck_y, tx, deck_y-tower_h), fill=(166, 184, 195, 255),
                  width=max(6, int(size*.08)))
    draw.line((left, deck_y-tower_h, x, deck_y-int(tower_h*.35), right,
               deck_y-tower_h), fill=cable, width=max(3, width//300))
    for i in range(13):
        px = left + int(span*i/12)
        py = deck_y-tower_h + int((tower_h*.65)*abs((px-x)/(span/2)))
        draw.line((px, py, px, deck_y), fill=(173, 190, 201, 210), width=2)


def _draw_visual(draw: ImageDraw.ImageDraw, item: dict, t: float,
                 width: int, height: int, font: FontResolver,
                 scene_id: int) -> None:
    start = float(item.get("start", 0.0))
    duration = max(.15, float(item.get("duration", 1.0)))
    local = clamp((t - start) / duration)
    if t < start:
        return
    kind = str(item.get("type", "label")).lower()
    x, y = point(item, "x", .5, width), point(item, "y", .5, height)
    size = max(10, int(width * float(item.get("size", .08))))
    color = rgba(item.get("color", "#62D9A8"))
    motion = str(item.get("motion", "pop")).lower()
    # A stable per-object phase prevents a crowd of particles from moving in lockstep.
    phase = seeded(int(item.get("seed", scene_id * 97)), 13)
    if motion == "rise":
        y = int(y + (1.0 - ease_out(local)) * height * .14)
    elif motion == "float":
        y = int(y + (1.0 - ease_out(local)) * height * .10
                - wave(t, 4.8, phase) * height * .012)
        x += int(wave(t, 6.2, phase + .31) * width * .008)
    elif motion == "slide":
        x = int(x - (1.0 - ease_out(local)) * width * .2)
    elif motion == "pulse":
        size = int(size * (1 + .045 * wave(t, 1.55, phase)))
    elif motion == "orbit":
        x += int(math.cos(t * 1.5 + phase * math.tau) * width * .035)
        y += int(math.sin(t * 1.5 + phase * math.tau) * height * .025)
    elif motion == "pop":
        size = max(1, int(size * (.35 + .65 * spring(local, 10.0, 10.0))))
    elif motion == "grow":
        size = max(1, int(size * (.12 + .88 * ease_out(local))))
    elif motion == "breathe":
        size = max(1, int(size * (1 + .025 * wave(t, 3.6, phase))))
    elif motion == "sway":
        x += int(math.sin(t * 1.7 + phase * math.tau) * width * .012)
    elif motion == "drift":
        x += int(wave(t, 7.0, phase) * width * .018)
        y += int(wave(t, 8.5, phase + .27) * height * .012)
    elif motion == "fall":
        y += int(height * .28 * local * local)
    elif motion == "spring":
        size = max(1, int(size * (.45 + .55 * spring(local, 7.0, 13.0))))

    if kind == "mountain":
        _draw_mountain(draw, item, x, y, size, width, height, t)
    elif kind == "person":
        _draw_person(draw, item, x, y, size, t, color, width)
    elif kind == "bridge":
        _draw_bridge(draw, item, x, y, size, width, height)
    elif kind == "sun":
        _draw_sun(draw, item, local, t, width, height)
    elif kind == "plant":
        _draw_plant(draw, item, local, t, width, height)
    elif kind == "leaf":
        _draw_leaf(draw, x, y, size*1.65, math.sin(t)*.12, color)
        draw.line((x-size*.65, y+size*.3, x+size*.65, y-size*.3),
                  fill=(218, 255, 197, 220), width=2)
    elif kind == "droplet":
        _draw_droplet(draw, x, y, size//2, color)
    elif kind in {"bubble", "co2", "oxygen"}:
        label = item.get("label") or {"co2": "CO₂", "oxygen": "O₂"}.get(kind)
        _draw_bubble(draw, x, y, int(size*.62), color, label, font, scene_id)
    elif kind == "glucose":
        r = size * .62
        pts = [(x + math.cos(math.pi/3*i-math.pi/6)*r,
                y + math.sin(math.pi/3*i-math.pi/6)*r) for i in range(6)]
        draw.polygon(pts, fill=(255, 194, 83, 255), outline=(255, 232, 170, 255))
        molecule_label = str(item.get("label", "C₆H₁₂O₆"))
        molecule_font = _font(max(12, int(width*.018)), True)
        molecule_font.draw(draw, (x, y), molecule_label, scene_id,
                           fill=(42, 37, 25, 255), anchor="mm")
    elif kind == "chloroplast":
        _draw_chloroplast(draw, x, y, width, height, local)
    elif kind == "arrow":
        _draw_arrow(draw, item, local, width, height)
    elif kind == "molecule":
        _draw_molecule(draw, x, y, size, t, font, scene_id, item.get("label"))
    elif kind == "particle":
        radius = max(2, int(size * (.35 + .12*math.sin(t*5))))
        draw.ellipse((x-radius, y-radius, x+radius, y+radius), fill=color)
    elif kind == "shape":
        _draw_generic_shape(draw, item, x, y, size, color, t)
    elif kind == "gear":
        _draw_gear(draw, x, y, size, color, t, float(item.get("spin", 1.0)))
    elif kind == "bar_chart":
        _draw_bar_chart(draw, item, x, y, size, color, local, width, height)
    elif kind == "label":
        text = str(item.get("label") or item.get("text") or "")
        if text:
            pad = int(width*.025)
            bb = draw.textbbox((0, 0), text, font=font.fonts[0][3])
            tw, th = bb[2] - bb[0], bb[3] - bb[1]
            box = (x-tw//2-pad, y-th//2-pad, x+tw//2+pad, y+th//2+pad)
            draw.rounded_rectangle(box, radius=int(width*.018),
                                   fill=(10, 25, 42, int(220*ease_out(local))),
                                   outline=(color[0], color[1], color[2], 220), width=2)
            font.draw(draw, (x, y), text, scene_id, fill=(245, 250, 255, 255), anchor="mm")


def _draw_callouts(draw: ImageDraw.ImageDraw, callouts: list[dict],
                   t: float, width: int, height: int, font: FontResolver,
                   scene_id: int) -> None:
    for item in callouts:
        start = float(item.get("start", 0))
        end = float(item.get("end", start + 2))
        if not start <= t <= end:
            continue
        full_text = str(item.get("text", "")).strip()
        if not full_text:
            continue
        progress = clamp((t-start)/.32)
        visible = max(1, min(len(full_text), int(len(full_text)*ease_out(progress))))
        text = full_text[:visible]
        x, y = point(item, "x", .5, width), point(item, "y", .88, height)
        # Use the font resolver's width-aware wrapping so the caption stays inside
        # the lower safe area on 720p and 1080p exports.
        lines = font.wrap(draw, text, int(width*.78), scene_id)
        if len(lines) > 2:
            lines = lines[:2]
            lines[-1] = lines[-1].rstrip() + "…"
        line_height = max(18, int(font.size * 1.35))
        tw = max((font.measure(draw, line, scene_id) for line in lines), default=0)
        th = len(lines) * line_height
        box_pad_x, box_pad_y = int(width*.03), int(height*.012)
        rect = (x-tw/2-box_pad_x, y-th/2-box_pad_y,
                x+tw/2+box_pad_x, y+th/2+box_pad_y)
        draw.rounded_rectangle(rect, radius=int(width*.025),
                               fill=(6, 17, 31, 225), outline=(102, 218, 205, 210), width=2)
        font.draw(draw, (x, y), "\n".join(lines), scene_id,
                  fill=(247, 250, 252, 255), anchor="mm", spacing=int(font.size*.18))


@lru_cache(maxsize=4)
def _background(width: int, height: int) -> Image.Image:
    # Build the gradient once per render size; per-frame pixel loops are too costly.
    strip = Image.new("RGB", (1, height))
    pixels = strip.load()
    for y in range(height):
        f = y / max(1, height-1)
        c1, c2 = (7, 15, 29), (13, 38, 48)
        pixels[0, y] = tuple(int(c1[i]*(1-f)+c2[i]*f) for i in range(3))
    return strip.resize((width, height))


def _camera_adjusted_visual(scene: dict, visual: dict, t: float) -> dict:
    """Apply a deterministic scene camera to one world-space visual."""
    camera = scene.get("camera")
    if not camera: return visual
    if not isinstance(camera, dict): raise ValueError("scene.camera must be an object")
    start, duration = float(camera.get("start", 0)), float(camera.get("duration", 1))
    if not math.isfinite(start) or not math.isfinite(duration) or duration <= 0: raise ValueError("invalid scene.camera timing")
    source, target = camera.get("from", {}), camera.get("to", {})
    if not isinstance(source, dict) or not isinstance(target, dict): raise ValueError("scene.camera from/to must be objects")
    p=clamp((t-start)/duration); p=p*p*(3-2*p)
    def read(obj,key,default,low,high):
        value=float(obj.get(key,default))
        if not math.isfinite(value) or not low <= value <= high: raise ValueError(f"scene.camera {key} out of range")
        return value
    x0,x1=read(source,"x",0,-.5,.5),read(target,"x",0,-.5,.5)
    y0,y1=read(source,"y",0,-.5,.5),read(target,"y",0,-.5,.5)
    z0,z1=read(source,"zoom",1,.5,2),read(target,"zoom",1,.5,2)
    cx,cy,zoom=x0+(x1-x0)*p,y0+(y1-y0)*p,z0+(z1-z0)*p
    depth=float(visual.get("depth",1))
    if not math.isfinite(depth) or not 1 <= depth <= 5: raise ValueError("visual.depth must be between 1 and 5")
    factor=1/depth; result=dict(visual)
    result["x"]=.5+(float(visual.get("x",.5))-.5-cx*factor)*(zoom**factor)
    result["y"]=.5+(float(visual.get("y",.5))-.5-cy*factor)*(zoom**factor)
    if "size" in visual: result["size"]=float(visual["size"])*(zoom**factor)
    return result

def render_frame(scene: dict, t: float, duration: float, width: int,
                 height: int, scene_id: int) -> Image.Image:
    base = _background(width, height).copy()
    overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay, "RGBA")
    glow_x = int(width*(.78 + .05*math.sin(t*.5)))
    glow_y = int(height*(.24 + .035*math.cos(t*.7)))
    glow_r = int(width*.34)
    draw.ellipse((glow_x-glow_r, glow_y-glow_r, glow_x+glow_r, glow_y+glow_r),
                 fill=(42, 149, 133, 22))
    visual_font = _font(max(15, int(width*.026)), True)
    title_font = _font(max(24, int(width*.064)), True)
    subtitle_font = _font(max(16, int(width*.032)), False)
    title = str(scene.get("title") or "").strip()
    for visual in sorted(scene.get("visuals", []), key=lambda v: float(v.get("start", 0))):
        camera_visual = _camera_adjusted_visual(scene, visual, t)
        _draw_visual(draw, camera_visual, t, width, height, visual_font, scene_id)
    _draw_callouts(draw, scene.get("callouts", []), t, width, height, subtitle_font, scene_id)
    # Reserve a clean title band above the moving objects; title is composited last
    # so the sun glow or any other visual layer cannot obscure the headline.
    title_progress = ease_out(t/.45)
    if title and title_progress > 0:
        slide = int((1-title_progress)*width*.16)
        title_lines = title_font.wrap(draw, title, int(width*.84), scene_id)
        title_font.draw(draw, (int(width*.08)-slide, int(height*.065)), "\n".join(title_lines[:2]),
                        scene_id, fill=(246, 250, 252, 255), spacing=int(width*.010))

    return Image.alpha_composite(base.convert("RGBA"), overlay).convert("RGB")


def render_animated_clip(scene: dict, out_path: Path, width: int, height: int,
                         duration: float, fps: int = 30, scene_id: int = 1) -> None:
    """Render a scene's animated visual layers to H.264 using a raw-frame pipe."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fade_out_start = max(0.0, duration - .28)
    command = [
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{width}x{height}",
        "-r", str(fps), "-i", "-", "-an",
        "-vf", f"fade=t=in:st=0:d=0.28,fade=t=out:st={fade_out_start:.3f}:d=0.28",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast",
        "-crf", "20", "-movflags", "+faststart", str(out_path),
    ]
    process = subprocess.Popen(command, stdin=subprocess.PIPE,
                               stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    assert process.stdin is not None
    frame_count = max(1, int(math.ceil(duration * fps)))
    try:
        for frame_index in range(frame_count):
            timestamp = frame_index / fps
            frame = render_frame(scene, timestamp, duration, width, height, scene_id)
            process.stdin.write(frame.tobytes())
        process.stdin.close()
        error = process.stderr.read().decode("utf-8", errors="replace") if process.stderr else ""
        code = process.wait()
        if code != 0:
            raise RuntimeError(f"FFmpeg animation encode failed: {error[-1200:]}")
    except Exception:
        if process.poll() is None:
            process.kill()
        process.wait()
        raise
    if not out_path.exists() or out_path.stat().st_size < 1024:
        raise RuntimeError(f"Animation clip missing or too small: {out_path}")
