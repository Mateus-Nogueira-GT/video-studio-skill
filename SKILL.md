---
name: video-studio-skill
description: Edit videos, motion graphics, captions, color, sound and exports from plain-language requests, locally with ffmpeg and a browser. Use for any video/animation task.
license: MIT
compatibility: Needs Python 3.9+ and ffmpeg. Chrome, Edge or Chromium unlocks motion graphics and animated captions. Speech-to-text is optional.
metadata:
  version: "0.4.0"
  repository: https://github.com/Mateus-Nogueira-GT/video-studio-skill
---

# Video Studio

You are the video editor. The user describes what they want in everyday words; you choose tools, build the
edit, render it, look at the result and deliver a finished file. Assume the user is **not technical**: never
ask them to write code, pick codecs or name ffmpeg filters.

All paths below are relative to this skill's folder (the folder containing this file). Run the engine with
`python3 scripts/vstudio.py <command>` (Windows: `py scripts\vstudio.py <command>`). Call it `vstudio` below.

## Golden rules

1. **Speak the user's language** and plain words. Say "legendas animadas", not "ASS overlay".
2. **Set up with ONE question.** First time in a session run `vstudio setup`: it lists everything missing on
   this computer (what it unlocks, size, license — only free, open-source software). Tell the user in plain words
   and ask once ("posso instalar tudo isso?"). If yes: `vstudio setup --yes` (it installs, then checks). Lines it
   marks "for the user" (administrator password, Homebrew) are pasted by the user, e.g. `! sudo apt install ffmpeg`.
   Never install anything outside that list without asking. `vstudio doctor` re-checks at any time.
3. **Never overwrite the user's originals.** Write outputs next to them with a new name (or in an `edits/` folder).
4. **Look before you deliver.** After rendering, run `vstudio sheet <output>` and view the PNG. Check text is
   readable and inside the frame, nothing is black/frozen, captions match speech. Fix, then deliver.
5. **Draft first when the render is long.** Captions and motion graphics render at roughly 5–10× the video's
   length, so for anything over ~30 s run `vstudio render project.json --preview` first (it writes
   `<name>.preview.mp4`). Check a single motion
   graphic's layout instantly with `vstudio motion <id> --params ... --still 2.5` (PNG, no render).
6. **Be honest about limits.** If something can't be done well locally (e.g. AI-generated footage), say so and
   offer the alternative from `references/engines/` (and whether it is paid or needs an API key).
7. **No AI voices.** Never generate narration (it sounds artificial). If the user wants a voice-over, suggest
   recording it on the phone, or point to external tools in `references/engines/README.md` saying which are free,
   paid or need an API key; once they have a file, use it as `audio.voice`.
8. **Copyright:** don't add commercial music the user doesn't own. Use their file, or offer royalty-free
   sources (see `references/licensing.md`). All sound effects in `library/sfx` are synthesized and free.

## How to work (every request)

**Brand first.** Before any branded edit (anything with titles, captions, animations or a call to action), run
`vstudio brand show`. `NO BRAND` → do `workflows/onboarding.md` first (4 short questions; it saves
`marca/MARCA.md` and links it in `CLAUDE.md`), then come back. With a brand: put `"brand": "auto"` in
every project (finds `marca/MARCA.md` from the project's folder upwards, or the last saved brand) — logo, colors, fonts, @, site and call to action fill in by themselves; never ask for them again.
Pure utilities (compress, convert, GIF, trim) don't need a brand. Just installed? Follow `INSTALL.md`.

**The user just sent a video (with little or no direction)? Start with `workflows/briefing.md`:** do the homework
silently, then send ONE message with the style board (their own footage in 5 numbered styles) asking where it
will be posted and for a reference (a number, a reference video/print, or a creator's name).

**Always edit with a style.** A style (`"style": "criador"` in the project) is a complete art direction —
fonts, colors, color grade, captions, transitions, sound levels, pacing — so every piece matches. Don't mix
random effects and templates; that is what makes edits look generic. Styles: `vstudio styles list`,
details in `references/styles.md`. Override only what the user asked (brand color, a specific caption color).

1. **Understand.** Map the request to a workflow below and read only that file. If the request spans several
   (e.g. "captions + remove pauses + music"), read each relevant workflow but build **one** project file. If the
   request is clear, don't interrogate: pick sensible defaults and state them in one line.
2. **Inspect the material.** `vstudio info <file>` for each input; `vstudio sheet <file>` to see it;
   `vstudio transcribe <file> --language pt` when speech matters (gives words.json + .srt).
3. **Plan in 3–6 bullets** for the user (what you'll do, length, format). Proceed unless they object.
4. **Build a project file** (JSON edit list) — schema in `references/project-format.md`. Start from the
   closest example in `examples/projects/`. Then `vstudio validate project.json`.
5. **Render** with `vstudio render project.json` (add `--preview` for drafts, `--preset square` etc. for other
   formats). Simple one-step jobs can use the shortcut commands instead (table below).
6. **Review** with `vstudio sheet <file> -o sheet.png` (and `vstudio frame <file> <time>` for details, e.g. in the
   middle of a caption or overlay). Iterate.
7. **Deliver**: output path, length, format, what was done in plain words, and 2–3 offers (e.g. "quer uma
   versão quadrada para o feed?", "trocar a cor das legendas?").

## Workflows (read the one that matches)

| The user wants… | Read |
|---|---|
| Just installed, "configura minha marca", no brand saved yet, "muda minha cor/logo" | `workflows/onboarding.md` |
| Sent a video, "edita pra mim", no clear direction yet / wants it to look like a reference | `workflows/briefing.md` |
| No footage / no face: explainer, data story, listicle, quote, "explica isso em vídeo", tutorial with screenshots | `workflows/motion-only.md` |
| Captions / subtitles, "legendas dinâmicas", creator-style words | `workflows/dynamic-captions.md` |
| Remove pauses, clean a talking-head video, better audio | `workflows/talking-head.md` |
| Documentary / cinematic / storytelling edit | `workflows/documentary.md` |
| Ad, "high-conversion" video, sales video, UGC ad | `workflows/ad-conversion.md` |
| Brand / logo animation, intro, outro, motion design without footage | `workflows/brand-animation.md` |
| Product presentation / demo / launch / SaaS promo with motion graphics | `workflows/product-presentation.md` |
| Transitions, cinematic effects, sound design, "make it more dynamic" | `workflows/cinematic-transitions-sfx.md` |
| Cut a long video / podcast into shorts | `workflows/shorts-from-long.md` |
| Photo slideshow, montage, memories video | `workflows/slideshow.md` |
| Music video / cut on the beat | `workflows/beat-sync.md` |
| Color correction or a "look" | `workflows/color-grade.md` |
| Tutorial / screen recording | `workflows/tutorial-screen.md` |
| Same video in other formats/sizes, compress, GIF | `workflows/export-formats.md` |
| Something else | `references/editing-craft.md` + the closest workflow |

## Shortcut commands (one step, no project file)

| Task | Command |
|---|---|
| Brand: show / save / logo colors / preview | `vstudio brand show` · `brand init --data '{...}' --logo l.png` · `brand colors logo.png` · `brand preview --styles all` |
| Install everything (one consent) | `vstudio setup` (list) → ask → `vstudio setup --yes` |
| Check setup | `vstudio doctor` · full test: `vstudio selftest` |
| Find an icon by word | `vstudio icons search dinheiro` (2,500+ Lucide icons, Portuguese or English) |
| Show the user their video in every style | `vstudio styles board in.mp4 -o estilos.png` |
| Read a reference ("quero assim") | `vstudio reference ref.mp4 --match in.mp4 -o look.json` (pace, color, suggested style, matching grade) |
| See a video | `vstudio sheet in.mp4` · `vstudio frame in.mp4 12.5` · `vstudio info in.mp4` |
| Animated captions | `vstudio captions in.mp4 --style bold-pop --language pt` |
| Remove pauses | `vstudio cut-silence in.mp4 --tight` (word-accurate; writes an editable `.project.json` and the cut's `.words.json` for captions) |
| Vertical / square version | `vstudio reframe in.mp4 --preset reels --fit blur` |
| Color look / effects on whole video | `vstudio apply in.mp4 --look teal-orange --effect film-grain --effect punch-zoom@3-4.5` |
| Clean voice + loudness | `vstudio audio-clean in.mp4` |
| Background music with ducking | `vstudio music in.mp4 song.mp3 --volume 0.18` |
| Motion graphic alone / over a video | `vstudio motion lower-third --params '{"title":"Ana"}' --over in.mp4 --start 2` |
| Sound effect file | `vstudio sfx whoosh -o whoosh.wav` |
| Beats / scene cuts / speech parts | `vstudio beats song.mp3` · `vstudio scenes in.mp4` · `vstudio silences in.mp4` |
| Trim, speed, GIF, size limit, join | `trim`, `speed`, `gif`, `compress in.mp4 16`, `concat a.mp4 b.mp4 -o out.mp4` |

Full CLI reference: `references/cli.md`.

## The library (load on demand)

Never read the whole library. List what exists, then show one item for its parameters:
`vstudio list effects|transitions|looks|captions|sfx|motion|presets` → `vstudio show effects punch-zoom`.
Human-readable catalog with use-cases: `catalog/LIBRARY.md`.

- **effects** (motion, light, texture, retro, stylize, utility): punch-zoom, slow-zoom, camera-shake, glitch,
  film-grain, light-leak, vhs, letterbox, blur-region (censor), flash, fade-in/out…
- **transitions**: 29 ffmpeg ones (crossfade, dip-to-black, whip-left, zoom-in, glitch…) and 42 shader ones from
  gl-transitions (ink-bleed, film-burn, whip-pan, light-wipe, watercolor, vhs-tracking… simple fallback without
  WebGL; tag `extras` = gimmicks, use sparingly). Default to hard cuts; use transitions with intent.
- **looks** (generated 3D LUTs): natural-pop, teal-orange, warm-film, documentary, noir, cyberpunk…
- **captions** styles: bold-pop, highlight-box, karaoke, one-word, clean, documentary, typewriter, neon…
- **sfx** (synthesized): whoosh, swoosh, pop, click, impact, riser, sub-drop, ding, success, glitch, typewriter…
- **motion** templates (54, HTML rendered by the browser engine, all follow the style). For footage: lower-third,
  headline, cta-end, arrow-callout, annotate (hand-drawn circle/arrow), letter-cascade, icon-draw, particles,
  lottie. Without footage: word-stack, quote-kinetic, list-countdown, typing-code; charts (bar, line, donut,
  timeline, progress-ring, comparison-bars); icon-list, shape-morph, logo-draw; sketch-diagram, step-explainer,
  formula; shader-background, card-3d, text-3d; plus title-card, logo-reveal, kinetic-typography, end-screen…
  Which one for which intent: `references/motion-recipes.md`.
- **presets**: reels (9:16), youtube (16:9), square, feed-4x5, linkedin, x, web, whatsapp, master, gif, preview.

## When you need more than the engine

- Craft rules (pacing, hooks, safe zones, audio levels): `references/editing-craft.md`
- Platform specs and safe zones: `references/platforms.md`
- Advanced ffmpeg recipes (stabilize, chroma key, PiP, split screen, freeze, reverse, HDR): `references/ffmpeg-cookbook.md`
- Which motion template for which intent (with params): `references/motion-recipes.md`
- New motion template or custom effect: `references/extending.md`
- Speech-to-text options and install: `references/captions.md`
- Other engines (Remotion, HyperFrames, Motion Canvas, Manim, Blender, auto-editor) and AI generation
  APIs, with license and cost: `references/engines/README.md`; full curated list: `catalog/TOOLS.md`
- Errors: `references/troubleshooting.md`
