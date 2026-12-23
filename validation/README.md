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
