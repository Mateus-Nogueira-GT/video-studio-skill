# Workflow: product presentation / demo / launch video with motion graphics

**Style:** comercial (brand accent) · editorial for premium/design products. Start from the user's reference if they gave one (`briefing.md`).

**Goal:** a clear, premium product video: hook → product hero → features → proof/numbers → price/CTA.
Works with product photos, screenshots, screen recordings, or footage.

## Ask
Product name, 3–5 key benefits (in the user's words), images/footage available, brand colors, CTA, format.

## Recipe (30–60 s)
| Part | Building blocks |
|---|---|
| Hook (0–3 s) | `kinetic-typography` with the main promise, or `text-mask-reveal`; `whoosh` + `impact` |
| Hero | `product-showcase` scene (product image + 3 callouts) or product footage with `slow-zoom` + `glow` |
| Features | `feature-grid` scene (2–4 cards), or footage + `bullet-list` / `arrow-callout` overlays; `pop` sfx per item |
| Proof | `stats-slide` scene or `stat-counter` overlay; testimonials as `quote-card` |
| Comparison | `comparison` scene (before/after, them vs us) |
| Offer + CTA | `offer-badge` overlay, `end-screen` scene or `cta-end` overlay; `success`/`ding` sfx |

- Screenshots/screen recordings: use `"fit": "contain"` on a brand-colored canvas (`canvas.background`) or
  `"fit": "blur"`; add `punch-zoom` with params `fx`/`fy` (0–1, where to zoom) to zoom into UI details; `arrow-callout` to point.
- Look: `clean-commercial`. Transitions: `push-left`/`push-up`/`slide-cover` (consistent direction), 0.4–0.5 s.
- Music: upbeat at 0.2 with ducking if there's voice-over; cut scenes on beats (`vstudio beats`).
- Voice-over: if the user wants a narrated version and has no recording, see `references/engines/README.md`
  (local TTS: Kokoro/Piper; paid: ElevenLabs) — ask before installing or using paid APIs.

## Steps
1. Start from `examples/projects/product-launch.json`; replace texts/images/colors.
2. Preview each template quickly with `vstudio motion <id> --params ...` if you change copy a lot.
3. `--preview` render → sheet → final. Export extra formats with `--preset`.
