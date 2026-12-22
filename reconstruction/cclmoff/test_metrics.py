"""Metric tests, including agreement with scikit-learn where it is installed."""
import numpy as np
import pytest

from metrics import auprc, auroc, evaluate

sklearn = pytest.importorskip("sklearn.metrics", reason="scikit-learn not installed")


def test_perfect_separation():
    y = np.array([0, 0, 1, 1])
    s = np.array([0.1, 0.2, 0.8, 0.9])
    assert auroc(y, s) == pytest.approx(1.0)
    assert auprc(y, s) == pytest.approx(1.0)


def test_inverted_separation():
    y = np.array([0, 0, 1, 1])
    s = np.array([0.9, 0.8, 0.2, 0.1])
    assert auroc(y, s) == pytest.approx(0.0)


def test_all_scores_tied_gives_half():
    y = np.array([0, 1, 0, 1])
    s = np.full(4, 0.5)
    assert auroc(y, s) == pytest.approx(0.5)


def test_single_class_is_nan():
    assert np.isnan(auroc(np.zeros(5), np.random.rand(5)))
    assert np.isnan(auprc(np.zeros(5), np.random.rand(5)))


@pytest.mark.parametrize("seed", [0, 1, 2, 3, 4])
def test_matches_sklearn_on_random_data(seed):
    rng = np.random.default_rng(seed)
    y = rng.integers(0, 2, size=2000)
    s = rng.random(2000)
    assert auroc(y, s) == pytest.approx(sklearn.roc_auc_score(y, s), abs=1e-10)
    assert auprc(y, s) == pytest.approx(sklearn.average_precision_score(y, s), abs=1e-10)


@pytest.mark.parametrize("seed", [0, 1, 2])
def test_matches_sklearn_with_heavy_ties_and_rare_positives(seed):
    """The realistic case: 0.6% positives and a model emitting coarse scores."""
    rng = np.random.default_rng(seed)
    y = (rng.random(5000) < 0.006).astype(int)
    if y.sum() == 0:
        y[0] = 1
    s = rng.integers(0, 20, size=5000) / 20.0
    assert auroc(y, s) == pytest.approx(sklearn.roc_auc_score(y, s), abs=1e-10)
    assert auprc(y, s) == pytest.approx(sklearn.average_precision_score(y, s), abs=1e-10)


def test_evaluate_reports_class_balance():
    out = evaluate(np.array([0, 0, 0, 1]), np.array([0.1, 0.2, 0.3, 0.9]))
    assert out["n"] == 4 and out["n_pos"] == 1
    assert out["positive_rate"] == pytest.approx(0.25)
