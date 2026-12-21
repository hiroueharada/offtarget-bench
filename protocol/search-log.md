# Search log

Every query used to fix the tool list, with the date it was run. Recorded so the sample can
be reconstructed. Nothing is added to the tool list after auditing begins (criteria §3); a
tool found later is recorded below as a known omission.

## Status: NOT FROZEN

The list below is a preliminary scan, not the fixed sample. The structured PubMed and Google
Scholar queries that criteria §3 requires have not been run. Auditing does not begin until
they have been, and until each candidate has been checked against all four inclusion
criteria.

What was actually done is recorded honestly below: general web searches plus the tool tables
of three review articles. That is enough to show the sample will be large enough, and not
enough to claim the sample is unbiased.

## Queries

| Date | Source | Query or table | Purpose |
|---|---|---|---|
| 2026-12-22 | Web search | `CRISPR Cas9 off-target prediction deep learning tool 2024 2025 GitHub` | Preliminary scan |
| 2026-12-22 | Web search | `CRISPR off-target prediction models review CRISPR-Net CRISPR-IP CrisprDNT comparison` | Preliminary scan |
| 2026-12-22 | Review table | Cao et al., *Deep Learning Based Models for CRISPR/Cas Off-Target Prediction* (PMC12286732), Table 1 | Candidate extraction |
| 2026-12-22 | Review table | *CRISPR-Cas9 off-target prediction using deep learning and its bioinformatics tools: a systematic review* (2026) | Candidate extraction |
| | PubMed | *(not yet run — required by criteria §3)* | |
| | Google Scholar | *(not yet run — required by criteria §3)* | |

## Candidates

Preliminary. Every row needs its publication venue, year and peer-review status confirmed
against the paper itself before the list is frozen; repository URLs need confirming against
the paper, not against a review's table.

| Tool | Repository | Year (to verify) | Note |
|---|---|---|---|
| CCLMoff | github.com/duwa2/CCLMoff | 2025 | Pilot; already audited at L2 |
| CRISPR-Net | github.com/JasonLinjc/CRISPR-Net | 2020 | Widely used as a baseline, including by CCLMoff |
| Crispr-SGRU | github.com/BrokenStringx/Crispr-sgru | 2024 | |
| CRISPR-M | github.com/lyotvincent/CRISPR-M | 2024 | Mismatches and indels |
| CRISPR-DIPOFF | github.com/tzpranto/CRISPR-DIPOFF | 2024 | *Briefings in Bioinformatics* 25(2):bbad530 |
| DL-CRISPR | github.com/yuuuuzhang/DL-CRISPR_offtarget_prediction | 2020 | |
| crispr-offtarget-uncertainty | github.com/furkanozdenn/crispr-offtarget-uncertainty | | Cited by CCLMoff |
| CRISPR-IP | *to find* | | Evaluated by Cao et al. |
| R-CRISPR | *to find* | | Evaluated by Cao et al. |
| CrisprDNT | *to find* | | Evaluated by Cao et al. |
| CRISPR-OFFT | *to find* | | Attention-based |
| piCRISPR | *to find* | | Physically informed |
| EHNN | *to find* | | |

Excluded on sight: CNN_std / off_target_prediction (2018, fails criterion 4); student and
coursework repositories with no associated peer-reviewed paper (fails criterion 1).

## Known omissions

Tools that meet the inclusion criteria but were found after the list was fixed. Carried to a
later installment.

| Date found | Tool | Paper | Why it was missed |
|---|---|---|---|
| | | | |
