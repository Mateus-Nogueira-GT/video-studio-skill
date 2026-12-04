# Workflow: documentary / cinematic storytelling

**Style:** documental (or cinema for emotional/brand films) — it already sets the grade, grain, serif titles, captions and dip-to-black chapters described below. Start from the user's reference if they gave one (`briefing.md`).

**Goal:** calm, credible, cinematic edit: graded image, elegant titles, lower thirds, serif subtitles,
crossfades/dips used sparingly, room tone and music beds.

## Ask (only if not obvious)
Format (16:9 cinema is the default for documentary; 9:16 for social cut-downs). Names/roles of people on camera
(for lower thirds). Chapter titles if the story has parts.

## Recipe
- **Look:** `documentary` (natural) or `warm-film` (nostalgic) / `cool-thriller` (investigative) at strength 0.7–0.9.
  Add `film-grain` (strength 6–8) and `vignette` (0.4) as global effects. Optional `letterbox` (2.39) for 16:9.
- **Structure:** cold open (strongest moment, 5–15 s) → `title-card` or `chapter-title` → acts separated by
  `chapter-title` scenes (3–4 s) or `dip-to-black` transitions.
- **Transitions:** mostly cuts; `crossfade` (0.6–1 s) for time passing; `dip-to-black` between chapters.
- **People:** `lower-third` overlay 4–5 s, 1–2 s after the person starts speaking. **Places/dates:** `location-tag`.
- **B-roll / photos:** image clips with `"motion": "slow-zoom"` (Ken Burns) 4–6 s each; archival photos with
  look `sepia-tone` or effect `old-film`.
- **Quotes:** `quote-slide` scene, or `quote-card` overlay.
- **Captions:** style `documentary` (or none if the user only wants titles).
- **Audio:** `enhance_voice`, music at 0.12–0.15 with ducking, fade out 3 s; `sub-drop` or `impact` only on
  dramatic reveals; `loudness: -16` for YouTube long-form (−14 for social).
- **Pacing:** let shots breathe (3–8 s). Use `slow-zoom` (amount 0.05) on interviews to add life.

## Project skeleton
See `examples/projects/documentary.json`. Render `--preview` first, check sheet, then final.
