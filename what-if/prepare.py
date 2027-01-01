#!/usr/bin/env python3
"""Convert a supplied narration to synchronized illustrated scenes and a voice MP3."""
import argparse
import asyncio
import json
import re
import subprocess
from pathlib import Path

FPS=30
# One [action] per line is a reusable scene directive, never spoken aloud.
DIRECTED_ACTIONS={"walking","running","jumping","falling","dodging","pointing","thinking","sleep","shivering","coffee","window","city","earth","dark","ice","water","money","plant","air","energy","time","question","shocked","reaching","looking","floating"}
def parse_directed_script(text):
    lines=[line.strip() for line in text.splitlines() if line.strip()]
    if not any(re.match(r"^\[[a-z]+\]\s+",line,re.I) for line in lines):
        return [(part,None) for part in segments(text)]
    result=[]
    for line in lines:
        match=re.match(r"^\[([a-z]+)\]\s+(.+)$",line,re.I)
        if not match:
            raise ValueError("In directed mode every nonempty line must start with [action].")
        action=match.group(1).lower()
        if action not in DIRECTED_ACTIONS:
            raise ValueError("Unknown action [%s]. Allowed: %s"%(action,", ".join(sorted(DIRECTED_ACTIONS))))
        narration=match.group(2).strip()
        if len(narration.split())>35:
            raise ValueError("Directed scenes must be 35 words or fewer; split this line.")
        result.append((narration,action))
    return result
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

# Edge TTS supports native word timings when boundary="WordBoundary".
# If the service only returns sentence boundaries, we estimate timings within
# the *actual measured audio chunk* instead of showing paragraphs prematurely.
def normalize_word(w):
    return re.sub(r"[^a-z0-9]+", "", w.lower())

async def tts(text, path):
    import edge_tts
    for attempt in range(3):
        boundaries=[]
        try:
            communicate=edge_tts.Communicate(
                text, "en-US-AndrewNeural", rate="-3%", boundary="WordBoundary")
            with path.open("wb") as audio:
                async for chunk in communicate.stream():
                    if chunk["type"]=="audio":
                        audio.write(chunk["data"])
                    elif chunk["type"]=="WordBoundary":
                        boundaries.append({
                            "text":chunk.get("text", ""),
                            "start":float(chunk["offset"])/10_000_000,
                            "end":float(chunk["offset"]+chunk["duration"])/10_000_000,
                        })
            if path.stat().st_size<400:
                raise RuntimeError("empty voice")
            return boundaries
        except Exception:
            path.unlink(missing_ok=True)
            if attempt==2:
                raise
            await asyncio.sleep(2+attempt*2)

def fallback_words(text, duration_seconds):
    tokens=re.findall(r"\S+", text)
    if not tokens:
        return []
    # Slightly longer for multisyllabic words, and reserve room for punctuation.
    weights=[max(2.0, len(normalize_word(t))**0.65)+(1.6 if t.endswith((".", "?", "!")) else 0) for t in tokens]
    total=sum(weights)
    pos=0.0
    result=[]
    for token,weight in zip(tokens,weights):
        nxt=pos+duration_seconds*weight/total
        result.append({"text":token,"start":pos,"end":nxt})
        pos=nxt
    return result

def timed_words(text, metadata, duration_seconds):
    # Metadata text may not have exactly the same punctuation as the input.
    # Use real boundaries when nearly all the words were returned.
    genuine=[w for w in metadata if w.get("text") and w["start"] < duration_seconds+0.25]
    count=len(re.findall(r"\S+", text))
    if len(genuine)>=max(2, int(count*0.78)):
        filtered=[]
        for w in genuine:
            a=max(0.0,min(duration_seconds,w["start"]))
            b=max(a+0.025,min(duration_seconds,w["end"]))
            filtered.append({"text":w["text"],"start":a,"end":b})
        return filtered,True
    return fallback_words(text,duration_seconds),False

def shots_from_words(words, total_frames):
    shots=[]
    i=0
    previous="question"
    n=len(words)
    while i<n:
        j=i+1
        # A shot every approximately 3 seconds or 7-10 spoken words,
        # and preferably at a natural punctuation break.
        while j<n and j-i<10 and words[j-1]["start"]-words[i]["start"]<3.1*FPS:
            if j-i>=5 and re.search(r"[.!?;:]$",words[j-1]["text"]):
                break
            j+=1
        group=words[i:j]
        text=" ".join(w["text"] for w in group)
        current=label(text,previous)
        previous=current
        # Strong physical verbs outrank topic words, so a character responds to
        # what happens in the sentence rather than waving at a generic icon.
        actions=[
          ("dodging",r"\bdodg|\bevad|\bduck\b|swerve"),
          ("jumping",r"\bjump|\bleap|\bhop\b"),
          ("falling",r"\bfall|\bfell\b|tumble|plummet"),
          ("running",r"\brun\b|\brace\b|sprint|chase|rush|faster|reaction"),
          ("walking",r"\bwalk|\bstep\b|approach|move toward"),
          ("time",r"\bclock\b|time (?:stop|freez|froze)|stopped time|seconds?\b|rewind"),
          ("window",r"\bwindow\b|look through|outside"),
          ("coffee",r"\bcoffee\b|\bmug\b|\bcup\b|drink"),
          ("thinking",r"\bthink|brain|intelligen|\biq\b|solve|remember|memor|figure out"),
          ("sleep",r"\bsleep|awake|\bwake\b|\bwoke\b|dream"),
          ("dark",r"dark|vanish|disappear|lights? (?:go|went) out"),
          ("city",r"\bcity\b|street|traffic|crowd|people|cars|building"),
          ("earth",r"\bearth\b|planet|orbit|moon|gravity|spaceship"),
          ("shivering",r"shiver|trembl"),
          ("ice",r"cold|froz|freez|ice|snow"),
          ("water",r"ocean|water|sea|wave|flood"),
          ("energy",r"power|electric|energy|lightning"),
          ("money",r"money|dollar|rich|bank"),
          ("pointing",r"\bpoint\b|notice|watch|stare|see\b"),
          ("shocked",r"\bsuddenly\b|shock|terror|panic"),
          ("question",r"what if|how would|could you|why would|what would"),
        ]
        # Priority is intentional: a dominant physical action, then the subject.
        matches=[mode for mode,pat in actions if re.search(pat,text,re.IGNORECASE)]
        action=matches[0] if matches else current
        a=max(0,group[0]["start"])
        b=min(total_frames,max(a+1,group[-1]["end"]))
        if shots and a<shots[-1]["end"]:
            a=shots[-1]["end"]
        if b<=a:
            b=a+1
        shots.append({"index":len(shots),"text":text,
                      "theme":current,"action":action,"start":a,"end":b})
        i=j
    if shots:
        shots[0]["start"]=0
        for k in range(len(shots)-1):
            shots[k]["end"]=shots[k+1]["start"]
        shots[-1]["end"]=total_frames
    return shots

async def main(args):
    text=Path(args.script).read_text(encoding="utf-8").strip()
    directed=parse_directed_script(text)
    if args.preview:
        directed=directed[:3]
    parts=[part for part,_ in directed]
    if not parts:
        raise RuntimeError("Narration is empty")
    studio=Path(args.studio).resolve()
    public=studio/"public"/"auto"
    public.mkdir(parents=True,exist_ok=True)
    files=[]
    metadata=[]
    for idx,part in enumerate(parts):
        mp3=public/("segment-%03d.mp3"%idx)
        print("Voice %d/%d"%(idx+1,len(parts)),flush=True)
        boundaries=await tts(part,mp3)
        metadata.append(boundaries)
        files.append(mp3)
    (public/"join.txt").write_text("\n".join("file '"+f.name+"'" for f in files))
    subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-f","concat",
      "-safe","0","-i",str(public/"join.txt"),"-c:a","libmp3lame","-q:a","4",
      str(public/"voice.mp3")],check=True)
    times=[duration(f) for f in files]
    total_seconds=duration(public/"voice.mp3")
    scale=total_seconds/sum(times)
    all_words=[]
    directed_ranges=[]
    offset=0.0
    native=0
    for (part,action),sec,boundaries in zip(directed,times,metadata):
        start_frame=round(offset*scale*FPS)
        part_words,is_native=timed_words(part,boundaries,sec)
        native+=int(is_native)
        for w in part_words:
            a=max(0,round((offset+w["start"])*scale*FPS))
            b=min(round(total_seconds*FPS),max(a+1,round((offset+w["end"])*scale*FPS)))
            all_words.append({"text":w["text"],"start":a,"end":b})
        offset+=sec
        directed_ranges.append((start_frame,round(offset*scale*FPS),action))
    total=max(1,round(total_seconds*FPS))
    if not all_words:
        raise RuntimeError("No captions produced")
    shots=shots_from_words(all_words,total)
    if any(action for _,_,action in directed_ranges):
        rebuilt=[]
        for begin,end,action in directed_ranges:
            within=[w for w in all_words if begin<=w["start"]<end]
            if not within:
                continue
            theme=label(" ".join(w["text"] for w in within),"question")
            rebuilt.append({"index":len(rebuilt),"text":" ".join(w["text"] for w in within),
                            "theme":theme,"action":action or theme,
                            "start":begin,"end":min(total,max(begin+1,end))})
        if rebuilt:
            rebuilt[0]["start"]=0
            for i in range(len(rebuilt)-1):
                rebuilt[i]["end"]=rebuilt[i+1]["start"]
            rebuilt[-1]["end"]=total
            shots=rebuilt
    # Caption windows are built in the renderer from these timed words.
    (studio/"src"/"episodes"/"auto.json").write_text(
      json.dumps({"total":total,"scenes":shots,"words":all_words,
                  "timing":"native" if native==len(parts) else "mixed_or_estimated"},
                 ensure_ascii=False),encoding="utf-8")
    print("Prepared %d animated shots, %d caption words, %d/%d voice chunks with native word boundaries / %.1f seconds"
          %(len(shots),len(all_words),native,len(parts),total_seconds),flush=True)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--script",required=True);p.add_argument("--studio",required=True)
    p.add_argument("--preview",action="store_true")
    asyncio.run(main(p.parse_args()))
