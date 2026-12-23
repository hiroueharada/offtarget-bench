# Who actually uses these tools

## The check that should have come first

This project was built on a premise: that computational off-target predictors enter
regulated decisions, because a sponsor justifies an in-silico search by citing a
peer-reviewed publication, and nothing in that chain verifies the artifact behind the
citation. The premise was never tested against what regulatory submissions actually cite.
It should have been tested before a corpus was assembled, and this file exists because it
was not.

## What the regulatory record names

The European Medicines Agency's public assessment report for Casgevy (exagamglogene
autotemcel), the first approved CRISPR therapy, states that three published computational
tools were used for the in-silico analysis: **CCTop, CRISPOR and COSMID**, with COSMID
added because it detects sites with indels, which the other two do not.

An FDA–NIST collaboration document on evaluating editing assays names **CHOPCHOP,
Cas-OFFinder and CRISPOR**. Industry guidance on off-target assay selection names
**Cas-OFFinder, CRISPOR, CCTop and the MIT tool**.

Every one of these is a rule-based sequence-homology search. None is a learned predictor.
Cas-OFFinder dates from 2014.

## What follows for this project

**The corpus and the regulatory argument are about different literatures.** The tools
screened here are deep-learning predictors; the tools cited in submissions are alignment
tools. For a rule-based tool there is no checkpoint, so checkpoint correspondence is not
merely unanswered but inapplicable.

Two further consequences:

- Paper I must not claim that the artifacts it screens sit in the chain that carries a
  computational method into a regulated decision. They may one day; they do not now. The
  regulatory section becomes a forward-looking argument about what would be needed if
  learned predictors are adopted, stated as such.
- Papers II and III are **more** relevant to the tools that are used, not less. Whether a
  2014 alignment tool still runs from a clean environment, and whether it nominates the
  same sites twice, are open questions about software that is in the chain today.

## What remains to be established

One product's assessment report is not a field. The following are checkable and are the
next work:

1. **Across products.** The same extraction from the public assessment reports and review
   documents of other approved and late-stage editing programmes.
2. **Citation context.** For each tool in the corpus, classify its citing papers as
   methodological or as wet-lab, preclinical and clinical. A literature cited only by its
   own kind is a closed loop, and the proportion is measurable.
3. **Pipeline presence.** Whether any corpus tool appears in the design and analysis
   software that laboratories actually run.
4. **Traces of use.** Issue and fork activity from parties other than the authors.

Until those are done, the honest statement is the narrow one: in the regulatory material
examined, the named in-silico tools are rule-based, and no learned predictor appears.
