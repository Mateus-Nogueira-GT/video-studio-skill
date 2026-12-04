# Changelog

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
