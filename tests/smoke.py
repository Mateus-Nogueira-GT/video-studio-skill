#!/usr/bin/env python3
"""Test suite: unit checks + real renders.

    python3 tests/smoke.py            # unit checks, core renders, all example projects (preview quality)
    python3 tests/smoke.py --full     # + every effect, transition, look, caption style, sound and motion template
    python3 tests/smoke.py --only punch-zoom   # render one library item
Exit code 0 = all passed.
"""
import argparse
import json
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from vstudio import ffmpeg as ff  # noqa: E402
from vstudio.browser import find_browser  # noqa: E402
from vstudio.captions import group_words  # noqa: E402
from vstudio.library import safe_eval  # noqa: E402
from vstudio.util import library_items, parse_time  # noqa: E402
from vstudio.validate import validate_project  # noqa: E402

FAILS: list[str] = []


def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + (f" — {detail}" if detail and not cond else ""))
    if not cond:
        FAILS.append(name)


def unit():
    import subprocess
    subprocess.run([sys.executable, str(ROOT / "examples" / "make_media.py")], check=True)  # examples reference it
    check("parse_time seconds", parse_time("12.5") == 12.5)
    check("parse_time mm:ss", parse_time("1:02.5") == 62.5)
    check("parse_time hh:mm:ss", parse_time("01:00:01") == 3601)
    check("parse_time ms", parse_time("500ms") == 0.5)
    check("safe_eval", safe_eval("max(2, int(W*0.1))//2*2", {"W": 1080}) == 108)
    words = [{"w": w, "start": i * 0.3, "end": i * 0.3 + 0.25} for i, w in enumerate("a b c d e. f g".split())]
    g = group_words(words, 3, 20)
    check("group_words splits on max words and punctuation", [len(x["words"]) for x in g] == [3, 2, 2], str(g))
    for p in sorted((ROOT / "examples" / "projects").glob("*.json")):
        problems, _ = validate_project(p)
        check(f"validate {p.name}", not problems, "; ".join(problems))
    for kind in ("effects", "transitions", "looks", "captions", "sfx", "presets"):
        items = library_items(kind)
        check(f"library {kind} loads ({len(items)})", len(items) > 0)
    for t in sorted((ROOT / "library" / "motion").glob("*/template.json")):
        meta = json.loads(t.read_text(encoding="utf-8"))
        ok = meta.get("id") == t.parent.name and meta.get("kind") in ("overlay", "scene") and (t.parent / "index.html").exists()
        check(f"motion template {t.parent.name} metadata", ok)


def examples():
    import subprocess
    subprocess.run([sys.executable, str(ROOT / "examples" / "make_media.py")], check=True)
    from vstudio.render import render_project
    for p in sorted((ROOT / "examples" / "projects").glob("*.json")):
        proj = json.loads(p.read_text(encoding="utf-8"))
        needs_browser = "template" in json.dumps(proj) or proj.get("captions")
        if needs_browser and not find_browser():
            print(f"SKIP example {p.name} (no browser)")
            continue
        t = time.time()
        try:
            out = render_project(p, preview=True)
            d = ff.probe(out)
            check(f"example {p.name} ({time.time() - t:.0f}s)", d["duration"] > 1 and d["video"] is not None)
        except Exception as e:  # noqa: BLE001
            check(f"example {p.name}", False, f"{type(e).__name__}: {e}")


def shortcuts():
    """Every one-shot CLI command, run exactly as an agent would."""
    import shutil
    import subprocess
    from vstudio.selftest import make_media, MEDIA
    from vstudio.transcribe import available_engines
    m = make_media()
    out = Path(tempfile.mkdtemp(prefix="vstudio-shortcuts-"))
    cli = [sys.executable, str(ROOT / "scripts" / "vstudio.py")]
    voice = out / "voice.wav"   # speech-like signal with real pauses
    ff.run(["-f", "lavfi", "-i", "aevalsrc='0.4*sin(2*PI*200*t)*lt(mod(t,2),1.2)':d=8:s=48000", str(voice)])
    talk = out / "talk.mp4"
    ff.run(["-f", "lavfi", "-i", "testsrc2=s=640x360:r=30:d=8", "-i", str(voice), "-shortest", "-c:v", ff.best_h264_encoder(),
            "-pix_fmt", "yuv420p", "-c:a", "aac", str(talk)])
    tw = out / "talk.words.json"
    tw.write_text(json.dumps({"words": [{"w": f"w{i}", "start": 2 * (i // 2) + 0.6 * (i % 2), "end": 2 * (i // 2) + 0.6 * (i % 2) + 0.5}
                                         for i in range(8)]}), encoding="utf-8")
    jobs = [
        ("info", ["info", m["h"]], None),
        ("cut-silence --words (tight)", ["cut-silence", str(talk), "--words", str(tw), "-o", str(out / "tight.mp4")], out / "tight.words.json"),
        ("sheet", ["sheet", m["h"], "-o", str(out / "sheet.png")], out / "sheet.png"),
        ("frame", ["frame", m["h"], "1.5", "-o", str(out / "f.png")], out / "f.png"),
        ("cut-silence", ["cut-silence", str(talk), "-o", str(out / "cut.mp4")], out / "cut.mp4"),
        ("silences", ["silences", str(talk)], None),
        ("reframe", ["reframe", m["h"], "--preset", "square", "--fit", "blur", "-o", str(out / "sq.mp4")], out / "sq.mp4"),
        ("apply", ["apply", m["h"], "--look", "warm-film", "--effect", "punch-zoom@1-2:amount=0.3,fx=0.8", "-o", str(out / "ap.mp4")], out / "ap.mp4"),
        ("audio-clean", ["audio-clean", str(talk), "-o", str(out / "clean.mp4")], out / "clean.mp4"),
        ("music", ["music", str(talk), m["music"], "-o", str(out / "mus.mp4")], out / "mus.mp4"),
        ("trim", ["trim", m["h"], "0.5", "2.5", "-o", str(out / "trim.mp4")], out / "trim.mp4"),
        ("speed", ["speed", m["h"], "2", "-o", str(out / "fast.mp4")], out / "fast.mp4"),
        ("gif", ["gif", m["h"], "--duration", "1.5", "-o", str(out / "a.gif")], out / "a.gif"),
        ("compress", ["compress", str(talk), "0.5", "-o", str(out / "small.mp4")], out / "small.mp4"),
        ("concat", ["concat", m["h"], m["v"], "-o", str(out / "cat.mp4"), "--preset", "preview"], out / "cat.mp4"),
        ("beats", ["beats", m["music"]], None),
        ("reference", ["reference", m["h"], "--match", m["v"], "-o", str(out / "look.json")], out / "look.json"),
        ("styles list", ["styles", "list"], None),
        ("scenes", ["scenes", str(out / "cat.mp4")], None),
        ("sfx", ["sfx", "whoosh", "-o", str(out / "w.wav")], out / "w.wav"),
        ("list", ["list", "all", "--json"], None),
        ("show", ["show", "effects", "glitch"], None),
    ]
    if find_browser():
        jobs += [
            ("motion standalone", ["motion", "lower-third", "--size", "640x360", "--duration", "2", "-o", str(out / "lt.mov")], out / "lt.mov"),
            ("motion --over (keeps 16:9)", ["motion", "headline", "--over", m["h"], "--duration", "2", "-o", str(out / "over.mp4")], out / "over.mp4"),
            ("styles board", ["styles", "board", m["v"], "-o", str(out / "board.png")], out / "board.png"),
            ("motion --style --still", ["motion", "lower-third", "--style", "documental", "--still", "2", "-o", str(out / "lt.png")], out / "lt.png"),
            ("captions", ["captions", m["v"], "--words", str(MEDIA / "words.json"), "--style", "karaoke", "-o", str(out / "cap.mp4")], out / "cap.mp4"),
        ]
        if available_engines():
            jobs.append(("transcribe", ["transcribe", str(out / "cut.mp4"), "--model", "tiny", "-o", str(out / "t.words.json")], out / "t.words.json"))
    for name, args, expect in jobs:
        p = subprocess.run(cli + args, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        ok = p.returncode == 0 and (expect is None or (Path(expect).exists() and Path(expect).stat().st_size > 0))
        check(f"command {name}", ok, p.stderr.decode(errors="replace")[-400:])
    if (out / "over.mp4").exists():
        v = ff.probe(out / "over.mp4")["video"]
        check("motion --over keeps the video's aspect", v["width"] > v["height"], f"{v['width']}x{v['height']}")
    if (out / "cut.mp4").exists():
        check("cut-silence shortens", ff.probe(out / "cut.mp4")["duration"] < 7.0)
    if (out / "tight.mp4").exists():
        check("tight cut removes word gaps", ff.probe(out / "tight.mp4")["duration"] < 5.5)
    if (out / "small.mp4").exists():
        check("compress respects size", (out / "small.mp4").stat().st_size < 0.6 * 1024 * 1024)
    from vstudio.render import render_project
    # every style renders a full project (captions + overlay + transitions + grade)
    if find_browser():
        for sid in library_items("styles"):
            proj = out / f"style_{sid}.json"
            proj.write_text(json.dumps({"style": sid, "output": {"preset": "preview", "path": str(out / f"style_{sid}.mp4")},
                                        "clips": [{"src": m["h"], "out": 2, "transition": "soft"}, {"src": m["v"], "out": 2}],
                                        "overlays": [{"template": "lower-third", "start": 0.3, "duration": 2}],
                                        "captions": {"source": str(MEDIA / "words.json")}}), encoding="utf-8")
            try:
                res = render_project(proj)
                check(f"style {sid} renders a full project", Path(res).exists())
            except Exception as e:  # noqa: BLE001
                check(f"style {sid}", False, str(e))
    # presets with special containers
    from vstudio.render import render_project
    for preset, ext in (("master", ".mov"), ("gif", ".gif")):
        proj = out / f"p_{preset}.json"
        proj.write_text(json.dumps({"output": {"preset": preset, "path": str(out / f"p_{preset}.mp4")},
                                    "clips": [{"src": m["h"], "out": 1.5}]}), encoding="utf-8")
        try:
            res = render_project(proj)
            check(f"preset {preset} writes {ext}", Path(res).suffix == ext and Path(res).exists())
        except Exception as e:  # noqa: BLE001
            check(f"preset {preset}", False, str(e))
    shutil.rmtree(out, ignore_errors=True)


def sfx_levels():
    import re
    from vstudio.library import sfx_file
    for sid in library_items("sfx"):
        txt = ff.run_analysis(["-i", str(sfx_file(sid)), "-af", "volumedetect", "-f", "null", "-"])
        m = re.search(r"max_volume: (-?[\d.]+) dB", txt)
        peak = float(m.group(1)) if m else -99
        check(f"sfx {sid} audible and not clipped (peak {peak} dB)", -24 < peak < 0)


def only(item_id: str):
    from vstudio.selftest import make_media
    from vstudio.render import render_project
    m = make_media()
    kinds = {k: library_items(k) for k in ("effects", "transitions", "looks", "captions", "sfx")}
    proj = {"output": {"preset": "preview"}}
    if item_id in kinds["effects"]:
        proj["clips"] = [{"src": m["h"], "out": 2.5, "effects": [{"id": item_id, "start": 0.3, "end": 2.0}]}]
    elif item_id in kinds["transitions"]:
        proj["clips"] = [{"src": m["h"], "out": 2, "transition": item_id}, {"src": m["v"], "out": 2}]
    elif item_id in kinds["looks"]:
        proj["clips"] = [{"src": m["h"], "out": 2}]
        proj["look"] = item_id
    elif item_id in kinds["captions"]:
        proj["clips"] = [{"src": m["v"], "out": 3.5}]
        proj["captions"] = {"style": item_id, "source": str(Path(m["h"]).parent / "words.json")}
    elif item_id in kinds["sfx"]:
        proj["clips"] = [{"color": "#000000", "duration": 2}]
        proj["audio"] = {"sfx": [{"id": item_id, "at": 0.2}]}
    elif (ROOT / "library" / "motion" / item_id).exists():
        meta = json.loads((ROOT / "library" / "motion" / item_id / "template.json").read_text(encoding="utf-8"))
        if meta["kind"] == "scene":
            proj["clips"] = [{"template": item_id, "duration": meta.get("default_duration", 4)}]
        else:
            proj["clips"] = [{"src": m["h"], "out": 4}]
            proj["overlays"] = [{"template": item_id, "duration": 4}]
    else:
        sys.exit(f"Unknown library item '{item_id}'")
    out = Path(tempfile.gettempdir()) / f"vstudio-only-{item_id}.mp4"
    proj["output"]["path"] = str(out)
    p = Path(tempfile.gettempdir()) / f"vstudio-only-{item_id}.json"
    p.write_text(json.dumps(proj), encoding="utf-8")
    render_project(p)
    from vstudio.ops import preview_sheet
    print("video:", out, "\nsheet:", preview_sheet(str(out)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--full", action="store_true")
    ap.add_argument("--only")
    ap.add_argument("--no-examples", action="store_true")
    a = ap.parse_args()
    if a.only:
        only(a.only)
        return
    unit()
    sfx_levels()
    shortcuts()
    from vstudio.selftest import run
    rc = run(quick=not a.full)
    check("selftest" + (" --full" if a.full else ""), rc == 0)
    if not a.no_examples:
        examples()
    print(f"\n{'ALL PASSED' if not FAILS else str(len(FAILS)) + ' FAILED: ' + ', '.join(FAILS)}")
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
