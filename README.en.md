# 🎬 Video Studio Skill

**A video editing and motion design studio for your AI agent.**
Ask in plain language ("add dynamic captions", "turn this into an ad") and your agent (Claude Code, Codex,
Gemini CLI, Cursor, Copilot, OpenCode…) edits, renders, checks and delivers the finished video.

[Português](README.md) · [Automatic install prompt](INSTALL_PROMPT.md) · [Effects library](catalog/LIBRARY.md) · [Catalog of 284 tools](catalog/TOOLS.md)

- ✅ **Free and local** — everything runs on your computer; your videos are never uploaded.
- ✅ **No coding needed** — you talk, the agent handles the technical side.
- ✅ **Windows, macOS and Linux.**
- ✅ **100% original code, MIT license** — effects, transitions, color looks, sounds and animations were written
  for this project. Commercial use is fine.

## What it does

| You ask… | The agent… |
|---|---|
| "Add dynamic captions like top creators" | Transcribes speech, renders word-by-word animated captions (10 styles) + an `.srt` |
| "Edit this like a documentary" | Cinematic grade, film grain, chapter titles, lower thirds, elegant subtitles, music under the voice |
| "Turn this into a high-converting ad" | Hook in the first 3 s, fast cuts, captions, offer badge, call to action, 9:16 and 4:5 versions |
| "Create a professional animation for my brand" | Logo reveal, kinetic typography, outro — no footage needed |
| "Make a product presentation with motion graphics" | Product scenes with callouts, feature cards, animated numbers, comparison, price and CTA |
| "Add cinematic transitions and sound effects" | Motivated transitions (whip, zoom, flash, glitch…) each with the right sound |
| "Remove the pauses and fix the audio" | Silence cutting, noise reduction, voice enhancement, platform loudness |
| "Make a vertical / square / WhatsApp version" | Reframes, compresses to size limits, makes GIFs |

**Library:** 38 effects · 29 transitions · 18 color looks · 10 caption styles · 20 sound effects · 30 motion
graphics templates · 12 export presets → [catalog/LIBRARY.md](catalog/LIBRARY.md).

## How it works

`SKILL.md` (short entry point) routes the request to one workflow in `workflows/`; the agent writes a project
file (a JSON edit list) and renders it with `scripts/vstudio.py`, a dependency-free Python engine that drives
**ffmpeg** (cuts, color, effects, audio, export) and an invisible **Chrome/Edge/Chromium** (frame-by-frame HTML
motion graphics and captions via the DevTools protocol). The agent then looks at a contact sheet of the result,
fixes issues and delivers. References and the library load on demand, so the agent's context stays small.

## Install

**Easiest:** paste the prompt from [INSTALL_PROMPT.md](INSTALL_PROMPT.md) into your agent and approve each install.

| Agent | Command |
|---|---|
| Claude Code | `git clone https://github.com/Mateus-Nogueira-GT/video-studio-skill ~/.claude/skills/video-studio-skill` |
| Claude Code (plugin) | `/plugin marketplace add Mateus-Nogueira-GT/video-studio-skill` then `/plugin install video-studio@video-studio-marketplace` |
| Codex, Cursor, GitHub Copilot, OpenCode, Goose, Amp | `git clone https://github.com/Mateus-Nogueira-GT/video-studio-skill ~/.agents/skills/video-studio-skill` |
| Gemini CLI | `gemini skills install https://github.com/Mateus-Nogueira-GT/video-studio-skill` |
| Many agents (Node 22+) | `npx skills add Mateus-Nogueira-GT/video-studio-skill` |
| Claude.ai / Claude app chat | Upload `video-studio-skill.zip` from Releases (Settings → Customize → Skills). The cloud sandbox may lack ffmpeg/browser; the full experience is in local agents |
| Aider | `aider --read path/to/video-studio-skill/SKILL.md` |

On Windows use `%USERPROFILE%` (cmd) or `$HOME` (PowerShell) instead of `~`. Helper installers (no system
packages): `bash install/install.sh` or `powershell -ExecutionPolicy Bypass -File install\install.ps1`.

### Dependencies
| Program | Purpose | Required | Install |
|---|---|---|---|
| Python 3.9+ | Runs the engine (standard library only) | yes | Win `winget install --id Python.Python.3.12 -e` · Mac `brew install python` · Linux `sudo apt install python3` |
| ffmpeg | Video engine | yes | Win `winget install --id Gyan.FFmpeg -e` · Mac `brew install ffmpeg` · Linux `sudo apt install ffmpeg` |
| Chrome / Edge / Chromium | Motion graphics + animated captions | for those features | Edge ships with Windows · Linux `sudo apt install chromium` |
| Speech-to-text | Automatic captions | for captions | [uv](https://docs.astral.sh/uv/) + `uv tool install --python 3.12 whisper-ctranslate2` (any OS) · Mac `brew install whisper-cpp` · `pip install faster-whisper` |
| OFL fonts | Nicer typography | no | `python3 scripts/vstudio.py fonts install` |

Check anytime: `python3 scripts/vstudio.py doctor` · full test: `python3 scripts/vstudio.py selftest`.

## Example prompts
- `Add dynamic captions in the top-creator style to ~/Desktop/video.mp4, highlight words in yellow.`
- `Edit this like a documentary: cinematic color, names on screen, calm music underneath.`
- `Remove all pauses and filler words, clean the audio, add zooms on key moments and captions. Vertical for Reels.`
- `Cut this 1-hour podcast into 5 vertical shorts with the best moments, each with a catchy title at the start.`
- `Turn this into a high-converting Instagram ad: 30% off until Sunday, CTA "Link in bio". Make 9:16 and 4:5.`
- `Create a professional animation for my brand. Logo at ~/Desktop/logo.png, colors #0F172A and #F97316.`
- `Make a product presentation with motion graphics for my app using these 4 screenshots.`
- `Add cinematic transitions and sound effects between these 8 travel clips, cutting on the beat of this song.`
- `Make this look like a 90s VHS tape.` · `Compress this to fit WhatsApp (16 MB).`

## Researched tools
[catalog/TOOLS.md](catalog/TOOLS.md): 284 verified projects (stars, license, last activity, cost, local vs API, license caveats) in 23 categories, including 103 lesser-known gems (💎) such as whisper-ctranslate2, ab-av1, kokoro-onnx, ctc-forced-aligner, glsl-blend, ZzFX, TransNetV2 and clipsai.

## Free vs paid vs API
Everything the engine does is **free and local**. Some optional tools in the catalog are online services
(free with an API key, freemium, or paid — e.g. AI video generation, ElevenLabs voices). The agent is instructed
to **tell you the cost and ask** before using anything paid or anything that uploads your files.
Commercial music is copyrighted — use your own/licensed tracks; the built-in sound effects are royalty-free.

## Troubleshooting
See [references/troubleshooting.md](references/troubleshooting.md) and run `doctor`. Most common: ffmpeg not on
PATH (reopen the terminal after installing), `python3` vs `py` on Windows, skill folder in the wrong place
(restart the agent / `/reload-skills`).

## Testing status
- macOS (Apple Silicon), Python 3.14, ffmpeg 9: `tests/smoke.py --full` renders every library item (128 renders),
  runs every shortcut command and the 8 example projects. Speech-to-text tested with whisper-ctranslate2 and whisper.cpp.
- Cold-start tests: two fresh agents with nothing but the skill handled real requests end to end (~8 min each);
  the friction they reported was fixed.
- Install paths verified against the public repo: `git clone`, `npx skills add` (Claude Code + Codex), the Claude
  Code plugin marketplace and `gemini skills install`.
- Windows and Linux run in GitHub Actions on every change.

## Contributing & license
Library items are data files — see [CONTRIBUTING.md](CONTRIBUTING.md) and [references/extending.md](references/extending.md).
MIT — see [LICENSE](LICENSE) and [THIRD_PARTY.md](THIRD_PARTY.md).
