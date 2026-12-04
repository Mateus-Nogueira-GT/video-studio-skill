# Workflow: cut on the beat (music videos, hype edits, montages)

**Style:** criador or cinema. Start from the user's reference if they gave one (`briefing.md`).

1. `vstudio beats music.mp3` → `onsets` (seconds) and `bpm_estimate`. Onsets are strong hits; for a steady
   grid use 60/bpm × N.
2. Choose cut points: every hit for hype (fast), every 2nd/4th beat for calmer pacing. Clip lengths =
   differences between consecutive cut points.
3. Build clips so their durations match those lengths (`in`/`out` per clip). Put `flash`/`camera-shake`/
   `punch-zoom` effects starting exactly on strong hits; transitions `flash-white`/`zoom-in`/`whip` centered on hits.
4. `audio.music` = the song (volume 0.8–1.0 if there is no voice; `duck: false`), original clip audio usually
   muted (`"mute": true`) unless it's dialogue.
5. Sheet + listen to the result (play it for the user to check; you can't hear, so ask for a quick confirmation
   of sync if precision matters).
