# CCLMoff — audit notes

Audited 2026-12-21 against commit `77d7acd` (last upstream commit 2025-04-08).

## Where the time went

95 minutes hands-on across L0–L2. No time spent on L3–L4; the audit stopped at L3 (see
below). Well inside the 2-hour budget.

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

## L3 — undetermined, not failed

Issues [#3](https://github.com/duwa2/CCLMoff/issues/3) (2025-08-08) and
[#4](https://github.com/duwa2/CCLMoff/issues/4) (2026-05-27), both open with no reply, report
that the Figshare checkpoint does not match the published architecture. #4 lists keys
`encoder.latent_spectrum`, `encoder.peak_encoder.mz_encoder.*` and
`encoder.transformer_encoder.layers.*`.

Those names belong to the tandem mass spectrometry lineage, not to any RNA model:
`latent_spectrum` and `peak_encoder` are defined in InstaNovo's spectrum `TransformerEncoder`,
and `peak_encoder` / `transformer_encoder` are depthcharge's spectrum-transformer attributes,
where `peak_encoder` embeds `(m/z, intensity)` pairs.

**This audit did not download the checkpoint.** The reading above is an inference from key
names in a third-party report. L3 is therefore recorded as `undetermined`, not `fail`, and
`W2` is cited rather than observed. Downloading the checkpoint and inspecting the `state_dict`
directly is the open item.

## Upstream

Findings added as a comment on #4 rather than as a new issue, to avoid a third unanswered
report. Four branches prepared on a fork (docs, dependency declaration, import path,
tests + CI), to be opened as pull requests if no reply arrives.
