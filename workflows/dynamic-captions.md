# Workflow: dynamic captions ("legendas dinâmicas", creator-style subtitles)

**Style:** criador (vertical) or editorial/documental (horizontal); the style designs the captions — only pick a caption `style` explicitly if the user asks for a specific look. Start from the user's reference if they gave one (`briefing.md`).

**Goal:** word-synced animated captions that look like top creators' videos, plus an `.srt` file.

## Defaults (don't ask unless unclear)
- Vertical/social video → style `bold-pop`, 3 words per group. Horizontal/long-form/corporate → `clean`.
- Language: the language the person speaks (ask only if you can't tell). Model `small` (use `medium` for hard
  audio, `base` for a quick draft).
- Remove fillers: yes for social, no for interviews/documentaries.

## Style picker (say it in plain words to the user)
| They say… | Style |
|---|---|
| "estilo dos grandes criadores", "viral", "Hormozi", "MrBeast", "TikTok" | `bold-pop` (yellow active word) or `one-word` (hype) |
| "palavra destacada num box", "educacional" | `highlight-box` |
| "karaokê", música, letra | `karaoke` |
| "discreta", "elegante", "minimalista" | `minimal-lower` or `clean` |
| documentary / cinematic | `documentary` |
| news / urgent | `news` · gaming/tech | `neon` · suspense/story | `typewriter` |

## Steps
1. `vstudio doctor` → needs a browser and a speech-to-text engine. If speech-to-text is missing, explain and ask
   to install (see `references/captions.md`; recommended: `uv tool install --python 3.12 whisper-ctranslate2`).
2. Quick path: `vstudio captions input.mp4 --style bold-pop --language pt --remove-fillers -o input_legendado.mp4`
3. Check spelling: open `input_legendado.words.json` (or the `.srt`). Names, brands and jargon are the usual
   mistakes. To fix, edit the words in that file and re-render with `--words input_legendado.words.json`
   (no re-transcription), or use a project with `"replace": {"wrong": "right"}`.
   Tip: pass `--prompt "Claude, Hormozi, CapCut"` to `vstudio transcribe` to bias spelling.
4. `vstudio sheet input_legendado.mp4` → captions readable, not covering the face, inside the safe zone
   (vertical: keep them between 55% and 75% of the height; adjust with `"params": {"y": 0.62}`).
5. Deliver the video + `.srt` (tell them the `.srt` can be uploaded to YouTube/LinkedIn).

## Customizing (all via `--params` JSON or the project `captions.params`)
`active_color`, `color`, `size` (fraction of the short side, 0.085 = big), `y` (0–1 from top), `y_landscape`,
`uppercase`, `stroke`, `stroke_color`, `box_color` (highlight-box), `font` (CSS family, e.g. `"Anton"` after
`vstudio fonts install`). Brand colors: use their hex colors for `active_color`/`box_color`.

Word times in a words file are **timeline times of the video they were made from**. Inside a project, point
`captions.source` to a words file that matches the edited timeline (e.g. the one written by `cut-silence --tight`,
or the `<output>.words.json` written next to every captioned render — edit it and re-render to fix words).

## Combine with other edits
Use a project file (see `examples/projects/talking-head-shorts.json`): cut silences, punch-zooms on key words,
captions with `"source": "auto"` (transcribes the final edit so timings always match), music with ducking.
