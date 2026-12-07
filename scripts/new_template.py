#!/usr/bin/env python3
"""Developer helper: write library/motion/<id>/template.json from a compact Python/JSON spec on stdin.

    python3 scripts/new_template.py < spec.json
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = json.load(sys.stdin)
for t in spec if isinstance(spec, list) else [spec]:
    t.setdefault("aspects", ["9:16", "16:9", "1:1", "4:5"])
    t.setdefault("license", "MIT")
    d = ROOT / "library" / "motion" / t["id"]
    d.mkdir(parents=True, exist_ok=True)
    (d / "template.json").write_text(json.dumps(t, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("wrote", d / "template.json")
