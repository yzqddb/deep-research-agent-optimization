#!/usr/bin/env python3
"""Where does a delivered-but-zero entity actually live in the report?

§7h established the mass: 824 of 1687 report-layer criteria have their quoted span in the
report and still score 0, because the report *mentions* the entity without *asserting* the
proposition. Four lexical instruments failed to locate that gap at criterion level (§35). This
one asks a coarser, purely structural question, which the pipeline can act on:

  when the span occurs, does it occur in prose, in a bullet, in a table cell, or only in a
  heading?

If zeros concentrate in headings and table cells while ones concentrate in prose, then the fix
is a formatting rule ("every table row and heading entity must also appear in an asserting
sentence"), not an entailment checker. If the two populations look the same, that null is also
worth having: it means the mention/assertion difference is not a layout artefact.

Read-only, no judge, no credits.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from collections import Counter, defaultdict
from typing import Dict, List, Optional

LAYER_RANK = {"prose": 0, "bullet": 1, "table": 2, "heading": 3}   # lower = stronger evidence
_RANKED = ("prose", "bullet", "table", "heading")


def classify_line(line: str) -> str:
    s = line.strip()
    if not s:
        return "prose"
    if s.startswith("#"):
        return "heading"
    if s.count("|") >= 2:
        return "table"
    if re.match(r"^([-*+>]|\d{1,2}[.)])\s", s):
        return "bullet"
    return "prose"


def contexts(text: str, span: str) -> Counter:
    """Classify every line that contains the span."""
    out: Counter = Counter()
    for line in text.splitlines():
        if span in line:
            out[classify_line(line)] += 1
    return out


def strongest(c: Counter) -> Optional[str]:
    for name in _RANKED:
        if c.get(name):
            return name
    return None


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser()
    ap.add_argument("--rows", default=os.path.join(here, "results", "criterion_layer_baseline.json"))
    ap.add_argument("--runs", required=True, help="e.g. …/results/runs_baseline/ms_deepresearch_v2_baseline")
    ap.add_argument("--tasks", required=True, help="tasks_and_rubrics.jsonl (idx -> id)")
    ap.add_argument("--layer", default="report")
    ap.add_argument("--idx", default="", help="comma list of idx to restrict to (matched-subset comparisons)")
    ap.add_argument("--json", default="")
    args = ap.parse_args()

    idx2id: Dict[int, str] = {}
    with open(args.tasks, encoding="utf-8") as fh:
        for line in fh:
            if line.strip():
                o = json.loads(line)
                idx2id[int(o["idx"])] = str(o.get("id") or "")
    blob = json.load(open(args.rows, encoding="utf-8"))
    rows: List[Dict[str, object]] = blob["rows"] if isinstance(blob, dict) else blob

    keep = {int(x) for x in args.idx.split(",") if x.strip()} if args.idx else None
    cache: Dict[int, str] = {}
    buckets: Dict[int, Counter] = {s: Counter() for s in (-1, 0, 1)}
    by_dim: Dict[str, Dict[int, Counter]] = defaultdict(lambda: {s: Counter() for s in (-1, 0, 1)})
    examples: Dict[str, List[str]] = defaultdict(list)

    for r in rows:
        if r.get("layer") != args.layer:
            continue
        idx = int(r["idx"])
        if keep and idx not in keep:
            continue
        score = int(r.get("score") or 0)
        if idx not in cache:
            p = os.path.join(args.runs, idx2id.get(idx, ""), "final_report.md")
            cache[idx] = open(p, encoding="utf-8", errors="replace").read() if os.path.exists(p) else ""
        text = cache[idx]
        if not text:
            continue
        spans = [s for s in (r.get("spans") or []) if s]
        if not spans:
            continue
        best = None
        for sp in spans:
            kind = strongest(contexts(text, sp))
            if kind and (best is None or LAYER_RANK[kind] < LAYER_RANK[best]):
                best = kind
        if not best:
            continue
        buckets[score][best] += 1
        by_dim[str(r.get("dim"))][score][best] += 1
        if score == 0 and len(examples[best]) < 5:
            examples[best].append(f"idx {idx}: {spans[0][:60]}")

    def line(c: Counter) -> str:
        n = sum(c.values()) or 1
        return "  ".join(f"{k}={c.get(k, 0)} ({c.get(k, 0) / n:5.1%})" for k in _RANKED)

    print(f"report-layer criteria whose span is present, by strongest context  (runs={os.path.basename(args.runs)})")
    for score, label in ((-1, "score -1 (contradicted)"), (0, "score 0 (assertion gap)"), (1, "score 1 (control)")):
        if buckets[score]:
            print(f"  {label:<24} n={sum(buckets[score].values()):<5} {line(buckets[score])}")
    for dim, d in sorted(by_dim.items()):
        for score, label in ((-1, "-1"), (0, "0"), (1, "1")):
            if d[score]:
                print(f"    {dim:<12} score {label}  n={sum(d[score].values()):<5} {line(d[score])}")
    if examples:
        print("\n  zero-scored examples per context:")
        for k in _RANKED:
            for e in examples.get(k, [])[:3]:
                print(f"    {k:<8} {e}")
    if args.json:
        json.dump({"buckets": {str(k): dict(v) for k, v in buckets.items()},
                   "by_dim": {k: {str(s): dict(v) for s, v in d.items()} for k, d in by_dim.items()}},
                  open(args.json, "w", encoding="utf-8"), ensure_ascii=False)
        print("wrote", args.json)
    return 0


if __name__ == "__main__":
    sys.exit(main())
