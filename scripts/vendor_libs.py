#!/usr/bin/env python3
"""Vendor the browser animation libraries used by motion templates into library/motion/_vendor/.

    python3 scripts/vendor_libs.py           # download pinned npm releases, copy builds + licenses, write VENDOR.json
    python3 scripts/vendor_libs.py --check   # verify the committed files against VENDOR.json (used in CI)

Only free, OSI-approved licenses (MIT / ISC). Each library keeps its license file next to its build.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import sys
import tarfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VENDOR = ROOT / "library" / "motion" / "_vendor"
ALLOWED = {"MIT", "ISC", "BSD-2-Clause", "BSD-3-Clause", "Apache-2.0", "OFL-1.1"}

LIBS = [
    # name, version, spdx, homepage, {path in package: path in _vendor}
    ("animejs", "5.0.0", "MIT", "https://github.com/juliangarnier/anime",
     {"dist/bundles/anime.umd.min.js": "anime.min.js", "LICENSE.md": "licenses/animejs.LICENSE.md"}),
    ("d3", "7.9.2", "ISC", "https://github.com/d3/d3",
     {"dist/d3.min.js": "d3.min.js", "LICENSE": "licenses/d3.LICENSE"}),
    ("lottie-web", "5.13.0", "MIT", "https://github.com/airbnb/lottie-web",
     {"build/player/lottie_svg.min.js": "lottie_svg.min.js", "LICENSE.md": "licenses/lottie-web.LICENSE.md"}),
    ("roughjs", "4.6.6", "MIT", "https://github.com/rough-stuff/rough",
     {"bundled/rough.js": "rough.js", "LICENSE": "licenses/roughjs.LICENSE"}),
    ("flubber", "0.4.2", "MIT", "https://github.com/veltman/flubber",
     {"build/flubber.min.js": "flubber.min.js", "LICENSE": "licenses/flubber.LICENSE"}),
    ("three", "0.187.0", "MIT", "https://github.com/mrdoob/three.js",
     {"build/three.module.js": "three/three.module.js", "build/three.core.js": "three/three.core.js",
      "LICENSE": "licenses/three.LICENSE"}),
    ("katex", "0.19.1", "MIT", "https://github.com/KaTeX/KaTeX",
     {"dist/katex.min.js": "katex/katex.min.js", "dist/katex.min.css": "katex/katex.min.css",
      "dist/fonts/*.woff2": "katex/fonts/", "LICENSE": "licenses/katex.LICENSE"}),
]


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def fetch(name: str, version: str) -> tarfile.TarFile:
    url = f"https://registry.npmjs.org/{name}/-/{name.split('/')[-1]}-{version}.tgz"
    with urllib.request.urlopen(url, timeout=60) as r:
        return tarfile.open(fileobj=io.BytesIO(r.read()), mode="r:gz")


def vendor() -> None:
    manifest = []
    for name, version, spdx, home, files in LIBS:
        assert spdx in ALLOWED, name
        print(f"{name}@{version} ({spdx})")
        tar = fetch(name, version)
        members = {m.name[len("package/"):]: m for m in tar.getmembers() if m.isfile()}
        out_files = {}
        for src, dst in files.items():
            if src.endswith("*.woff2"):
                prefix = src[:-len("*.woff2")]
                picks = [k for k in members if k.startswith(prefix) and k.endswith(".woff2")]
            else:
                picks = [src]
            for k in picks:
                target = VENDOR / (dst + Path(k).name if dst.endswith("/") else dst)
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(tar.extractfile(members[k]).read())
                out_files[str(target.relative_to(VENDOR))] = sha256(target)
        manifest.append({"name": name, "version": version, "license": spdx, "homepage": home,
                         "source": f"https://www.npmjs.com/package/{name}/v/{version}", "files": out_files})
    (VENDOR / "VENDOR.json").write_text(json.dumps(manifest, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {VENDOR / 'VENDOR.json'}")


def check() -> list[str]:
    problems = []
    manifest = json.loads((VENDOR / "VENDOR.json").read_text(encoding="utf-8"))
    for lib in manifest:
        if lib["license"] not in ALLOWED:
            problems.append(f"{lib['name']}: license {lib['license']} not allowed")
        if not any(f.startswith("licenses/") for f in lib["files"]):
            problems.append(f"{lib['name']}: no license file")
        for rel, digest in lib["files"].items():
            p = VENDOR / rel
            if not p.exists():
                problems.append(f"missing {rel}")
            elif sha256(p) != digest:
                problems.append(f"changed {rel}")
    return problems


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    if ap.parse_args().check:
        probs = check()
        print("\n".join(probs) or "vendored libraries OK")
        sys.exit(1 if probs else 0)
    vendor()
