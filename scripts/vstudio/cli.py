"""Command line interface: `python scripts/vstudio.py <command> ...` (run `help` for the list)."""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

from . import __version__
from .util import LIBRARY, VSError, library_items, load_json, log, step

KINDS = ["effects", "transitions", "looks", "captions", "sfx", "motion", "presets"]


def _json_arg(v: str | None) -> dict:
    if not v:
        return {}
    if v.startswith("@"):
        return load_json(v[1:])
    return json.loads(v)


def motion_items() -> dict:
    items = {}
    for p in sorted((LIBRARY / "motion").glob("*/template.json")):
        d = load_json(p)
        if not d.get("internal"):
            items[d["id"]] = d
    return items


def cmd_list(a):
    kinds = KINDS if a.kind == "all" else [a.kind]
    out = {}
    for k in kinds:
        items = motion_items() if k == "motion" else library_items(k)
        out[k] = {i: {"name": d.get("name"), "use_when": d.get("use_when") or d.get("notes", ""),
                      **({"kind": d["kind"]} if k == "motion" else {}),
                      **({"family": d["family"]} if d.get("family") else {}),
                      **({"category": d["category"]} if "category" in d else {}),
                      **({"tags": d["tags"]} if d.get("tags") else {}),
                      **({"needs_webgl": True} if d.get("requires_webgl") or d.get("gl") else {})}
                  for i, d in items.items()}
    if any(d.get("needs_webgl") for items in out.values() for d in items.values()):
        from .browser import webgl_available
        if not webgl_available():
            for kind, items in out.items():
                for d in items.values():
                    if d.get("needs_webgl"):
                        d["unavailable_here"] = ("no WebGL here: renders as a simple fallback transition" if kind == "transitions"
                                                 else "needs WebGL (3D graphics), not available on this computer")
    if a.json:
        print(json.dumps(out, indent=1, ensure_ascii=False))
        return
    for k, items in out.items():
        print(f"\n== {k} ({len(items)}) ==")
        for i, d in items.items():
            tag = "/".join(x for x in (d.get("kind"), d.get("family") or d.get("category"), *(d.get("tags") or [])) if x)
            extra = f" [{tag}]" if tag else ""
            warn = f" ({d['unavailable_here'].upper()})" if d.get("unavailable_here") else ""
            print(f"  {i:<22}{extra} {d['name']}{warn} — {d['use_when']}")


def cmd_show(a):
    if a.kind == "motion":
        d = motion_items().get(a.id) or load_json(LIBRARY / "motion" / a.id / "template.json")
    else:
        from .util import get_item
        d = {k: v for k, v in get_item(a.kind, a.id).items() if not k.startswith("_")}
    print(json.dumps(d, indent=2, ensure_ascii=False))


def cmd_doctor(a):
    from .doctor import check, report
    res = check()
    print(json.dumps(res, indent=1) if a.json else report(res))
    return 0 if res["ready_core"] else 1


def cmd_info(a):
    from .ops import info
    print(json.dumps(info(a.file), indent=1))


def cmd_sheet(a):
    from .ops import preview_sheet
    print(preview_sheet(a.file, a.output, a.count))


def cmd_frame(a):
    from .ops import frame
    print(frame(a.file, a.time, a.output))


def cmd_render(a):
    from .render import render_project
    t = time.time()
    out = render_project(a.project, a.output, a.preset, a.preview, a.keep_temp)
    log(f"[vstudio] finished in {time.time() - t:.1f}s")
    print(out)


def cmd_validate(a):
    from .validate import validate_project
    problems, plan = validate_project(a.project)
    print(json.dumps({"ok": not problems, "problems": problems, "plan": plan}, indent=1, ensure_ascii=False))
    return 1 if problems else 0


def cmd_transcribe(a):
    from .transcribe import transcribe
    out = a.output or str(Path(a.file).with_suffix(".words.json"))
    if not out.endswith(".json"):
        out += ".words.json"
    transcribe(a.file, a.language, a.model, a.engine, out, a.prompt)
    from .captions import words_to_srt
    words_to_srt(load_json(out), Path(out).with_suffix("").with_suffix(".srt"))
    print(out)


def cmd_captions(a):
    from .render import render_project
    import tempfile
    from . import ffmpeg as ff
    v = ff.probe(a.file)["video"]
    cap = {"style": a.style, "language": a.language, "model": a.model, "remove_fillers": a.remove_fillers,
           "source": a.words or "auto", "params": _json_arg(a.params)}
    if a.max_words:
        cap["max_words"] = a.max_words
    out = a.output or str(Path(a.file).with_name(Path(a.file).stem + "_captions.mp4"))
    proj = {"canvas": {"width": v["width"] // 2 * 2, "height": v["height"] // 2 * 2, "fps": v["fps"] or 30},
            "output": {"preset": a.preset or ("reels" if v["height"] > v["width"] else "youtube"),
                       "path": str(Path(out).resolve())},
            "clips": [{"src": str(Path(a.file).resolve())}], "captions": cap,
            "audio": {"normalize": not a.keep_audio}}
    if a.words:
        cap["source"] = str(Path(a.words).resolve())
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
        json.dump(proj, fh)
    print(render_project(fh.name, out, a.preset))


def cmd_motion(a):
    from .render import _to_url, render_template_clip, resolve_canvas
    from .util import workdir
    meta = motion_items().get(a.template)
    if not meta:
        raise VSError(f"Unknown motion template '{a.template}'.", hint="Run `vstudio list motion`.")
    canvas = resolve_canvas({"output": {"preset": a.preset or "reels"}})
    if a.style or a.brand:
        from .styles import resolve
        from .fonts import ensure
        spec = (_json_arg(a.style) if a.style.strip().startswith("{") else a.style) if a.style else None
        if a.brand:
            from . import brand as br
            bpath = br.find() if a.brand == "auto" else a.brand
            if not bpath:
                raise VSError("No brand saved yet.", hint="Run the onboarding first (workflows/onboarding.md).")
            spec = br.style_spec(br.load(bpath), spec)
        canvas["style"] = resolve(spec)
        ensure([f for f in canvas["style"]["fonts"].values() if f])
    if a.over and not a.size and not a.preset:   # match the video's own size
        from . import ffmpeg as ff
        v = ff.probe(a.over)["video"]
        canvas["width"], canvas["height"] = v["width"] // 2 * 2, v["height"] // 2 * 2
    if a.size:
        canvas["width"], canvas["height"] = map(int, a.size.lower().split("x"))
    dur = a.duration or meta.get("default_duration", 5)
    alpha = meta.get("kind") == "overlay" and not a.opaque
    out = Path(a.output or f"{a.template}.{'mov' if alpha else 'mp4'}")
    if a.still is not None:
        from .browser import screenshot_html
        if a.still > dur - 0.5:   # the last ~0.5 s is the exit animation: the still would be empty
            step(f"--still {a.still:g} is inside the exit of a {dur:g}s animation; using {max(0, dur - 0.6):g}s instead")
            a.still = max(0.0, dur - 0.6)
        from .render import _to_url as to_url
        full = {k: v.get("default") for k, v in (meta.get("params") or {}).items()}
        if canvas.get("style"):
            from .render import scoped_params
            full.update(scoped_params(canvas["style"].get("template_params", {}), a.template, meta.get("params", {})))
        full.update(_json_arg(a.params))
        from .render import _resolve_assets, require_webgl
        require_webgl(meta)
        _resolve_assets(meta, full, Path.cwd())
        full = to_url(full, Path.cwd())
        png = Path(a.output or f"{a.template}_{a.still:g}s.png").with_suffix(".png")
        print(screenshot_html(LIBRARY / "motion" / a.template / "index.html", png, width=canvas["width"],
                              height=canvas["height"], t=a.still, params=full, duration=dur, alpha=alpha,
                              style=canvas.get("style")))
        return
    if not a.over:
        res = render_template_clip(a.template, _json_arg(a.params), dur, canvas, out.with_suffix(""), alpha=alpha,
                                   base=Path.cwd())
    else:
        from .render import render_project
        import tempfile
        proj = {"canvas": {"width": canvas["width"], "height": canvas["height"], "fps": canvas["fps"]},
                "output": {"preset": a.preset or ("reels" if canvas["height"] > canvas["width"] else "youtube"),
                           "path": str(Path(a.output or "with_overlay.mp4").resolve())},
                **({"style": a.style} if a.style else {}),
                "clips": [{"src": str(Path(a.over).resolve())}],
                "overlays": [{"template": a.template, "params": _to_url(_json_arg(a.params), Path.cwd()),
                              "start": a.start, "duration": dur}]}
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
            json.dump(proj, fh)
        res = render_project(fh.name)
    print(res)


def cmd_reframe(a):
    from .ops import reframe
    print(reframe(a.file, a.preset, a.fit, a.output, a.focus_x, a.focus_y))


def cmd_cut_silence(a):
    from .ops import cut_silence
    print(cut_silence(a.file, a.output, a.threshold, a.min_silence, a.padding, a.project_only, a.tight, a.words,
                      a.max_pause, a.language, a.model))


def cmd_apply(a):
    from .ops import apply
    print(apply(a.file, a.output, a.look, a.strength, a.effect, a.preview))


def cmd_audio_clean(a):
    from .ops import clean_audio
    print(clean_audio(a.file, a.output, not a.no_denoise, a.loudness, not a.no_enhance))


def cmd_music(a):
    from .ops import add_music
    print(add_music(a.file, a.music, a.output, a.volume, not a.no_duck, a.loudness))


def cmd_sfx(a):
    from .ops import make_sfx
    print(make_sfx(a.id, a.output))


def cmd_trim(a):
    from .ops import trim
    print(trim(a.file, a.start, a.end, a.output))


def cmd_speed(a):
    from .ops import speed
    print(speed(a.file, a.factor, a.output))


def cmd_gif(a):
    from .ops import to_gif
    print(to_gif(a.file, a.output, a.width, a.fps, a.start, a.duration))


def cmd_compress(a):
    from .ops import compress
    print(compress(a.file, a.mb, a.output))


def cmd_concat(a):
    from .ops import concat
    print(concat(a.files, a.output, a.preset, a.fit))


def cmd_beats(a):
    from .ops import beats
    print(json.dumps(beats(a.file), indent=1))


def cmd_scenes(a):
    from .ops import scenes
    print(json.dumps(scenes(a.file, a.threshold)))


def cmd_silences(a):
    from .ops import speech_segments
    print(json.dumps([[round(x, 3), round(y, 3)] for x, y in speech_segments(a.file, a.threshold, a.min_silence)]))


def cmd_styles(a):
    from .util import get_item
    if a.action == "list":
        for i, d in library_items("styles").items():
            print(f"  {i:<12} {d['name']} — {d['use_when']}")
            print(f"  {'':<12} {d['description']}")
        return
    if a.action == "show":
        if not a.target:
            raise VSError("Which style?", hint="vstudio styles show documental")
        d = {k: v for k, v in get_item("styles", a.target).items() if not k.startswith("_")}
        print(json.dumps(d, indent=2, ensure_ascii=False))
        return
    if not a.target:
        raise VSError("Which video?", hint="vstudio styles board meu-video.mp4")
    from .board import board
    print(board(a.target, a.output, a.at, a.only.split(",") if a.only else None, a.words))


def cmd_reference(a):
    from .reference import analyze, match_grade
    res = {"reference": analyze(a.file)}
    if a.match:
        res["match_look"] = match_grade(a.file, a.match)
        if a.output:
            Path(a.output).write_text(json.dumps({"grade": res["match_look"]["grade"], "strength": 0.8}, indent=2),
                                      encoding="utf-8")
            res["look_file"] = a.output
    print(json.dumps(res, indent=1, ensure_ascii=False))


def cmd_models(a):
    from .transcribe import download_whisper_cpp_model
    print(download_whisper_cpp_model(a.size))


def cmd_fonts(a):
    from .fonts import install, installed
    print("\n".join(install(a.force) if a.action == "install" else installed()))


def cmd_brand(a):
    from . import brand as br
    if a.action == "show":
        f = br.find(a.dir)
        if not f:
            print(json.dumps({"brand": None, "next": "No brand saved yet: run the onboarding (workflows/onboarding.md)."})
                  if a.json else "NO BRAND: no marca/MARCA.md here or saved before. Run the onboarding (workflows/onboarding.md).")
            return 3
        data = br.load(f)
        print(json.dumps(data, indent=1, ensure_ascii=False) if a.json else
              f"Brand: {data.get('name')}\nFile: {f}\nIn video projects use: \"brand\": \"{f}\"")
        return 0
    if a.action == "init":
        data = _json_arg(a.data) if a.data else {}
        f = br.init(a.dir or ".", data, logo=a.logo, font_display=a.font_display, font_body=a.font_body,
                    claude_md=not a.no_claude_md)
        print(f)
        return 0
    if a.action == "colors":
        if not a.file:
            raise VSError("Give the image: vstudio brand colors logo.png")
        cols = br.colors_from_image(a.file)
        print(json.dumps(cols) if a.json else ("Main colors: " + ", ".join(cols) if cols else "No clear colors (logo is black/white?)."))
        return 0
    if a.action == "preview":
        f = br.find(a.dir)
        if not f:
            raise VSError("No brand saved yet.", hint="Run the onboarding first (workflows/onboarding.md).")
        styles = a.styles.split(",") if a.styles else None
        if a.styles == "all":
            styles = sorted(library_items("styles"), key=lambda k: library_items("styles")[k].get("order", 99))
        print(br.preview(f, a.output or "marca-previa.png", styles))
        return 0


def cmd_icons(a):
    from . import icons
    if a.action == "search":
        hits = icons.search(a.word or "", limit=a.limit)
        print("\n".join(hits) if hits else f"No icon for '{a.word}'. Try an English word (e.g. money, time, idea).")
    elif a.action == "show":
        print(icons.svg(a.word or ""))
    else:
        names = icons.names()
        print(f"{len(names)} Lucide icons (ISC). Search: vstudio icons search <word>  ·  browse: https://lucide.dev/icons")


def cmd_setup(a):
    from .setup import main
    return main(yes=a.yes, as_json=a.json)


def cmd_selftest(a):
    from .selftest import run
    return run(quick=not a.full)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="vstudio", description="video-studio-skill: edit videos with ffmpeg + HTML motion graphics.")
    p.add_argument("--version", action="version", version=__version__)
    s = p.add_subparsers(dest="cmd", metavar="command")

    def sub(name, fn, help_):
        sp = s.add_parser(name, help=help_)
        sp.set_defaults(fn=fn)
        return sp

    sp = sub("doctor", cmd_doctor, "check what is installed and how to fix what is missing")
    sp.add_argument("--json", action="store_true")
    sp = sub("brand", cmd_brand, "the business profile used by every video: show, init (create/update), colors, preview")
    sp.add_argument("action", choices=["show", "init", "colors", "preview"])
    sp.add_argument("file", nargs="?", help="image for `colors`")
    sp.add_argument("--dir", help="project folder (default: current folder)")
    sp.add_argument("--data", help="JSON with fields: name, about, audience, tone, style, colors{accent,ink,paper}, "
                                   "fonts{display,body}, handle, website, cta, tagline, references[], avoid")
    sp.add_argument("--logo", help="logo file to copy into marca/ (png/svg/jpg)")
    sp.add_argument("--font-display", help="the brand's title font file (.ttf/.otf/.woff2)")
    sp.add_argument("--font-body", help="the brand's text font file")
    sp.add_argument("--no-claude-md", action="store_true", help="don't add the @marca/MARCA.md line to CLAUDE.md")
    sp.add_argument("--styles", help="preview: comma list of styles, or 'all'")
    sp.add_argument("-o", "--output", help="preview image path")
    sp.add_argument("--json", action="store_true")
    sp = sub("icons", cmd_icons, "find icons for motion templates (2,500+ Lucide line icons, bundled)")
    sp.add_argument("action", choices=["search", "show", "count"], help="search <word> (English or Portuguese) · show <name>")
    sp.add_argument("word", nargs="?")
    sp.add_argument("--limit", type=int, default=24)
    sp = sub("setup", cmd_setup, "list everything missing for this computer (free, open source) and install it after one yes")
    sp.add_argument("--yes", action="store_true", help="install the plan (only after the user agreed to the list)")
    sp.add_argument("--json", action="store_true", help="machine-readable plan / result")
    sp = sub("selftest", cmd_selftest, "render a small test video to confirm everything works")
    sp.add_argument("--full", action="store_true", help="also test every effect/transition/look")
    sp = sub("list", cmd_list, "list library items")
    sp.add_argument("kind", choices=KINDS + ["all"])
    sp.add_argument("--json", action="store_true")
    sp = sub("show", cmd_show, "show one library item with its parameters")
    sp.add_argument("kind", choices=KINDS)
    sp.add_argument("id")
    sp = sub("info", cmd_info, "describe a media file (duration, size, fps, audio)")
    sp.add_argument("file")
    sp = sub("sheet", cmd_sheet, "contact sheet PNG of a video (to look at the result)")
    sp.add_argument("file")
    sp.add_argument("-o", "--output")
    sp.add_argument("--count", type=int, default=6)
    sp = sub("frame", cmd_frame, "export one frame as PNG")
    sp.add_argument("file")
    sp.add_argument("time")
    sp.add_argument("-o", "--output")
    sp = sub("render", cmd_render, "render a project JSON file")
    sp.add_argument("project")
    sp.add_argument("-o", "--output")
    sp.add_argument("--preset", help="override output preset (e.g. square, feed-4x5, youtube)")
    sp.add_argument("--preview", action="store_true", help="fast low-resolution draft")
    sp.add_argument("--keep-temp", action="store_true")
    sp = sub("validate", cmd_validate, "check a project file without rendering")
    sp.add_argument("project")
    sp = sub("transcribe", cmd_transcribe, "speech to text with word timings (words.json + .srt)")
    sp.add_argument("file")
    sp.add_argument("-o", "--output", help="words file (.words.json added if missing); the .srt goes next to it")
    sp.add_argument("--language", help="e.g. pt, en, es (auto if omitted)")
    sp.add_argument("--model", default="small", help="tiny, base, small, medium, large-v3-turbo")
    sp.add_argument("--engine")
    sp.add_argument("--prompt", help="names/jargon to help spelling")
    sp = sub("captions", cmd_captions, "add animated captions to a video")
    sp.add_argument("file")
    sp.add_argument("--style", default="bold-pop")
    sp.add_argument("--words", help="existing words.json / .srt / .vtt instead of transcribing")
    sp.add_argument("--language")
    sp.add_argument("--model", default="small")
    sp.add_argument("--max-words", type=int)
    sp.add_argument("--params", help="JSON style overrides, e.g. '{\"active_color\":\"#00ff88\"}'")
    sp.add_argument("--remove-fillers", action="store_true")
    sp.add_argument("--keep-audio", action="store_true", help="do not loudness-normalize")
    sp.add_argument("--preset")
    sp.add_argument("-o", "--output")
    sp = sub("motion", cmd_motion, "render a motion-graphics template (optionally over a video)")
    sp.add_argument("template")
    sp.add_argument("--params", help="JSON or @file.json")
    sp.add_argument("--duration", type=float)
    sp.add_argument("--preset")
    sp.add_argument("--size", help="WIDTHxHEIGHT")
    sp.add_argument("--over", help="video to composite the overlay onto")
    sp.add_argument("--start", type=float, default=0)
    sp.add_argument("--opaque", action="store_true")
    sp.add_argument("--still", type=float, help="only save a PNG of the frame at this time (instant layout check)")
    sp.add_argument("--brand", help="apply the saved brand: path to marca/MARCA.md, or 'auto' (this folder or the last saved)")
    sp.add_argument("--style", help="apply a style: an id (vstudio styles list) or JSON like '{\"id\":\"editorial\",\"accent\":\"#8A2B1D\"}'")
    sp.add_argument("-o", "--output")
    sp = sub("reframe", cmd_reframe, "convert to another aspect ratio (vertical, square...)")
    sp.add_argument("file")
    sp.add_argument("--preset", default="reels")
    sp.add_argument("--fit", default="blur", choices=["blur", "cover", "contain", "stretch"])
    sp.add_argument("--focus-x", type=float, default=0.5)
    sp.add_argument("--focus-y", type=float, default=0.5)
    sp.add_argument("-o", "--output")
    sp = sub("cut-silence", cmd_cut_silence, "remove pauses (jump cuts)")
    sp.add_argument("file")
    sp.add_argument("--threshold", type=float, default=-32, help="dB; lower = keeps quieter speech")
    sp.add_argument("--min-silence", type=float, default=0.45)
    sp.add_argument("--padding", type=float, default=0.12)
    sp.add_argument("--project-only", action="store_true", help="only write the project file (-o may be a .json path)")
    sp.add_argument("--tight", action="store_true", help="use word timings (transcribes) and cut every pause > --max-pause")
    sp.add_argument("--words", help="existing words.json of the source (implies tight mode, no transcription)")
    sp.add_argument("--max-pause", type=float, default=0.15, help="tight mode: longest pause kept (seconds)")
    sp.add_argument("--language")
    sp.add_argument("--model", default="small")
    sp.add_argument("-o", "--output")
    sp = sub("apply", cmd_apply, "apply a color look and/or effects to a whole video")
    sp.add_argument("file")
    sp.add_argument("--look")
    sp.add_argument("--strength", type=float, default=1.0)
    sp.add_argument("--effect", action="append", help="id, id@start-end or id@1-2:param=value (repeatable)")
    sp.add_argument("--preview", action="store_true")
    sp.add_argument("-o", "--output")
    sp = sub("audio-clean", cmd_audio_clean, "denoise, enhance voice and normalize loudness")
    sp.add_argument("file")
    sp.add_argument("--loudness", type=float, default=-14)
    sp.add_argument("--no-denoise", action="store_true")
    sp.add_argument("--no-enhance", action="store_true")
    sp.add_argument("-o", "--output")
    sp = sub("music", cmd_music, "add background music with automatic ducking under speech")
    sp.add_argument("file")
    sp.add_argument("music")
    sp.add_argument("--volume", type=float, default=0.18)
    sp.add_argument("--no-duck", action="store_true")
    sp.add_argument("--loudness", type=float, default=-14)
    sp.add_argument("-o", "--output")
    sp = sub("sfx", cmd_sfx, "generate a sound effect WAV (synthesized, royalty-free)")
    sp.add_argument("id")
    sp.add_argument("-o", "--output")
    sp = sub("trim", cmd_trim, "cut a section")
    sp.add_argument("file")
    sp.add_argument("start")
    sp.add_argument("end", nargs="?")
    sp.add_argument("-o", "--output")
    sp = sub("speed", cmd_speed, "speed up / slow down (with pitch-correct audio)")
    sp.add_argument("file")
    sp.add_argument("factor", type=float)
    sp.add_argument("-o", "--output")
    sp = sub("gif", cmd_gif, "make a high-quality GIF")
    sp.add_argument("file")
    sp.add_argument("--width", type=int, default=480)
    sp.add_argument("--fps", type=int, default=15)
    sp.add_argument("--start", default=0)
    sp.add_argument("--duration")
    sp.add_argument("-o", "--output")
    sp = sub("compress", cmd_compress, "fit a video into a file-size limit (MB)")
    sp.add_argument("file")
    sp.add_argument("mb", type=float)
    sp.add_argument("-o", "--output")
    sp = sub("concat", cmd_concat, "join videos of any size into one")
    sp.add_argument("files", nargs="+")
    sp.add_argument("-o", "--output", required=True)
    sp.add_argument("--preset", default="youtube")
    sp.add_argument("--fit", default="contain")
    sp = sub("beats", cmd_beats, "detect beats/onsets in music (to cut on the beat)")
    sp.add_argument("file")
    sp = sub("scenes", cmd_scenes, "detect scene changes (shot boundaries)")
    sp.add_argument("file")
    sp.add_argument("--threshold", type=float, default=0.3)
    sp = sub("silences", cmd_silences, "list speech segments (where people talk)")
    sp.add_argument("file")
    sp.add_argument("--threshold", type=float, default=-32)
    sp.add_argument("--min-silence", type=float, default=0.45)
    sp = sub("styles", cmd_styles, "art-direction styles: list, show, or board (user's video in every style)")
    sp.add_argument("action", choices=["list", "show", "board"])
    sp.add_argument("target", nargs="?", help="style id (show) or video file (board)")
    sp.add_argument("--at", type=float, help="board: which second of the video to show")
    sp.add_argument("--only", help="board: comma-separated style ids")
    sp.add_argument("--words", help="board: words.json to use real speech in the caption sample")
    sp.add_argument("-o", "--output")
    sp = sub("reference", cmd_reference, "analyze a reference video/image (pace, color) and suggest a style")
    sp.add_argument("file")
    sp.add_argument("--match", help="the user's footage: also compute a color grade that matches the reference")
    sp.add_argument("-o", "--output", help="with --match: save the look as JSON (use as project \"look\")")
    sp = sub("models", cmd_models, "download a whisper.cpp speech model")
    sp.add_argument("action", choices=["get"])
    sp.add_argument("size", nargs="?", default="small")
    sp = sub("fonts", cmd_fonts, "install free OFL fonts used by templates")
    sp.add_argument("action", choices=["install", "list"])
    sp.add_argument("--force", action="store_true")
    return p


def main(argv=None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    p = build_parser()
    a = p.parse_args(argv)
    if not getattr(a, "fn", None):
        p.print_help()
        return 0
    try:
        rc = a.fn(a)
        return int(rc or 0)
    except VSError as e:
        log(f"\nERROR: {e}")
        if e.hint:
            log(f"HINT:  {e.hint}")
        return 2
    except KeyboardInterrupt:
        log("cancelled")
        return 130
    except (OSError, ValueError, KeyError) as e:
        import os
        import traceback
        log(f"\nERROR: {type(e).__name__}: {e}")
        log("HINT:  Check file paths and the project file. Set VSTUDIO_DEBUG=1 for details; "
            "if it persists, report it with the output of `vstudio doctor`.")
        if os.environ.get("VSTUDIO_DEBUG"):
            traceback.print_exc()
        return 3
