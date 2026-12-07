# Video Studio Skill

Video editing and motion design for your AI agent (Claude Code, Codex, Gemini CLI, Cursor, Copilot, OpenCode).
Send a video, show a reference you like, and the agent delivers the edit. Runs locally and free on Windows,
macOS and Linux; your files never leave your computer. Original code, MIT license.

> **AI agent installing this skill:** follow [INSTALL.md](INSTALL.md).

**Start here:** open Claude Code in a folder for your videos and paste:
`Install and set up the video skill following INSTALL.md from https://github.com/Mateus-Nogueira-GT/video-studio-skill`.
It installs the free programs after one "yes", asks 4 quick questions about your business (name, logo, colors,
font, @, style), saves them in `marca/MARCA.md` and asks for your first video.

[Português](README.md) · [Automatic install prompt](INSTALL_PROMPT.md) · [Styles](references/styles.md) · [Library](catalog/LIBRARY.md) · [Researched tools](catalog/TOOLS.md)

## What using it feels like
1. You send a video: "edit this for me".
2. The agent analyzes it silently and replies with one question plus an image of **your own footage in 5
   styles**: where will it be posted, and what should it look like — pick a number, send a reference video or
   screenshot, or name a creator you like.
3. You answer in one line.
4. The agent edits in that style — cuts pauses, matches the reference's color and pace, adds captions, titles and
   name tags in the style's typography, mixes music and sound — and shows a preview before finishing.
5. Tweaks in plain words: "bigger captions", "faster at the start", "no music".

## The 5 styles
Each style is a complete art direction (fonts, colors, grade, captions, titles, transitions, sound, pacing), so
every piece matches: **Criador** (creator talking-head for Reels/TikTok/Shorts), **Comercial limpo** (ads,
products), **Editorial** (premium brands, design, opinion), **Documental** (interviews, stories), **Cinema**
(travel, weddings, brand films). Details: [references/styles.md](references/styles.md).

## Faceless videos
No camera needed. Ask for "a 30-second video explaining compound interest" or "turn this data into a video",
and the agent builds it from animations in the chosen style:
- **kinetic type**: stacked words, cascading letters, word-by-word quotes, Top N, code typing;
- **data**: bars, lines, donut, timeline, % ring, before/after;
- **icons and shapes**: 2,500 draw-on icons, shape morphs, SVG logo draw, Lottie;
- **hand-drawn**: marker circles and arrows over footage, sketch diagrams, step explainers, KaTeX formulas;
- **backgrounds and 3D**: GPU backgrounds, confetti, dust, sparks, 3D screenshot cards, 3D titles;
- **42 GPU shader transitions** from gl-transitions (ink, watercolor, film burn, whip pan, VHS…).

It never generates AI voices. For narration, record your voice on the phone, and the music ducks under it, or
use an external tool the agent suggests, labelled free or paid.

## How it works
`SKILL.md` routes each request to a workflow; the agent writes a project file (a JSON edit list) and renders it
with `scripts/vstudio.py`, a dependency-free Python engine that drives **ffmpeg** and the **Chrome/Edge** you
already have (headless, for frame-accurate captions and motion graphics). It checks a contact sheet of the
result before delivering.

## Install

**Easiest:** paste the prompt from [INSTALL_PROMPT.md](INSTALL_PROMPT.md) into your agent. It runs `vstudio setup`,
shows **one list** of everything missing (free, open-source only, with sizes) and installs it after a single yes.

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

Install everything at once: `python3 scripts/vstudio.py setup` (shows the list) → `setup --yes`. Check anytime: `python3 scripts/vstudio.py doctor` · full test: `python3 scripts/vstudio.py selftest`.

## Example prompts
- `Add dynamic captions in the top-creator style to ~/Desktop/video.mp4, highlight words in yellow.`
- `Edit this like a documentary: cinematic color, names on screen, calm music underneath.`
- `Remove all pauses and filler words, clean the audio, add zooms on key moments and captions. Vertical for Reels.`
- `Cut this 1-hour podcast into 5 vertical shorts with the best moments, each with a catchy title at the start.`
- `Turn this into a high-converting Instagram ad: 30% off until Sunday, CTA "Link in bio". Make 9:16 and 4:5.`
- `Create a professional animation for my brand. Logo at ~/Desktop/logo.png, colors #0F172A and #F97316.`
- `Make a product presentation with motion graphics for my app using these 4 screenshots.`
- `Add cinematic transitions and sound effects between these 8 travel clips, cutting on the beat of this song.`
- `Make a 30-second vertical video explaining compound interest, editorial style, no one on camera.`
- `Turn these survey results into a video with charts for LinkedIn.`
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
- macOS (Apple Silicon), Python 3.14, ffmpeg 9: `tests/smoke.py --full` renders every library item (194 renders),
  runs every shortcut command and the 11 example projects. Speech-to-text tested with whisper-ctranslate2 and whisper.cpp.
- Cold-start tests: two fresh agents with nothing but the skill handled real requests end to end (~8 min each);
  the friction they reported was fixed.
- Install paths verified against the public repo: `git clone`, `npx skills add` (Claude Code + Codex), the Claude
  Code plugin marketplace and `gemini skills install`.
- Windows and Linux run in GitHub Actions on every change.

## Contributing & license
Library items are data files — see [CONTRIBUTING.md](CONTRIBUTING.md) and [references/extending.md](references/extending.md).
MIT — see [LICENSE](LICENSE) and [THIRD_PARTY.md](THIRD_PARTY.md).
