"""One-step setup: build a plan of everything missing for this OS, show it, and install it after ONE consent.

    vstudio setup            # print the plan (what, why, size, license, command) — nothing is installed
    vstudio setup --yes      # run the plan (after the user said yes to it), then check everything
    vstudio setup --json     # the plan as JSON, for agents

Only free, open-source software. Never runs downloaded scripts (curl | bash). Commands that need an administrator
password (sudo on Linux, installing Homebrew on macOS) are handed to the user to run themselves.
"""
from __future__ import annotations

import json
import os
import platform
import shutil
import subprocess
import sys
import urllib.request
import zipfile
from dataclasses import asdict, dataclass, field
from pathlib import Path

from . import ffmpeg as ff
from .browser import find_browser
from .fonts import FAMILIES
from .transcribe import available_engines, tool_bin
from .util import CACHE, VSError, step

CFT = "https://googlechromelabs.github.io/chrome-for-testing/last-known-good-versions-with-downloads.json"


@dataclass
class Step:
    id: str
    title: str
    why: str
    size: str
    license: str
    present: bool
    commands: list = field(default_factory=list)   # list of argv lists, or ["python", <function name>]
    needs_admin: bool = False
    manual: str | None = None                     # what the user must run themselves (when we can't)
    oss: bool = True


def _os() -> str:
    return ff.platform_name()


def _have(cmd: str) -> bool:
    return bool(shutil.which(cmd))


def _ffmpeg_ok() -> bool:
    try:
        ff.ffmpeg_bin()
        return True
    except VSError:
        return False


def _linux_pm() -> tuple[str, list[str]] | None:
    for pm, cmd in (("apt-get", ["apt-get", "install", "-y"]), ("dnf", ["dnf", "install", "-y"]),
                    ("pacman", ["pacman", "-S", "--noconfirm"]), ("zypper", ["zypper", "install", "-y"])):
        if _have(pm):
            return pm, cmd
    return None


def _is_root() -> bool:
    return hasattr(os, "geteuid") and os.geteuid() == 0


def _uv() -> str | None:
    found = tool_bin("uv")
    if found:
        return found
    for cand in (Path(os.environ.get("LOCALAPPDATA", "/nonexistent")) / "Microsoft" / "WinGet" / "Links" / "uv.exe",
                 Path("/opt/homebrew/bin/uv"), Path("/usr/local/bin/uv")):
        if cand.exists():
            return str(cand)
    return None


def plan() -> list[Step]:
    osn = _os()
    steps: list[Step] = []
    brew = _have("brew")
    winget = _have("winget")
    pm = _linux_pm() if osn == "linux" else None
    sudo = [] if _is_root() else ["sudo"]

    # 1. ffmpeg — the video engine (required)
    s = Step("ffmpeg", "ffmpeg (video engine)", "cuts, effects, color, audio and export — required for everything",
             "~80 MB", "LGPL/GPL (open source)", _ffmpeg_ok())
    if osn == "macos":
        s.commands = [["brew", "install", "ffmpeg"]] if brew else []
        s.manual = None if brew else HOMEBREW_HINT
    elif osn == "windows":
        s.commands = [["winget", "install", "--id", "Gyan.FFmpeg", "-e", "--accept-package-agreements",
                       "--accept-source-agreements"]] if winget else []
        s.manual = None if winget else "Install ffmpeg from https://www.gyan.dev/ffmpeg/builds/ (release full) and add it to PATH."
    else:
        pkg = {"dnf": "ffmpeg-free"}.get(pm[0] if pm else "", "ffmpeg")
        s.commands = [[*sudo, *pm[1], pkg]] if pm else []
        s.needs_admin = not _is_root()
    steps.append(s)

    # 2. A Chromium-based browser — motion graphics, captions, 3D, shader transitions
    b = find_browser()
    s = Step("browser", "Chromium-based browser (headless)",
             "draws motion graphics, animated captions, charts, 3D and shader transitions",
             "~150 MB", "BSD (Chromium, open source)", bool(b))
    if not b:
        if osn == "linux" and pm:
            pkg = {"apt-get": "chromium", "dnf": "chromium", "pacman": "chromium", "zypper": "chromium"}[pm[0]]
            s.commands = [[*sudo, *pm[1], pkg]]
            s.needs_admin = not _is_root()
        else:
            s.commands = [["python", "install_headless_chromium"]]
            s.why += " (downloads Chrome for Testing's chrome-headless-shell, a Chromium build, into the skill's cache)"
    steps.append(s)

    # 3. Speech-to-text — automatic captions, word-accurate cuts
    eng = available_engines()
    s = Step("speech", "Speech-to-text (whisper-ctranslate2 via uv)",
             "automatic captions and cutting pauses at word level; the speech model (~460 MB) downloads on first use",
             "~250 MB + model", "MIT", bool(eng))
    uv = _uv()
    cmds = []
    if not uv:
        if osn == "macos":
            cmds.append(["brew", "install", "uv"] if brew else None)
        elif osn == "windows":
            cmds.append(["winget", "install", "--id", "astral-sh.uv", "-e", "--accept-package-agreements",
                         "--accept-source-agreements"] if winget else None)
        else:
            cmds.append([sys.executable, "-m", "pip", "install", "--user", "uv"])
    cmds.append(["uv", "tool", "install", "--python", "3.12", "whisper-ctranslate2"])
    if None in cmds:
        s.manual = HOMEBREW_HINT if osn == "macos" else "Install uv from https://docs.astral.sh/uv/ then run setup again."
        cmds = []   # uv must exist first; the user does the manual step, then runs setup again
    s.commands = cmds
    steps.append(s)

    # 4. Fonts used by the 5 styles
    from .fonts import FOLDER
    from .util import library_items
    used = {f for st in library_items("styles").values() for f in st.get("fonts", {}).values() if f in FAMILIES}
    have_all = all((FOLDER / f[0]).exists() for fam in used for f in FAMILIES[fam])
    s = Step("fonts", f"Free fonts for the styles ({len(FAMILIES)} families)",
             "the typography of the 5 styles (otherwise system fonts are used)", "~15 MB", "SIL Open Font License",
             have_all, [["python", "install_fonts"]])
    steps.append(s)
    return steps


HOMEBREW_HINT = ("Homebrew is missing. Ask the user to open the Terminal and paste the official command from https://brew.sh "
                 "(it asks for their Mac password), then run `vstudio setup` again.")


# ----------------------------------------------------------------------------- built-in installers

def install_fonts() -> None:
    from .fonts import install
    install()


def install_headless_chromium() -> None:
    """Download chrome-headless-shell (Chromium, BSD) for this platform into CACHE/browser."""
    plat = {("macos", "arm64"): "mac-arm64", ("macos", "x86_64"): "mac-x64", ("windows", "AMD64"): "win64",
            ("windows", "x86"): "win32", ("linux", "x86_64"): "linux64"}.get((_os(), platform.machine()))
    if not plat:
        raise VSError(f"No ready-made headless Chromium for {_os()} {platform.machine()}.",
                      hint="Install Google Chrome, Microsoft Edge or Chromium with your package manager.")
    with urllib.request.urlopen(CFT, timeout=60) as r:
        data = json.loads(r.read())
    stable = data["channels"]["Stable"]
    url = next(d["url"] for d in stable["downloads"]["chrome-headless-shell"] if d["platform"] == plat)
    dest = CACHE / "browser"
    dest.mkdir(parents=True, exist_ok=True)
    zpath = dest / "chrome-headless-shell.zip"
    step(f"downloading Chromium headless shell {stable['version']} ({plat})")
    with urllib.request.urlopen(url, timeout=600) as r, open(zpath, "wb") as f:
        shutil.copyfileobj(r, f)
    with zipfile.ZipFile(zpath) as z:
        z.extractall(dest)
    zpath.unlink()
    for exe in dest.rglob("chrome-headless-shell*"):
        if exe.is_file():
            exe.chmod(0o755)


# ----------------------------------------------------------------------------- output / run

def describe(steps: list[Step]) -> str:
    todo = [s for s in steps if not s.present]
    lines = [f"System: {_os()} ({platform.machine()})", ""]
    for s in steps:
        if s.present:
            lines.append(f"[ ok ] {s.title}")
    if not todo:
        lines += ["", "Everything is installed. Nothing to do."]
        return "\n".join(lines)
    lines += ["", "To install (all free and open source):"]
    for n, s in enumerate(todo, 1):
        lines.append(f"  {n}. {s.title} — {s.why}. Size {s.size}. License: {s.license}.")
        for c in s.commands:
            lines.append("       $ " + (" ".join(c) if c[0] != "python" else f"(built in: {c[1]})"))
        if s.needs_admin:
            lines.append("       (needs the administrator password: the user runs this line themselves)")
        if s.manual:
            lines.append("       manual step: " + s.manual)
    lines += ["", "Show this list to the user in plain words and ask ONCE. If they agree, run: vstudio setup --yes"]
    return "\n".join(lines)


def run(steps: list[Step]) -> dict:
    from . import setup as me
    summary = {"installed": [], "failed": [], "for_user": []}
    for s in steps:
        if s.present:
            continue
        if s.needs_admin or (s.manual and not s.commands):
            summary["for_user"].append({"step": s.id, "commands": [" ".join(c) for c in s.commands], "note": s.manual})
            continue
        ok = True
        for c in s.commands:
            if c[0] == "python":
                step(f"{s.title}: {c[1]}")
                try:
                    getattr(me, c[1])()
                except Exception as e:   # keep going: one failure must not stop the rest
                    ok = False
                    summary["failed"].append({"step": s.id, "error": str(e)[:300]})
                    break
                continue
            argv = list(c)
            if argv[0] == "uv":
                argv[0] = _uv() or "uv"
            step(f"{s.title}: {' '.join(argv)}")
            try:
                p = subprocess.run(argv)
                if p.returncode != 0:
                    raise OSError(f"exit code {p.returncode}")
            except OSError as e:
                ok = False
                summary["failed"].append({"step": s.id, "command": " ".join(argv), "error": str(e)})
                break
        if ok:
            summary["installed"].append(s.id)
        if s.manual and ok:
            summary["for_user"].append({"step": s.id, "commands": [], "note": s.manual})
    return summary


def main(yes: bool = False, as_json: bool = False) -> int:
    steps = plan()
    if not yes:
        print(json.dumps([asdict(s) for s in steps], indent=1) if as_json else describe(steps))
        return 0
    summary = run(steps)
    from .doctor import check, report
    res = check()
    if as_json:
        print(json.dumps({"summary": summary, "doctor": res}, indent=1))
    else:
        print("\nInstalled: " + (", ".join(summary["installed"]) or "nothing new"))
        for f in summary["failed"]:
            print(f"FAILED {f['step']}: {f.get('command', '')} {f['error']}")
        for u in summary["for_user"]:
            print(f"FOR THE USER ({u['step']}): " + " && ".join(u["commands"]) + (f"  {u['note']}" if u["note"] else ""))
        print("\n" + report(res))
        if res["ready_core"]:
            print("\nNext: python3 scripts/vstudio.py selftest   (renders a few seconds of test video)")
    return 0 if not summary["failed"] else 1
