"""Tests for the data layer. No PyTorch, no GPU, no dataset file needed."""
import numpy as np
import pandas as pd
import pytest

from data import (CLS, PAD, SEP, BalancedSampler, encode_pair, guide_folds,
                  make_split, to_pseudo_rna)


def test_pseudo_rna():
    assert to_pseudo_rna("GGGTGGGGGGAGTTTGCTCCTGG") == "GGGUGGGGGGAGUUUGCUCCUGG"


def test_encode_shape_and_markers():
    ids = encode_pair("GGGT", "GGAT", max_len=16)
    assert len(ids) == 16
    assert ids[0] == CLS
    assert ids.count(SEP) == 2
    assert ids[-1] == PAD


def test_encode_handles_bulge():
    ids = encode_pair("GAACACA-AAGCATAGACTGCAGG", "ATACACACAAGCACAGACTGCAGG", max_len=64)
    assert len(ids) == 64


def test_encode_rejects_overlong_pair():
    with pytest.raises(ValueError):
        encode_pair("A" * 40, "C" * 40, max_len=64)


def test_guide_folds_are_deterministic_and_cover_all_folds():
    guides = [f"GUIDE{i}" for i in range(200)]
    a = guide_folds(guides, 5)
    b = guide_folds(list(reversed(guides)), 5)
    assert a == b
    assert set(a.values()) == {0, 1, 2, 3, 4}


def test_split_shares_no_guide_between_train_and_test():
    df = pd.DataFrame({
        "sgRNA_type": [f"G{i % 50}" for i in range(500)],
        "sgRNA_seq": ["ACGT"] * 500,
        "off_seq": ["ACGT"] * 500,
        "label": [i % 2 for i in range(500)],
        "Method": ["GUIDE-seq"] * 500,
    })
    split = make_split(df, fold=0)
    assert set(split.train["sgRNA_type"]) & set(split.test["sgRNA_type"]) == set()
    assert len(split.train) + len(split.test) == len(df)


def test_sampler_batches_are_balanced():
    labels = np.array([1] * 100 + [0] * 10_000)
    sampler = BalancedSampler(labels, batch_size=64, seed=0)
    for idx in sampler.epoch():
        assert len(idx) == 64
        assert (labels[idx] == 1).sum() == 32


def test_sampler_draws_different_negatives_each_epoch():
    labels = np.array([1] * 50 + [0] * 5_000)
    sampler = BalancedSampler(labels, batch_size=32, seed=0)
    first = np.concatenate(list(sampler.epoch()))
    second = np.concatenate(list(sampler.epoch()))
    assert not np.array_equal(np.sort(first), np.sort(second))


def test_sampler_rejects_odd_batch_size():
    with pytest.raises(ValueError):
        BalancedSampler(np.array([1, 0]), batch_size=7)
