"""Speech-to-text with word timestamps, using whatever engine is available locally.

Order of preference (all free and local; nothing is uploaded):
  1. faster-whisper   (pip install faster-whisper)            - best all-round on CPU/NVIDIA
     or its CLI whisper-ctranslate2 (uv tool install --python 3.12 whisper-ctranslate2) - isolated env, any system Python
  2. mlx-whisper      (pip install mlx-whisper, Apple Silicon) - fastest on M-series Macs
  3. whisper.cpp      (`whisper-cli` binary + ggml model)      - no Python deps
  4. openai-whisper   (pip install openai-whisper)             - needs PyTorch, slowest
Output format (words.json):
  {"language": "pt", "engine": "...", "words": [{"w": "Olá", "start": 0.12, "end": 0.40}, ...]}
"""
from __future__ import annotations

import importlib.util
import json
import re
import shutil
import subprocess
import urllib.request
from pathlib import Path

from . import ffmpeg as ff
from .util import CACHE, VSError, step, workdir

WHISPER_CPP_MODELS = "https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-{size}.bin"
MODEL_SIZES_MB = {"tiny": 75, "base": 142, "small": 466, "medium": 1500, "large-v3-turbo": 1600}


def tool_bin(name: str) -> str | None:
    """A CLI on PATH, or in uv's tool folder (~/.local/bin) even before the terminal is reopened."""
    found = shutil.which(name)
    if found:
        return found
    for d in (Path.home() / ".local" / "bin",):
        for cand in (d / name, d / f"{name}.exe"):
            if cand.exists():
                return str(cand)
    return None


def available_engines() -> list[str]:
    eng = []
    if importlib.util.find_spec("faster_whisper"):
        eng.append("faster-whisper")
    if importlib.util.find_spec("mlx_whisper"):
        eng.append("mlx-whisper")
    if tool_bin("whisper-ctranslate2"):
        eng.append("whisper-ctranslate2")
    if whisper_cpp_bin():
        eng.append("whisper.cpp")
    if importlib.util.find_spec("whisper"):
        eng.append("openai-whisper")
    return eng


def whisper_cpp_bin() -> str | None:
    for name in ("whisper-cli", "whisper-cpp", "whisper.cpp", "main"):
        p = shutil.which(name)
        if p and (name != "main" or "whisper" in p):
            return p
    return None


def whisper_cpp_model(size: str) -> Path | None:
    for folder in (CACHE / "models", Path.home() / ".cache" / "whisper.cpp", Path("/opt/homebrew/share/whisper-cpp")):
        p = folder / f"ggml-{size}.bin"
        if p.exists():
            return p
    return None


def download_whisper_cpp_model(size: str) -> Path:
    if size not in MODEL_SIZES_MB:
        raise VSError(f"Unknown model size '{size}'.", hint="Use one of: " + ", ".join(MODEL_SIZES_MB))
    out = CACHE / "models" / f"ggml-{size}.bin"
    out.parent.mkdir(parents=True, exist_ok=True)
    url = WHISPER_CPP_MODELS.format(size=size)
    step(f"downloading whisper.cpp model '{size}' (~{MODEL_SIZES_MB[size]} MB, MIT license) from {url}")
    tmp = out.with_suffix(".part")
    with urllib.request.urlopen(url) as r, open(tmp, "wb") as fh:
        shutil.copyfileobj(r, fh, length=1 << 20)
    tmp.rename(out)
    return out


def extract_audio(media: str | Path, out_wav: Path) -> Path:
    ff.run(["-i", str(media), "-vn", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", str(out_wav)])
    return out_wav


def transcribe(media: str | Path, language: str | None = None, model: str = "small", engine: str | None = None,
               out_json: str | Path | None = None, prompt: str | None = None) -> dict:
    engines = available_engines()
    if engine:
        if engine not in engines:
            raise VSError(f"Transcription engine '{engine}' is not installed.", hint=_install_hint())
        engines = [engine]
    if not engines:
        raise VSError("No speech-to-text engine is installed, so automatic captions are unavailable.", hint=_install_hint())
    tmp = workdir("stt-")
    wav = extract_audio(media, tmp / "audio.wav")
    eng = engines[0]
    step(f"transcribing with {eng} (model {model}{', language ' + language if language else ''}) — runs locally")
    if eng == "faster-whisper":
        words, lang = _faster_whisper(wav, language, model, prompt)
    elif eng == "mlx-whisper":
        words, lang = _mlx_whisper(wav, language, model, prompt)
    elif eng == "whisper-ctranslate2":
        words, lang = _whisper_ct2_cli(wav, language, model, tmp, prompt)
    elif eng == "whisper.cpp":
        words, lang = _whisper_cpp(wav, language, model, tmp, prompt)
    else:
        words, lang = _openai_whisper(wav, language, model, prompt)
    shutil.rmtree(tmp, ignore_errors=True)
    words = [w for w in words if w["w"].strip()]
    result = {"language": lang, "engine": eng, "model": model, "words": words}
    if out_json:
        Path(out_json).write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    step(f"  {len(words)} words transcribed")
    return result


def _install_hint() -> str:
    return ("Ask the user before installing. Recommended: install uv (https://docs.astral.sh/uv/) then "
            "`uv tool install --python 3.12 whisper-ctranslate2` (works with any system Python). "
            "Or `python -m pip install faster-whisper` (Python 3.9–3.13). "
            "Apple Silicon: `python -m pip install mlx-whisper`. No Python deps: install whisper.cpp "
            "(macOS `brew install whisper-cpp`) then `vstudio models get small`. See references/captions.md.")


def _faster_whisper(wav, language, model, prompt):
    from faster_whisper import WhisperModel  # type: ignore
    m = WhisperModel(model, device="auto", compute_type="auto")
    segments, info = m.transcribe(str(wav), language=language, word_timestamps=True, vad_filter=True,
                                  initial_prompt=prompt)
    words = []
    for seg in segments:
        for w in seg.words or []:
            words.append({"w": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3)})
    return words, info.language


def _mlx_whisper(wav, language, model, prompt):
    import mlx_whisper  # type: ignore
    repo = model if "/" in model else f"mlx-community/whisper-{model}-mlx"
    r = mlx_whisper.transcribe(str(wav), path_or_hf_repo=repo, language=language, word_timestamps=True,
                               initial_prompt=prompt)
    words = [{"w": w["word"].strip(), "start": round(w["start"], 3), "end": round(w["end"], 3)}
             for s in r.get("segments", []) for w in s.get("words", [])]
    return words, r.get("language", language)


def _openai_whisper(wav, language, model, prompt):
    import whisper  # type: ignore
    m = whisper.load_model(model)
    r = m.transcribe(str(wav), language=language, word_timestamps=True, initial_prompt=prompt)
    words = [{"w": w["word"].strip(), "start": round(w["start"], 3), "end": round(w["end"], 3)}
             for s in r.get("segments", []) for w in s.get("words", [])]
    return words, r.get("language", language)


def _whisper_ct2_cli(wav, language, model, tmp, prompt):
    """faster-whisper via its CLI, installed in its own environment: `uv tool install --python 3.12 whisper-ctranslate2`."""
    cmd = [tool_bin("whisper-ctranslate2"), str(wav), "--model", model, "--word_timestamps", "True",
           "--output_format", "json", "--output_dir", str(tmp), "--vad_filter", "True"]
    if language:
        cmd += ["--language", language]
    if prompt:
        cmd += ["--initial_prompt", prompt]
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if p.returncode != 0:
        raise VSError("whisper-ctranslate2 failed: " + p.stderr.decode(errors="replace")[-500:])
    data = json.loads((tmp / (Path(wav).stem + ".json")).read_text(encoding="utf-8"))
    words = [{"w": w["word"].strip(), "start": round(w["start"], 3), "end": round(w["end"], 3)}
             for s in data.get("segments", []) for w in s.get("words", [])]
    return words, data.get("language", language)


def _whisper_cpp(wav, language, model, tmp, prompt):
    bin_ = whisper_cpp_bin()
    mpath = whisper_cpp_model(model) or whisper_cpp_model("base") or whisper_cpp_model("tiny")
    if not mpath:
        raise VSError(f"whisper.cpp is installed but the model '{model}' is not downloaded.",
                      hint=f"Ask the user, then run `vstudio models get {model}` (~{MODEL_SIZES_MB.get(model, '?')} MB).")
    base = tmp / "wcpp"
    cmd = [bin_, "-m", str(mpath), "-f", str(wav), "-ml", "1", "-sow", "-oj", "-of", str(base), "-np"]
    cmd += ["-l", language or "auto"]
    if prompt:
        cmd += ["--prompt", prompt]
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if p.returncode != 0:
        raise VSError("whisper.cpp failed: " + p.stderr.decode(errors="replace")[-500:])
    data = json.loads(Path(str(base) + ".json").read_text(encoding="utf-8", errors="replace"))
    words = []
    for seg in data.get("transcription", []):
        text = seg.get("text", "").strip()
        if not text or re.fullmatch(r"\[.*\]|\(.*\)", text):
            continue
        a, b = seg["offsets"]["from"] / 1000, seg["offsets"]["to"] / 1000
        if words and not text[0].isalnum() and len(text) <= 2:   # stray punctuation token
            words[-1]["w"] += text
            continue
        words.append({"w": text, "start": round(a, 3), "end": round(b, 3)})
    lang = (data.get("result") or {}).get("language", language)
    return words, lang


# --------------------------------------------------------------------------- subtitles -> words

def words_from_subtitles(path: str | Path) -> dict:
    """Approximate word timings from an SRT/VTT file (time split by word length)."""
    text = Path(path).read_text(encoding="utf-8", errors="replace").replace("\r", "")
    cues = re.findall(r"(\d+:\d+:\d+[.,]\d+|\d+:\d+[.,]\d+)\s*-->\s*(\d+:\d+:\d+[.,]\d+|\d+:\d+[.,]\d+)[^\n]*\n(.*?)(?:\n\n|\Z)",
                      text, re.S)
    words = []
    for a, b, body in cues:
        t0, t1 = _ts(a), _ts(b)
        body = re.sub(r"<[^>]+>", "", body).replace("\n", " ").strip()
        toks = body.split()
        if not toks:
            continue
        weights = [len(t) + 2 for t in toks]
        total = sum(weights)
        t = t0
        for tok, wgt in zip(toks, weights):
            d = (t1 - t0) * wgt / total
            words.append({"w": tok, "start": round(t, 3), "end": round(t + d, 3)})
            t += d
    return {"language": None, "engine": "subtitle-file", "words": words}


def _ts(s: str) -> float:
    s = s.replace(",", ".")
    parts = s.split(":")
    if len(parts) == 3:
        return int(parts[0]) * 3600 + int(parts[1]) * 60 + float(parts[2])
    return int(parts[0]) * 60 + float(parts[1])
