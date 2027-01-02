#!/usr/bin/env python3
"""Validate INS catalog and basic output videos without any paid API."""
import json, subprocess, sys
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
CATALOG = BASE / "godot-studio" / "scene_catalog.json"
REQUIRED = {"scale_shift", "future_traffic", "forest_storm"}

def validate_catalog():
    data = json.loads(CATALOG.read_text())
    scenes = data["scenes"]
    ids = [s["id"] for s in scenes]
    assert len(ids) == len(set(ids)), "Duplicate scene IDs"
    assert REQUIRED.issubset(set(ids)), f"Missing scene types: {REQUIRED-set(ids)}"
    assert len({s["category"] for s in scenes}) >= 3, "Must prove unrelated genres"
    for s in scenes:
        assert 0 < s["duration_seconds"] <= 10
        assert isinstance(s.get("params"), dict)
        for value in s["params"].values():
            assert isinstance(value, (int, float, str, bool))
    print("PASS: three unrelated, parameterized scene families, no API calls")

def ffprobe(path: Path):
    raw = subprocess.check_output(["ffprobe","-v","error","-show_entries",
        "format=duration:stream=codec_name,width,height","-of","json",str(path)],text=True)
    return json.loads(raw)

def validate_video(path: Path):
    assert path.exists() and path.stat().st_size > 18000, f"Missing or tiny video: {path}"
    d=ffprobe(path)
    assert 2.5 <= float(d["format"]["duration"]) <= 4.5, (path,d["format"]["duration"])
    stream=next(s for s in d["streams"] if s.get("width"))
    assert stream["codec_name"] == "h264"
    assert (stream["width"],stream["height"]) == (640,360), (path,stream)
    print(f"PASS: {path.name} H264 640x360 {d['format']['duration']} s")

def qa_images(out: Path):
    from PIL import Image,ImageChops,ImageStat,ImageDraw
    images=[]
    for name in sorted(REQUIRED):
        frames=[]
        for sec in (0.4,2.3):
            png=out/f"{name}_{int(sec*10):02d}.png"
            subprocess.run(["ffmpeg","-y","-v","error","-ss",str(sec),"-i",
                str(out/f"{name}.mp4"),"-frames:v","1",str(png)],check=True)
            img=Image.open(png).convert("RGB")
            frames.append(img)
            images.append((name,sec,img))
        diff=ImageStat.Stat(ImageChops.difference(frames[0],frames[1])).mean
        score=sum(diff)/3
        assert score > 0.25, f"{name} appears static (mean frame difference {score:.2f})"
        print(f"PASS: {name} has actual changing pixels (mean difference {score:.1f})")
    sheet=Image.new("RGB",(640*2,360*3),(10,15,25))
    draw=ImageDraw.Draw(sheet)
    for n,(name,sec,img) in enumerate(images):
        x=(n%2)*640;y=(n//2)*360
        sheet.paste(img,(x,y))
        draw.rectangle((x+8,y+8,x+240,y+40),fill=(0,0,0))
        draw.text((x+13,y+15),f"{name} @ {sec:.1f}s",fill="white")
    sheet.save(out/"contact_sheet.jpg",quality=87)

if __name__=="__main__":
    validate_catalog()
    if len(sys.argv)>1:
        directory=Path(sys.argv[1])
        for n in sorted(REQUIRED): validate_video(directory/f"{n}.mp4")
        qa_images(directory)
