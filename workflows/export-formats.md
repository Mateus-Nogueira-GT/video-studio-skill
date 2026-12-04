# Workflow: other formats, sizes, compression

**Style:** keep the project's style; re-render with `--preset`. Start from the user's reference if they gave one (`briefing.md`).

| Need | Command |
|---|---|
| Vertical version of a horizontal video | `vstudio reframe in.mp4 --preset reels --fit blur` (keeps everything) or `--fit cover --focus-x 0.5` (fills, crops sides) |
| Square / 4:5 feed | `--preset square` / `--preset feed-4x5` |
| Re-render a project in another format (best: re-layouts text) | `vstudio render project.json --preset feed-4x5 -o out_4x5.mp4` |
| Fit a size limit (WhatsApp 16 MB, email 25 MB) | `vstudio compress in.mp4 16` |
| Small file for messaging | project/preset `whatsapp` |
| GIF | `vstudio gif in.mp4 --width 480 --fps 15 --start 2 --duration 4` |
| Master for another editor | preset `master` (ProRes .mov) |
| Thumbnails | `vstudio frame in.mp4 3.2 -o thumb.png` (choose an expressive frame from the sheet) |

Platform specs (resolution, length limits, safe zones): `references/platforms.md`.
Reframing that follows a face automatically needs a face tracker (see `catalog/TOOLS.md`, analysis-detection);
otherwise split into clips and set `focus_x` per clip.
