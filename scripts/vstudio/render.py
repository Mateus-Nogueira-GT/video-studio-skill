"""Render a project file (JSON edit decision list) to a finished video.

Pipeline (each step is a plain ffmpeg call, so failures are easy to locate):
  1. normalize every clip to the canvas (size, fps, audio) + per-clip effects   -> seg_N.mkv
  2. join segments with cuts or xfade transitions                               -> joined.mkv
  3. (optional) transcribe the joined audio and render animated captions       -> captions.mov
  4. render motion-graphic overlays (HTML templates)                            -> overlay_N.mov
  5. final pass: color look, global effects, overlays, captions, music with
     ducking, sound effects, loudness normalization, platform encode           -> output.mp4
See references/project-format.md for the schema.
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

from . import ffmpeg as ff
from .browser import render_html
from .library import effect_graph, look_filter, sfx_file, transition_def
from .util import LIBRARY, VSError, get_item, load_json, merged_params, parse_time, step, workdir

MEDIA_EXT = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg", ".avif", ".mp4", ".webm", ".mov"}
AUDIO_FMT = "aresample=48000,aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo"


# --------------------------------------------------------------------------- helpers

def resolve_canvas(project: dict, preset_override: str | None = None, preview: bool = False) -> dict:
    out = project.get("output", {})
    preset_id = preset_override or out.get("preset") or project.get("canvas", {}).get("preset") or "reels"
    preset = get_item("presets", preset_id)
    canvas = {"width": preset["width"], "height": preset.get("height"), "fps": preset.get("fps", 30), "preset": preset}
    c = project.get("canvas", {})
    if not preset_override:
        canvas.update({k: c[k] for k in ("width", "height", "fps") if k in c})
    if canvas["height"] is None:
        canvas["height"] = round(canvas["width"] * 9 / 16 / 2) * 2
    canvas["background"] = c.get("background", "#000000")
    if preview:
        scale = 540 / min(canvas["width"], canvas["height"])
        canvas["width"] = int(canvas["width"] * scale) // 2 * 2
        canvas["height"] = int(canvas["height"] * scale) // 2 * 2
    return canvas


def _path(base: Path, p: str | None) -> str | None:
    if p is None:
        return None
    q = Path(p).expanduser()
    if not q.is_absolute():
        q = (base / q)
    if not q.exists():
        raise VSError(f"File not found: {q}", hint="Paths in the project file are relative to the project file itself.")
    return str(q.resolve())


def ff_color(c: str) -> str:
    """'#abc' / '#aabbcc' / 'red' -> a color string ffmpeg accepts."""
    c = str(c).strip()
    if c.startswith("#"):
        h = c[1:]
        if len(h) in (3, 4):
            h = "".join(ch * 2 for ch in h)
        return "0x" + h
    return c


def _atempo(speed: float) -> str:
    parts, s = [], speed
    while s > 2.0:
        parts.append("atempo=2.0")
        s /= 2.0
    while s < 0.5:
        parts.append("atempo=0.5")
        s /= 0.5
    parts.append(f"atempo={s:.6g}")
    return ",".join(parts)


def fit_filter(fit: str, W: int, H: int, bg: str = "black") -> str:
    """Filter chain (reads [vin], writes [vfit]) to place any footage on the W x H canvas."""
    if fit == "contain":
        return (f"[vin]scale={W}:{H}:force_original_aspect_ratio=decrease,"
                f"pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:color={bg}[vfit]")
    if fit == "stretch":
        return f"[vin]scale={W}:{H}[vfit]"
    if fit == "blur":
        return (f"[vin]split[fb][ff];[fb]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
                f"scale=iw/8:-2,gblur=sigma=12,scale={W}:{H},eq=brightness=-0.06:saturation=1.1[bgb];"
                f"[ff]scale={W}:{H}:force_original_aspect_ratio=decrease[fgb];[bgb][fgb]overlay=(W-w)/2:(H-h)/2[vfit]")
    # cover (default): fill the frame, crop the excess. focus_x/focus_y can move the crop.
    return f"[vin]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}:(iw-ow)*{{fx}}:(ih-oh)*{{fy}}[vfit]"


# --------------------------------------------------------------------------- step 1: clips

def render_template_clip(template: str, params: dict, duration: float, canvas: dict, out: Path, alpha: bool,
                         base: Path | None = None) -> Path:
    tdir = LIBRARY / "motion" / template
    if not (tdir / "index.html").exists():
        raise VSError(f"Unknown motion template '{template}'.", hint="Run `vstudio list motion`.")
    meta = load_json(tdir / "template.json")
    style = canvas.get("style")
    styled = {}
    if style:   # style colors/options fill the template's own params (the user's params still win)
        tparams = meta.get("params") or {}
        styled = scoped_params(style.get("template_params") or {}, template, tparams)
    require_webgl(meta)
    full = merged_params(meta, {**styled, **(params or {})})
    _resolve_assets(meta, full, base or Path.cwd())
    for k, v in list(full.items()):   # local media paths (images, logos) -> file:// URLs
        if v:
            full[k] = _to_url(v, base or Path.cwd())
    return render_html(tdir / "index.html", out, width=canvas["width"], height=canvas["height"], fps=canvas["fps"],
                       duration=duration, params=full, alpha=alpha, style=style)


def scoped_params(tp: dict, template: str, tparams: dict) -> dict:
    """Style/brand values for one template: plain keys where the template has that param, `template.param` keys
    only for that template (so e.g. the brand's call to action fills cta-end's button, not every `text`)."""
    out = {}
    for k, v in tp.items():
        if "." in k:
            t, _, k = k.partition(".")
            if t != template:
                continue
        if k in tparams and not (tparams[k].get("type") == "svg" and not str(v).lower().endswith(".svg")) \
                and not (v == "" and tparams[k].get("type") not in ("text", None)):
            out[k] = v
    for k, v in tp.items():          # scoped keys win over generic ones
        if k.startswith(template + ".") and k.split(".", 1)[1] in tparams:
            out[k.split(".", 1)[1]] = v
    return out


def require_webgl(meta: dict) -> None:
    if meta.get("requires_webgl"):
        from .browser import webgl_available
        if not webgl_available():
            raise VSError(f"The '{meta['id']}' animation needs 3D graphics (WebGL), which the browser on this computer "
                          "can't provide.", hint="Pick a 2D animation instead (vstudio list motion), or update Chrome/Edge "
                                                 "and graphics drivers, then run `vstudio doctor`.")


def _resolve_assets(meta: dict, params: dict, base: Path) -> None:
    """Icon names -> inline SVG markup; Lottie/SVG files -> their contents (with clear errors when missing)."""
    from .icons import svg
    for k, spec in (meta.get("params") or {}).items():
        t, v = spec.get("type"), params.get(k)
        if v in (None, "", []):
            continue
        if t == "icon":
            params[k] = svg(v, base)
        elif t == "svg":
            params[k] = svg(v if str(v).lower().endswith(".svg") else v, base)
        elif t == "lottie":
            p = Path(v) if Path(v).is_absolute() else base / v
            if not p.exists() and meta.get("id") and (LIBRARY / "motion" / meta["id"] / v).exists():
                p = LIBRARY / "motion" / meta["id"] / v          # bundled sample
            if not p.exists():
                raise VSError(f"Lottie file not found: {p}",
                              hint="Use a .json Lottie animation you own or that has a license allowing reuse.")
            try:
                params[k] = json.loads(p.read_text(encoding="utf-8"))
            except ValueError:
                raise VSError(f"{p.name} is not a Lottie .json file.",
                              hint="Export the animation as Lottie JSON (.lottie archives: unzip and use animations/*.json).")
        elif t == "list" and isinstance(v, list):
            params[k] = [{**it, "icon": svg(it["icon"], base)} if isinstance(it, dict) and it.get("icon") else it
                         for it in v]


def _to_url(v, base: Path):
    if isinstance(v, list):
        return [_to_url(x, base) for x in v]
    if isinstance(v, dict):
        return {k: _to_url(x, base) for k, x in v.items()}
    if isinstance(v, str) and v and Path(v).suffix.lower() in MEDIA_EXT and not v.startswith(("file:", "http:", "https:", "data:")):
        p = Path(v).expanduser()
        if not p.is_absolute():
            p = base / p
        if p.exists():
            return p.resolve().as_uri()
    return v


def normalize_clip(i: int, clip: dict, canvas: dict, base: Path, tmp: Path, tails: dict) -> tuple[Path, float]:
    W, H, fps = canvas["width"], canvas["height"], canvas["fps"]
    speed = float(clip.get("speed", 1) or 1)
    inputs: list[str] = []
    has_audio = False
    if "template" in clip:
        dur = parse_time(clip.get("duration", get_item_default_duration(clip["template"])))
        src = render_template_clip(clip["template"], clip.get("params", {}), dur, canvas, tmp / f"tpl_{i}", alpha=False,
                                   base=base)
        inputs = ["-i", str(Path(src).resolve())]
        length = dur
    elif "image" in clip:
        length = parse_time(clip.get("duration", 4))
        inputs = ["-loop", "1", "-framerate", str(fps), "-t", f"{length}", "-i", _path(base, clip["image"])]
    elif "color" in clip:
        length = parse_time(clip.get("duration", 2))
        inputs = ["-f", "lavfi", "-i", f"color=c={ff_color(clip['color'])}:s={W}x{H}:r={fps}:d={length}"]
    elif "src" in clip:
        src = _path(base, clip["src"])
        info = ff.probe(src)
        if not info["video"]:
            raise VSError(f"{src} has no video stream.")
        has_audio = info["audio"] is not None and not clip.get("mute")
        t_in = parse_time(clip.get("in", 0))
        t_out = parse_time(clip["out"]) if clip.get("out") is not None else info["duration"]
        t_out = min(t_out, info["duration"]) if info["duration"] else t_out
        if t_out <= t_in:
            raise VSError(f"Clip {i + 1}: 'out' ({t_out}) must be after 'in' ({t_in}).")
        inputs = ["-ss", f"{t_in:.3f}", "-t", f"{t_out - t_in:.3f}", "-i", str(Path(src).resolve())]
        length = (t_out - t_in) / speed
    else:
        raise VSError(f"Clip {i + 1} needs one of: src, image, color, template.")

    fit = clip.get("fit", "cover")
    fx, fy = clip.get("focus_x", 0.5), clip.get("focus_y", 0.5)
    parts = [f"[0:v]setpts=(PTS-STARTPTS)/{speed},fps={fps},format=yuv420p[vin]" if speed != 1
             else f"[0:v]setpts=PTS-STARTPTS,fps={fps},format=yuv420p[vin]",
             fit_filter(fit, W, H, ff_color(canvas.get("background", "black"))).replace("{fx}", str(fx)).replace("{fy}", str(fy))]
    last = "vfit"
    if clip.get("look"):
        lk = {"id": clip["look"]} if isinstance(clip["look"], str) else clip["look"]
        parts.append(f"[{last}]{look_filter(lk.get('grade') or lk['id'], float(lk.get('strength', 1.0)))}[vlook]")
        last = "vlook"
    if "image" in clip and clip.get("motion", "slow-zoom") != "none":
        clip.setdefault("effects", []).insert(0, {"id": clip.get("motion", "slow-zoom")})
    effects = list(clip.get("effects", []))
    effects += tails.get(i, [])
    for k, ef in enumerate(effects):
        ef = {"id": ef} if isinstance(ef, str) else ef
        nxt = f"e{k}"
        start = parse_time(ef["start"]) if ef.get("start") is not None else None
        end = parse_time(ef["end"]) if ef.get("end") is not None else None
        if ef.get("from_end") is not None:
            start, end = max(0.0, length - float(ef["from_end"])), length
        parts.append(effect_graph(ef["id"], ef.get("params"), W=W, H=H, fps=fps, start=start, end=end,
                                  clip_dur=length, in_label=last, out_label=nxt))
        last = nxt
    parts.append(f"[{last}]tpad=stop_mode=clone:stop_duration=2,setsar=1,format=yuv420p[vout]")
    vol = float(clip.get("volume", 1))
    if has_audio:
        a = f"[0:a]asetpts=PTS-STARTPTS,{AUDIO_FMT}"
        if speed != 1:
            a += "," + _atempo(speed)
        a += f",volume={vol},apad[aout]"
    else:
        a = f"anullsrc=r=48000:cl=stereo,{AUDIO_FMT}[aout]"
    parts.append(a)
    clip["_has_audio"] = has_audio
    out = tmp / f"seg_{i:03d}.mkv"
    ff.run([*inputs, "-filter_complex", ";".join(parts), "-map", "[vout]", "-map", "[aout]", "-t", f"{length:.4f}",
            "-c:v", "libx264" if ff.has_encoder("libx264") else ff.best_h264_encoder(), "-crf", "14", "-preset", "veryfast",
            "-pix_fmt", "yuv420p", "-c:a", "pcm_s16le", "-r", str(fps), str(out)], cwd=_lut_dir())
    return out, length


def _lut_dir() -> Path:
    from .library import LUT_DIR
    LUT_DIR.mkdir(parents=True, exist_ok=True)
    return LUT_DIR


def get_item_default_duration(template: str) -> float:
    meta = load_json(LIBRARY / "motion" / template / "template.json")
    return float(meta.get("default_duration", 4))


# --------------------------------------------------------------------------- step 2: join

def join_segments(segs: list[tuple[Path, float]], transitions: list[dict | None], tmp: Path) -> tuple[Path, float, list]:
    """Returns joined file, its duration, and the timeline position of each transition (for SFX)."""
    out = tmp / "joined.mkv"
    if len(segs) == 1:
        return segs[0][0], segs[0][1], []
    inputs: list[str] = []
    for p, _ in segs:
        inputs += ["-i", str(p)]
    parts, marks = [], []
    # one common timebase, otherwise xfade refuses inputs coming out of a concat
    for k in range(len(segs)):
        parts.append(f"[{k}:v]settb=AVTB[i{k}]")
    vprev, aprev = "i0", "0:a"
    total = segs[0][1]
    for k in range(1, len(segs)):
        tr = transitions[k - 1]
        vo, ao = f"v{k}", f"a{k}"
        if not tr or tr["xfade"] == "none" or tr["duration"] <= 0:
            parts.append(f"[{vprev}][{aprev}][i{k}][{k}:a]concat=n=2:v=1:a=1[{vo}c][{ao}]")
            parts.append(f"[{vo}c]settb=AVTB[{vo}]")
            marks.append({"at": total, "transition": tr})
            total += segs[k][1]
        else:
            d = min(tr["duration"], segs[k - 1][1] * 0.45, segs[k][1] * 0.45)
            off = total - d
            if tr["xfade"] == "custom":
                xf = f"xfade=transition=custom:expr='{tr['expr']}':duration={d:.3f}:offset={off:.3f}"
            else:
                xf = f"xfade=transition={tr['xfade']}:duration={d:.3f}:offset={off:.3f}"
            if tr.get("_gl_clip"):   # shader transition rendered by the browser, laid over the overlap window
                inputs += ["-i", tr["_gl_clip"]]
                g = len(inputs) // 2 - 1
                parts.append(f"[{vprev}][i{k}]{xf}[{vo}x]")
                parts.append(f"[{g}:v]settb=AVTB,setpts=PTS-STARTPTS+{off:.6f}/TB[g{k}]")
                parts.append(f"[{vo}x][g{k}]overlay=eof_action=pass:enable='between(t,{off:.6f},{off + d - 0.5 / 1000:.6f})'[{vo}]")
            else:
                parts.append(f"[{vprev}][i{k}]{xf}[{vo}]")
            parts.append(f"[{aprev}][{k}:a]acrossfade=d={d:.3f}:c1=tri:c2=tri[{ao}]")
            marks.append({"at": off + d / 2, "transition": tr})
            total += segs[k][1] - d
        vprev, aprev = vo, ao
    ff.run([*inputs, "-filter_complex", ";".join(parts), "-map", f"[{vprev}]", "-map", f"[{aprev}]",
            "-c:v", "libx264" if ff.has_encoder("libx264") else ff.best_h264_encoder(), "-crf", "14", "-preset", "veryfast",
            "-pix_fmt", "yuv420p", "-c:a", "pcm_s16le", str(out)])
    return out, total, marks


# --------------------------------------------------------------------------- main entry

def render_project(project_path: str | Path, output: str | None = None, preset: str | None = None,
                   preview: bool = False, keep_temp: bool = False) -> Path:
    project_path = Path(project_path).resolve()
    from .validate import validate_project
    problems, _ = validate_project(project_path)
    if problems:
        raise VSError("The project file has problems:\n  - " + "\n  - ".join(problems),
                      hint="Fix them (names are listed with `vstudio show <kind> <id>`), then render again.")
    project = load_json(project_path)
    base = project_path.parent
    if project.get("brand"):
        from .brand import apply_to_project
        project = apply_to_project(project, base)
        from .brand import load as _lb
        _bp = project["style"].get("_brand_path", "")
        step(f"brand: {_lb(_bp).get('name', '?')} ({_bp})")
    canvas = resolve_canvas(project, preset, preview)
    W, H, fps = canvas["width"], canvas["height"], canvas["fps"]
    if project.get("style"):
        from .styles import apply_style
        project, canvas["style"] = apply_style(project, W, H)
        step(f"style: {canvas['style']['name']}")
    out_path = Path(output or project.get("output", {}).get("path") or project_path.with_suffix(".mp4"))
    if not out_path.is_absolute():
        out_path = (base / out_path)
    if preview and not output:   # drafts never overwrite the final file
        out_path = out_path.with_name(out_path.stem + ".preview" + out_path.suffix)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    container = canvas["preset"].get("container")
    gif_target = None
    if container == "gif":
        gif_target, out_path = out_path.with_suffix(".gif"), out_path.with_suffix(".tmp.mp4")
        canvas["preset"] = {**canvas["preset"], "codec": "h264"}
    elif container == "mov":
        out_path = out_path.with_suffix(".mov")
    clips = project.get("clips") or []
    if not clips:
        raise VSError("The project has no clips.")
    tmp = workdir("render-")
    step(f"canvas {W}x{H} @ {fps} fps, {len(clips)} clip(s)")
    try:
        # transitions -> per-clip tail/head effects
        transitions: list[dict | None] = []
        tails: dict[int, list] = {}
        for i, c in enumerate(clips[:-1]):
            tr = c.get("transition") or project.get("default_transition")
            if isinstance(tr, str):
                tr = {"id": tr}
            if tr and canvas.get("style") and tr.get("id") in ("soft", "chapter", "default"):
                st = canvas["style"]["transitions"]
                tr = {**tr, "id": st[tr["id"]]}
                tr.setdefault("duration", st.get("duration", 0.6))
            if tr and tr.get("id", "cut") != "cut":
                d = transition_def(tr["id"])
                dur = float(tr.get("duration", d["duration"]))
                tdef = {**d, "duration": dur}
                transitions.append(tdef)
                for ef in d.get("a_tail", []):
                    tails.setdefault(i, []).append({**ef, "from_end": dur})
                for ef in d.get("b_head", []):
                    tails.setdefault(i + 1, []).append({**ef, "start": 0, "end": dur})
            else:
                transitions.append(None)
        segs = []
        for i, c in enumerate(clips):
            step(f"clip {i + 1}/{len(clips)}")
            segs.append(normalize_clip(i, c, canvas, base, tmp, tails))
        from .gltransition import prepare
        transitions = prepare(segs, transitions, canvas, tmp)
        step("joining clips" + (" with transitions" if any(transitions) else ""))
        joined, total, marks = join_segments(segs, transitions, tmp)
        step(f"timeline length {total:.2f}s")
        project["_any_clip_audio"] = any(c.get("_has_audio") for c in clips)
        final_pass(project, base, canvas, joined, total, marks, tmp, out_path, preview)
        if gif_target:
            from .ops import to_gif
            to_gif(str(out_path), str(gif_target), width=canvas["width"], fps=int(canvas["fps"]))
            out_path.unlink()
            out_path = gif_target
        step(f"done -> {out_path}")
        return out_path
    finally:
        if keep_temp:
            step(f"temporary files kept in {tmp}")
        else:
            shutil.rmtree(tmp, ignore_errors=True)


def final_pass(project: dict, base: Path, canvas: dict, joined: Path, total: float, marks: list, tmp: Path,
               out_path: Path, preview: bool) -> None:
    from .captions import render_captions_overlay   # local import: optional feature
    W, H, fps = canvas["width"], canvas["height"], canvas["fps"]
    preset = canvas["preset"]
    inputs = ["-i", str(joined)]
    n_in = 1
    vparts: list[str] = []
    cur = "0:v"

    def add_chain(chain: str):
        nonlocal cur
        lbl = f"c{len(vparts)}"
        vparts.append(f"[{cur}]{chain}[{lbl}]")
        cur = lbl

    look = project.get("look")
    if look:
        look = {"id": look} if isinstance(look, str) else look
        add_chain(look_filter(look.get("grade") or look["id"], float(look.get("strength", 1.0))))
    for k, ef in enumerate(project.get("effects", [])):
        ef = {"id": ef} if isinstance(ef, str) else ef
        lbl = f"g{k}"
        vparts.append(effect_graph(ef["id"], ef.get("params"), W=W, H=H, fps=fps,
                                   start=parse_time(ef["start"]) if ef.get("start") is not None else None,
                                   end=parse_time(ef["end"]) if ef.get("end") is not None else None,
                                   clip_dur=total, in_label=cur, out_label=lbl))
        cur = lbl

    # overlays (motion templates, images, videos)
    for k, ov in enumerate(project.get("overlays", [])):
        start = parse_time(ov.get("start", 0))
        dur = parse_time(ov["duration"]) if ov.get("duration") is not None else (
            parse_time(ov["end"]) - start if ov.get("end") is not None else None)
        if "template" in ov:
            dur = dur or get_item_default_duration(ov["template"])
            src = render_template_clip(ov["template"], ov.get("params", {}), dur, canvas, tmp / f"ov_{k}", alpha=True,
                                       base=base)
            inputs += ["-i", str(src)]
            prep = f"[{n_in}:v]setpts=PTS-STARTPTS+{start:.3f}/TB,format=yuva420p[ov{k}]"
            pos = "0:0"
        else:
            if "image" in ov:
                dur = dur or (total - start)
                inputs += ["-loop", "1", "-framerate", str(fps), "-t", f"{dur:.3f}", "-i", _path(base, ov["image"])]
            elif "video" in ov:
                inputs += ["-i", _path(base, ov["video"])]
                dur = dur or (total - start)
            else:
                raise VSError(f"Overlay {k + 1} needs template, image or video.")
            width = ov.get("width", 0.25)
            wpx = int(W * width) if width <= 1 else int(width)
            opacity = float(ov.get("opacity", 1))
            prep = (f"[{n_in}:v]setpts=PTS-STARTPTS+{start:.3f}/TB,scale={wpx}:-2,format=yuva420p,"
                    f"colorchannelmixer=aa={opacity}[ov{k}]")
            pos = _position(ov.get("position", "top-right"), ov.get("margin", 0.04), W, H)
        n_in += 1
        vparts.append(prep)
        lbl = f"o{k}"
        vparts.append(f"[{cur}][ov{k}]overlay={pos}:eof_action=pass:enable='between(t,{start:.3f},{start + dur:.3f})'[{lbl}]")
        cur = lbl

    # captions
    cap = project.get("captions")
    words_out = None
    if cap:
        cap = dict({"style": cap} if isinstance(cap, str) else cap)
        if cap.get("avoid_overlays", True):
            cap["hide"] = list(cap.get("hide", [])) + _bottom_overlay_ranges(project)
        cap_video, words_out = render_captions_overlay(cap, base, joined, total, canvas, tmp)
        if cap_video:
            inputs += ["-i", str(cap_video)]
            vparts.append(f"[{n_in}:v]format=yuva420p[capv]")
            vparts.append(f"[{cur}][capv]overlay=0:0:eof_action=pass[capo]")
            cur = "capo"
            n_in += 1

    vparts.append(f"[{cur}]format=yuv420p[vfinal]")

    # ------------------------------------------------------------------ audio
    audio = project.get("audio", {})
    vtrack = audio.get("voice")
    if vtrack:   # a recorded narration laid over the timeline (faceless videos): part of the voice bus, ducks music
        vtrack = {"src": vtrack} if isinstance(vtrack, str) else vtrack
        inputs += ["-i", _path(base, vtrack["src"])]
        vstart = parse_time(vtrack.get("start", 0))
        aparts = [f"[0:a]{AUDIO_FMT}[clipa]",
                  f"[{n_in}:a]{AUDIO_FMT},volume={float(vtrack.get('volume', 1))}"
                  + (f",adelay={int(vstart * 1000)}:all=1" if vstart else "") + "[narr]",
                  "[clipa][narr]amix=inputs=2:duration=first:normalize=0[voice0]"]
        n_in += 1
    else:
        aparts = [f"[0:a]{AUDIO_FMT}[voice0]"]
    voice = "voice0"
    if audio.get("denoise"):
        aparts.append(f"[{voice}]highpass=f=70,afftdn=nf=-25:tn=1[voice1]")
        voice = "voice1"
    if audio.get("enhance_voice"):
        aparts.append(f"[{voice}]highpass=f=80,equalizer=f=3000:t=q:w=1.2:g=3,equalizer=f=250:t=q:w=1:g=-2,"
                      f"acompressor=threshold=-20dB:ratio=3:attack=10:release=200:makeup=2[voice2]")
        voice = "voice2"
    mix = [voice]
    music = audio.get("music")
    if music:
        music = {"src": music} if isinstance(music, str) else music
        inputs += ["-stream_loop", "-1", "-i", _path(base, music["src"])]
        mvol = float(music.get("volume", 0.18))
        fi, fo = float(music.get("fade_in", 1.0)), float(music.get("fade_out", 2.0))
        mstart = parse_time(music.get("start", 0))
        chain = (f"[{n_in}:a]{AUDIO_FMT},atrim=0:{max(0.1, total - mstart):.3f},asetpts=PTS-STARTPTS,volume={mvol},"
                 f"afade=t=in:d={fi},afade=t=out:st={max(0, total - mstart - fo):.3f}:d={fo}")
        if mstart:
            chain += f",adelay={int(mstart * 1000)}:all=1"
        n_in += 1
        if music.get("duck", True):
            aparts.append(f"[{voice}]asplit[vmain][vside]")
            aparts.append(chain + "[mus]")
            aparts.append("[mus][vside]sidechaincompress=threshold=0.02:ratio=8:attack=30:release=500:makeup=1[musd]")
            mix = ["vmain", "musd"]
        else:
            aparts.append(chain + "[musd]")
            mix = [voice, "musd"]
    sfx_list = list(audio.get("sfx", []))
    if audio.get("auto_transition_sfx", project.get("auto_transition_sfx", False)):
        for m in marks:
            tr = m.get("transition")
            if tr and tr.get("suggested_sfx"):
                sfx_list.append({"id": tr["suggested_sfx"], "at": max(0, m["at"] - 0.15), "volume": 0.6})
    for k, s in enumerate(sfx_list):
        s = {"id": s} if isinstance(s, str) else s
        path = sfx_file(s["id"]) if not s.get("src") else Path(_path(base, s["src"]))
        inputs += ["-i", str(path)]
        at = parse_time(s.get("at", 0))
        aparts.append(f"[{n_in}:a]{AUDIO_FMT},volume={float(s.get('volume', 0.8))},adelay={int(at * 1000)}:all=1[sfx{k}]")
        mix.append(f"sfx{k}")
        n_in += 1
    if len(mix) > 1:
        aparts.append("".join(f"[{m}]" for m in mix) + f"amix=inputs={len(mix)}:normalize=0:duration=first[amixed]")
        alast = "amixed"
    else:
        alast = mix[0]
    target = float(audio.get("loudness", preset.get("loudness", -14)))
    has_sound = bool(music or sfx_list or vtrack) or (project.get("_any_clip_audio") and not _is_silent(joined))
    if audio.get("normalize", True) and has_sound:
        aparts.append(f"[{alast}]loudnorm=I={target}:TP=-1.5:LRA=11,{AUDIO_FMT}[afinal]")
    else:
        aparts.append(f"[{alast}]alimiter=limit=0.95[afinal]")

    # ------------------------------------------------------------------ encode
    codec = preset.get("codec", "h264")
    if codec == "prores":
        venc = ["-c:v", "prores_ks", "-profile:v", "3", "-pix_fmt", "yuv422p10le"]
        aenc = ["-c:a", "pcm_s16le"]
    else:
        venc = ff.h264_args(crf=int(preset.get("crf", 20)) + (6 if preview else 0),
                            preset="veryfast" if preview else preset.get("encoder_preset", "medium"),
                            bitrate=preset.get("maxrate"))
        venc += ["-profile:v", "high"] if ff.best_h264_encoder() == "libx264" else []
        aenc = ["-c:a", "aac", "-b:a", preset.get("audio_bitrate", "192k")]
    graph = ";".join(vparts + aparts)
    step("final render (color, overlays, captions, audio mix, encode)")
    from .library import LUT_DIR
    LUT_DIR.mkdir(parents=True, exist_ok=True)
    ff.run([*inputs, "-filter_complex", graph, "-map", "[vfinal]", "-map", "[afinal]", "-t", f"{total:.3f}",
            *venc, *aenc, "-r", str(fps), "-movflags", "+faststart", str(out_path.resolve())], cwd=LUT_DIR)
    if audio.get("normalize", True) and has_sound and codec != "prores":
        fix_loudness(out_path, target)
    if words_out:
        dst = out_path.with_suffix(".words.json")
        shutil.copy(words_out, dst)
        from .captions import words_to_srt
        words_to_srt(json.loads(Path(dst).read_text(encoding="utf-8")), out_path.with_suffix(".srt"))


def _bottom_overlay_ranges(project: dict) -> list[list[float]]:
    """Time ranges of overlays that sit in the lower part of the frame, where captions live."""
    out = []
    for ov in project.get("overlays", []):
        if "template" not in ov:
            continue
        meta = load_json(LIBRARY / "motion" / ov["template"] / "template.json")
        spec = (meta.get("params") or {}).get("position") or (meta.get("params") or {}).get("corner")
        pos = (ov.get("params") or {}).get("position") or (spec.get("default") if isinstance(spec, dict) else None)
        lower = meta.get("zone") == "bottom" or (meta.get("zone") != "edge" and isinstance(pos, str) and "bottom" in pos)
        if lower:
            start = parse_time(ov.get("start", 0))
            dur = parse_time(ov["duration"]) if ov.get("duration") is not None else get_item_default_duration(ov["template"])
            out.append([start, start + dur])
    return out


def _position(pos, margin: float, W: int, H: int) -> str:
    if isinstance(pos, dict):
        x, y = pos.get("x", 0.5), pos.get("y", 0.5)
        return f"x='{x}*W-w/2':y='{y}*H-h/2'" if x <= 1 and y <= 1 else f"x={x}:y={y}"
    m = int(min(W, H) * margin)
    table = {
        "top-left": f"{m}:{m}", "top-right": f"W-w-{m}:{m}", "bottom-left": f"{m}:H-h-{m}",
        "bottom-right": f"W-w-{m}:H-h-{m}", "center": "(W-w)/2:(H-h)/2", "top": f"(W-w)/2:{m}",
        "bottom": f"(W-w)/2:H-h-{m}",
    }
    if pos not in table:
        raise VSError(f"Unknown overlay position '{pos}'.", hint="Use " + ", ".join(table) + " or {x, y}.")
    return table[pos]


def _is_silent(path: Path) -> bool:
    import re
    txt = ff.run_analysis(["-i", str(path), "-vn", "-af", "volumedetect", "-f", "null", "-"])
    m = re.search(r"max_volume: (-?[\d.]+|-inf) dB", txt)
    return (not m) or m.group(1) == "-inf" or float(m.group(1)) < -70


def measure_loudness(path: str | Path) -> float | None:
    import re
    txt = ff.run_analysis(["-i", str(path), "-vn", "-af", "ebur128=framelog=quiet", "-f", "null", "-"])
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", txt)
    return float(m[-1]) if m else None


def fix_loudness(path: Path, target: float, tolerance: float = 1.0) -> None:
    """Single-pass loudnorm undershoots on short videos; correct the gain precisely afterwards."""
    measured = measure_loudness(path)
    if measured is None or measured < -60 or abs(measured - target) <= tolerance:
        return
    gain = target - measured
    tmp = path.with_name(path.stem + ".loudfix" + path.suffix)
    ff.run(["-i", str(path), "-map", "0", "-c:v", "copy", "-af", f"volume={gain:.2f}dB,alimiter=limit=0.89:level=false",
            "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(tmp)])
    tmp.replace(path)
    step(f"loudness corrected {measured:.1f} -> ~{target:.0f} LUFS")
