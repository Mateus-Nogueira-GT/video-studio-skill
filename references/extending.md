# Extending the library

Everything in `library/` is data. Add a file and it appears in `vstudio list` and the catalog — no code changes.
After adding, run `python3 tests/smoke.py --only <id>` and `python3 scripts/build_library_docs.py`.

## New effect — `library/effects/<id>.json`
```json
{
  "id": "my-effect", "name": "Human name", "category": "motion|light|texture|retro|stylize|color|utility",
  "description": "What it looks like.", "use_when": "When an editor would use it.",
  "params": {"amount": {"default": 0.2, "description": "..."}},
  "filter": "eq=contrast='1+{amount}'",
  "requires_filters": ["eq"], "cost": "fast|medium|slow", "license": "MIT (original recipe)"
}
```
- `filter` is an ffmpeg filter chain for ONE video stream that must keep the frame size. Placeholders:
  `{W} {H} {FPS} {start} {end} {dur}` + every param. Hex colors also give `{name_r} {name_g} {name_b}`.
- Need several streams? Use `"graph"` instead with `{in}` / `{out}` labels and `{u}` for unique internal labels
  (see `glow.json`, `light-leak.json`).
- `"computed": {"x": "W*0.1"}` = simple arithmetic evaluated in Python before filling the template.
- Time windows: by default the engine applies the effect only between `start` and `end` (it blends the
  processed copy over the original). Set `"self_timed": true` if your expressions already use `{start}/{end}`
  (e.g. zooms). `"gate_extra"` adds a flicker condition (see `glitch.json`).

## New transition — `library/transitions/<id>.json`
`{"id", "name", "description", "use_when", "xfade": "<ffmpeg xfade name or custom>", "expr": "<only for custom>",
"duration": 0.5, "a_tail": [{"id": "effect", "params": {}}], "b_head": [...], "suggested_sfx": "whoosh"}`.
`a_tail`/`b_head` apply effects to the end of the outgoing / start of the incoming clip during the transition.
Custom expressions use xfade variables `A`, `B`, `X`, `Y`, `W`, `H`, `P` (progress, 1 → 0).

## New look — `library/looks/<id>.json`
`"grade"` keys: `exposure` (stops), `temperature`/`tint` (−1..1), `contrast`, `saturation`, `gamma`, `lift`,
`fade` (lifted blacks), `bw`, `split_shadows`/`split_highlights` (hex) + `split_strength`. A 33³ `.cube` LUT is
generated and cached. Users can also pass any `.cube` file path as a look.

## New sound effect — `library/sfx/<id>.json`
`"source"`: an ffmpeg lavfi source — usually `aevalsrc='<math of t>':d=<seconds>:s=48000` or `anoisesrc` — and
optional `"filter"` (audio chain). Synthesized sounds are original and royalty-free. To ship a recorded sample
instead, it must be CC0 (record the source URL in the JSON).

## New caption style — `library/captions/<id>.json`
`mode` (`pop`, `box`, `karaoke`, `word`, `clean`, `documentary`, `typewriter`, `neon`), `max_words`, `max_chars`,
`style` (font, weight, size, color, active_color, stroke, stroke_color, shadow, box_color, box_bg, y, y_landscape,
uppercase, pop, active_scale, dim_future, glow, letter_spacing, italic).

## New motion template — `library/motion/<id>/index.html` + `template.json`
Any HTML/CSS/SVG/Canvas page works if it is a **pure function of time**:
```html
<link rel="stylesheet" href="../_runtime/base.css">
<script src="../_runtime/vs-runtime.js"></script>
<div class="title" data-text="title">Default text</div>   <!-- param binding -->
<style>.title { color: var(--accent); animation: in .6s cubic-bezier(.2,.9,.2,1) both,
  in .4s reverse both calc(var(--vs-duration) - .4s); }  /* exit timed from the end */</style>
```
- Params arrive in `window.VS_PARAMS` and as CSS variables `--<param>`; `data-text`, `data-src`, `data-show`
  bind them to elements. `--vs-width`, `--vs-height`, `--vs-duration`, and root classes `vs-portrait`,
  `vs-landscape`, `vs-square` help responsive layouts.
- `data-class="style"` adds the class `style-<value>` (handy for enum params like `style: "bold"`).
- **Param naming:** every string/number param also becomes a CSS variable `--<name>`, so a text param and a
  color variable must not share a name — name colors `accent`, `text_color`, `panel`… and texts `title`, `label`…
- Param `type` convention in `template.json`: `text`, `color`, `number`, `boolean`, `enum` (+ `options`),
  `array`, `image` (local paths are converted to file:// URLs automatically).
- **Entrance + exit pattern:** put the entrance on the inner element (`both`) and the exit on an outer wrapper
  with `forwards` and a delay of `calc(var(--vs-duration) - Xs)`. A reversed copy of the entrance with `both`
  would hold the end state from t=0 and hide the entrance.
- All animations are frozen at t=0 before `vsSetup` runs, so measuring layout there is stable.
- CSS animations/transitions and Web Animations are paused and seeked automatically each frame.
- JS-driven motion: `window.vsSetup = vs => { vs.onSeek(t => { /* set styles from t */ }); }`. Never use
  `setTimeout`, `Date.now()`, `requestAnimationFrame` timing, or random numbers without a fixed seed.
- `kind`: `overlay` (transparent background, composited over video) or `scene` (full-frame clip).
- No external network resources (CDNs) — renders must work offline. Bundle only MIT/Apache/OFL assets.
- Test: `python3 tests/render_template.py <id> --size 1080x1920` and `--size 1920x1080`, then view the sheet.

## New workflow
Add `workflows/<name>.md` (goal, what to ask, recipe table, steps, checklist) and a row in the router table of
`SKILL.md`. Add a runnable example to `examples/projects/`.

## New external tool in the catalog
Add an entry to `catalog/tools.json` (schema enforced by `scripts/build_catalog.py`), run
`python3 scripts/build_catalog.py`, and if it's an engine the agent should drive, a page in `references/engines/`.
