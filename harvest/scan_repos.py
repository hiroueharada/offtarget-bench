"""Record, for each candidate repository, whether trained weights are distributed.

The tree is read through a blobless clone, so file contents are not downloaded:
at this stage the question is only whether a weight file is published at all,
where, and whether an architecture specification is published beside it.

A paper that distributes no weights is not a failure of anything. It is the
first branch of the funnel, and counting it is the point.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

# Extensions that carry trained parameters. Kept deliberately wide; what each
# one actually holds is established later, by inspection.
WEIGHT_EXT = {
    ".ckpt": "pytorch/lightning/tf", ".pt": "pytorch", ".pth": "pytorch",
    ".bin": "pytorch/hf", ".safetensors": "safetensors", ".h5": "keras/hdf5",
    ".hdf5": "keras/hdf5", ".keras": "keras", ".pb": "tensorflow",
    ".onnx": "onnx", ".pkl": "pickle", ".pickle": "pickle",
    ".joblib": "joblib", ".npz": "numpy", ".model": "unspecified",
    ".weights": "unspecified", ".index": "tensorflow-ckpt-index",
    ".meta": "tensorflow-ckpt-meta", ".sav": "pickle",
}

# A published architecture specification sitting beside the weights. Where one
# exists the correspondence check needs nothing but the repository itself.
ARCH_HINT = re.compile(r"(model|architecture|config).*\.(json|ya?ml)$", re.I)

DEPOSIT_HOSTS = [
    "figshare", "zenodo", "huggingface", "drive.google", "dropbox",
    "onedrive", "pan.baidu", "mega.nz", "osf.io", "synapse.org", "box.com",
    "s3.amazonaws", "kaggle", "codeocean", "gigadb",
]

README_NAMES = ["README.md", "readme.md", "README.MD", "README", "README.txt",
                "README.rst", "Readme.md"]


def run(cmd, cwd=None, timeout=240):
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout)
    return p.returncode, p.stdout, p.stderr


def scan(repo, workdir):
    rec = {"repo": repo, "reachable": None, "weight_files": [],
           "arch_specs": [], "deposit_links": [], "file_count": None, "note": None}
    dest = os.path.join(workdir, repo.replace("/", "__"))
    url = f"https://github.com/{repo}"
    code, _, err = run(["git", "clone", "--filter=blob:none", "--no-checkout",
                        "--depth", "1", "-q", url, dest])
    if code != 0:
        rec["reachable"] = False
        rec["note"] = (err or "").strip().splitlines()[-1][:200] if err else "clone failed"
        return rec
    rec["reachable"] = True

    code, out, err = run(["git", "ls-tree", "-r", "--name-only", "HEAD"], cwd=dest)
    if code != 0:
        rec["note"] = "tree listing failed"
        return rec
    paths = [p for p in out.splitlines() if p.strip()]
    rec["file_count"] = len(paths)
    for path in paths:
        low = path.lower()
        for ext, kind in WEIGHT_EXT.items():
            if low.endswith(ext):
                rec["weight_files"].append({"path": path, "format": kind})
                break
        if ARCH_HINT.search(path):
            rec["arch_specs"].append(path)

    for name in README_NAMES:
        if name in paths:
            code, out, _ = run(["git", "show", f"HEAD:{name}"], cwd=dest)
            if code == 0:
                low = out.lower()
                rec["deposit_links"] = [h for h in DEPOSIT_HOSTS if h in low]
            break
    return rec


def main(argv):
    repos = [l.strip() for l in open(argv[1], encoding="utf-8")
             if l.strip() and not l.startswith("#")]
    workdir = tempfile.mkdtemp(prefix="repo_scan_")
    out = []
    try:
        for repo in repos:
            print(f"  {repo}", file=sys.stderr, flush=True)
            try:
                out.append(scan(repo, workdir))
            except subprocess.TimeoutExpired:
                out.append({"repo": repo, "reachable": False, "note": "timeout",
                            "weight_files": [], "arch_specs": [], "deposit_links": [],
                            "file_count": None})
    finally:
        shutil.rmtree(workdir, ignore_errors=True)
    json.dump(out, open(argv[2], "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(f"wrote {argv[2]}: {len(out)} repositories", file=sys.stderr)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
