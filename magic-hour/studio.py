#!/usr/bin/env python3
"""Magic Hour 16:9 event-based scene test; payment strictly opt-in."""
import argparse, json, os, re, subprocess, sys, time
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urlencode
from urllib.error import HTTPError

BASE = "https://api.magichour.ai"
MODEL, RES = "ltx-2.5", "480p"
STYLE = ("Cinematic stylized 2D science animation, expressive readable action, "
         "layered depth, carefully framed 16:9 widescreen, dramatic light, "
         "smooth deliberate camera motion, no logos, no onscreen text. ")
EVENTS = [
 ("earth", r"earth|planet|spin|rotat|stopp?ing|stopp?ed",
  "Orbital view of Earth, continents visibly rotating before the rotation abruptly halts; "
  "atmospheric clouds continue streaming eastward. Show an unmistakable physical before and after."),
 ("wind", r"wind|atmospher|air|hurricane|debris|storm",
  "At street level in a modern coastal city, extreme winds bend trees sideways, "
  "tear signs loose and propel papers and debris across the street. Camera shudders. "
  "Make the wind effects dramatically visible, not a static city background."),
 ("ocean", r"ocean|sea|wave|tsunami|coast|flood|water",
  "A giant wave barrels over the coastline, floods roads and sweeps parked cars aside "
  "as seawater advances visibly through a modern coastal city."),
 ("ice", r"ice|freez|snow|cold",
  "Watch a city street freeze in seconds. Frost creeps across windows, "
  "water solidifies, icicles grow, and breath crystallizes, showing progression."),
 ("asteroid", r"asteroid|meteor|impact|collision",
  "A meteor streaks across the sky and impacts a distant landscape, "
  "creating a visible expanding shockwave and rising dust cloud."),
 ("gravity", r"gravity|weightless|float",
  "Gravity suddenly vanishes on a city sidewalk; bicycles, loose objects "
  "and people visibly float upward."),
]
def storyboard(text, count, seconds):
    text = " ".join(text.split())
    if not (1 <= len(text) <= 1800 and 1 <= count <= 3 and 2 <= seconds <= 10):
        raise ValueError("Use 1-1800 characters, 1-3 scenes, and 2-10 seconds.")
    matched = [(n,p) for n,pattern,p in EVENTS if re.search(pattern,text,re.I)]
    if not matched:
        raise ValueError("No event recognized; do not generate a generic unrelated background.")
    shots = [{"id":name,"prompt":STYLE+prompt,"seconds":seconds,"model":MODEL,
              "resolution":RES} for name,prompt in matched[:count]]
    return {"narration":text,"aspect_ratio":"16:9","shots":shots,
            "notice":"Heuristic scene selection. Review before paid generation."}

def call(method,path,params=None,body=None):
    token = os.getenv("MAGIC_HOUR_API_KEY")
    if not token: raise ValueError("Set the MAGIC_HOUR_API_KEY repository secret for estimate or generate.")
    url = BASE+path+("?"+urlencode(params) if params else "")
    headers = {"Authorization":"Bearer "+token,"Accept":"application/json"}
    if body is not None: headers["Content-Type"]="application/json"
    try:
        with urlopen(Request(url,headers=headers,
                   data=json.dumps(body).encode() if body is not None else None,
                   method=method),timeout=45) as response:
            return json.load(response)
    except HTTPError as exc:
        raise RuntimeError(f"Magic Hour HTTP {exc.code}: {exc.read(500).decode(errors='replace')}") from exc

def prices(shots):
    estimated=[]
    for shot in shots:
        quote=call("GET","/v1/estimate/video",{
            "tool":"text-to-video","model":shot["model"],
            "resolution":shot["resolution"],"audio":"false",
            "end_seconds":shot["seconds"]})
        amount=quote.get("estimated_credits")
        if not isinstance(amount,int) or amount<0: raise RuntimeError("Invalid API credit quote.")
        if quote.get("model")!=shot["model"] or quote.get("resolution")!=shot["resolution"]:
            raise RuntimeError("Model or resolution quoted differs from requested; cannot spend.")
        estimated.append({"shot":shot["id"],"credits":amount})
    acct=call("GET","/v1/account")
    balance=acct.get("credits")
    if not isinstance(balance,(int,float)): raise RuntimeError("Could not verify account credit balance.")
    return {"estimated_total":sum(a["credits"] for a in estimated),
            "account_balance":int(balance),"per_shot":estimated}

def download(url,path):
    if not url.startswith("https://"): raise ValueError("Download was not HTTPS.")
    with urlopen(url,timeout=90) as resp, path.open("wb") as output:
        while block:=resp.read(512*1024): output.write(block)
    if path.stat().st_size < 20000: raise RuntimeError("Downloaded video is unexpectedly empty.")

def await_project(pid):
    deadline=time.monotonic()+1800
    while time.monotonic()<deadline:
        project=call("GET","/v1/video-projects/"+pid)
        status=project.get("status")
        if status=="complete":
            urls=[x.get("url") for x in project.get("downloads",[]) if isinstance(x,dict)]
            if not urls or not urls[0]: raise RuntimeError("Complete project missing download URL.")
            return urls[0]
        if status in ("error","failed","canceled"):
            raise RuntimeError(f"Provider job {pid} ended with {status}.")
        time.sleep(12)
    raise RuntimeError("Provider is still processing; restore project ID instead of re-submitting.")

def main():
    p=argparse.ArgumentParser()
    p.add_argument("mode",choices=["selftest","plan","estimate","generate"])
    p.add_argument("--script",default="What if Earth stopped spinning? Winds race across cities. Oceans flood the coasts.")
    p.add_argument("--scenes",type=int,default=1)
    p.add_argument("--seconds",type=int,default=3)
    p.add_argument("--limit",type=int,default=0)
    p.add_argument("--approved",action="store_true")
    p.add_argument("--out",default="magic-hour-output")
    a=p.parse_args()
    if a.mode=="selftest":
        shots=storyboard(a.script,3,3)["shots"]
        assert [s["id"] for s in shots]==["earth","wind","ocean"]
        assert all("prompt" in s and len(s["prompt"])>100 for s in shots)
        print("PASS: distinct Earth, wind and ocean action shots; zero API calls.")
        return
    out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
    plan=storyboard(a.script,a.scenes,a.seconds)
    (out/"storyboard.json").write_text(json.dumps(plan,indent=2))
    print(f"Storyboard: {len(plan['shots'])} distinct scenes.")
    if a.mode=="plan":
        print("NO API CALLS. ZERO CREDITS SPENT.")
        return
    costs=prices(plan["shots"])
    (out/"costs.json").write_text(json.dumps(costs,indent=2))
    print(f"Estimate: {costs['estimated_total']} credits, balance {costs['account_balance']}.")
    if a.mode=="estimate":
        print("Read-only estimate. ZERO CREDITS SPENT.")
        return
    if not a.approved or a.limit<=0 or costs["estimated_total"]>a.limit or costs["estimated_total"]>costs["account_balance"]:
        raise ValueError("NOT APPROVED: credits exceed the explicit limit or balance; zero jobs created.")
    registry=out/"projects.json"
    projects={}
    for shot in plan["shots"]:
        sid=shot["id"]
        body={"end_seconds":shot["seconds"],"aspect_ratio":"16:9",
              "audio":False,"model":MODEL,"resolution":RES,
              "name":"INS scene "+sid+" "+os.getenv("GITHUB_RUN_ID","local"),
              "style":{"prompt":shot["prompt"]}}
        created=call("POST","/v1/text-to-video",body=body)
        pid=created.get("id")
        if not pid: raise RuntimeError("No project ID from paid request; check provider library before retrying.")
        projects[sid]=pid
        registry.write_text(json.dumps(projects,indent=2))
        print("Paid job submitted for "+sid+"; ID saved in projects.json")
        download(await_project(pid),out/(sid+".mp4"))
    concat=out/"files.txt"
    concat.write_text("".join("file '"+str((out/(s["id"]+".mp4")).resolve())+"'\n" for s in plan["shots"]))
    subprocess.run(["ffmpeg","-y","-v","error","-f","concat","-safe","0","-i",str(concat),
        "-vf","scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,format=yuv420p",
        "-r","24","-c:v","libx264","-preset","veryfast","-crf","22","-an",str(out/"final.mp4")],check=True)
    print("16:9 silent clip preview created. Narration and captions are not yet integrated.")

if __name__=="__main__":
    try: main()
    except (ValueError,RuntimeError,subprocess.CalledProcessError) as ex: sys.exit("ERROR: "+str(ex))
