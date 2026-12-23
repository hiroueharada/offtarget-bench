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
