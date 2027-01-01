import asyncio, pathlib, re, subprocess, os
import edge_tts
root=pathlib.Path(__file__).parent
raw=(root/"script.txt").read_text().strip()
speech=" ".join(re.sub(r"^\\[[a-z]+\\]\\s*","",line.strip()) for line in raw.splitlines() if line.strip())
if not speech: raise ValueError("Empty script")
async def main():
    await edge_tts.Communicate(speech,"en-US-AndrewNeural",rate="-3%").save(str(root/"voice.mp3"))
asyncio.run(main())
out=subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",str(root/"voice.mp3")],text=True)
with open(os.environ["GITHUB_ENV"],"a") as f: f.write("VOICE_SECONDS="+str(float(out.strip()))+"\\n")
print("Audio duration",out.strip())
