# Workflow: tutorial / screen recording

**Style:** comercial or editorial. Start from the user's reference if they gave one (`briefing.md`).

1. Inspect resolution (screen recordings are often 2560×1600 or 16:10). Output `youtube` (16:9) with
   `"fit": "contain"` and a dark `canvas.background`, or vertical `reels` with `"fit": "cover"` + `focus_x/focus_y`
   following the action (split into clips per area of the screen).
2. Remove dead time: `vstudio cut-silence` (narrated) or `vstudio scenes` + trims (silent recordings);
   speed up boring parts (`"speed": 2–4`, `"mute": true`).
3. Zoom into details: `punch-zoom` (amount 0.3–0.6) with params `fx`/`fy` = where on screen to zoom (0–1;
   e.g. a button at 80% width, 20% height → `fx: 0.8, fy: 0.2`), or `slow-zoom` with the same params.
4. Explain with overlays: `arrow-callout` (point at x,y fractions), `bullet-list`, `progress-bar` (chapters),
   `chapter-title` scenes between sections, `text-typewriter` for commands/code.
5. Audio: `enhance_voice`, `denoise`; light music at 0.08–0.12. Captions `clean` (long-form) or `highlight-box` (shorts).
6. Sharpness: add `sharpen` 0.5 when upscaling; export `youtube` (or `youtube-4k` for 4K sources).
