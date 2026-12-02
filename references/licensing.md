# Licensing, copyright and costs

## This repository
MIT. Every effect, transition, look (LUT), sound effect and motion template here was written for this project —
no third-party code, samples or footage are vendored. See `THIRD_PARTY.md`.

## Tools the skill calls (not bundled)
- **ffmpeg** is installed by the user and called as a separate program. Most builds are GPL; running a GPL program
  as a subprocess does not change this repository's license. Don't redistribute ffmpeg binaries inside projects
  without its license and source offer.
- **Chrome/Edge/Chromium**: used headless as a renderer; nothing is downloaded by the skill.
- **Whisper models** (MIT) and **fonts** (SIL OFL 1.1) are downloaded on demand from their official sources.

## What to tell users about music and media
- Commercial songs (Spotify/radio hits) are copyrighted: platforms may mute or block the video. Use the user's
  own/licensed music, platform sound libraries (add the song inside TikTok/Instagram after upload), or
  royalty-free sources with clear licenses (YouTube Audio Library, Pixabay Music, Free Music Archive with CC
  licenses — check each track's license and attribution requirement).
- Stock footage/photos: Pexels and Pixabay (free with API key, attribution appreciated), Unsplash (photos).
  Record the source and license of every downloaded asset next to the project.
- People and brands: don't put real people's faces/voices or brand logos in ads without permission.

## Free vs paid vs API (how the catalog labels tools)
| Label | Meaning |
|---|---|
| free-local | Free, runs on the user's computer, no account |
| free-api-key | Free tier of an online service; needs an account/API key; media/requests leave the computer |
| freemium | Free with limits, paid beyond |
| paid-api / paid | Costs money per use or subscription — always confirm with the user and show the price first |

## License classes in `catalog/TOOLS.md`
- **permissive** (MIT, Apache-2.0, BSD, ISC, Zlib, Unlicense, OFL for fonts): can be used, even commercially.
- **copyleft** (GPL, AGPL) / **weak-copyleft** (LGPL, MPL): fine to *run* as an external program; don't copy their
  code into this repository. AGPL network services have extra obligations.
- **noncommercial / proprietary / none**: reference only; using them for client or commercial work needs a
  license (e.g. Remotion requires a paid company license above a size threshold; GSAP has its own license).
- **Model weights can have a different license from the code** (e.g. several TTS/music models are
  non-commercial). The catalog notes these in `caveats`.
