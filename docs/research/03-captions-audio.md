# C. Captions, audio treatment, SFX/music, TTS: open-source tools for a video-editing Skill (2026-12-02)

## How this was checked

- **GitHub:** every row was checked with `gh api repos/OWNER/REPO` on 2026-12-02 for stars, SPDX licence, `pushed_at` and `archived`. Renamed repos are listed under their canonical name. Some redirects were found: NVIDIA/NeMo -> NVIDIA-NeMo/Speech, argmaxinc/WhisperKit -> argmax-oss-swift, FunAudioLLM/SenseVoice -> QwenAudio/SenseVoice, Blaizzy/mlx-audio -> Neywa-Labs/mlx-audio, ace-step -> ACE-Music, neutts-air -> neuphonic/neutts.
- **Licence files:** for repos the API reports as `NOASSERTION` or `null`, the LICENSE file itself was opened.
- **Model weights:** licences were read from the Hugging Face API field `cardData.license`, using `curl -L` for redirected names.
- **Python support:** taken from PyPI JSON (`requires_python`, wheel tags). On top of that, `uv pip compile --only-binary :all:` was run for Python 3.12, 3.13 and 3.14 on Windows x64, macOS arm64 and Linux x64. The macOS run used `MACOSX_DEPLOYMENT_TARGET=14.0`, because current onnxruntime ships macOS-14-only arm64 wheels.
  - **Caveat:** uv ignores upper bounds in `requires-python`. Declared caps such as `<3.13` are listed separately, and plain `pip` will enforce them.
- **Already covered in the earlier foundation survey (merged into `catalog/tools.json`)** (cited here, not re-researched): whisper.cpp, whisperX, transformers.js, libass, rnnoise, ffmpeg-normalize, libebur128, demucs (facebookresearch), Tone.js, realtime-bpm-analyzer, essentia.js, auto-editor and silero-vad (as references).
- **Permissive?** uses the parent file's rule.
  - "yes": MIT, Apache-2.0, BSD, ISC, Zlib, Unlicense, CC0, and CC-BY-4.0 (with credit).
  - "link only": GPL, LGPL, AGPL, MPL, CC-BY-NC*, and custom or community licences.
- **Hidden gem:** 100–5,000 stars and genuinely useful. **33 of the 56 rows are in the 100–5,000 range**, and 2 more are tiny (under 100).
- **Python column legend:** "3.12/3.13/3.14 W M L" means binary-only resolution succeeded on Windows, Mac arm64 and Linux. "sdist" means a pure-Python sdist is needed, which pip builds fine. "BLOCK" means a native build is needed.

## Table

### 1. Transcription with word timestamps

| repo | category | stars | licence code (verified) | weights/assets licence if different | permissive? | last push | archived | runtime + Python range | CPU ok? | cost | what it does | install | hidden gem? | notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| [SYSTRAN/faster-whisper](https://github.com/SYSTRAN/faster-whisper) | ASR | 27,183 | MIT | Whisper weights MIT (HF `Systran/faster-whisper-large-v3`: mit) | yes | 2026-11-25 | no | Python >=3.9; ctranslate2 4.9.1 wheels cp39–cp315 for Win/macOS arm+x86/Linux. Resolves on 3.12–3.14 W M L (macOS 14+ for onnxruntime 1.32) | yes (int8) | free-local | Whisper on CTranslate2; README: "up to 4 times faster than openai/whisper". `word_timestamps=True`, built-in Silero VAD filter | `pip install faster-whisper` | no | De facto engine. Last PyPI release 1.2.1 (2025-10), but the repo is active. Pulls onnxruntime only for VAD |
| [Softcatala/whisper-ctranslate2](https://github.com/Softcatala/whisper-ctranslate2) | ASR CLI | 1,377 | MIT | same as faster-whisper | yes | 2026-11-22 | no | Classifiers 3.6–3.14; resolves 3.12–3.14 W M L | yes | free-local | Drop-in **CLI** for the `whisper` command on faster-whisper: `--word_timestamps`, `--highlight_words`, VAD, srt/vtt/json output, diarization option | `uv tool install whisper-ctranslate2` | **yes** | Best "no-code" front door for an agent: one command produces SRT plus JSON with per-word times |
| [Purfview/whisper-standalone-win](https://github.com/Purfview/whisper-standalone-win) | ASR binary | 3,261 | **none** (no LICENSE file; README only) | Whisper MIT | link only (no licence) | 2025-11-07 | no | **No Python**. Standalone x86-64 executables for Win 10+, Linux 5.15+; older Faster-Whisper builds also for macOS 10.15+ (README) | yes | free-local | Faster-Whisper-XXL executable with word timestamps, VAD and many subtitle-format options | download a release `.7z`/`.zip` | **yes** | Easiest path on Windows when Python is absent. **Link, don't redistribute** (no licence; the "Pro" build is donor-only). No arm64 Mac build |
| [istupakov/onnx-asr](https://github.com/istupakov/onnx-asr) | ASR | 394 | MIT | Parakeet v2/v3 ONNX: CC-BY-4.0. Whisper: MIT | yes | 2026-12-02 | no | Pure Python >=3.10 + onnxruntime (cp311–cp314). Resolves 3.12–3.14 W M L | yes (very fast) | free-local | Tiny dependency set (numpy + onnxruntime, **no torch**). Runs NVIDIA Parakeet TDT v2/v3, Canary, GigaAM and Whisper. Built-in VAD and CLI; README has a CPU RTFx benchmark table | `pip install "onnx-asr[cpu,hub]"` | **yes** | README promises **token-level** timestamps; word grouping is up to us (Parakeet tokens are sub-words). Parakeet v3 covers 25 European languages **including pt** |
| [k2-fsa/sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx) | ASR+TTS+VAD | 16,396 | Apache-2.0 | depends on model chosen (Whisper MIT, Parakeet CC-BY-4.0, Kokoro Apache, Piper per-voice) | yes | 2026-12-02 | no | Wheels cp37–cp315 for Win/macOS arm/Linux; resolves 3.12–3.14 W M L. Also C/C++/Node/Go/Rust/C# bindings | yes | free-local | One native runtime for STT, TTS (README lists Piper; Kokoro via `kokoro-int8-multi-lang-v1_0`), VAD, diarization, speech enhancement (gtcrn, DPDFNet) and source separation | `pip install sherpa-onnx` | no | The most install-proof "everything audio" engine. No torch. Weakness: docs are sprawling |
| [absadiki/pywhispercpp](https://github.com/absadiki/pywhispercpp) | ASR bindings | 349 | MIT | Whisper MIT | yes | 2026-11-29 | no | Wheels cp39–cp315 for Win/macOS arm/Linux; resolves 3.12–3.14 W M L | yes | free-local | Python bindings for whisper.cpp (covered). Token timestamps; `max_len=1` gives word-level segments | `pip install pywhispercpp` | **yes** | Use it if we want whisper.cpp from Python without shelling out. Metal on Mac |
| [senstella/parakeet-mlx](https://github.com/senstella/parakeet-mlx) | ASR (Apple) | 1,004 | Apache-2.0 | Parakeet weights CC-BY-4.0 (verified) | yes (credit NVIDIA) | 2026-11-28 | no | Python >=3.10; mlx 0.32.5 now has Win/Linux CPU wheels too, but **the speed benefit is Apple Silicon (Metal)**. Resolves 3.12–3.14 on Mac (macOS 14 target) | n/a (Apple GPU) | free-local | Parakeet TDT on MLX; CLI `--output-format txt/srt/vtt/json/all` with word-level timestamps option (README) | `uv tool install parakeet-mlx` | **yes** | Best Mac speed option; v3 model includes Portuguese. MLX is also the base for `mlx-whisper` (ml-explore/mlx-examples, 9,084★, MIT, `pip install mlx-whisper`) |
| [jianfch/stable-ts](https://github.com/jianfch/stable-ts) | ASR timestamps | 2,290 | MIT | Whisper MIT | yes | 2026-05-30 | **YES** | Sdist only, pulls openai-whisper + torch (<=20250625) | yes (slow) | free-local | Stabilized word timestamps, regrouping, forced **alignment of existing text**, ASS karaoke output; supports faster-whisper backend | `pip install stable-ts` | yes, but… | README: "Development … indefinitely paused". Still the best reference for word regrouping logic. Don't depend on it |
| [MahmoudAshraf97/ctc-forced-aligner](https://github.com/MahmoudAshraf97/ctc-forced-aligner) | forced alignment | 581 | BSD-2-Clause | **default model `MahmoudAshraf/mms-300m-1130-forced-aligner`: CC-BY-NC-4.0** (HF verified). pt alternative `jonatasgrosman/wav2vec2-large-xlsr-53-portuguese`: Apache-2.0 | code yes / default model NC | 2026-11-24 | no | Sdist only (C++ ext); torch. Python ≥3.9 | yes | free-local | Align a **known script** to audio for perfect word timings (teleprompter or voiceover case), 1,100+ languages | `pip install git+https://github.com/MahmoudAshraf97/ctc-forced-aligner.git` | **yes** | Ideal when the agent wrote the script (TTS voiceover) and needs karaoke timings. **Must pass `--alignment_model` with a permissive wav2vec2 model** (e.g. the Apache pt one); the default is non-commercial |
| [alphacep/vosk-api](https://github.com/alphacep/vosk-api) | ASR (tiny) | 15,301 | Apache-2.0 | per-model on alphacephei.com (**UNVERIFIED**) | yes | 2026-12-02 | no | `py3-none` wheels Win/Linux; **no macOS wheel**; last PyPI 0.3.45 (2022-12) | yes (Raspberry Pi) | free-local | Offline Kaldi ASR with word times; README: "small (50 Mb)" models, 20+ languages including Portuguese | `pip install vosk` | no | Low accuracy vs Whisper. Stale PyPI. Only for very weak machines |
| [moonshine-ai/moonshine](https://github.com/moonshine-ai/moonshine) | ASR (tiny) | 11,655 | MIT (code) | English and streaming models MIT; **legacy non-English models (es, ar, ja, ko, zh, uk, vi) "Moonshine Community License", non-commercial**. TTS data: third-party | mixed | 2026-11-10 | no | `moonshine-voice` wheels for Win/macOS 15 arm/Linux; resolves 3.12–3.14 | yes | free-local | Very low-latency edge STT | `pip install moonshine-voice` | no | English-first; no pt-BR model listed. Watch the split licence |
| [nyrahealth/CrisperWhisper](https://github.com/nyrahealth/CrisperWhisper) | ASR verbatim | 1,510 | MIT (LICENSE file; API says NOASSERTION) | **weights CC-BY-NC-4.0** (HF `nyralabs/CrisperWhisper`) | link only (weights) | 2026-11-11 | no | transformers + torch | slow | free-local | Verbatim transcription (fillers "uh/um", stutters, pauses) with precise word timestamps | git clone + requirements | yes (idea) | Perfect for a "remove filler words" feature, but NC weights block commercial users. Reference only |

### 2. Caption styling, burning, subtitle tooling, karaoke

| repo | category | stars | licence code (verified) | weights/assets licence if different | permissive? | last push | archived | runtime + Python range | CPU ok? | cost | what it does | install | hidden gem? | notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| [francozanardi/pycaps](https://github.com/francozanardi/pycaps) | animated captions | 237 | MIT | built-in templates MIT | yes | 2026-09-30 | no | Python >=3.10, **tested 3.10–3.12**; Playwright Chromium renders CSS; whisper or faster-whisper | yes | free-local | **CSS-styled, word-by-word animated captions** (TikTok/Reels templates, tag system, per-word effects); CLI plus library | `pip install "git+https://github.com/francozanardi/pycaps.git#egg=pycaps[base,faster-whisper]"` then `playwright install chromium` | **yes (top)** | Same idea as our HTML overlay engine. **PyPI name `pycaps` is an unrelated 2017 package; install from git.** Sibling `francozanardi/tscaps` (142★) is **AGPL-3.0**, browser editor |
| [unconv/captacity](https://github.com/unconv/captacity) | animated captions | 141 | MIT | — | yes | 2024-06-07 | no | Pure Python, MoviePy; local whisper optional | yes | free-local or OpenAI API | Shorts-style captions with highlight word, font and stroke options, in ~300 lines | `pip install captacity[local_whisper]` | yes (small reference) | Stale since 2024 and uses the old MoviePy API. Good minimal reference code, not a dependency |
| [tkarabela/pysubs2](https://github.com/tkarabela/pysubs2) | subtitle lib | 459 | MIT | — | yes | 2026-10-30 | no | Pure Python **>=3.12** (1.9.x), classifiers to 3.15 | yes | free-local | Read/write/convert ASS, SRT, VTT, MicroDVD, TTML; edit styles and timings; generate ASS with `\k` karaoke tags | `pip install pysubs2` | **yes** | Best tiny dependency for ASS generation (libass, already in ffmpeg, renders it). Needs Python 3.12+, which matches our target |
| [CoffeeStraw/PyonFX](https://github.com/CoffeeStraw/PyonFX) | ASS karaoke FX | 189 | LGPL-3.0 | — | link only | 2025-08-31 | no | Python >=3.10 (classifiers to 3.13); needs **pycairo**, so no wheels on mac/Linux (BLOCK without system cairo) | yes | free-local | Programmatic KFX: per-syllable and per-char ASS effects, text-to-shape, the classic anime-karaoke toolkit | `pip install pyonfx` (Windows easy; mac `brew install cairo` first) | yes | LGPL and install pain. Use as a pattern library for our own ASS generator |
| [arch1t3cht/Aegisub](https://github.com/arch1t3cht/Aegisub) | subtitle editor | 994 | BSD-3-style (LICENCE file; API NOASSERTION) | — | yes | 2026-11-01 | no | C++ desktop app | yes | free-local | Maintained Aegisub fork (video, audio, Lua automation, karaoke timing) | release installer | yes | For humans fine-tuning agent output. Headless automation is dead (`Myaamori/aegisub-cli`, 38★, last push 2020) |
| [smacke/ffsubsync](https://github.com/smacke/ffsubsync) | subtitle sync | 7,979 | MIT | — | yes | 2026-07-24 | no | Pure Python; classifiers to 3.14; needs sdist builds (`srt`, pure) | yes | free-local | Auto-align an out-of-sync SRT to the audio (VAD + FFT) | `pip install ffsubsync` | no | Useful when users bring an existing SRT |
| [baxtree/subaligner](https://github.com/baxtree/subaligner) | subtitle sync/translate | 509 | MIT | — | yes | 2026-11-02 | no | Declared **<3.13**, Python >=3.9 | yes | free-local | Align, transcribe and translate subtitles (DNN + Whisper + MT) | `pip install subaligner` | yes | Python cap rules it out on 3.13/3.14 |
| [nomadkaraoke/karaoke-gen](https://github.com/nomadkaraoke/karaoke-gen) | karaoke video | 193 | MIT | uses audio-separator models (mixed) | yes | 2026-11-30 | no | Python; torch | slow | free-local + optional APIs | End-to-end karaoke: separate instrumental, transcribe, sync lyrics, render word-highlight video | `pip install karaoke-gen` | **yes** | Successor of `python-lyrics-transcriber` (archived). Great reference for lyric→ASS karaoke timing |

### 3. Translation and dubbing

| repo | category | stars | licence code (verified) | weights/assets licence if different | permissive? | last push | archived | runtime + Python range | CPU ok? | cost | what it does | install | hidden gem? | notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| [argosopentech/argos-translate](https://github.com/argosopentech/argos-translate) | offline MT | 6,709 | MIT | language packages: per-package (**UNVERIFIED**; mostly OPUS/CC-BY) | yes | 2026-11-28 | no | Python >=3.5, ctranslate2 + sentencepiece; resolves 3.12–3.14 W M L | yes | free-local | Offline translation (en↔pt and many others) for subtitle translation | `pip install argostranslate` | no | Quality below LLMs. The agent itself (Claude/Codex) usually translates SRT better; keep it as an offline fallback |
| [Softcatala/open-dubbing](https://github.com/Softcatala/open-dubbing) | AI dubbing | 442 | Apache-2.0 | uses Whisper, NLLB (**CC-BY-NC**), MMS or Coqui (CPML) | code yes, models mixed | 2025-07-08 | no | Python >=3.10 (classifiers 3.11–3.13); torch | slow | free-local | Pipeline: transcribe → diarize → translate → TTS → time-fit → remux | `pip install open_dubbing` | **yes** | Clean, small reference architecture for dubbing. Default models are non-commercial |

### 4. Audio treatment (noise, enhancement, separation, loudness, beats, silence)

| repo | category | stars | licence code (verified) | weights/assets licence if different | permissive? | last push | archived | runtime + Python range | CPU ok? | cost | what it does | install | hidden gem? | notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| [Rikorose/DeepFilterNet](https://github.com/Rikorose/DeepFilterNet) | noise reduction | 5,152 | MIT OR Apache-2.0 (dual; API NOASSERTION) | models in repo `models/` dir; no separate model licence seen (repo is MIT/Apache) | yes | 2026-11-06 | no | **PyPI: wheels cp38–cp311 only, numpy<2, BLOCK on 3.12+.** Instead use the **Rust binary** `deep-filter` (v0.5.6 release: Win x64, macOS arm/x86, Linux) | yes (real-time) | free-local | State-of-the-art speech denoise at 48 kHz | download `deep-filter-0.5.6-<target>` from Releases; `deep-filter audio.wav --output-dir out/` (README) | yes (via binary) | Best quality/CPU ratio for voice. Skip the Python package and ship the binary. Last release 2023, but it still works |
| [timsainb/noisereduce](https://github.com/timsainb/noisereduce) | noise reduction | 1,886 | MIT | — | yes | 2025-08-19 | no | Pure Python (numpy/scipy); resolves 3.12–3.14 W M L | yes | free-local | Spectral-gating denoise (stationary or non-stationary); no model download | `pip install noisereduce` | **yes** | Zero-pain fallback; also handles hum and hiss. Lower quality than DeepFilterNet on speech |
| [Xiaobin-Rong/gtcrn](https://github.com/Xiaobin-Rong/gtcrn) | speech enhancement | 786 | MIT | checkpoints in repo (MIT) | yes | 2026-08-03 | no | PyTorch; ONNX export in repo | yes (48K params) | free-local | Ultra-light speech enhancement model; sherpa-onnx README lists gtcrn under speech enhancement | via `sherpa-onnx` or git | **yes** | Cheapest neural denoise; run through sherpa-onnx to avoid torch |
| [GregorR/rnnoise-models](https://github.com/GregorR/rnnoise-models) | ffmpeg `arnndn` models | 389 | **none** (no licence file) | — | link only | 2018-09-02 | no | `.rnnn` files for ffmpeg `arnndn` | yes | free-local | Pre-trained RNNoise models (README table: General = marathon-prescription / leavened-quisling; Recording = conjoined-burgers / beguiling-drafter / somnolent-hogwash); zero dependencies beyond ffmpeg | download `.rnnn`; `ffmpeg -af arnndn=m=model.rnnn` | **yes** | No licence, so the user downloads it at runtime; don't vendor. Mirror `richardpl/arnndn-models` (54★) is **archived** and also unlicensed. rnnoise itself (covered) is BSD |
| [resemble-ai/resemble-enhance](https://github.com/resemble-ai/resemble-enhance) | denoise + bandwidth extension | 2,518 | MIT | HF `ResembleAI/resemble-enhance`: mit | yes | 2024-12-03 | no | **Hard pins: torch==2.1.1, numpy==1.26.2, deepspeed==0.12.4, gradio 4.8**, so effectively ≤3.11 | slow | free-local | Denoise **and** restore muffled or low-bitrate voice to studio-like 44.1 kHz | `pip install resemble-enhance` (isolated env, py3.11) | yes | Great result, install nightmare. Only as optional in its own uv venv |
| [nomadkaraoke/python-audio-separator](https://github.com/nomadkaraoke/python-audio-separator) | stem separation | 1,527 | MIT | models from UVR community, MDX, Demucs, Roformer (licences **mixed / often unstated**) | code yes | 2026-12-01 | no | Python >=3.10 (classifiers to 3.15, excludes 3.14.1); numpy>=2; torch. **Windows 3.14: `diffq-fixed` has no wheel, so needs MSVC build** (uv falls back to 0.14.5) | yes (slow) | free-local | CLI/library wrapping UVR models: vocals/instrumental, de-reverb, de-noise, karaoke stems | `pip install "audio-separator[cpu]"` | **yes** | Best maintained way to get UVR-quality separation headless (UVR GUI = Anjok07/ultimatevocalremovergui, 27k★, MIT, GUI only) |
| [adefossez/demucs](https://github.com/adefossez/demucs) | stem separation | 3,628 | MIT | pretrained weights: **UNVERIFIED** | yes | 2026-10-26 | no | Python >=3.10; numpy<2 only on Intel Mac; resolves 3.12–3.14 W M L (PyPI 4.1.0, 2026-07) | yes (slow) | free-local | Maintained continuation of facebookresearch/demucs (archived, covered): htdemucs 4-stem separation | `pip install demucs` | **yes** | Use to strip music from speech before denoise, or to duck music stems |
| [spotify/pedalboard](https://github.com/spotify/pedalboard) | audio FX | 6,529 | **GPL-3.0** | — | link only | 2026-11-09 | no | Wheels cp310–cp315 Win/macOS arm/Linux | yes | free-local | JUCE-based FX chain (compressor, limiter, EQ, reverb, gate, VST3/AU hosting), fast file I/O and resampling | `pip install pedalboard` | no | Excellent, but GPL. As a separate CLI process it's fine to *call*; don't vendor into MIT code. ffmpeg filters cover most needs |
| [CPJKU/beat_this](https://github.com/CPJKU/beat_this) | beat/downbeat | 508 | MIT | checkpoints: **UNVERIFIED** | yes | 2026-05-28 | no | torch>=2, soxr; resolves 3.12–3.14 W M L | yes (minutes per song) | free-local | 2024 SOTA beat + downbeat tracker without DBN post-processing; CLI `beat_this file -o out.beats` (README) | `pip install beat-this` | **yes** | Modern replacement for madmom/BeatNet. **madmom (1,748★): code BSD, models CC-BY-NC-SA, PyPI sdist from 2018, dead on 3.12+.** BeatNet (540★, CC-BY-4.0) pins numba==0.54.1 + madmom, so avoid both |
| [librosa/librosa](https://github.com/librosa/librosa) | audio analysis | 9,320 | ISC | — | yes | 2026-12-02 | no | **librosa 1.0.1 requires Python >=3.12**; numba/llvmlite wheels to cp315 | yes | free-local | Onset detection, `beat_track`, tempo, RMS envelopes for cut-on-beat and ducking curves | `pip install librosa` | no | Good-enough beats for cut-on-beat. Note the 1.0 floor of 3.12: older venvs need `librosa<1` |
| [csteinmetz1/pyloudnorm](https://github.com/csteinmetz1/pyloudnorm) | loudness | 796 | MIT | — | yes | 2026-01-04 | no | Pure Python; resolves 3.12–3.14 | yes | free-local | ITU-R BS.1770-4 LUFS meter + gain normalize in numpy | `pip install pyloudnorm` | yes | Normally just use ffmpeg `loudnorm` two-pass (see ffmpeg-normalize, covered). pyloudnorm suits measuring SFX/TTS clips before mixing |
| [snakers4/silero-vad](https://github.com/snakers4/silero-vad) | VAD / silence | 10,819 | MIT | model MIT | yes | 2026-11-26 | no | Classifiers 3.8–3.15; onnx or torch; resolves 3.12–3.14 | yes | free-local | Speech segments for jump-cuts and "remove silence"; more robust than `silencedetect` on noisy audio | `pip install silero-vad` | no | Already in faster-whisper. Use its timestamps to drive ffmpeg `select`/`aselect` or `concat` cuts |
| [openvpi/audio-slicer](https://github.com/openvpi/audio-slicer) | silence slicing | 888 | MIT | — | yes | 2024-06-08 | no | Single-file numpy + librosa script | yes | free-local | RMS-based silence slicer with min-length, min-interval and max-silence-kept params | copy `slicer2.py` | **yes** | Tiny, vendorable logic for "keep 150 ms of breath" style jump-cuts |
| [WyattBlue/auto-editor](https://github.com/WyattBlue/auto-editor) | auto jump-cut | 6,269 | Unlicense | — | yes | 2026-11-30 | no | Ships **native binary wheels** (`py3-none`) Win x64/arm64, macOS 14 arm64, Linux; resolves 3.12–3.14 | yes | free-local | Silence/motion-based auto cutting; exports to Premiere, Resolve, FCP, Shotcut timelines | `pip install auto-editor` | no | Cited in the covered file as a reference. Note: it's now a compiled binary, no longer pure Python |

### 5. Sound effects and music

| repo | category | stars | licence code (verified) | weights/assets licence if different | permissive? | last push | archived | runtime + Python range | CPU ok? | cost | what it does | install | hidden gem? | notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| [Leonxlnx/earshot](https://github.com/Leonxlnx/earshot) | SFX for agents | 6,293 | MIT | README: models learned from 692 **public-domain** recordings; no audio in repo; output "yours to use" | yes | 2026-11-22 | no | Python >=3.10, CPU only (numpy, scipy, soundfile, soxr, numba ~350 MB); optional torch "listen" extra | yes | free-local | Agent asks "footstep on gravel" and gets rendered variations; 922 designs; MCP server + Claude Code plugin; `build` composes new sounds | `pip install "earshot @ git+https://github.com/Leonxlnx/earshot"` | no (big) but very new (created 2026-10-15) | Most on-target find: designed for coding agents. **PyPI `earshot` 1.2.2 looks like a different project; install from git** |
| [raysan5/rfxgen](https://github.com/raysan5/rfxgen) | procedural SFX | 530 | Zlib | output sounds free | yes | 2026-11-11 | no | **Native binary** (C/raylib); releases for Win x64, macOS, Linux, WASM | yes | free-local | sfxr-style generator with **command-line** preset → WAV and batch `.rfx` → WAV | download v5.0 zip; `rfxgen --help` | **yes** | Only sfxr-family tool with a real CLI. Ideal for agents: no Python, no Node |
| [ttencate/jfxr](https://github.com/ttencate/jfxr) | procedural SFX | 470 | README says BSD-3 (API `null`; no root LICENSE file) | "Any sound effects you make are entirely yours" | yes (BSD-3 per README + npm) | 2026-07-08 | no | JS lib + web app; Node usable | yes | free-local | Richer sfxr successor (more waveforms, filters); JSON presets → WAV | `npm i jfxr` (npm 0.13.0, BSD-3-Clause per npm metadata) | yes | Can run in our Chromium headless |
| [chr15m/jsfxr](https://github.com/chr15m/jsfxr) | procedural SFX | 485 | Unlicense | output free | yes | 2026-05-05 | no | JS (browser + Node) | yes | free-local | sfxr port: presets (pickup, laser, explosion, powerUp, hit, jump, click, blip) → WAV data URI | `npm i jsfxr` | **yes** | Simplest presets-to-WAV in Node. Older sibling `grumdrig/jsfxr` (282★) |
| [KilledByAPixel/ZzFX](https://github.com/KilledByAPixel/ZzFX) | procedural SFX | 819 | MIT | — | yes | 2026-11-03 | no | <1 KB JS; Web Audio (render offline in Chromium) | yes | free-local | One-line parametric SFX (`zzfx(...[,,925,.04,.3,.6,1,.3,,6.27])`), with a designer UI | `npm i zzfx` | **yes** | Good for UI blips and whooshes in HTML overlays. ZzFXM (music) is tiny (4★) |
| [soundza/soundkit](https://github.com/soundza/soundkit) | CC0 SFX pack | 21 | MIT (code) | **audio CC0** (LICENSE-AUDIO); "non-AI" | yes | 2026-11-26 | no | shadcn/Remotion registry; files are plain audio | yes | free (plus upsell to soundza.com) | 225 video SFX (whoosh, riser, hit, logo sting) + 25 music beds, **each with a hit-point timestamp** for frame-accurate sync | `npx shadcn add …` (see README) or download files | **yes (tiny)** | Hit-point metadata is exactly what an agent needs to land a whoosh on a cut. Very new and small; mirror the CC0 files |
| [sfxmint/sfxmint-mcp](https://github.com/sfxmint/sfxmint-mcp) | CC0 SFX search | 10 | CC0-1.0 | audio CC0 ("AI-generated or procedurally synthesized") | yes | 2026-11-26 | no | MCP server / Claude plugin → hosted API | n/a | **free tier API** (no key: 20 lookups/day, no downloads; free key: 100 calls + 3 downloads/day) | Describe a sound, get CC0 WAV/MP3 | `/plugin marketplace add sfxmint/sfxmint-mcp` | yes (tiny) | Rate limits make it weak as a default. Mention as optional |
| [MTG/freesound-python](https://github.com/MTG/freesound-python) | SFX search API | 160 | MIT | sounds are per-file **CC0 / CC-BY / CC-BY-NC** (Freesound FAQ, fetched) | yes (client) | 2026-10-22 | no | Pure Python, needs a Freesound API key | n/a | free API (key) | Search Freesound with `license:"Creative Commons 0"` filter; download previews/originals | `pip install git+https://github.com/MTG/freesound-python` | yes | Largest CC0 SFX pool. **Always filter to CC0** (or CC-BY with auto-credit); never NC |
| [js713-lab/sonic-match-mcp](https://github.com/js713-lab/sonic-match-mcp) | BGM matching + ducking | 153 | MIT | each track's own licence, printed per result | yes (code) | 2026-10-23 | no | MCP server (`sonicmatch-mcp`) | yes | free-local + royalty-free sources | Watches footage, shortlists licence-safe BGM, picks a 12–20 s hook window, emits an **ffmpeg ducking spec** | see README | **yes** | Directly relevant pattern (music pick + sidechain ducking). Young project; read before trusting |
| [ACE-Music/ACE-Step-1.5](https://github.com/ACE-Music/ACE-Step-1.5) | music generation | 15,412 | MIT | **weights MIT** (HF `ACE-Music/Ace-Step1.5`); v1 3.5B Apache-2.0 | yes | 2026-11-08 | no | PyTorch; GPU strongly preferred | weak | free-local | Text/lyrics → full songs or instrumentals; commercially usable weights | git clone (see README) | no | The only strong music model with permissive weights. Others: audiocraft/MusicGen weights **CC-BY-NC**; MMAudio (video-to-SFX) weights **CC-BY-NC**; Stable Audio Open uses the **Stability community licence** |

**Non-repo SFX/music sources** (licence pages fetched 2026-12-02 unless marked):

- **Kenney.nl:** "all game assets … public domain licensed (CC0)". The page does not name the audio packs explicitly.
- **Freesound:** per-sound CC0, CC-BY or CC-BY-NC (some legacy Sampling+).
- **Pixabay Content License:**
  - Free to use and no attribution required.
  - No "standalone" redistribution.
  - The summary page does not mention Content ID.
- **Sonniss GDC bundles:**
  - Royalty-free, commercial use and no attribution.
  - "Licensed for media production (games, film, TV, interactive projects)".
  - AI/ML training is prohibited.
- **Incompetech (Kevin MacLeod):** a free Creative Commons option that "requires that you credit the music".
- **FreePD:** "Public Domain music". No formal licence text on the page.
- **Mixkit:** separate per-type free licences, but the terms were not readable from the page (**UNVERIFIED**).
- **OpenGameArt:** mixed per-asset licences (**UNVERIFIED**, not fetched).
- **Superpowers asset packs** ([sparklinlabs/superpowers-asset-packs](https://github.com/sparklinlabs/superpowers-asset-packs), 1,323★, CC0-1.0, last push 2019) are CC0 game packs (rpg-battle-system, space-shooter…); whether they include audio is **UNVERIFIED**.

### 6. TTS / voiceover

| repo | category | stars | licence code (verified) | weights/assets licence if different | permissive? | last push | archived | runtime + Python range | CPU ok? | cost | what it does | install | hidden gem? | notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| [OHF-Voice/piper1-gpl](https://github.com/OHF-Voice/piper1-gpl) | TTS | 6,499 | **GPL-3.0** | voices **per-voice MODEL_CARD**. pt_BR `faber`/`cadu`: CC0 datasets; `edresson`: CC-BY-4.0; en_US `lessac`: Lessac/Voice Factory **"Research Licence Agreement"** (fetched) | link only (code) | 2026-12-01 | no | `piper-tts` abi3 wheels (cp39+) Win/macOS arm+x86/Linux; resolves 3.12–3.14 W M L | yes (real-time on a Pi) | free-local | Fast local neural TTS, many languages including pt_BR | `pip install piper-tts` | no | The original `rhasspy/piper` (MIT) is **archived**. The maintained one is GPL (it links espeak-ng). Calling it as a CLI is fine; check each voice card |
| [thewh1teagle/kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx) | TTS | 2,943 | MIT | **Kokoro-82M weights Apache-2.0** (HF verified); phonemes via espeak-ng (GPL, loaded as a separate library) | yes | 2026-09-01 | no | Python >=3.10, **declared <3.14**; onnxruntime; numpy>=2 | yes (faster than real time) | free-local | Kokoro-82M on onnxruntime without torch; voices include **Brazilian Portuguese (1F, 2M)** | `pip install kokoro-onnx` + download `kokoro-v1.0.onnx` and `voices-v1.0.bin` | **yes** | Best quality-per-MB local voice with permissive weights. Official `hexgrad/kokoro` (10,532★, Apache-2.0) is torch-based and **declares Python <3.13** |
| [resemble-ai/chatterbox](https://github.com/resemble-ai/chatterbox) | TTS + cloning | 28,356 | MIT | **weights MIT** (HF verified) | yes | 2026-11-04 | no | Python >=3.10. Py<3.13 pins numpy<2 + **torch==2.6.0**; py3.14 uses torch>=2.9; transformers==5.2.0 and gradio pinned | slow on CPU | free-local | Expressive multilingual TTS with zero-shot voice cloning and emotion control | `pip install chatterbox-tts` (own venv) | no | Best permissive cloning model. README: "Every audio file generated by Chatterbox includes" the **Perth watermark**. Heavy pins mean an isolated env |
| [kyutai-labs/pocket-tts](https://github.com/kyutai-labs/pocket-tts) | TTS | 10,479 | MIT | **weights CC-BY-4.0**, HF repo auto-gated (accept terms) | yes (credit) | 2026-12-01 | no | Python >=3.10, declared <3.15; torch>=2.5, numpy>=2; resolves 3.12–3.14 | **yes (designed for CPU)** | free-local | Small CPU-first TTS with voice cloning | `pip install pocket-tts` | no | Check language coverage (English-first; pt-BR **UNVERIFIED**) |
| [KittenML/KittenTTS](https://github.com/KittenML/KittenTTS) | TTS (tiny) | 17,156 | Apache-2.0 | weights Apache-2.0 (HF `kitten-tts-*-0.8`) | yes | 2026-12-02 | no | onnxruntime + espeakng-loader + phonemizer; resolves 3.12–3.14 | yes (4–48 MB small models) | free-local | Ultra-small TTS. README now describes Kitten-TTS-2 (pico 4 MB to 1.7B ternary), "20 languages" including Portuguese | `pip install kittentts` (or the wheel from the releases page) | no | PyPI 0.1.3 (2025-08) lags the repo; the multilingual v2 install path is per README. HF v0.8 weights Apache verified; Kitten-TTS-2 weight licence **UNVERIFIED** |
| [SWivid/F5-TTS](https://github.com/SWivid/F5-TTS) | TTS cloning | 15,711 | MIT | **weights CC-BY-NC-4.0** (HF verified) | link only (weights) | 2026-11-26 | no | Needs sdists (`transformers_stream_generator`); bitsandbytes off on Mac; torch | slow on CPU | free-local | High-quality zero-shot cloning | `pip install f5-tts` | no | NC weights. Classic "MIT code, non-commercial model" trap. MLX port `lucasnewman/f5-tts-mlx` (648★, MIT) inherits the NC weights |
| [idiap/coqui-ai-TTS](https://github.com/idiap/coqui-ai-TTS) | TTS toolkit | 2,358 | MPL-2.0 | **XTTS-v2 weights: Coqui Public Model License (non-commercial)**; other models vary | link only | 2026-12-01 | no | `coqui-tts` Python >=3.10, declared <3.15; needs sdists (gruut, docopt) | slow | free-local | Maintained fork of Coqui TTS (XTTS, VITS, YourTTS, Bark…) | `pip install coqui-tts` | yes | Only fork keeping Coqui alive. XTTS is NC; VITS-style models can be fine. Check each |
| [Neywa-Labs/mlx-audio](https://github.com/Neywa-Labs/mlx-audio) | TTS/STT (Apple) | 8,369 | MIT | per model (Kokoro Apache, etc.) | yes | 2026-11-30 | no | Python >=3.11, Apple Silicon (mlx) | n/a (Apple GPU) | free-local | TTS, STT and speech-to-speech on MLX: Kokoro, Whisper, Parakeet, many more | `pip install mlx-audio` | no | Mac fast path for Kokoro voiceover |
| [rany2/edge-tts](https://github.com/rany2/edge-tts) | TTS (online) | 12,702 | **LGPL-3.0** (MIT only for `srt.py`) | voices are Microsoft's service; **no official licence for this use** | link only | 2026-12-01 | no | Pure Python; classifiers to 3.14 | yes | free but **unofficial online API** | Microsoft Edge neural voices (pt-BR Francisca/Antonio…) with **word-boundary SRT** | `pip install edge-tts` | no | Superb quality and free, but undocumented endpoint and ToS grey zone. Never default; opt-in only |
| [espeak-ng/espeak-ng](https://github.com/espeak-ng/espeak-ng) | phonemizer dependency | 7,078 | **GPL-3.0** | — | link only | 2026-11-19 | no | C library; pip `espeakng-loader` ships a binary | yes | free-local | G2P/phonemes used by Piper, Kokoro-onnx and KittenTTS | via the dependents | no | Licence hygiene: it is dynamically loaded by MIT/Apache wrappers. Don't statically bundle it in our repo |

**Paid TTS APIs (for comparison, not verified beyond the SDK repo):**

- **ElevenLabs:** [elevenlabs/elevenlabs-python](https://github.com/elevenlabs/elevenlabs-python), 3,203★, MIT SDK, PyPI 2.81.0 (2026-12-02), Python 3.8–3.15. Paid per character, with character-level timestamps (`convert_with_timestamps`). Best quality for pt-BR, but needs an API key and has a cost.
- **Others:** OpenAI TTS, Azure Speech and Google Cloud TTS have the same profile. All produce output the user owns under their ToS.

**Considered, excluded (verified, not tabled):**

- **Transcription and alignment:**
  - Vaibhavs10/insanely-fast-whisper (13k, Apache, GPU/transformers only, last push 2025-10).
  - linto-ai/whisper-timestamped (2.9k, **AGPL**).
  - m1guelpf/auto-subtitle (2.3k, MIT, stale 2024).
  - zackees/transcribe-anything (1.5k, MIT, wrapper).
  - QwenLM/Qwen3-ASR (4k, Apache, weights Apache, GPU-heavy).
  - QwenAudio/SenseVoice (9.9k, MIT, CJK-focused).
  - NVIDIA-NeMo/Speech (18.8k, Apache, heavy; use onnx-asr or parakeet-mlx instead).
  - shashikg/WhisperS2T (stale 2024).
  - mustafaaljadery/lightning-whisper-mlx (no licence, stale 2024).
  - argmaxinc/argmax-oss-swift (Swift only).
  - pyannote/pyannote-audio (MIT, but gated models and >=3.11).
  - MahmoudAshraf97/whisper-diarization (BSD-2, heavy).
  - chidiwilliams/buzz (GUI).
- **Subtitles and dubbing:**
  - SubtitleEdit (GUI).
  - absadiki/subsai (**GPL**).
  - McCloudS/subgen (media-server focused).
  - Huanshere/VideoLingo (19k, Apache, full app).
  - jianchang512/pyvideotrans (**GPL**, full app).
- **Audio processing:**
  - aubio (GPL, 2019 sdist).
  - deezer/spleeter (TF, old).
  - sigsep/open-unmix-pytorch (stale 2024).
  - facebookresearch/denoiser (archived, **CC-BY-NC**).
  - modelscope/ClearerVoice-Studio (4.7k, Apache, stale 2025-08).
  - haoheliu/versatile_audio_super_resolution (audiosr pins py3.7).
  - werman/noise-suppression-for-voice (GPL plugin).
  - carykh/jumpcutter (stale).
  - jiaaro/pydub (last release 2021; `audioop` removed in Python 3.13 needs `audioop-lts`).
- **TTS:**
  - Zyphra/Zonos (Apache, stale 2025-03).
  - myshell-ai/MeloTTS (MIT, sdist-only, stale 2024).
  - neuphonic/neutts (custom NeuTTS licence).
  - index-tts (bilibili licence).
  - fishaudio/fish-speech (Fish Audio community licence).
  - supertone-oss-archive/supertonic (archived; weights OpenRAIL).
  - microsoft/VibeVoice (MIT; weights MIT; GPU).
  - QwenLM/Qwen3-TTS (Apache, weights Apache, GPU-leaning).
  - pndurette/gTTS (unofficial Google endpoint).
  - remsky/Kokoro-FastAPI (Docker server).
- **SFX:**
  - increpare/bfxr (no licence file) and bfxr2 (MIT web app, no CLI).
  - grimfang4/sfxr (no licence file).
  - facebookresearch/audiocraft, hkchengrex/MMAudio and Stability-AI/stable-audio-tools (NC or community weights).

## Top recommendations

1. **whisper-ctranslate2 (faster-whisper CLI) as the default transcription engine.**
   - `uv tool install --python 3.12 whisper-ctranslate2`, then run with `--word_timestamps True --vad_filter True --output_format json`.
   - MIT code, MIT weights, wheels on every OS and Python up to 3.14.
2. **pysubs2 to generate ASS** (word pop, karaoke `\k`, `\t` transforms); ffmpeg/libass burns it in. MIT, pure Python, ≥3.12. It is the smallest piece that gives us animated captions without a browser.
3. **pycaps as the reference, or optional backend, for CSS-styled animated captions.** It is architecturally identical to our HTML overlay engine (MIT). Install from git: the PyPI name is a different package, and only 3.10–3.12 is tested.
4. **onnx-asr + Parakeet v3 as the "fast CPU, no torch" alternative.** Parakeet is typically much faster than Whisper on CPU (see README RTFx table; not benchmarked here), supports pt, CC-BY-4.0 weights (credit NVIDIA). Word grouping from tokens is on us. On Apple Silicon use **parakeet-mlx**.
5. **ctc-forced-aligner when the script is known**, e.g. a TTS voiceover the agent wrote. It gives precise word timings for karaoke captions. **Only with a permissive `--alignment_model`** (e.g. `jonatasgrosman/wav2vec2-large-xlsr-53-portuguese`, Apache-2.0); the default MMS aligner is CC-BY-NC-4.0.
6. **DeepFilterNet's standalone `deep-filter` Rust binary** for voice denoise, not the Python package (that one is blocked on Python 3.12+). Fallbacks:
   - ffmpeg `arnndn`, with models downloaded at runtime (unlicensed, so don't vendor them).
   - `noisereduce` (pure Python).
7. **ffmpeg-native loudness and ducking.**
   - Loudness: two-pass `loudnorm` to -14 LUFS for social video (ffmpeg-normalize is already covered).
   - Ducking: `sidechaincompress`, with the voice as the sidechain.
   - Use `sonic-match-mcp`'s ducking specs as a pattern. No Python audio library is needed.
8. **beat_this for beat and downbeat** (MIT code; checkpoint licence UNVERIFIED, check before bundling), with `librosa.beat_track` as the light fallback. Avoid madmom and BeatNet: dead packaging and NC models.
9. **SFX: rfxgen CLI + jsfxr/ZzFX for procedural sounds, plus soundkit's CC0 pack** (with hit-point metadata) for whooshes and risers. Add **earshot** as the optional "describe a sound" agent tool. Freesound only with the `CC0` filter.
10. **TTS: kokoro-onnx as the default local voiceover.**
    - Apache weights, pt-BR voices, no torch. Its declared cap is <3.14, so install as `uv tool`/venv pinned to Python 3.12, same rule as transcription.
    - Piper (GPL CLI, CC0 pt_BR voices `faber`/`cadu`) for weak machines.
    - Chatterbox (MIT weights, watermark) for cloning.
    - ElevenLabs as the paid premium path.
    - **Never default to** F5-TTS, XTTS or CrisperWhisper (NC weights), or edge-tts (unofficial endpoint).

## Recommended default transcription stack for laypeople on Win/mac/Linux and why

**Default: faster-whisper via the `whisper-ctranslate2` CLI, installed as an isolated uv tool pinned to Python 3.12.**

```
# one-time (uv installs its own Python; no system Python needed)
uv tool install --python 3.12 whisper-ctranslate2
# per video (CPU int8; model "small" for speed, "large-v3-turbo" for quality; pt auto-detected)
whisper-ctranslate2 audio.wav --model large-v3-turbo --compute_type int8 \
  --word_timestamps True --vad_filter True --output_format json --output_dir out/
```

Why this default:

- **Python versions don't matter.** uv downloads a managed CPython 3.12 into the tool's own environment, so the user's system Python (3.13 or 3.14, or none) is irrelevant. That removes the largest class of install failures.
- **Wheels exist everywhere.** ctranslate2 4.9.1 ships cp39–cp315 wheels for Windows x64, macOS arm64/x86 and Linux. onnxruntime 1.32 (used for VAD) has macOS wheels for **arm64 on macOS 14+ only**. Tested: on Intel Mac with Python 3.12, uv resolves to onnxruntime 1.23.2 + ctranslate2 4.9.1 (ok); on Intel Mac with Python 3.14 it fails. So the 3.12 pin also protects Intel Macs.
- **Licences are clean.** Code and weights are both MIT. Word timestamps come from cross-attention DTW and are good enough for word-pop captions. The built-in Silero VAD prevents hallucinations in silences.
- **Portuguese works out of the box.** Whisper large-v3-turbo handles pt-BR well. On CPU, expect roughly 0.3–1x real time with `small`/`turbo` int8 on modern laptops (rough estimate, not benchmarked here).

Fallbacks:

- **Apple Silicon speed:** `uv tool install parakeet-mlx` (Parakeet v3 includes pt, CC-BY-4.0) or mlx-whisper.
- **No uv or Python allowed:** the whisper.cpp binary (covered; MIT) or FFmpeg 8's `whisper` audio filter. `libavfilter/af_whisper.c` exists upstream, but the ffmpeg build must be configured with `--enable-whisper`. Which distro or static builds include it is **UNVERIFIED**.
- **Windows without Python:** Purfview Faster-Whisper-XXL exe, linked only because it has no licence.
- **Known script:** ctc-forced-aligner.

## Dependency conflicts

- **torch:**
  - torch 2.15 requires Python ≥3.11 and has cp311–cp315 wheels for all three OS. The CPU wheel from the default index is very large; use `--index-url https://download.pytorch.org/whl/cpu` on Linux and Windows to avoid CUDA downloads.
  - Hard pins collide:
    - chatterbox-tts pins `torch==2.6.0` (Python <3.14) and `transformers==5.2.0`.
    - resemble-enhance pins `torch==2.1.1` + `deepspeed==0.12.4`.
    - demucs pins `torch<2.3` on Intel Mac.
    - audio-separator wants `torch>=2.13` on Mac arm.
  - **Rule: every torch-based tool gets its own `uv tool`/venv.** Never put them in one environment.
- **numpy 2:**
  - numpy 2.5 requires **Python ≥3.12** (2.x wheels are cp312–cp315).
  - Still on numpy<2:
    - deepfilternet (`numpy<2`).
    - resemble-enhance (`numpy==1.26.2`).
    - chatterbox on Python <3.13 (`numpy<2`).
    - f5-tts (`numpy<=1.26.4` only on py≤3.10).
    - madmom/BeatNet (old Cython ABI).
  - Already on numpy 2: kokoro-onnx (`numpy>=2.0.2`), parakeet-mlx (`>=2.2.5`), pocket-tts (`>=2`) and audio-separator (`>=2`).
- **Python 3.13/3.14 support (declared caps that pip enforces; uv ignores them):**

  | Python cap | Packages |
  |---|---|
  | `<3.13` | kokoro (hexgrad), subaligner |
  | `<3.14` | kokoro-onnx |
  | `<3.15` | coqui-tts, pocket-tts |
  | ≥3.12 only (floor) | librosa 1.0, pysubs2 1.9 |
  | needs 3.10–3.11 (wheels cp38–cp311, Rust) | deepfilternet |
  | tested 3.10–3.12 only | pycaps |
  | broken on modern Python | madmom (2018 sdist), aubio (2019 sdist), BeatNet (pins numba 0.54.1, no 3.12 wheels) |

  - **Python 3.13 removed `audioop`**, which breaks pydub. audio-separator adds `audioop-lts` for ≥3.13.
  - On Windows with Python 3.14, audio-separator's `diffq-fixed` has no wheel, so it needs MSVC; uv silently resolves to the ancient 0.14.5. Pinned `audio-separator==0.49.1` resolves fine on Windows 3.12 and 3.13.
- **ctranslate2:** 4.9.1 has wheels cp39–cp315 including free-threaded `cp314t`, so it is not a blocker. faster-whisper requires `ctranslate2>=4,<5`.
  - Old ctranslate2 (≤4.4) needed CUDA 11/cuDNN 8; current builds need CUDA 12 + cuDNN 9 for GPU. CPU needs nothing.
  - argostranslate also depends on ctranslate2, which is compatible.
- **onnxruntime:**
  - Latest 1.32 requires Python ≥3.11. **macOS wheels are arm64 + macOS 14+ only** (no Intel Mac wheels in the latest release).
  - On Intel Macs or macOS ≤13 the resolver falls back to an older onnxruntime or fails for 3.14.
  - It affects faster-whisper (VAD), onnx-asr, kokoro-onnx, piper-tts and KittenTTS.
  - Only one of `onnxruntime` / `onnxruntime-gpu` / `onnxruntime-directml` may be installed per env.
- **mlx:** mlx 0.32.5 now ships Windows and Linux (manylinux_2_35, CPU/CUDA extras) wheels, but Metal acceleration (the reason to use it) is Apple Silicon only, and Linux resolution failed under uv's default glibc target. Gate mlx tools behind `platform_machine == "arm64" and sys_platform == "darwin"`.
- **espeak-ng (GPL):** pulled in as a shared library by kokoro-onnx, KittenTTS and Piper via `espeakng-loader`/`phonemizer`. It is fine to depend on, but don't vendor espeak-ng binaries into an MIT repo.
- **Native system libraries:**
  - PyonFX needs cairo (no mac/Linux wheels).
  - pycaps needs Playwright Chromium (about 150 MB) via `playwright install chromium`.
  - stable-ts, ctc-forced-aligner, MeloTTS, madmom and aubio are sdist-only. ctc-forced-aligner needs a C++ compiler; Windows users would need MSVC Build Tools.
- **Model-weight licence traps** (code MIT/Apache, weights non-commercial):
  - F5-TTS (CC-BY-NC).
  - XTTS-v2 (CPML).
  - CrisperWhisper (CC-BY-NC).
  - MusicGen / audiocraft (CC-BY-NC).
  - MMAudio (CC-BY-NC).
  - madmom models (CC-BY-NC-SA).
  - Moonshine non-English legacy models (community NC).
  - Meta MMS / NLLB-based aligners and translators (NC), including ctc-forced-aligner's **default** model.
  - Piper `lessac` voice (Lessac "Research Licence Agreement").

  The Skill should keep a `models.json` allow-list with the weight licence next to each model ID.
