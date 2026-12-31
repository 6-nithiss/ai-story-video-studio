#!/usr/bin/env python3
"""Convert a supplied narration to synchronized illustrated scenes and a voice MP3."""
import argparse
import asyncio
import json
import re
import subprocess
from pathlib import Path

FPS=30
KEYWORDS=[
 ("sun",r"\bsun\b|sunlight|solar|sunrise"),
 ("planet",r"\bearth\b|planet|moon|mars"),
 ("gravity",r"orbit|gravity|weightless"),
 ("space",r"black hole|galaxy|universe|spaceship|rocket"),
 ("brain",r"\bbrain\b|intelligen|\biq\b|genius"),
 ("time",r"\btime\b|second|minute|hour|clock|future|rewind"),
 ("speed",r"speed|react|fast|slow|motion"),
 ("memory",r"memor|remember|forget|recall"),
 ("sleep",r"sleep|dream|awake|wake|tired"),
 ("ice",r"freez|froz|cold|snow|ice"),
 ("ocean",r"water|ocean|sea|hydrothermal"),
 ("city",r"city|cities|civiliz|human|building"),
 ("energy",r"electric|nuclear|power|energy"),
 ("plant",r"plant|crop|food|farm|hunger"),
 ("money",r"money|dollar|rich|bank"),
 ("air",r"oxygen|air|atmosphere|breath"),
]
def label(text,previous):
    result=[(m.start(),name) for name,pat in KEYWORDS for m in
            [re.search(pat,text,re.IGNORECASE)] if m]
    return min(result)[1] if result else previous

def segments(text):
    text=re.sub(r"\s+"," ",text.strip())
    sentences=re.split(r"(?<=[.!?])\s+(?=[\"'“]?[A-Z0-9])",text)
    result=[]; words=[]
    for sentence in sentences:
        ws=sentence.split()
        if len(ws)>42:
            if words:result.append(" ".join(words));words=[]
            result.extend(" ".join(ws[i:i+34]) for i in range(0,len(ws),34))
            continue
        if words and len(words)+len(ws)>38:
            result.append(" ".join(words));words=[]
        words+=ws
        if len(words)>=24 or sentence.endswith(("?","!")):
            result.append(" ".join(words));words=[]
    if words:result.append(" ".join(words))
    return result

def duration(file):
    p=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration",
      "-of","default=noprint_wrappers=1:nokey=1",str(file)],
      capture_output=True,text=True,check=True)
    return float(p.stdout.strip())

async def tts(text,path):
    import edge_tts
    for attempt in range(3):
        try:
            await edge_tts.Communicate(text,"en-US-AndrewNeural",rate="-3%").save(str(path))
            if path.stat().st_size<400:raise RuntimeError("empty voice")
            return
        except Exception:
            if attempt==2:raise
            await asyncio.sleep(2+attempt*2)

async def main(args):
    text=Path(args.script).read_text(encoding="utf-8")
    parts=segments(text)
    if args.preview:parts=parts[:3]
    if not parts:raise RuntimeError("Narration is empty")
    studio=Path(args.studio).resolve()
    public=studio/"public"/"auto";public.mkdir(parents=True,exist_ok=True)
    files=[]
    for idx,part in enumerate(parts):
        mp3=public/("segment-%03d.mp3"%idx)
        print("Voice %d/%d"%(idx+1,len(parts)),flush=True)
        await tts(part,mp3)
        files.append(mp3)
    (public/"join.txt").write_text("\n".join("file '"+f.name+"'" for f in files))
    subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-f","concat",
      "-safe","0","-i",str(public/"join.txt"),"-c:a","libmp3lame","-q:a","4",
      str(public/"voice.mp3")],check=True)
    times=[duration(f) for f in files]
    total_seconds=duration(public/"voice.mp3")
    scale=total_seconds/sum(times)
    scenes=[];current=label(text[:400],"question");frame=0
    for idx,(part,sec) in enumerate(zip(parts,times)):
        current=label(part,current)
        end=frame+max(1,round(sec*scale*FPS))
        scenes.append({"index":idx,"text":part,"theme":current,"start":frame,"end":end})
        frame=end
    total=max(1,round(total_seconds*FPS))
    scenes[-1]["end"]+=total-frame
    (studio/"src"/"episodes"/"auto.json").write_text(
      json.dumps({"total":total,"scenes":scenes},ensure_ascii=False),encoding="utf-8")
    print("Prepared %d scenes / %.1f seconds"%(len(scenes),total_seconds),flush=True)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--script",required=True);p.add_argument("--studio",required=True)
    p.add_argument("--preview",action="store_true")
    asyncio.run(main(p.parse_args()))
