"""Understand a reference ("make it look like this") and turn it into decisions.

`analyze(path)` measures a reference video or image: pacing (average shot length), brightness, contrast,
saturation, warmth, letterbox, orientation, loudness. `suggest_styles()` maps that to the closest styles in
library/styles, with plain-language reasons. `match_grade(reference, footage)` builds a color grade that moves
the user's footage toward the reference's color (brightness, contrast, saturation, warmth).

It does not copy anything from the reference: it only measures it, like an editor watching it.
"""
from __future__ import annotations

import re
import statistics
import subprocess
from pathlib import Path

from . import ffmpeg as ff
from .util import VSError, library_items

IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".heic", ".tif", ".tiff"}


def _active_crop(path: str) -> str | None:
    """Crop filter that removes letterbox/pillarbox bars, so black bars don't skew the color reading."""
    found = re.findall(r"crop=(\d+:\d+:\d+:\d+)", ff.run_analysis(["-i", path, "-t", "20", "-an", "-vf", "cropdetect=24:2:0",
                                                                    "-f", "null", "-"]))
    return f"crop={found[-1]}," if found else None


def _color_stats(path: str, is_image: bool) -> dict:
    crop = "" if is_image else (_active_crop(path) or "")
    vf = "scale=320:-2,signalstats,metadata=print:file=-" if is_image else f"{crop}fps=2,scale=320:-2,signalstats,metadata=print:file=-"
    proc = subprocess.run([ff.ffmpeg_bin(), "-hide_banner", "-v", "error", "-i", path, "-vf", vf, "-f", "null", "-"],
                          stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    vals: dict[str, list[float]] = {}
    for line in proc.stdout.decode("utf-8", "replace").splitlines():
        m = re.match(r"lavfi\.signalstats\.(YAVG|YLOW|YHIGH|SATAVG|UAVG|VAVG)=([\d.]+)", line)
        if m:
            vals.setdefault(m.group(1), []).append(float(m.group(2)))
    if not vals:
        raise VSError(f"Could not read colors from {path}.")
    med = {k: statistics.median(v) for k, v in vals.items()}
    return {
        "brightness": round(med["YAVG"] / 255, 3),                    # 0 dark … 1 bright
        "contrast": round((med["YHIGH"] - med["YLOW"]) / 255, 3),     # spread between shadows and highlights
        "saturation": round(med["SATAVG"] / 181, 3),                  # 0 grey … ~1 very colorful
        "warmth": round(((med["VAVG"] - 128) - (med["UAVG"] - 128)) / 64, 3),  # >0 warm/orange, <0 cool/blue
        "shadows": round(med["YLOW"] / 255, 3),                       # lifted blacks = "matte/film" look
    }


def analyze(path: str | Path) -> dict:
    path = str(path)
    is_image = Path(path).suffix.lower() in IMAGE_EXT
    info = ff.probe(path)
    v = info["video"] or {}
    out: dict = {"file": path, "kind": "image" if is_image else "video"}
    if v:
        r = v["width"] / v["height"] if v.get("height") else 1
        out["orientation"] = "vertical" if r < 0.8 else "horizontal" if r > 1.2 else "square"
    out["color"] = _color_stats(path, is_image)
    if not is_image:
        dur = info["duration"] or 0
        out["duration"] = round(dur, 2)
        txt = ff.run_analysis(["-i", path, "-an", "-vf", "fps=10,scale=320:-2,select='gt(scene,0.32)',showinfo", "-f", "null", "-"])
        cuts = len(re.findall(r"pts_time:", txt))
        out["cuts"] = cuts
        out["avg_shot_seconds"] = round(dur / (cuts + 1), 2) if dur else None
        crop = re.findall(r"crop=(\d+):(\d+):\d+:\d+", ff.run_analysis(["-i", path, "-t", "20", "-an", "-vf", "cropdetect=24:2:0", "-f", "null", "-"]))
        if crop and v:
            cw, ch = map(int, crop[-1])
            out["letterbox"] = bool(v["width"] > v["height"] and ch < v["height"] * 0.9 and cw > v["width"] * 0.9)
        if info["audio"]:
            m = re.findall(r"I:\s+(-?[\d.]+) LUFS", ff.run_analysis(["-i", path, "-vn", "-af", "ebur128=framelog=quiet", "-f", "null", "-"]))
            out["loudness_lufs"] = float(m[-1]) if m else None
    out["reading"] = describe(out)
    out["suggested_styles"] = suggest_styles(out)
    return out


def describe(a: dict) -> list[str]:
    c = a["color"]
    words = []
    words.append("imagem clara" if c["brightness"] > 0.55 else "imagem escura" if c["brightness"] < 0.35 else "brilho médio")
    words.append("cores vivas" if c["saturation"] > 0.45 else "cores contidas/dessaturadas" if c["saturation"] < 0.25 else "cores naturais")
    words.append("tom quente" if c["warmth"] > 0.12 else "tom frio" if c["warmth"] < -0.12 else "tom neutro")
    words.append("alto contraste" if c["contrast"] > 0.75 else "contraste suave" if c["contrast"] < 0.5 else "contraste normal")
    if c["shadows"] > 0.1:
        words.append("pretos lavados (look de filme/matte)")
    s = a.get("avg_shot_seconds")
    if s:
        words.append("cortes muito rápidos" if s < 1.8 else "cortes rápidos" if s < 3 else "cortes calmos" if s < 6 else "planos longos")
    if a.get("letterbox"):
        words.append("barras de cinema")
    return words


def suggest_styles(a: dict) -> list[dict]:
    c = a["color"]
    shot = a.get("avg_shot_seconds") or 3.5
    vertical = a.get("orientation") == "vertical"
    score = {k: 0.0 for k in library_items("styles")}
    why: dict[str, list[str]] = {k: [] for k in score}

    def add(k, pts, reason):
        if k in score:
            score[k] += pts
            why[k].append(reason)
    if a.get("letterbox"):
        add("cinema", 3, "barras de cinema")
    if shot >= 4:
        add("cinema", 1.5, "planos longos")
        add("documental", 2, "planos longos")
    elif shot < 2.2:
        add("criador", 2, "cortes rápidos")
        add("comercial", 1.5, "cortes rápidos")
    if vertical:
        add("criador", 1.5, "formato vertical")
    if c["saturation"] < 0.25:
        add("documental", 1, "cores contidas")
        add("editorial", 1, "cores contidas")
        add("cinema", 0.5, "cores contidas")
    if c["saturation"] > 0.45:
        add("comercial", 1, "cores vivas")
        add("criador", 1, "cores vivas")
    if c["brightness"] > 0.58:
        add("editorial", 1.5, "imagem clara")
        add("comercial", 1.5, "imagem clara")
    if c["brightness"] < 0.38:
        add("cinema", 1, "imagem escura")
        add("documental", 1, "imagem escura")
    if c["shadows"] > 0.1:
        add("cinema", 1, "pretos lavados")
        add("documental", 0.5, "pretos lavados")
    if abs(c["warmth"]) > 0.15:
        add("cinema", 0.5, "cor marcada (quente/fria)")
    ranked = sorted(score, key=lambda k: -score[k])[:3]
    return [{"style": k, "score": round(score[k], 1), "because": why[k]} for k in ranked]


def match_grade(reference: str | Path, footage: str | Path, strength: float = 0.8) -> dict:
    """A look (grade dict for `"look": {"grade": ...}`) that moves footage toward the reference's color."""
    ref = _color_stats(str(reference), Path(reference).suffix.lower() in IMAGE_EXT)
    src = _color_stats(str(footage), Path(footage).suffix.lower() in IMAGE_EXT)

    def clamp(x, a, b):
        return round(max(a, min(b, x)), 3)
    import math
    grade = {
        "exposure": clamp(math.log2(max(ref["brightness"], 0.05) / max(src["brightness"], 0.05)) * 0.8, -0.6, 0.6),
        "contrast": clamp(ref["contrast"] / max(src["contrast"], 0.05), 0.85, 1.3),
        "saturation": clamp(ref["saturation"] / max(src["saturation"], 0.03), 0.55, 1.45),
        "temperature": clamp((ref["warmth"] - src["warmth"]) * 1.2, -0.6, 0.6),
        "fade": clamp(max(0.0, ref["shadows"] - src["shadows"]) * 0.8, 0.0, 0.12),
    }
    return {"grade": grade, "strength": strength, "reference": ref, "footage": src}
