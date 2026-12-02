"""One-shot operations that don't need a project file."""
from __future__ import annotations

import json
import math
import re
import struct
from pathlib import Path

from . import ffmpeg as ff
from .library import effect_graph, look_filter, sfx_file
from .render import AUDIO_FMT, fit_filter
from .util import VSError, get_item, parse_time, step, workdir


def _out(path: str | None, src: str, suffix: str, ext: str | None = None) -> Path:
    if path:
        return Path(path)
    p = Path(src)
    return p.with_name(f"{p.stem}_{suffix}{ext or p.suffix or '.mp4'}")


def _venc(preview: bool = False) -> list[str]:
    return ff.h264_args(crf=26 if preview else 19, preset="veryfast" if preview else "medium") + ["-movflags", "+faststart"]


# --------------------------------------------------------------------------- inspection

def info(path: str) -> dict:
    d = ff.probe(path)
    v = d.get("video")
    if v:
        r = v["width"] / v["height"] if v["height"] else 0
        d["orientation"] = "vertical" if r < 0.8 else "horizontal" if r > 1.2 else "square"
    return d


def preview_sheet(path: str, out: str | None = None, count: int = 6, width: int = 360) -> Path:
    """Contact sheet of evenly spaced frames: lets the agent (and the user) SEE the result."""
    d = ff.probe(path)
    dur = d["duration"] or 1
    out_p = Path(out) if out else _out(None, path, "sheet", ".png")
    times = [dur * (k + 0.5) / count for k in range(count)]
    tmp = workdir("sheet-")
    frames = []
    for k, t in enumerate(times):
        f = tmp / f"f{k}.png"
        ff.run(["-ss", f"{t:.3f}", "-i", path, "-frames:v", "1", "-vf", f"scale={width}:-2", str(f)])
        frames.append(f)
    cols = count if count <= 4 else math.ceil(count / 2)   # always a full grid (no empty tiles)
    rows = math.ceil(count / cols)
    inputs = []
    for f in frames:
        inputs += ["-i", str(f)]
    labels = "".join(f"[{i}:v]" for i in range(len(frames)))
    layout = "|".join(_cell(i, cols) for i in range(len(frames)))
    graph = f"{labels}xstack=inputs={len(frames)}:layout={layout}:fill=black[o]" if len(frames) > 1 else "[0:v]null[o]"
    ff.run([*inputs, "-filter_complex", graph, "-map", "[o]", str(out_p)])
    step(f"sheet at {', '.join(f'{t:.1f}s' for t in times)} -> {out_p}")
    return out_p


def _cell(i: int, cols: int) -> str:
    c, r = i % cols, i // cols
    x = "+".join(["w0"] * c) or "0"
    y = "+".join(["h0"] * r) or "0"
    return f"{x}_{y}"


def frame(path: str, t, out: str | None = None) -> Path:
    out_p = Path(out) if out else _out(None, path, f"frame_{parse_time(t):.2f}", ".png")
    ff.run(["-ss", f"{parse_time(t):.3f}", "-i", path, "-frames:v", "1", str(out_p)])
    return out_p


# --------------------------------------------------------------------------- reframing / format

def reframe(src: str, preset: str = "reels", fit: str = "blur", out: str | None = None, focus_x: float = 0.5,
            focus_y: float = 0.5) -> Path:
    p = get_item("presets", preset)
    if not p.get("height") or p.get("container") in ("gif", "mov"):
        raise VSError(f"Preset '{preset}' is not a video frame size.",
                      hint="Use reels, square, feed-4x5, youtube, linkedin, x, web or whatsapp; for GIFs use `vstudio gif`.")
    W, H = p["width"], p["height"]
    out_p = _out(out, src, preset)
    graph = fit_filter(fit, W, H).replace("{fx}", str(focus_x)).replace("{fy}", str(focus_y))
    has_a = ff.probe(src)["audio"] is not None
    ff.run(["-i", src, "-filter_complex", f"[0:v]setsar=1[vin];{graph}", "-map", "[vfit]",
            *(["-map", "0:a", "-c:a", "aac", "-b:a", "192k"] if has_a else []), *_venc(), str(out_p)])
    return out_p


def trim(src: str, start, end=None, out: str | None = None) -> Path:
    s = parse_time(start)
    args = ["-ss", f"{s:.3f}", "-i", src]
    if end is not None:
        args += ["-t", f"{parse_time(end) - s:.3f}"]
    out_p = _out(out, src, "trim")
    ff.run([*args, *_venc(), "-c:a", "aac", "-b:a", "192k", str(out_p)])
    return out_p


def speed(src: str, factor: float, out: str | None = None) -> Path:
    from .render import _atempo
    out_p = _out(out, src, f"x{factor:g}")
    has_a = ff.probe(src)["audio"] is not None
    args = ["-i", src, "-filter:v", f"setpts=PTS/{factor}"]
    if has_a:
        args += ["-filter:a", _atempo(factor)]
    ff.run([*args, *_venc(), str(out_p)])
    return out_p


def to_gif(src: str, out: str | None = None, width: int = 480, fps: int = 15, start=0, duration=None) -> Path:
    out_p = _out(out, src, "gif", ".gif")
    args = ["-ss", f"{parse_time(start):.3f}"] + (["-t", f"{parse_time(duration):.3f}"] if duration else []) + ["-i", src]
    ff.run([*args, "-filter_complex", f"[0:v]fps={fps},scale={width}:-1:flags=lanczos,split[a][b];[a]palettegen=stats_mode=diff[p];"
            f"[b][p]paletteuse=dither=bayer:bayer_scale=4", "-loop", "0", str(out_p)])
    return out_p


def compress(src: str, target_mb: float, out: str | None = None) -> Path:
    """Two-pass encode to fit a size limit (e.g. WhatsApp 16 MB, email 25 MB)."""
    d = ff.probe(src)
    dur = d["duration"]
    audio_kbps = 96
    total_kbps = target_mb * 8192 / dur * 0.96
    v_kbps = int(total_kbps - audio_kbps)
    if v_kbps < 150:
        raise VSError(f"{target_mb} MB is too small for {dur:.0f}s of video.", hint="Trim the video or lower the resolution first.")
    out_p = _out(out, src, f"{target_mb:g}MB")
    if not ff.has_encoder("libx264"):
        ff.run(["-i", src, *ff.h264_args(bitrate=f"{v_kbps}k"), "-c:a", "aac", "-b:a", f"{audio_kbps}k", str(out_p)])
        return out_p
    tmp = workdir("2pass-")
    log = str(tmp / "pass")
    null = "NUL" if ff.platform_name() == "windows" else "/dev/null"
    ff.run(["-i", src, "-c:v", "libx264", "-b:v", f"{v_kbps}k", "-pass", "1", "-passlogfile", log, "-an", "-f", "mp4", null])
    ff.run(["-i", src, "-c:v", "libx264", "-b:v", f"{v_kbps}k", "-pass", "2", "-passlogfile", log, "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", f"{audio_kbps}k", "-movflags", "+faststart", str(out_p)])
    return out_p


def concat(files: list[str], out: str, preset: str = "youtube", fit: str = "contain") -> Path:
    """Join clips of different sizes into one video (no transitions; use a project file for transitions)."""
    from .render import render_project
    import tempfile
    proj = {"output": {"preset": preset, "path": str(Path(out).resolve())},
            "clips": [{"src": str(Path(f).resolve()), "fit": fit} for f in files]}
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
        json.dump(proj, fh)
    return render_project(fh.name)


# --------------------------------------------------------------------------- look & effects on a whole file

def apply(src: str, out: str | None = None, look: str | None = None, strength: float = 1.0,
          effects: list[str] | None = None, preview: bool = False) -> Path:
    d = ff.probe(src)
    v = d["video"]
    W, H, fps = v["width"] // 2 * 2, v["height"] // 2 * 2, v["fps"] or 30
    parts, cur = [f"[0:v]scale={W}:{H},setsar=1,format=yuv420p[s0]"], "s0"
    if look:
        parts.append(f"[{cur}]{look_filter(look, strength)}[lk]")
        cur = "lk"
    for k, spec in enumerate(effects or []):
        eid, params, start, end = _parse_effect_spec(spec)
        parts.append(effect_graph(eid, params, W=W, H=H, fps=fps, start=start, end=end, clip_dur=d["duration"],
                                  in_label=cur, out_label=f"x{k}"))
        cur = f"x{k}"
    parts.append(f"[{cur}]format=yuv420p[vout]")
    out_p = _out(out, src, "edit").resolve()
    from .library import LUT_DIR
    LUT_DIR.mkdir(parents=True, exist_ok=True)
    ff.run(["-i", str(Path(src).resolve()), "-filter_complex", ";".join(parts), "-map", "[vout]",
            *(["-map", "0:a", "-c:a", "aac", "-b:a", "192k"] if d["audio"] else []), *_venc(preview), str(out_p)],
           cwd=LUT_DIR)
    return out_p


def _parse_effect_spec(spec: str):
    """'punch-zoom@1.2-2.0:amount=0.25' -> (id, params, start, end)."""
    m = re.match(r"^([\w-]+)(?:@([\d.:]+)-([\d.:]+))?(?::(.*))?$", spec)
    if not m:
        raise VSError(f"Could not read effect '{spec}'.", hint="Format: id  or  id@start-end  or  id@1.2-2:amount=0.3,speed=2")
    eid, a, b, rest = m.groups()
    params = {}
    for kv in (rest or "").split(","):
        if "=" in kv:
            k, v = kv.split("=", 1)
            try:
                params[k] = float(v)
            except ValueError:
                params[k] = v
    return eid, params, (parse_time(a) if a else None), (parse_time(b) if b else None)


# --------------------------------------------------------------------------- audio

def silences(src: str, threshold_db: float = -32, min_silence: float = 0.45) -> list[tuple[float, float]]:
    txt = ff.run_analysis(["-i", src, "-vn", "-af", f"silencedetect=noise={threshold_db}dB:d={min_silence}", "-f", "null", "-"])
    starts = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", txt)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", txt)]
    dur = ff.probe(src)["duration"]
    if len(ends) < len(starts):
        ends.append(dur)
    return [(max(0.0, a), b) for a, b in zip(starts, ends)]


def speech_segments(src: str, threshold_db: float = -32, min_silence: float = 0.45, padding: float = 0.12,
                    min_keep: float = 0.25) -> list[tuple[float, float]]:
    dur = ff.probe(src)["duration"]
    keep, t = [], 0.0
    for a, b in silences(src, threshold_db, min_silence):
        if a - t > 0:
            keep.append((max(0.0, t - padding), min(dur, a + padding)))
        t = b
    if dur - t > 0:
        keep.append((max(0.0, t - padding), dur))
    merged = []
    for a, b in keep:
        if merged and a <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(b, merged[-1][1]))
        elif b - a >= min_keep:
            merged.append((a, b))
    return merged


def segments_from_words(words: list[dict], max_pause: float = 0.15, padding: float = 0.08,
                        duration: float | None = None) -> list[tuple[float, float]]:
    """Tight jump cuts: keep spoken words, remove every gap longer than max_pause."""
    segs: list[list[float]] = []
    for w in words:
        a, b = max(0.0, w["start"] - padding), w["end"] + padding
        if duration:
            b = min(b, duration)
        if segs and a - segs[-1][1] <= max_pause:
            segs[-1][1] = max(segs[-1][1], b)
        else:
            segs.append([a, b])
    return [(round(a, 3), round(b, 3)) for a, b in segs if b - a > 0.05]


def remap_words(words: list[dict], segs: list[tuple[float, float]]) -> list[dict]:
    """Move word timings from the source to the cut timeline (so captions need no re-transcription)."""
    out, offset = [], 0.0
    for a, b in segs:
        for w in words:
            mid = (w["start"] + w["end"]) / 2
            if a <= mid < b:
                out.append({"w": w["w"], "start": round(max(a, w["start"]) - a + offset, 3),
                            "end": round(min(b, w["end"]) - a + offset, 3)})
        offset += b - a
    return out


def cut_silence(src: str, out: str | None = None, threshold_db: float = -32, min_silence: float = 0.45,
                padding: float = 0.12, project_only: bool = False, tight: bool = False, words_file: str | None = None,
                max_pause: float = 0.15, language: str | None = None, model: str = "small") -> Path:
    """Remove pauses ("jump cuts"). Always writes an editable project file next to the output.

    Default mode uses audio level (fast, no transcription). tight=True (or words_file) uses word timestamps and
    removes every pause longer than max_pause — much snappier, and also writes the remapped words so captions
    on the cut video need no second transcription.
    """
    d = ff.probe(src)
    words = None
    if words_file:
        words = json.loads(Path(words_file).read_text(encoding="utf-8"))["words"]
    elif tight:
        from .transcribe import transcribe
        words = transcribe(src, language=language, model=model)["words"]
    if words:
        segs = segments_from_words(words, max_pause, min(padding, 0.1), d["duration"])
    else:
        segs = speech_segments(src, threshold_db, min_silence, padding)
    if not segs:
        raise VSError("No speech detected.", hint="Try a lower threshold (--threshold -40) or --tight.")
    before, after = d["duration"], sum(b - a for a, b in segs)
    step(f"keeping {len(segs)} speech segments: {before:.1f}s -> {after:.1f}s")
    if before - after < 0.5 and not words:
        step("  hardly any pauses found by audio level; for snappier cuts use --tight (word timings)")
    v = d["video"]
    if out and out.endswith(".json"):
        proj_path = Path(out)
        out_p = Path(out[:-5].replace(".project", "") + ".mp4")
    else:
        out_p = _out(out, src, "cut")
        proj_path = out_p.with_suffix(".project.json")
    vertical = v["height"] > v["width"]
    out_p.parent.mkdir(parents=True, exist_ok=True)
    proj_path.parent.mkdir(parents=True, exist_ok=True)
    proj = {"canvas": {"width": v["width"] // 2 * 2, "height": v["height"] // 2 * 2, "fps": v["fps"] or 30},
            "output": {"preset": "reels" if vertical else "youtube", "path": str(out_p.resolve())},
            "audio": {"normalize": True},
            "clips": [{"src": str(Path(src).resolve()), "in": a, "out": b} for a, b in segs]}
    if words:
        wpath = out_p.with_suffix(".words.json")
        wpath.write_text(json.dumps({"words": remap_words(words, segs)}, ensure_ascii=False, indent=1), encoding="utf-8")
        proj["note"] = (f"Captions: add \"captions\": {{\"style\": \"bold-pop\", \"source\": \"{wpath.name}\"}} "
                        "to reuse these word timings (already matched to the cut).")
        step(f"  word timings for the cut video: {wpath}")
    proj_path.parent.mkdir(parents=True, exist_ok=True)
    proj_path.write_text(json.dumps(proj, indent=2, ensure_ascii=False), encoding="utf-8")
    step(f"  editable project: {proj_path}")
    if project_only:
        return proj_path
    from .render import render_project
    return render_project(proj_path)


def clean_audio(src: str, out: str | None = None, denoise: bool = True, loudness: float = -14,
                enhance: bool = True) -> Path:
    chain = ["highpass=f=70"]
    if denoise:
        chain.append("afftdn=nf=-25:tn=1")
    if enhance:
        chain += ["equalizer=f=250:t=q:w=1:g=-2", "equalizer=f=3000:t=q:w=1.2:g=3",
                  "acompressor=threshold=-20dB:ratio=3:attack=10:release=200:makeup=2"]
    chain += [f"loudnorm=I={loudness}:TP=-1.5:LRA=11", AUDIO_FMT]
    d = ff.probe(src)
    out_p = _out(out, src, "clean")
    if d["video"]:
        ff.run(["-i", src, "-c:v", "copy", "-af", ",".join(chain), "-c:a", "aac", "-b:a", "192k", str(out_p)])
    else:
        ff.run(["-i", src, "-af", ",".join(chain), str(out_p)])
    return out_p


def add_music(src: str, music: str, out: str | None = None, volume: float = 0.18, duck: bool = True,
              loudness: float = -14) -> Path:
    d = ff.probe(src)
    dur = d["duration"]
    out_p = _out(out, src, "music")
    mus = (f"[1:a]{AUDIO_FMT},atrim=0:{dur:.3f},volume={volume},afade=t=in:d=1,"
           f"afade=t=out:st={max(0, dur - 2):.3f}:d=2")
    if d["audio"]:
        g = f"[0:a]{AUDIO_FMT},asplit[v][vs];{mus}[m];"
        g += "[m][vs]sidechaincompress=threshold=0.02:ratio=8:attack=30:release=500[md];" if duck else "[m]anull[md];"
        g += f"[v][md]amix=inputs=2:normalize=0:duration=first,loudnorm=I={loudness}:TP=-1.5[a]"
    else:
        g = f"{mus},loudnorm=I={loudness}:TP=-1.5[a]"
    ff.run(["-i", src, "-stream_loop", "-1", "-i", music, "-filter_complex", g, "-map", "0:v", "-map", "[a]",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{dur:.3f}", str(out_p)])
    return out_p


def make_sfx(sfx_id: str, out: str | None = None) -> Path:
    import shutil
    p = sfx_file(sfx_id)
    if out:
        shutil.copy(p, out)
        return Path(out)
    return p


def beats(src: str, min_gap: float = 0.25) -> dict:
    """Simple onset/beat detection (energy flux on the low band). Good enough to cut on the beat."""
    tmp = workdir("beats-")
    raw = tmp / "a.raw"
    sr = 11025
    ff.run(["-i", src, "-vn", "-ac", "1", "-ar", str(sr), "-af", "lowpass=f=180", "-f", "s16le", str(raw)])
    data = raw.read_bytes()
    n = len(data) // 2
    samples = struct.unpack(f"<{n}h", data[: n * 2])
    hop = 256
    energies = []
    for i in range(0, n - hop, hop):
        s = samples[i:i + hop]
        energies.append(sum(x * x for x in s) / hop)
    flux = [max(0.0, energies[i] - energies[i - 1]) for i in range(1, len(energies))]
    win = int(1.0 * sr / hop)
    onsets, last = [], -10.0
    for i in range(len(flux)):
        lo, hi = max(0, i - win), min(len(flux), i + win)
        local = sorted(flux[lo:hi])
        thr = local[int(len(local) * 0.92)] if local else 0
        if flux[i] > thr and flux[i] > 0 and flux[i] == max(flux[max(0, i - 3):i + 4]):
            t = (i + 1) * hop / sr
            if t - last >= min_gap:
                onsets.append(round(t, 3))
                last = t
    bpm = None
    if len(onsets) > 4:
        gaps = sorted(b - a for a, b in zip(onsets, onsets[1:]))
        med = gaps[len(gaps) // 2]
        if med > 0:
            bpm = round(60 / med, 1)
            while bpm < 70:
                bpm *= 2
            while bpm > 180:
                bpm /= 2
    return {"onsets": onsets, "bpm_estimate": bpm, "count": len(onsets)}


def scenes(src: str, threshold: float = 0.3) -> list[float]:
    txt = ff.run_analysis(["-i", src, "-an", "-vf", f"select='gt(scene,{threshold})',showinfo", "-f", "null", "-"])
    return [round(float(x), 3) for x in re.findall(r"pts_time:([\d.]+)", txt)]
