# harvest

The first branch of the funnel: which published predictors distribute trained weights
at all. `scan_repos.py` reads each repository's tree through a blobless clone, so nothing
is downloaded and nothing is executed; it records weight-shaped files, any architecture
specification published beside them, and links to external deposits.

```
python3 -I harvest/scan_repos.py harvest/repos.txt harvest/repos.json
```

The extension list is deliberately wide, so the scan over-collects: a CFD scoring table
(`mismatch_score.pkl`) and a file of default values are picked up alongside genuine
weights. Classification is by content, at the inspection stage, not by file name here.
A paper that distributes no weights is not a failure of anything; it is a branch of the
funnel and counting it is the point.

First pass, 14 repositories from `protocol/search-log.md`, 2026-12-23: all 14 reachable,
11 carry weight-shaped files in the repository, 1 points to an external deposit instead,
and 2 publish an architecture specification beside the weights.
