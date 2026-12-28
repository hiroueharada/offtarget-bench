# A three-part series

The project answers three distinct questions about published computational work that enters
the research record as evidence. They are separable, they need different evidence, and
conflating them is what makes a single paper look unfocused. Each is a paper.

| | Question | Unit | Evidence | Execution | Status |
|---|---|---|---|---|---|
| **I** | Is the distributed artifact the architecture the paper published? | One artifact | Tensor names and shapes, read as data | None | Manuscript submitted; references exhausted 2026-12-29, 55 of 57 match |
| **II** | Does the published record determine how a campaign's success criterion was applied? | One sufficiency claim | The deposited criterion and the inputs it consumed | None | Protocol drafted, 2026-12-28 |
| **III** | Does the campaign reproduce, from the record alone? | One campaign | Re-execution of the deciding computation against the logged readouts | Required | 2027 |

## Why this order

I needs no execution, so it is available where III is not: an artifact whose framework can
no longer be installed can still be checked for correspondence.

II depends on I where the criterion is applied by a trained model. An automated phase
identifier, a variant caller or a nominating predictor is an artifact, and a decision made
by an artifact that cannot be identified cannot be reconstructed. The dependency is
recorded in the verdict rather than assumed away: a claim whose deciding artifact is
unidentifiable is reported as such.

III is the strongest check and the least available. Paper I names agreement with the
frameworks themselves as the limitation it weights most heavily; III is that limitation
one layer out, and inherits its difficulty.

## What each may claim

I establishes identity of structure, and nothing else. It cannot say that a model was
trained as described, that it performs as reported, or that it runs.

II establishes whether a record determines what was concluded from what. It cannot say that
a criterion was appropriate, that the inputs were measured well, or that a conclusion was
true. A reconstructable decision is not a correct decision.

III establishes whether the deciding computation reproduces from the deposit.

## What changed, and why

Papers II and III were first scoped as behavioural stability and executability of published
predictors. That scoping was tied to the predictive quality of a predictor, and two
developments made it the wrong axis.

The first is that confirmation is becoming empirical and thorough. Current FDA draft
guidance asks for confirmatory testing at every nominated site and permits a subset only
with scientific justification. As the empirical requirement tightens, a predictor's
stability matters less and the justification for testing a subset matters more, because
nomination becomes the one step at which an omission still passes unseen.

The second is the A-Lab case. A landmark autonomous campaign's claims were disputed,
settled only by manual re-analysis of all 43 reported products by outside experts two years
later, and the two accounts remain unreconciled. The robot ran correctly. What could not be
checked was the computational judgment applied to the measurements.

Both point at the same object: not whether a model behaves consistently, but whether the
record of a decision made by computation determines that decision. Paper II is re-aimed
there, and its unit is the sufficiency claim rather than the predictor.

## Scope

Paper I is a method for artifacts, demonstrated on genome editing. Paper II is a method for
claims, demonstrated across domains, because a criterion applied to outcomes is not specific
to any field. Its corpus has three arms: autonomous materials synthesis with A-Lab as the
index case, self-driving laboratories more broadly, and genome-editing off-target campaigns
carrying Paper I's corpus forward.

## Cross-references

Each paper states its scope explicitly and does not gesture at the others as findings.
Where a reader would reasonably ask "but was it right?" or "but does it reproduce?", the
answer is that those are separate questions with separate evidence, named here. Papers II
and III cite I for the artifacts they rely on having identified.
