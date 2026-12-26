"""Locate the artifact root, and translate between manifest keys and files.

The screening pass of 2026-12-23 recorded each artifact by its absolute path on
the machine that ran it. That identifies nothing to a third party: the path
cannot be resolved, and gives no way to confirm that a file obtained elsewhere
is the file that was screened. Requirement R6 asks that a record name the
artifact by checksum; these helpers are what let the tools honour it.

The root is taken from --artifacts, then from OFFTARGET_ARTIFACTS, then from
./artifacts. A tool that cannot find it says how to populate it rather than
failing on a path the reader has never seen.
"""

from __future__ import annotations

import os

ENV_VAR = "OFFTARGET_ARTIFACTS"
DEFAULT = "artifacts"

HOWTO = (
    "No artifact root found.\n"
    "Artifacts are not committed to this repository; they are other people's\n"
    "published weights. Retrieve them, pinned to the commits the manifest\n"
    "records, with:\n\n"
    "    python3 -I harvest/fetch_artifacts.py --artifacts ./artifacts\n\n"
    f"then set {ENV_VAR} or pass --artifacts."
)


class ArtifactRootMissing(RuntimeError):
    def __init__(self, tried: list[str]):
        super().__init__(HOWTO + "\n\nTried: " + ", ".join(tried))


def artifact_root(explicit: str | None = None, *, required: bool = True) -> str | None:
    """Return the artifact root, or raise with instructions."""
    tried = []
    for candidate in (explicit, os.environ.get(ENV_VAR), DEFAULT):
        if not candidate:
            continue
        tried.append(candidate)
        if os.path.isdir(candidate):
            return os.path.abspath(candidate)
    if required:
        raise ArtifactRootMissing(tried)
    return None


def key_to_path(key: str, root: str) -> str:
    """Manifest key -> file on disk. 'owner/repo:a/b.h5' -> root/owner/repo/a/b.h5"""
    return os.path.join(root, key.replace(":", "/"))


def path_to_key(path: str, root: str) -> str:
    """File on disk -> manifest key. Inverse of key_to_path."""
    rel = os.path.relpath(os.path.abspath(path), os.path.abspath(root))
    parts = rel.split(os.sep)
    return f"{parts[0]}/{parts[1]}:" + "/".join(parts[2:])
