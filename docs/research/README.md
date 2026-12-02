# Research notes

Raw research reports (December 2026) behind `catalog/tools.json` / `catalog/TOOLS.md`. Every GitHub repository was
checked with the GitHub API (stars, license — LICENSE file opened when the API said NOASSERTION — last push,
archived flag). A first foundation survey of 107 repositories (November 2026) is merged into the catalog.

| File | Scope |
|---|---|
| 01-engines-ai-editing.md | Programmatic video engines, AI editing/clipping, agent skills and MCP servers |
| 02-motion-vfx-transitions.md | Animation, 2D/3D, Lottie/Rive, shaders, transitions, scriptable AE alternatives |
| 03-captions-audio.md | Transcription, captions, audio repair, SFX/music, TTS (code vs. weight licenses) |
| 04-color-export-templates-assets.md | Color/LUTs, encoding/export, templates, assets, stock and AI-generation APIs, ffmpeg install per OS |
| 05-agent-install-paths.md | How each AI agent installs and loads skills (paths, commands, sources) |

Figures are as of the dates in each file; run `python3 scripts/build_catalog.py --verify` to refresh.
