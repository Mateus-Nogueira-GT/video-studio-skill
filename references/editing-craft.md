# Editing craft: rules professionals follow

Use these to make decisions the user didn't specify. Explain a choice in one short sentence when it matters.

## Pacing
- Social: a visual change every 1.5–3 s (cut, zoom, overlay, b-roll). Long-form YouTube: 4–8 s. Documentary: 3–10 s.
- **Hook in the first 1–3 s**: start with the most interesting frame/sentence. No logo intros on social.
- Remove: silences > 0.4 s, false starts, repeated takes (keep the last), "um/é/tipo" fillers (if the user wants).
- End right after the payoff; CTA in the last 2–4 s.

## Cuts and transitions
- 90% hard cuts. Transitions must be motivated (movement, beat, time/place change).
- J-cut / L-cut (audio leads or trails the picture) feels natural in interviews: overlap clips' audio by ~0.3 s using
  a crossfade transition on audio-heavy content.
- Jump cuts in talking heads: alternate framing (zoom 100% ↔ 106–115%) so cuts look intentional.
- Cut on action or on the beat.

## Framing and text
- Vertical: face in the upper-middle third; never crop at the eyes or chin.
- Text: max ~6 words per line on mobile, high contrast (stroke/shadow/box), inside safe zones
  (`references/platforms.md`), on screen long enough to read twice (≈ 0.3 s per word, min 1.2 s).
- **Don't stack text**: captions sit at ~64% of the height in vertical video, so put overlays (headline,
  counters, badges) at `"position": "top"` while captions are showing, or pause captions with a gap.
- One font family (+ one display font for titles). Brand colors for accents only.

## Color
- Correct first (exposure, white balance), then a look at 60–90% strength. Skin tones must look human.
- Same look on every clip of one video. Grain + vignette add cinematic feel cheaply.

## Audio (half of perceived quality)
- Voice is king: denoise + enhance, −14 LUFS final. Music 15–25 dB below voice (volume 0.12–0.2 + ducking).
- Every visible motion has a sound (whoosh, pop, impact) — but subtle (0.5–0.8).
- Fade music in/out; never end on a cut-off music note — fade 2–3 s or end on a beat.

## Motion design
- Ease-out for entrances, ease-in for exits, overshoot (back/elastic) for playful pops; never linear.
- Stagger groups by 60–120 ms. Hold important text ≥ 1.5 s. Exits faster than entrances.
- Consistent direction (all pushes go the same way) and consistent timing across the video.

## Before delivering, verify
- `vstudio sheet out.mp4` (look!), duration, aspect, audio present and loud enough, captions spelled right,
  nothing important in unsafe zones, first frame is attractive (it's the default thumbnail on many platforms).
