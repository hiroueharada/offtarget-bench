# validation

## CRISPR-Net, published inputs against published outputs

The repository publishes six on/off sequence pairs and the scores its own script
produced for them. Running those inputs through the independent numpy interpreter
reproduces all six to within 5.1e-08, which is float32 resolution — the precision at
which the published scores are stored.

```
python3 -I validation/crispr_net_published.py
```

Nothing from the artifact is executed. The encoder is reimplemented from the published
source rather than imported, and the weights are read as data.

### What this establishes

**The interpreter is correct for this architecture.** The agreement is end to end:
encoding, four parallel convolutions, a bidirectional LSTM with the hard-sigmoid
recurrent activation of Keras 2.x, three dense layers and the output nonlinearity.

**The published artifact round-trips.** Weights, architecture and encoder together
produce the published numbers. That is a stronger statement than correspondence of
structure: it is the model doing what its authors reported it doing, re-derived outside
the stack it was built in.

**It is indirect cross-validation against the framework.** The published scores were
produced by Keras on TensorFlow. Reproducing them to float32 is evidence that the
readers and the interpreter agree with that framework, which the correspondence paper
records as the limitation it weights most heavily and could not address in an
environment where the framework cannot be installed.

### What it does not establish

One architecture, one artifact, six inputs. Agreement here says nothing about the other
layer types in the corpus, and the interpreter refuses rather than approximates anything
it does not implement, so a second model may simply not run.

## Corpus coverage: what can be re-executed from the deposit alone

`validation/run_corpus.py` attempts every artifact that carries an architecture. The
interpreter refuses a layer type rather than approximating it, so a refusal is a recorded
outcome about the artifact's self-sufficiency, not a judgement of the work.

Of the 19 self-describing artifacts, **11 re-execute from the deposit alone** and 8 do
not. Every refusal has the same shape: the architecture references a layer whose
behaviour is not in the deposit.

| Cause | Artifacts | What it means |
|---|---|---|
| `TensorFlowOpLayer` | 7 | A wrapper the framework generated around a raw tensor operation. The specification records that an operation was applied, not what an independent implementation must compute. |
| a custom layer class | 1 | The behaviour lives in the repository's Python, not in the artifact. |

This is the result worth stating. A saved architecture is self-sufficient only while every
layer is a standard framework class. As soon as a model uses a custom layer or a
framework-generated operation wrapper, the deposit no longer determines the computation,
and re-execution needs the authors' code as well as their artifact — which returns the
problem to where it started.

The interpreter's own narrowness is distinguished from this: the refusals it issued at
earlier stages of development — a functional graph recorded under a later class name, a
sequential chain, channels-first convolution, embeddings, one-dimensional convolution,
batch normalisation with its axis stored as a list, multiple inputs — were limitations of
this implementation and were removed. The two causes above are not.

## Three published predictors, re-derived outside their framework

Each case takes the authors' own inputs and the authors' own published outputs, and
substitutes only the implementation between them. Encoders are reimplemented from the
published source rather than imported; nothing from any artifact is executed.

| Tool | Architecture | Rows | Largest absolute difference |
|---|---|---|---|
| CRISPR-Net | Functional graph: four parallel convolutions, a bidirectional LSTM with Keras 2.x hard-sigmoid recurrent activation, three dense layers | 6 | 5.1e-08 |
| DL-CRISPR | Sequential, ensembled over ten models | 225 | 2.4e-07 |
| CnnCrispr | Sequential with an embedding table | 5 | 1.9e-07 |

All three agree at float32 resolution, which is the precision the published numbers are
stored at. Together they cover a functional graph and two sequential chains, a recurrent
layer, an embedding, an ensemble, and two different encoders — one of which the authors
publish already applied, so that case substitutes nothing but the forward pass itself.

One reading error on the way is worth recording. DL-CRISPR's published values exceed 1
— 97 of the 225 do — which was first taken as a sign that the published file could not
be the mean its script computes. It is the mean, and the reason is in the artifact.

The deposit carries a `training_config` naming the loss as mean squared error, and the
final layer is `Dense(2)` with a linear activation. The model is a regression onto
one-hot targets, not a classifier trained with cross-entropy. Under that design the
output approximates a conditional expectation and nothing constrains it to the unit
interval, a rectified output would clip the negative side the loss depends on, and a
normalised output would contradict the loss. Scores above 1 are the design working, not
a defect, and the published script's threshold of 0.5 is the natural boundary for a
regression onto zero and one.

It is worth noting what it took to establish that. The score is not a probability, and
nothing in the published results file says so: the numbers look like probabilities until
one of them exceeds 1. The fact that settles it was in the artifact's training
configuration, which is read here as data and is not otherwise part of anyone's record.
A downstream user who ranks by this score is fine; one who reads it as a calibrated
probability, or who moves the threshold, is not, and has no way to know from the outputs
alone.

### What three cases establish

The behaviour of these predictors is a property of their weights and declared
architecture, not of the software stack they were built in. A user who cannot install
Keras 2.2 can still obtain the published numbers.

### What they do not

Three of the eleven artifacts that re-execute have published outputs to check against.
For the other eight, the interpreter runs but there is nothing to compare its answers
with, and agreement cannot be assumed from these three.
