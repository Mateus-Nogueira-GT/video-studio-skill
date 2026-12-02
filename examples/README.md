# Examples

## Try them
```bash
python3 examples/make_media.py                                   # creates placeholder media in examples/media/
python3 scripts/vstudio.py render examples/projects/ad-vertical.json --preview
python3 scripts/vstudio.py sheet examples/out/ad-vertical.mp4      # look at the result
```
Replace the files in `examples/media/` with real footage (or change the paths) to get real results.
Captions in the examples use `media/talk.words.json` (fixed timings) so they run without speech-to-text; with
your own footage use `"source": "auto"`.

| Project | Shows |
|---|---|
| `talking-head-shorts.json` | Reels from a talking head: zooms, hook headline, captions, CTA, music ducking |
| `documentary.json` | Chapter card, lower third, location tag, Ken Burns, crossfades, documentary look + grain |
| `ad-vertical.json` | Ad structure: hook → proof (counter) → offer badge → CTA, transitions with auto SFX |
| `brand-sting.json` | Motion design only: kinetic typography → logo reveal → end screen, riser + impact |
| `product-launch.json` | Product video: title, product showcase, zoom on a screen recording, features, stats, end screen |
| `cinematic-montage.json` | Motivated transitions (whip, flash, glitch, zoom, dip) + shake, light leak, letterbox |
| `podcast-short.json` | Horizontal interview → vertical short (blur fill + cover), progress bar, CTA |
| `slideshow.json` | Photos with Ken Burns, default crossfade, title card, warm film look, dreamy glow |

## Prompts that map to these examples
See [prompts.md](prompts.md).
