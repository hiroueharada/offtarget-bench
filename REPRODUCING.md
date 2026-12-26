# Reproducing the results

Every quantity this project reports is derived from committed records by
committed code. This file is the single path from a clean checkout to those
quantities, and CI runs the parts of it that need no download.

No trained weights are committed here. They are other people's published
artifacts, and redistributing them would make this repository a mirror rather
than a record. What is committed is their identity: `harvest/artifacts.json`
names every artifact and companion file by repository, commit, path and
SHA-256, and `harvest/fetch_artifacts.py` retrieves them pinned to those
commits and refuses any file whose digest disagrees.

## 1. Without downloading anything

```bash
pip install -r requirements.txt -r requirements-dev.txt
python3 -I -m pytest tests -q
python3 analysis/aggregate.py --format markdown
python3 -I harvest/build_manifest.py --check
```

This runs the reader tests and the record checks, and reports the audit levels.
The eight negative controls skip, because they need the artifacts.

## 2. With the artifacts

```bash
python3 -I harvest/fetch_artifacts.py --artifacts ./artifacts
export OFFTARGET_ARTIFACTS=./artifacts
```

About 180 MB over 9 repositories. Retrieval is by blobless git checkout at the
recorded commit, so a repository that has moved since cannot silently supply a
different file; every retrieved file is then checked against its SHA-256.

```bash
python3 -I -m pytest tests -q                       # the 8 controls now run
python3 -I validation/crispr_net_published.py       # 6 rows,   max diff 5.1e-08
python3 -I validation/dlcrispr_published.py         # 225 rows, max diff 2.4e-07
python3 -I validation/cnncrispr_published.py        # 5 rows,   max diff 1.9e-07
```

The HDF5 reader needs the system HDF5 shared library, not a Python binding:
`libhdf5-dev` on Debian and Ubuntu, `brew install hdf5` on macOS.

## Which file carries which reported quantity

| Reported | Source | Check |
|---|---|---|
| 14 repositories reachable; 11 carry weight-shaped files | `harvest/repos.json` | `scan_repos.py` |
| 57 HDF5 artifacts across 9 repositories | `harvest/screen_h5.json` | one record per artifact |
| 19 class A, 38 `REF-NONE` | `harvest/screen_h5.json` | `reference` field |
| 19 match, 38 undetermined | `harvest/screen_h5.json` | `verdict` field |
| 354 dimension predictions, 354 agree | `harvest/verify_shapes.json` | sum of `checks` and `agree` |
| 11 re-execute, 8 refused | `validation/corpus_runs.json` | `status` field |
| 8 negative controls pass | `tests/test_negative_control.py` | pytest |

The repository count for the 57 HDF5 artifacts is **nine**. Eleven is the
number of repositories carrying weight-shaped files; two of those
(`tzpranto/CRISPR-DIPOFF`, a PyTorch `.pth`, and `florianst/picrispr`, pickles)
contribute no HDF5 artifact and so do not appear among the 57.

## What the records changed on 2026-12-27

The screening pass of 2026-12-23 recorded each artifact by its absolute path on
the machine that ran it, and recorded no digests. That identifies nothing to a
third party and does not satisfy requirement R6, which asks that a record name
the artifact by checksum. The records now carry a manifest key and a SHA-256,
and `harvest/artifacts.json` carries the retrieval provenance.

The commits in the manifest are repository HEADs resolved on 2026-12-27, not
commits recorded at screening time, because the screening pass did not record
any. Where a repository has moved since, the file checksummed now may differ
from the file screened then, and the manifest says so rather than implying a
continuity that was never established. From this manifest forward the identity
is pinned.
