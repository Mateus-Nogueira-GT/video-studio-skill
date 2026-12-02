# Captions and speech-to-text

Automatic captions need (1) a speech-to-text engine and (2) a Chromium browser (Chrome/Edge/Chromium) to draw the
animated text. Everything runs locally and free; audio never leaves the computer.

## Engines (the first one found is used; force with `--engine`)
| Engine | Install (ask the user first) | Notes |
|---|---|---|
| `faster-whisper` (Python package) | `python3 -m pip install faster-whisper` | Best quality/speed on CPU and NVIDIA. Python 3.9–3.13 have wheels; on very new Python versions prefer the next option |
| `whisper-ctranslate2` (CLI of faster-whisper) | Install [uv](https://docs.astral.sh/uv/getting-started/installation/), then `uv tool install --python 3.12 whisper-ctranslate2` | Recommended for laypeople: uv brings its own Python 3.12, so it works whatever Python the system has (tested in research on Windows, macOS and Linux) |
| `mlx-whisper` | `python3 -m pip install mlx-whisper` | Apple Silicon Macs only, very fast |
| `whisper.cpp` | macOS `brew install whisper-cpp`; Windows: release zip from github.com/ggml-org/whisper.cpp; then `vstudio models get small` | No Python packages. Models (MIT) download from Hugging Face |
| `openai-whisper` | `python3 -m pip install openai-whisper` | Needs PyTorch (large download), slowest |

Model sizes: `tiny` (draft) < `base` < `small` (default, good for Portuguese/Spanish/English) < `medium`
(hard audio, accents) < `large-v3-turbo` (best, slower). First use downloads the model (75 MB – 1.6 GB).

## Accuracy tips
- Always pass `--language` when known. Pass names/jargon with `--prompt "Claude, Anthropic, CapCut"`.
- Fix recurring mistakes with `"replace": {"wrong": "right"}` in the project `captions` block.
- Music under speech lowers accuracy: transcribe the clean voice track before adding music (`"source": "auto"` in
  a project already transcribes the edited timeline *before* music is mixed).

## Without a browser
Export plain subtitles: `vstudio transcribe in.mp4` writes `in.srt`. Soft subtitles (toggleable) can be muxed:
`ffmpeg -i in.mp4 -i in.srt -c copy -c:s mov_text out.mp4`. Burned-in classic subtitles need an ffmpeg build with
libass (`subtitles` filter; Homebrew's default ffmpeg lacks it).

## Other caption tools (optional, see catalog)
pycaps (CSS-styled captions, MIT), pysubs2 (ASS files, MIT), stable-ts (archived), WhisperX (word alignment,
diarization; GPU recommended). Full list: `catalog/TOOLS.md` → captions-transcription.
