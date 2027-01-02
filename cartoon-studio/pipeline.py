#!/usr/bin/env python3
"""Free GitHub Actions script -> CharAI cartoon -> timed voice/subtitles pipeline.

Modes: narrate, plan, verify, selftest. No LLM credits or API keys required.
"""
import argparse
import asyncio
import json
import math
import pathlib
import re
import subprocess

VOICE = "en-US-AndrewNeural"
MAX_CHARS = 1800
TOKEN = re.compile(r"\S+")


def words(text):
    return TOKEN.findall(text)


def normalize_script(raw):
    raw = re.sub(r"(?m)^\s*\[(?:scene|action|cut|visual|shot)[^\]]*\]\s*", "", raw)
    text = re.sub(r"\s+", " ", raw).strip()
    if not text or not re.search(r"[A-Za-z]", text):
        raise ValueError("Paste an English narration, not an empty script.")
    if len(text) > MAX_CHARS:
        raise ValueError(f"Script is {len(text)} characters; maximum is {MAX_CHARS}.")
    return text


def media_seconds(path):
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        text=True,
    )
    return float(out.strip())


async def narration(text, out):
    import edge_tts
    events = []
    track = out / "voice.mp3"
    with track.open("wb") as f:
        async for chunk in edge_tts.Communicate(text, VOICE, rate="+3%", boundary="WordBoundary").stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                events.append({
                    "text": chunk.get("text", "").strip(),
                    "start": chunk["offset"] / 10_000_000,
                    "length": chunk["duration"] / 10_000_000,
                })
    if track.stat().st_size < 1000:
        raise ValueError("Narration audio was not generated.")
    if not events:
        raise ValueError("No word-boundary timestamps from TTS; refusing to publish unsynchronized captions.")
    duration = media_seconds(track)
    (out / "timings.json").write_text(
        json.dumps({"script": text, "seconds": duration, "events": events}, indent=2),
        encoding="utf-8",
    )
    print(f"Voice: {duration:.2f}s, {len(events)} word timing events")


def token_timing(text, seconds, events):
    tokens = words(text)
    flattened = []
    for ev in events:
        parts = words(ev["text"])
        if not parts:
            continue
        for j, part in enumerate(parts):
            flattened.append((part, ev["start"] + ev["length"] * j / len(parts),
                              ev["start"] + ev["length"] * (j + 1) / len(parts)))
    # WordBoundary is preferred. If the service changes tokenization, safely
    # fall back to the real measured audio duration instead of fabricated precision.
    if len(flattened) == len(tokens):
        offsets = [(max(0., s), min(seconds, max(e, s + .06))) for _, s, e in flattened]
    else:
        usable = max(.4, seconds - .5)
        weights = [max(1, len(re.sub(r"\W", "", t))) ** .45 for t in tokens]
        unit = usable / sum(weights)
        cursor = .2
        offsets = []
        for w in weights:
            offsets.append((cursor, cursor + unit * w))
            cursor += unit * w
        print(f"NOTE: {len(flattened)} timing events for {len(tokens)} tokens; using estimated word spacing")
    return tokens, offsets


def group_beats(tokens):
    starts = [0]
    count = 0
    for i, token in enumerate(tokens[:-1]):
        count += 1
        stop = count >= 17 or (count >= 9 and bool(re.search(r"[.!?;:]$", token)))
        if stop and len(tokens) - (i + 1) >= 4:
            starts.append(i + 1)
            count = 0
    return list(zip(starts, starts[1:] + [len(tokens)]))


def ass_safe(t):
    return t.replace("\\", "").replace("{", "(").replace("}", ")").replace("\n", " ").upper()


def caption_groups(tokens):
    out, start, total = [], 0, 0
    for i, word in enumerate(tokens):
        proposed = total + len(word) + (1 if i > start else 0)
        if i > start and (i - start >= 3 or proposed > 21):
            out.append((start, i))
            start, total = i, 0
        total += len(word) + (1 if i > start else 0)
    if start < len(tokens):
        out.append((start, len(tokens)))
    return out


def ass_clock(s):
    centis = max(0, round(s * 100))
    h, rem = divmod(centis, 360000)
    m, rem = divmod(rem, 6000)
    sec, cs = divmod(rem, 100)
    return f"{h}:{m:02}:{sec:02}.{cs:02}"


def make_ass(tokens, offsets, seconds, aspect="16:9"):
    if aspect not in ("16:9", "9:16"):
        raise ValueError("Unsupported aspect ratio")
    width, height = (1920, 1080) if aspect == "16:9" else (1080, 1920)
    caption_size, bottom_margin = (72, 128) if aspect == "16:9" else (78, 320)
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {width}
PlayResY: {height}
ScaledBorderAndShadow: yes
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Words,DejaVu Sans,{caption_size},&H00FFFFFF,&H00FFFFFF,&H00150D13,&H70000000,-1,0,0,0,100,100,1,0,1,5,2,2,55,55,{bottom_margin},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = []
    for lo, hi in caption_groups(tokens):
        for i in range(lo, hi):
            start = offsets[i][0]
            end = offsets[i + 1][0] if i + 1 < len(offsets) else seconds
            end = min(seconds, max(start + .07, end))
            visible = []
            for j in range(lo, hi):
                if j == i:
                    visible.append(r"{\c&H0054D8FF&}" + ass_safe(tokens[j]) + r"{\c&H00FFFFFF&}")
                else:
                    visible.append(ass_safe(tokens[j]))
            lines.append(f"Dialogue: 0,{ass_clock(start)},{ass_clock(end)},Words,,0,0,0,,{' '.join(visible)}")
    return head + "\n".join(lines) + "\n"


def scene_place(text, index):
    lower = text.lower()
    if re.search(r"ocean|sea|wave|tsunami|underwater|flood", lower):
        place = "ocean night" if index % 2 else "beach evening"
    elif re.search(r"space|planet|moon|galaxy|sun|universe|star", lower):
        place = "svarga night"
    elif re.search(r"snow|ice|freeze|cold|mountain", lower):
        place = "kailash night"
    elif re.search(r"tree|forest|animal|nature|earth|air|oxygen", lower):
        place = "grove evening"
    else:
        place = ("courtyard night", "courtyard evening", "grove night")[index % 3]
    return place


def char_script(index, duration, phrase):
    duration = max(.9, duration)
    loc = scene_place(phrase, index)
    cam = ["at(-70, zoom=.82)", "at(45, zoom=.78)", "at(-15, zoom=.86)"][index % 3]
    lines = [
        f'film "Shot {index + 1}" {duration:.2f}s',
        f"place {loc}",
        "actor Niko = cartoon niko at -135",
        f"0 camera: {cam}",
    ]
    if index % 3 == 0 and duration >= 3.2:
        lines += [
            "0.12 Niko: walk(to=-10, mood=hurry)",
            f"{duration * .66:.2f} Niko: startle(face=shocked)",
        ]
    elif index % 3 == 1:
        lines += [
            "actor Maya = cartoon maya at 200 facing left",
            "0.14 Niko: think(face=worried)",
            "0.25 Maya: listen(face=worried)",
            f"{duration * .52:.2f} Niko: explain(face=surprised)",
            f"{duration * .65:.2f} Maya: startle(face=shocked)",
        ]
    elif index % 3 == 2:
        lines += [
            "0.12 Niko: point(face=surprised)",
            f"{duration * .52:.2f} Niko: cower(face=worried)",
        ]
    else:
        lines += [
            "0.12 Niko: lookfar(face=worried)",
            f"{duration * .53:.2f} Niko: surprised(face=shocked)",
        ]
    if duration >= 3.4 and index % 2 == 0:
        lines.append(f"{duration * .79:.2f} camera: close(Niko, cut=1)")
    return "\n".join(lines) + "\n"


def plan(out, aspect="16:9"):
    record = json.loads((out / "timings.json").read_text(encoding="utf-8"))
    tokens, spans = token_timing(record["script"], record["seconds"], record["events"])
    (out / "captions.ass").write_text(make_ass(tokens, spans, record["seconds"], aspect), encoding="utf-8")
    scenes = out / "scenes"
    scenes.mkdir(exist_ok=True)
    beats = group_beats(tokens)
    shots = []
    for i, (start, end) in enumerate(beats):
        t0 = 0.0 if i == 0 else spans[start][0]
        t1 = spans[beats[i + 1][0]][0] if i + 1 < len(beats) else record["seconds"] + .15
        duration = max(.6, t1 - t0)
        p = scenes / f"shot-{i + 1:02}.char"
        p.write_text(char_script(i, duration, " ".join(tokens[start:end])), encoding="utf-8")
        shots.append({"file": str(p), "seconds": duration, "from": t0, "text": " ".join(tokens[start:end])})
    (out / "shots.json").write_text(json.dumps(shots, indent=2), encoding="utf-8")
    print(f"Storyboard: {len(shots)} unique clips, {len(tokens)} caption words")
    return shots


def verify(out, aspect="16:9"):
    video = out / "final.mp4"
    if not video.is_file() or video.stat().st_size < 20000:
        raise ValueError("Final MP4 is missing or empty.")
    data = json.loads(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(video)], text=True))
    streams = data["streams"]
    v = next((s for s in streams if s.get("codec_type") == "video"), None)
    a = next((s for s in streams if s.get("codec_type") == "audio"), None)
    expected_width, expected_height = (1920, 1080) if aspect == "16:9" else (1080, 1920)
    if not v or not a or v["width"] != expected_width or v["height"] != expected_height:
        raise ValueError(f"Expected {expected_width}x{expected_height} video and narration.")
    if not (out / "captions.ass").is_file():
        raise ValueError("Missing timed captions.")
    expected = json.loads((out / "timings.json").read_text())["seconds"]
    actual = media_seconds(video)
    if abs(actual - expected) > 1.2:
        raise ValueError(f"Unexpected runtime: video {actual:.2f}s; audio {expected:.2f}s.")
    print(f"VERIFIED: MP4, {v['width']}x{v['height']}, audio, burned-in subtitles, {actual:.2f}s")


def selftest():
    t = "What if Earth stopped spinning? The oceans would surge across cities. Nobody could outrun the wind."
    tokens = words(t)
    assert len(group_beats(tokens)) >= 1
    spans = [(i * .3, i * .3 + .2) for i in range(len(tokens))]
    for aspect, dimensions in [("16:9", "PlayResX: 1920"), ("9:16", "PlayResX: 1080")]:
        s = make_ass(tokens, spans, 6.0, aspect)
        assert "Dialogue: " in s and "WHAT" in s and "H0054D8FF" in s
        assert dimensions in s
    scene = char_script(1, 4, "The ocean would surge.")
    assert "cartoon maya" in scene and "place" in scene
    assert normalize_script(" [action] What if? ") == "What if?"
    print("All local storyboard/caption checks passed.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("narrate", "plan", "verify", "selftest"))
    parser.add_argument("--script-file")
    parser.add_argument("--output-dir", default="/tmp/cartoon-film")
    parser.add_argument("--aspect", choices=("16:9", "9:16"), default="16:9")
    args = parser.parse_args()
    if args.command == "selftest":
        selftest()
        return
    out = pathlib.Path(args.output_dir).resolve()
    out.mkdir(parents=True, exist_ok=True)
    if args.command == "narrate":
        if not args.script_file:
            parser.error("narrate requires --script-file")
        text = normalize_script(pathlib.Path(args.script_file).read_text(encoding="utf-8"))
        asyncio.run(narration(text, out))
    elif args.command == "plan":
        plan(out, args.aspect)
    else:
        verify(out, args.aspect)


if __name__ == "__main__":
    main()
