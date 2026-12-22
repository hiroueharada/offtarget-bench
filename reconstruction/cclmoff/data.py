"""Data layer for the CCLMoff rebuild.

Encoding and splitting only — no PyTorch, so this runs and is testable anywhere.
`train.py` imports from here.

Design decisions this file makes, which the paper does not state (see SPEC.md):

* **Splitting is by guide, not by row.** Rows sharing an `sgRNA_type` are near-duplicates
  of one another's context; splitting them at random puts the same guide in train and test
  and inflates every metric. With 282 guides in the deposited file, guide-level splitting is
  the only honest option. The paper says five-fold cross-validation without saying what the
  fold unit is.
* **Negatives are resampled every epoch.** Balanced batches over 6.35M negatives otherwise
  show the model a fixed 0.6% of them.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass

import numpy as np
import pandas as pd

# Nucleotide vocabulary. '-' marks a bulge, present in the deposited file.
TOKENS = ["<pad>", "<cls>", "<sep>", "A", "C", "G", "U", "-", "<unk>"]
TOK2ID = {t: i for i, t in enumerate(TOKENS)}
PAD, CLS, SEP, UNK = TOK2ID["<pad>"], TOK2ID["<cls>"], TOK2ID["<sep>"], TOK2ID["<unk>"]

COLUMNS = ["sgRNA_seq", "off_seq", "label", "sgRNA_type", "Method"]


def to_pseudo_rna(seq: str) -> str:
    """DNA to pseudo-RNA, as the paper describes: T becomes U."""
    return seq.strip().upper().replace("T", "U")


def encode_pair(sgrna: str, site: str, max_len: int = 64) -> list[int]:
    """[CLS] sgRNA [SEP] site [SEP], padded to max_len."""
    a = [TOK2ID.get(c, UNK) for c in to_pseudo_rna(sgrna)]
    b = [TOK2ID.get(c, UNK) for c in to_pseudo_rna(site)]
    ids = [CLS] + a + [SEP] + b + [SEP]
    if len(ids) > max_len:
        raise ValueError(f"pair longer than max_len={max_len}: {len(ids)}")
    return ids + [PAD] * (max_len - len(ids))


def load(path: str, chunksize: int = 500_000) -> pd.DataFrame:
    """Read the deposited CSV, keeping only the columns the model needs."""
    parts = []
    for chunk in pd.read_csv(path, chunksize=chunksize, dtype=str, low_memory=False):
        chunk = chunk[COLUMNS].copy()
        chunk["label"] = pd.to_numeric(chunk["label"], errors="coerce")
        chunk = chunk.dropna(subset=["sgRNA_seq", "off_seq", "label", "sgRNA_type"])
        chunk["label"] = chunk["label"].astype(np.int8)
        parts.append(chunk)
    return pd.concat(parts, ignore_index=True)


def guide_folds(guides: list[str], n_folds: int = 5) -> dict[str, int]:
    """Assign each guide to a fold, deterministically from its own name.

    Hashing the guide rather than shuffling with a seed means the assignment is
    reproducible without recording a seed, and is stable if the file gains rows.
    """
    out = {}
    for g in sorted(set(guides)):
        digest = hashlib.sha256(g.encode()).hexdigest()
        out[g] = int(digest, 16) % n_folds
    return out


@dataclass
class Split:
    train: pd.DataFrame
    test: pd.DataFrame
    fold: int
    n_train_guides: int
    n_test_guides: int


def make_split(df: pd.DataFrame, fold: int, n_folds: int = 5) -> Split:
    folds = guide_folds(df["sgRNA_type"].tolist(), n_folds)
    assigned = df["sgRNA_type"].map(folds)
    test = df[assigned == fold]
    train = df[assigned != fold]
    return Split(
        train=train,
        test=test,
        fold=fold,
        n_train_guides=train["sgRNA_type"].nunique(),
        n_test_guides=test["sgRNA_type"].nunique(),
    )


class BalancedSampler:
    """Yield index batches with equal positives and negatives.

    The paper's bootstrap: each batch is half positives, half negatives. Negatives are
    drawn without replacement within an epoch and reshuffled across epochs, so the model
    sees a different slice of them each time.
    """

    def __init__(self, labels: np.ndarray, batch_size: int = 128, seed: int = 0):
        if batch_size % 2:
            raise ValueError("batch_size must be even")
        self.pos = np.flatnonzero(labels == 1)
        self.neg = np.flatnonzero(labels == 0)
        if len(self.pos) == 0 or len(self.neg) == 0:
            raise ValueError("need both positives and negatives")
        self.half = batch_size // 2
        self.rng = np.random.default_rng(seed)

    def __len__(self) -> int:
        return len(self.pos) // self.half

    def epoch(self):
        pos = self.rng.permutation(self.pos)
        neg = self.rng.choice(self.neg, size=len(self.pos), replace=len(self.neg) < len(self.pos))
        for i in range(len(self)):
            s = slice(i * self.half, (i + 1) * self.half)
            yield np.concatenate([pos[s], neg[s]])
