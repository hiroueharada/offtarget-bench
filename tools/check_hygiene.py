"""Static gates on what the repository publishes about itself.

Three things must not appear in this project's own files, for reasons the method
states about other people's:

  - a default path that reads an artifact by loading it, which requirement R2
    forbids during a procedure meant to establish what an artifact is;
  - a path from the machine that ran the screen, which identifies nothing to a
    reader and is the defect the manifest exists to remove;
  - an unresolved placeholder left in text that claims to report a result.

Paths recorded as evidence about an audited artifact are a different thing from
our own leaked paths, and the audit notes are exempt by name rather than by
pattern, so the exemption is visible.

    python3 -I tools/check_hygiene.py
"""

from __future__ import annotations

import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Audit notes quote the metadata of artifacts screened, which can contain the
# depositor's own paths. That is evidence, not leakage. This file is exempt from
# its own patterns, which it necessarily contains. Both exemptions are by name, so
# that what is excused is visible rather than hidden in a pattern.
EVIDENCE = {"audits/cclmoff/notes.md", "tools/check_hygiene.py"}

SKIP_DIRS = {".git", "artifacts", "__pycache__", ".pytest_cache"}
TEXT = {".py", ".md", ".json", ".yml", ".yaml", ".cff", ".txt"}


def files():
    for base, dirs, names in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in names:
            path = os.path.join(base, name)
            rel = os.path.relpath(path, ROOT)
            if os.path.splitext(name)[1] in TEXT and rel not in EVIDENCE:
                yield rel, path


def main() -> int:
    problems = []
    for rel, path in files():
        with open(path, encoding="utf-8", errors="replace") as fh:
            for n, line in enumerate(fh, 1):
                if "torch.load" in line and "inspect_checkpoint.py" not in rel:
                    problems.append(f"{rel}:{n}: torch.load outside the opt-in reader")
                if re.search(r"/home/(claude|runner)/", line):
                    problems.append(f"{rel}:{n}: a path from the machine that ran the screen")
                if "[VERIFY]" in line:
                    problems.append(f"{rel}:{n}: unresolved [VERIFY] placeholder")

    print("## Hygiene gates\n")
    if problems:
        print(f"- {len(problems)} problem(s):\n")
        for p in problems[:30]:
            print(f"  - {p}")
        return 1
    print("- no loading reader by default, no local paths, no placeholders")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
