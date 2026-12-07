"""`vstudio selftest`: build synthetic media and render real videos to prove the install works.

--full renders every effect, transition, look, sound effect and caption style (takes a few minutes).
"""
from __future__ import annotations

import json
import time
import traceback
from pathlib import Path

from . import ffmpeg as ff
from .browser import find_browser
from .util import CACHE, library_items, load_json, LIBRARY, step

MEDIA = CACHE / "selftest"


def make_media() -> dict:
    MEDIA.mkdir(parents=True, exist_ok=True)
    files = {
        "h": MEDIA / "horizontal.mp4", "v": MEDIA / "vertical.mp4", "music": MEDIA / "music.wav",
    }
    if not files["h"].exists():
        ff.run(["-f", "lavfi", "-i", "testsrc2=s=1280x720:r=30:d=4", "-f", "lavfi", "-i",
                "sine=f=220:d=4:sample_rate=48000", "-c:v", "libx264" if ff.has_encoder("libx264") else ff.best_h264_encoder(),
                "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", str(files["h"])])
    if not files["v"].exists():
        ff.run(["-f", "lavfi", "-i", "mandelbrot=s=720x1280:r=30", "-f", "lavfi", "-i",
                "aevalsrc='0.4*sin(2*PI*180*t)*lt(mod(t,0.6),0.4)':d=4:s=48000", "-t", "4",
                "-c:v", "libx264" if ff.has_encoder("libx264") else ff.best_h264_encoder(), "-pix_fmt", "yuv420p",
                "-c:a", "aac", str(files["v"])])
    if not files["music"].exists():
        ff.run(["-f", "lavfi", "-i", "aevalsrc='0.2*sin(2*PI*110*t)*lt(mod(t,0.5),0.12)+0.08*sin(2*PI*330*t)':d=8:s=48000",
                str(files["music"])])
    words = {"words": [{"w": w, "start": 0.3 + i * 0.4, "end": 0.65 + i * 0.4}
                       for i, w in enumerate("Este é um teste das legendas animadas automáticas".split())]}
    (MEDIA / "words.json").write_text(json.dumps(words, ensure_ascii=False), encoding="utf-8")
    return {k: str(v) for k, v in files.items()}


def _render(proj: dict, name: str) -> tuple[bool, str, float]:
    from .render import render_project
    p = MEDIA / f"{name}.json"
    proj.setdefault("output", {})["path"] = str(MEDIA / "out" / f"{name}.mp4")
    p.write_text(json.dumps(proj), encoding="utf-8")
    t = time.time()
    try:
        out = render_project(p, preview=proj.pop("_preview", False))
        d = ff.probe(out)
        ok = d["duration"] > 0.5 and d["video"] is not None and d["audio"] is not None
        return ok, str(out), time.time() - t
    except Exception as e:  # noqa: BLE001 - report every failure
        return False, f"{type(e).__name__}: {e}" + ("" if hasattr(e, "hint") else "\n" + traceback.format_exc(limit=2)), time.time() - t


def run(quick: bool = True) -> int:
    m = make_media()
    tests: list[tuple[str, dict]] = []
    browser = bool(find_browser())
    tests.append(("core_edit", {"output": {"preset": "preview"}, "clips": [
        {"src": m["h"], "in": 0, "out": 2.5, "fit": "blur", "transition": "whip-left",
         "effects": [{"id": "punch-zoom", "start": 0.5, "end": 1.5}]},
        {"src": m["v"], "in": 0, "out": 2, "transition": "crossfade"},
        {"color": "#202040", "duration": 1}],
        "look": "teal-orange", "effects": ["film-grain"],
        "audio": {"music": {"src": m["music"], "volume": 0.3}, "sfx": [{"id": "impact", "at": 0.5}],
                  "auto_transition_sfx": True}}))
    if browser:
        tests.append(("motion_and_captions", {"output": {"preset": "preview"}, "clips": [{"src": m["v"], "out": 3.5}],
                                              "overlays": [{"template": "lower-third", "start": 0.2, "duration": 3}],
                                              "captions": {"style": "bold-pop", "source": str(MEDIA / "words.json")}}))
    if not quick:
        for eid in library_items("effects"):
            tests.append((f"effect_{eid}", {"output": {"preset": "preview"}, "clips": [
                {"src": m["h"], "out": 2, "effects": [{"id": eid, "start": 0.3, "end": 1.6}]}]}))
        for tid in library_items("transitions"):
            tests.append((f"transition_{tid}", {"output": {"preset": "preview"}, "clips": [
                {"src": m["h"], "out": 1.5, "transition": tid}, {"src": m["v"], "out": 1.5}]}))
        for lid in library_items("looks"):
            tests.append((f"look_{lid}", {"output": {"preset": "preview"}, "clips": [{"src": m["h"], "out": 1}], "look": lid}))
        tests.append(("all_sfx", {"output": {"preset": "preview"}, "clips": [{"color": "#000", "duration": 3}],
                                  "audio": {"sfx": [{"id": s, "at": 0.1 * i} for i, s in enumerate(library_items("sfx"))]}}))
        if browser:
            for sid in library_items("captions"):
                tests.append((f"captions_{sid}", {"output": {"preset": "preview"}, "clips": [{"src": m["v"], "out": 3.5}],
                                                  "captions": {"style": sid, "source": str(MEDIA / "words.json")}}))
            from .browser import webgl_available
            gl = webgl_available()
            for tdir in sorted((LIBRARY / "motion").glob("*/template.json")):
                meta = load_json(tdir)
                if meta.get("internal") or (meta.get("requires_webgl") and not gl):
                    continue
                if meta.get("kind") == "scene":
                    tests.append((f"motion_{meta['id']}", {"output": {"preset": "preview"},
                                                           "clips": [{"template": meta["id"], "duration": 2.5}]}))
                else:
                    tests.append((f"motion_{meta['id']}", {"output": {"preset": "preview"}, "clips": [{"src": m["h"], "out": 2.5}],
                                                           "overlays": [{"template": meta["id"], "duration": 2.5}]}))
    results = []
    for name, proj in tests:
        step(f"--- test {name}")
        ok, detail, secs = _render(proj, name)
        results.append({"test": name, "ok": ok, "seconds": round(secs, 1), "detail": detail})
    failed = [r for r in results if not r["ok"]]
    report = MEDIA / "selftest-report.json"
    report.write_text(json.dumps(results, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"\n{len(results) - len(failed)}/{len(results)} tests passed. Report: {report}")
    if not browser:
        print("Note: no Chrome/Edge/Chromium found, so motion graphics and animated captions were not tested.")
    for r in failed:
        print(f"FAILED {r['test']}: {r['detail'][:600]}")
    if not failed:
        print(f"Videos are in {MEDIA / 'out'}")
    return 1 if failed else 0
