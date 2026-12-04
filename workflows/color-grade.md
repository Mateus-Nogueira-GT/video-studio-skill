# Workflow: color correction and looks

**Style:** any — the style's grade is a starting point; `vstudio reference ref --match in.mp4` builds a grade from a reference. Start from the user's reference if they gave one (`briefing.md`).

1. Look at the footage: `vstudio sheet in.mp4`. Diagnose in plain words: too dark? orange/blue cast? flat?
2. Correction first (subtle): effects `contrast-pop`, `warm`/`cool` (white balance), `denoise` for dark
   footage, `sharpen` for soft footage. Try on a short part: `vstudio apply in.mp4 --look natural-pop --preview`.
3. Look second: `vstudio list looks`. Strength 0.6–0.9 usually looks more natural than 1.0. Skin tones must
   stay believable — check faces on the sheet.
4. Compare before/after for the user: render a frame of each (`vstudio frame in.mp4 5` / `out.mp4 5`), show both.
5. The user has their own LUT (.cube)? `--look /path/to/file.cube` or `"look": {"id": "path.cube"}`.
6. Mixed sources (phone + camera): give each clip its own correction with the clip key `"look"` (e.g.
   `{"src": "phone.mp4", "look": {"id": "warm", "strength": 0.5}}` — any look id or .cube), then one global look.
Need HDR→SDR (iPhone HDR looks washed out)? See `references/ffmpeg-cookbook.md#hdr`.
