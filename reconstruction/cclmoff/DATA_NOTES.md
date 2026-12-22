# The deposited dataset does not match the paper's description

Verified 2026-12-22 against `09212024_CCLMoff_dataset.csv` downloaded from
10.6084/m9.figshare.27080566.v2, md5 `2a9be5c69a89c8eee3fdef0c03efae3a`, matching the md5
the deposit publishes. 6,393,373 rows read.

| | Paper states | File contains |
|---|---|---|
| Positives | 82,699 | **39,319** |
| Negatives | 9,521,638 | **6,354,054** |
| sgRNAs | 418 | **282** distinct `sgRNA_type` |
| Detection techniques | 13, named | **12** named, plus 3,282,935 rows with no `Method` |

The data itself is genuine: columns are
`sgRNA_seq,off_seq,read,sgRNA_type,label,chr,Location,Direction,Length,Method,id`, and rows
carry real coordinates and read counts. This is a discrepancy of composition, not of kind.

## The unlabelled block

Just over half the rows (3,282,935) have an empty `Method` and an empty `Length`, carry an
`id`, and are 24 characters long where the labelled rows are 23. They are the
bulge-containing records: 2,321,990 rows across the file contain `-`. The file reads as two
differently formatted sources concatenated — mismatch-only records with method labels, and
bulge records without.

So the unlabelled block is usable for training. It is not usable for any analysis that
needs to know which assay a row came from.

## Two reported experiments cannot be reproduced from this file

`CIRCLE-seq` and `DIG-seq` do not appear among the `Method` values at all. The paper's
external validation on DIG-seq (AUROC 0.985, AUPRC 0.720) and its generalisation experiment
training on CIRCLE-seq and testing on GUIDE-seq both depend on identifying those rows.
Neither can be run against the deposited file as it stands. `DISCOVER-seq` appears as
`DIS-seq` (37,564 rows) and `DISCOVER-seq+` as `DISplus-seq` (45 rows).

Positives are also concentrated: 30,623 of 39,319 come from CHANGE-seq alone, and
Extru-seq contributes a single row.

## Possible explanations, none verified

- The file is dated 09/21/2024 and the paper was published 2025-06-06. It may predate the
  final dataset.
- The paper may count positives before deduplication, or across training and external
  validation sets that are deposited separately.
- `sgRNA_type` may not be what the paper counts as an sgRNA.

The authors are the only people who can settle this. It is recorded here as an observation
about the deposit, not as a claim about the work.

## Consequence for the rebuild

Training is still possible, on 39,319 positives and 6,354,054 negatives across 282 guides.
What is not possible is a strict replication: the headline external-validation numbers
cannot be targeted, because the evaluation sets they were computed on are not identifiable
here.

A rebuild therefore reports held-out performance on guides it did not train on, and states
plainly that this is a different evaluation from the paper's.

## Guide-level splitting

Five folds assigned by hashing `sgRNA_type`, so the assignment is reproducible without a
seed. Fold sizes come out uneven because the hash does not balance them:

| Fold | Train rows | Train guides | Test rows | Test guides | Test positives |
|---|---|---|---|---|---|
| 0 | 4,453,786 | 222 | 1,939,587 | 60 | 10,249 |
| 1 | 4,915,923 | 218 | 1,477,450 | 64 | 7,432 |
| 2 | 4,885,535 | 228 | 1,507,838 | 54 | 8,384 |
| 3 | 5,594,049 | 224 | 799,324 | 58 | 9,468 |
| 4 | 5,724,199 | 236 | 669,174 | 46 | 3,786 |

Splitting by guide rather than by row is this rebuild's decision. Rows sharing a guide are
near-duplicates of one another's context, so a random row split puts the same guide in
train and test and inflates every metric. The paper says five-fold cross-validation without
saying what the fold unit is.

At batch size 128 with balanced batches, a fold is about 450 steps per epoch, so roughly
4,500 steps for the paper's 10 epochs. Encoding the whole file takes about a minute.
