# Project file format (`project.json`)

A project is a JSON edit list. `vstudio render project.json` turns it into a video. Paths are relative to the
project file. Times accept seconds (`12.5`), `"1:02.5"` or `"500ms"`. Every key except `clips` is optional.

```jsonc
{
  "title": "Optional note for humans",
  "output": { "preset": "reels", "path": "final.mp4" },   // preset: vstudio list presets
  "canvas": { "width": 1080, "height": 1920, "fps": 30, "background": "#000000" }, // overrides preset size

  "clips": [                                   // the main track, played in order
    { "src": "raw/take1.mp4", "in": 3.2, "out": 9.8,       // trim (seconds in the source)
      "fit": "cover",                          // cover (crop to fill, default) | blur (blurred background) | contain (bars) | stretch
      "focus_x": 0.5, "focus_y": 0.4,          // where to keep when cropping (0 = left/top, 1 = right/bottom)
      "speed": 1.0, "volume": 1.0, "mute": false,
      "look": { "id": "natural-pop", "strength": 0.6 },   // optional per-clip color (before the global look)
      "effects": [                             // times are relative to THIS clip (after trim and speed)
        { "id": "punch-zoom", "start": 1.2, "end": 2.4, "params": { "amount": 0.2, "fx": 0.5, "fy": 0.35 } },  // fx/fy = zoom target
        "film-grain"                           // no start/end = whole clip
      ],
      "transition": { "id": "whip-left", "duration": 0.3 }   // transition INTO the next clip ("cut" = none)
    },
    { "image": "photos/beach.jpg", "duration": 4, "motion": "slow-zoom" },  // motion: any effect id or "none"
    { "color": "#101018", "duration": 1.5 },
    { "template": "title-card", "duration": 4, "params": { "title": "Capítulo 1" } }  // full-screen motion graphic
  ],
  "default_transition": "cut",                 // applied where a clip has no "transition"

  "look": { "id": "teal-orange", "strength": 0.8 },   // color look for everything (or a path to a .cube LUT)
  "effects": [ { "id": "vignette" }, { "id": "flash", "start": 10.0 } ],  // on the whole timeline (timeline time)

  "overlays": [                                // on top of the timeline (timeline time)
    { "template": "lower-third", "start": 2, "duration": 4, "params": { "title": "Ana", "subtitle": "CEO" } },
    { "image": "logo.png", "start": 0, "end": 30, "position": "top-right", "width": 0.18, "opacity": 0.9 },
    { "video": "broll.mp4", "start": 5, "duration": 3, "position": "center", "width": 0.6 }   // picture-in-picture
  ],

  "captions": {                                // animated captions (needs a browser; auto needs speech-to-text)
    "style": "bold-pop",                       // vstudio list captions
    "source": "auto",                          // "auto" (transcribe the FINAL edit) | words.json | .srt | .vtt
    "language": "pt", "model": "small",
    "max_words": 3,                            // words per caption group (style default if omitted)
    "remove_fillers": true,                    // drop "é...", "tipo", "um", "uh"
    "replace": { "cloud": "Claude" },          // fix recurring transcription mistakes
    "params": { "active_color": "#00e676", "y": 0.62 }   // style overrides (see library/captions/<id>.json)
  },

  // "brand": "auto"  ← the saved business profile (marca/MARCA.md): style, colors, fonts, logo, @, site, CTA
  "audio": {
    "music": { "src": "music.mp3", "volume": 0.18, "duck": true, "fade_in": 1, "fade_out": 2, "start": 0 },
    "voice": { "src": "narracao.m4a", "start": 0, "volume": 1 },   // recorded narration over scenes (ducks the music)
    "sfx": [ { "id": "whoosh", "at": 3.1, "volume": 0.7 }, { "src": "my_sound.wav", "at": 8 } ],
    "auto_transition_sfx": true,               // add each transition's suggested sound automatically
    "denoise": true, "enhance_voice": true,    // clean the clips' own audio
    "normalize": true, "loudness": -14         // LUFS target (social -14, broadcast -23, web -16)
  }
}
```

## Timing rules

- Timeline length = sum of clip lengths − transition overlaps. Transition durations are capped at 45% of the
  shorter neighbouring clip.
- Clip `effects` use clip time; top-level `effects`, `overlays`, `sfx` and `music.start` use timeline time.
- To place something "when the person says X", transcribe the source (`vstudio transcribe`), find the word's
  `start`, then convert: timeline time = (word.start − clip.in) / speed + start of that clip on the timeline.
  Simplest: render once without it, transcribe the output (`vstudio transcribe out.mp4`), use those times.
- With `captions.source: "auto"` the transcription is made on the edited timeline, so timings match the cuts.
  Whisper can still drop or merge a word at a hard cut (often the very first word): check the `.words.json`
  written next to the output, fix it, and re-render with `"source": "<that file>"`. Best: reuse the source's
  words remapped by `vstudio cut-silence --tight` / `--words`.
- Image/logo params of motion templates take file paths (relative to the project file) — they are converted
  to file URLs automatically.

## Validation
`vstudio render` checks the file first (`vstudio validate` does only that): unknown keys, effects, templates,
transitions, looks, caption styles **and unknown parameter names** are rejected with the list of valid names.

## Outputs

Next to the video the renderer writes `<name>.words.json` and `<name>.srt` when captions were used (upload the
`.srt` to YouTube/LinkedIn for accessibility). Use `--preset` to render the same project in another format: motion
templates and captions re-layout automatically for 9:16, 1:1, 4:5 and 16:9.
