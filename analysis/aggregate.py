"""Aggregate audit records into the figures the paper reports.

Reads every audits/*/audit.yml and prints the level distribution and failure-mode
frequencies. The paper's numbers are generated here, never typed by hand
(protocol/criteria.md section 9).

Usage:
    python analysis/aggregate.py [--audits audits] [--format {text,markdown,csv}]
"""

from __future__ import annotations

import argparse
import csv
import sys
from collections import Counter
from pathlib import Path

import yaml

LEVELS = ["L0", "L1", "L2", "L3", "L4", "L5"]
STATUSES = {"pass", "fail", "undetermined"}


def load_audits(root: Path) -> list[dict]:
    records = []
    for path in sorted(root.glob("*/audit.yml")):
        if path.parent.name.startswith("_"):
            continue
        with path.open(encoding="utf-8") as handle:
            record = yaml.safe_load(handle)
        if not record or not record.get("tool"):
            print(f"skipping {path}: no tool name", file=sys.stderr)
            continue
        record["_path"] = path
        records.append(record)
    return records


def validate(record: dict) -> list[str]:
    """Return the problems found, so a malformed record fails loudly."""
    problems = []
    levels = record.get("levels") or {}
    for name in LEVELS:
        entry = levels.get(name)
        if entry is None:
            continue
        status = entry.get("status")
        if status not in STATUSES:
            problems.append(f"{name}: status {status!r} is not one of {sorted(STATUSES)}")
        if status == "fail" and not entry.get("codes"):
            problems.append(f"{name}: status 'fail' needs at least one code")
        if status == "undetermined" and not entry.get("note"):
            problems.append(f"{name}: status 'undetermined' needs a note")
    reached = record.get("level_reached")
    if reached not in LEVELS:
        problems.append(f"level_reached {reached!r} is not one of {LEVELS}")

    year = record.get("published_year")
    if not isinstance(year, int) or not 1990 < year < 2100:
        problems.append(f"published_year {year!r} is not a four-digit year (§9)")

    artifacts = record.get("artifacts")
    if artifacts is None:
        if record.get("deposit_doi"):
            problems.append(
                "deposit_doi is set but no artifacts are listed; §9 requires the "
                "separately distributed files the audit examined"
            )
    elif not isinstance(artifacts, list):
        problems.append("artifacts must be a list")
    else:
        for i, art in enumerate(artifacts):
            art = art or {}
            where = art.get("name") or art.get("role") or f"artifacts[{i}]"
            for field in ("role", "name", "digest", "publisher_digest",
                          "publisher_digest_source"):
                if not art.get(field):
                    problems.append(f"{where}: {field} is absent (§9)")
            if art.get("match") not in (True, False):
                problems.append(f"{where}: match must be true or false (§9)")
            elif art.get("match") is False and not art.get("note"):
                problems.append(
                    f"{where}: match is false, which is a finding, and needs a note (§9)"
                )
            digest, published = art.get("digest") or {}, art.get("publisher_digest") or {}
            shared = set(digest) & set(published)
            if digest and published and not shared:
                problems.append(
                    f"{where}: digest and publisher_digest share no algorithm, so "
                    "they were never compared"
                )
            for algo in shared:
                agree = str(digest[algo]).lower() == str(published[algo]).lower()
                if agree is not (art.get("match") is True):
                    problems.append(
                        f"{where}: match is {art.get('match')!r} but the {algo} values "
                        f"{'agree' if agree else 'differ'}"
                    )
    return problems


def level_distribution(records: list[dict]) -> Counter:
    return Counter(r.get("level_reached") for r in records)


def code_frequency(records: list[dict], status: str = "fail") -> Counter:
    """Count codes on levels with the given status.

    Codes attached to an 'undetermined' level are cited reasons, not findings of this
    audit, and are counted separately so the two are never summed together.
    """
    counts: Counter = Counter()
    for record in records:
        for entry in (record.get("levels") or {}).values():
            if entry.get("status") != status:
                continue
            for code in entry.get("codes") or []:
                counts[code] += 1
    return counts


def undetermined(records: list[dict]) -> list[tuple[str, str]]:
    out = []
    for record in records:
        for name, entry in (record.get("levels") or {}).items():
            if entry.get("status") == "undetermined":
                out.append((record["tool"], name))
    return out


def emit(records: list[dict], fmt: str) -> None:
    dist = level_distribution(records)
    codes = code_frequency(records, "fail")
    cited = code_frequency(records, "undetermined")
    total = len(records)

    if fmt == "csv":
        writer = csv.writer(sys.stdout)
        writer.writerow(["metric", "key", "count"])
        for level in LEVELS:
            writer.writerow(["level_reached", level, dist.get(level, 0)])
        for code, count in codes.most_common():
            writer.writerow(["failure_code", code, count])
        for code, count in cited.most_common():
            writer.writerow(["cited_code_undetermined", code, count])
        return

    bullet = "- " if fmt == "markdown" else "  "
    head = "## " if fmt == "markdown" else ""

    print(f"{head}Audited tools: {total}\n")
    print(f"{head}Level reached")
    for level in LEVELS:
        count = dist.get(level, 0)
        share = f"{100 * count / total:.0f}%" if total else "-"
        print(f"{bullet}{level}: {count} ({share})")
    print()
    print(f"{head}Failure codes observed")
    if not codes:
        print(f"{bullet}none recorded")
    for code, count in codes.most_common():
        print(f"{bullet}{code}: {count}")
    print()
    print(f"{head}Codes cited on undetermined levels (not our findings)")
    if not cited:
        print(f"{bullet}none")
    for code, count in cited.most_common():
        print(f"{bullet}{code}: {count}")
    print()
    pending = undetermined(records)
    print(f"{head}Undetermined levels")
    if not pending:
        print(f"{bullet}none")
    for tool, level in pending:
        print(f"{bullet}{tool} {level}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audits", default="audits", type=Path)
    parser.add_argument("--format", default="text", choices=["text", "markdown", "csv"])
    args = parser.parse_args()

    if not args.audits.is_dir():
        print(f"no such directory: {args.audits}", file=sys.stderr)
        return 2

    records = load_audits(args.audits)
    if not records:
        print("no audit records found", file=sys.stderr)
        return 1

    failed = False
    for record in records:
        problems = validate(record)
        for problem in problems:
            print(f"{record['_path']}: {problem}", file=sys.stderr)
            failed = True
    if failed:
        return 1

    emit(records, args.format)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
