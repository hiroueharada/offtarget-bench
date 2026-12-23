"""Screen every HDF5 artifact found, using whatever architecture reference it carries.

Self-contained first: a Keras file saved whole carries its own model_config, so the
comparison needs nothing outside the file. Files saved with save_weights carry only the
weights and are reported as needing a source B reference.
"""
from __future__ import annotations
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "analysis"))
from inspect_hdf5 import (inspect, layer_names_from_config,  # noqa: E402
                          PARAMETERLESS, KNOWN_PARAMETRIC)


def screen(path):
    rec = {"artifact": path, "bytes": os.path.getsize(path)}
    try:
        info = inspect(path)
    except Exception as exc:
        rec.update(verdict="undetermined", reasons=["FORMAT"], note=str(exc)[:160])
        return rec
    rec["datasets"] = info["dataset_count"]
    rec["parameters"] = info["parameters"]
    rec["groups"] = info["layer_groups"]
    rec["optimizer_state"] = info["has_optimizer_state"]
    rec["keras_version"] = info.get("keras_version")

    if info["parameters"] == 0:
        rec.update(verdict="undetermined", reasons=["EXCL"],
                   note="carries no trained parameters")
        return rec

    cfg = info.get("model_config")
    if not cfg:
        rec.update(verdict="undetermined", reasons=["REF-NONE"], reference=None,
                   note="weights only; no architecture carried in the file")
        return rec

    declared = layer_names_from_config(cfg)
    if not declared:
        rec.update(verdict="undetermined", reasons=["FORMAT"], reference="A",
                   note="model_config present but not a parseable layer list")
        return rec

    groups = set(info["layer_groups"])
    parametric = [(n, c) for n, c in declared if n and c in KNOWN_PARAMETRIC]
    unknown = sorted({c for n, c in declared
                      if n and c not in KNOWN_PARAMETRIC and c not in PARAMETERLESS})
    missing = [n for n, _ in parametric if n not in groups]
    extra = sorted(groups - {n for n, _ in declared if n})
    rec.update(reference="A", declared=len(declared), parametric=len(parametric),
               unrecognised_classes=unknown, missing=missing, extra=extra,
               verdict="match" if not missing and not extra else "mismatch")
    return rec


def main(argv):
    root = argv[1]
    paths = []
    for dirpath, _dirs, files in os.walk(root):
        for f in files:
            if f.lower().endswith((".h5", ".hdf5", ".keras")):
                paths.append(os.path.join(dirpath, f))
    out = [screen(p) for p in sorted(paths)]
    json.dump(out, open(argv[2], "w", encoding="utf-8"), indent=1)
    for r in out:
        rel = os.path.relpath(r["artifact"], root)
        print(f"{r['verdict']:<13} {str(r.get('reference') or '-'):<2} "
              f"{r.get('parameters', 0):>12,}  {rel[:66]:<68}"
              f"{','.join(r.get('reasons', []))}")
    from collections import Counter
    print("\n", Counter(r["verdict"] for r in out))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
