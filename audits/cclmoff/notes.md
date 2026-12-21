# CCLMoff — audit notes

Audited 2026-12-21 against commit `77d7acd` (last upstream commit 2025-04-08).

## Where the time went

95 minutes hands-on across L0–L2, inside the 2-hour budget. A further 40 minutes on L3,
once the deposit's host was reachable. L4 was not attempted: levels are cumulative.

## L1 and L2

The documented install fails on a clean clone. Four distinct causes, each independently
sufficient:

- `rna-fm` is imported but declared in neither `requirement.txt` nor `environment.yml` (D1).
- The README says `pip install -r requirements.txt`; the file is `requirement.txt` (D1).
- `my_model.py` does `from rnafm.fm import pretrained` after `sys.path.append("/mnt/")`. The
  published package installs as `fm` (P1, P2).
- The loader `esm1b_rna_t12` no longer exists upstream; it was renamed `rna_fm_t12` (D2).

Verified in CI on a fork that `rna-fm==0.2.2` resolves and installs, and that correcting the
four causes takes the repository to L2: five import smoke tests pass.

Scripts and directories referenced by the documentation but absent: `train.py`,
`inference.py`, `main.py`, `models/`, `checkpoints/`, `data/`, `Dockerfile` (S1, S2).

## L3 — fail, verified directly

`CCLMoff_V1.ckpt` was downloaded from the deposit
([10.6084/m9.figshare.27080566.v2](https://doi.org/10.6084/m9.figshare.27080566.v2)) on
2026-12-22. Its md5 is `80b311715969524a3972ab75928f3969`, matching the md5 the deposit
publishes, so this is the distributed artifact unaltered.

The file holds **541 keys**, none of them belonging to the `ProtRNA` class in `my_model.py`.
`rna_model`, `dense1` and `dense2` are all absent. What is present:

| Prefix | Keys | What it is |
|---|---|---|
| `decoder.` | 309 | `aa_encoder`, `charge_encoder`, `mass_encoder`, `pos_encoder` |
| `encoder.` | 207 | `latent_spectrum`, `peak_encoder.mz_encoder.{sin,cos}_term`, `peak_encoder.int_encoder`, `transformer_encoder.layers.*` |
| `epoch_loop.` | 9 | Lightning training state |

The checkpoint also carries amino-acid modification masses as vocabulary entries —
`C+57.021` (carbamidomethyl), `M+15.995` (oxidation), `N+0.984` and `Q+0.984` (deamidation),
`+42.011` (acetylation), `+43.006` (carbamylation), `-17.027` (pyroglutamate) — and seven
training-checkpoint paths of the form:

```
/home/weijk/denovo/fragnovo_GLEAM_CIRT/checkpoint/08292024/epoch=19-step=350000.ckpt
```

Peak encoders over `(m/z, intensity)`, a decoder over amino acids and precursor charge,
proteomics modification masses, and a training directory named `denovo` together identify
this as a **de novo peptide sequencing model**. It is not a CRISPR off-target predictor and
cannot be loaded into the published architecture.

This confirms what issues [#3](https://github.com/duwa2/CCLMoff/issues/3) (2025-08-08) and
[#4](https://github.com/duwa2/CCLMoff/issues/4) (2026-05-27) reported, both still open with
no reply. L3 is recorded as `fail` with `W2` observed, not cited.

## The data is correct; only the weights are wrong

The same deposit carries `09212024_CCLMoff_dataset.csv` (715 MB). Its header is
`sgRNA_seq,off_seq,read,sgRNA_type,label,chr,Location,Direction,Length,Method,id` and its
rows are genuine GUIDE-seq off-target records. So the deposit holds the right dataset
alongside an unrelated model file, which reads as one file uploaded in error rather than a
wrong deposit.

An earlier draft of this record cited `T1` (evaluation data not distributed). That was
wrong and has been withdrawn: the data is distributed, just not where `run_inference.sh`
looks for it.

The deposit states no licence (`license: None` in its metadata), so `LIC` applies to both
the data and the weights. The repository itself is MIT.

Timing worth noting: the deposit was published 2024-10-03 and the paper was accepted
2025-05-22. The weights have not been updated since seven months before acceptance.

## Upstream

Findings added as a comment on #4 rather than as a new issue, to avoid a third unanswered
report. Four branches prepared on a fork (docs, dependency declaration, import path,
tests + CI), to be opened as pull requests if no reply arrives.
