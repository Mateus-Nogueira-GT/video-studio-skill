"""Animated captions: words.json -> styled, word-synced overlay video (rendered in the browser engine).

Also exports plain .srt / .ass so captions stay editable and can be uploaded to platforms.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from .browser import find_browser, render_html
from .transcribe import transcribe, words_from_subtitles
from .util import LIBRARY, VSError, get_item, load_json, step

FILLERS = {"pt": ["né", "tipo", "éé", "ãã", "hum", "ahn", "é...", "eh"], "en": ["um", "uh", "uhm", "erm", "hmm"],
           "es": ["eh", "este", "em"]}


def load_words(source, media: Path | None, language: str | None, model: str, base: Path) -> dict:
    if source in (None, "auto"):
        if media is None:
            raise VSError("Automatic captions need a video or audio file.")
        return transcribe(media, language=language, model=model)
    p = Path(source)
    if not p.is_absolute():
        p = base / p
    if not p.exists():
        raise VSError(f"Captions source not found: {p}")
    if p.suffix.lower() in (".srt", ".vtt"):
        return words_from_subtitles(p)
    data = load_json(p)
    return data if "words" in data else {"words": data}


def clean_words(words: list[dict], opts: dict, language: str | None) -> list[dict]:
    fixes = opts.get("replace") or {}
    out = []
    fillers = set(FILLERS.get((language or "pt")[:2], [])) if opts.get("remove_fillers") else set()
    for w in words:
        word = w["w"]
        for a, b in fixes.items():
            word = re.sub(rf"\b{re.escape(a)}\b", b, word, flags=re.I)
        if fillers and re.sub(r"[^\w]", "", word.lower()) in fillers:
            continue
        if opts.get("no_punctuation"):
            word = re.sub(r"[.,;:!?…]+$", "", word)
        out.append({**w, "w": word})
    return out


def group_words(words: list[dict], max_words: int, max_chars: int, gap: float = 0.6) -> list[dict]:
    groups, cur = [], []
    for w in words:
        text_len = sum(len(x["w"]) + 1 for x in cur) + len(w["w"])
        brk = cur and (len(cur) >= max_words or text_len > max_chars or w["start"] - cur[-1]["end"] > gap)
        if brk:
            groups.append(cur)
            cur = []
        cur.append(w)
        if re.search(r"[.!?…]$", w["w"]) and len(cur) >= 1:
            groups.append(cur)
            cur = []
    if cur:
        groups.append(cur)
    res = []
    for i, g in enumerate(groups):
        end = g[-1]["end"]
        nxt = groups[i + 1][0]["start"] if i + 1 < len(groups) else end + 0.6
        res.append({"start": g[0]["start"], "end": min(max(end + 0.25, end), nxt), "words": g})
    return res


def caption_params(style_id: str, overrides: dict | None, groups: list[dict]) -> dict:
    style = get_item("captions", style_id)
    params = dict(style.get("style", {}))
    params.update(overrides or {})
    params["groups"] = groups
    params["mode"] = style.get("mode", "pop")
    return params


def render_captions_overlay(cap: dict, base: Path, media: Path, total: float, canvas: dict, tmp: Path):
    style_id = cap.get("style", "bold-pop")
    style = get_item("captions", style_id)
    data = load_words(cap.get("source", "auto"), media, cap.get("language"), cap.get("model", "small"), base)
    words = clean_words(data["words"], cap, data.get("language") or cap.get("language"))
    words_path = tmp / "words.json"
    words_path.write_text(json.dumps({**data, "words": words}, ensure_ascii=False, indent=1), encoding="utf-8")
    if not words:
        step("no speech found: skipping captions")
        return None, words_path
    groups = group_words(words, int(cap.get("max_words", style.get("max_words", 3))),
                         int(cap.get("max_chars", style.get("max_chars", 22))))
    hide = [tuple(map(float, r)) for r in cap.get("hide", [])]
    if hide:   # captions step aside while bottom overlays (CTA, offer, lower third) are on screen
        groups = [g for g in groups if not any(g["start"] < b and g["end"] > a for a, b in hide)]
    if not find_browser():
        raise VSError("Animated captions need Chrome, Edge or Chromium installed.",
                      hint="Install a Chromium browser, or export plain subtitles with `vstudio captions srt`.")
    params = caption_params(style_id, cap.get("params"), groups)
    step(f"rendering captions ({len(words)} words, style {style_id})")
    out = render_html(LIBRARY / "motion" / "captions" / "index.html", tmp / "captions", width=canvas["width"],
                      height=canvas["height"], fps=canvas["fps"], duration=total, params=params, alpha=True,
                      style=canvas.get("style"))
    return out, words_path


# --------------------------------------------------------------------------- plain subtitle files

def _srt_ts(t: float) -> str:
    h, rem = divmod(max(t, 0), 3600)
    m, s = divmod(rem, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s - int(s)) * 1000)):03d}"


def words_to_srt(data: dict, out: Path, max_words: int = 7, max_chars: int = 42) -> Path:
    groups = group_words(data["words"], max_words, max_chars)
    lines = []
    for i, g in enumerate(groups, 1):
        lines += [str(i), f"{_srt_ts(g['start'])} --> {_srt_ts(g['end'])}", " ".join(w["w"] for w in g["words"]), ""]
    Path(out).write_text("\n".join(lines), encoding="utf-8")
    return Path(out)
