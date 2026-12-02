"""Optional free fonts (SIL Open Font License) used by captions and motion templates.

Without them, templates fall back to system fonts (Arial/Helvetica/Segoe), which still works.
Files are downloaded from the official google/fonts repository into ~/.video-studio-skill/fonts.
"""
from __future__ import annotations

import shutil
import urllib.request

from .util import CACHE, VSError, step

RAW = "https://github.com/google/fonts/raw/main/ofl/"
FONTS = {
    # file name (family_with_underscores-Style.ttf): path inside google/fonts/ofl
    "Montserrat-Variable.ttf": "montserrat/Montserrat%5Bwght%5D.ttf",
    "Inter-Variable.ttf": "inter/Inter%5Bopsz,wght%5D.ttf",
    "Anton-Regular.ttf": "anton/Anton-Regular.ttf",
    "Bebas_Neue-Regular.ttf": "bebasneue/BebasNeue-Regular.ttf",
    "Playfair_Display-Variable.ttf": "playfairdisplay/PlayfairDisplay%5Bwght%5D.ttf",
    "Poppins-Bold.ttf": "poppins/Poppins-Bold.ttf",
    "Poppins-Black.ttf": "poppins/Poppins-Black.ttf",
    "Space_Grotesk-Variable.ttf": "spacegrotesk/SpaceGrotesk%5Bwght%5D.ttf",
    "JetBrains_Mono-Variable.ttf": "jetbrainsmono/JetBrainsMono%5Bwght%5D.ttf",
}


def install(force: bool = False) -> list[str]:
    folder = CACHE / "fonts"
    folder.mkdir(parents=True, exist_ok=True)
    done = []
    for name, path in FONTS.items():
        dst = folder / name
        if dst.exists() and not force:
            done.append(name)
            continue
        url = RAW + path
        step(f"downloading {name} (OFL-1.1)")
        try:
            with urllib.request.urlopen(url, timeout=60) as r, open(dst, "wb") as fh:
                shutil.copyfileobj(r, fh)
            done.append(name)
        except OSError as e:
            raise VSError(f"Could not download {name}: {e}", hint="Check the internet connection; fonts are optional.")
    (folder / "LICENSE-OFL.txt").write_text(
        "These fonts are licensed under the SIL Open Font License 1.1 (https://openfontlicense.org).\n"
        "Source: https://github.com/google/fonts (ofl/ folder).\n", encoding="utf-8")
    return done


def installed() -> list[str]:
    folder = CACHE / "fonts"
    return sorted(p.name for p in folder.glob("*.ttf")) if folder.exists() else []
