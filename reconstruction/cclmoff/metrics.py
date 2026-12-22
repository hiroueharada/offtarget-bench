"""AUROC and AUPRC, implemented here so the metric definition is explicit.

The paper reports both but does not say how they were computed — library, pooled across
sgRNAs or averaged per sgRNA, or how ties are handled (SPEC.md). Those choices move the
numbers, especially at this class ratio, so they are written out rather than delegated.

Convention used here, stated so a reader can disagree with it:

* Scores are pooled across all rows of the evaluation set, not averaged per guide.
* Ties take the mid-rank, which is what a rank-based AUROC must do to stay unbiased when a
  model emits identical scores.
* AUPRC is the step-wise sum used by scikit-learn's ``average_precision_score``, not the
  trapezoid, which over-reports on sparse positives.
"""

from __future__ import annotations

import numpy as np


def _midrank(x: np.ndarray) -> np.ndarray:
    order = np.argsort(x, kind="mergesort")
    ranks = np.empty(len(x), dtype=float)
    sorted_x = x[order]
    i = 0
    while i < len(x):
        j = i
        while j + 1 < len(x) and sorted_x[j + 1] == sorted_x[i]:
            j += 1
        ranks[order[i : j + 1]] = 0.5 * (i + j) + 1.0
        i = j + 1
    return ranks


def auroc(y_true: np.ndarray, scores: np.ndarray) -> float:
    """Rank-based AUROC with mid-ranks for ties."""
    y = np.asarray(y_true).astype(int)
    s = np.asarray(scores, dtype=float)
    n_pos = int((y == 1).sum())
    n_neg = int((y == 0).sum())
    if n_pos == 0 or n_neg == 0:
        return float("nan")
    r = _midrank(s)
    return (r[y == 1].sum() - n_pos * (n_pos + 1) / 2) / (n_pos * n_neg)


def auprc(y_true: np.ndarray, scores: np.ndarray) -> float:
    """Average precision: sum over thresholds of (recall change) x precision."""
    y = np.asarray(y_true).astype(int)
    s = np.asarray(scores, dtype=float)
    n_pos = int((y == 1).sum())
    if n_pos == 0:
        return float("nan")
    order = np.argsort(-s, kind="mergesort")
    y = y[order]
    s = s[order]
    tp = np.cumsum(y)
    fp = np.cumsum(1 - y)
    # Collapse tied scores to a single threshold: a classifier cannot separate samples it
    # gives the same score, so counting them one at a time credits an ordering that is not
    # there. This is what scikit-learn's precision_recall_curve does.
    last = np.r_[np.flatnonzero(np.diff(s)), len(s) - 1]
    tp, fp = tp[last], fp[last]
    precision = tp / np.maximum(tp + fp, 1)
    recall = tp / n_pos
    return float(np.sum(np.diff(np.r_[0.0, recall]) * precision))


def evaluate(y_true: np.ndarray, scores: np.ndarray) -> dict[str, float]:
    y = np.asarray(y_true).astype(int)
    return {
        "auroc": auroc(y, scores),
        "auprc": auprc(y, scores),
        "n": int(len(y)),
        "n_pos": int((y == 1).sum()),
        "positive_rate": float((y == 1).mean()),
    }
