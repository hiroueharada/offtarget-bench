# CCLMoff — reconstruction specification

The published checkpoint is a different model (see `../../audits/cclmoff/notes.md`), and the
training and inference scripts are absent from the repository. The model therefore cannot be
restored. It can be rebuilt: the architecture is specified in the paper and present in the
code, and the training data is published.

This file collects everything needed to retrain, separating what the paper states, what the
code supplies, and what neither gives.

Source: Du W, Zhao L, Diao K, Zheng Y, Yang Q, Zhu Z, Zhu X, Tang D.
*A versatile CRISPR/Cas9 system off-target prediction tool using language model.*
Commun Biol 8:882 (2025). doi:10.1038/s42003-025-08275-6. PMCID PMC12144082.

## Stated in the paper

**Data.** 82,699 validated off-target sites for 418 sgRNAs, from 13 genome-wide
deep-sequencing techniques across 21 publications, grouped as DNA binding (Extru-seq,
SITE-seq), double-strand break detection (CIRCLE-seq, DISCOVER-seq, DISCOVER-seq+,
CHANGE-seq, BLESS) and repair-product detection (GUIDE-seq, Digenome-seq, DIG-seq, IDLV,
HTGTS, SURRO-seq). Negatives generated with Cas-OFFinder: up to 6 mismatches, plus 1 bulge
where the positive carries a bulge annotation. 9,521,638 negatives.
Deposit: 10.6084/m9.figshare.27080566.v2, file `09212024_CCLMoff_dataset.csv` (715 MB),
columns `sgRNA_seq,off_seq,read,sgRNA_type,label,chr,Location,Direction,Length,Method,id`.

**Encoding.** sgRNA is the "question stem", candidate site the "answer". The DNA site is
converted to pseudo-RNA (T→U). Both are tokenized at nucleotide level and joined by a `[SEP]`
token. The `[CLS]` token of the final layer feeds an MLP that outputs the score.

**Backbone.** 12 transformer blocks initialised from RNA-FM, pretrained on 23 million
RNAcentral sequences. Fine-tuning is implied by the lower learning rate given to the blocks,
though the paper does not use the word.

**Class imbalance.** Bootstrap sampling to equal positives and negatives in each batch. No
loss weighting is described.

**Loss.** Binary cross-entropy.

**Optimisation.** AdamW. Learning rate 5e-4 for the transformer blocks, 1e-3 for the MLP.
Warm-up over the first 5 epochs.

**Schedule.** Batch size 128, 10 epochs, about 3 hours on 8× NVIDIA A100 80GB.

**Evaluation.** Five-fold cross-validation, reported as mean ± SD over five runs with
different seeds. Generalisation by leave-one-dataset-out, and by training on CIRCLE-seq and
testing on GUIDE-seq. Two-sided Student's t-test, P < 0.05.

## Supplied by the code, not the paper

From `my_model.py` in the repository (commit 77d7acd), the MLP head the paper leaves
unspecified:

```
Linear(640, 64) -> Dropout(0.2) -> ELU -> Dropout(0.2) -> Linear(64, 1) -> Sigmoid
```

with Kaiming uniform initialisation on both linear layers, and the backbone loaded through
`rna_fm_t12` (640-dim representations, layer 12, `[CLS]` taken as `seq_emb[:, 0, :]`).

## Stated by neither

These have to be chosen, and the choice recorded, so the rebuild is honest about where it
departs from the original.

- Train/validation/test split ratios; whether a validation set exists separate from the
  five folds
- Early stopping criteria, if any
- The random seed values behind "five runs with different seeds"
- How AUROC and AUPRC were computed: library, pooled versus per-sgRNA, tie handling
- Bootstrap mechanics: with or without replacement, and whether negatives are resampled
  each epoch
- Weight decay for AdamW
- Warm-up shape (linear, cosine) and whether the schedule decays after warm-up
- Cas-OFFinder version and any deduplication of negatives

## Targets to reproduce

Reported in the paper's figures:

| Evaluation | AUROC | AUPRC |
|---|---|---|
| DIG-seq (external) | 0.985 | 0.720 |
| DISCOVER-seq / DISCOVER-seq+ (external) | 0.944 | 0.661 |
| Non-canonical sgRNA length (19, 21 nt) | 0.81 | — |

The GUIDE-seq figure caption reads `AUPRC=0.810, AUROC=0.279` while describing the result as
limited. An AUROC below 0.5 beside an AUPRC of 0.81 is not consistent; the two values appear
to be transposed or mislabelled. Resolve against the figure itself before using this as a
target.

## Compute

Lighter than the reported hardware suggests. Inputs are roughly 50 tokens (two ~23 nt
sequences plus separators); the backbone is 12 layers at 640 dimensions; balanced batches of
128 over 82,699 positives give on the order of 1,300 steps per epoch, so about 13,000 steps
for the full run. The reported 8× A100 80GB for 3 hours is not a floor. A single 24 GB card
should complete a fold, with the full five-fold protocol and five seeds being the real cost.

Budget the data preparation rather than the training: the negatives file is 715 MB and the
bootstrap sampler has to draw from 9.5 million rows per epoch.

## What the rebuild establishes

If the reported metrics reproduce, a tool the field currently cannot use is usable again, and
the weights can be published with a checksum. If they do not reproduce from the paper's own
data and the paper's own architecture, that is a stronger statement than the checkpoint
mix-up: it would mean the published result is not reachable from the published materials.

Either outcome is reported with the gaps above listed, since a rebuild that fills them by
choice is a reimplementation, not a replication.
