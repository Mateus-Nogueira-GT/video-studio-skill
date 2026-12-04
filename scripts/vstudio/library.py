"""Turn library definitions (effects, transitions, looks, sfx) into ffmpeg filters and files."""
from __future__ import annotations

import ast
import hashlib
import itertools
import json
import math
import operator
from pathlib import Path

from . import ffmpeg as ff
from .util import CACHE, VSError, fill_template, get_item, hex_to_rgb, merged_params

_uid = itertools.count(1)

# --------------------------------------------------------------------------- tiny safe arithmetic

_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv,
        ast.FloorDiv: operator.floordiv, ast.Mod: operator.mod, ast.Pow: operator.pow, ast.USub: operator.neg}
_FUNCS = {"min": min, "max": max, "int": int, "round": round, "abs": abs, "sqrt": math.sqrt}


def safe_eval(expr: str, names: dict) -> float:
    def ev(node):
        if isinstance(node, ast.Expression):
            return ev(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.Name):
            if node.id in names:
                return names[node.id]
            raise VSError(f"Unknown name '{node.id}' in computed expression '{expr}'.")
        if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
            return _OPS[type(node.op)](ev(node.left), ev(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in _OPS:
            return _OPS[type(node.op)](ev(node.operand))
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in _FUNCS:
            return _FUNCS[node.func.id](*[ev(a) for a in node.args])
        raise VSError(f"Unsupported computed expression: {expr}")
    return ev(ast.parse(expr, mode="eval"))


def _num(v):
    if isinstance(v, float):
        return f"{v:.6g}"
    return v


# --------------------------------------------------------------------------- effects

def effect_graph(effect_id: str, params: dict | None, *, W: int, H: int, fps: float, start: float | None,
                 end: float | None, clip_dur: float, in_label: str, out_label: str) -> str:
    """Build a filtergraph fragment that reads [in_label] and writes [out_label]."""
    d = get_item("effects", effect_id)
    for f in d.get("requires_filters", []):
        if not ff.has_filter(f):
            raise VSError(f"Effect '{effect_id}' needs the ffmpeg filter '{f}', which your ffmpeg build lacks.",
                          hint="Run `vstudio doctor` to see how to install a full ffmpeg build.")
    p = merged_params(d, params)
    s = 0.0 if start is None else float(start)
    e = clip_dur if end is None else float(end)
    u = next(_uid)
    names = {**{k: v for k, v in p.items() if isinstance(v, (int, float))}, "W": W, "H": H, "FPS": fps,
             "start": s, "end": e, "dur": clip_dur}
    for k, expr in (d.get("computed") or {}).items():
        p[k] = safe_eval(expr, names)
        names[k] = p[k]
    for k, v in list(p.items()):
        if isinstance(v, str) and v.startswith("#") and len(v) in (4, 7):
            r, g, b = hex_to_rgb(v)
            p[f"{k}_r"], p[f"{k}_g"], p[f"{k}_b"] = r, g, b
    values = {**{k: _num(v) for k, v in p.items()}, "W": W, "H": H, "FPS": _num(fps), "start": _num(s), "end": _num(e),
              "dur": _num(clip_dur), "u": u}
    gated = (start is not None or end is not None or d.get("gate_extra")) and not d.get("self_timed")
    inner_in, inner_out = (f"[gi{u}]", f"[go{u}]") if gated else (f"[{in_label}]", f"[{out_label}]")
    if "graph" in d:
        body = fill_template(d["graph"], {**values, "in": inner_in, "out": inner_out})
    else:
        body = f"{inner_in}{fill_template(d['filter'], values)}{inner_out}"
    if not gated:
        return body
    cond = f"between(t,{_num(s)},{_num(e)})"
    if d.get("gate_extra"):
        cond += "*" + fill_template(d["gate_extra"], values)
    return (f"[{in_label}]split[ga{u}][gi{u}];{body};"
            f"[ga{u}][go{u}]overlay=enable='{cond}':shortest=1[{out_label}]")


# --------------------------------------------------------------------------- looks (generated 3D LUTs)

def _grade_fn(g: dict, strength: float):
    exp_ = 2 ** float(g.get("exposure", 0))
    temp, tint = float(g.get("temperature", 0)), float(g.get("tint", 0))
    contrast, sat, gamma = float(g.get("contrast", 1)), float(g.get("saturation", 1)), float(g.get("gamma", 1))
    fade, lift = float(g.get("fade", 0)), float(g.get("lift", 0))
    bw = bool(g.get("bw", False))
    ss = [c / 255 for c in hex_to_rgb(g["split_shadows"])] if g.get("split_shadows") else None
    sh = [c / 255 for c in hex_to_rgb(g["split_highlights"])] if g.get("split_highlights") else None
    sstr = float(g.get("split_strength", 0.2))
    wb = (1 + 0.12 * temp, 1 - 0.06 * tint, 1 - 0.12 * temp)

    def f(r, gg, b):
        o = (r, gg, b)
        c = [r * exp_ * wb[0], gg * exp_ * wb[1], b * exp_ * wb[2]]
        c = [lift + x * (1 - lift) for x in c]
        c = [max(x, 0) ** (1 / gamma) for x in c]
        c = [min(max(x, 0.0), 1.0) for x in c]
        # smooth S-curve contrast around mid grey (no hard clipping)
        if contrast >= 1:
            k = (contrast - 1) * 3
            c = [x + (x * x * (3 - 2 * x) - x) * k for x in c]
        else:
            c = [0.5 + (x - 0.5) * contrast for x in c]
        c = [min(max(x, 0.0), 1.0) for x in c]
        luma = 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
        if bw:
            c = [luma] * 3
        else:
            c = [luma + (x - luma) * sat for x in c]
        # split toning: push hue toward a tone while keeping luminance
        for tone, w in ((ss, (1 - luma) ** 2 * sstr), (sh, luma ** 2 * sstr)):
            if tone:
                tl = 0.2126 * tone[0] + 0.7152 * tone[1] + 0.0722 * tone[2]
                c = [x + (t - tl) * w * 1.6 for x, t in zip(c, tone)]
        c = [fade + x * (1 - fade) for x in c]
        c = [min(max(x, 0.0), 1.0) for x in c]
        return [o[i] + (c[i] - o[i]) * strength for i in range(3)]
    return f


def look_lut(look_id, strength: float = 1.0, size: int = 33) -> Path:
    """LUT for a library look id, or for an inline grade dict ({"exposure": .., "saturation": .., ...})."""
    d = {"id": "custom", "name": "Custom grade", "grade": look_id} if isinstance(look_id, dict) else get_item("looks", look_id)
    look_id = d["id"]
    key = hashlib.sha1(json.dumps([d["grade"], strength, size], sort_keys=True).encode()).hexdigest()[:10]
    out = CACHE / "luts" / f"{look_id}-{key}.cube"
    if out.exists():
        return out
    out.parent.mkdir(parents=True, exist_ok=True)
    fn = _grade_fn(d["grade"], max(0.0, min(1.0, strength)))
    lines = [f"TITLE \"{d['name']} (video-studio-skill, MIT)\"", f"LUT_3D_SIZE {size}"]
    n = size - 1
    for bi in range(size):
        for gi in range(size):
            for ri in range(size):
                r, g, b = fn(ri / n, gi / n, bi / n)
                lines.append(f"{r:.6f} {g:.6f} {b:.6f}")
    out.write_text("\n".join(lines) + "\n")
    return out


LUT_DIR = CACHE / "luts"


def look_filter(look_id, strength: float = 1.0) -> str:
    """lut3d filter for a library look or a user .cube file.

    The LUT is referenced by file name only and ffmpeg must run with cwd=LUT_DIR: this avoids
    Windows drive-letter escaping problems inside filtergraphs (C\\:/...).
    """
    import shutil
    if isinstance(look_id, dict):
        return f"lut3d=file={look_lut(look_id, strength).name}:interp=tetrahedral"
    if look_id.lower().endswith((".cube", ".3dl")):
        src = Path(look_id).expanduser()
        if not src.exists():
            raise VSError(f"LUT file not found: {look_id}")
        LUT_DIR.mkdir(parents=True, exist_ok=True)
        key = hashlib.sha1(str(src.resolve()).encode()).hexdigest()[:8]
        path = LUT_DIR / f"user-{key}{src.suffix.lower()}"
        shutil.copy(src, path)
    else:
        path = look_lut(look_id, strength)
    return f"lut3d=file={path.name}:interp=tetrahedral"


# --------------------------------------------------------------------------- sound effects

def sfx_file(sfx_id: str) -> Path:
    if Path(sfx_id).suffix.lower() in (".wav", ".mp3", ".m4a", ".aac", ".ogg", ".flac") and Path(sfx_id).exists():
        return Path(sfx_id)
    d = get_item("sfx", sfx_id)
    key = hashlib.sha1((d["source"] + d.get("filter", "")).encode()).hexdigest()[:10]
    out = CACHE / "sfx" / f"{sfx_id}-{key}.wav"
    if out.exists():
        return out
    out.parent.mkdir(parents=True, exist_ok=True)
    af = ",".join(x for x in [d.get("filter", ""), "aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo",
                               "alimiter=limit=0.89"] if x)
    ff.run(["-f", "lavfi", "-i", d["source"], "-af", af, "-c:a", "pcm_s16le", str(out)])
    return out


def transition_def(tid: str) -> dict:
    return get_item("transitions", tid)
