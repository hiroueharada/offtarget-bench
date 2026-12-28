# Sufficiency-claim reconstruction screen

**Status:** design draft — NOT frozen
**Version:** 0.3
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

G3 was the stage the A-Lab case was expected to occupy, and the expectation is recorded
here because it was wrong. Its analyser is published and its refined patterns are
deposited, yet the outside re-analysis still proceeded by digitising published data, and
the open question was whether that reflected the deposit or a choice by the re-analysts.

A first pass on the deposit, 2026-12-29, puts the case at G2 instead, for a reason not
anticipated. The published analyser repository carries three trained phase-identification
checkpoints. All three were screened under Paper I's protocol: each carries its own
`model_config`, each is class A, and each reports `match`. Their own integrity is not in
question. But they classify into 56, 28 and 28 output classes respectively, so they encode
different chemical spaces, and the repository records no correspondence between any of them
and the campaign: it names no model version for the campaign's publication, and carries
neither the campaign's input patterns nor its per-sample classification outputs. The
campaign spanned 58 targets across oxides and phosphates, which no 56-class or 28-class
space covers.

On present evidence the artifact that applied the criterion is therefore not among the
deposited artifacts, and the classification cannot be recomputed however sound the
deposited checkpoints are. The reason recorded is `POLICY-NONE`, not `INPUT-FIGURE`.

The article's own availability statements, read from the version of record, settle the
part of this that can be settled. Data availability states that all data generated during
the study are in the Supplementary Information, and describes that as refined XRD patterns
for each successful synthesis with their structure files, including patterns for reported
successes refined both with and without manual intervention. Code availability names five
repositories — target screening, precursor selection, temperature selection, XRD analysis
and active learning — and links the XRD analysis repository for its methods. No figshare or
Zenodo deposit is named anywhere. The trained weights used for this campaign are not
stated as deposited in any of them, and the per-sample classification outputs and the
active-learning decision record are not described as deposits either.

What the deposit contains is therefore the **output** of the computation whose correctness
was contested, and not its input. The refined patterns are the product of the automated
Rietveld step the critique identified as unreliable. A third party can see what the
pipeline concluded and cannot recompute it, because neither the measured patterns it
consumed nor the model that classified them is there. That is a sufficient explanation for
why the outside re-analysis proceeded by digitising published data, and it does not
require either party's account to be doubted.

One limit remains. The Supplementary Information includes a zip that has not been opened
here, so the statement that per-sample classification outputs are absent rests on the
availability statement's description rather than on inspection of the archive. The
statement about the model weights does not depend on it: they are not claimed as deposited
anywhere, and the one repository linked for XRD analysis carries no checkpoint whose output
dimension matches the campaign.

§12 applies throughout: this is a statement about a record, not about the operators.
Depositing patterns refined both with and without manual intervention is careful practice
on exactly the claim — 41 targets or 43 — where the distinction matters, and is recorded
here as such.

The case is also the clearest available illustration of §9. Paper I's screen returns
`match` on every artifact it can reach here, and Paper II's question still cannot be
answered. An artifact can be exactly what it says it is and not be the one that made the
decision. The two papers ask different questions, and this is what the difference looks
like on a real campaign.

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
