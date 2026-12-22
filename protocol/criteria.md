# Audit protocol — criteria

**Status:** frozen
**Version:** 1.2
**Frozen on:** 2026-12-21 (amended 2026-12-22, section 11)
**Applies to:** all tools audited in `audits/`

This document fixes the rules before any tool is audited. Amendments are recorded in
section 11 with a date and a reason, and the version is incremented. Criteria are never
changed silently, and never in response to a result we did not like.

Written in English because it is the document reviewers will read and the paper will cite.
`criteria.ja.md` is a Japanese translation kept in step with this file; where they differ,
this file governs.

---

## 1. Research question

Can a published CRISPR/Cas off-target predictor be reproduced from the artifacts its paper
points to?

The object of study is the artifact, not the researcher and not the method's accuracy. A tool
that cannot be run cannot be evaluated for accuracy, so this audit is prior to any accuracy
comparison, not a substitute for one.

These tools sit across three layers at once: a claim of in-vivo contribution (narrowing which
genomic sites need experimental verification), a peer-reviewed publication, and distributed
software. A defect visible in only one layer reads as a minor inconvenience; read against the
in-vivo claim it reads differently. This is why L3 and L4 are in scope and not treated as
engineering detail.

## 2. Inclusion criteria

A tool is included only if all four hold.

1. Published as a peer-reviewed paper. Preprints alone are excluded.
2. Off-target site prediction for CRISPR/Cas is claimed as a principal contribution.
3. The paper or its supplementary material gives a source-code location.
4. Published 2020 or later.

Tools failing (3) are out of scope. Not publishing code is a different problem and is not
counted as an audit failure here.

Target sample: 10 to 15 tools. Fewer and the distribution says nothing; more and the per-tool
procedure gets thin.

## 3. Search procedure

The tool list is fixed before auditing begins, by:

- structured queries on PubMed and Google Scholar, and
- the tool tables of existing review articles.

Query strings, databases and execution dates are recorded in `protocol/search-log.md`. No
tool is added to the list after auditing begins. A tool discovered later is recorded in the
search log as a known omission and left for a subsequent study.

## 4. Reproducibility levels

Cumulative: a level cannot be reached without the level below it.

| Level | Question | Reached when |
|---|---|---|
| L0 | Are the artifacts retrievable? | The repository or archive the paper points to can be obtained |
| L1 | Does the environment build? | From a clean clone, dependencies resolve following the documented procedure |
| L2 | Does the code load? | Principal modules import and the model class instantiates |
| L3 | Do the published weights load? | The distributed checkpoint loads as a `state_dict` into the published architecture |
| L4 | Do the published metrics reproduce? | On the supplied test data, reported metrics reproduce within tolerance (§8) |
| L5 | Does it generalise? | Performance comparable to the reported level on a public NGS dataset the paper did not use |

L4 is the primary outcome. L5 is reported only for tools that reach it, as a supplement,
because it introduces evaluation-design questions beyond the scope of this audit.

L0 to L2 are defined to be comparable with Mangul et al. (2019), PLoS Biology 17(6):e3000333,
which tested installability of 98 omics tools. L3 and L4 extend past that study, which
confirmed success as "runs without error on an example dataset" and explicitly did not test
reproducibility of published findings.

## 5. Failure mode taxonomy

Fixed for the duration of the audit. New codes are added only after a full pass, as an
amendment, with every earlier tool re-examined against them.

| Code | Failure mode | Level |
|---|---|---|
| D1 | Dependency not declared | L1 / L2 |
| D2 | Dependency not pinned; upstream change breaks it | L1 / L2 |
| P1 | Import path no longer matches the upstream package | L2 |
| P2 | Environment-specific absolute path hard-coded | L2 |
| S1 | Script referenced by documentation is absent | L2 |
| S2 | Documented CLI does not exist or does not parse the documented arguments | L2 |
| W1 | Published weights unavailable | L3 |
| W2 | Published weights do not match the published architecture | L3 |
| T1 | Evaluation data not distributed | L4 |
| T2 | Evaluation procedure underspecified (split, threshold, metric definition) | L4 |
| LIC | Reuse terms not stated | any |
| TIME | Time budget exhausted (§6) — not a defect; recorded as undetermined | any |

`TIME` is never reported as a failure of the tool. It is a limit of this audit.

## 6. Time budget

Per tool, measured as hands-on time by one auditor:

- **L0 to L2: 2 hours.** Matches the per-tool limit in Mangul et al. (2019), so our
  installability figures stay comparable with theirs.
- **L3 to L4: a further 4 hours.** These levels are not covered by that study and need more
  room; weight loading and metric reproduction involve steps installation does not.

On exhaustion, stop, record `TIME`, and mark the level undetermined rather than failed.
Compute time spent waiting (downloads, training, long inference) is excluded from the budget;
only hands-on work counts, and wall-clock time is recorded separately.

The auditor does not patch the tool to get further. Defects found are reported upstream
(§10), but the recorded level is the level reached with the artifacts as published.

## 7. Environment

- Audits run in GitHub Actions on `ubuntu-latest`, from a clean checkout, with no
  preinstalled scientific stack beyond the runner image.
- Each tool gets `audits/<tool>/Dockerfile` pinning the environment used.
- Where a step cannot run in Actions (checkpoint size, access restrictions, GPU), it is run
  locally, and the environment and reason are recorded in `audits/<tool>/notes.md`.
- Weights themselves are never committed. For L3, commit the `state_dict` key list and
  tensor shapes only.
- Before inspecting a downloaded artifact, verify its checksum against the one the deposit
  publishes, and record both in the audit notes. Without this the audit cannot claim to have
  examined the distributed artifact rather than a corrupted or substituted copy.

## 8. Tolerance at L4

A reported metric counts as reproduced when:

- it falls within the variability the paper itself reports (confidence interval, standard
  deviation across folds), where such a figure is given; otherwise
- it falls within 0.01 absolute of the reported value for bounded metrics (AUROC, AUPRC,
  F1, accuracy).

Where the paper reports neither variability nor a reproducible split, record `T2` and mark
L4 undetermined. Do not guess a split.

## 9. Record format

One `audits/<tool>/audit.yml` per tool. Machine-readable so that aggregate figures in the
paper are generated, never typed by hand.

```yaml
tool: CCLMoff
paper_doi: 10.1038/s42003-025-08275-6
repository: https://github.com/duwa2/CCLMoff
deposit_doi: 10.6084/m9.figshare.27080566.v2
commit_audited: 77d7acd
audited_on: 2026-12-22
level_reached: L2
artifacts:
  - role: model_weights
    name: CCLMoff_V1.ckpt
    bytes: 568774755
    digest: {md5: 80b311715969524a3972ab75928f3969}
    publisher_digest: {md5: 80b311715969524a3972ab75928f3969}
    publisher_digest_source: figshare article 27080566 file metadata, retrieved 2026-12-22
    match: true
levels:
  L0: {status: pass}
  L1: {status: fail, codes: [D1, D2]}
  L2: {status: fail, codes: [P1, P2, S1, S2]}
  L3: {status: fail, codes: [W2], note: checkpoint holds a different model; md5 verified}
  L4: {status: undetermined, codes: [LIC], note: not reachable, L3 failed}
hands_on_minutes: {l0_l2: 95, l3_l4: 0}
license: MIT
upstream_report: https://github.com/duwa2/CCLMoff/issues/4
```

`deposit_doi` is required whenever weights or data are distributed separately from the
repository, because the repository commit does not identify them.

`artifacts` records every separately distributed file the audit examined: weights,
evaluation data, and anything else the tool cannot be run or checked without. Section 7
already requires the checksum to be verified against the deposit's published value before
the file is inspected; this records the result of that verification in fields rather than in
prose, so it can be read mechanically. `publisher_digest_source` names where the published
value was read and when, because a deposit can be revised. `match: false` is a finding in
its own right and is noted alongside. Where no artifact is distributed separately, the list
is empty.

`status` is one of `pass`, `fail`, `undetermined`. `undetermined` is used for a level neither
confirmed nor refuted by this audit, including anything known only from third-party reports.
A third-party report is never recorded as our own finding.

## 10. Conduct

- Report defects upstream before using them as material. Open an issue, or comment on an
  existing one, and offer a pull request where the fix is unambiguous.
- Notify each tool's authors at least 14 days before publication and accept corrections.
  Corrections received and their disposition are recorded in the repository.
- Cite the repository's own record — issues, commits, README — not social media or private
  correspondence.
- Describe artifacts, never people.
- A tool corrected after our audit is reported in its corrected state, with the earlier
  record kept, dated, as an appendix.
- Apply the same protocol to code this project publishes.

## 11. Amendments

| Version | Date | Change | Reason |
|---|---|---|---|
| 1.0 | 2026-12-21 | Initial freeze | — |
| 1.2 | 2026-12-23 | Section 9: add an `artifacts` list to the record format, holding the role, name, size, digest, the publisher's published digest, where that value was read, and whether they match. | The verification itself was already required by section 7 as of v1.1; only its recording place changes, from prose notes to fields. This is a change to the record format and not to any level definition, failure code, threshold or budget, so no earlier record needs re-examining and no conclusion moves. The reason is external: a provenance record for regulatory use must carry artifact identity in a machine-readable form, and a writer cannot lift a checksum out of a prose note. |
| 1.1 | 2026-12-22 | Section 7: require checksum verification against the deposit's published value before inspecting a downloaded artifact. Section 9: `deposit_doi` becomes a required field where weights or data are distributed separately. | Both arose in the CCLMoff pilot. The checksum is what lets the audit state it examined the distributed artifact itself; the repository commit does not identify a separately deposited checkpoint. Neither changes any level definition, threshold or budget, so no earlier record needs re-examining. |
