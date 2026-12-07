"""Developer helper: render one motion template and save a contact sheet for visual QA.

    python tests/render_template.py lower-third --size 1080x1920 --duration 5 --params '{"title":"Ana"}'

Writes <out>/<id>-<w>x<h>.mov|mp4 and <out>/<id>-<w>x<h>-sheet.png (6 frames over a test pattern).
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from vstudio.browser import render_html  # noqa: E402
from vstudio.ffmpeg import ffmpeg_bin  # noqa: E402
from vstudio.util import LIBRARY, load_json  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("id")
    ap.add_argument("--size", default="1080x1920")
    ap.add_argument("--duration", type=float)
    ap.add_argument("--fps", type=float, default=30)
    ap.add_argument("--params", default="{}")
    ap.add_argument("--style", help="apply a style (library/styles): fonts, colors, tokens")
    ap.add_argument("--still", type=float, help="only a PNG at this time (fast)")
    ap.add_argument("--out", default=str(Path.home() / ".video-studio-skill" / "dev"))
    a = ap.parse_args()
    tdir = LIBRARY / "motion" / a.id
    meta = load_json(tdir / "template.json")
    params = {k: v.get("default") for k, v in meta.get("params", {}).items()}
    style = None
    if a.style:
        from vstudio.styles import resolve
        from vstudio.fonts import ensure
        style = resolve(a.style)
        ensure([f for f in style["fonts"].values() if f])
        from vstudio.render import scoped_params
        params.update(scoped_params(style.get("template_params", {}), a.id, meta.get("params", {})))
    params.update(json.loads(a.params))
    from vstudio.render import _resolve_assets, _to_url
    _resolve_assets(meta, params, Path.cwd())
    params = _to_url(params, Path.cwd())
    w, h = map(int, a.size.lower().split("x"))
    dur = a.duration or meta.get("default_duration", 5)
    alpha = meta.get("kind") == "overlay"
    out = Path(a.out) / f"{a.id}-{w}x{h}" if not a.style else Path(a.out) / f"{a.id}-{w}x{h}-{a.style}"
    if a.still is not None:
        from vstudio.browser import screenshot_html
        png = screenshot_html(tdir / "index.html", str(out) + f"-{a.still:g}s.png", width=w, height=h, t=a.still,
                              params=params, duration=dur, alpha=False, style=style,
                              background={"r": 92, "g": 98, "b": 106, "a": 1} if alpha else None)
        print(json.dumps({"still": str(png)}))
        return
    video = render_html(tdir / "index.html", out, width=w, height=h, fps=a.fps, duration=dur, params=params, alpha=alpha,
                        style=style)
    n = round(dur * a.fps)
    picks = [int(n * k / 6) for k in range(6)]
    sel = "+".join(f"eq(n\\,{p})" for p in picks)
    sheet = Path(str(out) + "-sheet.png")
    tile_w = 360 if h >= w else 480
    if alpha:
        fc = f"[0][1]overlay=shortest=1,select='{sel}',scale={tile_w}:-1,tile=6x1"
        cmd = [ffmpeg_bin(), "-v", "error", "-y", "-f", "lavfi", "-i", f"testsrc2=s={w}x{h}:r={a.fps}:d={dur}",
               "-i", str(video), "-filter_complex", fc, "-frames:v", "1", str(sheet)]
    else:
        cmd = [ffmpeg_bin(), "-v", "error", "-y", "-i", str(video), "-vf", f"select='{sel}',scale={tile_w}:-1,tile=6x1",
               "-frames:v", "1", str(sheet)]
    subprocess.run(cmd, check=True)
    print(json.dumps({"video": str(video), "sheet": str(sheet), "frames_at": [round(p / a.fps, 2) for p in picks]}))


if __name__ == "__main__":
    main()
