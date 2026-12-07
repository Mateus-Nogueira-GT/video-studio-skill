# 06 — Faceless motion survey (2026-12-07)

Goal: find free, open-source libraries for animation that does not depend on a person on camera, such as
kinetic type, charts, icons, hand-drawn notes, shader transitions, Lottie, 3D, backgrounds and formulas. We
favoured small, well-made projects, including ones discussed on X/Twitter in 2026.

**Method.**
- Discovery came from web searches, including `site:x.com` queries for posts about open-source motion
  libraries and agent skills.
- X itself could not be read directly, because the browser extension was offline during the survey. Posts
  appeared only through search snippets.
- Every candidate was then checked on GitHub through the API for license (SPDX), stars, last push, archived
  status and what it actually is.
- npm license fields and LICENSE texts were read as well, and all 482 gl-transitions shaders had their headers
  scanned.

**Rule for this repo:** only OSI open source, and only code that can be redistributed is bundled. Everything
bundled lives in `library/motion/_vendor/`, with its license and a sha256 in `VENDOR.json`, checked in CI by
`scripts/vendor_libs.py --check`.

## Bundled (vendored)

| Library | License | Version | Used by |
|---|---|---|---|
| [gl-transitions](https://github.com/gl-transitions/gl-transitions) | MIT (1 file BSD-3) | master 2026-12 | 42 shader transitions (`library/transitions/gl`) |
| [anime.js](https://github.com/juliangarnier/anime) | MIT | 5.0.0 | `letter-cascade`, seekable timelines |
| [d3](https://github.com/d3/d3) | ISC | 7.9.2 | `line-chart`, `donut-chart` |
| [lottie-web](https://github.com/airbnb/lottie-web) | MIT | 5.13.0 | `lottie` |
| [rough.js](https://github.com/rough-stuff/rough) | MIT | 4.6.6 | `annotate`, `sketch-diagram`, `step-explainer`, `formula` |
| [flubber](https://github.com/veltman/flubber) | MIT | 0.4.2 | `shape-morph` |
| [three.js](https://github.com/mrdoob/three.js) | MIT | 0.187.0 | `card-3d`, `text-3d` |
| [KaTeX](https://github.com/KaTeX/KaTeX) | MIT (fonts OFL) | 0.19.1 | `formula` |
| [Lucide](https://github.com/lucide-icons/lucide) | ISC | 1.88.0 | 2,506 icons in `library/icons/lucide.json` |

Bundled size is about 3.4 MB of JavaScript plus 0.5 MB of icons. No Node is needed at runtime; the headless
browser the skill already uses runs everything.

Several things were written from scratch instead of bundling a library:
- a text splitter replaces Splitting/SplitType;
- stroke draw-on replaces Vivus;
- seeded particles replace tsParticles;
- GLSL backgrounds replace Vanta/Granim;
- a code tokenizer handles syntax colouring.

Fewer dependencies, and every frame is a pure function of time.

## Considered, not bundled

| Project | License | Why not (yet) |
|---|---|---|
| [mg-styles-15](https://github.com/Vincentwei1021/mg-styles-15) | MIT | Same render-at-t pattern as ours; used as a recipe reference only |
| [iart-ai/motion-skills](https://github.com/iart-ai/motion-skills), [charlie947/motion-graphics-skills](https://github.com/charlie947/motion-graphics-skills) | MIT | Agent-skill recipe collections; ideas only |
| [HyperFrames](https://github.com/heygen-com/hyperframes) | Apache-2.0 | A second HTML-to-video engine, which duplicates ours and needs Node |
| [Motion Canvas](https://github.com/motion-canvas/motion-canvas), [Revideo](https://github.com/midrender/revideo) | MIT | Separate stacks (Node); listed in `references/engines/` |
| [Manim CE](https://github.com/ManimCommunity/manim) | MIT | Best for math explainers, but a separate Python/Cairo/LaTeX stack (GBs); a possible optional extra |
| [EffectCraft](https://github.com/storytold/effectcraft) | MIT OR Apache-2.0 | After Effects-like Rust app; heavy, alpha |
| [nexu-io/openmotion](https://github.com/nexu-io/openmotion), [motion-anything](https://github.com/nexu-io/motion-anything), [open-design](https://github.com/nexu-io/open-design) | Apache-2.0 | Full apps; template ideas only |
| [dotlottie-web](https://github.com/LottieFiles/dotlottie-web) / [ThorVG](https://github.com/thorvg/thorvg) | MIT | Faster Lottie (WASM); lottie-web is enough for frame-by-frame capture |
| [tsParticles](https://github.com/tsparticles/tsparticles), [mo.js](https://github.com/mojs/mojs), [two.js](https://github.com/jonobr1/two.js), [Zdog](https://github.com/metafizzy/zdog), [Pts](https://github.com/williamngan/pts), [Vanta](https://github.com/tengbao/vanta), [Granim](https://github.com/sarcadass/granim.js) | MIT/Apache | Covered by our own small code, or options for custom templates |
| [Mesh2Motion](https://github.com/Mesh2Motion/mesh2motion-app) | MIT + CC0 animations | Future: CC0 character animations for three.js |
| [Penrose](https://github.com/penrose/penrose), [excalidraw-animate](https://github.com/dai-shi/excalidraw-animate) | MIT | Diagram options beyond `sketch-diagram` |
| Tabler icons, Fluent Emoji | MIT | Lucide alone covers the need; emoji depend on per-OS fonts |

## Rejected (license)

The following were rejected because their licenses do not allow bundling:

- **GSAP.** Its "standard no-charge license" is proprietary freeware, not OSI, and it bans competing visual
  builders.
- **Remotion and `remotion-dev/skills`.** Remotion is paid for companies with more than 3 people, and its skills
  repo has no license file.
- **opus-motion-library.** The code is MIT, but every motion depends on Remotion.
- **transitions.dev.** It may not be redistributed, and its templates need a paid plan.
- **pixel-point/animate-text.** It has no license file. It was found through an X post.
- **react-bits.** It is under the Commons Clause.
- **Theatre.js studio.** It is AGPL and has had no push since 2024.
- **LottieFiles free animations.** The Lottie Simple License forbids compiling collections. Using a file in your
  own project is fine; bundling is not.
- **p5.js.** It is LGPL, so it could only be installed on demand, and it is not needed.
- **Motion2MixamoRig.** It is person-centric, and its body-model assets are non-commercial.

Licenses: [GSAP standard license](https://gsap.com/community/standard-license/),
[Lottie Simple License](https://lottiefiles.com/page/license).

Every entry above is also in `catalog/tools.json`, with stars, push date and status.
