# Search log

Every query used to fix the tool list, with the date it was run. Recorded so the sample can
be reconstructed. Nothing is added to the tool list after auditing begins (criteria §3); a
tool found later is recorded below as a known omission.

## Status: NOT FROZEN

Criteria §3 requires structured queries on PubMed and Google Scholar **and** the tool tables
of existing review articles. Review tables: done. PubMed: run, 72 records returned, of which
the first 39 by publication date have been screened on title. Google Scholar: not run.

Screening of the remaining 33 records, and confirmation of criterion 1 for every candidate
against its own paper, must finish before the list is frozen.

## Sources used

| Date | Source | What was taken | Purpose |
|---|---|---|---|
| 2026-12-22 | Cao, Brennan, Lee, Park, Bao, *Deep Learning based Models for CRISPR/Cas Off-target Prediction*, **Small Methods** 9(7):e2500122 (2025), [PMC12286732](https://pmc.ncbi.nlm.nih.gov/articles/PMC12286732/), Table 1 | 16 models with architecture, encoding, code URL, year | Primary candidate extraction |
| 2026-12-22 | *CRISPR-Cas9 off-target prediction using deep learning and its bioinformatics tools: a systematic review* (2026) | Distribution form per tool | Cross-check |
| 2026-12-22 | Web search: `CRISPR Cas9 off-target prediction deep learning tool 2024 2025 GitHub` | — | Coverage check |
| 2026-12-22 | Web search: `CRISPR off-target prediction models review CRISPR-Net CRISPR-IP CrisprDNT comparison` | — | Coverage check |
| 2026-12-22 | PubMed, structured query (below) | 72 records; 39 screened on title | Primary search |
| | Google Scholar, structured query | *(not yet run — required by criteria §3)* | |

### PubMed query as run, 2026-12-22

```
(CRISPR[Title/Abstract]) AND (off-target[Title/Abstract])
AND (prediction[Title/Abstract] OR predictor[Title/Abstract])
AND ("deep learning"[Title/Abstract] OR "machine learning"[Title/Abstract]
     OR "neural network"[Title/Abstract])
AND 2020:2026[dp]
```

72 records. Sorted by publication date; the 39 most recent screened on title so far.

## Candidates added by the PubMed search

Tools post-dating Cao et al.'s table (2025), found in the screened records. Repositories not
yet located; criterion 3 unconfirmed for all of them.

| Tool | Paper | PMID |
|---|---|---|
| CRISCross | Jobson Pargeter W, et al. *Brief Bioinform* 2026 | 43171170 |
| CRISPR-MBTF | Jahangiri-Sisakht A, et al. *Brief Bioinform* 2026 | 42261185 |
| CrisprPr | Wu Y, et al. *Brief Bioinform* 2026 | 41911152 |
| CRISPR-MFH | Zheng Y, et al. *Genes (Basel)* 2025 | 40282347 |
| (DNABERT + epigenetic features) | Kimata K, et al. *PLoS One* 2025 | 41223195 |
| (similarity-based transfer learning) | Charlier J, et al. *PLoS Comput Biol* 2025 | 41134871 |
| CrisprBERT | Sari O, et al. *Bioinform Adv* 2024 | 39758829 |
| CRISPR-MCA | Yang Y, et al. *PLoS Comput Biol* 2024 | 39226304 |

The sample will therefore exceed the 10–15 target of criteria §2. Narrowing it is a decision
to be recorded here before freezing, not made silently during auditing.

One screened record is marked **Retracted** (Basarali MK, et al. *Funct Integr Genomics*
2025, PMID 41136797). Not a tool paper, so not a candidate; recorded as an observation about
the literature.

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
