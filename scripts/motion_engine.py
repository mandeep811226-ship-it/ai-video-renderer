"""Time-based vector animation engine for educational short videos.

Frames are a pure function of scene data and timestamp. Visual elements enter,
move and exit independently; captions reveal on a separate timeline. The
implementation is native Python/Pillow + FFmpeg so it runs in the existing
GitHub Actions renderer without a browser or a video-generation API.
"""
from __future__ import annotations

import math
import subprocess
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw
from scripts.typography import FontResolver

SUPPORTED_VISUALS = {
    "sun", "plant", "leaf", "droplet", "bubble", "co2", "oxygen",
    "glucose", "chloroplast", "arrow", "molecule", "particle", "label",
}


def clamp(value: float, low: float = 0.0, high: float = 1.0) -> float:
    return max(low, min(high, value))


def ease_out(value: float) -> float:
    t = clamp(value)
    return 1.0 - (1.0 - t) ** 3


def smooth(value: float) -> float:
    t = clamp(value)
    return t * t * (3.0 - 2.0 * t)


def rgba(hex_color: str, alpha: int = 255) -> tuple[int, int, int, int]:
    raw = str(hex_color or "#FFFFFF").lstrip("#")
    if len(raw) != 6:
        raw = "FFFFFF"
    try:
        return (int(raw[0:2], 16), int(raw[2:4], 16), int(raw[4:6], 16), alpha)
    except ValueError:
        return (255, 255, 255, alpha)


def point(item: dict[str, Any], key: str, default: float, extent: int) -> int:
    value = float(item.get(key, default))
    return int(clamp(value) * extent)


def _draw_leaf(draw: ImageDraw.ImageDraw, cx: float, cy: float, size: float,
               angle: float, fill: tuple[int, int, int, int]) -> None:
    # A tapered, vector-like leaf with a visible midrib.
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
    # Curved stem as a sequence of connected segments.
    pts = []
    for i in range(18):
        p = i / 17
        yy = base_y - (base_y - top_y) * p
        xx = x + math.sin(p * 2.2 + t * .8) * width * .012 * p
        pts.append((xx, yy))
    draw.line(pts, fill=(22, 92, 62, 255), width=stem_width + 5)
    draw.line(pts, fill=stem_color, width=stem_width)
    # Leaves unfold one after another as the stem grows.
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
    # New shoot at the top.
    if growth > .82:
        tip_r = width * .017 * clamp((growth - .82) / .18)
        draw.ellipse((x-tip_r, top_y-tip_r, x+tip_r, top_y+tip_r),
                     fill=(159, 224, 106, 255))


def _draw_droplet(draw: ImageDraw.ImageDraw, cx: float, cy: float, radius: int,
                  color: tuple[int, int, int, int]) -> None:
    # Rounded droplet silhouette, not an emoji/font glyph.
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
                      width: int, height: int, font: FontResolver, scene_id: int,
                      local: float) -> None:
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
    drift = (1.0 - ease_out(local)) * .12
    if motion in {"rise", "float"}:
        y = int(y + (1.0 - ease_out(local)) * height * .14 - math.sin(t*2.2) * height*.018)
    elif motion == "slide":
        x = int(x - (1.0 - ease_out(local)) * width * .2)
    elif motion == "pulse":
        size = int(size * (1 + .09 * math.sin(t * 4.0)))
    elif motion == "orbit":
        x += int(math.cos(t*1.5) * width*.035)
        y += int(math.sin(t*1.5) * height*.025)

    if kind == "sun":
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
        bubble_color = color
        if kind == "co2":
            bubble_color = rgba(item.get("color", "#55BFE8"))
        elif kind == "oxygen":
            bubble_color = rgba(item.get("color", "#A7D9FF"))
        _draw_bubble(draw, x, y, int(size*.62), bubble_color, label, font, scene_id)
    elif kind == "glucose":
        r = size * .62
        pts = [(x + math.cos(math.pi/3*i-math.pi/6)*r,
                y + math.sin(math.pi/3*i-math.pi/6)*r) for i in range(6)]
        draw.polygon(pts, fill=(255, 194, 83, 255), outline=(255, 232, 170, 255))
        font.draw(draw, (x, y), item.get("label", "C₆H₁₂O₆"), scene_id,
                  fill=(42, 37, 25, 255), anchor="mm")
    elif kind == "chloroplast":
        _draw_chloroplast(draw, x, y, width, height, font, scene_id, local)
    elif kind == "arrow":
        _draw_arrow(draw, item, local, width, height)
    elif kind == "molecule":
        _draw_molecule(draw, x, y, size, t, font, scene_id, item.get("label"))
    elif kind == "particle":
        radius = max(2, int(size * (.35 + .12*math.sin(t*5))))
        draw.ellipse((x-radius, y-radius, x+radius, y+radius), fill=color)
    elif kind == "label":
        text = str(item.get("label") or item.get("text") or "")
        if text:
            pad = int(width*.025)
            bb = draw.textbbox((0, 0), text, font=font.fonts[0][3])
            tw = bb[2] - bb[0]
            th = bb[3] - bb[1]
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
        text = str(item.get("text", "")).strip()
        if not text:
            continue
        progress = clamp((t-start)/.28)
        visible = max(1, min(len(text), int(len(text)*ease_out(progress))))
        text = text[:visible]
        x, y = point(item, "x", .5, width), point(item, "y", .88, height)
        box_pad = int(width*.035)
        bb = draw.textbbox((0, 0), text, font=font.fonts[0][3])
        tw, th = bb[2]-bb[0], bb[3]-bb[1]
        # Keep captions inside the safe margins.
        max_w = int(width*.84)
        if tw > max_w:
            text = text[:max(8, int(len(text)*max_w/tw)-1)] + "…"
            bb = draw.textbbox((0, 0), text, font=font.fonts[0][3])
            tw, th = bb[2]-bb[0], bb[3]-bb[1]
        rect = (x-tw//2-box_pad, y-th//2-box_pad*.55,
                x+tw//2+box_pad, y+th//2+box_pad*.55)
        draw.rounded_rectangle(rect, radius=int(width*.025),
                               fill=(6, 17, 31, 225), outline=(102, 218, 205, 210), width=2)
        font.draw(draw, (x, y), text, scene_id, fill=(247, 250, 252, 255), anchor="mm")


def render_frame(scene: dict, t: float, duration: float, width: int,
                 height: int, scene_id: int) -> Image.Image:
    # Premium science-explainer palette with a subtle moving ambient glow.
    base = Image.new("RGB", (width, height))
    px = base.load()
    for y in range(height):
        f = y / max(1, height-1)
        c1, c2 = (7, 15, 29), (13, 38, 48)
        color = tuple(int(c1[i]*(1-f)+c2[i]*f) for i in range(3))
        for x in range(width):
            px[x, y] = color
    overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay, "RGBA")
    # Ambient halo shifts slowly; this keeps the hold frames visually alive.
    glow_x = int(width*(.78 + .05*math.sin(t*.5)))
    glow_y = int(height*(.24 + .035*math.cos(t*.7)))
    glow_r = int(width*.34)
    draw.ellipse((glow_x-glow_r, glow_y-glow_r, glow_x+glow_r, glow_y+glow_r),
                 fill=(42, 149, 133, 22))
    # Subtle ground plane for plant/root scenes.
    ground_y = int(height*.84)
    draw.line((0, ground_y, width, ground_y), fill=(76, 135, 112, 100), width=2)
    for i in range(13):
        xx = (i/12)*width
        draw.line((xx, ground_y, xx+width*.014, ground_y+height*.025),
                  fill=(63, 110, 87, 90), width=2)

    # Motion objects are drawn in order so foreground elements can cover paths.
    visual_font = FontResolver(max(15, int(width*.026)), True)
    title_font = FontResolver(max(24, int(width*.064)), True)
    subtitle_font = FontResolver(max(16, int(width*.032)), False)
    title = str(scene.get("title") or "").strip()
    title_progress = ease_out(t/.45)
    if title and title_progress > 0:
        slide = int((1-title_progress)*width*.16)
        title_font.draw(draw, (int(width*.08)-slide, int(height*.105)), title,
                        scene_id, fill=(246, 250, 252, 255))
    for visual in sorted(scene.get("visuals", []), key=lambda v: float(v.get("start", 0))):
        _draw_visual(draw, visual, t, width, height, visual_font, scene_id)
    _draw_callouts(draw, scene.get("callouts", []), t, width, height, subtitle_font, scene_id)

    # A restrained progress line communicates timing without a PowerPoint step bar.
    progress = clamp(t/max(.01, duration))
    bar_y = int(height*.965)
    draw.rounded_rectangle((int(width*.08), bar_y, int(width*.92), bar_y+5),
                           radius=3, fill=(73, 100, 112, 110))
    draw.rounded_rectangle((int(width*.08), bar_y, int(width*(.08+.84*progress)), bar_y+5),
                           radius=3, fill=(92, 219, 202, 235))
    return Image.alpha_composite(base.convert("RGBA"), overlay).convert("RGB")


def render_animated_clip(scene: dict, out_path: Path, width: int, height: int,
                         duration: float, fps: int = 24, scene_id: int = 1) -> None:
    """Render a scene's animated visual layers to H.264 using a raw-frame pipe."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    command = [
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{width}x{height}",
        "-r", str(fps), "-i", "-", "-an",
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
