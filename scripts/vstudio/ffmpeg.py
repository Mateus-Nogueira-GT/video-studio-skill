"""Thin, dependency-free wrapper around the ffmpeg / ffprobe binaries."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

from .util import VSError, log


@lru_cache(maxsize=None)
def find_binary(name: str) -> str:
    """Locate ffmpeg/ffprobe. VSTUDIO_FFMPEG / VSTUDIO_FFPROBE override PATH."""
    env = os.environ.get(f"VSTUDIO_{name.upper()}")
    if env and Path(env).exists():
        return env
    found = shutil.which(name)
    if found:
        return found
    # Common install locations that are often missing from PATH.
    candidates = [
        f"/opt/homebrew/bin/{name}",
        f"/usr/local/bin/{name}",
        f"/usr/bin/{name}",
        str(Path.home() / "ffmpeg" / "bin" / f"{name}.exe"),
        f"C:\\ffmpeg\\bin\\{name}.exe",
        str(Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "WinGet" / "Links" / f"{name}.exe"),
    ]
    for c in candidates:
        if c and Path(c).exists():
            return c
    raise VSError(
        f"{name} was not found.",
        hint="Run `python scripts/vstudio.py doctor` for install instructions for your system.",
    )


def ffmpeg_bin() -> str:
    return find_binary("ffmpeg")


def ffprobe_bin() -> str:
    return find_binary("ffprobe")


def run(args: list[str], *, quiet: bool = True, input_bytes: bytes | None = None,
        capture: bool = False, cwd: str | Path | None = None) -> subprocess.CompletedProcess:
    """Run ffmpeg with sane defaults. Raises VSError with the tail of stderr on failure."""
    cmd = [ffmpeg_bin(), "-hide_banner", "-y"]
    if quiet:
        cmd += ["-loglevel", "error", "-nostats"]
    cmd += [str(a) for a in args]
    if os.environ.get("VSTUDIO_DEBUG"):
        log("$ " + " ".join(_q(c) for c in cmd))
    proc = subprocess.run(cmd, input=input_bytes, stdout=subprocess.PIPE if capture else subprocess.DEVNULL,
                          stderr=subprocess.PIPE, cwd=cwd)
    if proc.returncode != 0:
        err = proc.stderr.decode("utf-8", "replace").strip().splitlines()
        tail = "\n".join(err[-12:])
        raise VSError("ffmpeg failed:\n" + tail,
                      hint="Set VSTUDIO_DEBUG=1 to print the full ffmpeg command.")
    return proc


def run_analysis(args: list[str]) -> str:
    """Run ffmpeg for analysis filters (silencedetect, scdet...) and return stderr text."""
    cmd = [ffmpeg_bin(), "-hide_banner", "-nostats"] + [str(a) for a in args]
    proc = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    return proc.stderr.decode("utf-8", "replace")


def _q(s: str) -> str:
    return f'"{s}"' if (" " in s or ";" in s or "[" in s) else s


def probe(path: str | Path) -> dict:
    """Return a simplified media description."""
    path = str(path)
    if not Path(path).exists():
        raise VSError(f"File not found: {path}")
    proc = subprocess.run(
        [ffprobe_bin(), "-v", "error", "-print_format", "json", "-show_format", "-show_streams", path],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if proc.returncode != 0:
        raise VSError(f"Could not read media file: {path}",
                      hint=proc.stderr.decode("utf-8", "replace")[-400:])
    data = json.loads(proc.stdout or b"{}")
    fmt = data.get("format", {})
    info: dict = {"path": path, "duration": float(fmt.get("duration") or 0), "size_bytes": int(fmt.get("size") or 0),
                  "video": None, "audio": None}
    for s in data.get("streams", []):
        if s.get("codec_type") == "video" and info["video"] is None and s.get("disposition", {}).get("attached_pic") != 1:
            w, h = int(s.get("width") or 0), int(s.get("height") or 0)
            rot = 0
            for sd in s.get("side_data_list", []) or []:
                if "rotation" in sd:
                    rot = int(sd["rotation"])
            if "rotate" in (s.get("tags") or {}):
                rot = int(s["tags"]["rotate"])
            if abs(rot) in (90, 270):
                w, h = h, w
            info["video"] = {
                "codec": s.get("codec_name"), "width": w, "height": h, "fps": _fps(s.get("avg_frame_rate") or s.get("r_frame_rate")),
                "pix_fmt": s.get("pix_fmt"), "rotation": rot,
                "duration": float(s.get("duration") or info["duration"] or 0),
                "has_alpha": (s.get("pix_fmt") or "").startswith(("rgba", "argb", "yuva", "bgra", "gbrap")),
            }
        elif s.get("codec_type") == "audio" and info["audio"] is None:
            info["audio"] = {"codec": s.get("codec_name"), "sample_rate": int(s.get("sample_rate") or 0),
                             "channels": int(s.get("channels") or 0)}
    if info["video"] and not info["duration"]:
        info["duration"] = info["video"]["duration"]
    return info


def _fps(rate: str | None) -> float:
    if not rate or rate in ("0/0",):
        return 0.0
    if "/" in rate:
        n, d = rate.split("/")
        return round(float(n) / float(d), 3) if float(d) else 0.0
    return float(rate)


@lru_cache(maxsize=None)
def capabilities() -> dict:
    """Which filters/encoders this ffmpeg build has. Builds differ a lot between OSes."""
    def listing(flag: str) -> str:
        p = subprocess.run([ffmpeg_bin(), "-hide_banner", flag], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        return p.stdout.decode("utf-8", "replace")
    filters = set()
    for line in listing("-filters").splitlines():
        parts = line.split()
        if len(parts) >= 3 and len(parts[0]) <= 3:
            filters.add(parts[1])
    encoders = set()
    for line in listing("-encoders").splitlines():
        parts = line.split()
        if len(parts) >= 2 and len(parts[0]) == 6:
            encoders.add(parts[1])
    ver = listing("-version").splitlines()[0] if listing("-version") else "unknown"
    return {"version": ver, "filters": filters, "encoders": encoders}


def has_filter(name: str) -> bool:
    return name in capabilities()["filters"]


def has_encoder(name: str) -> bool:
    return name in capabilities()["encoders"]


def best_h264_encoder() -> str:
    for enc in ("libx264", "h264_videotoolbox", "h264_nvenc", "h264_qsv", "h264_amf", "h264_mf"):
        if has_encoder(enc):
            return enc
    return "mpeg4"


def h264_args(crf: int = 20, preset: str = "medium", bitrate: str | None = None) -> list[str]:
    enc = best_h264_encoder()
    if enc == "libx264":
        args = ["-c:v", "libx264", "-preset", preset, "-crf", str(crf)]
        if bitrate:
            args += ["-maxrate", bitrate, "-bufsize", _double(bitrate)]
        return args + ["-pix_fmt", "yuv420p"]
    if enc == "mpeg4":
        return ["-c:v", "mpeg4", "-q:v", "3", "-pix_fmt", "yuv420p"]
    return ["-c:v", enc, "-b:v", bitrate or "8M", "-pix_fmt", "yuv420p"]


def _double(bitrate: str) -> str:
    num = "".join(c for c in bitrate if c.isdigit() or c == ".")
    unit = bitrate[len(num):]
    return f"{float(num) * 2:g}{unit}"


def escape_filter_path(path: str | Path) -> str:
    """Escape a path for use inside a filtergraph option (Windows drive colons, quotes)."""
    p = str(Path(path).resolve()).replace("\\", "/")
    return p.replace(":", "\\:").replace("'", "\\'")


def platform_name() -> str:
    if sys.platform.startswith("win"):
        return "windows"
    if sys.platform == "darwin":
        return "macos"
    return "linux"
