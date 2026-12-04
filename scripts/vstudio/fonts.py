"""Free fonts (SIL Open Font License) used by captions, titles and motion templates.

Typography is the biggest difference between "template-looking" and refined video, so every style names real
fonts. They are small (50–800 KB) OFL files downloaded once from the official google/fonts repository into
~/.video-studio-skill/fonts. Without them the templates fall back to system fonts.
"""
from __future__ import annotations

import shutil
import urllib.request

from .util import CACHE, VSError, step

RAW = "https://github.com/google/fonts/raw/main/ofl/"
# family -> list of (local file name, path inside google/fonts/ofl, css weight, css style)
FAMILIES: dict[str, list[tuple[str, str, str, str]]] = {
    "Inter": [("Inter-Variable.ttf", "inter/Inter%5Bopsz,wght%5D.ttf", "100 900", "normal"),
              ("Inter-Italic-Variable.ttf", "inter/Inter-Italic%5Bopsz,wght%5D.ttf", "100 900", "italic")],
    "Instrument Serif": [("Instrument_Serif-Regular.ttf", "instrumentserif/InstrumentSerif-Regular.ttf", "400", "normal"),
                         ("Instrument_Serif-Italic.ttf", "instrumentserif/InstrumentSerif-Italic.ttf", "400", "italic")],
    "Fraunces": [("Fraunces-Variable.ttf", "fraunces/Fraunces%5BSOFT,WONK,opsz,wght%5D.ttf", "100 900", "normal")],
    "Newsreader": [("Newsreader-Variable.ttf", "newsreader/Newsreader%5Bopsz,wght%5D.ttf", "200 800", "normal")],
    "EB Garamond": [("EB_Garamond-Variable.ttf", "ebgaramond/EBGaramond%5Bwght%5D.ttf", "400 800", "normal"),
                    ("EB_Garamond-Italic-Variable.ttf", "ebgaramond/EBGaramond-Italic%5Bwght%5D.ttf", "400 800", "italic")],
    "Manrope": [("Manrope-Variable.ttf", "manrope/Manrope%5Bwght%5D.ttf", "200 800", "normal")],
    "Archivo": [("Archivo-Variable.ttf", "archivo/Archivo%5Bwdth,wght%5D.ttf", "100 900", "normal")],
    "DM Sans": [("DM_Sans-Variable.ttf", "dmsans/DMSans%5Bopsz,wght%5D.ttf", "100 1000", "normal")],
    "Space Grotesk": [("Space_Grotesk-Variable.ttf", "spacegrotesk/SpaceGrotesk%5Bwght%5D.ttf", "300 700", "normal")],
    "JetBrains Mono": [("JetBrains_Mono-Variable.ttf", "jetbrainsmono/JetBrainsMono%5Bwght%5D.ttf", "100 800", "normal")],
    "Anton": [("Anton-Regular.ttf", "anton/Anton-Regular.ttf", "400", "normal")],
    "Montserrat": [("Montserrat-Variable.ttf", "montserrat/Montserrat%5Bwght%5D.ttf", "100 900", "normal")],
    "Playfair Display": [("Playfair_Display-Variable.ttf", "playfairdisplay/PlayfairDisplay%5Bwght%5D.ttf", "400 900", "normal")],
}
FOLDER = CACHE / "fonts"


def _download(name: str, path: str) -> None:
    dst = FOLDER / name
    tmp = dst.with_suffix(".part")
    try:
        with urllib.request.urlopen(RAW + path, timeout=60) as r, open(tmp, "wb") as fh:
            shutil.copyfileobj(r, fh)
        tmp.replace(dst)
    except OSError as e:
        tmp.unlink(missing_ok=True)
        raise VSError(f"Could not download the font {name}: {e}",
                      hint="Check the internet connection. Fonts are optional: system fonts will be used.")


def ensure(families) -> list[str]:
    """Download the given families if missing (quietly skips unknown names, e.g. system fonts)."""
    FOLDER.mkdir(parents=True, exist_ok=True)
    got = []
    for fam in families:
        for name, path, _w, _s in FAMILIES.get(fam, []):
            if not (FOLDER / name).exists():
                step(f"downloading font {fam} (free, SIL Open Font License)")
                _download(name, path)
            got.append(name)
    lic = FOLDER / "LICENSE-OFL.txt"
    if not lic.exists():
        lic.write_text("These fonts are licensed under the SIL Open Font License 1.1 (https://openfontlicense.org).\n"
                       "Source: https://github.com/google/fonts (ofl/ folder).\n", encoding="utf-8")
    return got


def install(force: bool = False) -> list[str]:
    if force:
        shutil.rmtree(FOLDER, ignore_errors=True)
    return ensure(FAMILIES)


def faces() -> list[dict]:
    """@font-face descriptors for every downloaded font."""
    out = []
    for fam, files in FAMILIES.items():
        for name, _p, weight, style in files:
            f = FOLDER / name
            if f.exists():
                out.append({"family": fam, "url": f.resolve().as_uri(), "weight": weight, "style": style})
    return out


def installed() -> list[str]:
    return sorted(p.name for p in FOLDER.glob("*.ttf")) if FOLDER.exists() else []
