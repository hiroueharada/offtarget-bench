# Sufficiency-claim reconstruction screen

**Status:** design draft — NOT frozen
**Version:** 0.4
**Applies to:** nothing yet. No campaign has been screened under a frozen protocol.
**Series position:** Paper II. See `SERIES.md`.

This document is the protocol for the second paper's primary analysis. It will be frozen
once, together with its corpus list, when that list is complete, and registered then.

---

## 1. Question

For a published experimental campaign that reports having achieved something: **does the
published record determine how the campaign's success criterion was applied?**

Not whether the criterion was the right one. Not whether the outcome was correct. Only
whether a third party, working from the published location, can recompute the application
and arrive at the same classification of outcomes.

The question is asked because the alternative is what currently happens. When the A-Lab
campaign's claims were disputed, settling the dispute took two years and a manual
re-analysis of all 43 reported products by outside experts, who obtained the diffraction
patterns by digitising the published data. The two accounts have still not been reconciled:
the critique reads at least 40 of 43 cases as open to the opposite conclusion, while the
authors' own post-publication re-analysis confirms the original conclusion for 36 of 40.
A record that determined the application of the criterion would have made this a
calculation rather than a controversy.

That case also locates the layer in question. The robot ran. What was contested was the
automated phase identification and the novelty classification — the computational judgment
applied to the measurements, not the measurements and not the execution.

## 2. Unit of analysis

One **sufficiency claim**: a statement that a stated criterion was met, applied to a stated
set of outcomes.

A campaign usually makes several, and they are screened and reported separately. The A-Lab
campaign makes at least three: that 41 of 58 targets were synthesised; that the figure
becomes 43 with human intervention; and that the products were novel. These have different
criteria, different inputs and different reconstructibility, and a single verdict over the
campaign would conceal that.

No aggregate verdict is assigned to a campaign, a laboratory or a platform, for the reason
Paper I gives for artifacts: an aggregate hides the one claim of several that cannot be
checked.

A claim counted here must be **consequential**: it is the claim the work's contribution
rests on, or one a reader would rely on. Incidental quantities in a methods section are
not screened.

## 3. Why this is not a question about stopping alone

An earlier draft of this protocol took the unit to be the campaign's stopping decision —
when an adaptive loop ended and on what criterion. That is one kind of sufficiency claim
and not the most consequential one. A-Lab's dispute was not about when it stopped but
about what it counted as having made. Narrowing to stopping would have excluded the case
that motivates the work.

Stopping decisions remain in scope as a subtype, and they carry a property the others do
not: where an adaptive policy chose experiments, the policy's state and its random seed are
part of the record the claim requires. The stochastic nature of active learning means two
campaigns in the same laboratory can reach different values of the same acquisition
criterion, so a stopping claim without the seed and the policy state is not reconstructible
even in principle.

## 4. Inclusion

A sufficiency claim enters the screen when all of the following hold.

1. The campaign is published, with a resolvable location for its data or code.
2. The claim is consequential as defined in §2.
3. The claim is stated precisely enough that a criterion can be identified. "The platform
   performed well" is not screened; "36 of 57 targets were synthesised" is.
4. The record is reachable without contacting the authors.

Condition 4 carries the same weight here as requirement R1 does in Paper I. The case the
screen must be able to find is the campaign whose operators have not re-examined their own
classification, and any procedure beginning with the operators' cooperation excludes it by
construction.

## 5. The funnel

Every claim in the study occupies exactly one terminal stage. The counts at each stage are
a primary result.

| Stage | Meaning |
|---|---|
| **G0** | No data or code location is given, or none resolves |
| **G1** | A record exists; the criterion is stated in prose only |
| **G2** | The criterion is machine-readable; the inputs it consumed are not deposited |
| **G3** | The criterion is machine-readable; inputs are present only as figures or summaries |
| **G4** | Criterion and inputs are both deposited as data; the application is recomputed |
| **G5** | Recomputed, and independently confirmed by a party other than this project |

G1 is not a defect. A claim resting on human expert judgment, recorded as such, is a
legitimate scientific claim; it is simply not reconstructible by calculation, and
separating it from G2 and G3 is the point of counting at all.

**The funnel is assigned per link, not per claim.** The index case forced this revision.
A sufficiency criterion is usually applied to a quantity that is itself computed, which is
in turn computed from something else, and the stages reconstruct independently. A-Lab's
rule reaches G4 — the rule is stated, the value it consumed is deposited, and the
application can be checked — while every step that produced that value is at G2. Reporting
one stage for the claim would be false in either direction: "G4" would imply the number
can be checked, and "G2" would deny that the rule's application can be. A screened claim
therefore carries a stage for the rule and a stage for each link in the chain beneath it,
and the reported verdict names both.

G3 was the stage the A-Lab case was expected to occupy. The expectation is recorded here
because it was wrong twice, and the second correction changed the protocol.

The deposit was screened on 2026-12-29 from the archive the article of record serves. What
it holds is this. The criterion is stated and numeric: Supplementary Note 6 gives a
stopping criterion of greater than 50% target yield, and Supplementary Note 5 gives a
second, structural condition under which a synthesis is deemed failed — that all unique
reaction pathways have been exhausted. The value the rule consumed is deposited:
`Refinement-Table.xlsx` carries automated weight fractions for all 42 refined targets
beside manual ones, and for CaFe2P2O9 reads 75.80% against the Note's reported 75%. The
per-target outcome is deposited too, for all 57 targets.

So the rule's application can be checked. It is not CRIT-PROSE and it is not INPUT-NONE.
On the rule alone the case reaches G4, which is further than the first pass concluded and
further than this protocol expected.

Nothing beneath the rule reconstructs. The measured diffraction patterns are absent in
every form; the per-target refinements are deposited as PDF, JPG and PNG images.
The weight fraction is the output of a reinforcement-learning Rietveld agent — a PPO
actor-critic with two hidden layers of 64 neurons wrapping GSAS-II, described in
Supplementary Note 2 — whose weights are not deposited. Its input is a phase prediction
from a CNN that cannot be identified, as `screen/alab/phase-identifier.json` records. The
CNN's training set was itself corrected by an ensemble of four graph networks under Monte
Carlo dropout, also not deposited. Four computational stages separate a diffraction
measurement from the word Success, and three of them cannot be recomputed by anyone.

That is why the case needed the per-link funnel of §5, and it is the protocol's first
finding: a sufficiency claim is not one reconstruction problem but a chain of them, and a
single verdict over the chain misreports it whichever way it is rounded.

One further observation belongs in the record. The archive has been amended at least twice
since publication and declares none of it. Its internal file timestamps fall in 2023-04
(79 files), 2023-05 (4), 2024-04 (125), 2024-12 (2) and 2025-06 (90). The article appeared
2023-11-29 and was corrected 2026-01-19. The `Manual_Refinement_Results` tree is dated
2024-04, after the March 2024 critique; the comparison table and the synthesis-results file
are dated 2025-06. The material that makes the rule's application checkable at all is
therefore material added after publication, and a reader cannot tell which parts of the
deposit stood at publication and which arrived in response to criticism, because nothing in
the archive says.

This is a finding about declaration, not about substance. Retaining automated and manual
refinements side by side, and continuing to deposit, is careful practice on exactly the
claim — 41 targets or 43 — where the distinction decides the number, and §12 requires it be
recorded as such. What is missing is a statement of when each part arrived. The generalised
observation is that a deposit is a moving object with no version history, so "the published
record" is not a fixed thing a third party can name, and a screen must state the date and
digest of the archive it examined. This screen does: sha256
717c4b558eb8ab52ed54c76bf3666c115db33b765d7273236778c99e40c691ad, 29,664,841 bytes,
retrieved 2026-12-29.

## 6. The criterion reference, and what may be compared against it

A verdict is only as strong as what the claim is compared against. Three sources exist and
they are not interchangeable.

| Source | Strength | Verdict it can support |
|---|---|---|
| **A. The criterion as executable code or a machine-readable rule**, deposited with the inputs it consumed | Self-contained: the record states the rule and supplies what it was applied to | determined or not determined |
| **B. The deciding code published at a pinned commit**, with inputs partially deposited | Requires locating the code path that produced the classification, and reconstructing inputs | determined or not determined, subject to the input caveat |
| **C. The criterion as described in prose** | Prose is not a rule; a faithful application may differ from a reader's reconstruction of it | **undetermined only** |

Source C is excluded from supporting a finding of non-reconstructibility for the same
reason Paper I excludes prose references from supporting a mismatch. A reader's
reconstruction of a prose criterion is the reader's, and a campaign is not answerable for
failing to match it.

## 7. Verdicts

| Verdict | Condition |
|---|---|
| **determined** | The record supplies the rule and the inputs, and recomputation reproduces the campaign's own classification |
| **diverges** | The record supplies both, and recomputation does not reproduce the classification |
| **not determined** | The record does not supply what recomputation requires, against a source A or B reference |
| **undetermined** | The comparison could not be completed, or could be made only against source C |

`diverges` is reported as a property of the record, never as a statement about the
operators' competence or intent. The likeliest explanations are ordinary: a version of the
analysis that was not the version deposited, a manual correction applied after the
automated pass and not recorded, a post-publication fix.

Undetermined carries a reason: `CRIT-PROSE` (§6 source C), `INPUT-NONE` (inputs not
deposited), `INPUT-FIGURE` (inputs recoverable only by digitising plots), `POLICY-NONE`
(the claim was applied by a trained artifact that cannot be identified — see §9),
`SEED-NONE` (a stopping claim whose policy state or seed is absent), `JUDGMENT` (the claim
is a recorded human judgment, §8.1), `ACCESS` (behind a login or a dead link), `EXCL` (on
inspection, no criterion is applied).

## 8. The benign explanations

Each must be excluded before a claim is recorded as not determined. These are the ways a
sound campaign looks unreconstructible.

1. **A recorded human judgment.** An expert decided, and the record says so. This is not a
   computational claim and is not held to this standard.
2. **A disciplinary convention.** The criterion is a standard threshold the field shares,
   not a choice this project made, and is identified by citation rather than by code.
3. **A legitimate embargo.** Raw data withheld under a licence, a patient-privacy
   restriction or an agreed embargo. Absence is a permissions fact, not a reporting defect.
4. **A qualitative claim by design.** A demonstration that something is possible makes no
   measurement to recompute.
5. **Resource or safety termination.** A campaign that ended because materials, time or
   safety ran out applied no criterion whose application could be reconstructed.
6. **An openly amended criterion.** The criterion changed after the campaign and the
   change is recorded, so the deposit and the published claim refer to different rules by
   declaration rather than by drift.

Where one of these could explain a finding and cannot be ruled out, the verdict is
undetermined.

## 9. Dependence on Paper I

Where the criterion is applied by a trained model rather than by a rule — an automated
phase identifier, a variant caller, a nominating predictor — the claim cannot be
reconstructed unless that model can be identified. Paper I's screen is the prior step, and
its verdict is recorded alongside this one. A claim whose deciding artifact is `REF-NONE`
under Paper I is recorded `POLICY-NONE` here, and the two findings are reported together:
not as a compounding of defects, but because the second question is unanswerable while the
first is.

## 10. Implementation

Every check is a static completeness check over the deposited record. Nothing is
re-executed in a laboratory, and no campaign is repeated.

This is a requirement rather than a convenience, and it is stronger here than in Paper I.
Paper I declined to execute artifacts because an artifact of unverified provenance must not
run code during the procedure meant to establish what it is. Here the reason is that the
experiment is frequently unrepeatable in principle: a consumed sample, a decommissioned
instrument, a dosed patient. A method for checking sufficiency claims that requires
re-running the campaign cannot be applied to the claims that matter most.

Recomputation, where the record permits it, runs the deposited criterion against the
deposited inputs. It does not reimplement the criterion from the paper's description; where
the code is absent, the verdict is `CRIT-PROSE` or `INPUT-NONE`, not a reimplementation.

## 11. Corpus

The corpus is cross-domain, because the unit is not domain-specific: a sufficiency claim is
a claim about a criterion applied to outcomes, whatever the outcomes are made of. It is a
demonstration set, not a sample of a population, and the quantities reported are properties
of those claims.

Three arms are planned.

1. **Autonomous materials synthesis**, with the A-Lab campaign as the index case.
2. **Self-driving laboratories more broadly.** A published survey of seventeen such
   publications found only 23% included real-world benchmarking of the optimisation
   algorithm and 12% simulated benchmarking, leaving 65% with no algorithm comparison, and
   71% reporting no quantitative precision data. That survey frames the corpus; it does not
   substitute for the screen, because it asks whether benchmarking was reported and this
   screen asks whether a claim can be recomputed.
3. **Genome-editing off-target campaigns**, carrying Paper I's corpus forward, where the
   sufficiency claim is the justification for confirming a subset of nominated sites.

Arm 3 is where the claim is terminal. Current FDA draft guidance asks for confirmatory
testing at every nominated site and permits a subset only with scientific justification.
That justification is a sufficiency claim, and it cannot be revisited after a product is
administered.

## 12. Conduct

Paper I's conduct rules apply unchanged, with one addition.

A campaign whose claims are already under public dispute is screened on the record, not on
the dispute. Where this project's verdict touches a contested claim, both parties'
positions are cited and neither is adjudicated. The screen reports whether the record
determines the application of a criterion. It does not report who was right.

This matters for the index case. Whether A-Lab made new materials is not a question this
method can answer and not one this project will assert. Whether the published record lets a
third party settle it is exactly the question, and the answer stands whichever way the
underlying dispute is eventually resolved.

## 13. What this protocol cannot establish

A reconstructable decision is not a correct decision. Reconstruction establishes that the
record determines what was concluded from what; it says nothing about whether the criterion
was appropriate, whether the inputs were measured well, or whether the conclusion was true.
A campaign may be fully reconstructible and wrong, and a campaign may be irreducibly
judgment-based and right.

The screen measures how much of the published record of autonomous and semi-autonomous
experimentation is, at present, checkable by anyone other than its operators. That is the
same quantity Paper I measured for artifacts, one layer out.
