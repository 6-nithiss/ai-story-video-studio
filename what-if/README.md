## Make your next video yourself (Android, one paste)

Open **GitHub → ai-story-video-studio → Actions → What If - paste script, get MP4 → Run workflow**. Paste narration in the **script** box, run, and open the **direct final.mp4 link** in the run summary. No Termux, ZIP, or paid model is required. GitHub Actions minutes and Edge TTS availability are not guaranteed.

For precise scene direction, put **one [action] tag at the start of each nonempty line**. Tags are removed before voice generation and each line becomes one scene. Example:

```text
[walking] You walk into an empty street.
[pointing] A glowing doorway appears ahead.
[reaching] You slowly reach toward the doorway.
[shocked] The doorway flashes and you jump backward.
[looking] Would you go inside?
```

Supported tags: walking, running, jumping, falling, dodging, pointing, thinking, sleep, shivering, coffee, window, city, earth, dark, ice, water, money, plant, air, energy, time, question, shocked, reaching, looking, floating. Use **35 words or fewer per line**. If you omit tags entirely, the original automatic shot planning still works. In directed mode every line needs a tag.

**Quality limitation:** This is still a deterministic SVG/Remotion rig, not OpenBone integration or reference-level character acting. A directed storyboard improves control and visual relevance; it does not guarantee natural animation. The automatic push preview uses only the first three lines; manual Actions renders the complete script.

# What If — animated script-to-video

**Android:** Open Actions → What If — paste script, get MP4 → Run workflow. Paste your complete original English narration into the single script field. After it succeeds, find the direct `final.mp4` GitHub Release URL in its run summary. No ZIP.

The workflow clones the MIT-licensed original [What If Animation](https://github.com/kelano86/what-if-animation) Remotion studio at build time, reuses the original code-drawn rig, creates themed SVG shots and a voiceover via free Edge TTS, and publishes a unique MP4 release. **No paid AI token calls**, stock footage, image/video models, or ElevenLabs.

This is **a starter, not a finished IFverse-equivalent director**. Its visual mapping is a limited set of programmed motifs, not semantic storyboarding. Unsupported scenes use a neutral question graphic rather than random stock. Review the final MP4 for visual relevance, pacing and factual correctness before publishing. Edge TTS access and commercial permissions should be checked, and GitHub runner quotas apply.

A short preview render is triggered when this workflow is first committed. Full narration is accepted during manual workflow dispatch. The tool connection cannot create a new repository or fork, so this feature resides separately inside the existing user repository.

## Animation director v3

The renderer uses a deterministic action-motion system instead of continuous arm waving. Script verbs cue running, walking, jumping, falling, dodging, pointing, reacting, looking, thinking, sleeping, reaching, floating, and shivering. Every shot has an action-dependent pose, framing and setting. The character rig stays consistent between shots. Run `python -m unittest discover -s what-if -p 'test_*.py'` to check shot planning and caption timing without paid APIs.

**Verification:** Pushes to `main` render a short sample and publish `final.mp4` as a GitHub Release only after Python tests, TypeScript compilation and audio/video checks pass. A successful automated check does not mean the animation has been visually reviewed. New motions are preprogrammed, not full AI animation; narration and visuals still require editorial review.
