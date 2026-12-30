# CRISPR-Net external architecture JSON recheck

Date: 2026-12-27 JST
Current offtarget-bench commit checked: 7de90efe546c7a232d621fca33e2ed7f3a6bb5e6
CRISPR-Net commit from manifest: 0843c485b1d476f899bedb93a7dd2df42547c1e1

## Method

The four files named in harvest/artifacts.json were retrieved by blobless git checkout at the pinned CRISPR-Net commit. Their SHA-256 digests were recomputed and matched the manifest exactly. The architecture JSON files were parsed as data. HDF5 weight-group names were taken from the current screen record and independently confirmed as present by strings in each HDF5 file. No artifact was executed and no modelling framework was loaded. A full HDF5 shape parse could not be run in the sandbox because neither h5py nor a system HDF5 shared library was available there, so this recheck is name-level, consistent with the comparison rule used by the negative-control test.

## Files and digests

| Artifact | SHA-256 | Bytes |
|---|---|---:|
| JasonLinjc/CRISPR-Net code/aggregate_models/CRISPR_Net_weights.h5 | 0269ac574ee5d1ce8bf25117e5f8aa257dc25394bfdfaeed1f701abb3d1e6296 | 312432 |
| JasonLinjc/CRISPR-Net code/aggregate_models/CRISPR_Net_model.json | e2049d74c0c41b5bd1fd5eb612d95522fb8a755fa012896159f7eca20decc8a0 | 7262 |
| JasonLinjc/CRISPR-Net code/scoring_models/CRISPR_Net_CIRCLE_elevation_SITE_weights.h5 | a7f6aa381520f5c68fa1f099a6ef3ebc3b8ce846709b97dfde2053f26ca62f80 | 312432 |
| JasonLinjc/CRISPR-Net code/scoring_models/CRISPR_Net_CIRCLE_elevation_SITE_structure.json | 266ef89c167fbcd913e33c918fed3027eca679198947fa1223521d46fd241ef4 | 7263 |

## Result

Both architecture JSON files declare the same eight known-parametric layers: conv2d_1, conv2d_2, conv2d_3, conv2d_4, bidirectional_1, dense_1, dense_2 and main_output.

Both HDF5 artifacts carry exactly those eight weight groups. Missing groups: none. Extra groups: none.

Verdict for both artifacts against the shipped architecture JSON: match, name level. In `screen_h5.json` these two records carry reference class `external-json`, distinct from in-file class A, because the architecture specification sits beside the weights rather than inside the HDF5 file; the reference file and its SHA-256 are recorded per artifact.

## Consequence for counts

- HDF5 artifacts screened: 57 across nine repositories.
- In-file self-describing architecture: 19, all match.
- No architecture inside the HDF5 file: 38 of 57, exactly two-thirds.
- Checkable against in-file or shipped architecture specification: 21, all match.
- No reference applied in the corrected screen: 36. These remain undetermined. They are not proven uncheckable, because other external specifications and class B references have not been exhausted.
- The original wording that two-thirds cannot be checked by inspection must be withdrawn. The defensible claim is the in-file self-description gap.

## Provenance caution

The manifest provenance note states that commits and digests were resolved on 2026-12-27, not recorded at screening time on 2026-12-23. The recheck therefore establishes correspondence for the pinned files named above. It does not by itself prove that the bytes screened on 2026-12-23 were identical, although byte counts and group structure agree with the screen record.
