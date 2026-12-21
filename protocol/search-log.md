# Search log

Every query used to fix the tool list, with the date it was run. Recorded so the sample can
be reconstructed. Nothing is added to the tool list after auditing begins (criteria §3); a
tool found later is recorded below as a known omission.

## Status: NOT FROZEN

Criteria §3 requires two things: structured queries on PubMed and Google Scholar, **and** the
tool tables of existing review articles. The second is done. The first is not.

The candidate list below is therefore complete enough to audit against but is not yet the
fixed sample. It is recorded now so that what was done, and what was not, is on the record
before any further work.

## Sources used

| Date | Source | What was taken | Purpose |
|---|---|---|---|
| 2026-12-22 | Cao, Brennan, Lee, Park, Bao, *Deep Learning based Models for CRISPR/Cas Off-target Prediction*, **Small Methods** 9(7):e2500122 (2025), [PMC12286732](https://pmc.ncbi.nlm.nih.gov/articles/PMC12286732/), Table 1 | 16 models with architecture, encoding, code URL, year | Primary candidate extraction |
| 2026-12-22 | *CRISPR-Cas9 off-target prediction using deep learning and its bioinformatics tools: a systematic review* (2026) | Distribution form per tool | Cross-check |
| 2026-12-22 | Web search: `CRISPR Cas9 off-target prediction deep learning tool 2024 2025 GitHub` | — | Coverage check |
| 2026-12-22 | Web search: `CRISPR off-target prediction models review CRISPR-Net CRISPR-IP CrisprDNT comparison` | — | Coverage check |
| | PubMed, structured query | *(not yet run — required by criteria §3)* | |
| | Google Scholar, structured query | *(not yet run — required by criteria §3)* | |

## Candidates meeting criteria 2–4

Fourteen tools. Publication venue and peer-review status (criterion 1) still to be confirmed
against each paper.

| Tool | Repository | Year |
|---|---|---|
| CCLMoff | github.com/duwa2/CCLMoff | 2025 |
| CRISPR-BERT | github.com/BrokenStringx/CRISPR-BERT | 2024 |
| CRISPR-M | github.com/lyotvincent/CRISPR-M | 2024 |
| Crispr-SGRU | github.com/BrokenStringx/Crispr-sgru | 2024 |
| CRISPR-DIPOFF | github.com/tzpranto/CRISPR-DIPOFF | 2024 |
| CrisprDNT | github.com/gzrgzx/CRISPR_Data_Imbalance | 2023 |
| piCRISPR | github.com/florianst/picrispr | 2023 |
| CRISPR-IP | github.com/BioinfoVirgo/CRISPR-IP | 2022 |
| GuideHOM | github.com/bakirillov/uace | 2021 |
| CRISPR-OFFT | github.com/Peppags/CRISPRont-CRISPRofft | 2021 |
| dl-offtarget | *(URL printed as `github.cim/dagrate/dl-offtarget` in Cao et al. Table 1 — malformed; to resolve from the paper)* | 2021 |
| CnnCrispr | github.com/LQYoLH/CnnCrispr | 2020 |
| CRISPR-Net | github.com/JasonLinjc/CRISPR-Net | 2020 |
| DL-CRISPR | github.com/yuuuuzhang/DL-CRISPR_offtarget_prediction | 2020 |

## Excluded, with reason

| Tool | Year | Reason |
|---|---|---|
| DeepCRISPR | 2018 | Fails criterion 4 (2020 or later) |
| CNN_std | 2018 | Fails criterion 4 |
| AttnToMismatch_CNN | 2019 | Fails criterion 4 |
| R-CRISPR | 2021 | Fails criterion 3: Cao et al. Table 1 records its code URL as `NA`. Worth noting that the same review evaluates it on six datasets, so a tool with no public code is carried into the comparative literature. Recorded as an observation, not audited. |

## Known omissions

Tools that meet the inclusion criteria but were found after the list was fixed. Carried to a
later installment.

| Date found | Tool | Paper | Why it was missed |
|---|---|---|---|
| | | | |
