# offtarget-bench

A reproducibility audit of published CRISPR/Cas off-target prediction tools.

The question is not which tool predicts best. It is whether a published tool can be
reproduced at all from the artifacts its paper points to — installed, loaded, run with its
own distributed weights, and checked against its own reported numbers.

**Scope boundaries.** This project works in silico only. It does not conduct, advise on or
describe genome editing in humans, and makes no clinical recommendation. A prediction
model's output is a ranking of sites that need experimental verification, never evidence of
safety; every artifact here states that.

## How it works

Each tool gets a level from L0 (artifacts retrievable) to L5 (generalises to independent
data), a set of failure-mode codes, and a time-budgeted audit run in CI from a clean
checkout. The rules were fixed before any tool was audited.

- `protocol/criteria.md` — inclusion criteria, levels, failure modes, time budget,
  tolerances. Frozen; amendments are logged in it. Japanese translation in
  `protocol/criteria.ja.md`.
- `protocol/search-log.md` — the queries that fixed the tool list.
- `audits/<tool>/audit.yml` — one machine-readable record per tool.
- `analysis/aggregate.py` — generates the figures the paper reports from those records.
- `analysis/inspect_checkpoint.py` — reports a published checkpoint's `state_dict` keys, for
  L3. Works without PyTorch by disassembling the archive's pickle, so it reads a checkpoint
  without executing it.
- `harvest/artifacts.json` — the artifact manifest: repository, commit, path and SHA-256 for
  every artifact and companion file examined.

```bash
pip install -r requirements.txt
python analysis/aggregate.py
python analysis/inspect_checkpoint.py path/to/model.ckpt --expect rna_model --expect dense1
```

Artifacts are not committed. `harvest/artifacts.json` names each one by repository,
commit, path and SHA-256; `harvest/fetch_artifacts.py` retrieves them pinned to those
commits and verifies every digest. **`REPRODUCING.md` is the single path from a clean
checkout to every quantity this project reports.**

## Status

| Tool | Level reached | Record |
|---|---|---|
| CCLMoff | L2 | [audits/cclmoff](audits/cclmoff/audit.yml) |

The tool list is not yet fixed. Auditing starts once `protocol/search-log.md` is filled and
the list is frozen.

## Relation to prior work

Mangul et al. (2019, *PLoS Biology* 17(6):e3000333) tested installability of 98 omics tools,
confirming success as "runs without error on an example dataset". Xu et al. (2026,
arXiv:2603.22018) compare paper text against code semantically, without installing or running
anything. Neither checks whether the distributed weights load into the published architecture,
or whether reported metrics reproduce. That is what L3 and L4 are for.

Kaufmann et al. (*Hum Gene Ther*, 2026, doi:10.1177/10430342261466407) benchmark 14 in silico
off-target tools on 3,827 deep-sequenced sites from the CRISPRoffT database, and report weak
to moderate correlation between prediction scores and indel frequencies, moderate
precision-recall across all tools, and about 77% recall among the top 500 candidate sites.
That is the predictive-performance axis, measured on tools they could run. This project asks
the prior question — whether the published artifacts permit the evaluation at all — and the
two are complementary: where a benchmark reports results for a tool whose artifacts do not
reproduce, the gap belongs in the record.

Cao et al. (*Deep Learning Based Models for CRISPR/Cas Off-Target Prediction*) evaluate six of
these models — CRISPR-Net, CRISPR-IP, R-CRISPR, CRISPR-M, CrisprDNT and Crispr-SGRU — on six
public datasets. That is a performance comparison: it reports how well the models predict,
not whether a reader can reproduce them from the published artifacts. The two questions come
apart, and where a comparison reports results for a tool we cannot run, that gap is itself a
finding worth recording.

L0–L2 definitions and the 2-hour budget match Mangul et al. so installability figures stay
comparable.

## Reporting defects upstream

Defects are reported to the tool's maintainers before being used as material, and authors are
notified at least 14 days before publication (`protocol/criteria.md` §10). The same protocol
applies to code this project publishes.

## Licence

Code (`analysis/`, workflows): MIT, see `LICENSE`.
Audit records, protocol and documentation (`audits/`, `protocol/`, `README.md`): CC0 1.0, see
`LICENSE-DATA`.
