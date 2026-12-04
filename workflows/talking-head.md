# Workflow: talking-head cleanup (jump cuts, better audio, zooms)

**Style:** criador (vertical) · documental or editorial (horizontal). Start from the user's reference if they gave one (`briefing.md`).

**Goal:** a tight, professional talking-head video: no dead air, clean voice, subtle zoom variety, captions.

## Steps
1. Inspect: `vstudio info in.mp4`, `vstudio sheet in.mp4`.
2. Remove pauses and write an editable project:
   `vstudio cut-silence in.mp4 --tight --language pt --project-only -o edit/in_cut.project.json`
   - `--tight` transcribes and cuts every pause longer than `--max-pause` (default 0.15 s; 0.25 = more relaxed).
     It also writes `in_cut.words.json` with word timings already moved to the cut timeline — use it as the
     captions `source` (no second transcription, no lost first word).
   - Without speech-to-text, omit `--tight`: cuts by audio level (threshold −32 dB, `--min-silence 0.45`). This
     only removes clear silences; natural speech with short breaths changes little.
   - Already transcribed? `--words in.words.json` (the source's words) instead of `--tight`.
3. Remove bad takes / repeated sentences: read the words file, and delete clips that contain retakes (people
   usually repeat the sentence; keep the LAST attempt). If you delete clips, regenerate the words for the new
   timeline by rendering once and running `vstudio transcribe` on the output, or use `"source": "auto"`.
4. Edit the project:
   - `output.preset`: `reels` for vertical delivery (use `"fit": "cover"` and `focus_y` ~0.35–0.45 to keep the face).
   - Alternate zoom levels for jump-cut variety: on every other clip add `{"id":"slow-zoom","params":{"amount":0.06}}`
     or a `punch-zoom` on emphasis words (0.15–0.25, 0.5–1.5 s).
   - `audio`: `{"denoise": true, "enhance_voice": true, "normalize": true}`.
   - Captions: `{"style": "bold-pop", "source": "in_cut.words.json", "remove_fillers": true}` (from step 2), or
     `"source": "auto"` (transcribes the final edit; check the first word wasn't dropped).
   - Optional: `look: "natural-pop"`, light music with `duck: true` at volume 0.12–0.18.
5. `vstudio validate`, `vstudio render --preview`, look at the sheet, then full render.

## Quality checklist
- No cut in the middle of a word (padding default 0.12 s; raise to 0.18 if words get clipped).
- Voice clearly above music (music 0.12–0.2 with ducking). Final loudness −14 LUFS (automatic).
- Face never cropped at eye level; captions don't cover the mouth.
