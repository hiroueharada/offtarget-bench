"""Build or complete the artifact manifest.

The manifest names every artifact the screen examined in a form a third party
can act on: the repository it came from, the commit the path was confirmed at,
the path within that repository, its size, and its SHA-256.

Why this exists. The first screening pass recorded each artifact by its path on
the machine that ran the screen. That identifies nothing to anyone else: a
reader cannot fetch the file, and cannot confirm that the file they fetched is
the file that was screened. A record keyed on a local path is the defect this
project objects to in others, so it is fixed here rather than explained.

Digests are never invented. An entry whose SHA-256 is null means the digest has
not been computed from the file, and the manifest says so rather than implying
a verification that did not happen. Run with --artifacts to fill them from a
local artifact root.

    python3 -I harvest/build_manifest.py --check
    python3 -I harvest/build_manifest.py --artifacts ./artifacts --write
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MANIFEST = os.path.join(HERE, "artifacts.json")


def load(path: str = MANIFEST) -> dict:
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def digest(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--artifacts", help="local artifact root to read sizes and digests from")
    ap.add_argument("--write", action="store_true", help="write the filled manifest back")
    ap.add_argument("--check", action="store_true", help="report completeness and exit")
    args = ap.parse_args(argv[1:])

    man = load()
    entries = man["artifacts"] + man.get("companions", [])

    if args.check:
        filled = sum(1 for e in entries if e.get("sha256"))
        print(f"artifacts: {len(entries)}")
        print(f"repository and commit recorded: {sum(1 for e in entries if e.get('commit'))}")
        print(f"sha256 recorded: {filled}")
        if filled < len(entries):
            print(f"sha256 absent: {len(entries) - filled} "
                  f"(run with --artifacts to fill from local files)")
        return 0

    if not args.artifacts:
        ap.error("give --artifacts or --check")

    missing, filled = [], 0
    for e in entries:
        local = os.path.join(args.artifacts, e["key"].replace(":", "/"))
        if not os.path.exists(local):
            missing.append(e["key"])
            continue
        size = os.path.getsize(local)
        if e.get("bytes") is not None and e["bytes"] != size:
            print(f"SIZE MISMATCH {e['key']}: manifest {e['bytes']}, file {size}", file=sys.stderr)
            return 2
        e["bytes"] = size
        e["sha256"] = digest(local)
        filled += 1

    print(f"filled {filled} of {len(entries)}; {len(missing)} not present locally")
    for k in missing[:10]:
        print(f"  absent: {k}")

    if args.write:
        with open(MANIFEST, "w", encoding="utf-8") as fh:
            json.dump(man, fh, indent=2, ensure_ascii=False)
            fh.write("\n")
        print(f"wrote {MANIFEST}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
