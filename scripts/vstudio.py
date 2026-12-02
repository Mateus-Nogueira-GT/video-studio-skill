#!/usr/bin/env python3
"""Entry point: python scripts/vstudio.py <command> [options]   (python scripts/vstudio.py -h for help)"""
import sys
from pathlib import Path

if sys.version_info < (3, 9):
    sys.exit("video-studio-skill needs Python 3.9 or newer. Install it from https://www.python.org/downloads/")
sys.path.insert(0, str(Path(__file__).resolve().parent))

from vstudio.cli import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main())
