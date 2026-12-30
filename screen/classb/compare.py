"""Compare artifacts against the class B references in references.json.

Class B asks what a repository's own model-definition code declares, and reading that
code is a judgement. The judgement is recorded in references.json, file and commit named,
so that it can be disputed rather than guessed at. This script does only the mechanical
part: it counts the weight groups each artifact actually holds, matches them against the
declared counts, and checks every tensor dimension the code itself fixes.

Nothing is executed. The artifacts are read as data by analysis/inspect_hdf5.py, which
binds to the HDF5 C library directly and constructs no Python objects from the file.

    python3 -I screen/classb/compare.py --artifacts ./artifacts
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "analysis"))
from paths import artifact_root, key_to_path  # noqa: E402

GROUP_CLASS = [
    (re.compile(r"^conv2d(_\d+)?$"), "conv2d"),
    (re.compile(r"^conv1d(_\d+)?$"), "conv1d"),
    (re.compile(r"^conv\d+$"), "conv1d"),
    (re.compile(r"^bidirectional(_\d+)?$"), "bidirectional"),
    (re.compile(r"^dense(_\d+)?$"), "dense"),
    (re.compile(r"^dense\d+$"), "dense"),
    (re.compile(r"^batch_normalization(_\d+)?$"), "batch_normalization"),
    (re.compile(r"^embedding(_\d+)?$"), "embedding"),
    (re.compile(r"^model(_\d+)?$"), "nested_model"),
]


def classify(group: str) -> str | None:
    for pattern, name in GROUP_CLASS:
        if pattern.match(group):
            return name
    return None


def check_shapes(shapes: dict, expectations: dict) -> tuple[int, list]:
    """Confirm each dimension the reference says the code fixes.

    A specification reads "<group>|<tensor>[<axis>]". The group is the artifact's
    top-level weight group; the tensor is matched against the final path segment
    exactly, so that kernel does not also match recurrent_kernel. Where a group holds
    several tensors of one name, as a bidirectional layer does for its two directions,
    the first is taken: the code fixes the same dimension for both.
    """
    agree, disagree = 0, []
    for spec, expected in expectations.items():
        body, axis = spec.rsplit("[", 1)
        axis = int(axis.rstrip("]"))
        group, tensor = body.split("|", 1)
        hit = [
            v for k, v in shapes.items()
            if k.split("/")[0] == group and k.split("/")[-1].split(":")[0] == tensor
        ]
        if not hit:
            disagree.append(f"{spec}: no tensor matched")
            continue
        got = hit[0][axis] if axis < len(hit[0]) else None
        if got == expected:
            agree += 1
        else:
            disagree.append(f"{spec}: reference {expected}, artifact {got}")
    return agree, disagree


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--artifacts")
    ap.add_argument("--screen", default=os.path.join(ROOT, "harvest", "screen_h5.json"),
                    help="the per-artifact records; every artifact a reference applies to is compared")
    ap.add_argument("--out")
    args = ap.parse_args(argv[1:])

    import inspect_hdf5 as ih

    root = artifact_root(args.artifacts)
    by_artifact, by_repo = {}, {}
    for r in json.load(open(os.path.join(HERE, "references.json")))["references"]:
        target = r.get("applies_to", r["repo"])
        if isinstance(target, list):
            for key in target:
                by_artifact[key] = r
        else:
            by_repo[target] = r
    screen = json.load(open(args.screen))

    results, counts = [], {}
    for rec in screen:
        repo = rec["artifact"].split(":")[0]
        ref = by_artifact.get(rec["artifact"]) or by_repo.get(repo)
        if ref is None:
            continue
        # Selection is by whether a class B reference applies, not by what the screen
        # record currently says. Once a verdict has been merged back into the record the
        # reference field is no longer null, and keying on it would make this comparison
        # unrepeatable -- which would defeat the point of publishing it.

        info = ih.inspect(key_to_path(rec["artifact"], root))
        if info.get("model_config"):
            # The file carries its own architecture, so it is class A and needs no class B
            # comparison. Selecting on the file rather than on the screen record keeps this
            # repeatable after the verdicts have been merged back.
            continue
        groups = info.get("layer_groups", [])
        observed = {}
        unrecognised = []
        aliases = ref.get("group_aliases", {})
        for g in groups:
            cls = aliases.get(g) or classify(g)
            if cls is None:
                unrecognised.append(g)
            else:
                observed[cls] = observed.get(cls, 0) + 1

        declared = ref["declared_parametric"]
        missing = {k: v - observed.get(k, 0) for k, v in declared.items() if observed.get(k, 0) < v}
        extra = {k: v - declared.get(k, 0) for k, v in observed.items() if v > declared.get(k, 0)}

        shapes = {t["name"]: t["shape"] for t in info.get("tensors", [])}
        agree, disagree = check_shapes(shapes, ref.get("shape_expectations", {})) if shapes else (0, [])

        if missing or extra or disagree:
            verdict, reason = "undetermined", "STRUCTURE"
        elif ref.get("declared_but_untracked"):
            verdict, reason = "undetermined", "UNTRACKED"
        else:
            verdict, reason = "match", None

        results.append({
            "artifact": rec["artifact"], "sha256": rec.get("sha256"),
            "reference": "B", "reference_file": f"{repo}:{ref['file']}",
            "reference_function": ref["function"],
            "declared_parametric": sum(declared.values()),
            "parametric_groups": sum(observed.values()),
            "unrecognised_classes": unrecognised,
            "missing": missing, "extra": extra,
            "shape_checks": agree, "shape_disagreements": disagree,
            "check_level": "name+shape" if agree else "name",
            "verdict": verdict, "reason": reason,
        })
        counts[(verdict, reason)] = counts.get((verdict, reason), 0) + 1

    print(f"artifacts compared: {len(results)}")
    for (v, r), n in sorted(counts.items(), key=lambda x: str(x[0])):
        print(f"  {v}{' / ' + r if r else '':<14} {n}")
    total_shape = sum(x["shape_checks"] for x in results)
    total_dis = sum(len(x["shape_disagreements"]) for x in results)
    print(f"dimension predictions: {total_shape} agree, {total_dis} disagree")

    if args.out:
        json.dump(results, open(args.out, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
        print(f"wrote {args.out}")
    return 1 if total_dis else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
