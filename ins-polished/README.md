# INS Asset-Backed Animation — Quality Gate V2

This experimental renderer is part of **the general-purpose animation studio**, not a fox-only content generator. Its purpose is to prove that we can render a properly skinned character moving through a reusable, licensed 3D environment using headless CPU Godot. It is **not yet** an arbitrary text-to-video workflow.

## What this proof demonstrates

- A real rigged animated fox (original model, actual `Run` and `Survey` animation tracks).
- Approximately 140 Kenney nature models placed in an environment: trees, bushes, rocks and a log.
- Animation control from the Godot timeline: the fox surveys, moves, runs, and jumps an obstacle, with camera motion and wind-driven leaves.
- 8-second 960 × 540 H.264 animation at 24fps on Mesa llvmpipe software rendering.
- FFprobe duration and codec validation, five separate screenshot checks, changing-pixel tests and a contact sheet.
- **No video generation subscription, paid inference credits, watermark or generated-video API.**

## Asset licensing (important)

- Fox **base model** by PixelMannen: CC0.
- Fox **animation and rig** by tomkranis: CC BY 4.0.
- Fox **glTF conversion** by AsoboStudio and scurest: CC BY 4.0.
- Fox model source: https://github.com/KhronosGroup/glTF-Sample-Assets/tree/main/Models/Fox
- Fox download SHA-256 pinned by GitHub Actions: `d97044e701822bac5a62696459b27d7b375aada5de8574ed4362edbba94771f7`.
- Nature objects by Kenney: CC0 1.0, source https://kenney.nl/assets/nature-kit
- Verified nature archive hash: `fa7974a0d342bfe63c38664ba9f8ec1a4aab8ea25f099bdc56870e33588c4d9d`.
- Download mirror: https://github.com/WaviestSun/atelier-packs/releases/tag/packs-2

**If publishing this test footage, retain the CC BY 4.0 credits in your video description.** This is a free license with attribution, not a paid-video model.

## Test

Workflow: `.github/workflows/ins-cinematic-assets.yml`. Generated files are transient and never committed into the repository. The workflow downloads only checksum-verified free assets and calls Godot's local renderer.

The work is intentionally isolated from production, the old CharAI studio, and Magic Hour scripts. It should not be advertised as a complete system until:
1. An asset library for humans/animals/vehicles/landscapes supports multiple genres.
2. An action/choreography planner selects compatible animation clips and camera moves.
3. Word-timed narration and synced subtitles are reintegrated.
4. Real humans review the rendered motion, visual continuity and scene relevance.
