"""Reproduce CRISPR-Net's published scores with the independent interpreter.

The repository publishes six on/off sequence pairs and the scores its own
script produced for them. That pair of files is a ground truth no reader can
argue with: the inputs are the authors', the outputs are the authors', and the
only thing substituted is the implementation that connects them.

The encoder is reimplemented here from the published source rather than
imported, so no code from the artifact is executed. The reimplementation is
one-to-one with Encoder_sgRNA_off.py and is the part of this check most worth
reviewing.
"""

from __future__ import annotations

import csv
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "analysis"))
from run_keras_model import Model  # noqa: E402
from paths import artifact_root  # noqa: E402

BASES = {"A": [1, 0, 0, 0, 0], "T": [0, 1, 0, 0, 0], "G": [0, 0, 1, 0, 0],
         "C": [0, 0, 0, 1, 0], "_": [0, 0, 0, 0, 1], "-": [0, 0, 0, 0, 0]}
DIRECTION = {"A": 5, "G": 4, "C": 3, "T": 2, "_": 1}
LENGTH = 24


def encode_pair(on_seq, off_seq):
    """One 24x7 code, as Encoder_sgRNA_off.Encoder.encode_on_off_dim7 builds it."""
    on = "-" * (LENGTH - len(on_seq)) + on_seq
    off = "-" * (LENGTH - len(off_seq)) + off_seq
    rows = []
    for i, (on_b, off_b) in enumerate(zip(on, off)):
        # An N in the guide takes the off-target's base, in the code and in
        # the direction comparison alike.
        on_eff = off_b if on_b == "N" else on_b
        diff = np.bitwise_or(np.array(BASES[on_eff]), np.array(BASES[off_b]))
        direction = np.zeros(2, dtype=int)
        if on_eff != "-" and off_b != "-" and DIRECTION[on_eff] != DIRECTION[off_b]:
            direction[0 if DIRECTION[on_eff] > DIRECTION[off_b] else 1] = 1
        rows.append(np.concatenate((diff, direction)))
    return np.array(rows)


def main(argv):
    repo = argv[1] if len(argv) > 1 else os.path.join(
        artifact_root(), "JasonLinjc", "CRISPR-Net")
    weights = os.path.join(repo, "code/scoring_models",
                           "CRISPR_Net_CIRCLE_elevation_SITE_weights.h5")
    config = os.path.join(repo, "code/scoring_models",
                          "CRISPR_Net_CIRCLE_elevation_SITE_structure.json")
    published = os.path.join(repo, "results/CRISPR_net_results.csv")

    rows = list(csv.DictReader(open(published, encoding="utf-8")))
    codes = np.array([encode_pair(r["on_seq"], r["off_seq"]) for r in rows])
    codes = codes.reshape((len(rows), 1, LENGTH, 7))

    model = Model.from_artifact(weights, config)
    mine = np.asarray(model.predict(codes)).ravel()
    theirs = np.array([float(r["CRISPR_Net_score"]) for r in rows])

    print(f"{'on_seq':<26}{'off_seq':<26}{'published':>12}{'ours':>14}{'diff':>12}")
    worst = 0.0
    for r, t, m in zip(rows, theirs, mine):
        d = abs(t - m)
        worst = max(worst, d)
        print(f"{r['on_seq']:<26}{r['off_seq']:<26}{t:>12.8f}{m:>14.8f}{d:>12.2e}")
    print(f"\npairs: {len(rows)}   largest absolute difference: {worst:.3e}")
    # The published scores are stored at float32 precision, so agreement is
    # asserted at that resolution rather than at float64.
    ok = worst < 1e-6
    print("agreement at float32 resolution:", "yes" if ok else "NO")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
