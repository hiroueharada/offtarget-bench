# Checkpoint correspondence screen

**Status:** design draft — NOT frozen
**Version:** 0.2
**Applies to:** nothing yet. No artifact has been screened under a frozen protocol.

This document is the protocol for the primary analysis. It will be frozen once, together
with `criteria.md` and the tool list, when the list is complete, and registered then.
`criteria.md` governs which tools enter the study; this document governs what is done to
the artifacts those tools distribute.

---

## 1. Question

For a published predictor that distributes trained weights: **do the distributed weights
correspond to the architecture the work publishes?**

The question is deliberately narrow. It is not whether the predictions are good, whether
the code runs, or whether the reported figures reproduce. It asks only whether the artifact
a user downloads is the object the publication describes.

It is asked because nothing in the current reviewing apparatus asks it. Peer review
evaluates a manuscript. Reproducibility checking, where it happens at all, is initiated by
authors and executes code. Trained weights are neither code nor data, and an author who has
not opened their own deposit will not submit it for checking. The check proposed here needs
no participation from the authors, which is the property that makes it able to find the
case that every author-initiated scheme necessarily misses.

## 2. Unit of analysis

One **artifact**: a single distributed file, or a single directory published as one
checkpoint, that carries trained parameters.

A tool may distribute several. Each is screened separately and reported separately. A tool
is never given a single verdict; a tool with one matching and one mismatching artifact is
reported as exactly that.

## 3. Inclusion

An artifact enters the screen when all of the following hold.

1. Its tool meets criteria 1–4 of `criteria.md`.
2. The artifact is reachable from the location the publication gives, or from a deposit
   that location points to, without contacting the authors.
3. The artifact carries trained parameters. Lookup tables, default-value files, cached
   features, tokenizer vocabularies and dataset pickles do not, whatever their extension.
   Classification is by content after inspection, never by file name.

Criterion 3 exists because the harvest deliberately over-collects. A scan keyed on
extensions picks up CFD scoring tables and files of default values alongside genuine
weights, and discarding those by name would be guesswork.

## 4. The funnel

Every tool in the study occupies exactly one terminal stage. The counts at each stage are a
primary result, not bookkeeping.

| Stage | Meaning |
|---|---|
| **F0** | No code location is given, or none resolves |
| **F1** | Code is published; no trained weights are distributed |
| **F2** | Weights are distributed, but no architecture reference of sufficient strength exists (§5) |
| **F3** | Weights and an architecture reference exist; the comparison is performed |
| **F4** | The comparison is performed and the artifact is reproduced by an independent party |

F1 is not a defect. Publishing code without weights is a legitimate choice and is counted,
not criticised. Separating F1 from F2 and F3 is the point of counting at all.

## 5. The architecture reference, and what may be compared against it

A verdict is only as strong as what the weights are compared against. Three sources exist,
and they are not interchangeable.

| Source | Strength | Verdict it can support |
|---|---|---|
| **A. Specification shipped with the weights** — a Keras `model.json`, a config file in the same deposit, a `model_config` attribute inside the file | Self-contained: the artifact declares what it is, so no interpretation is involved | match or mismatch |
| **B. Model definition code in the same repository**, at a pinned commit | Requires locating the class the checkpoint was saved from, which is usually unambiguous and occasionally not | match or mismatch |
| **C. The architecture as described in the paper's prose** | Prose is not a specification; a faithful implementation may differ from a reader's reconstruction of it | **undetermined only** |

**Source B is not automatically decisive.** A model class is often parameterised by a
configuration, and the same class then expresses several architectures. CRISPR-DIPOFF
illustrates both sides: its class creates an embedding layer only when `vocab_size > 0`, so
the code alone cannot say whether a checkpoint lacking embedding weights is defective or
correct — and the repository also publishes the loader with the configuration used, which
settles it. Where a parameterised definition is published without the configuration the
artifact was saved under, the verdict is `AMBIG`, not mismatch.

**A mismatch is never declared against source C alone.** This rule is the main protection
against the failure mode that would discredit the whole exercise: reporting a defect that
is an artifact of the screener's reading. Where only prose is available, the artifact is
recorded as F2 or undetermined, and the reason is recorded.

## 6. How the comparison is made

Nothing in an artifact is executed, and no modelling framework is loaded. Formats are read
as data:

| Format | How it is read | What is recovered |
|---|---|---|
| Keras / HDF5 (`.h5`, `.hdf5`, `.keras`) | HDF5 C library through `ctypes` (`analysis/inspect_hdf5.py`) | Weight group names, tensor shapes, parameter counts, and the `model_config` attribute where Keras stored one |
| PyTorch (`.pt`, `.pth`, `.ckpt`, `.bin`) | `pickletools` disassembly of the zip member (`analysis/inspect_checkpoint.py`) | `state_dict` key names and tensor shapes, without constructing any object |
| safetensors | Header JSON, read directly | Tensor names, shapes, dtypes |
| ONNX | Protobuf graph, structure only | Initializer names and shapes |
| TensorFlow SavedModel / checkpoint | Index and metagraph structure | Variable names and shapes |
| scikit-learn / joblib / plain pickle | `pickletools` disassembly | Class names and attribute names referenced |

Reading a serialised file without deserialising it is a requirement, not a convenience: an
artifact of unverified provenance must not be allowed to execute code during the very check
that is meant to establish what it is.

The comparison itself is between **names and shapes**, on both sides. Parameter values are
never inspected and never reported.

## 7. Verdicts

| Verdict | Condition |
|---|---|
| **match** | Every parametric element the architecture declares has a corresponding tensor group in the artifact, and the artifact carries no parametric group the architecture does not declare |
| **mismatch** | At least one such element is absent, or at least one unexplained group is present, against a source A or B reference |
| **undetermined** | The comparison could not be completed, or could only be made against source C |

## 8. What is not a discrepancy

These are the ways a correct artifact can look wrong. Each must be excluded before a
mismatch is declared.

- **Parameterless layers.** Activation, dropout, pooling, flatten, reshape, concatenate and
  input layers hold no parameters by class, so their absence from the weights is expected.
  Without this rule every well-formed Keras model reads as defective; it is applied by
  layer class, not by name.
- **Optimizer state.** Momentum buffers, Adam moments and training bookkeeping are stored
  alongside parameters in many formats, and are not architecture.
- **Framework renaming.** A layer or parameter renamed between framework versions is a
  naming difference, not a structural one, where the shapes correspond.
- **Prefixes and wrappers.** `module.`, `model.`, `net.` and distributed-training wrappers
  change key names without changing structure.
- **A genuine variant.** A checkpoint from an ablation, a different fold or a different
  dataset is still the published architecture.
- **Frozen or shared parameters.** A layer whose weights are tied to another's, or excluded
  from saving by design, may legitimately have no group of its own.

Where any of these could explain a finding and cannot be ruled out, the verdict is
undetermined, not mismatch.

## 9. Undetermined reasons

Recorded in the artifact's record, one or more of:

| Code | Meaning |
|---|---|
| `REF-C` | Only the paper's prose is available as an architecture reference |
| `REF-NONE` | No architecture reference could be located |
| `AMBIG` | Several model definitions exist and the one the artifact came from is not identifiable |
| `FORMAT` | The format could not be read as data with the available tools |
| `TRUNC` | The artifact is incomplete: a Git-LFS pointer, a stub, or a partial download |
| `ACCESS` | The artifact is behind a login, a request form, or a dead link |
| `EXCL` | On inspection the file carries no trained parameters, so §3.3 excludes it |

## 10. Record format

One YAML record per artifact, under `screen/<tool>/<artifact>.yml`, carrying: the tool and
its publication; the artifact's location, size and checksum; the architecture reference used
and its source class (A, B or C); the recovered names and shapes; the verdict; any
undetermined reasons; the date; and the versions of the reading tools. Parameter values are
never recorded.

Records are the input to the provenance records described in the companion specification,
and the two must not disagree: a provenance record claims P3 only where a screen record
here says match.

## 11. Conduct

§10 of `criteria.md` applies in full and is not weakened here. In particular: a defect is
reported to the authors before it is used as material; authors are notified at least
fourteen days before publication; the project's own code is held to the same standard; and
artefacts are described, never people.

Two additions specific to this screen:

- **A finding is stated as what was observed, never as an accusation.** "The distributed
  weights do not load into the published architecture" is a statement about files. Why they
  do not is unknown to the screener, and ordinary mistakes — an upload from the wrong
  directory, a deposit never re-checked — are the likeliest explanations.
- **Notification is the critical path, not the writing.** Each mismatch starts its own
  fourteen-day clock, and the clocks run in parallel only if the findings are sent as they
  are made. They are sent as they are made.

## 12. Design history

This becomes an amendments log at the freeze, as in `criteria.md` §11.

| Version | Date | Change | Reason |
|---|---|---|---|
| 0.2 | 2026-12-23 | §5: a parameterised model definition published without its configuration supports `AMBIG`, not a verdict. §8: the decision rule is inverted to a list of classes known to be parametric. | Both came from the first screening pass. The inverted rule replaced a list of parameterless classes, which cannot terminate because a model may declare any custom class; under the old rule eight artifacts were reported as mismatches that were framework-generated operation wrappers, positional encodings and an attention layer without a scale. |
| 0.1 | 2026-12-23 | Initial draft | Written before any artifact was screened, and after the harvest established that 11 of 14 candidate repositories distribute weights and that most are Keras HDF5. The harvest informs what the screen must read; it contains no comparison and no verdict. |
