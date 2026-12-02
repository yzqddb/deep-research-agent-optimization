#!/usr/bin/env python3
"""notes_handoff.py -- size the "value reached the corpus but never became a note" leak.

Reads the per-criterion rows produced by `_analysis/doi_abstention_census.py`
(`results/doi_abstention_census_<arm>.json`) and reports, for every *missed*
judged criterion (score == 0) where the required value is present in the fetched
corpus, how many of them never made it into the arm's own notes -- and of those,
how many never made it into the report either.

Why this cell matters: `RUNBOOK_rounds.md` §58 established that notes are
prose-shaped (1.9% contain a markdown table) while the fetched bodies are 26.0%
tabular, so tabular numeric evidence is dropped at note-creation time. A value
that is in bodies, absent from notes and absent from the report did not fail at
the *writing* stage -- it never arrived there.

The `pts` column divides by 3880 (the full 132-task criterion count) and is an
UPPER BOUND on the macro total if a notes-side fix recovered every one of those
criteria; treat it as an ordering device, not a prediction.

Row fields consumed (as written by doi_abstention_census.py):
    idx, claim, dim, criterion, score, yearish, bodies=[hits, hits_with_doi],
    notes=[hits, hits_with_doi], report=[hits, hits_with_doi]

Usage:
    notes_handoff.py results/doi_abstention_census_baseline.json [...more]
    notes_handoff.py --json results/notes_handoff_baseline.json  <census.json>
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from typing import Dict, List

TOTAL_CRITERIA = 3880          # full 132-task arm, the denominator of the macro total
ALL = "all"


def load(path: str) -> Dict[str, object]:
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def rows_of(doc: Dict[str, object]) -> List[Dict[str, object]]:
    return [r for t in doc["per_task"] for r in t["rows"]]      # type: ignore[index]


def block(name: str, missed: List[Dict[str, object]], per: float) -> Dict[str, object]:
    n = len(missed)
    if not n:
        return {"name": name, "missed": 0}
    in_bodies = [r for r in missed if r["bodies"][0] > 0]                       # type: ignore[index]
    with_doi = [r for r in in_bodies if r["bodies"][1] > 0]                     # type: ignore[index]
    not_notes = [r for r in in_bodies if r["notes"][0] == 0]                    # type: ignore[index]
    in_report = [r for r in not_notes if r["report"][0] > 0]                    # type: ignore[index]
    lost = [r for r in not_notes if r["report"][0] == 0]                        # type: ignore[index]
    dims: Dict[str, int] = {}
    for r in not_notes:
        dims[r["dim"]] = dims.get(r["dim"], 0) + 1                             # type: ignore[index]
    print(f"  [{name}] missed={n}")
    print(f"    value in bodies       : {len(in_bodies):5d} ({len(in_bodies)/n:6.1%})"
          f"   of which with DOI: {len(with_doi)}")
    print(f"    ... and NOT in notes  : {len(not_notes):5d} ({len(not_notes)/n:6.1%})"
          f"   fixable-by-notes cell <= +{len(not_notes)*per:.4f} pts")
    print(f"        already in report : {len(in_report):5d}      never in report: {len(lost):5d}"
          f"   <= +{len(lost)*per:.4f} pts")
    print(f"        by dim            : {dims}")
    return {"name": name, "missed": n, "in_bodies": len(in_bodies), "with_doi": len(with_doi),
            "not_in_notes": len(not_notes), "already_in_report": len(in_report),
            "never_in_report": len(lost), "by_dim": dims,
            "pts_upper_bound": round(len(not_notes) * per, 4),
            "pts_upper_bound_never_in_report": round(len(lost) * per, 4)}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("census", nargs="+", help="doi_abstention_census_*.json")
    ap.add_argument("--json", help="write the summary here")
    ap.add_argument("--total", type=int, default=TOTAL_CRITERIA)
    args = ap.parse_args()
    per = 1.0 / args.total
    out: Dict[str, object] = {"per_criterion": per, "total_criteria": args.total, "arms": []}
    for path in args.census:
        doc = load(path)
        rows = rows_of(doc)
        missed = [r for r in rows if r["score"] == 0]
        strict = [r for r in missed if not r["yearish"] and r["bodies"][0] <= 500]
        label = str(doc.get("label") or os.path.basename(path))
        print(f"=== {label}  ({os.path.basename(path)})")
        print(f"    tasks={len(doc['per_task'])} rows={len(rows)}  "
              f"1 criterion = +{per:.5f} of the macro total")
        arms = {"label": label, "tasks": len(doc["per_task"]), "rows": len(rows),
                "all": block(ALL, missed, per), "strict": block("strict (non-yearish, bodies<=500)", strict, per)}
        out["arms"].append(arms)
        print()
    if args.json:
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump(out, fh, ensure_ascii=False, indent=1)
        print(f"wrote {args.json}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
