#!/usr/bin/env python3
"""Build dist/video-studio-skill.zip for Claude.ai / Claude Desktop upload (skill folder at the ZIP root).

    python3 scripts/package_release.py
"""
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAME = "video-studio-skill"
SKIP_DIRS = {".git", "dist", "__pycache__", "media", "out", ".github"}
SKIP_FILES = {".DS_Store"}


def main():
    out = ROOT / "dist" / f"{NAME}.zip"
    out.parent.mkdir(exist_ok=True)
    n = 0
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(ROOT.rglob("*")):
            rel = p.relative_to(ROOT)
            if any(part in SKIP_DIRS for part in rel.parts) or p.name in SKIP_FILES or p.is_dir():
                continue
            z.write(p, f"{NAME}/{rel.as_posix()}")
            n += 1
    print(f"{out} ({n} files, {out.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
