# D: color grading, export/encoding, templates and asset APIs (research, 2026-12-02)

Scope: (1) color grading, (2) rendering/encoding/export, (3) templates and reusable components, (4) stock and AI asset APIs. Everything here is for an open-source, SKILL.md-based video editing skill that drives ffmpeg.

**How this was checked**
- Every GitHub row was fetched today with `gh api repos/OWNER/REPO` (stars, SPDX, pushed_at, archived).
- When the API returned `NOASSERTION` or `null`, the LICENSE file or the README's license section was opened. Results:
  - Netflix/vmaf is BSD-2-Clause-Patent.
  - slhck tools are MIT.
  - WB_sRGB and Deep_White_Balance are CC BY-NC-SA 4.0.
  - HandBrake is GPLv2.
  - jellyfin-ffmpeg is LGPL-2.1+/GPL.
  - ffmprovisr is CC-BY-4.0 (from its README).
  - reactvideoeditor/remotion-templates is MIT according to its README, but it has no LICENSE file.
  - These have no license file at all: ali-abassi/remotion-templates, rendi-api/ffmpeg-cheatsheet, GyanD/codexffmpeg, midrender/examples, remotion-dev/template-audiogram, pexels-javascript.
- Repos that moved resolve to new canonical names, and those names are used below:
  - BtbN/FFmpeg-Builds is now **FFmpeg-Builds/FFmpeg-Builds**.
  - ampas/aces-dev is now aces-aswf/aces-core.
  - master-of-zen/Av1an is now rust-av/Av1an.
  - redotvideo/examples is now midrender/examples.
  - ace-step is now ACE-Music/ACE-Step.
- Non-GitHub services were read on their official pages today (URLs are in the notes). When a page failed or was blocked, the row says **UNVERIFIED**.
- Already covered in the earlier foundation survey (merged into `catalog/tools.json`) and not repeated here: OpenColorIO, colour, spectral_film_lut, Film-Luts, hald-clut, apply-cube-lut, ffmpeg.wasm, ffmpeg-normalize, Animated-Lower-Thirds, motion-skills, google/fonts, lucide, tabler, etc.
- Excluded on purpose:
  - Several "X Full Version Download" repos that showed up under `topic:color-grading`. They look like malware or warez bait.
  - kylemcdonald/LightLeaks, which is a projection-mapping installation and not overlay assets.

**Legend**
- **permissive?** "yes" means MIT, BSD, Apache, ISC, CC0, OFL, or CC-BY (credit required). "no" means GPL, LGPL, AGPL, MPL, NC, proprietary, or none.
- **cost** is one of: free-local, free-API-key, paid-API, freemium.
- **hidden-gem?** means fewer than about 5k stars plus a feature that fits this skill directly.

## 1. Table: GitHub repos

| name+link | category | stars | license (verified) | permissive? | last push | archived | cost | what it does | hidden-gem? | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| [ozwaldorf/lutgen-rs](https://github.com/ozwaldorf/lutgen-rs) | color: LUT generator | 612 | MIT | yes | 2026-10-20 | no | free-local | Rust CLI that generates interpolated Hald-CLUT LUTs from any palette (gruvbox, nord, catppuccin, custom hex list) and applies them | **yes** | Single binary. Output is a Hald CLUT PNG, which ffmpeg applies with `haldclut`. Lets the agent make a "brand palette look" from 3 to 8 hex colours. |
| [natural-harmonia-gropius/hdr-toys](https://github.com/natural-harmonia-gropius/hdr-toys) | color: HDR→SDR tonemap | 199 | MIT | yes | 2026-11-30 | no | free-local | GLSL shaders for mpv (gpu-next) for HDR→SDR conversion: tone curves, gamut mapping, inverse tonemapping | **yes** | These are mpv shaders. Using them from ffmpeg (through `libplacebo` custom shaders) is **untested**, so use them as reference curves. |
| [haasn/libplacebo](https://github.com/haasn/libplacebo) | color: tonemap engine | 822 | LGPL-2.1 | no (LGPL) | 2026-12-02 | no | free-local | GPU rendering library used by mpv. It is also ffmpeg's `libplacebo` filter, which gives the best open HDR→SDR tonemapping (bt.2390, spline, gamut mapping) | no | Needs ffmpeg built with `--enable-libplacebo` plus Vulkan. Which prebuilt builds include it is **UNVERIFIED**; check with `ffmpeg -filters \| grep placebo`. Fallback recipe without a GPU: `zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p`. It needs `zscale` (zimg), and the local Homebrew ffmpeg here lacks zimg, so the recipe is **untested**. |
| [quietvoid/dovi_tool](https://github.com/quietvoid/dovi_tool) | color: Dolby Vision | 1,057 | MIT | yes | 2026-10-24 | no | free-local | Extracts, converts and strips Dolby Vision RPU metadata from HEVC | **yes** | Works on raw HEVC bitstreams; pipe from ffmpeg as its README shows: `ffmpeg -i in.mkv -c:v copy -bsf:v hevc_mp4toannexb -f hevc - \| dovi_tool ...`. Only needed when stream-copying or preserving DV. A normal tonemapped re-encode doesn't need it. |
| [quietvoid/hdr10plus_tool](https://github.com/quietvoid/hdr10plus_tool) | color: HDR10+ | 474 | MIT | yes | 2026-04-27 | no | free-local | Extracts and injects HDR10+ dynamic metadata in HEVC | no | Niche. Only matters when the skill keeps an HDR delivery. |
| [priikone/aces-looks](https://github.com/priikone/aces-looks) | color: looks/LMT | 45 | BSD-3-Clause | yes | 2025-11-30 | no | free-local | ACES 1.3/2.0 Look Modification Transforms as CLF, DCTL, and 1D/3D LUTs (film emulation "Masquerade" plus creative starting points) | **yes** | Built for an ACEScg working space, so it needs an OCIO/ACES pipeline before use. It is not a drop-in Rec.709 `.cube`. One of the few BSD-licensed look packs. |
| [slaycamera/luts](https://github.com/slaycamera/luts) | color: LUT pack | 30 | CC-BY-4.0 | yes (credit) | 2026-10-06 | no | free-local | 5 original 33³ `.cube` cinematic looks (Amber, etc.) for Rec.709 footage | **yes** | Credit "slay — slaycamera.com" is required. Drop-in for `lut3d`. Small and clearly licensed, which is rare. |
| [aces-aswf/aces-core](https://github.com/aces-aswf/aces-core) | color: reference | 862 | Apache-2.0 | yes | 2026-09-11 | no | free-local | Official ACES core transforms (CTL) | no | Reference only. Use through OCIO configs. |
| [jedypod/open-display-transform](https://github.com/jedypod/open-display-transform) | color: display transform | 553 | GPL-3.0 | no | 2026-11-24 | no | free-local | Open display rendering transforms (OpenDRT) and grading tools (DCTL/Nuke/OCIO) | no | GPL. Use as reference or study a "filmic" tone curve; don't vendor it. |
| [hahnec/color-matcher](https://github.com/hahnec/color-matcher) | color: auto match | 717 | GPL-3.0 | no | 2026-02-24 | no | free-local | Python CLI/lib: automatic colour transfer from a reference frame (histogram matching, MKL, Reinhard, combinations) | **yes** | Good for "match shot B to shot A". GPL, so call it as an external tool, or reimplement Reinhard/MKL (see the MIT entries below). |
| [jrosebr1/color_transfer](https://github.com/jrosebr1/color_transfer) | color: auto match | 519 | MIT | yes | 2020-01-06 | no | free-local | Reinhard L\*a\*b\* mean/std colour transfer (OpenCV) | no | Stale but tiny (about 50 lines). Easy to port: compute stats on a keyframe, then emit an ffmpeg `colorlevels`/`lut3d`. |
| [pengbo-learn/python-color-transfer](https://github.com/pengbo-learn/python-color-transfer) | color: auto match | 120 | MIT | yes | 2022-06-14 | no | free-local | 3 colour-transfer methods: mean/std, Lab, PDF/IDT regrain | no | Stale. The PDF-transfer plus regrain method gives the best quality among the MIT options. |
| [steveseguin/LUT-maker](https://github.com/steveseguin/LUT-maker) | color: correction LUT | 154 | GPL-3.0 | no | 2026-10-04 | no | free-local | Builds a correction `.cube`/PNG LUT from a photo of a colour card (SpyderCHECKR 24/48); has a browser version | no | Webcam and phone calibration. GPL, so link to it. |
| [dazzafact/image_color_correction](https://github.com/dazzafact/image_color_correction) | color: card correction | 59 | MIT | yes | 2024-03-01 | no | free-local | Colour correction against a colour card found with OpenCV ArUco markers | no | Small and MIT, a basis for "auto WB from card". |
| [mahmoudnafifi/WB_sRGB](https://github.com/mahmoudnafifi/WB_sRGB) | color: auto white balance | 390 | CC BY-NC-SA 4.0 (LICENSE.md) | **no (NC)** | 2023-02-25 | no | free-local | KNN white-balance correction of camera-rendered sRGB images (CVPR 2019) | no | Non-commercial. Deep_White_Balance (628★) has the same license. Reference only. |
| [mahmoudnafifi/C5](https://github.com/mahmoudnafifi/C5) | color: AWB | 136 | Apache-2.0 | yes | 2024-01-14 | no | free-local | Cross-camera convolutional colour constancy (ICCV 2021) | no | PyTorch research code, heavy. A gray-world/white-patch heuristic in ffmpeg (`colorbalance`/`colortemperature`) is the practical default. |
| [colour-science/colour-hdri](https://github.com/colour-science/colour-hdri) | color: HDR algorithms | 164 | BSD-3-Clause | yes | 2026-11-30 | no | free-local | Python HDRI and tonemapping operators (Reinhard, Filmic, etc.) | no | Companion to `colour` (already covered). Useful to prototype curves before baking them into `.cube`. |
| [t3mujinpack/t3mujinpack](https://github.com/t3mujinpack/t3mujinpack) | color: film emulation | 1,100 | MIT | yes | 2025-04-02 | no | free-local | Darktable film emulation styles (Fuji, Kodak, Agfa...) | no | Darktable `.dtstyle` files, **not ffmpeg-usable**. Reference for curve and colour targets only. |
| [peva3/EmulsionPresets](https://github.com/peva3/EmulsionPresets) | color: film emulation | 183 | MIT | yes | 2026-11-15 | no | free-local | 451 Lightroom `.xmp` film presets (Portra, Velvia, Tri-X, CineStill 800T...) | no | `.xmp` is **not ffmpeg-usable**. MIT parameters could be translated, but that is effort. |
| [alexheretic/ab-av1](https://github.com/alexheretic/ab-av1) | export: quality-targeted encode | 1,057 | MIT | yes | 2026-11-25 | no | free-local | `ab-av1 crf-search -i in --preset P --min-vmaf 95` and `auto-encode` find the CRF that reaches a VMAF target, then encode. svt-av1 by default; README says libx264/libx265 are also supported | **yes** | Best tool here for "smallest file that still looks the same". Needs ffmpeg with libvmaf. |
| [rust-av/Av1an](https://github.com/rust-av/Av1an) | export: chunked encoder | 2,013 | GPL-3.0 | no | 2026-12-01 | no | free-local | Scene-split parallel encoding with per-scene target quality (AV1/VP9/HEVC/H.264) | no | Heavy (needs VapourSynth). Overkill for social clips. GPL CLI. |
| [Netflix/vmaf](https://github.com/Netflix/vmaf) | export: quality metric | 5,670 | BSD-2-Clause-Patent (LICENSE) | yes | 2026-12-01 | no | free-local | The VMAF metric library and models (also in ffmpeg as `libvmaf`) | no | Standard. Check `ffmpeg -filters \| grep vmaf`. |
| [slhck/ffmpeg-quality-metrics](https://github.com/slhck/ffmpeg-quality-metrics) | export: metrics | 568 | MIT | yes | 2026-11-29 | no | free-local | Python CLI: PSNR/SSIM/VMAF/VIF via ffmpeg with JSON/CSV output | **yes** | JSON output suits an agent. `pip install ffmpeg-quality-metrics`. |
| [gdavila/easyVmaf](https://github.com/gdavila/easyVmaf) | export: metrics | 209 | MIT | **yes** | 2026-11-13 | no | free-local | Does the hard parts of VMAF: deinterlace, scale to display res, frame-accurate sync | **yes** | Prevents meaningless VMAF scores caused by misaligned frames. |
| [CrypticSignal/video-quality-metrics](https://github.com/CrypticSignal/video-quality-metrics) | export: encoder benchmark | 144 | MIT | yes | 2026-11-09 | no | free-local | Sweeps an encoder parameter (crf/preset) and writes an HTML report of VMAF/SSIM/PSNR plus size | no | Good for building the skill's default presets once, offline. |
| [Eyevinn/autovmaf](https://github.com/Eyevinn/autovmaf) | export: encoding ladder | 27 | MIT | yes | 2026-03-07 | no | free-local | Encodes a bitrate×resolution grid and measures VMAF for each point, to build a per-title ABR ladder | **yes** | Node/TS. Can run locally with ffmpeg (also has an AWS mode). |
| [YKLovePython/halfsize](https://github.com/YKLovePython/halfsize) | export: target size | 151 | MIT | yes | 2026-11-27 | no | free-local | `npx halfsize in.mp4 --to 16mb`: computes bitrate, picks a resolution, two-pass encodes, reports SSIM/VMAF. CLI, web app and MCP server | **yes** | Solves "fit WhatsApp 16 MB / Discord / email" in one command. Its maths is worth copying. |
| [slhck/ffmpeg-progress-yield](https://github.com/slhck/ffmpeg-progress-yield) | export: progress | 87 | MIT (LICENSE.md) | yes | 2026-10-11 | no | free-local | Wraps any ffmpeg command and yields % progress | **yes** | Gives agents and UIs a percentage instead of parsing stderr. |
| [slhck/ffmpeg-bitrate-stats](https://github.com/slhck/ffmpeg-bitrate-stats) | export: QA | 164 | MIT (LICENSE.md) | yes | 2026-10-11 | no | free-local | Bitrate stats per GOP/second (min/max/avg/peak) | yes | Checks peak bitrate against platform limits (e.g. LinkedIn 30 Mbps). |
| [FFmpeg-Builds/FFmpeg-Builds](https://github.com/FFmpeg-Builds/FFmpeg-Builds) (ex BtbN) | export: static builds | 12,090 | MIT (scripts); binaries GPL or LGPL by variant | scripts yes | 2026-11-30 | no | free-local | Daily static builds for win64, winarm64, linux64 and linuxarm64. Variants: `gpl`, `lgpl` (no x264/x265), `nonfree` (fdk-aac) | no | The standard Windows/Linux binary for CI. `nonfree` builds **can't be redistributed**. Has no macOS builds. |
| [yt-dlp/FFmpeg-Builds](https://github.com/yt-dlp/FFmpeg-Builds) | export: static builds | 1,386 | MIT (scripts); binaries GPL/LGPL | scripts yes | 2026-12-02 | no | free-local | BtbN fork with patches for yt-dlp | no | An alternative mirror. |
| [GyanD/codexffmpeg](https://github.com/GyanD/codexffmpeg) | export: builds (Windows) | 2,659 | none in repo; binaries GPLv3 (gyan.dev) | no | 2026-11-30 | no | free-local | GitHub release mirror and support repo for gyan.dev builds. Whether winget and scoop download from here is **UNVERIFIED** | no | See the install section. |
| [eugeneware/ffmpeg-static](https://github.com/eugeneware/ffmpeg-static) | export: npm binary | 1,414 | GPL-3.0 | no | 2026-03-21 | no | free-local | `npm i ffmpeg-static` downloads a static ffmpeg for mac/linux/win at install time | no | Easiest zero-config path for a Node-based skill. GPL binary, but it is run as a separate process. |
| [zackees/static_ffmpeg](https://github.com/zackees/static_ffmpeg) | export: pip binary | 75 | MIT | yes | 2026-10-28 | no | free-local | `pip install static-ffmpeg`, then `static_ffmpeg.add_paths()` in Python or the `static_ffmpeg_paths` CLI (README). Downloads ffmpeg v8 on first call, for Win/Mac/Linux | **yes** | The Python equivalent of ffmpeg-static. |
| [imageio/imageio-ffmpeg](https://github.com/imageio/imageio-ffmpeg) | export: pip binary | 308 | BSD-2-Clause | yes | 2026-11-26 | no | free-local | pip wheel that bundles an ffmpeg binary; `get_ffmpeg_exe()` | no | Bundled build is minimal (codec set limited). |
| [markus-perl/ffmpeg-build-script](https://github.com/markus-perl/ffmpeg-build-script) | export: build script | 1,231 | MIT | yes | 2026-11-22 | no | free-local | One script that builds static ffmpeg on macOS/Linux, with or without GPL/nonfree | no | For self-built LGPL macOS binaries. |
| [jellyfin/jellyfin-ffmpeg](https://github.com/jellyfin/jellyfin-ffmpeg) | export: hwaccel build | 905 | LGPL-2.1+ / GPL (LICENSE.md) | no | 2026-11-28 | no | free-local | ffmpeg fork with hardware-tonemapping patches. `tonemapx` and a d3d11 tonemap filter were confirmed in debian/patches; other filter names and portable builds are **UNVERIFIED** | **yes** | Shows how to do fast HDR→SDR on GPU. Its Linux packages are a ready hwaccel ffmpeg. |
| [SimpNick6703/ffmpeg-minimal-builds](https://github.com/SimpNick6703/ffmpeg-minimal-builds) | export: minimal builds | 2 | GPL-3.0 | no | 2026-11-22 | no | free-local | 7 to 15 MB static ffmpeg/ffprobe with NVENC, VA-API, QSV and VideoToolbox plus x264/x265 for Win/Linux/macOS | no | Fills the "small download with hwaccel" niche. 2 stars, so check it is still maintained before depending on it. |
| [AnimMouse/ffmpeg-autobuild](https://github.com/AnimMouse/ffmpeg-autobuild) | export: builds | 384 | MPL-2.0 (scripts) | scripts yes | 2026-12-01 | no | free-local | Automated **nonfree** Windows builds (fdk-aac, etc.) | no | Nonfree binaries **can't be redistributed**. Personal use only. |
| [amiaopensource/ffmprovisr](https://github.com/amiaopensource/ffmprovisr) | recipes | 583 | CC-BY-4.0 (README) | yes (credit) | 2026-12-02 | no | free-local | Archivist-grade ffmpeg recipe book: colorspace tagging, broadcast range, loudness, deinterlace, LUT application | **yes** | Correct colour metadata recipes (`-color_primaries/-color_trc/-colorspace`). CC-BY lets you adapt them with credit. |
| [rendi-api/ffmpeg-cheatsheet](https://github.com/rendi-api/ffmpeg-cheatsheet) | recipes | 1,758 | **none** (no LICENSE) | no | 2026-04-29 | no | free-local | Categorised ffmpeg commands for automation pipelines (social formats, overlays, captions) | no | Read and link only; don't copy text. |
| [leandromoreira/digital_video_introduction](https://github.com/leandromoreira/digital_video_introduction) | learning | 16,428 | BSD-3-Clause | yes | 2026-11-05 | no | free-local | Hands-on intro to codecs, chroma subsampling, bitrate | no | Good "further reading" link inside the skill. |
| [krzemienski/awesome-video](https://github.com/krzemienski/awesome-video) | index | 1,958 | CC0-1.0 | yes | 2026-10-25 | no | free-local | Curated list of streaming/encoding/QC tools | no | Discovery source. |
| [kkroening/ffmpeg-python](https://github.com/kkroening/ffmpeg-python) | wrapper | 11,023 | Apache-2.0 | yes | 2024-08-04 | no | free-local | Python filter-graph builder | no | Stale since 2024. Prefer raw argv. |
| [heristop/leclap](https://github.com/heristop/leclap) | templates: JSON→ffmpeg | 36 | MIT | yes | 2026-12-02 | no | free-local | "Deterministic video engine for AI agents": JSON template compiled to an ffmpeg command, with per-platform variants, CLI and MCP; ships `ffmpeg-static` | **yes** | Closest prior art to an ffmpeg skill that uses templates. Study its schema. |
| [reactvideoeditor/hyperframes-templates](https://github.com/reactvideoeditor/hyperframes-templates) | templates: HyperFrames | 3 | MIT | yes | 2026-07-29 | no | free-local | 19 self-contained HTML video blocks (data, titles, lower thirds) for HyperFrames: one HTML file each, no build | **yes** | Can be embedded as headless-Chromium overlays, with no Remotion license issue. |
| [muhrifqie/hyperkuy](https://github.com/muhrifqie/hyperkuy) | templates: HyperFrames | 3 | MIT | yes | 2026-10-15 | no | free-local | 66 named 9:16 design templates for HyperFrames educational shorts | no | Very new and low-signal. Check quality before relying on it. |
| [reactvideoeditor/remotion-templates](https://github.com/reactvideoeditor/remotion-templates) | templates: Remotion | 310 | MIT per README, **no LICENSE file** | partial | 2026-04-21 | no | free-local | 81 Remotion components (charts, text, transitions, lower thirds) | no | Rendering them needs **Remotion's own license** (free only for small teams). |
| [ali-abassi/remotion-templates](https://github.com/ali-abassi/remotion-templates) | templates: Remotion | 66 | **none** | no | 2026-08-23 | no | free-local | 1,000 Remotion templates (100 families) with agent-facing catalog and props | no | No license, and Remotion's license applies. Use its catalog format as inspiration only. |
| [GovinduSasanka/opus-motion-library](https://github.com/GovinduSasanka/opus-motion-library) | templates: Remotion/web | 48 | MIT | yes | 2026-11-19 | no | free-local | 616 parametrised motions, 97 transitions, 148 styles, in 16:9/1:1/9:16, with MCP | no | Remotion-based, so Remotion's license applies when rendering with it. The low star count doesn't match the scale it claims; check quality. |
| [motion-canvas/examples](https://github.com/motion-canvas/examples) | templates: Motion Canvas | 1,180 | MIT | yes | 2024-03-21 | no | free-local | Official Motion Canvas example scenes | no | Stale. |
| [hhenrichsen/motion-canvas-commons](https://github.com/hhenrichsen/motion-canvas-commons) | templates: Motion Canvas | 49 | MIT | yes | 2024-08-27 | no | free-local | Reusable Motion Canvas components (windows, code blocks, layouts) | no | Pre-1.0 and stale. |
| [prathje/motion-canvas-narrator](https://github.com/prathje/motion-canvas-narrator) | templates: Motion Canvas | 10 | MIT | yes | 2026-09-26 | no | free-local | Narration written in code with TTS timing for Motion Canvas | no | Narration-sync pattern. |
| [midrender/examples](https://github.com/midrender/examples) | templates: Revideo | 152 | **none** | no | 2026-07-10 | no | free-local | Revideo example projects | no | No license; read only. |
| [remotion-dev/template-audiogram](https://github.com/remotion-dev/template-audiogram) | templates: Remotion | 279 | **none** (Remotion license) | no | 2026-11-23 | no | free-local | Podcast audiogram (waveform plus captions) | no | Reference for an audiogram layout. |
| [vargHQ/code2video-templates](https://github.com/vargHQ/code2video-templates) | templates | 6 | MIT | yes | 2026-11-03 | no | free-local | code2video templates for agents | no | Very small; watch only. |
| [imjszhang/awesome-code-video](https://github.com/imjszhang/awesome-code-video) | index | 15 | CC0-1.0 | yes | 2026-11-27 | no | free-local | Curated video-as-code templates, shot recipes and styles | no | Discovery source for templates. |
| [vjccruz/lower-thirds-obs](https://github.com/vjccruz/lower-thirds-obs) | templates: lower thirds | 74 | MIT | yes | 2024-03-11 | no | free-local | HTML/CSS lower thirds for OBS browser source | no | Can be repurposed as transparent overlays. Stale. |
| [Eyevinn/ograf-editor](https://github.com/Eyevinn/ograf-editor) | templates: broadcast graphics | 8 | MIT | yes | 2026-06-11 | no | free-local | Web editor for EBU **OGraf** HTML graphics templates | **yes** | OGraf is an open broadcast standard for HTML lower thirds. A useful template schema to align with. |
| [KinetraLive/kinetra-app](https://github.com/KinetraLive/kinetra-app) | templates: broadcast graphics | 9 | AGPL-3.0 | no | 2026-11-30 | no | free-local | Broadcast graphics app: lower thirds, tickers, scoreboards | no | AGPL. Reference only. |
| [friction2d/friction](https://github.com/friction2d/friction) | AE alternative | 2,145 | GPL-3.0 | no | 2026-11-24 | no | free-local | 2D motion graphics app (enve successor) | no | enve itself is archived. Desktop app, not scriptable. |
| [NatronGitHub/Natron](https://github.com/NatronGitHub/Natron) | AE alternative | 5,797 | GPL-2.0 | no | 2026-12-02 | no | free-local | Node-based compositor (Nuke-like), scriptable in Python | no | Heavy. Reference. |
| [inlife/nexrender](https://github.com/inlife/nexrender) | AE automation | 1,867 | MIT | yes | 2026-11-30 | no | free-local (needs paid AE) | Data-driven After Effects template rendering | no | Requires Adobe After Effects, so it is out of scope for a free skill. |
| [dmtrKovalenko/fframes](https://github.com/dmtrKovalenko/fframes) | renderer | 3,340 | MIT | yes | 2026-12-01 | no | free-local | Rust SVG-per-frame video renderer, claims 30× faster than Remotion; ships an agent skill | no | An alternative engine. Benchmark before adopting. |
| [digitalsamba/agent-video-toolkit](https://github.com/digitalsamba/agent-video-toolkit) | agent toolkit | 2,934 | MIT | yes | 2026-12-01 | no | free-local + paid APIs | Claude Code/Codex toolkit: script, voiceover, music, clips, render | no | Competitor/prior art. Look at how it handles API keys. |
| [skyzhao1223/free-for-creators](https://github.com/skyzhao1223/free-for-creators) | assets: index | 121 | CC0-1.0 | yes | 2026-11-30 | no | free-local | 226 asset sources (music, SFX, footage, fonts, icons, LUTs) each tagged with license, attribution, monetisation and whether an account is needed. JSON data, weekly link check | **yes** | Machine-readable JSON in `data/` that a skill can query. It is a pointer: verify each site's license yourself. |
| [microsoft/fluentui-emoji](https://github.com/microsoft/fluentui-emoji) | assets: emoji | 10,266 | MIT | yes | 2026-08-24 | no | free-local | 3D/color/flat/high-contrast emoji as PNG/SVG | no | 3D emoji look great as stickers in reels. |
| [simple-icons/simple-icons](https://github.com/simple-icons/simple-icons) | assets: brand icons | 26,314 | CC0-1.0 | yes* | 2026-12-02 | no | free-local | 3,000+ brand logos as SVG | no | *The SVG files are CC0, but **the logos are trademarks**. Use them only for nominative reference. |
| [iconoir-icons/iconoir](https://github.com/iconoir-icons/iconoir) | assets: icons | 4,718 | MIT | yes | 2026-11-21 | no | free-local | 1,383 SVG icons (regular plus solid) | no | Alternative to lucide/tabler (already covered). |
| [phosphor-icons/core](https://github.com/phosphor-icons/core) | assets: icons | 413 | MIT | yes | 2026-01-06 | no | free-local | Phosphor raw SVGs in 6 weights (thin…duotone) | **yes** | Duotone weight fits video overlays well. |
| [fontsource/fontsource](https://github.com/fontsource/fontsource) | assets: fonts | 6,314 | MIT (tooling); fonts OFL/Apache per family | yes | 2026-11-28 | no | free-local | Every Google/open font as an npm package (`@fontsource/inter`) | no | Offline, version-pinned fonts for headless rendering. |
| [IBM/plex](https://github.com/IBM/plex) | assets: fonts | 11,818 | OFL-1.1 | yes | 2026-11-24 | no | free-local | IBM Plex Sans/Serif/Mono/Condensed plus many scripts | no | Corporate-neutral caption font. |
| [arrowtype/recursive](https://github.com/arrowtype/recursive) | assets: fonts | 3,933 | OFL-1.1 | yes | 2025-10-02 | no | free-local | Variable sans/mono with "casual" axis | no | Variable axes can be animated for kinetic type. |
| [pexels/pexels-javascript](https://github.com/pexels/pexels-javascript) | asset API SDK | 179 | **none** | no | 2024-06-18 | no | free-API-key | Official Pexels JS client | no | No license and stale. Calling the REST API directly is simpler. |
| [unsplash/unsplash-js](https://github.com/unsplash/unsplash-js) | asset API SDK | 2,195 | MIT | yes | 2026-10-06 | no | free-API-key | Official Unsplash client | no | |
| [MTG/freesound-python](https://github.com/MTG/freesound-python) | asset API SDK | 160 | MIT | yes | 2026-10-22 | no | free-API-key | Official Freesound API client | no | |
| [WordPress/openverse](https://github.com/WordPress/openverse) | asset API (server) | 923 | MIT | yes | 2026-12-01 | no | free (API) | Openverse monorepo (API plus frontend): search over CC-licensed images and audio | no | The old `openverse-api` repo is archived. |
| [fal-ai/fal-js](https://github.com/fal-ai/fal-js) | AI API SDK | 190 | MIT | yes | 2026-12-02 | no | paid-API | fal.ai JS client | no | |
| [replicate/replicate-python](https://github.com/replicate/replicate-python) | AI API SDK | 920 | Apache-2.0 | yes | 2025-08-26 | no | paid-API | Replicate client | no | |
| [elevenlabs/elevenlabs-python](https://github.com/elevenlabs/elevenlabs-python) | AI API SDK | 3,203 | MIT | yes | 2026-12-02 | no | freemium | ElevenLabs TTS/music/STT client | no | |
| [runwayml/sdk-node](https://github.com/runwayml/sdk-node) | AI API SDK | 21 | Apache-2.0 | yes | 2026-11-20 | no | paid-API | Runway API client | no | |
| [lumalabs/lumaai-python](https://github.com/lumalabs/lumaai-python) | AI API SDK | 45 | Apache-2.0 | yes | 2026-08-20 | no | paid-API | Luma Dream Machine client | no | |
| [hexgrad/kokoro](https://github.com/hexgrad/kokoro) | local AI: TTS | 10,532 | Apache-2.0 (code and weights per README) | yes | 2025-08-06 | no | free-local | 82M-param TTS that runs on CPU | no | The free alternative to ElevenLabs for voiceover. |
| [resemble-ai/chatterbox](https://github.com/resemble-ai/chatterbox) | local AI: TTS | 28,356 | MIT | yes | 2026-11-04 | no | free-local | Open TTS with voice cloning | no | GPU recommended. |
| [ACE-Music/ACE-Step](https://github.com/ACE-Music/ACE-Step) | local AI: music | 5,146 | Apache-2.0 | yes | 2026-02-15 | no | free-local | Open music generation model | no | GPU required. Free alternative to Suno. |
| [facebookresearch/audiocraft](https://github.com/facebookresearch/audiocraft) | local AI: music | 23,991 | MIT code / **CC-BY-NC weights** (README) | **no** for output use | 2026-03-03 | no | free-local | MusicGen/AudioGen | no | The NC weights rule it out for commercial videos. |
| [Lightricks/LTX-Video](https://github.com/Lightricks/LTX-Video) | local AI: video | 11,583 | Apache-2.0 code; weights under the LTX community license (README) | partial | 2026-11-02 | no | free-local | Open video generation model | no | Weights license is not OSI. Read it before shipping output commercially. |
| [Wan-Video/Wan2.1](https://github.com/Wan-Video/Wan2.1) | local AI: video | 17,550 | Apache-2.0 | yes | 2026-03-05 | no | free-local | Open video generation (T2V/I2V) | no | Heavy GPU. |

**Count:** 88 GitHub rows.
- 54 rows are under 1,000 stars. 21 are flagged hidden gem ("yes" or **yes**). Stale, low-signal and "check quality" rows were un-flagged.
- **Not found despite searching:** credible repos of CC0 light-leak or grain plates, ffmpeg "social presets" collections, and standalone hwaccel-detection helpers. GitHub code and topic search returned only 0 to 2-star repos or unrelated items. See the recommendations for how to fill those gaps (generate plates procedurally; detect hwaccel with `ffmpeg -hwaccels` / `-encoders`).

## 2. Table: non-GitHub services (official pages read today where noted; Openverse, Kling, Veo price and Suno are partly or wholly UNVERIFIED)

| name+link | category | stars | license (verified) | permissive? | last push | archived | cost | what it does | hidden-gem? | notes |
|---|---|---|---|---|---|---|---|---|---|---|
| [Pexels API](https://www.pexels.com/api/documentation/) | stock photo+video | n/a | Pexels license (free, any use within guidelines) | yes-ish (custom) | n/a | n/a | free-API-key | Photo and **video** search | no | 200 req/h, 20k/month by default (can be raised for free). Requires a prominent "Photos provided by Pexels" link and photographer credit "when possible". Video endpoints are under `/v1/videos/`. |
| [Pixabay API](https://pixabay.com/api/docs/) | stock photo+video | n/a | Pixabay Content License | yes-ish (custom) | n/a | n/a | free-API-key | Image search plus a separate **video** endpoint | no | 100 req/60 s per key. Results **must be cached 24 h**. No permanent hotlinking of images, so download them. Show users the source. The API **doesn't document music**. Full-res URLs need approval. |
| [Unsplash API](https://unsplash.com/documentation) | stock photo | n/a | Unsplash License | yes-ish (custom) | n/a | n/a | free-API-key | Photos only | no | Demo 50 req/h, production 1,000 req/h after approval. **Must hotlink** `images.unsplash.com` and call `/photos/:id/download` on each use. Credit photographer and Unsplash. No video. |
| [Freesound API](https://freesound.org/docs/api/overview.html) | SFX/audio | n/a | per sound: CC0 / CC-BY / CC-BY-NC | varies | n/a | n/a | free-API-key | Search and preview of sounds | yes | Token auth, 60/min and 2,000/day. **Original-quality download needs OAuth2** (30/min, 500/day). The page read did not list license types. CC0/CC-BY per sound comes from free-for-creators, and the existence of NC sounds plus the exact license filter syntax are **UNVERIFIED**. |
| [Openverse API](https://api.openverse.org/v1/) | CC images+audio | n/a | per item (CC licenses, PD) | varies | n/a | n/a | free (registration for higher limits) | Search over CC-licensed images and audio from many sources | yes | **UNVERIFIED:** anonymous access and throttle numbers (the docs page did not render). The license filter parameter name is also **UNVERIFIED**. |
| [Gemini API: Veo / Lyria / Nano Banana](https://aistudio.google.com/docs/pricing) | AI video/music/image | n/a | output per Google terms | n/a | n/a | n/a | paid-API | Image (Nano Banana) and music (Lyria) | no | Page read today: Lyria 3.5 is $0.08/song, Lyria 3 Clip is $0.04. Nano Banana 2.1 is $0.034 per 1K image. Gemini Omni 1.2 Flash video is about $0.07/s at 720p. None of these have a free tier. **Veo price not found on this page (UNVERIFIED there).** Veo 3.1 is resold by Runway at 40 credits/s ($0.40/s) with audio, and by fal (Veo 3.1 Fast) at $0.15/s. |
| [Runway API](https://docs.dev.runwayml.com/guides/pricing/) | AI video (multi-model) | n/a | n/a | n/a | n/a | n/a | paid-API | Gen-4.5 (12 cr/s), Gen-4 Turbo (5 cr/s), plus resold Kling, Veo, Seedance, WAN, MiniMax | no | 1 credit = $0.01. Free tier not stated. |
| [Luma API](https://lumalabs.ai/api/pricing) | AI video/image | n/a | n/a | n/a | n/a | n/a | paid-API | Ray3.2 video (5 s 720p = 100 credits), Uni-1.1 images | no | Pay-as-you-go "Build" plan. Free tier not stated. The page itself shows a pricing discrepancy (verify in console). |
| Kling (via [fal](https://fal.ai/pricing) / [Runway](https://docs.dev.runwayml.com/guides/pricing/)) | AI video | n/a | n/a | n/a | n/a | n/a | paid-API | Kling 2.5 to 4.0 | no | fal: Kling v2.6 Pro $0.07/s, v3 $0.14/s. **Kling's own developer portal was not checked (UNVERIFIED).** |
| [fal.ai](https://fal.ai/pricing) | AI model marketplace | n/a | n/a | n/a | n/a | n/a | paid-API | Per-output pricing for hundreds of image/video/audio models, prepaid credits | no | Free credits not stated. Per-model price at `fal.ai/models/<id>/llms.txt`, which is agent-friendly. |
| [Replicate](https://replicate.com/pricing) | AI model marketplace | n/a | n/a | n/a | n/a | n/a | paid-API | Per-second hardware or per-output pricing | no | e.g. flux-schnell $3 per 1,000 images, wan-2.1-i2v-720p $0.25/s. Free tier not stated. |
| [ElevenLabs API](https://elevenlabs.io/pricing/api) | AI voice/music | n/a | n/a | n/a | n/a | n/a | freemium | TTS, STT (Scribe), Eleven Music API ($0.15/min) | no | Free tier: 10k chars on v3/Multilingual, 20k on Turbo. Commercial music license from Starter ($6/mo). Commercial use of free TTS is not stated on that page. |
| Suno | AI music | n/a | n/a | n/a | n/a | n/a | **no public API** | n/a | no | As of Jul to Oct 2026 reports, Suno has only an invite-only partner program ([DMN, 2026-07-03](https://www.digitalmusicnews.com/2026/07/03/suno-is-opening-an-api-partner-program/)). "Suno APIs" sold online are unofficial wrappers and carry ToS/legal risk. Use Lyria, ElevenLabs Music or ACE-Step instead. |

## 3. ffmpeg installation per OS for laypeople

**Rule of thumb for the skill:** first run `ffmpeg -version`. If it fails, show the one-liner for the user's OS. Then run `ffmpeg -hide_banner -encoders | grep -E "libx264|h264_(videotoolbox|nvenc|qsv|amf|mf)"` to learn what can be used.

### Windows 10/11
1. Run `winget install ffmpeg`. This installs the gyan.dev **full** release build, per [gyan.dev](https://www.gyan.dev/ffmpeg/builds/).
   - Smaller option: `winget install "FFmpeg (Essentials Build)"`.
   - Close and reopen the terminal afterwards so PATH refreshes.
2. Alternatives listed on gyan.dev:
   - Chocolatey: `choco install ffmpeg` (essentials) or `choco install ffmpeg-full`, run from an admin shell.
   - Scoop: `scoop install ffmpeg` (full) or `scoop install ffmpeg-essentials`.
3. Manual (portable, no admin):
   - Download `ffmpeg-master-latest-win64-gpl.zip` (or `-lgpl`) from the `latest` release tag of FFmpeg-Builds/FFmpeg-Builds. Asset names were confirmed via the API today.
   - Unzip it, then point the skill at `bin\ffmpeg.exe` directly so nothing needs to go on PATH.
   - The builds need Windows 10 22H2 or later.

### macOS
1. Homebrew:
   - Install Homebrew if it is missing: `/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"`.
   - Then run `brew install ffmpeg`. The formula is at 9.1, licensed GPL-3.0-or-later ([formulae.brew.sh](https://formulae.brew.sh/formula/ffmpeg)).
   - `ffmpeg-full` exists as a separate formula with additional libraries; which ones is **UNVERIFIED**. Check with `ffmpeg -filters | grep -E "vmaf|placebo|zscale"`. The local Homebrew `ffmpeg` here had `libvmaf`, `lut3d`, `haldclut` and `tonemap`, but no `zscale` or `libplacebo`.
2. Without Homebrew, for Apple Silicon:
   - Download from [martin-riedl.de](https://ffmpeg.martin-riedl.de/), e.g. `curl -L -o ffmpeg.zip https://ffmpeg.martin-riedl.de/redirect/latest/macos/arm64/release/ffmpeg.zip && unzip ffmpeg.zip`.
   - The site does not state the build license; its build script is open source.
   - Intel macOS builds end in January 2027 (release).
   - Downloaded binaries may need `xattr -d com.apple.quarantine ./ffmpeg`. This is standard Gatekeeper behaviour and was not tested here.
3. [evermeet.cx](https://evermeet.cx/ffmpeg/) is **Intel-only**. The author does not plan Apple Silicon builds, and the download API was removed. Don't recommend it for new Macs.

### Linux
- Debian/Ubuntu/Mint: `sudo apt update && sudo apt install ffmpeg`.
- Arch: `sudo pacman -S ffmpeg`.
- Fedora: `sudo dnf install ffmpeg-free`. Its codec set is limited; for full x264/x265, enable RPM Fusion and use `sudo dnf swap ffmpeg-free ffmpeg --allowerasing`. These Fedora commands come from general knowledge and were **not re-verified today**.
- Distro ffmpeg is often 1 or 2 majors behind. For a current static binary, use FFmpeg-Builds `ffmpeg-master-latest-linux64-gpl.tar.xz` (needs glibc 2.28 or newer) or the linuxarm64 build.
- [johnvansickle.com](https://johnvansickle.com/ffmpeg/) static builds are **stale**: git build 2024-06-29, release 7.0.2. They are GPLv3. Don't make them the default.

### Zero-install via package managers the agent already has
- Node: `npm i ffmpeg-static` ([GPL-3.0 wrapper](https://github.com/eugeneware/ffmpeg-static)).
- Python: `pip install static-ffmpeg` ([MIT](https://github.com/zackees/static_ffmpeg)) or `imageio-ffmpeg` (BSD-2).

### Licensing note (GPL vs LGPL builds)
- FFmpeg itself is **LGPL-2.1+**. It becomes **GPL** when built with `--enable-gpl`, which is needed for libx264, libx265 and some filters. Source: jellyfin-ffmpeg LICENSE.md, which mirrors upstream.
- These builds are GPL (v3):
  - gyan.dev (all builds).
  - Homebrew `ffmpeg`.
  - johnvansickle.
  - evermeet (`--enable-gpl --enable-version3`).
  - FFmpeg-Builds `gpl`.
- FFmpeg-Builds `lgpl` drops x264/x265. For H.264 output, use hardware encoders instead (`h264_videotoolbox`, `h264_nvenc`, `h264_qsv`, `h264_amf`, `h264_mf`).
- **`nonfree` builds** (fdk-aac; FFmpeg-Builds `nonfree`, AnimMouse) **may not be redistributed**.
- For an MIT/Apache skill: **don't bundle binaries**. Install them or download them at run time, and invoke ffmpeg as a separate process. Running a GPL program as a subprocess does not make the skill GPL.
- If you do redistribute a GPL binary (e.g. inside an installer), you must ship the license and a source offer for that exact build.

## 4. Social platform export specs

Safe default master for vertical: 1080×1920, H.264 High, yuv420p, CFR at the source rate (30 or 60), AAC-LC 48 kHz, `-movflags +faststart`. Example:

```
ffmpeg -i in.mov -vf "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,format=yuv420p" -c:v libx264 -profile:v high -preset slow -crf 18 -maxrate 12M -bufsize 24M -g 15 -bf 2 -c:a aac -b:a 192k -ar 48000 -movflags +faststart out.mp4
```

`-g` is half the fps (here 30 fps), per YouTube's "closed GOP, half the frame rate". This command was smoke-tested with a lavfi source on Homebrew ffmpeg 2026-12-02. The `noise`, `gradients` and `blend=screen` recipes in recommendation 10 were also smoke-tested.

| Platform | Resolution / aspect | fps | bitrate guidance | max length / size | safe zone | source quality |
|---|---|---|---|---|---|---|
| **YouTube** (long-form) | Any. 1080p and 2160p are typical | Same as recorded: 24/25/30/48/50/60 | SDR 1080p: 8 Mbps (24-30 fps) / 12 Mbps (48-60). 4K: 35-45 / 53-68 Mbps. Audio: AAC-LC or Opus 48 kHz, stereo 384 kbps | n/a here | n/a | **Official**: [support.google.com/youtube/answer/1722171](https://support.google.com/youtube/answer/1722171). Container MP4 with moov atom at the front, H.264 High, 2 B-frames, closed GOP of half the fps, CABAC, 4:2:0. |
| **YouTube Shorts** | Square or vertical (9:16, 1080×1920) | as above | as above | **≤ 3 min** (uploads from 2024-10-15) | Third-party estimate of about 120 px top, 300 px bottom and 96 px right on 1080×1920 (**UNVERIFIED**, e.g. [poster.ly](https://www.poster.ly/tools/youtube-shorts-safe-zone-checker)). Google publishes overlay PNGs in [universalsafezones-youtube.pdf](https://services.google.com/fh/files/misc/universalsafezones-youtube.pdf) (not numerically read). | **Official** for length and aspect: [answer/15424877](https://support.google.com/youtube/answer/15424877) |
| **Instagram Reels** | 9:16, 1080×1920 (common practice, **UNVERIFIED**) | **UNVERIFIED** | no official figure found | **3 min** since Jan 2025 (press: [Social Media Today](https://www.socialmediatoday.com/news/instagram-officially-expands-reels-length-3-minutes/737766/); no official Meta post found, **UNVERIFIED primary**) | Ads: keep **bottom 35%** free of text, per Meta's dev docs ([reels-ads](https://developers.facebook.com/docs/marketing-api/creative/reels-ads), seen via search, not fetched). Third-party guides add 14% top and 6% sides, and 40% bottom when a disclaimer is shown (**UNVERIFIED**). | mixed |
| **TikTok** | 9:16 recommended; ads min 540×960 (official); 1080×1920 per third-party guides | **UNVERIFIED** | Ads: at least 516 kbps | Ads (non-Spark): ≤ 10 min, ≤ 500 MB, mp4/mov/mpeg/3gp/avi. Organic: third-party sources conflict (10 min in-app, 60 min web upload; files 72 MB Android / 287 MB iOS / up to 1 GB web) (**UNVERIFIED**, e.g. [Kapwing](https://kapwing.com/resources/the-best-tiktok-video-size-guide-for-2022/)) | TikTok publishes downloadable safe-zone files for ads (LTR/RTL, with or without anchors); no numbers given | **Official (ads only)**: [ads.tiktok.com in-feed specs](https://ads.tiktok.com/help/article/tiktok-auction-in-feed-ads). The support.tiktok.com organic page did not render. |
| **LinkedIn** | 256×144 to 4096×2304; aspect 1:2.4 to 2.4:1 (9:16 vertical allowed) | 10-60 | 192 kbps to 30 Mbps | 3 s to **15 min**, 75 KB to **5 GB**. Formats: MP4, MOV, WEBM, MKV, … | none published on that page | **Official**: [linkedin.com/help/linkedin/answer/a548372](https://www.linkedin.com/help/linkedin/answer/a548372) |
| **X (Twitter)** | up to 1080p (Premium page snippet); other values **UNVERIFIED** | **UNVERIFIED** | n/a | Free accounts: **2 min 20 s (140 s), 512 MB**. Premium: up to 4 h at 1080p on web/iOS (Android 10 min), up to 16 GB; videos over 2 h at 720p. X's own Media Studio FAQ instead says about 3 h / 8 GB, so the sources **conflict**. | none published | help.x.com returned 403 to direct fetch. Figures come from X help-page search snippets ([premium-longer-videos](https://help.x.com/en/using-x/premium-longer-videos), [x-videos](https://help.x.com/en/using-x/x-videos)). Treat as **UNVERIFIED**. |

**Practical safe zone for 9:16 (worst case across Reels, TikTok and Shorts):** keep captions and CTAs inside roughly y = 14% to 65% and x = 6% to 91% of a 1080×1920 frame. That uses Meta's 14% top, 35% bottom and 6% sides, plus the 96 px (about 9%) right rail from the Shorts estimate. These numbers combine **UNVERIFIED** third-party figures, so treat them as a design heuristic, not a spec.

## 5. Top recommendations

1. **Use `ab-av1 crf-search` (MIT) as the "smart export" step.** Target VMAF 93-95 with libx264 for social and svt-av1 for archive. Copy `halfsize`'s (MIT) bitrate maths for "fit in N MB" (WhatsApp 16 MB, Discord/WeChat 20 MB).
2. **Make HDR→SDR automatic.** Detect `color_transfer=smpte2084|arib-std-b67` with ffprobe.
   - Prefer ffmpeg `libplacebo` tonemapping when it is available.
   - Otherwise use the `zscale`+`tonemap=hable` CPU chain (untested here, because it needs zimg).
   - `dovi_tool` (MIT) is only needed when stream-copying Dolby Vision.
   - Use jellyfin-ffmpeg's patches as the reference for GPU tonemapping.
3. **Ship your own LUTs as CC0** instead of bundling third-party packs. Generate them with `lutgen-rs` (MIT) from brand palettes. Only slaycamera/luts (CC-BY, credit) and priikone/aces-looks (BSD, ACES-only) are cleanly licensed third-party looks. Darktable and Lightroom packs are reference only.
4. **Auto colour match between clips:** port Reinhard/PDF transfer from the MIT repos (jrosebr1, pengbo-learn) into a keyframe-stats → `lut3d` bake. Avoid shipping color-matcher (GPL) and WB_sRGB (NC).
5. **ffmpeg install doctor:** check `ffmpeg -version`, `-encoders`, `-hwaccels` and `-filters` (vmaf, zscale, libplacebo), then print the exact OS one-liner from section 3. Never bundle binaries. Default to `winget install ffmpeg`, `brew install ffmpeg` or `apt install ffmpeg`, and fall back to FFmpeg-Builds or martin-riedl static builds.
6. **Platform presets as data.** Keep a YAML/JSON table built from section 4: resolution, fps, bitrate caps, max duration and safe-zone box. The skill can then check duration, size and peak bitrate (use `ffmpeg-bitrate-stats`) before handing off the file.
7. **Templates: favour plain-HTML engines over Remotion** to avoid its license. reactvideoeditor/hyperframes-templates (MIT, 19 blocks) and Eyevinn/ograf-editor (EBU OGraf standard) are the best references. Study heristop/leclap (MIT) for a JSON-template→ffmpeg schema built for agents.
8. **Asset sourcing order:** use free-for-creators' CC0 JSON to choose sources, then:
   - Pexels API for video (200/h; credit link).
   - Pixabay API for video (cache 24 h, download don't hotlink).
   - Freesound API with a `CC0` filter for SFX.
   - Openverse for CC images and audio.
   - Always record the license and attribution string next to every downloaded asset.
9. **AI generation is paid and opt-in.** Route through fal.ai or Replicate (one key, per-output prices, `llms.txt` per model) or the Runway API. Gemini Lyria ($0.04-0.08/song) is the cheapest official music API. There is no public Suno API, so don't integrate unofficial wrappers. Local free fallbacks: Kokoro (Apache) for voice and ACE-Step (Apache) for music. Avoid MusicGen weights (NC).
10. **Overlays (grain, light leaks) and fonts:** no credible CC0 grain or light-leak plate repos were found. Generate them procedurally in ffmpeg (`noise=alls=12:allf=t+u`, `geq`/`gradients` + `blend=screen` for leaks) so you own them as CC0. Use fontsource (offline OFL fonts), Phosphor/iconoir (MIT) and Fluent emoji (MIT). Treat simple-icons as trademarks.

## Sources (non-GitHub, read 2026-12-02)
- gyan.dev builds and installers: https://www.gyan.dev/ffmpeg/builds/
- FFmpeg-Builds README: https://github.com/BtbN/FFmpeg-Builds
- evermeet: https://evermeet.cx/ffmpeg/
- johnvansickle: https://johnvansickle.com/ffmpeg/
- martin-riedl: https://ffmpeg.martin-riedl.de/
- Homebrew: https://formulae.brew.sh/formula/ffmpeg
- YouTube encoding: https://support.google.com/youtube/answer/1722171
- Shorts length: https://support.google.com/youtube/answer/15424877
- LinkedIn: https://www.linkedin.com/help/linkedin/answer/a548372
- TikTok ads: https://ads.tiktok.com/help/article/tiktok-auction-in-feed-ads
- Pexels: https://www.pexels.com/api/documentation/
- Pixabay: https://pixabay.com/api/docs/
- Unsplash: https://unsplash.com/documentation
- Freesound: https://freesound.org/docs/api/overview.html
- Gemini/AI Studio pricing: https://aistudio.google.com/docs/pricing
- Runway: https://docs.dev.runwayml.com/guides/pricing/
- fal: https://fal.ai/pricing
- Replicate: https://replicate.com/pricing
- Luma: https://lumalabs.ai/api/pricing
- ElevenLabs: https://elevenlabs.io/pricing/api
- Suno partner program: https://www.digitalmusicnews.com/2026/07/03/suno-is-opening-an-api-partner-program/
- X: https://help.x.com/en/using-x/premium-longer-videos (403 on fetch; via search snippets)
- Instagram 3 min: https://www.socialmediatoday.com/news/instagram-officially-expands-reels-length-3-minutes/737766/
