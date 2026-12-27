#!/usr/bin/env python3
"""Build A3 contact sheets and scorecards from validated candidate MP4s.

Usage:
  python scripts/a3_evaluate.py --videos <directory> --out <directory>
  python scripts/a3_evaluate.py --scores <review.json> --out <scorecard.json>
No visual scores are fabricated: missing human ratings remain pending.
"""
from __future__ import annotations
import argparse, hashlib, json, statistics, subprocess, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parents[1]
MANIFEST=ROOT/"benchmarks/a3/benchmark_manifest.json"
WEIGHTS={"semantic_recognisability":25,"action_clarity":20,"temporal_coherence":15,
         "composition_camera_lighting":15,"typography_narration":10,"reproducibility":10,"performance":5}
GATES={"semantic_recognisability":4,"action_clarity":4,"temporal_coherence":4,"composition_camera_lighting":3.5}
TIMES=(0,2.5,5,7.5,9.9)

def run(cmd):
    return subprocess.run(cmd,check=True,capture_output=True,text=True)

def contact_sheets(video_dir:Path,out:Path):
    out.mkdir(parents=True,exist_ok=True)
    videos=sorted(video_dir.glob("*.mp4"))
    if not videos: raise SystemExit(f"No MP4 files found in {video_dir}")
    font=ImageFont.load_default()
    for video in videos:
        thumbs=[]
        with tempfile.TemporaryDirectory(prefix="a3-review-") as tmp:
            for index,sec in enumerate(TIMES):
                frame=Path(tmp)/f"frame-{index}.png"
                run(["ffmpeg","-hide_banner","-loglevel","error","-ss",str(sec),"-i",str(video),"-frames:v","1","-vf","scale=180:320","-y",str(frame)])
                im=Image.open(frame).convert("RGB")
                canvas=Image.new("RGB",(200,355),(18,24,32));canvas.paste(im,(10,10))
                d=ImageDraw.Draw(canvas);d.text((10,335),f"{sec:.1f}s",font=font,fill="white")
                thumbs.append(canvas)
        sheet=Image.new("RGB",(200*len(thumbs),355),(18,24,32))
        for i,im in enumerate(thumbs):sheet.paste(im,(i*200,0))
        path=out/(video.stem+"-contact.png");sheet.save(path)
        print(path)

def scorecard(scores:dict):
    scenes=scores.get("scenes",[])
    output=[]
    for item in scenes:
        ratings=item.get("ratings",{})
        present={k:float(v) for k,v in ratings.items() if k in WEIGHTS and v is not None}
        invalid=[k for k,v in present.items() if not 1<=v<=5]
        if invalid: raise SystemExit(f"{item.get('candidate')}/{item.get('scene')}: ratings outside 1..5: {invalid}")
        weighted=sum(present[k]*WEIGHTS[k] for k in present)/sum(WEIGHTS[k] for k in present) if present else None
        failed=[k for k,gate in GATES.items() if k in present and present[k]<gate]
        missing=[k for k in WEIGHTS if k not in present]
        output.append({**{k:item.get(k) for k in ("candidate","scene","reviewer","notes")},
          "weighted_score_100":round(weighted*20,2) if weighted is not None and not missing else None,
          "hard_gate":"fail" if failed else ("pending" if missing else "pass"),
          "failed_gates":failed,"missing_dimensions":missing,"ratings":present})
    return {"weights":WEIGHTS,"hard_gates":GATES,"results":output,
      "decision":"blocked_pending_independent_reviews" if any(x["hard_gate"]=="pending" for x in output) else "review_required"}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--videos");ap.add_argument("--out",required=True);ap.add_argument("--scores")
    args=ap.parse_args();out=Path(args.out);out.mkdir(parents=True,exist_ok=True)
    if args.videos:contact_sheets(Path(args.videos),out)
    if args.scores:
        data=json.loads(Path(args.scores).read_text(encoding="utf-8"))
        result=scorecard(data);(out/"scorecard.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
        print(json.dumps(result,indent=2))
    if not args.videos and not args.scores:ap.error("provide --videos and/or --scores")

if __name__=="__main__":main()
