#!/usr/bin/env python3
"""Deterministic Pillow + FFmpeg A3 baseline renderer.

Usage: python3 python_baseline.py --scene <mountain|forest|engine> --brief <json> --out <mp4> --run <1..3>
This intentionally remains a simple 2D baseline; it must not be mistaken for a 3D-quality candidate.
"""
from __future__ import annotations
import argparse, hashlib, json, math, os, subprocess, tempfile, time
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, FRAMES = 720, 1280, 30, 300
SEED = 481516

def font(size: int):
    for candidate in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"):
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default()

def render(scene: str, t: float, brief: dict) -> Image.Image:
    im = Image.new("RGB", (W, H), (19, 32, 48)); d = ImageDraw.Draw(im, "RGBA")
    title = str(brief.get("learning_objective") or scene.replace("_", " ").upper())[:70]
    sub = str((brief.get("narration") or {}).get("text") or "")[:110]
    if scene == "mountain":
        im = Image.new("RGB", (W,H), (142,181,202)); d = ImageDraw.Draw(im, "RGBA")
        d.polygon([(0,790),(160,300),(330,680),(490,230),(720,760),(720,1280),(0,1280)], fill=(63,86,101))
        d.polygon([(365,510),(490,230),(610,590),(510,520),(470,560)], fill=(232,239,239))
        d.polygon([(0,920),(220,730),(470,910),(720,740),(720,1280),(0,1280)], fill=(78,91,87))
        d.line([(120,1100),(250,940),(390,840),(520,700)], fill=(213,185,140), width=18)
        x=250+int(100*t/10); y=880-int(110*t/10)+int(10*math.sin(t*2))
        d.ellipse((x-22,y-82,x+22,y-38),fill=(196,137,103)); d.rounded_rectangle((x-30,y-42,x+30,y+42),radius=12,fill=(210,82,48))
        d.line((x-12,y+30,x-55,y+90),fill=(35,53,72),width=20); d.line((x+12,y+30,x+50,y+86),fill=(35,53,72),width=20)
        d.line((x-22,y-18,x-75,y-70),fill=(210,82,48),width=14); d.line((x+22,y-18,x+65,y-78),fill=(210,82,48),width=14)
    elif scene == "forest":
        im = Image.new("RGB",(W,H),(151,181,189)); d=ImageDraw.Draw(im,"RGBA")
        d.polygon([(0,650),(130,370),(260,610),(420,300),(580,600),(720,360),(720,850),(0,850)],fill=(91,119,125))
        d.rectangle((0,780,W,H),fill=(45,75,55))
        for i in range(22):
            x=(i*97)%760-20; depth=(i%4); y=760-depth*65; h=240+depth*55
            sway=math.sin(t*1.3+i)*10
            d.line((x,y,x+sway,y-h),fill=(78,57,39),width=18-depth*2)
            for k in range(3):
                cy=y-h+k*48
                d.ellipse((x-75+sway,cy-65,x+75+sway,cy+65),fill=(39+depth*5,82+depth*7,55,245))
        for i in range(10):
            x=(i*83)%720; d.line((x,1180,x-25,1080),fill=(80,133,76),width=8)
    else:
        # Clearly labelled 2D process schematic; Manim/Three.js remain stronger 3D candidates.
        d.rectangle((0,0,W,H),fill=(16,29,44))
        d.rounded_rectangle((185,270,535,900),radius=34,outline=(147,171,184),width=12,fill=(35,54,70))
        phase=int((t/10*4))%4; local=(t/10*4)%1
        py=390+int(390*(local if phase in (0,2) else 1-local))
        d.rectangle((250,py,470,py+85),fill=(189,204,211),outline=(38,53,65),width=8)
        d.ellipse((275,970,445,1140),outline=(231,174,72),width=20)
        d.line((360,1055,360+int(80*math.cos(t*math.pi*2/5)),py+45),fill=(231,174,72),width=18)
        labels=("INTAKE","COMPRESSION","POWER","EXHAUST")
        d.rounded_rectangle((195,160,525,240),radius=18,fill=(45,86,112))
        d.text((360,200),labels[phase],font=font(34),anchor="mm",fill=(240,244,246))
        d.line((230,330,170,330),fill=(65,177,224),width=18); d.line((490,330,550,330),fill=(221,100,80),width=18)
    d.rounded_rectangle((35,45,685,155),radius=18,fill=(8,18,29,210))
    d.text((60,65),title,font=font(30),fill=(255,255,255))
    if sub: d.text((60,112),sub[:72],font=font(16),fill=(225,232,235))
    d.text((650,1210),f"{t:04.1f}s",font=font(24),fill=(245,245,245),anchor="ra")
    return im

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--scene",choices=["mountain","forest","engine"],required=True)
    ap.add_argument("--brief",required=True); ap.add_argument("--out",required=True)
    ap.add_argument("--run",type=int,choices=[1,2,3],required=True)
    args=ap.parse_args()
    brief=json.loads(Path(args.brief).read_text(encoding="utf-8"))
    if brief.get("fps")!=FPS or brief.get("duration_frames")!=FRAMES: raise SystemExit("canonical brief timing mismatch")
    out=Path(args.out); out.parent.mkdir(parents=True,exist_ok=True)
    started=time.perf_counter(); digest=hashlib.sha256()
    with tempfile.TemporaryDirectory(prefix="motion-a3-pillow-") as tmp:
        for i in range(FRAMES):
            frame=render(args.scene,i/FPS,brief)
            path=Path(tmp)/f"frame-{i:04d}.png"; frame.save(path,optimize=False)
            digest.update(path.read_bytes())
        capture=time.perf_counter()-started
        encode=time.perf_counter()
        subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-framerate",str(FPS),"-i",str(Path(tmp)/"frame-%04d.png"),"-frames:v",str(FRAMES),"-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p",str(out)],check=True)
        encode_wall=time.perf_counter()-encode
    print(json.dumps({"candidate":"python_pillow_ffmpeg_baseline","scene":args.scene,"run":args.run,"frames":FRAMES,"fps":FPS,"capture_wall_seconds":round(capture,3),"encode_wall_seconds":round(encode_wall,3),"output_bytes":out.stat().st_size,"frame_sequence_sha256":digest.hexdigest(),"seed":SEED},indent=2))
if __name__=="__main__": main()
