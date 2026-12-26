"""Reproduce DL-CRISPR's published predictions with the independent interpreter.

The repository publishes 225 on/off pairs, the ten models its script ensembles,
and the prediction file that script wrote. The encoder is reimplemented from the
published source rather than imported, so nothing from the artifact is executed.
"""

from __future__ import annotations

import csv
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "analysis"))
from run_keras_model import Model  # noqa: E402
from paths import artifact_root  # noqa: E402

ALPHABET = "ACGT"
PAIRS = ("AC", "AG", "AT", "CA", "CG", "CT", "GA", "GC", "GT", "TA", "TC", "TG")


def onehot(seq):
    out = np.zeros((4, 20))
    for i in range(20):
        out[ALPHABET.index(seq[i])][i] = 1
    return out


def mismatch(on, off):
    out = np.zeros((12, 20))
    for j in range(20):
        if on[j] != off[j]:
            out[PAIRS.index(on[j] + off[j])][j] = 1
    return out


def encode(on, off):
    return np.concatenate((onehot(on), onehot(off), mismatch(on, off)), axis=0)


def main(argv):
    repo = argv[1] if len(argv) > 1 else os.path.join(
        artifact_root(), "yuuuuzhang", "DL-CRISPR_offtarget_prediction")
    rows = list(csv.DictReader(open(os.path.join(repo, "input_example/test_pos.csv"),
                                    encoding="utf-8")))
    published = [float(r[0]) for r in
                 csv.reader(open(os.path.join(repo, "output/pred_results.csv"),
                                 encoding="utf-8")) if r]

    x = np.array([encode(r["ontarget"], r["offtarget"]) for r in rows])
    x = x.reshape(len(x), 20, 20, 1)
    print(f"inputs {x.shape}, published predictions {len(published)}")

    total = np.zeros((len(x), 2))
    for i in range(10):
        m = Model.from_artifact(os.path.join(repo, f"model/m{i}.h5"))
        total += np.asarray(m.predict(x))
    theirs = np.array(published)

    # The script ensembles by averaging. The published values exceed 1, which
    # is not a reason to doubt that: the models end in a linear unit, not a
    # normalised one, so a mean of ten of them is not bounded by 1.
    mine = total[:, 0] / 10
    d = np.abs(theirs - mine)
    print(f"  pairs {len(theirs)}   max |diff| {d.max():.3e}   "
          f"median |diff| {np.median(d):.3e}")
    for i in range(4):
        print(f"    published {theirs[i]:>12.8f}   ours {mine[i]:>12.8f}")
    ok = d.max() < 1e-5
    print(f"\nagreement at float32 resolution: {'yes' if ok else 'NO'}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
