# Workflow: photo slideshow / montage / memories video

**Style:** cinema (memories, weddings, travel) or editorial (portfolio, products). Start from the user's reference if they gave one (`briefing.md`).

**Goal:** a moving, music-synced montage from photos (and optional clips).

## Steps
1. Collect files in order (by name or date: `ls`/EXIF if needed). Check orientation with `vstudio info`.
2. Choose duration per photo: from the music tempo (`vstudio beats song.mp3` → `bpm_estimate`; 2 or 4 beats
   per photo) or 2.5–4 s default.
3. Project (see `examples/projects/slideshow.json`): image clips with `"motion": "slow-zoom"` or
   `"slow-zoom-out"` alternating; `"fit": "blur"` for photos with a different orientation than the canvas.
   Transitions: `crossfade` (emotional) or `push-left`/cuts on beats (energetic).
4. Opening `title-card` (e.g. "Verão 2026") and ending `end-screen` or `quote-slide`. For memorial/wedding:
   look `warm-film` or `soft-bw`, effect `dreamy`, `light-leak` on transitions.
5. Music: user's file (or royalty-free; never commercial songs they don't own), `fade_out: 3`.
6. Alternative single scene: `image-slideshow-kenburns` template (up to 6 images) for a quick module.
