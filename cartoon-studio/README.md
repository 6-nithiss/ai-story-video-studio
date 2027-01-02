# Cinematic cartoon generator

## Android / browser workflow
1. Open [Cinematic Cartoon - paste script to MP4](https://github.com/6-nithiss/ai-story-video-studio/actions/workflows/cartoon-script-studio.yml).
2. Tap **Run workflow**, paste narration, select **16:9** for landscape or **9:16** for Shorts/Reels, then tap the green **Run workflow**.
3. Open the finished workflow run. The **Your video is ready** link in its Summary goes straight to an MP4. No ZIP and no ChatGPT needed.

Input: English narration, maximum **1,800 characters**. The workflow creates:
- Original, reusable cartoon characters and animated expressions/movement.
- Multiple shots with scenery selected by words in the script and camera changes.
- English neural narration (Edge TTS) automatically.
- **Burned-in, highlighted word-timed subtitles**, aligned to the spoken audio.
- **16:9 landscape 1920 × 1080** (default) or **9:16 portrait 1080 × 1920**, H.264/AAC MP4, uploaded as a GitHub Release with preview contact sheet.

## How it works
`pipeline.py narrate` gets real word boundary timestamps alongside the MP3.
`pipeline.py plan` splits the spoken script into ~10-17-word scene beats,
creates cartoon rig scripts and subtitle events. The GitHub workflow renders
all shots and joins them to the voiceover, burning in word-highlighted text.

The content-aware scene planner is **keyword-based, not a text-to-video model**.
It changes locations, characters, reactions, and shot sizes, but it cannot
guarantee accurate depictions of every hypothetical. The video should be
reviewed before posting. Sound is voice-only; no copyrighted music.

The rig is [CharAI](https://github.com/riponcm/CharAI), pinned to an
upstream commit and released as Apache 2.0. Both people in `people/` are
original designs for this project; existing libraries and character assets
remain unmodified.

## Developer sanity check
```bash
python cartoon-studio/pipeline.py selftest
```
