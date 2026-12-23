# A three-part series

The project answers three distinct questions about a published predictor. They are
separable, they need different evidence, and conflating them is what makes a single paper
look unfocused. Each is a paper.

| | Question | Evidence | Execution | Status |
|---|---|---|---|---|
| **I** | Is the distributed artifact the architecture the paper published? | Tensor names and shapes, read as data | None | Manuscript complete, 2026-12-23 |
| **II** | Does the artifact behave the same way twice? | Outputs across repeats, seeds and settings | Required | 2027 |
| **III** | Does the published work run at all, from a clean environment? | Installation and execution from the published location | Required | 2027; the original `criteria.md` design |

## Why this order

I needs no execution, so it is available where II and III are not: an artifact whose
framework can no longer be installed can still be checked for correspondence. It is also
prior to both. A behavioural measurement of an artifact that is not the published model
measures the wrong object, and so does a run of it.

III is independent of I in principle and overlaps in practice, because the same corpus and
the same conduct rules serve both.

## What each may claim

I establishes identity of structure, and nothing else. It cannot say that a model was
trained as described, that it performs as reported, or that it runs.

II establishes whether results are stable under repetition — the distinction between a
predictor that returns the same nominated sites every time and one that does not, and what
seeds and settings change. This is the layer a regulatory submission needs and currently
cannot cite.

III establishes whether the published artifact is usable by a third party at all.

## Cross-references

Paper I states its scope explicitly and does not gesture at II or III as findings. Where a
reader would reasonably ask "but does it run?" or "but is it stable?", the answer is that
those are separate questions with separate evidence, named here. Papers II and III cite I
for the artifacts they rely on having identified.
