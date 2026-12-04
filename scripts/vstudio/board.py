"""Style board: one image showing the user's OWN footage in every style, so a non-technical user can just
point ("quero o 3"). Each tile = a frame of their video with the style's color grade, texture, a caption sample
in the style's typography, and a numbered name tag.
"""
from __future__ import annotations

import json
import math
import shutil
from pathlib import Path

from . import ffmpeg as ff
from .browser import find_browser, screenshot_html
from .fonts import ensure
from .library import LUT_DIR, effect_graph, look_filter
from .styles import resolve
from .util import LIBRARY, VSError, library_items, step, workdir


def _sample_words(words_file: str | None, t: float) -> list[str]:
    if words_file:
        data = json.loads(Path(words_file).read_text(encoding="utf-8"))
        ws = [w for w in data.get("words", []) if w["start"] >= t - 0.5] or data.get("words", [])
        if ws:
            return [w["w"] for w in ws[:4]]
    return ["Esse", "é", "o", "seu", "vídeo"]


def board(src: str, out: str | None = None, at: float | None = None, styles: list[str] | None = None,
          words_file: str | None = None) -> Path:
    if not find_browser():
        raise VSError("The style board needs Chrome, Edge or Chromium (it draws the sample captions).")
    info = ff.probe(src)
    v = info["video"]
    if not v:
        raise VSError(f"{src} has no video.")
    t = at if at is not None else max(0.0, (info["duration"] or 1) * 0.4)
    allst = library_items("styles")
    ids = styles or sorted(allst, key=lambda k: allst[k].get("order", 99))
    vertical = v["height"] >= v["width"]
    # work at a light resolution: board tiles are small
    W = 540 if vertical else 960
    H = int(round(W * v["height"] / v["width"] / 2) * 2)
    tmp = workdir("board-")
    frame = tmp / "frame.png"
    ff.run(["-ss", f"{t:.3f}", "-i", str(Path(src).resolve()), "-frames:v", "1", "-vf", f"scale={W}:{H},setsar=1",
            str(frame)])
    words = _sample_words(words_file, t)
    tiles = []
    LUT_DIR.mkdir(parents=True, exist_ok=True)
    for n, sid in enumerate(ids, 1):
        st = resolve(sid)
        ensure([f for f in st["fonts"].values() if f])
        step(f"board tile {n}: {st['name']}")
        # 1) color + texture on the frame
        parts, cur = [f"[0:v]format=yuv420p[s0]"], "s0"
        if st.get("look"):
            parts.append(f"[{cur}]{look_filter(st['look']['id'], st['look'].get('strength', 1))}[lk]")
            cur = "lk"
        effs = list(st.get("effects", [])) + (st.get("effects_landscape", []) if not vertical else [])
        for k, ef in enumerate(effs):
            parts.append(effect_graph(ef["id"], ef.get("params"), W=W, H=H, fps=30, start=None, end=None, clip_dur=1,
                                      in_label=cur, out_label=f"e{k}"))
            cur = f"e{k}"
        graded = tmp / f"g{n}.png"
        ff.run(["-loop", "1", "-t", "0.1", "-i", str(frame), "-filter_complex", ";".join(parts) + f";[{cur}]null[o]",
                "-map", "[o]", "-frames:v", "1", str(graded)], cwd=LUT_DIR)
        # 2) caption sample + name tag in the style's typography
        cap_style = st.get("captions", {})
        from .util import get_item
        cdef = get_item("captions", cap_style.get("style", "clean"))
        cparams = {**cdef.get("style", {}), **cap_style.get("params", {}), "mode": cdef.get("mode", "pop"),
                   "groups": [{"start": 0, "end": 9, "words": [{"w": w, "start": 0.2 + i * 0.3, "end": 0.45 + i * 0.3}
                                                               for i, w in enumerate(words)]}]}
        cap_png = screenshot_html(LIBRARY / "motion" / "captions" / "index.html", tmp / f"c{n}.png", width=W, height=H,
                                  t=0.2 + 0.3 * 1 + 0.2, params=cparams, duration=9, alpha=True, style=st)
        tag_png = screenshot_html(LIBRARY / "motion" / "_label" / "index.html", tmp / f"t{n}.png", width=W, height=H,
                                  t=0.5, params={"num": str(n), "name": st["name"], "title": st.get("sample_title", "")}, duration=1, alpha=True, style=st)
        tile = tmp / f"tile{n}.png"
        ff.run(["-i", str(graded), "-i", str(cap_png), "-i", str(tag_png), "-filter_complex",
                "[0][1]overlay=0:0[a];[a][2]overlay=0:0[o]", "-map", "[o]", "-frames:v", "1", str(tile)])
        tiles.append(tile)
    cols = len(tiles) if vertical else min(3, len(tiles))
    rows = math.ceil(len(tiles) / cols)
    inputs = []
    for tl in tiles:
        inputs += ["-i", str(tl)]
    lay = "|".join(f"{'+'.join(['w0'] * (i % cols)) or '0'}_{'+'.join(['h0'] * (i // cols)) or '0'}" for i in range(len(tiles)))
    out_p = Path(out) if out else Path(src).with_name(Path(src).stem + "_estilos.png")
    graph = ("".join(f"[{i}:v]" for i in range(len(tiles))) + f"xstack=inputs={len(tiles)}:layout={lay}:fill=0x111111[o]"
             if len(tiles) > 1 else "[0:v]null[o]")
    ff.run([*inputs, "-filter_complex", graph, "-map", "[o]", "-frames:v", "1", str(out_p.resolve())])
    shutil.rmtree(tmp, ignore_errors=True)
    step(f"style board ({rows}x{cols}) -> {out_p}")
    return out_p
