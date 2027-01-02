# INS Universal Animation — modular Godot motion proof

This folder is the **first renderer milestone**, not a finished arbitrary-text-to-video model. It uses Godot 4.8 with custom, asset-free, procedural geometry and deterministic frame-index animation. No Magic Hour, vidIQ or per-generation credit services.

## Three unrelated scene families

| ID | Category | Actual motion | Parameters |
| --- | --- | --- | --- |
| `scale_shift` | Characters, scale, perspective | A person visibly shrinks as a modeled cat approaches | `human_final_scale`, `cat_approach` |
| `future_traffic` | City, transport, technology | Four flying vehicles travel across a generated city street, with altitude changes | `vehicle_speed`, `traffic_density` |
| `forest_storm` | Nature, weather, physical effects | Trees bend, debris blows laterally and rain moves | `wind_strength`, `rain_count` |

The scene catalog is `scene_catalog.json`. All scenes are rendered from the same `main.gd` primitive library; this is the foundation for reusable environments + actors + actions + effects rather than one-off Earth shots.

## Test on Android

- Open the [INS Universal Animation workflow](https://github.com/6-nithiss/ai-story-video-studio/actions/workflows/ins-general-animation.yml).
- The run first validates the scene catalog and the Godot project, then renders three **silent** 3-second 640×360/15fps MP4s.
- Its artifacts contain separate clips, a combined ~9-second MP4, and a six-frame visual contact sheet.
- On the main branch, successful runs also publish a direct MP4 through GitHub Releases.

No login, credits, paid AI inference or watermarked input footage is required. The renders do require CPU computing resources on the runner.

## Architecture direction

1. `scene_catalog.json` — supported semantic scene types and parameter presets.
2. `main.gd` — shared environment/actor geometry and deterministic per-frame motion.
3. `validate.py` — catalog checks, stream checks, actual frame-change validation, preview sheet.
4. `.github/workflows/ins-general-animation.yml` — reproducible headless Linux software-rendering test.
5. **Next milestone:** move each family into its own reusable module; connect typed JSON storyboards, existing word-timed narration/caption pipeline and a strict unsupported-event report.

## Limits / standards

- This initial demo is deliberately **stylized low-poly 3D**, not generative photorealism.
- A changing-pixel check detects static failure, not correct visual storytelling. Human review is still required.
- The Godot CPU benchmark must succeed on GitHub before production claims are made.
- No assumption that a free hosted GitHub runner is an unlimited production-rendering service.
- Only supported environments, actors and behaviors can be automatically animated; new categories require new compatible assets/actions/templates.
- All prototype geometry is authored programmatically and no outside meshes, fonts, videos or music are bundled.

Engine source: https://github.com/godotengine/godot (MIT license).

## Local Linux run

Install Godot 4.8, FFmpeg, Xvfb and Mesa software GL. Import once using `godot --headless --path godot-studio --editor --import --quit`. Then use `INS_SCENE=future_traffic LIBGL_ALWAYS_SOFTWARE=1 GALLIUM_DRIVER=llvmpipe xvfb-run -a godot --path godot-studio --rendering-method gl_compatibility --rendering-driver opengl3 --resolution 640x360 --fixed-fps 15 --quit-after 45 --write-movie output/future_traffic.avi`. Transcode the AVI using FFmpeg.

This prototype intentionally retains the existing user-facing generators until output quality is independently approved. No legacy workflow was deleted.
