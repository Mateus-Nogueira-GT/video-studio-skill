# Workflow: cinematic transitions, effects and sound design

**Style:** cinema (elegant family) or criador (energetic family); use `"transition": "soft"/"chapter"` to get the style's own choices. Start from the user's reference if they gave one (`briefing.md`).

**Goal:** make an edit feel dynamic and expensive without looking cheap. Transitions + matching sounds +
accents on the right moments.

## Principles (tell the user briefly why)
- Motivate every transition: match it to movement, the beat, or a change of place/time. Hard cuts are the
  default; a transition on every cut looks amateur.
- One transition "family" per video: energetic (whip, zoom-in, glitch, flash-white) **or** elegant
  (crossfade, dip-to-black, soft-wipe, blur-dissolve). Don't mix families randomly.
- Every visible movement gets a sound: whoosh on whips/zooms, impact on titles/hits, riser before reveals
  (it must END at the reveal: `at = reveal_time - 2.5`), pop/click on UI, sub-drop for tension.
- Sound effects at 0.5–0.8 volume under voice; music ducks automatically.

## Mapping
| Intention | Transition | SFX | Extra effect |
|---|---|---|---|
| Change location fast (vlog/travel) | `whip-left`/`whip-right` 0.25–0.35 s | `whoosh` | — |
| Energy / beat drop | `flash-white` 0.3 s or `zoom-in` | `impact` | `camera-shake` 0.4 s, `flash` |
| Tech / AI / gaming | `glitch` 0.3 s, `pixelize` | `glitch` | `glitch` effect 0.2–0.5 s |
| Time passes / emotion | `crossfade` 0.8 s, `fade-grays` | — (music) | `slow-zoom` |
| Chapter / ending | `dip-to-black` 1 s | `sub-drop` | `fade-out` at the very end |
| Reveal | `split-open`, `circle-open` | `riser` → `impact` | `light-leak`, `glow` |
| Vertical stories | `push-up` | `swoosh` | — |

## Steps
1. If the user gave only clips, order them, trim to the best 2–5 s of each (`vstudio scenes` helps find shots).
2. Write the project: `transition` on chosen clips, `"auto_transition_sfx": true` (adds each transition's
   suggested sound), extra `sfx` for hits, `effects` for accents. Example: `examples/projects/cinematic-montage.json`.
3. With music: `vstudio beats music.mp3` → align cuts so clip boundaries land on onsets (see `beat-sync.md`).
4. Look: pick one (`teal-orange`, `warm-film`, `bleach-bypass`…) + `film-grain` 6–8 + `vignette`.
5. Preview, check, final.
