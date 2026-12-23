"""Try to re-execute every artifact in the corpus that carries an architecture.

The interpreter refuses layer types it does not implement rather than
approximating them, so a refusal is a recorded outcome and not a failure of the
artifact. What comes out is a coverage funnel: how much of the published record
can be re-executed outside its framework at all, and what stands in the way.
"""

from __future__ import annotations

import json
import os
import sys
import traceback

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "analysis"))
from inspect_hdf5 import inspect  # noqa: E402
from run_keras_model import Model, Unsupported  # noqa: E402


def input_shapes(model):
    shapes = []
    for name in model.inputs:
        bis = model.layers[name]["config"].get("batch_input_shape")
        if not bis:
            return None
        dims = [d if d is not None else 1 for d in bis[1:]]
        if any(not isinstance(d, int) for d in dims):
            return None
        shapes.append(tuple(dims))
    return shapes


def attempt(path, rng):
    rec = {"artifact": path, "status": None, "detail": None}
    try:
        info = inspect(path)
    except Exception as exc:
        rec.update(status="unreadable", detail=str(exc)[:160])
        return rec
    if not info.get("model_config"):
        rec.update(status="no architecture carried")
        return rec
    try:
        model = Model.from_artifact(path)
    except Unsupported as exc:
        rec.update(status="refused", detail=str(exc))
        return rec
    except Exception as exc:
        rec.update(status="could not build", detail=str(exc)[:200])
        return rec

    rec["layer_types"] = sorted({l["class_name"] for l in model.cfg["config"]["layers"]})
    shapes = input_shapes(model)
    if shapes is None:
        rec.update(status="input shape not declared")
        return rec
    rec["input_shape"] = [list(sh) for sh in shapes]

    def sample(name, shape):
        """An embedding takes indices, not reals; everything else takes reals."""
        layer = model.layers[name]
        if layer["class_name"] == "Embedding":
            n_tokens = (layer["config"] or {}).get("input_dim", 2)
            return rng.integers(0, max(int(n_tokens), 1), size=(2,) + shape)
        return rng.random((2,) + shape)

    xs = [sample(n, sh) for n, sh in zip(model.inputs, shapes)]
    x = xs[0] if len(xs) == 1 else xs
    try:
        y = model.predict(x)
    except Unsupported as exc:
        rec.update(status="refused", detail=str(exc))
        return rec
    except Exception as exc:
        rec.update(status="error", detail=f"{type(exc).__name__}: {exc}"[:200])
        return rec
    y = np.asarray(y)
    rec.update(status="ran", output_shape=list(y.shape),
               finite=bool(np.all(np.isfinite(y))))
    return rec


def main(argv):
    root = argv[1]
    paths = []
    for dirpath, _d, files in os.walk(root):
        for f in files:
            if f.lower().endswith((".h5", ".hdf5", ".keras")):
                paths.append(os.path.join(dirpath, f))
    rng = np.random.default_rng(0)
    out = [attempt(p, rng) for p in sorted(paths)]

    import collections
    counts = collections.Counter(r["status"] for r in out)
    for r in out:
        if r["status"] in ("no architecture carried",):
            continue
        rel = os.path.relpath(r["artifact"], root)
        print(f"{r['status']:<22} {rel[:62]:<64}{r.get('detail') or ''}")
    print()
    for k, v in counts.most_common():
        print(f"  {k:<26}{v}")
    blockers = collections.Counter(r["detail"] for r in out if r["status"] == "refused")
    if blockers:
        print("\n  refusals by cause:")
        for k, v in blockers.most_common():
            print(f"    {v:>3}  {k}")
    if len(argv) > 2:
        json.dump(out, open(argv[2], "w", encoding="utf-8"), indent=1)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
