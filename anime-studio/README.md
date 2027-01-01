# New engine: animeStudio (experimental)

This is a **separate skeletal character renderer** from the legacy `what-if` videos. It uses `@anime-studio/kit` and `@anime-studio/cli`; no old SVG hero or Remotion pipeline is invoked.

## Android self-service

Open **Actions → Real 2D Animation - animeStudio MP4 → Run workflow**. Paste original narration, one line per scene, with optional `[walking]`, `[running]`, `[reaching]`, `[pointing]`, `[shocked]`, `[looking]`, `[jumping]`, `[thinking]`, `[falling]` or `[dodging]` tags. The tags are not spoken. The video uses a reusable character, a new skeletal engine, a story world and synthetic voice.

The result is published as a **direct MP4 GitHub Release**, no ZIP. Do not assume the render is professional-quality until visually reviewed. Unknown verbs, narration timing, character interactions and continuous acting are not AI-directed; scene layouts and acting are starter templates. GitHub Actions quotas and Edge TTS availability apply. Review rights to audio for commercial publication.

## Test criteria

Compare the new clip with your reference and previous outputs: look specifically at walking foot contact, turning, reaching, cinematic composition and whether scene actions happen when described. Don't promote this experimental engine if it still looks robotic.
