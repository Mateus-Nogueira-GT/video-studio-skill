# Other engines and services — when the built-in engine isn't enough

The built-in engine (ffmpeg + browser) covers editing, effects, color, audio, captions and 2D motion graphics.
Reach for these only when the request truly needs them. **Always tell the user the license and cost, and ask
before installing anything or using a paid API.** Licenses verified 2026-11/12 (see `catalog/TOOLS.md` for
284 tools with stars, licenses and caveats).

## Motion graphics / programmatic video
| Tool | Use it for | License / cost | How |
|---|---|---|---|
| [HyperFrames](https://github.com/heygen-com/hyperframes) | Large registry of ready HTML/GSAP motion blocks; complex compositions | Apache-2.0, free. Its `media-use` skill can send a usage beacon and some media spend HeyGen credits — keep it local | Node 22+, `npx hyperframes` (see its README). Its blocks use GSAP (own license) |
| [Remotion](https://github.com/remotion-dev/remotion) | React-based video apps, data-driven videos at scale | **Custom license**: free for individuals and small companies, paid company license above a size threshold — tell the user | `npx create-video@latest` |
| [Motion Canvas](https://github.com/motion-canvas/motion-canvas) / [Revideo](https://github.com/midrender/revideo) | Code-driven vector animation, explainers synced to voice | MIT, free | Node; TypeScript scenes |
| [Manim (Community)](https://github.com/ManimCommunity/manim) | Math/science/explainer animations, diagrams, equations | MIT, free | `pip install manim` (needs Cairo/Pango; LaTeX for formulas) |
| [movis](https://github.com/rezoo/movis) | After-Effects-style layers/keyframes in Python | MIT, free | `pip install movis` |
| [Blender](https://www.blender.org) | 3D: product turntables, 3D titles, logo in 3D, VFX | GPL (fine to run), free | `blender -b scene.blend -P script.py -a` (headless Python scripting) |
| Lottie (`lottie-web`, `dotlottie-web`) | Animated icons/stickers from LottieFiles (check each file's license) | MIT players | Load in a custom motion template (bundle the player file locally) |

## Editing helpers
| Tool | Use it for | License / cost |
|---|---|---|
| [auto-editor](https://github.com/WyattBlue/auto-editor) | Advanced silence/motion cutting; exports Premiere/Resolve/FCP/Shotcut timelines | Unlicense, free (`pip install auto-editor`) |
| [OpenTimelineIO](https://github.com/AcademySoftwareFoundation/OpenTimelineIO) | Hand the edit to a human editor (EDL / FCP XML / OTIO) | Apache-2.0, free |
| [MLT `melt`](https://github.com/mltframework/mlt) | Multitrack NLE engine; projects open in Shotcut/Kdenlive | LGPL (run as a program), free |
| [autocut](https://github.com/mli/autocut) | Edit by deleting lines from a transcript | Apache-2.0, free (PyTorch) |
| [MakeMyClip/editor](https://github.com/MakeMyClip/editor) | MCP/skill that removes repeated takes, exports a Resolve project | MIT, free (Node 24) |

## Voice-over (text-to-speech)
| Option | Notes |
|---|---|
| Kokoro (`kokoro-onnx`) | Free, local, Apache weights, includes Brazilian Portuguese voices; needs Python ≤3.13 (use `uv` with 3.12) |
| Piper (`piper-tts`) | Free, local, fast on CPU. Code GPL (fine to run). Voice licenses vary per voice: pt_BR `faber`/`cadu` trained on CC0 data |
| ElevenLabs, OpenAI TTS, Google/Azure TTS | Paid APIs (small free tiers on some); best quality/voice cloning — confirm cost, needs API key |
Never clone a real person's voice without their explicit consent.

## AI-generated footage, images and music (all paid APIs unless noted)
| Service | What | Notes |
|---|---|---|
| fal.ai, Replicate | One key, many video/image/audio models | Pay per output; prices per model page |
| Runway, Luma, Kling, Google Veo (Gemini API) | Text/image → video clips | Paid credits; check terms for commercial use |
| Gemini Lyria, ElevenLabs Music | Music generation | Paid per song/minute |
| ACE-Step 1.5 | Local music generation | MIT weights, free, needs a strong GPU |
Generated clips are just media files: drop them into a project's `clips` like any footage.

## Stock media (free with an API key)
Pexels (video+photos), Pixabay (video+photos+music), Unsplash (photos), Freesound (sound effects — use the CC0
filter). Save the attribution/license string next to each downloaded file.
