"""Shared deterministic output checks and contact-sheet builder for HyperFrames videos."""
from __future__ import annotations
import argparse, io, json, subprocess
from pathlib import Path
from PIL import Image, ImageDraw

def probe(video: Path, expected_duration: float, width: int, height: int, fps: str):
    raw=subprocess.check_output(["ffprobe","-v","error","-show_entries","stream=codec_type,width,height,r_frame_rate","-show_entries","format=duration","-of","json",str(video)],text=True)
    data=json.loads(raw); streams=data["streams"]
    v=next(s for s in streams if s.get("codec_type")=="video")
    duration=float(data["format"]["duration"])
    assert (v["width"],v["height"])==(width,height),v
    assert v["r_frame_rate"]==fps,v
    assert abs(duration-expected_duration)<=0.25,duration
    assert any(s.get("codec_type")=="audio" for s in streams),streams
    return {"width":width,"height":height,"fps":fps,"duration":round(duration,3),"audio":True}

def contact_sheet(video: Path, output: Path, times: list[float]):
    thumbs=[]
    for t in times:
        raw=subprocess.check_output(["ffmpeg","-v","error","-ss",str(t),"-i",str(video),"-frames:v","1","-f","image2pipe","-vcodec","png","-"],stderr=subprocess.DEVNULL)
        frame=Image.open(io.BytesIO(raw)).convert("RGB");frame.thumbnail((216,384));thumbs.append(frame.copy())
    cols=3;rows=(len(thumbs)+cols-1)//cols
    sheet=Image.new("RGB",(216*cols,414*rows),"#0b1723");draw=ImageDraw.Draw(sheet)
    for i,frame in enumerate(thumbs):
        x,y=(i%cols)*216,(i//cols)*414
        sheet.paste(frame,(x,y+24));draw.text((x+8,y+5),f"{times[i]:g}s",fill="white")
    output.parent.mkdir(parents=True,exist_ok=True);sheet.save(output,quality=94)

def main():
    p=argparse.ArgumentParser();p.add_argument("--video",required=True);p.add_argument("--probe",required=True);p.add_argument("--sheet",required=True);p.add_argument("--duration",type=float,required=True);p.add_argument("--width",type=int,default=720);p.add_argument("--height",type=int,default=1280);p.add_argument("--fps",default="30/1");p.add_argument("--times",default="0.5,4.5,8.5,12.5,16.5,19.5")
    a=p.parse_args();video=Path(a.video);assert video.is_file() and video.stat().st_size>0
    data=probe(video,a.duration,a.width,a.height,a.fps);Path(a.probe).write_text(json.dumps(data,indent=2)+"\\n")
    contact_sheet(video,Path(a.sheet),[float(x) for x in a.times.split(",")])
    print(f"Verified {data['width']}x{data['height']} @ {data['fps']} for {data['duration']:.3f}s with audio")
if __name__=="__main__":main()
