# Changelog

## 0.4.0 — 2026-12-07
Brand first: install, register the business, then edit.
- **One-line install for Claude Code.** The user pastes "Instale e configure a skill de vídeo: <link>" and the
  agent follows the new `INSTALL.md`: get the skill, install the programs with one consent, then register the
  brand right away.
- **Onboarding** (`workflows/onboarding.md`): 4 short questions for beginners — the business and its audience;
  logo, colors and font; @, site and call to action; then a style chosen from a picture of their own brand in the
  5 styles.
- **`marca/MARCA.md`** (`vstudio brand`): a readable brand file saved in the project. The logo and font files
  are copied next to it, and a line `@marca/MARCA.md` is added to `CLAUDE.md`, so every conversation knows the
  business.
  - Subcommands: `brand show`, `brand init` (merges updates), `brand colors logo.png`, `brand preview --styles all`.
- **`"brand": "marca/MARCA.md"` in projects**: colors, the brand's own font files, logo (logo-reveal, logo-bug),
  @, site and call to action fill every template automatically. Per-template keys keep the CTA out of
  unrelated text.
- `vstudio motion --brand auto` for stills. `SKILL.md` checks for a brand before any branded edit, and the briefing
  no longer asks for logo or colors.
- Fix: overriding a style's text color (`ink`) also overwrote templates' `text` param.
- From an end-to-end test (a fresh agent playing a bakery owner):
  - **Demo copy:** template placeholder text ("Garanta sua vaga hoje", "Feito para durar") never appears in
    branded videos.
  - **`"brand": "auto"`:** finds the brand from any subfolder.
  - **Briefing:** with a saved brand and a known platform, the agent goes straight to the plan.
  - **Previews and setup:** the brand preview uses the style's background, and `setup` checks only the fonts
    the styles use.

## 0.3.1 — 2026-12-07
Fixes from a cold-start test: a fresh agent made a faceless Reels from one sentence using only the docs.
- Chart numbers: `1.028` and `1.234.567` are read as thousands (Brazilian writing). They were read as decimals
  before. A shared parser `vs.num` is used by every chart, with a new test.
- `line-chart` no longer repeats the last label next to the end value.
- `render --preview` writes `<name>.preview.mp4`, so drafts never overwrite the final file.
- `motion --still` beyond the exit animation moves to a visible frame. `motion --style` accepts JSON with an
  accent override.
- Docs:
  - `motion-recipes.md` gained a "rules that save a re-render" section: numbers, still times, not stacking
    centered pieces, brand accents.
  - `motion-only.md` now says where music comes from: the user's file, the platform's own library, or
    royalty-free tracks. The bundled test tone is never delivered.

## 0.3.0 — 2026-12-07
Faceless videos and one-step setup.
- **24 new motion templates** that need no one on camera, all driven by the 5 styles and deterministic per frame:
  - kinetic type: word-stack, letter-cascade, quote-kinetic, list-countdown, typing-code;
  - data: bar-chart, line-chart, donut-chart, timeline, progress-ring, comparison-bars;
  - icons and shapes: icon-draw, icon-list, shape-morph, logo-draw, lottie;
  - hand-drawn: annotate, sketch-diagram, step-explainer, formula;
  - backgrounds and 3D: shader-background, particles, card-3d, text-3d.
- **42 shader transitions** from gl-transitions (MIT), rendered on the GPU by the browser engine with exact
  xfade timing. They fall back to a simple transition when WebGL is unavailable.
- **Bundled open-source libraries** (`library/motion/_vendor`, pinned and hash-checked):
  - anime.js, d3, lottie-web, rough.js, flubber, three.js, KaTeX;
  - 2,506 Lucide icons, with `vstudio icons search`, which also accepts Portuguese words.
- **`vstudio setup`**: one list of everything missing (free, open source only, sizes and licenses) and one
  consent, then `--yes` installs and checks. Administrator steps are handed to the user. `INSTALL_PROMPT.md`
  and `SKILL.md` now use it.
- **`audio.voice`**: recorded narration laid over scenes, with music ducking under it. The skill never
  generates AI voices; it points to recording or to external tools instead.
- **New workflow `motion-only.md`** and `references/motion-recipes.md`. The briefing handles "não tenho vídeo".
- 3 new examples (faceless explainer, data story, Top 5 listicle) and a research survey
  (`docs/research/06`). The catalog now lists 302 tools, including rejected ones with the license reason.
- `doctor` reports WebGL. `list` marks templates and transitions that need it.

## 0.2.0 — 2026-12-04
Refinement: from a box of parts to art direction.
- **Styles** (`library/styles`): criador, comercial, editorial, documental, cinema. Each sets fonts, colors,
  color grade, texture, captions, transitions, sound levels and pacing; a project just says `"style": "..."`.
  Brand overrides: `{"id": "comercial", "accent": "#hex"}`.
- **Briefing flow** (`workflows/briefing.md`): the user sends a video, the agent answers with one question and a
  **style board** (`vstudio styles board`) showing their own footage in the 5 styles; or the user sends a
  reference, analyzed by `vstudio reference` (pace, color, suggested style, matching color grade).
- **Typography**: 13 OFL font families downloaded on demand; style tokens injected as CSS variables.
- **Templates redesigned** (23 of 30): no glows, gradients, glassmorphism or bouncy motion; mask reveals,
  hairlines, one accent, measured text fitting, timings scaled by each style's pace.
- Captions step aside while bottom overlays (CTA, offers, name tags) are on screen.
- README rewritten around the new flow.

## 0.1.0 — 2026-12-02
First public version.
- Engine (`scripts/vstudio.py`): project renderer (clips, trims, speed, fit modes, transitions, per-clip and
  global effects, color looks, overlays, animated captions, music with ducking, sound effects, loudness
  normalization, platform presets), 28 shortcut commands, `doctor`, `selftest`.
- Browser motion engine: deterministic frame-by-frame rendering of HTML/CSS templates through the Chrome
  DevTools Protocol, no npm/Playwright needed; works with Chrome, Edge, Chromium and Brave.
- Library: 38 effects, 29 transitions, 18 looks, 10 caption styles, 20 synthesized sound effects, 12 presets,
  30 motion templates (16 overlays, 14 scenes).
- 13 workflows, references, examples, catalog of researched tools, installers and CI on Windows/macOS/Linux.
