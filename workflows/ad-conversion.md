# Workflow: high-conversion ad / sales video

**Style:** comercial (with the brand accent: `{"id": "comercial", "accent": "#hex"}`) · criador for UGC-style ads. Start from the user's reference if they gave one (`briefing.md`).

**Goal:** a short ad (15–45 s) that stops the scroll, explains the offer fast and ends with a clear call to
action. Deliver 9:16 + 1:1 (or 4:5) versions.

## Ask (one message, max 3 questions)
1. What is the offer and the call to action (e.g. "50% off today", "link na bio")? 2. Brand colors / logo file?
3. Where will it run (Reels/TikTok, Meta feed, YouTube)? Defaults: 9:16 and 4:5; colors from the logo.

## Structure that converts (adapt to the footage)
| Time | Beat | Tools |
|---|---|---|
| 0–3 s | **Hook**: boldest claim/question/visual. Start mid-action, no logos, no intros | `headline` overlay, `punch-zoom`, `impact` sfx |
| 3–10 s | **Problem / desire**: relatable pain | captions `bold-pop`, quick cuts (1.5–3 s) |
| 10–25 s | **Solution + proof**: product in use, results, numbers, testimonials | `stat-counter`, `bullet-list`, `arrow-callout`, `success` sfx |
| 25–35 s | **Offer**: price/discount, urgency, guarantee | `offer-badge`, `countdown`, `coin` sfx |
| last 3–5 s | **CTA**: one action, repeated in voice + text | `cta-end` overlay or `end-screen` scene, `ding` sfx |

## Rules
- Captions always on (most people watch muted): `bold-pop` or `highlight-box` in brand color.
- Cut every 1.5–3 s; remove all silences (`cut-silence`, `--min-silence 0.3`).
- Overlays at `"position": "top"` so they don't collide with captions; keep text inside the safe zone (`references/platforms.md`); never cover the product.
- Sound: music at 0.15 with ducking, a whoosh on each transition (`auto_transition_sfx: true`), pops on text.
- Look: `natural-pop` or `clean-commercial`. Avoid heavy grading on products (colors must be true).
- No fake claims or fake reviews; use only claims/numbers the user provides.

## Steps
1. Inspect + transcribe footage; pick the hook moment (strongest sentence) and move it first.
2. Start from `examples/projects/ad-vertical.json`; fill the beats above.
3. `vstudio render ad.json --preview` → sheet → fix → final.
4. Other formats from the same project: `vstudio render ad.json --preset feed-4x5 -o ad_4x5.mp4` and
   `--preset square`. Templates and captions re-layout automatically. Check each sheet.
5. Deliver the files with a one-line suggestion for A/B testing (e.g. two different hooks = two renders).
