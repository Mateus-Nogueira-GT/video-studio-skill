# Workflow: videos without a person on camera ("sem rosto")

**Style:** any. Ask for a reference as in `briefing.md` (without footage, show the board on a generated scene:
`vstudio motion word-stack --params '{"text":"<their topic>"}' --still 2 -o amostra.png` with each of 2–3 styles,
or just describe the 5 styles and let them pick a number).

**Goal:** an explainer, data story, listicle, quote, tutorial or product video built only from motion graphics,
screenshots/photos the user has, music and sound effects (plus their own recorded voice, if they want one).

## 1. Understand the content (one short message if anything is missing)
- Topic and the 3–7 points to make (ask for the script/bullets, or offer to write them from a link/text they give).
- Format: Reels/TikTok (9:16, 20–60 s) or YouTube/LinkedIn (16:9). Length: ~3–5 s per point.
- Voice: **the skill never generates an AI voice** (it sounds artificial). If they want narration:
  - best: they record it on the phone (quiet room, phone 20 cm from the mouth, one take per paragraph) and send it;
  - or they use an external tool they choose — list options from `references/engines/README.md` ("Voice-over"),
    always saying which are free, paid or need an API key; never clone a real person's voice without consent;
  - without a voice: music + on-screen text carries the story (most faceless reels work this way).

## 2. Map each point to a template (see `references/motion-recipes.md`)
| Point is… | Template |
|---|---|
| Hook / big statement | `word-stack`, `big` title via `letter-cascade` over b-roll, `headline` |
| A number | `progress-ring` (a %), `stat-counter`, `stats-slide` (1–3 numbers) |
| Comparison / ranking / trend / share | `comparison-bars`, `bar-chart`, `line-chart`, `donut-chart` |
| A list / steps | `list-countdown` (Top N), `step-explainer`, `icon-list`, `bullet-list` |
| A process / how it works | `sketch-diagram`, `timeline` |
| An idea / concept | `icon-draw` (over a `shader-background` clip or footage), `shape-morph` |
| A quote / testimonial | `quote-kinetic`, `quote-card` |
| Code / tool tutorial | `typing-code`, screenshots on `card-3d`, `annotate` over a screen recording |
| Formula / math / money | `formula` |
| Product without video | `card-3d` (screenshot/photo), `product-showcase`, `text-3d` for the name |
| Opening / closing | `text-3d`, `logo-draw` (SVG logo), `logo-reveal` (PNG), `end-screen`, `cta-end` |
| Celebration / atmosphere | `particles` overlay (confetti, dust, sparks, snow) — once, not everywhere |

Every template takes the style automatically. Check parameters with `vstudio show motion <id>`; icons by word
with `vstudio icons search dinheiro`. Templates marked `needs_webgl` in `vstudio list motion` need WebGL
(`vstudio doctor`); without it pick a 2D one.

## 3. Build the project
- Each point is a scene clip: `{"template": "bar-chart", "duration": 5, "params": {...}}`.
- With a voice file: `vstudio transcribe voz.m4a --language pt`, make each clip last as long as its sentence
  (word timings in `voz.words.json`), add `"audio": {"voice": {"src": "voz.m4a"}, "music": {...}}` (the music
  ducks under the voice automatically) and `"captions": {"source": "voz.words.json"}` if they want captions.
- Without a voice: `audio.music` + `auto_transition_sfx`; durations 3–5 s per point; cut on the beat
  (`vstudio beats song.mp3`) if music drives it. **Music source:** the user's own file; or, for Reels/TikTok,
  deliver without music (sound effects only) and tell them to pick a song inside the app (licensed there, and
  trending audio helps reach); or a royalty-free track from `references/licensing.md`. `examples/media/music.wav`
  is a synthetic test tone — never deliver it.
- Transitions: the style's `soft` between related points, `chapter` between sections; shader transitions
  (`ink-bleed`, `film-burn`, `whip-pan`, `light-wipe`…) at most 2–3 per video.
- Start from `examples/projects/explainer-faceless.json`, `data-story.json` or `listicle-top5.json`.

## 4. Render, look, deliver
`vstudio validate` → `vstudio render project.json --preview` (writes `<name>.preview.mp4`, so the final file is
never overwritten by a draft) → `vstudio sheet` → fix → final render. Check
every chart's numbers against what the user gave you before delivering.
