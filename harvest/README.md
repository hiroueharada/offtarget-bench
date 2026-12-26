# harvest

The first branch of the funnel: which published predictors distribute trained weights
at all. `scan_repos.py` reads each repository's tree through a blobless clone, so nothing
is downloaded and nothing is executed; it records weight-shaped files, any architecture
specification published beside them, and links to external deposits.

```
python3 -I harvest/scan_repos.py harvest/repos.txt harvest/repos.json
python3 -I harvest/fetch_artifacts.py --artifacts ./artifacts   # retrieve, pinned and checksummed
python3 -I harvest/build_manifest.py --check                    # manifest completeness
```

`artifacts.json` names every artifact by repository, commit, path and SHA-256.
No weights are committed here; the manifest is what makes them retrievable and
the per-artifact records checkable. See `../REPRODUCING.md`.

The extension list is deliberately wide, so the scan over-collects: a CFD scoring table
(`mismatch_score.pkl`) and a file of default values are picked up alongside genuine
weights. Classification is by content, at the inspection stage, not by file name here.
A paper that distributes no weights is not a failure of anything; it is a branch of the
funnel and counting it is the point.

First pass, 14 repositories from `protocol/search-log.md`, 2026-12-23: all 14 reachable,
11 carry weight-shaped files in the repository, 1 points to an external deposit instead,
and 2 publish an architecture specification beside the weights.

## First screening pass, 2026-12-23

57 HDF5 artifacts across 9 repositories. Eleven repositories carry weight-shaped
files; two of them contribute no HDF5 artifact — `tzpranto/CRISPR-DIPOFF` publishes a
PyTorch `.pth` and `florianst/picrispr` publishes pickles — so the screen covers nine. 19 carry their own architecture (a Keras
`model_config` attribute) and are checkable with nothing outside the file; all 19 report
**match**. The remaining 38 were saved with `save_weights`, carry no architecture, and are
recorded `REF-NONE`: a third party cannot check them without reconstructing the
architecture from the repository's code.

### Two false-positive modes, both caught before any finding was recorded

The first run reported 19 mismatches and no matches, which is the signature of a broken
checker rather than a broken literature.

**Nesting.** A file written by Keras `save_model` puts its layers under `model_weights/`,
with optimizer state beside them; one written by `save_weights` puts them at the top level.
Reading the top level in the first case yields `model_weights` and nothing else, so every
layer looked absent. Fixed in `inspect_hdf5.py`, which now derives layer groups from either
layout and excludes optimizer state.

**An unbounded list.** The eight mismatches that survived were layers with no parameters
whose classes were not in the parameterless list: framework-generated wrappers for raw
tensor operations (`tf_op_layer_Transpose`, `tf_op_layer_AddV2`), sinusoidal positional
encodings, and an attention layer without a scale. Extending that list cannot terminate,
because a model may declare any custom class. The rule was inverted: a layer must carry
weights only if its class is **known** to be parametric, and an unrecognised class cannot
produce a mismatch. That is `protocol/checkpoint-screen.md` §8 applied where it bites.

Both modes are recorded because a screen that cannot report `match` on a well-formed
artifact is not evidence about anything, and the discipline that catches this is the same
one the project asks of others.
