"""Deterministic camera and depth-parallax helpers for MOTION."""
from __future__ import annotations
import math

def camera_progress(t: float, start: float, duration: float) -> float:
    if not all(math.isfinite(v) for v in (t,start,duration)) or duration <= 0: raise ValueError("invalid camera timing")
    p=max(0.0,min(1.0,(t-start)/duration)); return p*p*(3-2*p)

def camera_pose(camera: dict, t: float) -> tuple[float,float,float]:
    if not isinstance(camera,dict): raise ValueError("camera must be an object")
    p=camera_progress(t,float(camera.get("start",0)),float(camera.get("duration",1)))
    a,b=camera.get("from",{}),camera.get("to",{})
    if not isinstance(a,dict) or not isinstance(b,dict): raise ValueError("camera from/to must be objects")
    def val(d,k,default,lo,hi):
        v=float(d.get(k,default))
        if not math.isfinite(v) or not lo <= v <= hi: raise ValueError(f"camera {k} out of range")
        return v
    x0,x1=val(a,"x",0,-.5,.5),val(b,"x",0,-.5,.5)
    y0,y1=val(a,"y",0,-.5,.5),val(b,"y",0,-.5,.5)
    z0,z1=val(a,"zoom",1,.5,2),val(b,"zoom",1,.5,2)
    return x0+(x1-x0)*p,y0+(y1-y0)*p,z0+(z1-z0)*p

def transform_visual(visual: dict, pose: tuple[float,float,float]) -> dict:
    xcam,ycam,zoom=pose; depth=float(visual.get("depth",1))
    if not math.isfinite(depth) or not 1 <= depth <= 5: raise ValueError("visual.depth must be between 1 and 5")
    factor=1/depth; x,y=float(visual.get("x",.5)),float(visual.get("y",.5))
    if not all(math.isfinite(v) for v in (x,y,xcam,ycam,zoom)): raise ValueError("non-finite camera or visual value")
    out=dict(visual)
    def project(px,py):
        return .5+(px-.5-xcam*factor)*(zoom**factor), .5+(py-.5-ycam*factor)*(zoom**factor)
    out["x"],out["y"]=project(x,y)
    if "x2" in visual or "y2" in visual:
        if "x2" not in visual or "y2" not in visual: raise ValueError("visual endpoints require both x2 and y2")
        out["x2"],out["y2"]=project(float(visual["x2"]),float(visual["y2"]))
    if "size" in visual:
        size=float(visual["size"])
        if not math.isfinite(size) or size < 0: raise ValueError("visual.size must be finite and non-negative")
        out["size"]=size*(zoom**factor)
    return out
