# Motion recipes (which template for which intent)

Short, copyable params. Every template also takes the project `style` (colors, fonts, motion speed).
Full parameter lists: `vstudio show motion <id>`. Visual check of one: `vstudio motion <id> --params '{...}' --still 2`.

## Rules that save a re-render
- **Numbers:** `1028`, `1.028` and `1.234.567` are read as thousands (Brazilian writing); decimals use a comma
  (`10,5`) or a dot with 1–2 decimals (`10.5`). Plain integers are always safe.
- **Stills:** `--still` must fall inside the template's length (`default_duration` in `vstudio show motion <id>`);
  the last ~0.5 s is the exit animation. Use about half the duration.
- **Don't stack centered pieces:** scenes like `word-stack`, charts and `quote-kinetic` fill the middle of the
  frame; overlays such as `cta-end` or `headline` also sit near the middle. Give the CTA its own clip
  (`end-screen`, or a `color`/`shader-background` clip with the `cta-end` overlay) instead of laying it over a scene.
- **Brand accent on a still:** `vstudio motion <id> --style '{"id":"editorial","accent":"#8A2B1D"}' --still 2`.

## Kinetic type
- Hook, one word per line: `{"template":"word-stack","duration":3.5,"params":{"text":"Pare de editar no escuro","highlight":"escuro"}}`
- Place/title over b-roll: `overlays: [{"template":"letter-cascade","start":0.5,"duration":3,"params":{"text":"Lisboa","subtitle":"dia 3"}}]`
- Quote: `{"template":"quote-kinetic","duration":6,"params":{"quote":"...","author":"..."}}`
- Top N: `{"template":"list-countdown","duration":8,"params":{"title":"3 erros","items":["...","...","..."],"order":"down"}}`
- Code: `{"template":"typing-code","duration":6,"params":{"code":"pip install x\nx --help","language":"bash","filename":"terminal"}}`

## Data (numbers accept 1.234,5 or 1,234.5; `data` also accepts "Jan: 120" strings)
- Ranking: `{"template":"bar-chart","params":{"title":"...","data":[{"label":"A","value":42},...],"suffix":"%"}}`
- Trend: `{"template":"line-chart","params":{"data":["Jan: 1200","Fev: 1900","Mar: 3600"],"prefix":"R$ "}}`
- Share: `{"template":"donut-chart","params":{"data":[{"label":"Anúncios","value":45},...]}}`
- One %: `{"template":"progress-ring","params":{"value":87,"label":"dos clientes voltam"}}`
- Before/after: `{"template":"comparison-bars","params":{"left_label":"Antes","right_label":"Depois","rows":[{"label":"Retenção","left":31,"right":58}]}}`
- History/roadmap: `{"template":"timeline","params":{"items":["2019: Começo","2023: Curso","2026: Estúdio"]}}`

## Icons, shapes, Lottie
- Concept icon: `overlays: [{"template":"icon-draw","params":{"icon":"dinheiro","label":"Mais margem"}}]` (icons: `vstudio icons search <palavra>`)
- Benefits: `{"template":"icon-list","params":{"items":[{"icon":"clock","title":"...","text":"..."}]}}`
- Abstract: `{"template":"shape-morph","params":{"steps":[{"shape":"circle","label":"Ideia"},{"shape":"star","label":"Resultado"}]}}`
- Vector logo: `{"template":"logo-draw","params":{"logo":"marca.svg","tagline":"..."}}`
- Lottie file: `overlays: [{"template":"lottie","params":{"file":"anim.json","x":0.8,"y":0.2,"size":25}}]` — only files the user owns or may reuse.

## Hand-drawn
- Point at something: `overlays: [{"template":"annotate","start":2,"duration":3,"params":{"shape":"circle","x":0.55,"y":0.3,"w":0.3,"h":0.12,"note":"aqui"}}]`
  shapes: circle, box, underline, arrow (x,y = start; w,h = travel), cross, highlight. Find coordinates with `vstudio frame in.mp4 <t>`.
- Flow: `{"template":"sketch-diagram","params":{"nodes":["Grava","Edita","Publica"]}}`
- Tutorial steps: `{"template":"step-explainer","params":{"steps":[{"title":"...","text":"..."}]}}`
- Formula: `{"template":"formula","params":{"tex":"M = C(1+i)^t","caption":"..."}}`

## Backgrounds and 3D (need WebGL except particles)
- Backdrop: `{"template":"shader-background","params":{"field":"grain-gradient","title":"Capítulo 1"}}` — fields: grain-gradient, waves, noise-flow, dots.
- Particles: `overlays: [{"template":"particles","params":{"kind":"confetti"}}]` — dust, confetti, sparks, snow.
- Screenshot/product: `{"template":"card-3d","params":{"image":"print.png","title":"..."}}`
- 3D title: `{"template":"text-3d","params":{"text":"2026"}}`

## Shader transitions (gl-transitions, MIT; simple fallback when there is no WebGL)
Calm: `film-dissolve`, `ink-bleed`, `watercolor`, `defocus`, `bokeh`, `smoke`, `photo-develop`, `perlin-dissolve`.
Energetic: `whip-pan`, `whip-tilt`, `whip-spin`, `cross-zoom`, `lens-push`, `stretch-slide`, `tangent-blur`.
Brand/product: `light-wipe`, `light-streaks`, `directional-warp`, `shutter`. Retro/tech: `vhs-tracking`, `glitch-bands`,
`glitch-displace`, `halftone`, `film-leader`, `tv-off`. Extras (gimmicks, sparingly): `cube`, `page-curl`, `paper-tear`, `shatter`, `swirl`.
`"transition": {"id": "whip-pan", "duration": 0.4, "params": {"blur": 0.6}}` — shader params: see the `.glsl` header (`vstudio show transitions whip-pan` → `gl`).
