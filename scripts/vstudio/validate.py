"""Static checks for a project file, so mistakes are caught before a long render."""
from __future__ import annotations

from pathlib import Path

from .util import LIBRARY, VSError, library_items, load_json, parse_time

CLIP_KEYS = {"look", "src", "image", "color", "template", "in", "out", "duration", "speed", "volume", "mute", "fit", "focus_x",
             "focus_y", "effects", "transition", "params", "motion", "note"}
CAPTION_STYLE_KEYS = {"font", "weight", "size", "color", "active_color", "active_text", "stroke", "stroke_color", "shadow",
                      "box_color", "box_bg", "y", "y_landscape", "uppercase", "pop", "active_scale", "dim_future", "glow",
                      "letter_spacing", "italic", "max_width"}
TOP_KEYS = {"brand", "output", "canvas", "clips", "look", "effects", "overlays", "captions", "audio", "default_transition",
            "auto_transition_sfx", "note", "title", "$schema", "style"}


def validate_project(path: str | Path) -> tuple[list[str], dict]:
    path = Path(path)
    try:
        p = load_json(path)
    except ValueError as e:
        return [f"Not valid JSON: {e}"], {}
    base = path.parent
    problems: list[str] = []
    lib = {k: library_items(k) for k in ("effects", "transitions", "looks", "captions", "sfx", "presets")}
    motion = {d.name: load_json(d / "template.json") for d in (LIBRARY / "motion").iterdir() if (d / "template.json").exists()}

    def check_params(where, given, allowed, what):
        unknown = sorted(set(given or {}) - set(allowed))
        if unknown:
            problems.append(f"{where}: unknown parameter(s) {', '.join(unknown)} for {what}. "
                            f"Valid: {', '.join(sorted(allowed)) or '(none)'}")

    def check_effect(where, ef):
        eid = ef if isinstance(ef, str) else ef.get("id")
        if eid not in lib["effects"]:
            problems.append(f"{where}: unknown effect '{eid}'.")
        elif isinstance(ef, dict):
            check_params(where, ef.get("params"), lib["effects"][eid].get("params", {}), f"effect '{eid}'")

    def exists(f, where):
        q = Path(f).expanduser()
        q = q if q.is_absolute() else base / q
        if not q.exists():
            problems.append(f"{where}: file not found: {f}")

    for k in p:
        if k not in TOP_KEYS:
            problems.append(f"Unknown top-level key '{k}' (allowed: {', '.join(sorted(TOP_KEYS))}).")
    preset = (p.get("output") or {}).get("preset")
    if preset and preset not in lib["presets"]:
        problems.append(f"output.preset '{preset}' unknown. Options: {', '.join(lib['presets'])}")
    clips = p.get("clips") or []
    if not clips:
        problems.append("'clips' is empty: add at least one clip.")
    est = 0.0
    for i, c in enumerate(clips, 1):
        where = f"clips[{i}]"
        for k in c:
            if k not in CLIP_KEYS:
                problems.append(f"{where}: unknown key '{k}'.")
        kinds = [k for k in ("src", "image", "color", "template") if k in c]
        if len(kinds) != 1:
            problems.append(f"{where}: needs exactly one of src, image, color, template.")
        if "src" in c:
            exists(c["src"], where)
            try:
                a, b = parse_time(c.get("in", 0)), (parse_time(c["out"]) if c.get("out") is not None else None)
                if b is not None:
                    if b <= a:
                        problems.append(f"{where}: out must be greater than in.")
                    est += (b - a) / float(c.get("speed", 1) or 1)
            except VSError as e:
                problems.append(f"{where}: {e}")
        if "image" in c:
            exists(c["image"], where)
        if "template" in c:
            if c["template"] not in motion:
                problems.append(f"{where}: unknown template '{c['template']}'.")
            else:
                check_params(where, c.get("params"), motion[c["template"]].get("params", {}), f"template '{c['template']}'")
        if any(k in c for k in ("image", "color", "template")):
            est += parse_time(c.get("duration", 4))
        for ef in c.get("effects", []):
            check_effect(where, ef)
        tr = c.get("transition")
        tid = tr if isinstance(tr, str) else (tr or {}).get("id")
        if tid in ("soft", "chapter", "default") and not p.get("style"):
            problems.append(f"{where}: transition '{tid}' only works with a project `style`.")
        elif tid and tid not in lib["transitions"] and tid not in ("soft", "chapter", "default"):
            problems.append(f"{where}: unknown transition '{tid}'.")
    look = p.get("look")
    lid = look if isinstance(look, str) else (None if (look or {}).get("grade") else (look or {}).get("id"))
    if lid and lid not in lib["looks"] and not str(lid).endswith((".cube", ".3dl")):
        problems.append(f"look '{lid}' unknown.")
    for ef in p.get("effects", []):
        check_effect("effects", ef)
    for i, o in enumerate(p.get("overlays", []), 1):
        if "template" in o:
            if o["template"] not in motion:
                problems.append(f"overlays[{i}]: unknown template '{o['template']}'.")
            else:
                check_params(f"overlays[{i}]", o.get("params"), motion[o["template"]].get("params", {}),
                             f"template '{o['template']}'")
        for k in ("image", "video"):
            if k in o:
                exists(o[k], f"overlays[{i}]")
    st = p.get("style")
    if st:
        sid = st if isinstance(st, str) else (st.get("id") if isinstance(st, dict) else None)
        if sid not in library_items("styles"):
            problems.append(f"style '{sid}' unknown. Options: {', '.join(library_items('styles'))}")
    cap = p.get("captions")
    if cap is True:
        cap = None
    if cap:
        sid = cap if isinstance(cap, str) else cap.get("style", "bold-pop")
        if sid not in lib["captions"]:
            problems.append(f"captions: unknown style '{sid}'.")
        if isinstance(cap, dict):
            check_params("captions.params", cap.get("params"), CAPTION_STYLE_KEYS, "captions")
    if p.get("brand") == "auto":
        from .brand import find
        if not find(Path(path).parent):
            problems.append("brand: \"auto\" but no brand saved yet (run the onboarding: workflows/onboarding.md).")
    elif p.get("brand"):
        bp = Path(p["brand"]).expanduser()
        bp = bp if bp.is_absolute() else Path(path).parent / bp
        if not bp.exists():
            problems.append(f"brand: {p['brand']} not found (run the onboarding: workflows/onboarding.md).")
        else:
            try:
                from .brand import load
                load(bp)
            except VSError as e:
                problems.append(f"brand: {e}")
    audio = p.get("audio", {})
    m = audio.get("music")
    if m:
        exists(m if isinstance(m, str) else m.get("src"), "audio.music")
    vo = audio.get("voice")
    if vo:
        exists(vo if isinstance(vo, str) else vo.get("src"), "audio.voice")
    for s in audio.get("sfx", []):
        sid = s if isinstance(s, str) else s.get("id")
        if sid and sid not in lib["sfx"] and not (isinstance(s, dict) and s.get("src")):
            problems.append(f"audio.sfx: unknown sound '{sid}'.")
    plan = {"clips": len(clips), "estimated_seconds_before_transitions": round(est, 2),
            "preset": preset or "reels", "look": lid, "captions": bool(cap),
            "overlays": len(p.get("overlays", [])), "music": bool(m), "sfx": len(audio.get("sfx", []))}
    return problems, plan
