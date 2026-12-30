# A three-part series

The project answers three distinct questions about published computational work that enters
the research record as evidence. They are separable, they need different evidence, and
conflating them is what makes a single paper look unfocused. Each is a paper.

| | Question | Unit | Evidence | Execution | Status |
|---|---|---|---|---|---|
| **I** | Is the distributed artifact the architecture the paper published? | One artifact | Tensor names and shapes, read as data | None | Manuscript submitted |
| **II** | Does the published record determine how a computational decision was reached? | One claim | The deposited rule and the inputs it consumed | None | In preparation |
| **III** | Does the deciding computation reproduce, from the record alone? | One campaign | Re-execution against the logged inputs | Required | 2027 |

## Why this order

I needs no execution, so it is available where III is not: an artifact whose framework can
no longer be installed can still be checked for correspondence.

II depends on I wherever the decision was made by a trained model. A classifier, a variant
caller or a nominating predictor is an artifact, and a decision made by an artifact that
cannot be identified cannot be reconstructed. The dependency is recorded in the verdict
rather than assumed away.

III is the strongest check and the least available. Paper I names agreement with the
frameworks themselves as the limitation it weights most heavily; III is that limitation one
layer out, and inherits its difficulty.

## What each may claim

I establishes identity of structure, and nothing else. It cannot say that a model was
trained as described, that it performs as reported, or that it runs.

II establishes whether a record determines what was concluded from what. It cannot say that
a rule was appropriate, that the inputs were measured well, or that a conclusion was true. A
reconstructable decision is not a correct decision.

III establishes whether the deciding computation reproduces from the deposit.

## Scope

Paper I is a method for artifacts, demonstrated on genome editing. Nothing in its
requirements or framework is specific to biology: the requirements follow from properties of
trained weights as an artifact class, and the readers are format-level. Papers II and III
carry the same property and are not confined to one field.

## Cross-references

Each paper states its scope explicitly and does not gesture at the others as findings. Where
a reader would reasonably ask "but was it right?" or "but does it reproduce?", the answer is
that those are separate questions with separate evidence, named here. Papers II and III cite
I for the artifacts they rely on having identified.
