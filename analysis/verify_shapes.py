"""Check recovered tensor shapes against the architecture's own hyperparameters.

The reader bypasses the modelling framework, so its correctness cannot be
argued from the framework agreeing with it unless the framework is installed.
This provides an independent check that needs nothing outside the artifact: a
layer's configuration states how many units, filters or embedding dimensions
it has, and that fixes part of every tensor the layer owns. If the reader were
misreading shapes — a wrong handle width, a bad dimension buffer, a confused
traversal — these predictions would disagree.

Only dimensions implied by the layer's own configuration are predicted. Input
dimensions depend on the graph and are not checked here, so agreement is
evidence for the reader rather than proof of the architecture.
"""

from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inspect_hdf5 import inspect  # noqa: E402

# For each class: a mapping from the tail of a tensor's name to the dimension
# the configuration fixes, as (axis, config key, multiplier).
RULES = {
    "Dense":              [("kernel", -1, "units", 1), ("bias", -1, "units", 1)],
    "Conv1D":             [("kernel", -1, "filters", 1), ("bias", -1, "filters", 1)],
    "Conv2D":             [("kernel", -1, "filters", 1), ("bias", -1, "filters", 1)],
    "Conv3D":             [("kernel", -1, "filters", 1), ("bias", -1, "filters", 1)],
    "Conv1DTranspose":    [("kernel", -1, "filters", 1), ("bias", -1, "filters", 1)],
    "Conv2DTranspose":    [("kernel", -1, "filters", 1), ("bias", -1, "filters", 1)],
    "Embedding":          [("embeddings", 0, "input_dim", 1),
                           ("embeddings", -1, "output_dim", 1)],
    "LSTM":               [("kernel", -1, "units", 4), ("bias", -1, "units", 4),
                           ("recurrent_kernel", 0, "units", 1),
                           ("recurrent_kernel", -1, "units", 4)],
    "GRU":                [("recurrent_kernel", 0, "units", 1)],
    "SimpleRNN":          [("kernel", -1, "units", 1), ("bias", -1, "units", 1),
                           ("recurrent_kernel", 0, "units", 1),
                           ("recurrent_kernel", -1, "units", 1)],
    "BatchNormalization": [("gamma", -1, None, 1), ("beta", -1, None, 1),
                           ("moving_mean", -1, None, 1),
                           ("moving_variance", -1, None, 1)],
}


def _layers(cfg):
    out = {}
    for layer in (cfg.get("config") or {}).get("layers", []):
        conf = layer.get("config") or {}
        name = layer.get("name") or conf.get("name")
        cls = layer.get("class_name")
        if cls == "Bidirectional":
            inner = (conf.get("layer") or {})
            icls = inner.get("class_name")
            iconf = inner.get("config") or {}
            if name and icls:
                out[name] = (icls, iconf)
            continue
        if name:
            out[name] = (cls, conf)
    return out


def verify(path):
    info = inspect(path)
    cfg_s = info.get("model_config")
    if not cfg_s:
        return {"artifact": path, "status": "no model_config"}
    try:
        declared = _layers(json.loads(cfg_s))
    except Exception as exc:
        return {"artifact": path, "status": f"unparseable config: {exc}"}

    checks, agree, disagree, skipped = 0, 0, [], 0
    for t in info["tensors"]:
        parts = t["name"].split("/")
        group = parts[1] if parts[0] == "model_weights" and len(parts) > 1 else parts[0]
        if group not in declared:
            continue
        cls, conf = declared[group]
        rules = RULES.get(cls)
        if not rules:
            skipped += 1
            continue
        tail = parts[-1].split(":")[0]
        shape = t["shape"]
        for pattern, axis, key, mult in rules:
            if tail != pattern:
                continue
            if key is None:
                skipped += 1
                continue
            want = conf.get(key)
            if want is None or not shape:
                skipped += 1
                continue
            got = shape[axis]
            checks += 1
            if got == want * mult:
                agree += 1
            else:
                disagree.append({"tensor": t["name"], "axis": axis,
                                 "expected": want * mult, "found": got,
                                 "class": cls, "from": key})
    return {"artifact": path, "status": "checked", "checks": checks,
            "agree": agree, "disagree": disagree, "skipped": skipped}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("root")
    ap.add_argument("--json")
    args = ap.parse_args(argv)

    paths = []
    for dirpath, _d, files in os.walk(args.root):
        for f in files:
            if f.lower().endswith((".h5", ".hdf5", ".keras")):
                paths.append(os.path.join(dirpath, f))

    out, total, ok, bad = [], 0, 0, 0
    for p in sorted(paths):
        r = verify(p)
        out.append(r)
        if r["status"] == "checked":
            total += r["checks"]; ok += r["agree"]; bad += len(r["disagree"])
    checked = [r for r in out if r["status"] == "checked" and r["checks"]]
    print(f"artifacts with a carried architecture: {len(checked)}")
    print(f"dimension predictions made: {total}")
    print(f"agreeing: {ok}   disagreeing: {bad}")
    for r in out:
        for d in r.get("disagree", []):
            print(f"  DISAGREE {os.path.basename(r['artifact'])} {d}")
    if args.json:
        json.dump(out, open(args.json, "w", encoding="utf-8"), indent=1)
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
