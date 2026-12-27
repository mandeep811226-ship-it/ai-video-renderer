import json
import re
import time
import unicodedata
from pathlib import Path
from PIL import Image, ImageDraw
from scripts.typography import FontResolver, MISSING_GLYPHS
from scripts.universal_scene import render_universal_scene, validate_universal_scene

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


def wrap_text(draw: ImageDraw.ImageDraw, text: str, resolver: FontResolver, max_width: int, scene_id: int = 0) -> list[str]:
    return resolver.wrap(draw, text, max_width, scene_id)


def validate_job(job: dict) -> list[dict]:
    if not isinstance(job, dict):
        raise ValueError("Job must be a JSON object")
    scenes = job.get("scenes")
    if not isinstance(scenes, list) or not scenes:
        raise ValueError("Job must contain a non-empty scenes list")
    if len(scenes) > 60:
        raise ValueError("Job exceeds the 60-scene safety limit")
    seen = set()
    for index, scene in enumerate(scenes):
        if not isinstance(scene, dict):
            raise ValueError(f"Scene {index + 1} must be an object")
        if scene.get("schema_version") is not None:
            validate_universal_scene(scene)
            continue
        sid = scene.get("id", index + 1)
        if isinstance(sid, bool) or not isinstance(sid, int) or sid < 1 or sid > 9999:
            raise ValueError(f"Scene {index + 1} has an invalid id")
        if sid in seen:
            raise ValueError(f"Duplicate scene id: {sid}")
        seen.add(sid)
        duration = scene.get("duration_sec", 4)
        if isinstance(duration, bool) or not isinstance(duration, (int, float)) or not 2.5 <= duration <= 60:
            raise ValueError(f"Scene {sid} duration must be between 2.5 and 60 seconds")
        bullets = scene.get("bullets", [])
        if not isinstance(bullets, list) or any(not isinstance(item, (str, int, float)) for item in bullets):
            raise ValueError(f"Scene {sid} bullets must be a list of text values")
        template = str(scene.get("template") or "hook_card").strip().lower()
        if template not in {"hook_card", "bullet_list", "diagram_card", "comparison"}:
            raise ValueError(f"Scene {sid} has unsupported template: {template}")

        # Optional time-based visual choreography. Legacy text-card scenes remain valid.
        from scripts.motion_engine import SUPPORTED_VISUALS, SUPPORTED_MOTIONS
        visuals = scene.get("visuals", [])
        if not isinstance(visuals, list) or len(visuals) > 24:
            raise ValueError(f"Scene {sid} visuals must be a list containing at most 24 objects")
        for visual_index, visual in enumerate(visuals):
            if not isinstance(visual, dict):
                raise ValueError(f"Scene {sid} visual {visual_index + 1} must be an object")
            visual_type = str(visual.get("type", "")).lower()
            if visual_type not in SUPPORTED_VISUALS:
                raise ValueError(f"Scene {sid} has unsupported visual type: {visual_type}")
            if visual_type == "shape":
                from scripts.motion_engine import SUPPORTED_SHAPES
                shape = str(visual.get("shape", "circle")).lower()
                if shape not in SUPPORTED_SHAPES:
                    raise ValueError(f"Scene {sid} visual {visual_index + 1} has unsupported shape: {shape}")
            if visual_type == "bar_chart":
                values = visual.get("values", [3, 5, 4, 8])
                if not isinstance(values, list) or not values or len(values) > 8:
                    raise ValueError(f"Scene {sid} visual {visual_index + 1} bar_chart values must contain 1 to 8 numbers")
                if any(isinstance(v, bool) or not isinstance(v, (int, float)) or v < 0 for v in values) or max(values, default=0) <= 0:
                    raise ValueError(f"Scene {sid} visual {visual_index + 1} bar_chart values must be non-negative and not all zero")
            motion = str(visual.get("motion", "pop")).lower()
            if motion not in SUPPORTED_MOTIONS:
                raise ValueError(f"Scene {sid} visual {visual_index + 1} has unsupported motion: {motion}")
            if "seed" in visual and (isinstance(visual["seed"], bool) or not isinstance(visual["seed"], int)):
                raise ValueError(f"Scene {sid} visual {visual_index + 1} seed must be an integer")
            for coordinate in ("x", "y", "x2", "y2"):
                if coordinate in visual:
                    value = visual[coordinate]
                    if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 <= value <= 1:
                        raise ValueError(f"Scene {sid} visual {visual_index + 1} {coordinate} must be between 0 and 1")
            for timing in ("start", "duration"):
                if timing in visual:
                    value = visual[timing]
                    if isinstance(value, bool) or not isinstance(value, (int, float)) or value < 0:
                        raise ValueError(f"Scene {sid} visual {visual_index + 1} {timing} must be non-negative")
            if float(visual.get("start", 0)) >= float(duration):
                raise ValueError(f"Scene {sid} visual {visual_index + 1} starts after the scene ends")

        callouts = scene.get("callouts", [])
        if not isinstance(callouts, list) or len(callouts) > 12:
            raise ValueError(f"Scene {sid} callouts must be a list containing at most 12 captions")
        for callout_index, callout in enumerate(callouts):
            if not isinstance(callout, dict) or not str(callout.get("text", "")).strip():
                raise ValueError(f"Scene {sid} callout {callout_index + 1} needs a text value")
            start = callout.get("start", 0)
            end = callout.get("end", float(start) + 2)
            if any(isinstance(v, bool) or not isinstance(v, (int, float)) for v in (start, end)) or start < 0 or end <= start or start >= float(duration):
                raise ValueError(f"Scene {sid} callout {callout_index + 1} has invalid timing")
            for coordinate in ("x", "y"):
                if coordinate in callout and (isinstance(callout[coordinate], bool) or not isinstance(callout[coordinate], (int, float)) or not 0 <= callout[coordinate] <= 1):
                    raise ValueError(f"Scene {sid} callout {callout_index + 1} {coordinate} must be between 0 and 1")
    theme = job.get("theme") or {}
    if not isinstance(theme, dict):
        raise ValueError("Job theme must be an object")
    accent = str(theme.get("accent") or "#38BDF8")
    if not re.fullmatch(r"#[0-9A-Fa-f]{6}", accent):
        raise ValueError("Theme accent must be a six-digit hex colour")
    return scenes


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


def render_scene(scene, out_path, width, height, index):
    if scene.get("schema_version") is not None:
        render_universal_scene(scene, width, height, out_path,
                               font_resolver=lambda size, bold: FontResolver(size, bold))
        return
    scene_id = int(scene.get("id", index + 1))
    accent = str(scene.get("_theme", {}).get("accent") or "#38BDF8")
    if not re.fullmatch(r"#[0-9A-Fa-f]{6}", accent):
        accent = "#38BDF8"
    image = draw_background(width, height)
    draw = ImageDraw.Draw(image, "RGBA")
    margin = int(width * .09)
    title = sanitize_text(scene.get("title") or scene.get("caption") or "Key idea")
    bullets = [sanitize_text(item) for item in (scene.get("bullets") or [])]
    bullets = [item for item in bullets if item]
    template = str(scene.get("template") or "hook_card").strip().lower()
    title_font = FontResolver(int(width * (.075 if template == "hook_card" else .062)), True)
    body_font = FontResolver(int(width * .039), False)
    small_font = FontResolver(int(width * .026), True)

    draw.rounded_rectangle((margin, int(height*.075), margin+int(width*.17), int(height*.083)), radius=8, fill=accent)
    small_font.draw(draw, (margin, int(height*.105)), f"IDEA {scene_id:02d}", scene_id, fill=(160,190,215,255))
    title_y = int(height*.20)
    title_lines = title_font.wrap(draw, title, int(width*.82), scene_id)
    title_line_height = int(width * .095)
    max_title_lines = 3
    if len(title_lines) > max_title_lines:
        title_lines = title_lines[:max_title_lines]
        title_lines[-1] = title_lines[-1].rstrip() + "…"
    title_font.draw(draw, (margin,title_y), "\n".join(title_lines), scene_id, fill=(248,250,252,255), spacing=int(width*.018))
    content_top = title_y + len(title_lines)*title_line_height + int(height*.045)
    card_bottom = int(height*.88)
    if content_top >= card_bottom - int(height * .12):
        raise ValueError("Title leaves insufficient room for scene content")
    draw.rounded_rectangle((margin,content_top,width-margin,card_bottom), radius=int(width*.035),
                           fill=(12,25,43,220), outline=(90,150,185,75), width=2)

    if template == "diagram_card":
        labels = bullets[:3] or ["Input","Process","Result"]
        node_w,node_h,gap = int(width*.68),int(height*.105),int(height*.045)
        total_h = len(labels)*node_h + max(0,len(labels)-1)*gap
        y = content_top + max(24,(card_bottom-content_top-total_h)//2)
        for i,label in enumerate(labels):
            x=(width-node_w)//2
            draw.rounded_rectangle((x,y,x+node_w,y+node_h),radius=22,fill=(24,53,77,255),outline=accent,width=3)
            resolver=FontResolver(int(width*.039),False)
            lines=resolver.wrap(draw,label,node_w-42,scene_id)
            max_node_lines = 2
            if len(lines) > max_node_lines:
                lines = lines[:max_node_lines]
                lines[-1] = lines[-1].rstrip() + "…"
            resolver.draw(draw,(width//2,y+(node_h-len(lines)*int(width*.052))//2),"\n".join(lines),
                          scene_id,fill=(245,249,252,255),anchor="ma",spacing=5,align="center")
            if i<len(labels)-1:
                cx=width//2
                draw.line((cx,y+node_h+4,cx,y+node_h+gap-8),fill=accent,width=5)
                draw.polygon([(cx-10,y+node_h+gap-18),(cx+10,y+node_h+gap-18),(cx,y+node_h+gap-4)],fill=accent)
            y += node_h+gap
    elif template in {"bullet_list","comparison"}:
        items=bullets[:5] or ["A clear idea","A practical next step"]
        if template=="comparison" and len(items)<2:
            items=["Before: old approach","After: improved approach"]
        available_h = card_bottom - content_top - int(height * .09)
        row_h = available_h // len(items)
        if row_h < int(height * .075):
            raise ValueError("Too many bullet rows for the available card height")
        y=content_top+int(height*.045)
        for item in items:
            draw.ellipse((margin+24,y+10,margin+48,y+34),fill=accent)
            lines=body_font.wrap(draw,item,int(width*.68),scene_id)
            line_h = int(width * .052)
            max_lines = max(1, (row_h - 12) // line_h)
            if len(lines) > max_lines:
                lines = lines[:max_lines]
                lines[-1] = lines[-1].rstrip() + "…"
            body_font.draw(draw,(margin+75,y),"\n".join(lines),scene_id,fill=(235,242,248,255),spacing=8)
            y += row_h
    else:
        small_font.draw(draw,(margin+30,content_top+int(height*.09)),"REMEMBER THIS",scene_id,fill=accent)
        lines=body_font.wrap(draw,title,int(width*.72),scene_id)
        if len(lines) > 4:
            lines = lines[:4]
            lines[-1] = lines[-1].rstrip() + "…"
        body_font.draw(draw,(margin+30,content_top+int(height*.16)),"\n".join(lines),scene_id,fill=(235,242,248,255),spacing=10)
    small_font.draw(draw,(margin,int(height*.93)),"AI VIDEO STUDIO",scene_id,fill=(145,165,185,220))
    image.save(out_path,quality=94)

def main() -> None:
    pipeline_started = time.perf_counter()
    stage_timings: list[dict] = []
    job = json.loads(JOB_PATH.read_text(encoding="utf-8"))
    validation_started = time.perf_counter()
    width, height = quality_size(job)
    scenes = validate_job(job)
    stage_timings.append({"stage": "job_validation", "duration_sec": round(time.perf_counter() - validation_started, 3)})

    fallback_scenes: list[int] = []
    warnings: list[str] = []
    MISSING_GLYPHS.clear()
    for index, scene in enumerate(scenes):
        sid = int(scene.get("id", index + 1))
        out_path = IMG_DIR / f"scene_{sid:02d}.jpg"
        scene["_theme"] = job.get("theme", {})
        scene_started = time.perf_counter()
        try:
            if scene.get("schema_version") is None:
                template = str(scene.get("template") or "hook_card").strip().lower()
                if template not in {"hook_card", "bullet_list", "diagram_card", "comparison"}:
                    raise ValueError(f"Unsupported template: {template}")
            render_scene(scene, out_path, width, height, index)
        except Exception as exc:
            fallback_scenes.append(sid)
            warnings.append(f"Scene {sid} used fallback card: {exc}")
            fallback_scene = {"id": sid, "template": "hook_card", "title": "Scene could not be rendered", "bullets": [], "_theme": {"accent": "#38BDF8"}}
            render_scene(fallback_scene, out_path, width, height, index)
        stage_timings.append({"stage": "scene_card_render", "scene_id": sid, "duration_sec": round(time.perf_counter() - scene_started, 3)})

    STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    STATE_PATH.write_text(json.dumps({"warnings": warnings, "fallback_scenes": fallback_scenes, "missing_glyphs": MISSING_GLYPHS}, indent=2, ensure_ascii=False), encoding="utf-8")
    IMG_DIR.parent.mkdir(parents=True, exist_ok=True)
    timing_report = {
        "schema_version": 1,
        "stage": "image_generation",
        "total_duration_sec": round(time.perf_counter() - pipeline_started, 3),
        "scene_count": len(scenes),
        "stages": stage_timings,
    }
    (IMG_DIR.parent / "image_generation_timings.json").write_text(
        json.dumps(timing_report, indent=2), encoding="utf-8"
    )
    print(f"Image generation timing: {timing_report['total_duration_sec']:.3f}s")
    print(f"Rendered {len(scenes)} scene cards at {width}x{height}; fallbacks={fallback_scenes}")


if __name__ == "__main__":
    main()
