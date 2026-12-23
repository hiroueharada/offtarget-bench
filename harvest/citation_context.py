"""Classify who cites each tool in the corpus.

The question is whether this literature is read outside itself. A set of tools
cited only by other tool papers is a closed loop, and the proportion is
measurable: for each corpus paper, retrieve the papers that cite it and sort
them by the kind of work they report.

Classification is by journal first and by title words second. That is a proxy,
not a reading of each paper, and it is stated as one: a methods paper in a
biology journal will be misfiled, and so will a tool paper whose title says
nothing about method. The proxy is useful only because the expected signal is
large — a closed loop looks like 90 per cent, not 55.

Needs network access to www.ebi.ac.uk.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.parse
import urllib.request

BASE = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"

# Venues that publish computational method work almost exclusively.
METHOD_VENUES = {
    "bioinformatics", "brief bioinform", "briefings in bioinformatics",
    "bmc bioinformatics", "plos comput biol", "plos computational biology",
    "comput struct biotechnol j", "comput biol med", "j comput biol",
    "ieee/acm trans comput biol bioinform", "bioinform adv", "gigascience",
    "nucleic acids res", "sci rep", "entropy (basel)", "biology (basel)",
    "ieee access", "front genet", "int j mol sci", "genes (basel)",
    "interdiscip sci", "bmc genomics", "methods", "patterns (n y)",
    "nar genom bioinform", "j chem inf model", "neurocomputing",
}

# Words that mark a citing paper as a computational contribution.
METHOD_WORDS = (
    "deep learning", "machine learning", "neural network", "transformer",
    "language model", "prediction model", "predictor", "algorithm",
    "computational", "in silico", "benchmark", "framework", "bert",
    "attention", "embedding", "classifier", "feature extraction",
)

# Words that mark laboratory, preclinical or clinical work.
BENCH_WORDS = (
    "patient", "clinical trial", "in vivo", "mice", "mouse", "primary cells",
    "hematopoietic", "therapy", "therapeutic", "preclinical", "knock-in",
    "knockout", "transfection", "electroporation", "guide-seq", "circle-seq",
    "change-seq", "discover-seq", "zebrafish", "organoid", "xenograft",
    "cell line", "ipsc", "hspc", "treatment", "efficacy", "toxicity",
)

REVIEW_WORDS = ("review", "perspective", "advances in", "overview",
                "state of the art", "landscape", "challenges and")


def fetch(query, page_size=100, cursor="*"):
    params = {"query": query, "format": "json", "pageSize": str(page_size),
              "resultType": "lite", "cursorMark": cursor}
    url = BASE + "?" + urllib.parse.urlencode(params)
    with urllib.request.urlopen(url, timeout=60) as fh:
        return json.load(fh)


def find_paper(title_phrase):
    data = fetch(f'TITLE:"{title_phrase}"', page_size=5)
    hits = data.get("resultList", {}).get("result", [])
    return hits[0] if hits else None


def citing(pmid):
    out, cursor = [], "*"
    while True:
        data = fetch(f"CITES:{pmid}_MED", page_size=100, cursor=cursor)
        hits = data.get("resultList", {}).get("result", [])
        out.extend(hits)
        nxt = data.get("nextCursorMark")
        if not nxt or nxt == cursor or not hits:
            break
        cursor = nxt
        time.sleep(0.5)
    return out


def classify(rec):
    journal = (rec.get("journalTitle") or "").strip().lower()
    title = (rec.get("title") or "").lower()
    if any(w in title for w in REVIEW_WORDS):
        kind = "review"
    elif any(w in title for w in BENCH_WORDS):
        kind = "bench/clinical"
    elif journal in METHOD_VENUES or any(w in title for w in METHOD_WORDS):
        kind = "method"
    else:
        kind = "unclassified"
    return kind


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("tools", help="JSON: {tool name: distinctive title phrase}")
    ap.add_argument("-o", "--output", default="harvest/citation_context.json")
    args = ap.parse_args(argv)

    spec = json.load(open(args.tools, encoding="utf-8"))
    results = {}
    for tool, phrase in spec.items():
        paper = find_paper(phrase)
        if not paper:
            results[tool] = {"status": "paper not found", "phrase": phrase}
            print(f"{tool:<22} paper not found for {phrase!r}", file=sys.stderr)
            continue
        pmid = paper.get("pmid")
        cites = citing(pmid) if pmid else []
        counts = {}
        for c in cites:
            counts[classify(c)] = counts.get(classify(c), 0) + 1
        results[tool] = {
            "status": "ok", "pmid": pmid, "title": paper.get("title"),
            "journal": paper.get("journalTitle"), "year": paper.get("pubYear"),
            "cited_by": len(cites), "by_kind": counts,
            "citing": [{"pmid": c.get("pmid"), "title": c.get("title"),
                        "journal": c.get("journalTitle"), "year": c.get("pubYear"),
                        "kind": classify(c)} for c in cites],
        }
        bench = counts.get("bench/clinical", 0)
        print(f"{tool:<22} pmid {pmid:<10} cited {len(cites):>4}   "
              f"bench/clinical {bench:>3}   {counts}", file=sys.stderr)
        time.sleep(0.5)

    json.dump(results, open(args.output, "w", encoding="utf-8"),
              indent=1, ensure_ascii=False)

    tot = {"method": 0, "bench/clinical": 0, "review": 0, "unclassified": 0}
    for r in results.values():
        for k, v in (r.get("by_kind") or {}).items():
            tot[k] = tot.get(k, 0) + v
    n = sum(tot.values()) or 1
    print("\nacross the corpus:", file=sys.stderr)
    for k, v in sorted(tot.items(), key=lambda kv: -kv[1]):
        print(f"  {k:<18}{v:>5}  {100*v/n:5.1f}%", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
