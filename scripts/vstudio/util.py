"""Shared helpers: paths, errors, logging, JSON, time parsing."""
from __future__ import annotations

import json
import os
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]          # repository / skill root
LIBRARY = ROOT / "library"
CACHE = Path(os.environ.get("VSTUDIO_HOME", Path.home() / ".video-studio-skill"))


class VSError(Exception):
    """An error with a plain-language hint for the user."""

    def __init__(self, message: str, hint: str | None = None):
        super().__init__(message)
        self.hint = hint


def log(msg: str) -> None:
    print(msg, file=sys.stderr, flush=True)


def step(msg: str) -> None:
    log(f"[vstudio] {msg}")


def load_json(path: str | Path) -> dict:
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def dump_json(data, path: str | Path) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2, ensure_ascii=False)
        fh.write("\n")


def workdir(prefix: str = "vstudio-") -> Path:
    base = CACHE / "tmp"
    base.mkdir(parents=True, exist_ok=True)
    return Path(tempfile.mkdtemp(prefix=prefix, dir=base))


_TIME = re.compile(r"^(?:(\d+):)?(?:(\d+):)?(\d+(?:\.\d+)?)$")


def parse_time(value) -> float:
    """Accepts 12, 12.5, "12.5", "1:02.5", "01:02:03.5", "12s", "1500ms"."""
    if value is None:
        return 0.0
    if isinstance(value, (int, float)):
        return float(value)
    s = str(value).strip().lower()
    if s.endswith("ms"):
        return float(s[:-2]) / 1000
    if s.endswith("s"):
        s = s[:-1]
    m = _TIME.match(s)
    if not m:
        raise VSError(f"Could not understand the time value '{value}'.", hint="Use seconds (12.5) or mm:ss (1:02.5).")
    a, b, c = m.groups()
    if a is not None and b is not None:
        return int(a) * 3600 + int(b) * 60 + float(c)
    if a is not None:
        return int(a) * 60 + float(c)
    return float(c)


def fmt_time(t: float) -> str:
    m, s = divmod(max(t, 0), 60)
    return f"{int(m)}:{s:05.2f}"


def hex_to_rgb(color: str) -> tuple[int, int, int]:
    c = color.lstrip("#")
    if len(c) == 3:
        c = "".join(ch * 2 for ch in c)
    return int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)


def library_items(kind: str) -> dict[str, dict]:
    """Load every JSON definition in library/<kind>/ keyed by id."""
    items: dict[str, dict] = {}
    folder = LIBRARY / kind
    for p in sorted(folder.glob("*.json")):
        data = load_json(p)
        data.setdefault("id", p.stem)
        data["_path"] = str(p)
        items[data["id"]] = data
    return items


def get_item(kind: str, item_id: str) -> dict:
    items = library_items(kind)
    if item_id not in items:
        close = [k for k in items if item_id.split("-")[0] in k][:5]
        raise VSError(f"Unknown {kind[:-1] if kind.endswith('s') else kind} '{item_id}'.",
                      hint=f"Run `vstudio list {kind}` to see options." + (f" Did you mean: {', '.join(close)}?" if close else ""))
    return items[item_id]


def fill_template(template: str, params: dict) -> str:
    """Replace {name} placeholders; leaves ffmpeg's own braces alone when not a known param."""
    def rep(m):
        key = m.group(1)
        return str(params[key]) if key in params else m.group(0)
    return re.sub(r"\{([a-zA-Z_][a-zA-Z0-9_]*)\}", rep, template)


def merged_params(defn: dict, overrides: dict | None) -> dict:
    params = {k: v.get("default") if isinstance(v, dict) else v for k, v in (defn.get("params") or {}).items()}
    params.update({k: v for k, v in (overrides or {}).items() if v is not None})
    return params
