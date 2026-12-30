"""Every per-artifact record names its artifact by manifest key and by checksum.

Requirement R6 asks that a record identify the artifact it is about well enough
for someone else to fetch the same file and repeat the comparison. A record keyed
on a path is not that. This refuses any record that carries a path, lacks a
SHA-256, or names an artifact the manifest does not.

    python3 -I tools/check_identity.py
"""

from __future__ import annotations

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RECORDS = ["harvest/screen_h5.json", "harvest/verify_shapes.json",
           "validation/corpus_runs.json"]


def main() -> int:
    with open(os.path.join(ROOT, "harvest/artifacts.json"), encoding="utf-8") as fh:
        manifest = {e["key"] for e in json.load(fh)["artifacts"]}

    bad, checked = [], 0
    for name in RECORDS:
        with open(os.path.join(ROOT, name), encoding="utf-8") as fh:
            for record in json.load(fh):
                checked += 1
                key = record.get("artifact", "")
                digest = record.get("sha256") or ""
                if key not in manifest:
                    bad.append(f"{name}: {key!r} is not in the manifest")
                if len(digest) != 64:
                    bad.append(f"{name}: {key} carries no SHA-256")
                if key.startswith("/") or "untrusted_weights" in key:
                    bad.append(f"{name}: {key} is a path, not a manifest key")

    print("## Record identity\n")
    print(f"- records checked: {checked}")
    if bad:
        print(f"- problems: {len(bad)}\n")
        for b in bad[:20]:
            print(f"  - {b}")
        return 1
    print("- every record names its artifact by manifest key and checksum")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
