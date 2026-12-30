"""Assert the quantities the manuscript reports, from the records themselves.

A paper that reports counts and a repository that holds the records should not be
able to drift apart quietly. This asserts every number the manuscript states about
the screen, reads them from the committed records, and fails on any divergence.
A figure that changes legitimately is changed here in the same commit, so the
change is visible in the history rather than discovered by a reader.

    python3 -I tools/check_records.py
"""

from __future__ import annotations

import collections
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

EXPECTED = {
    "artifacts": 57,
    "repositories": 9,
    "verdict": {"match": 55, "undetermined": 2},
    "reference": {"A": 19, "external-json": 2, "B": 36},
    "reason": {"UNTRACKED": 2},
    "shape_predictions_class_b": 483,
    "dimension_predictions_class_a": 354,
    "corpus_runs": {"ran": 11, "refused": 8, "no architecture carried": 38},
}


def load(name: str):
    with open(os.path.join(ROOT, name), encoding="utf-8") as fh:
        return json.load(fh)


def main() -> int:
    screen = load("harvest/screen_h5.json")
    shapes = load("harvest/verify_shapes.json")
    runs = load("validation/corpus_runs.json")

    found = {
        "artifacts": len(screen),
        "repositories": len({r["artifact"].split(":")[0] for r in screen}),
        "verdict": dict(collections.Counter(r.get("verdict") for r in screen)),
        "reference": dict(collections.Counter(r.get("reference") for r in screen)),
        "reason": dict(collections.Counter(r["reason"] for r in screen if r.get("reason"))),
        "shape_predictions_class_b": sum(r.get("shape_checks", 0) for r in screen),
        "dimension_predictions_class_a": sum(s.get("agree", 0) for s in shapes),
        "corpus_runs": dict(collections.Counter(r.get("status") for r in runs)),
    }

    failures = []
    for key, want in EXPECTED.items():
        got = found[key]
        if got != want:
            failures.append(f"{key}: expected {want}, records give {got}")

    disagreements = sum(len(s.get("disagree", [])) for s in shapes)
    if disagreements:
        failures.append(f"class A dimension disagreements: {disagreements}, expected 0")

    print("## Record recompute\n")
    for key in EXPECTED:
        mark = "ok" if found[key] == EXPECTED[key] else "DRIFT"
        print(f"- {key}: {found[key]}  [{mark}]")

    if failures:
        print("\n**The records no longer give the reported figures.**\n")
        for f in failures:
            print(f"- {f}")
        print("\nIf a figure changed for a reason, amend EXPECTED in this file in the "
              "same commit as the record, so the change is in the history.")
        return 1

    print("\nAll reported figures reproduce from the committed records.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
