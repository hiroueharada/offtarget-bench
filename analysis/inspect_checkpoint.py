"""Report what is actually inside a published checkpoint.

Level L3 asks whether a distributed checkpoint loads into the published architecture
(protocol/criteria.md section 4). Answering it starts with the checkpoint's own key names,
which are often enough to show that the file belongs to a different model entirely.

Two modes:

* With PyTorch installed, the checkpoint is loaded and both key names and tensor shapes are
  reported.
* Without PyTorch, key names are recovered from the archive's pickle by disassembly. No
  tensor data is read and nothing is executed, so this also runs on a checkpoint whose
  provenance you do not trust.

Record only the key list and shapes in the audit record. Never commit the checkpoint
(protocol/criteria.md section 7).

Usage:
    python analysis/inspect_checkpoint.py CHECKPOINT [--expect PREFIX ...] [--json OUT]
"""

from __future__ import annotations

import argparse
import io
import json
import pickletools
import sys
import zipfile
from pathlib import Path

# Key prefixes that identify a model family, used to flag a checkpoint that plainly
# belongs to something other than what the paper describes. Extend as cases accumulate.
FAMILY_MARKERS = {
    "tandem mass spectrometry (depthcharge / Casanovo / InstaNovo lineage)": (
        "latent_spectrum",
        "peak_encoder",
        "mz_encoder",
    ),
    "RNA language model (RNA-FM lineage)": ("rna_model", "embed_tokens", "esm"),
    "huggingface transformer": ("bert.", "roberta.", "transformer.wte"),
}


def keys_with_torch(path: Path) -> list[tuple[str, str]] | None:
    """Read the checkpoint by loading it. Opt-in only, and outside R2.

    This path recovers tensor shapes, which the archive reader does not. It also
    deserialises an object of unverified provenance, which is the thing requirement
    R2 forbids: an artifact must not be given the chance to act during the procedure
    meant to establish what it is. weights_only=True narrows what a hostile file can
    do; it does not make the file inert, and it loads a modelling framework the
    method otherwise does without.

    It is therefore never the default and never used by the screen. A verdict
    obtained this way must be recorded as having been, because its evidence was
    gathered under weaker conditions than the rest.
    """
    try:
        import torch
    except ImportError:
        return None
    obj = torch.load(str(path), map_location="cpu", weights_only=True)
    state = obj.get("state_dict", obj) if isinstance(obj, dict) else obj
    out = []
    for key, value in state.items():
        shape = "x".join(str(n) for n in value.shape) if hasattr(value, "shape") else "-"
        out.append((str(key), shape))
    return out


def keys_from_archive(path: Path) -> list[tuple[str, str]]:
    """Recover key names from the archive's pickle without unpickling it.

    pickletools.dis only disassembles opcodes; it never builds objects, so a hostile
    checkpoint cannot execute anything here.
    """
    if not zipfile.is_zipfile(path):
        raise SystemExit(
            f"{path} is not a zip-format checkpoint. Install PyTorch to read this file."
        )
    with zipfile.ZipFile(path) as archive:
        names = [n for n in archive.namelist() if n.endswith("data.pkl")]
        if not names:
            raise SystemExit(f"{path} has no data.pkl; cannot recover keys without PyTorch.")
        payload = archive.read(names[0])

    listing = io.StringIO()
    pickletools.dis(payload, out=listing)

    keys: list[str] = []
    seen: set[str] = set()
    for line in listing.getvalue().splitlines():
        marker = line.find("SHORT_BINUNICODE")
        if marker < 0:
            marker = line.find("BINUNICODE")
        if marker < 0:
            continue
        value = line[marker:].split(" ", 1)[-1].strip().strip("'\"")
        # Parameter keys are dotted paths ending in a tensor name; skip storage ids,
        # dtypes and other bookkeeping strings.
        if "." in value and not value.startswith("torch") and value not in seen:
            seen.add(value)
            keys.append(value)
    return [(k, "unknown (PyTorch not installed)") for k in keys]


def guess_family(keys: list[str]) -> list[str]:
    hits = []
    for family, markers in FAMILY_MARKERS.items():
        if any(any(m in k for k in keys) for m in markers):
            hits.append(family)
    return hits


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkpoint", type=Path)
    parser.add_argument(
        "--expect",
        action="append",
        default=[],
        help="A key prefix the published architecture should have. Repeatable.",
    )
    parser.add_argument("--json", type=Path, help="Write the key list here.")
    parser.add_argument(
        "--with-torch",
        action="store_true",
        help=(
            "Read the checkpoint by loading it with PyTorch instead of disassembling "
            "its archive. This recovers tensor shapes and deserialises an artifact of "
            "unverified provenance, which requirement R2 forbids. Off by default; the "
            "screen never uses it, and a verdict obtained with it must say so."
        ),
    )
    args = parser.parse_args()

    if not args.checkpoint.is_file():
        print(f"no such file: {args.checkpoint}", file=sys.stderr)
        return 2

    if args.with_torch:
        entries = keys_with_torch(args.checkpoint)
        if entries is None:
            raise SystemExit("--with-torch given but PyTorch is not installed")
        source = "torch.load (OUTSIDE R2: the artifact was deserialised)"
    else:
        entries = keys_from_archive(args.checkpoint)
        source = "archive pickle, not unpickled"

    keys = [k for k, _ in entries]
    print(f"Checkpoint: {args.checkpoint}")
    print(f"Read via:   {source}")
    print(f"Keys:       {len(keys)}\n")
    for key, shape in entries:
        print(f"  {key}  [{shape}]")

    families = guess_family(keys)
    print()
    if families:
        print("Key names match these model families:")
        for family in families:
            print(f"  - {family}")
    else:
        print("No known family marker matched.")

    if args.expect:
        missing = [p for p in args.expect if not any(k.startswith(p) for k in keys)]
        print()
        if missing:
            print("Expected prefixes NOT present (consistent with failure code W2):")
            for prefix in missing:
                print(f"  - {prefix}")
        else:
            print("All expected prefixes are present.")

    if args.json:
        args.json.write_text(
            json.dumps(
                {
                    "checkpoint": str(args.checkpoint),
                    "read_via": source,
                    "keys": [{"key": k, "shape": s} for k, s in entries],
                    "family_markers_matched": families,
                },
                indent=2,
            ),
            encoding="utf-8",
        )
        print(f"\nWrote {args.json}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
