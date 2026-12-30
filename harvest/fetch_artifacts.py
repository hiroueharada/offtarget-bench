"""Materialise the artifact root named in harvest/artifacts.json.

Fetches every artifact the screen examined, pinned to the commit the manifest
records, and verifies each against the manifest's SHA-256 where one is present.

Retrieval is by git rather than by HTTP. A blobless clone is checked out at the
recorded commit, so what lands on disk is what that commit holds, and a
repository whose contents have since moved cannot silently supply a different
file. Nothing fetched is imported, unpickled or executed; the files are copied
as bytes and the screening tools read them as data.

    python3 -I harvest/fetch_artifacts.py --artifacts ./artifacts
    python3 -I harvest/fetch_artifacts.py --artifacts ./artifacts --verify-only

Exit status is non-zero if any artifact is missing or any digest disagrees.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import time
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
MANIFEST = os.path.join(HERE, "artifacts.json")


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def run(cmd: list[str], **kw) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def run_with_retry(cmd: list[str], what: str, attempts: int = 3) -> subprocess.CompletedProcess:
    """Run a git command, retrying what is worth retrying and reporting what is not.

    Unauthenticated git operations are rate limited per client address, and a CI
    runner shares its address with everything else on that host, so a clone that
    works from a workstation can fail in a hosted job. A retry with a pause
    distinguishes that from a commit that is genuinely unreachable. Whatever the
    outcome, git's own message is printed: a fetch whose failure is discarded turns
    a diagnosable error into a missing file three steps later.
    """
    last = None
    for attempt in range(1, attempts + 1):
        last = run(cmd)
        if last.returncode == 0:
            return last
        message = (last.stderr or last.stdout).strip()
        transient = any(
            s in message.lower()
            for s in ("rate limit", "too many requests", "503", "502", "timed out",
                      "connection reset", "early eof", "remote end hung up",
                      "could not resolve", "tls", "ssl")
        )
        print(f"  {what}: attempt {attempt} of {attempts} failed", file=sys.stderr)
        for line in message.splitlines()[-3:]:
            print(f"    {line}", file=sys.stderr)
        if not transient:
            break
        if attempt < attempts:
            delay = 5 * attempt
            print(f"    transient; retrying in {delay}s", file=sys.stderr)
            time.sleep(delay)
    return last


def fetch_repo(repo: str, commit: str, paths: list[str], cache: str) -> str | None:
    """Clone blobless, check out the recorded commit, return the working tree."""
    work = os.path.join(cache, repo.replace("/", "_"))
    url = f"https://github.com/{repo}"
    if not os.path.isdir(os.path.join(work, ".git")):
        os.makedirs(os.path.dirname(work), exist_ok=True)
        r = run_with_retry(
            ["git", "clone", "--filter=blob:none", "--no-checkout", url, work],
            f"clone {repo}",
        )
        if r.returncode != 0:
            return None

    r = run_with_retry(
        ["git", "-C", work, "fetch", "--filter=blob:none", "origin", commit],
        f"fetch {repo}@{commit[:8]}",
    )
    if r.returncode != 0:
        # The commit may still be present from an earlier clone; the checkout decides.
        print(f"  fetch of {commit[:8]} did not succeed; trying the checkout anyway",
              file=sys.stderr)

    r = run_with_retry(
        ["git", "-C", work, "checkout", commit, "--"] + paths,
        f"checkout {repo}@{commit[:8]}",
    )
    if r.returncode != 0:
        print(f"  {repo}: the recorded commit {commit} could not be checked out. "
              f"If the repository has been rewritten or withdrawn, the manifest must "
              f"be amended rather than the commit silently changed.", file=sys.stderr)
        return None
    return work


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--artifacts", required=True, help="directory to populate")
    ap.add_argument("--cache", default=None, help="where to keep the clones")
    ap.add_argument("--verify-only", action="store_true",
                    help="check what is already present; fetch nothing")
    args = ap.parse_args(argv[1:])

    with open(MANIFEST, encoding="utf-8") as fh:
        man = json.load(fh)
    entries = man["artifacts"] + man.get("companions", [])
    cache = args.cache or os.path.join(args.artifacts, ".git-cache")

    by_repo: dict[str, list[dict]] = defaultdict(list)
    for e in entries:
        by_repo[(e["repo"], e["commit"])].append(e)

    if not args.verify_only:
        for (repo, commit), group in sorted(by_repo.items()):
            print(f"{repo} @ {commit[:8]} ({len(group)} artifacts)")
            tree = fetch_repo(repo, commit, [e["path_in_repo"] for e in group], cache)
            if tree is None:
                continue
            for e in group:
                src = os.path.join(tree, e["path_in_repo"])
                dst = os.path.join(args.artifacts, e["key"].replace(":", "/"))
                if not os.path.exists(src):
                    print(f"  absent in tree: {e['path_in_repo']}", file=sys.stderr)
                    continue
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                shutil.copy2(src, dst)

    ok = missing = mismatched = unverified = 0
    for e in entries:
        dst = os.path.join(args.artifacts, e["key"].replace(":", "/"))
        if not os.path.exists(dst):
            missing += 1
            print(f"MISSING  {e['key']}", file=sys.stderr)
            continue
        if e.get("sha256"):
            if sha256(dst) == e["sha256"]:
                ok += 1
            else:
                mismatched += 1
                print(f"DIGEST DISAGREES  {e['key']}", file=sys.stderr)
        else:
            unverified += 1

    print(f"\npresent and verified: {ok}")
    print(f"present, no digest in manifest: {unverified}")
    print(f"missing: {missing}")
    print(f"digest disagrees: {mismatched}")
    if unverified:
        print("\nFill the absent digests with:\n"
              f"  python3 -I harvest/build_manifest.py --artifacts {args.artifacts} --write")
    return 1 if (missing or mismatched) else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
