"""Reproduce CnnCrispr's published example output with the independent interpreter.

This repository publishes its example input already encoded, so even the
encoder is the authors' own: the file carries the integer token sequence the
model consumes. Only the implementation that turns those tokens into a score
is substituted.
"""

from __future__ import annotations

import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "analysis"))
from run_keras_model import Model  # noqa: E402
from paths import artifact_root  # noqa: E402


def main(argv):
    repo = argv[1] if len(argv) > 1 else os.path.join(
        artifact_root(), "LQYoLH", "CnnCrispr", "CnnCrispr_final")
    rows = [l.strip().split(",") for l in
            open(os.path.join(repo, "input_example.txt"), encoding="utf-8")
            if l.strip()]
    tokens = np.array([[int(v) for v in r[3:]] for r in rows])

    out_lines = [l.rstrip("\n") for l in
                 open(os.path.join(repo, "output_example.txt"), encoding="utf-8")
                 if l.strip()]
    published = np.array([[float(v) for v in l.split("\t")[2:4]]
                          for l in out_lines[1:]])

    print(f"tokens {tokens.shape}, published rows {published.shape}")
    model = Model.from_artifact(os.path.join(repo, "Model_save/CnnCrispr_model.h5"))
    mine = np.asarray(model.predict(tokens))
    print(f"model output {mine.shape}")

    n = min(len(mine), len(published))
    d = np.abs(published[:n] - mine[:n])
    print(f"  rows compared {n}   max |diff| {d.max():.3e}   "
          f"median |diff| {np.median(d):.3e}")
    for i in range(min(4, n)):
        print(f"    published {published[i][0]:>14.8f} {published[i][1]:>14.3e}"
              f"   ours {mine[i][0]:>14.8f} {mine[i][1]:>14.3e}")
    ok = d.max() < 1e-5
    print(f"\nagreement at float32 resolution: {'yes' if ok else 'NO'}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
