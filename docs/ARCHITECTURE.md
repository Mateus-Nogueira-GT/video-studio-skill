# Architecture and design decisions

## Goals
1. A layperson asks in plain language; the agent delivers a finished video.
2. Works on Windows, macOS and Linux with the fewest possible installs.
3. Free, local and private by default; paid/online services only on explicit request.
4. 100% original or permissively licensed content; external tools are called, never vendored.
5. Small agent context: load only what the current request needs.
6. Easy to extend: new effects/templates/workflows are data files.

## Layers

```
SKILL.md  (≈150 lines: rules, 7-step method, router table, shortcut commands)
   │  reads ONE of
   ▼
workflows/*.md  (13 recipes: what to ask, recipe tables, steps, checklist)
   │  writes
   ▼
project.json  (declarative edit list — references/project-format.md)
   │  rendered by
   ▼
scripts/vstudio.py  ── engine (Python standard library only, 3.9+)
   ├─ render.py      clips → normalized segments → transitions (xfade) → final pass
   ├─ library.py     effects/looks/sfx/transitions data → ffmpeg filtergraphs, LUTs, WAVs
   ├─ browser.py     HTML/CSS → video, frame-by-frame via Chrome DevTools Protocol
   ├─ captions.py    words → grouped, styled, animated captions (browser) + .srt
   ├─ transcribe.py  faster-whisper | whisper-ctranslate2 | mlx-whisper | whisper.cpp | openai-whisper
   ├─ ops.py         one-shot commands (reframe, cut-silence, audio-clean, music, gif, compress…)
   └─ doctor.py / selftest.py / validate.py
library/  (data)  effects · transitions · looks · captions · sfx · presets · motion templates
references/ (on demand)  format, CLI, craft, platforms, cookbook, captions, engines, licensing, troubleshooting
catalog/  LIBRARY.md (generated) · TOOLS.md + tools.json (284 researched tools)
```

## Key decisions

| Decision | Why | Alternatives considered |
|---|---|---|
| **Engine in pure-stdlib Python** | Python is preinstalled or one command away on every OS; no `pip install` means no dependency conflicts with whatever else the user has | Node (needs npm deps for browser control), MoviePy (pip deps, slower, less control) |
| **ffmpeg as the only required binary** | Universal, fast, covers cutting, color (lut3d), transitions (xfade), audio (loudnorm, sidechaincompress), encoding | MLT/melt (LGPL, extra install), GStreamer |
| **Motion graphics as HTML/CSS rendered by the user's own browser through CDP** | Best typography/animation toolset that exists; agents write HTML/CSS fluently; Chrome or Edge is already on most machines (Edge on every Windows) so nothing to install; tiny WebSocket client avoids npm/Playwright | Remotion (custom license, React + npm), HyperFrames (great, but Node 22 + npm and GSAP license), Motion Canvas, drawtext (Homebrew's ffmpeg lacks it; ugly) |
| **Determinism**: animations paused and seeked per frame (`document.getAnimations()`, `vs.onSeek(t)`) | Identical output every render, no dropped frames, any fps | Real-time screen capture (non-deterministic); timesnap-style JS clock patching (does not cover CSS animations) |
| **Frame dedupe key** (`vs.keyFn`) | Captions change only at word boundaries: about half the screenshots are skipped | Render captions as ASS (needs libass, which Homebrew ffmpeg lacks; limited styling) |
| **Captions transcribed from the edited timeline** | Timings always match after cuts and speed changes | Transcribe source then remap times (error-prone) |
| **Multi-pass render** (segments → join → final) | Each step is a simple ffmpeg command; errors are easy to locate; clips of any size/fps/rotation are normalized first | One giant filtergraph (fragile, hard to debug) |
| **Looks generated as 3D LUTs from parameters** | Original, license-clean, tunable strength; any user `.cube` also works | Shipping third-party LUT packs (license per file, often unclear) |
| **Sound effects synthesized with ffmpeg expressions** | Royalty-free by construction, zero downloads | CC0 sample packs (licensing diligence per file, repo size) |
| **Two-step loudness** (loudnorm + measured gain correction) | Single-pass loudnorm undershoots on short videos | Two full loudnorm passes (2× render time) |
| **Root-level SKILL.md** + Claude plugin manifest | Works with `git clone` into `~/.claude/skills` and `~/.agents/skills` (Codex, Cursor, Copilot, OpenCode, Gemini, Goose, Amp…), `npx skills add`, `/plugin marketplace add` | `skills/<name>/` subfolder (breaks plain clone installs) |
| **Agent looks at its own output** (`vstudio sheet`) | Multimodal agents can catch layout/legibility errors before the user sees them | Trusting the render blindly |

## Progressive disclosure budget
- Always loaded: frontmatter description (~200 chars).
- On activation: `SKILL.md` (~2.5k tokens).
- Per request: one workflow (~0.5–1k tokens) + `references/project-format.md` (~1.3k) when writing a project.
- Library: `vstudio list <kind>` / `vstudio show <kind> <id>` (only what's needed) instead of reading files.
- Catalog/research: only when the engine isn't enough.

## Validation
- `vstudio selftest --full` renders every effect (38), transition (29), look (18), caption style (10), sound (20)
  and motion template; `tests/smoke.py` also runs every shortcut command and renders every example project.
  Full suite run on macOS (Apple Silicon, Python 3.14, ffmpeg 9); quick suite on Python 3.9. CI runs the suite on
  Ubuntu, macOS and Windows.
- `scripts/build_catalog.py --verify` re-checks catalog entries against the GitHub API.

## Known limits / roadmap
- Face-tracking auto-reframe (needs a face detector; candidates in the catalog: MediaPipe, human, clipsai).
- Beat detection is a simple onset detector (no ML); fine for cutting on hits, not for downbeat analysis.
- Motion graphics render at ~10–25 frames/s on a laptop; long videos with many overlays take minutes.
- Speech-to-text is optional and installed on request; text-to-speech and AI-generated footage are documented
  integrations (references/engines), not built in.
- Possible next steps: OpenTimelineIO/EDL export for human editors, Lottie player template, LUT-from-reference
  color matching, auto B-roll from stock APIs (with user API keys).
