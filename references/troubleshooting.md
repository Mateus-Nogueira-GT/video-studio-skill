# Troubleshooting

Run `vstudio doctor` first — it detects most problems and prints the fix for the user's OS. Set `VSTUDIO_DEBUG=1`
to print every ffmpeg command. Errors from the engine end with a `HINT:` line in plain language.

| Symptom | Cause | Fix |
|---|---|---|
| `ffmpeg was not found` | Not installed or not on PATH | Doctor shows the install command. Windows: close and reopen the terminal after `winget install`. Or set `VSTUDIO_FFMPEG=C:\path\to\ffmpeg.exe` (and `VSTUDIO_FFPROBE`) |
| `python3: command not found` (Windows) | Windows uses `py` | Use `py scripts\vstudio.py ...`; install Python from python.org with "Add to PATH" ticked |
| `No Chromium-based browser found` | Motion graphics/captions need Chrome/Edge/Chromium | Install Chrome; on Linux `sudo apt install chromium`; or set `VSTUDIO_BROWSER=/path/to/chrome` |
| `The browser exited right after starting` (Linux server/Docker) | Sandbox restrictions | Run as a normal user, or use a Playwright `chrome-headless-shell` (`npx playwright install chromium-headless-shell`, it is found automatically) |
| `No speech-to-text engine is installed` | Captions need Whisper | See `references/captions.md` (ask the user before installing) |
| Captions have wrong words | Model too small / names | `--model medium`, `--prompt "names"`, `"replace"` |
| Captions out of sync | Captions made from the original, then the video was cut | Use `"source": "auto"` in the project (transcribes the final edit) |
| `needs the ffmpeg filter 'X'` | Minimal ffmpeg build | Install a full build (doctor); on macOS `brew install ffmpeg` (or the `homebrew-ffmpeg/ffmpeg` tap for extra libraries) |
| Output is black or frozen at the end | Clip `out` beyond the source length | `vstudio info` the source and fix `out` |
| Vertical phone video comes out sideways | Rotation metadata | The engine reads rotation automatically; if still wrong, re-encode once: `ffmpeg -i in.mov -c:a copy fixed.mp4` |
| iPhone HDR video looks grey/washed out | HDR (HLG/PQ) source | Convert to SDR first (`references/ffmpeg-cookbook.md#hdr`) |
| Audio too quiet/loud | — | Final loudness is normalized to the preset target; check `audio.loudness` |
| Render is slow | Long video at 1080p+ with many motion graphics | Use `--preview` for drafts; motion graphics render ~10–25 frames/s; captions only re-render changed frames |
| `Permission denied` writing output | Output folder protected / file open in a player | Close the player, write to the user's Desktop/Videos folder |
| Disk full | Intermediate files | Temporary files go to `~/.video-studio-skill/tmp` and are deleted after each render; delete that folder if a render was interrupted |
| Windows path errors with spaces/accents | Quoting | Always quote paths; the engine handles spaces and accents internally |
