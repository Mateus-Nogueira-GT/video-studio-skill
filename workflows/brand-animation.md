# Workflow: brand / logo animation, intros, outros (no footage needed)

**Style:** editorial, comercial or cinema depending on the brand's tone; pass brand colors as style overrides. Start from the user's reference if they gave one (`briefing.md`).

**Goal:** a polished motion-design piece (logo reveal, brand manifesto, intro/outro) built from HTML motion
templates rendered frame-by-frame by the browser engine.

## Ask
Logo file (PNG/SVG with transparent background is best), brand colors (hex), tagline, and format (16:9, 9:16,
1:1). If no logo: use the brand name as text. If no colors: propose 2 palettes and pick one.

## Building blocks
- Scenes (full-frame): `logo-reveal` (styles minimal|bold|glow), `title-card`, `kinetic-typography`
  (manifesto lines), `gradient-background`, `text-mask-reveal`, `end-screen`, `countdown-intro`.
- Overlays on top of scenes/footage: `headline`, `social-handle`, `cta-end`, `logo-bug` (watermark).
- See parameters: `vstudio show motion logo-reveal`. Preview a template alone:
  `vstudio motion logo-reveal --params '{"brand":"Acme","accent":"#ff5a1f"}' --preset youtube`.

## Notes from real runs
- `logo-reveal` shows the logo image **instead of** the brand name; for symbol-only logos set `"show_brand": true`.
- `kinetic-typography`: `*word*` highlights a word; `show_counter` adds "01 / 03" (off by default).
- Sound: `vstudio list sfx` shows each sound's length — a `riser` must END on the reveal (`at = reveal − 2.5`).
  The logo appears ~0.4–0.6 s into `logo-reveal`. No music file from the user → deliver with SFX only and offer
  to add their track or a royalty-free one (`references/licensing.md`).
- Check layout without rendering: `vstudio motion logo-reveal --params '{...}' --still 2` (PNG).
- Vertical versions: re-render with `--preset reels`; keep text out of the top 14% / bottom 35%
  (`references/platforms.md`).

## Recipes
- **5–8 s logo sting:** single clip `{"template":"logo-reveal","duration":6,"params":{...}}` + sfx `riser`
  ending at the reveal moment and `impact` on it (or `sparkle` for soft brands).
- **20–30 s brand film:** `kinetic-typography` (3–5 lines) → footage/photos with brand look →
  `logo-reveal` → `end-screen`. Transitions: `zoom-in`, `flash-white` on beats; cut on music beats
  (`vstudio beats music.mp3`).
- **YouTube intro (3–5 s) / outro (10–20 s with end-screen placeholders):** `title-card`, `end-screen`.

## Custom design
If no template fits, write a new one (HTML/CSS, any animation that can be seeked by time). Contract and
example in `references/extending.md`. Keep motion professional: ease-out entrances, overshoot on pops,
stagger 60–120 ms, hold the logo ≥ 1.5 s, exit faster than entrance.

## Check
`vstudio sheet out.mp4 --count 8` — logo sharp and centered, text not clipped in every aspect ratio you deliver.
