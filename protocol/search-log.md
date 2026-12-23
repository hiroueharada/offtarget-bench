# Search log

Every query used to fix the tool list, with the date it was run. Recorded so the sample can
be reconstructed. Nothing is added to the tool list after auditing begins (criteria §3); a
tool found later is recorded below as a known omission.

## Status: NOT FROZEN

The protocol is a design draft as of 2026-12-23 and the tool list is still moving. Both are
frozen together, once, when the list is complete, and registered then — the freeze is a
single dated event with a third-party record, not a claim made in this repository about
itself.

Criterion 4 moved from 2020 to 2018 on 2026-12-23 (criteria §11), so candidates published in
2018 and 2019 that earlier screens discarded on year alone are to be re-screened. Three
tools excluded on year alone now meet criterion 4 and re-enter as candidates: DeepCRISPR
(2018), CNN_std (2018) and AttnToMismatch_CNN (2019). CRISOT (Chen et al., Nat Commun 2023)
is added as a candidate from the Scholar search below.

The primary analysis has moved from per-tool hand audits to a mechanical screen of published
checkpoints for correspondence with published architectures; see `protocol/checkpoint-screen.md`
when it is written. The tool list and these search records serve both. Hand audits continue
on a small subset, to establish what the mechanical screen misses.

Criteria §3 requires structured queries on PubMed and Google Scholar **and** the tool tables
of existing review articles. Review tables: done. PubMed: run, 72 records, **all 72 screened
on title**. Google Scholar: run 2026-12-23, three queries, 107 records returned in all.

Outstanding: screening those 107 on title; confirming criterion 1, and criterion 3, for
every candidate against its own paper rather than against a review's table (see the
correction on R-CRISPR below); and extracting the tool table of Sherkatghanad et al. 2023 as
a second, independent cross-check on the candidate list.

## Sources used

| Date | Source | What was taken | Purpose |
|---|---|---|---|
| 2026-12-22 | Cao, Brennan, Lee, Park, Bao, *Deep Learning based Models for CRISPR/Cas Off-target Prediction*, **Small Methods** 9(7):e2500122 (2025), [PMC12286732](https://pmc.ncbi.nlm.nih.gov/articles/PMC12286732/), Table 1 | 16 models with architecture, encoding, code URL, year | Primary candidate extraction |
| 2026-12-22 | *CRISPR-Cas9 off-target prediction using deep learning and its bioinformatics tools: a systematic review* (2026) | Distribution form per tool | Cross-check |
| 2026-12-22 | Web search: `CRISPR Cas9 off-target prediction deep learning tool 2024 2025 GitHub` | — | Coverage check |
| 2026-12-22 | Web search: `CRISPR off-target prediction models review CRISPR-Net CRISPR-IP CrisprDNT comparison` | — | Coverage check |
| 2026-12-22 | PubMed, structured query (below) | 72 records; all 72 screened on title | Primary search |
| 2026-12-23 | Google Scholar, structured queries (below) | 107 records in all; screening outstanding | Primary search |
| 2026-12-23 | Sherkatghanad, Abdar, Charlier et al., *Using traditional machine learning and deep learning methods for on- and off-target prediction in CRISPR/Cas9: a review*, **Briefings in Bioinformatics** (2023) | *(table not yet extracted)* | Second independent cross-check on the candidate list |

### Google Scholar queries as run, 2026-12-23

The query specified alongside the PubMed one was run first and returned about 15,000
records. Scholar matches on full text, including reference lists, so any paper citing an
off-target predictor is returned. At that breadth the result is not a screening frame, and
it is recorded here as run and not usable rather than omitted.

```
("CRISPR" AND "off-target") AND ("prediction" OR "predictor")
  AND ("deep learning" OR "machine learning" OR "neural network")
```
→ about 15,000 records. Not screened; see above.

Scholar's title operator gives a frame comparable in size to the PubMed search. Criteria §3
fixes the procedure — structured queries on PubMed and Scholar, plus review tables — and
records query strings here rather than in the frozen document, so narrowing the string is
not an amendment to the protocol. Both attempts are recorded.

| Query | Records |
|---|---|
| `allintitle: CRISPR off-target prediction` | about 100 |
| `allintitle: CRISPR off-target predictor` | 0 |
| `allintitle: sgRNA off-target prediction` | 7 |

Screening of these 107 on title is outstanding.

**Found on the first page and absent from the candidate list:** CRISOT — Chen, Chuai, Zhang,
Tang, Duan et al., *Genome-wide CRISPR off-target prediction and optimization using RNA-DNA
interaction fingerprints*, **Nature Communications** (2023), 110 citations at the date of
search. The PubMed query did not return it. This is the first tool the Scholar requirement
has added that the PubMed search and the review tables both missed, and it is the reason
criteria §3 requires both.

Also returned and **excluded under criterion 4** (2020 or later): Listgarten et al.,
*Prediction of off-target activities for the end-to-end design of CRISPR guide RNAs*, Nature
Biomedical Engineering (2018), 463 citations; Lin & Wong, Bioinformatics (2018), 253
citations; CROP-IT, Nucleic Acids Research (2015), 288 citations. These are the three most
cited papers the search returns. The 2020 bound was fixed before any search was run and is
not revisited here; it is recorded so a reader can see what the bound costs.

### PubMed query as run, 2026-12-22

```
(CRISPR[Title/Abstract]) AND (off-target[Title/Abstract])
AND (prediction[Title/Abstract] OR predictor[Title/Abstract])
AND ("deep learning"[Title/Abstract] OR "machine learning"[Title/Abstract]
     OR "neural network"[Title/Abstract])
AND 2020:2026[dp]
```

72 records. Sorted by publication date; all screened on title.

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

Further candidates from the older half of the results, each to be matched to a repository:

| Tool / paper | Journal | PMID |
|---|---|---|
| Luo Y, et al. Interpretable off-target prediction using BERT | *Comput Biol Med* 2024 | 38199209 |
| Yang Y, et al. Hybrid neural network for mismatches and indels | *Comput Struct Biotechnol J* 2023 | 37867973 |
| Vinodkumar PK, et al. Graph convolution network | *Entropy (Basel)* 2021 | 34069050 |
| Zhang G, et al. Attention-based CNN | *Comput Struct Biotechnol J* 2021 | 33841753 |
| Kirillov B, et al. Deep kernel learning, Cas9 and Cas12a | *Nucleic Acids Res* 2022 | 34791389 |
| Zhang ZR, et al. Effective use of sequence information | *Comput Struct Biotechnol J* 2022 | 35140885 |

### Correction: R-CRISPR

R-CRISPR was excluded above on criterion 3, on the strength of Cao et al.'s table recording
its code URL as `NA`. The PubMed search returns its paper directly: Niu R, et al.,
*Genes (Basel)* 2021, PMID 34946828. Criteria §10 and the protocol's own logic require
checking the paper itself, not a review's summary of it. **The exclusion is provisional until
that is done.** Recorded here rather than quietly fixed.

### Related work found by the search, not candidates

Three papers ask adjacent questions and must be cited so this project's contribution is
stated against them, not over them.

| Paper | Journal | PMID | What it does |
|---|---|---|---|
| Kaufmann MM, et al. Systematic benchmarking of 14 tools | *Hum Gene Ther* 2026 | 42503868 | Predictive performance on 3,827 deep-sequenced sites; limits for preclinical use |
| Zhang G, et al. Benchmarking deep learning methods for on- and off-target activities | *Brief Bioinform* 2023 | 37775147 | Performance comparison |
| Yaish O, et al. Systematic evaluation of data processing and problem formulation | *Brief Bioinform* 2022 | 35595297 | How the prediction problem is posed and the data prepared |

All three evaluate tools they could run. None asks whether the published artifacts permit
the evaluation.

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
