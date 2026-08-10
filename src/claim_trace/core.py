"""Pure claim=trace logic (no I/O)."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


VERDICTS = ("PASS", "FAIL", "UNKNOWN")


@dataclass
class Evidence:
    """One measured fact from a tool/trace."""

    key: str
    value: Any
    source: str = "tool"


@dataclass
class Claim:
    """A statement that must be backed by evidence."""

    text: str
    # expected: list of (key, predicate) where predicate is equality or callable name
    requires: list[dict[str, Any]] = field(default_factory=list)


def _match(expected: Any, actual: Any) -> bool:
    if expected == actual:
        return True
    if isinstance(expected, bool) and isinstance(actual, str):
        return actual.lower() in ("true", "1", "yes") if expected else actual.lower() in (
            "false",
            "0",
            "no",
        )
    if isinstance(expected, (int, float)) and isinstance(actual, str):
        try:
            return float(actual) == float(expected)
        except ValueError:
            return False
    return False


def evaluate(claim: Claim, evidence: list[Evidence]) -> dict[str, Any]:
    """Grade claim against evidence. Missing keys → FAIL (not UNKNOWN).

    UNKNOWN only if claim.requires is empty (ill-formed claim).
    """
    by_key = {e.key: e for e in evidence}
    if not claim.requires:
        return {
            "verdict": "UNKNOWN",
            "claim": claim.text,
            "matched": [],
            "missing": [],
            "mismatched": [],
            "reason": "claim has no requirements — not evaluable",
        }
    matched, missing, mismatched = [], [], []
    for req in claim.requires:
        key = req["key"]
        if key not in by_key:
            missing.append(key)
            continue
        ev = by_key[key]
        if "equals" in req:
            if _match(req["equals"], ev.value):
                matched.append({"key": key, "value": ev.value, "source": ev.source})
            else:
                mismatched.append(
                    {
                        "key": key,
                        "expected": req["equals"],
                        "actual": ev.value,
                        "source": ev.source,
                    }
                )
        else:
            # presence-only requirement
            matched.append({"key": key, "value": ev.value, "source": ev.source})
    if missing or mismatched:
        verdict = "FAIL"
    else:
        verdict = "PASS"
    return {
        "verdict": verdict,
        "claim": claim.text,
        "matched": matched,
        "missing": missing,
        "mismatched": mismatched,
        "reason": (
            "all requirements satisfied by evidence"
            if verdict == "PASS"
            else "evidence incomplete or contradictory"
        ),
    }
