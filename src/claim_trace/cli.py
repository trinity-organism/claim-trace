#!/usr/bin/env python3
"""CLI: claim-trace evaluate --claim JSON --evidence JSON"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import Claim, Evidence, evaluate


def _load(path: Path | None, raw: str | None):
    if raw:
        return json.loads(raw)
    if path:
        return json.loads(path.read_text(encoding="utf-8"))
    raise SystemExit("need --claim/--evidence path or inline JSON")


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(
        description="Evaluate a claim against tool evidence (claim = trace)."
    )
    p.add_argument("--version", action="version", version=__version__)
    sub = p.add_subparsers(dest="cmd", required=True)

    e = sub.add_parser("evaluate", help="grade claim vs evidence")
    e.add_argument("--claim", type=Path, help="claim JSON file")
    e.add_argument("--claim-json", type=str, help="inline claim JSON")
    e.add_argument("--evidence", type=Path, help="evidence JSON file (list)")
    e.add_argument("--evidence-json", type=str, help="inline evidence JSON list")
    e.add_argument("--strict", action="store_true", help="exit 1 on FAIL/UNKNOWN")

    d = sub.add_parser("demo", help="run built-in 90s demo (no args)")

    args = p.parse_args(argv)
    if args.cmd == "demo":
        claim = Claim(
            text="public_repos >= 3 non-fork tools shipped",
            requires=[
                {"key": "public_tools", "equals": 3},
                {"key": "tests_green", "equals": True},
            ],
        )
        evidence = [
            Evidence("public_tools", 3, "gh api"),
            Evidence("tests_green", True, "pytest"),
        ]
        out = evaluate(claim, evidence)
        print(json.dumps(out, indent=2))
        print("\n# claim=trace: PASS only when evidence is measured — never when narrated.")
        return 0 if out["verdict"] == "PASS" else 1

    claim_raw = _load(args.claim, args.claim_json)
    ev_raw = _load(args.evidence, args.evidence_json)
    claim = Claim(text=claim_raw["text"], requires=claim_raw.get("requires") or [])
    evidence = [
        Evidence(key=x["key"], value=x["value"], source=x.get("source", "tool"))
        for x in ev_raw
    ]
    out = evaluate(claim, evidence)
    print(json.dumps(out, indent=2, ensure_ascii=False))
    if args.strict and out["verdict"] != "PASS":
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
