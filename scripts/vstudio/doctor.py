"""Check the environment and explain, in plain language, how to fix what's missing."""
from __future__ import annotations

import platform
import shutil
import sys

from . import ffmpeg as ff
from .browser import find_browser
from .fonts import installed as fonts_installed
from .transcribe import available_engines, whisper_cpp_bin, whisper_cpp_model
from .util import CACHE, VSError

CORE_FILTERS = ["xfade", "acrossfade", "lut3d", "loudnorm", "sidechaincompress", "afftdn", "scale", "crop", "overlay",
                "eq", "noise", "vignette", "rgbashift", "gblur", "silencedetect", "tpad", "gradients", "blend"]
OPTIONAL_FILTERS = {"drawtext": "not needed (text is drawn by the browser engine)",
                    "subtitles": "only for burning .ass files the classic way", "zscale": "HDR → SDR conversion",
                    "libplacebo": "high-quality HDR tone mapping", "arnndn": "neural voice denoise with a model file",
                    "vidstabdetect": "two-pass stabilization"}

INSTALL = {
    "ffmpeg": {
        "macos": "brew install ffmpeg        (needs Homebrew: https://brew.sh)",
        "windows": "winget install --id Gyan.FFmpeg -e     (then close and reopen the terminal)",
        "linux": "sudo apt install ffmpeg   (Fedora: sudo dnf install ffmpeg-free · Arch: sudo pacman -S ffmpeg)",
    },
    "browser": {
        "macos": "Install Google Chrome (https://www.google.com/chrome) or: brew install --cask google-chrome",
        "windows": "Microsoft Edge is already installed on Windows 10/11; it is used automatically.",
        "linux": "sudo apt install chromium   (or install Google Chrome .deb from google.com/chrome)",
    },
    "stt": {
        "macos": "brew install uv && uv tool install --python 3.12 whisper-ctranslate2\n"
                 "           (alternatives: python3 -m pip install faster-whisper · Apple Silicon: python3 -m pip install mlx-whisper ·\n"
                 "            no Python packages: brew install whisper-cpp && python3 scripts/vstudio.py models get small)",
        "windows": "winget install --id astral-sh.uv -e   then (new terminal) uv tool install --python 3.12 whisper-ctranslate2\n"
                   "           (alternative: py -m pip install faster-whisper)",
        "linux": "python3 -m pip install --user uv && uv tool install --python 3.12 whisper-ctranslate2\n"
                 "           (alternative: python3 -m pip install --user faster-whisper)",
    },
}


def check() -> dict:
    osn = ff.platform_name()
    res = {"os": f"{osn} ({platform.machine()})", "python": sys.version.split()[0], "items": []}

    def item(name, ok, detail, fix=None, required=True):
        res["items"].append({"name": name, "ok": ok, "detail": detail, "fix": fix, "required": required})

    item("Python 3.9+", sys.version_info >= (3, 9), sys.version.split()[0],
         "Install Python 3.12 from https://www.python.org/downloads/")
    try:
        caps = ff.capabilities()
        item("ffmpeg", True, caps["version"].replace("ffmpeg version ", "")[:60])
        missing = [f for f in CORE_FILTERS if not ff.has_filter(f)]
        item("ffmpeg core filters", not missing, "all present" if not missing else "missing: " + ", ".join(missing),
             "Your ffmpeg is too old or minimal. Install a recent full build: " + INSTALL["ffmpeg"][osn])
        enc = ff.best_h264_encoder()
        item("H.264 encoder", enc != "mpeg4", enc, "Install an ffmpeg build with libx264: " + INSTALL["ffmpeg"][osn])
        opt = [f"{f} ({why})" for f, why in OPTIONAL_FILTERS.items() if not ff.has_filter(f)]
        item("ffmpeg optional filters", True, "missing (fine): " + "; ".join(opt) if opt else "all present", required=False)
    except VSError:
        item("ffmpeg", False, "not found", INSTALL["ffmpeg"][osn])
    b = find_browser()
    item("Browser for motion graphics & animated captions", bool(b), b or "not found", INSTALL["browser"][osn], required=False)
    if b:
        from .browser import webgl_available, webgl_renderer
        gl = webgl_available()
        item("WebGL (3D titles, shader backgrounds and transitions)", gl, webgl_renderer() or "not available",
             "Update the browser and graphics drivers. Without it, shader transitions fall back to simple ones and "
             "3D templates are unavailable.", required=False)
    eng = available_engines()
    detail = ", ".join(eng) if eng else "none"
    usable = [e for e in eng if e != "whisper.cpp" or any(whisper_cpp_model(s) for s in ("tiny", "base", "small", "medium", "large-v3-turbo"))]
    fix = INSTALL["stt"][osn]
    if "whisper.cpp" in eng and "whisper.cpp" not in usable:
        detail += " (whisper.cpp model not downloaded yet)"
        fix = "python3 scripts/vstudio.py models get small   (~466 MB, ask the user first)"
    item("Speech-to-text for automatic captions", bool(usable), detail, fix, required=False)
    f = fonts_installed()
    item("Free fonts (OFL)", bool(f), f"{len(f)} installed" if f else "none (system fonts will be used)",
         "python3 scripts/vstudio.py fonts install", required=False)
    total, used, free = shutil.disk_usage(CACHE.parent if CACHE.parent.exists() else "/")
    item("Free disk space", free > 2 * 1024 ** 3, f"{free / 1024 ** 3:.1f} GB free", "Free up at least 2 GB.")
    res["ready_core"] = all(i["ok"] for i in res["items"] if i["required"])
    res["ready_full"] = all(i["ok"] for i in res["items"])
    res["whisper_cpp"] = whisper_cpp_bin()
    return res


def report(res: dict) -> str:
    lines = [f"System: {res['os']}, Python {res['python']}", ""]
    for i in res["items"]:
        mark = "OK  " if i["ok"] else ("MISSING" if i["required"] else "optional")
        lines.append(f"[{mark:^8}] {i['name']}: {i['detail']}")
        if not i["ok"] and i["fix"]:
            lines.append(f"           how to fix: {i['fix']}")
    lines.append("")
    if res["ready_full"]:
        lines.append("Everything is ready.")
    elif res["ready_core"]:
        lines.append("Core editing is ready (cuts, transitions, color, effects, audio, export). "
                     "Optional items above unlock more features.")
    else:
        lines.append("Not ready yet: install the MISSING items above, then run this check again.")
    return "\n".join(lines)
