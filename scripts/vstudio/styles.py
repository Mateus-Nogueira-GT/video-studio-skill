"""Styles: complete art directions (fonts, colors, color grade, captions, transitions, sound, pacing).

A project with `"style": "documental"` gets every unspecified choice from library/styles/documental.json, so all
pieces (captions, titles, lower thirds, grade, transitions, sounds) match. Anything set explicitly in the project
wins. Brand colors: `"style": {"id": "comercial", "accent": "#F97316"}`.
"""
from __future__ import annotations

import copy
import re
from pathlib import Path

from .util import VSError, get_item

FONT_FILE_EXT = (".ttf", ".otf", ".woff", ".woff2")
TOKEN_KEYS = ("ink", "paper", "accent", "accent_ink", "muted", "line", "ease_out", "ease_in_out", "speed", "radius")


def resolve(spec) -> dict:
    """'documental' or {"id": "documental", "accent": "#hex", "ink": ..., "paper": ..., "fonts": {...}} -> style dict."""
    if isinstance(spec, str):
        spec = {"id": spec}
    if not isinstance(spec, dict) or "id" not in spec:
        raise VSError("`style` must be a style id or an object with an `id`.", hint="Run `vstudio styles list`.")
    style = copy.deepcopy(get_item("styles", spec["id"]))
    style.pop("_path", None)
    for k in TOKEN_KEYS:
        if k in spec:
            style["tokens"][k] = spec[k]
    if "fonts" in spec:
        for role, val in (spec["fonts"] or {}).items():
            if not val:
                continue
            if str(val).lower().endswith(FONT_FILE_EXT):      # the brand's own font file
                fp = Path(str(val)).expanduser()
                if not fp.exists():
                    raise VSError(f"Font file not found: {fp}", hint="Check the path in marca/MARCA.md or the project.")
                family = f"Brand {role.capitalize()}"
                style.setdefault("_faces", []).append({"family": family, "url": fp.resolve().as_uri(),
                                                       "weight": "100 900", "style": "normal"})
                style["fonts"][role] = family
            else:
                style["fonts"][role] = val
        if spec["fonts"].get("display") and "impact" not in spec["fonts"]:
            style["fonts"]["impact"] = style["fonts"]["display"]
    # brand colors also recolor templates and captions
    tp = style.setdefault("template_params", {})
    if "accent" in spec:
        tp["accent"] = spec["accent"]
        cap = style.get("captions", {}).get("params", {})
        for key in ("active_color", "box_color"):
            if key in cap:
                cap[key] = spec["accent"]
    if "ink" in spec:
        tp["text_color"] = spec["ink"]
    if "paper" in spec:
        tp["background"] = spec["paper"]
    # brand content (logo, name, @, site, call to action) fills the matching template params
    tp.update({k: v for k, v in (spec.get("template_params") or {}).items() if v is not None and (v != "" or "." in k)})
    if spec.get("_brand_path"):
        style["_brand"] = spec["_brand_path"]
    return style


def apply_style(project: dict, W: int, H: int) -> tuple[dict, dict]:
    """Return (project with style defaults filled in, resolved style)."""
    from .fonts import ensure
    style = resolve(project["style"])
    p = copy.deepcopy(project)
    p.pop("brand", None)
    if "look" not in p and style.get("look"):
        p["look"] = style["look"]
    if "effects" not in p:
        p["effects"] = list(style.get("effects", [])) + (list(style.get("effects_landscape", [])) if W > H * 1.2 else [])
    tr = style.get("transitions", {})
    if "default_transition" not in p and tr.get("default", "cut") != "cut":
        p["default_transition"] = {"id": tr["default"], "duration": tr.get("duration", 0.6)}
    cap = p.get("captions")
    if cap:
        if cap is True:
            cap = {}
        elif isinstance(cap, str):
            cap = {"style": cap}
        else:
            cap = dict(cap)
        sc = style.get("captions", {})
        explicit_style = "style" in cap
        cap.setdefault("style", sc.get("style", "clean"))
        if not explicit_style or cap["style"] == sc.get("style"):
            cap["params"] = {**sc.get("params", {}), **cap.get("params", {})}
            if "max_words" in sc:
                cap.setdefault("max_words", sc["max_words"])
        p["captions"] = cap
    a = style.get("audio", {})
    audio = p.setdefault("audio", {})
    music = audio.get("music")
    if music:
        music = {"src": music} if isinstance(music, str) else music
        music.setdefault("volume", a.get("music_volume", 0.18))
        audio["music"] = music
    sv = a.get("sfx_volume")
    if sv is not None:
        audio["sfx"] = [({"id": s} if isinstance(s, str) else s) for s in audio.get("sfx", [])]
        for s in audio["sfx"]:
            s.setdefault("volume", sv)
    for k in ("auto_transition_sfx", "enhance_voice", "loudness"):
        if k in a and k not in audio:
            audio[k] = a[k]
    # fonts used by the style (and a custom caption font) are downloaded once
    fams = {f for f in style.get("fonts", {}).values() if f}
    cfont = (p.get("captions") or {}).get("params", {}).get("font", "") if isinstance(p.get("captions"), dict) else ""
    fams |= set(re.findall(r'"([^"]+)"', cfont or ""))
    try:
        ensure(sorted(fams))
    except VSError as e:   # offline: render with system fonts instead of failing
        from .util import step
        step(f"  (fonts unavailable, using system fonts: {e})")
    return p, style
