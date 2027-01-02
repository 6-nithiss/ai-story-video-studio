#!/usr/bin/env python3
"""Asset-backed short-film QA: source art, actual motion, no black placeholders."""
from pathlib import Path
import json,subprocess,sys

def probe(path):
    b=subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration:stream=codec_name,width,height","-of","json",str(path)],text=True)
    return json.loads(b)

def frame(path,at,out):
    subprocess.run(["ffmpeg","-y","-v","error","-ss",str(at),"-i",str(path),"-frames:v","1",str(out)],check=True)

if __name__=="__main__":
    from PIL import Image,ImageChops,ImageStat,ImageDraw
    video=Path(sys.argv[1]);sheet_path=Path(sys.argv[2])
    assert video.is_file() and video.stat().st_size>70000,"Video missing or too small for asset-backed 8s test"
    metadata=probe(video)
    duration=float(metadata["format"]["duration"])
    stream=next(s for s in metadata["streams"] if s.get("width"))
    assert 7.8<=duration<=8.2,f"Video timing mismatch: {duration}"
    assert (stream["width"],stream["height"])==(960,540)
    assert stream["codec_name"]=="h264"
    images=[]
    for timestamp in [0.3,1.6,3.2,5.5,7.5]:
        path=sheet_path.parent/f"frame_{str(timestamp).replace('.','_')}.png"
        frame(video,timestamp,path)
        img=Image.open(path).convert("RGB")
        avg=sum(ImageStat.Stat(img).mean)/3
        assert avg>22.0,f"Blank/dark video frame at {timestamp}s, mean RGB {avg:.1f}"
        images.append(img)
    differences=[]
    for a,b in zip(images,images[1:]):
        dif=sum(ImageStat.Stat(ImageChops.difference(a,b)).mean)/3
        differences.append(dif)
    print("MOTION_QA_DIFFS",differences,flush=True)
    assert min(differences)>0.8,f"Motion or camera appears frozen: {differences}"
    out=Image.new("RGB",(1920,1620),(10,10,10))
    draw=ImageDraw.Draw(out)
    for i,img in enumerate(images):
        x=(i%2)*960;y=(i//2)*540
        out.paste(img,(x,y))
        draw.rectangle((x+20,y+18,x+360,y+51),fill=(0,0,0))
        draw.text((x+25,y+24),f"FOREST ESCAPE   {i+1}/5",fill="white")
    out.save(sheet_path,quality=88)
    print("PASS: rigged character video MP4 valid, 8s @ 960x540, nonblank and distinct motion")
