# What If — animated script-to-video

**Android:** Open Actions → What If — paste script, get MP4 → Run workflow. Paste your complete original English narration into the single script field. After it succeeds, find the direct `final.mp4` GitHub Release URL in its run summary. No ZIP.

The workflow clones the MIT-licensed original [What If Animation](https://github.com/kelano86/what-if-animation) Remotion studio at build time, reuses the original code-drawn rig, creates themed SVG shots and a voiceover via free Edge TTS, and publishes a unique MP4 release. **No paid AI token calls**, stock footage, image/video models, or ElevenLabs.

This is **a starter, not a finished IFverse-equivalent director**. Its visual mapping is a limited set of programmed motifs, not semantic storyboarding. Unsupported scenes use a neutral question graphic rather than random stock. Review the final MP4 for visual relevance, pacing and factual correctness before publishing. Edge TTS access and commercial permissions should be checked, and GitHub runner quotas apply.

A short preview render is triggered when this workflow is first committed. Full narration is accepted during manual workflow dispatch. The tool connection cannot create a new repository or fork, so this feature resides separately inside the existing user repository.
