"""Ensure composition audio clip timing matches the shared narration contract."""
import json, re
from pathlib import Path
config=json.loads(Path("hyperframes/shared/narration-timing.json").read_text())
html=Path("hyperframes/engine/index.html").read_text()
for segment in config["segments"]:
    pattern=rf'<audio id="narration-{re.escape(segment["id"])}"[^>]*data-start="([0-9.]+)"[^>]*data-duration="([0-9.]+)"'
    match=re.search(pattern,html)
    assert match, f"Missing audio element for {segment['id']}"
    actual=(float(match.group(1)),float(match.group(2)))
    expected=(float(segment["start"]),float(segment["duration"]))
    assert actual==expected, f"{segment['id']} timing {actual} != {expected}"
assert abs(max(s["start"]+s["duration"] for s in config["segments"])-config["duration_seconds"])<1e-9
print("PASS: all audio clip starts and durations match shared narration timing.")
