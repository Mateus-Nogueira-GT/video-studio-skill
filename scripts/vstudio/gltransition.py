"""Shader transitions (GLSL from gl-transitions, MIT) rendered by the browser engine.

A transition between segment A and B of duration d (n frames) is rendered as its own short clip T from the last n
frames of A and the first n frames of B; the join then becomes  A[:-n] + T + B[n:]  with the same total length as
an ffmpeg xfade of the same duration.
"""
from __future__ import annotations

import re
from pathlib import Path

from . import ffmpeg as ff
from .util import LIBRARY, VSError, step

PAGE = LIBRARY / "transitions" / "_gl" / "index.html"
_UNIFORM = re.compile(r"^\s*uniform\s+(\w+)\s+(\w+)\s*;\s*//\s*=\s*(.+?)\s*$", re.M)


def _glsl_value(gtype: str, v) -> str:
    if isinstance(v, bool) or gtype == "bool":
        return "true" if v in (True, "true", 1) else "false"
    if isinstance(v, (int, float)):
        return str(int(v)) if gtype == "int" else f"{float(v):.6f}"
    if isinstance(v, (list, tuple)):
        return f"{gtype}({', '.join(f'{float(x):.6f}' for x in v)})"
    return str(v)


def shader_params(glsl_file: Path) -> dict:
    """{name: (type, default literal)} for the uniforms a shader exposes."""
    return {m.group(2): (m.group(1), m.group(3)) for m in _UNIFORM.finditer(glsl_file.read_text(encoding="utf-8"))}


def shader_source(glsl_file: Path, params: dict | None = None) -> str:
    """The transition body with every uniform turned into a constant (defaults, or values from params)."""
    params = params or {}
    unknown = set(params) - set(shader_params(glsl_file))
    if unknown:
        raise VSError(f"Unknown parameter(s) for this transition: {', '.join(sorted(unknown))}",
                      hint=f"Available: {', '.join(shader_params(glsl_file)) or 'none'}")

    def repl(m):
        gtype, name, default = m.group(1), m.group(2), m.group(3)
        value = _glsl_value(gtype, params[name]) if name in params else default
        return f"const {gtype} {name} = {value};"
    return _UNIFORM.sub(repl, glsl_file.read_text(encoding="utf-8"))


def frames(fps: float, duration: float) -> int:
    # floor, so n/fps never exceeds the (already clamped) transition duration used by join_segments
    return max(2, int(duration * fps + 1e-6))


def render_gl_transition(a: Path, a_len: float, b: Path, n: int, tdef: dict, canvas: dict, out: Path) -> Path:
    """Render the n-frame transition (video only) from the last n frames of A into the first n frames of B."""
    from .browser import render_html
    W, H, fps = canvas["width"], canvas["height"], canvas["fps"]
    fdir = out.parent / (out.stem + "_frames")
    fdir.mkdir(parents=True, exist_ok=True)
    total_a = round(a_len * fps)
    ff.run(["-i", str(a), "-vf", f"select=gte(n\\,{max(0, total_a - n)})", "-fps_mode", "passthrough",
            "-frames:v", str(n), "-q:v", "2", str(fdir / "a_%04d.jpg")])
    ff.run(["-i", str(b), "-frames:v", str(n), "-q:v", "2", str(fdir / "b_%04d.jpg")])
    fa, fb = sorted(fdir.glob("a_*.jpg")), sorted(fdir.glob("b_*.jpg"))
    if not fa or not fb:
        raise VSError("Could not extract frames for the transition.")
    fa += [fa[-1]] * (n - len(fa))
    fb += [fb[-1]] * (n - len(fb))
    params = {"a": [p.resolve().as_uri() for p in fa[:n]], "b": [p.resolve().as_uri() for p in fb[:n]],
              "glsl": shader_source(LIBRARY / "transitions" / tdef["gl"], tdef.get("params"))}
    return render_html(PAGE, out, width=W, height=H, fps=fps, duration=n / fps, params=params, alpha=False)


def prepare(segs: list[tuple[Path, float]], transitions: list[dict | None], canvas: dict, tmp: Path) -> list:
    """Render every shader transition. join_segments then cross-fades as usual (exact same timing as xfade) and
    lays the rendered clip over the overlap window, so durations and sound-effect marks don't change."""
    if not any(t and t.get("xfade") == "gl" for t in transitions):
        return transitions
    from .browser import webgl_available
    out: list[dict | None] = []
    gl_ok = webgl_available()
    fps = canvas["fps"]
    for k, t in enumerate(transitions):
        if t and t.get("xfade") == "gl":
            if not gl_ok:
                fb = t.get("fallback", "fade")
                step(f"WebGL is not available here: transition '{t['id']}' uses the simple '{fb}' instead")
                t = {**t, "xfade": fb}
            else:
                d = min(t["duration"], segs[k][1] * 0.45, segs[k + 1][1] * 0.45)
                n = frames(fps, d)
                step(f"shader transition '{t['id']}' ({n} frames)")
                clip = render_gl_transition(segs[k][0], segs[k][1], segs[k + 1][0], n, t, canvas,
                                            tmp / f"gltr_{k:03d}")
                t = {**t, "xfade": "fade", "duration": n / fps, "_gl_clip": str(clip)}
        out.append(t)
    return out
