#!/usr/bin/env python3
"""Validate catalog/tools.json and render catalog/TOOLS.md.

Usage:
    python3 scripts/build_catalog.py                 # validate + write catalog/TOOLS.md
    python3 scripts/build_catalog.py --check         # validate only
    python3 scripts/build_catalog.py --verify        # refresh GitHub data, report drift (no file changes)
    python3 scripts/build_catalog.py --verify --limit 5
    python3 scripts/build_catalog.py --verify --write   # also write refreshed fields back to tools.json

--verify uses the GitHub REST API (stdlib urllib). Set GITHUB_TOKEN for 5,000 requests/hour;
without it the script runs unauthenticated (60/hour) and backs off politely on rate limits.
Standard library only, Python 3.9+.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from collections import Counter, OrderedDict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "catalog" / "tools.json"
OUTPUT = ROOT / "catalog" / "TOOLS.md"

# --------------------------------------------------------------------------- schema

CATEGORIES = OrderedDict([
    ("editing-engine", ("Editing engines and ffmpeg wrappers",
        "Libraries, CLIs and timeline formats that cut, join and composite real footage. The skill's own engine is raw ffmpeg; these help when a graph gets complex or a timeline must round-trip to an NLE.")),
    ("programmatic-video", ("Programmatic video engines",
        "Code-to-video renderers (HTML, React, canvas, SVG). Mostly reference: the skill renders overlays with headless Chrome and composites with ffmpeg.")),
    ("ai-editing", ("AI editing, clipping and reframing",
        "Transcript-driven editing, auto-shorts, highlight detection and 16:9 to 9:16 reframing tools.")),
    ("agent-skill-mcp", ("Agent skills and MCP servers for video",
        "Other SKILL.md packages and MCP servers for video: prior art to learn from, or bridges to desktop NLEs.")),
    ("motion-animation", ("Motion and animation libraries",
        "Tweens, timelines, easings, morphs and particles. Prefer pure functions of time (seekable) so frames can be captured deterministically.")),
    ("2d-3d", ("2D and 3D animation",
        "Explainer engines, WebGL/three.js scenes and desktop 2D/3D tools that can render from the command line.")),
    ("lottie-rive", ("Lottie and Rive",
        "Players, renderers, editors and converters for Lottie/dotLottie and Rive vector animations.")),
    ("vfx-shaders", ("VFX and shaders",
        "Glitch, CRT, grain, datamosh, blend modes and shader runners. Shader code is usually ported into ffmpeg filters, not run as-is.")),
    ("transitions", ("Transitions",
        "Transition collections and runtimes, including ffmpeg `xfade` expression ports.")),
    ("typography-text", ("Typography and kinetic text",
        "Text splitting, typewriter, handwriting and 3D text for animated titles.")),
    ("captions-transcription", ("Captions and transcription",
        "Speech-to-text with word timestamps, forced alignment, subtitle files (ASS/SRT) and caption styling.")),
    ("audio-processing", ("Audio processing",
        "Denoise, enhancement, stem separation, loudness, beat detection and silence/voice-activity detection.")),
    ("sfx-music", ("Sound effects and music",
        "Procedural SFX generators, CC0 sound packs, music matching and local music generation.")),
    ("voice-tts", ("Voice and TTS",
        "Local and hosted text-to-speech and dubbing. Watch the weight licences: several models are non-commercial.")),
    ("color-grading", ("Color grading",
        "LUT generators and packs, HDR to SDR tonemapping, colour matching and colour-management references.")),
    ("encoding-export", ("Encoding and export",
        "ffmpeg binaries and builds, quality-targeted and size-targeted encoders, progress reporting and recipe books.")),
    ("quality-metrics", ("Quality metrics",
        "VMAF/SSIM/PSNR and bitrate statistics so the agent can check its own exports.")),
    ("templates-components", ("Templates and components",
        "Ready overlay blocks, lower thirds, charts and broadcast-graphics templates.")),
    ("assets-fonts-icons", ("Assets: fonts, icons, emoji",
        "Openly licensed fonts, icon sets, emoji and asset-source indexes. Licences are often per file.")),
    ("stock-media-api", ("Stock media APIs",
        "Hosted search APIs for stock footage, photos and sounds. Always store the licence and credit line next to each download.")),
    ("ai-generation-api", ("AI generation (APIs and local models)",
        "Paid, opt-in generation services and heavy local video models for b-roll, images and music.")),
    ("capture-rendering", ("Capture and rendering",
        "Headless browser control and deterministic frame capture for HTML overlays.")),
    ("analysis-detection", ("Analysis and detection",
        "Scene cuts, faces, poses, segmentation and moment retrieval.")),
])

LICENSE_CLASSES = ["permissive", "weak-copyleft", "copyleft", "mixed", "noncommercial", "proprietary", "none"]
COSTS = ["free-local", "free-api-key", "freemium", "paid-api", "paid"]
RUNS = ["local", "cloud-api", "both"]
RUNTIMES = ["python", "node", "browser", "binary", "rust", "go", "c++", "glsl", "service", "assets", "markdown", "app"]

REQUIRED = OrderedDict([
    ("id", str), ("name", str), ("url", str), ("repo", (str, type(None))), ("category", str),
    ("description", str), ("license", str), ("license_class", str), ("cost", str), ("runs", str),
    ("runtime", str), ("stars", (int, type(None))), ("last_push", (str, type(None))), ("archived", bool),
    ("hidden_gem", bool), ("use_with_skill", str), ("install", (str, type(None))),
    ("caveats", (str, type(None))), ("verified", str), ("source", str),
])
ENUMS = {"category": list(CATEGORIES), "license_class": LICENSE_CLASSES, "cost": COSTS, "runs": RUNS, "runtime": RUNTIMES}
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
ID_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
REPO_RE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")


def load(path: Path) -> list:
    with path.open(encoding="utf-8") as fh:
        data = json.load(fh)
    if not isinstance(data, list):
        raise SystemExit(f"{path}: top level must be a JSON array")
    return data


def validate(tools: list) -> list:
    """Return a list of error strings (empty when the catalog is valid)."""
    errors = []
    ids, keys = Counter(), Counter()
    for i, t in enumerate(tools):
        where = f"entry #{i} ({t.get('id', '?') if isinstance(t, dict) else '?'})"
        if not isinstance(t, dict):
            errors.append(f"{where}: not an object")
            continue
        for k, typ in REQUIRED.items():
            if k not in t:
                errors.append(f"{where}: missing key '{k}'")
            elif not isinstance(t[k], typ) or (typ is int and isinstance(t[k], bool)):
                errors.append(f"{where}: '{k}' has wrong type {type(t[k]).__name__}")
        extra = set(t) - set(REQUIRED)
        if extra:
            errors.append(f"{where}: unknown keys {sorted(extra)}")
        for k, allowed in ENUMS.items():
            if k in t and t[k] not in allowed:
                errors.append(f"{where}: {k}={t[k]!r} not in {allowed}")
        if isinstance(t.get("id"), str) and not ID_RE.match(t["id"]):
            errors.append(f"{where}: id is not kebab-case")
        for k in ("last_push", "verified"):
            if isinstance(t.get(k), str) and not DATE_RE.match(t[k]):
                errors.append(f"{where}: {k} is not YYYY-MM-DD")
        if isinstance(t.get("repo"), str) and not REPO_RE.match(t["repo"]):
            errors.append(f"{where}: repo is not owner/name")
        if isinstance(t.get("url"), str) and not t["url"].startswith(("https://", "http://")):
            errors.append(f"{where}: url must be http(s)")
        if isinstance(t.get("stars"), int) and t["stars"] < 0:
            errors.append(f"{where}: negative stars")
        for k in ("name", "description", "license", "use_with_skill"):
            if isinstance(t.get(k), str) and not t[k].strip():
                errors.append(f"{where}: '{k}' is empty")
        ids[t.get("id")] += 1
        keys[(t.get("repo") or t.get("url") or "").lower()] += 1
    errors += [f"duplicate id: {k}" for k, n in ids.items() if n > 1]
    errors += [f"duplicate repo/url: {k}" for k, n in keys.items() if n > 1]
    return errors


# --------------------------------------------------------------------------- markdown

COST_LABEL = {"free-local": "free, local", "free-api-key": "free, API key", "freemium": "freemium",
              "paid-api": "paid API", "paid": "paid"}
RUNS_LABEL = {"local": "local", "cloud-api": "cloud", "both": "local + cloud"}


def cell(text) -> str:
    if text is None:
        return ""
    s = str(text).replace("\r", " ").replace("\n", " ").replace("|", "\\|")
    return re.sub(r"\s+", " ", s).strip()


def clip(text, n: int) -> str:
    if not text:
        return ""
    text = str(text)
    return text if len(text) <= n else text[: n - 1].rsplit(" ", 1)[0] + "…"


def fmt_stars(n) -> str:
    if n is None:
        return "–"
    return f"{n / 1000:.1f}k".replace(".0k", "k") if n >= 1000 else str(n)


def anchor(title: str) -> str:
    a = title.lower()
    a = re.sub(r"[^\w\s-]", "", a)
    return re.sub(r"\s", "-", a.strip())


def render(tools: list) -> str:
    by_cat = OrderedDict((c, []) for c in CATEGORIES)
    for t in tools:
        by_cat[t["category"]].append(t)
    for items in by_cat.values():
        items.sort(key=lambda t: (not t["hidden_gem"], -(t["stars"] or 0), t["name"].lower()))

    verified = sorted({t["verified"] for t in tools})
    gems = sum(t["hidden_gem"] for t in tools)
    lc = Counter(t["license_class"] for t in tools)
    co = Counter(t["cost"] for t in tools)
    out = []
    w = out.append
    w("# Tool catalog")
    w("")
    w("<!-- Generated by scripts/build_catalog.py from catalog/tools.json. Edit the JSON, not this file. -->")
    w("")
    w(f"{len(tools)} tools, libraries, skills and services that this video skill can call, borrow from or point users to. "
      f"Every GitHub entry's stars, licence, last push and archived flag were checked with the GitHub API on "
      f"{', '.join(verified)} (see the `verified` field). Licences are the ones each project declares; read the caveats before bundling anything.")
    w("")
    w(f"💎 marks a hidden gem ({gems} of them): a lesser-known project (roughly under 5k stars) that is notably useful here. "
      "⚠️ marks a licence that is not plain permissive (copyleft, non-commercial, proprietary, mixed or missing).")
    w("")
    w("Machine-readable source: [`tools.json`](tools.json). Refresh GitHub data with `python3 scripts/build_catalog.py --verify`.")
    w("")
    w("## Summary")
    w("")
    w("| Category | Tools | 💎 |")
    w("|---|---:|---:|")
    for c, items in by_cat.items():
        if items:
            title = CATEGORIES[c][0]
            w(f"| [{title}](#{anchor(title)}) | {len(items)} | {sum(t['hidden_gem'] for t in items)} |")
    w(f"| **Total** | **{len(tools)}** | **{gems}** |")
    w("")
    w("| Licence class | Tools |  | Cost | Tools |")
    w("|---|---:|---|---|---:|")
    lrows = [(k, lc.get(k, 0)) for k in LICENSE_CLASSES]
    crows = [(k, co.get(k, 0)) for k in COSTS]
    for i in range(max(len(lrows), len(crows))):
        l = lrows[i] if i < len(lrows) else ("", "")
        c = crows[i] if i < len(crows) else ("", "")
        w(f"| {('`' + l[0] + '`') if l[0] else ''} | {l[1]} |  | {('`' + c[0] + '`') if c[0] else ''} | {c[1]} |")
    w("")
    w("## Legend")
    w("")
    w("**Cost**")
    w("")
    w("- `free-local`: free and runs on the user's machine; no account or key.")
    w("- `free-api-key`: a hosted API that is free to use but needs a (free) key or registration; rate limits apply.")
    w("- `freemium`: a free tier with paid upgrades, or free code whose key features call a third-party, usually paid, API (LLM, ASR, cloud index).")
    w("- `paid-api`: pay per use (per second, per image, per character); opt-in only.")
    w("- `paid`: needs paid software or a subscription (After Effects, Premiere, Resolve Studio, Descript).")
    w("")
    w("**Runs**: `local` (on the user's machine), `cloud` (hosted service) or `local + cloud`. "
      "★ is GitHub stars at verification time; – means not a GitHub project.")
    w("")
    w("**Licence classes**")
    w("")
    w("- `permissive` (MIT, Apache-2.0, BSD, ISC, Zlib, Unlicense, CC0, OFL, CC-BY with credit): can be called, vendored or ported, keeping the notice.")
    w("- `weak-copyleft` (LGPL, MPL): fine to call as an external program or load as an unmodified library; changes to the library's own files must stay open.")
    w("- `copyleft` (GPL, AGPL, CC-BY-SA): **fine to call as an external program** (a subprocess does not make this skill GPL). "
      "**Do not copy its code into this repo**, vendor it or link it statically. AGPL also covers network use of modified versions.")
    w("- `mixed`: parts differ, typically permissive code with non-commercial or restricted model weights, or permissive scripts producing GPL binaries. Read the caveats.")
    w("- `noncommercial`: reference only; do not use for commercial output or copy text/code.")
    w("- `proprietary`: custom or commercial licence, or a hosted service under its own terms.")
    w("- `none`: no licence file, so all rights are reserved. Link to it; never redistribute.")
    w("")
    w("## Contents")
    w("")
    for c, items in by_cat.items():
        if items:
            title = CATEGORIES[c][0]
            w(f"- [{title}](#{anchor(title)}) ({len(items)})")
    w("")
    for c, items in by_cat.items():
        if not items:
            continue
        title, intro = CATEGORIES[c]
        w(f"## {title}")
        w("")
        w(intro)
        w("")
        w("| Tool | What it does | License | Cost/Runs | ★ | Notes |")
        w("|---|---|---|---|---:|---|")
        for t in items:
            marks = (" 💎" if t["hidden_gem"] else "")
            tool = f"[{cell(t['name'])}]({t['url']}){marks}"
            lic = ("⚠️ " if t["license_class"] != "permissive" else "") + cell(clip(t["license"], 70))
            if t["license_class"] != "permissive":
                lic += f" <sub>({t['license_class']})</sub>"
            cost = f"{COST_LABEL[t['cost']]} · {RUNS_LABEL[t['runs']]}"
            notes = [f"**Use:** {cell(t['use_with_skill'])}"]
            if t["install"]:
                notes.append(f"`{cell(t['install']).replace('`', '')}`")
            if t["archived"]:
                notes.append("**Archived.**")
            if t["caveats"]:
                notes.append(cell(clip(t["caveats"], 220)))
            w(f"| {tool} | {cell(t['description'])} | {lic} | {cost} | {fmt_stars(t['stars'])} | {'<br>'.join(notes)} |")
        w("")
    return "\n".join(out)


# --------------------------------------------------------------------------- verify

API = "https://api.github.com/repos/"


def gh_get(repo: str, token):
    req = urllib.request.Request(API + repo, headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": "video-studio-skill-catalog",
        "X-GitHub-Api-Version": "2022-11-28",
    })
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return resp.status, json.loads(resp.read().decode("utf-8")), resp.headers
        except urllib.error.HTTPError as e:
            if e.code in (403, 429):
                remaining = e.headers.get("X-RateLimit-Remaining")
                reset = e.headers.get("X-RateLimit-Reset")
                retry_after = e.headers.get("Retry-After")
                if remaining == "0" and reset:
                    wait = max(0, int(reset) - int(time.time())) + 1
                    if wait > 120:
                        return "ratelimit", f"rate limit reached; resets in {wait // 60} min (set GITHUB_TOKEN)", None
                    time.sleep(wait)
                    continue
                if retry_after:
                    time.sleep(min(int(retry_after), 120))
                    continue
            return e.code, None, e.headers
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            if attempt == 2:
                return "neterr", str(e), None
            time.sleep(2 * (attempt + 1))
    return "neterr", "gave up after retries", None


def norm_license(s) -> str:
    return re.sub(r"[^a-z0-9.]", "", (s or "").lower())


def license_matches(catalog_license: str, spdx) -> bool:
    if not spdx or spdx in ("NOASSERTION", "NONE"):
        return True  # API cannot assert; the hand-checked catalog value stands
    return norm_license(spdx) in norm_license(catalog_license)


def verify(tools: list, limit, write: bool) -> int:
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    targets = [t for t in tools if t.get("repo")]
    if limit:
        targets = targets[:limit]
    print(f"Verifying {len(targets)} GitHub entries ({'authenticated' if token else 'unauthenticated, 60 req/h'})...")
    drift, changed = 0, False
    today = date.today().isoformat()
    for t in targets:
        status, data, headers = gh_get(t["repo"], token)
        if status == "ratelimit":
            print(f"  STOP  {t['id']}: {data}")
            break
        if status == "neterr":
            print(f"  ERR   {t['id']}: network error: {data}")
            continue
        if status == 404:
            print(f"  GONE  {t['id']}: {t['repo']} returned 404 (deleted, private or renamed without redirect)")
            drift += 1
            continue
        if status != 200 or not isinstance(data, dict):
            print(f"  ERR   {t['id']}: HTTP {status}")
            continue
        notes = []
        if data.get("full_name", "").lower() != t["repo"].lower():
            notes.append(f"renamed to {data['full_name']}")
        new = {
            "stars": data.get("stargazers_count"),
            "last_push": (data.get("pushed_at") or "")[:10] or None,
            "archived": bool(data.get("archived")),
        }
        for k, v in new.items():
            if v != t[k]:
                notes.append(f"{k}: {t[k]} -> {v}")
        spdx = (data.get("license") or {}).get("spdx_id")
        lic_ok = license_matches(t["license"], spdx)
        if not lic_ok:
            notes.append(f"license: catalog '{t['license']}' vs API '{spdx}' (review by hand)")
        if notes:
            drift += 1
            print(f"  DRIFT {t['id']}: " + "; ".join(notes))
            if write:
                for k, v in new.items():
                    if v is not None or k == "archived":
                        t[k] = v
                # never overwrite a hand-verified licence with NOASSERTION/null or a mismatch: flag only
                t["verified"] = today
                changed = True
        else:
            print(f"  OK    {t['id']}")
        if headers is not None and not token:
            time.sleep(1.0)  # be polite when unauthenticated
    print(f"{drift} of {len(targets)} entries drifted." + ("" if write else " (no files changed; pass --write to update tools.json)"))
    if write and changed:
        CATALOG.write_text(json.dumps(tools, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Updated {CATALOG.relative_to(ROOT)}. Re-run without --verify to rebuild TOOLS.md.")
    return 0


# --------------------------------------------------------------------------- main

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="validate only; do not write TOOLS.md")
    ap.add_argument("--verify", action="store_true", help="refresh stars/license/last_push/archived from the GitHub API and report drift")
    ap.add_argument("--write", action="store_true", help="with --verify: write refreshed fields back to tools.json")
    ap.add_argument("--limit", type=int, default=None, metavar="N", help="with --verify: only check the first N GitHub entries")
    args = ap.parse_args(argv)
    if args.write and not args.verify:
        ap.error("--write only makes sense with --verify")

    tools = load(CATALOG)
    errors = validate(tools)
    if errors:
        print(f"{CATALOG.relative_to(ROOT)}: {len(errors)} validation error(s):", file=sys.stderr)
        for e in errors:
            print("  - " + e, file=sys.stderr)
        return 1
    print(f"{CATALOG.relative_to(ROOT)}: {len(tools)} entries, schema OK.")
    if args.verify:
        return verify(tools, args.limit, args.write)
    if args.check:
        return 0
    OUTPUT.write_text(render(tools) + "\n", encoding="utf-8")
    print(f"Wrote {OUTPUT.relative_to(ROOT)}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
