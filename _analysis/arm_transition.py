#!/usr/bin/env python3
"""Paired transition table between two arms' rubric ledgers.

Reads two `--dump-rows` TSVs from `_analysis/rubric_loss_ledger.py`
(columns: idx, tid, dim, lvl, sc, criterion) and joins them on
(idx, dim, criterion).  Prints, for the shared criteria:

  * the (a.sc, b.sc) contingency table
  * for every criterion b EARNED and a did not: which cell a had it in
    (report / notes_only / bodies_only / nowhere) -- i.e. where the material
    already was when a failed
  * for every criterion b LOST and a earned: which cell b had it in
  * the same two breakdowns per dimension

That is the mechanism signature of an intervention that changes what the
writer is given: if the gained criteria were sitting in `report` for arm a,
the intervention did not add information, it changed whether the writer
asserted what it already had; if they were `notes_only`/`bodies_only`, the
intervention changed what reached the report.

Usage:
    arm_transition.py --a base6c=.../ledger_base6c_rows.tsv --b r6=.../ledger_r6_rows.tsv
                      [--json OUT]
"""
from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from typing import Dict, Tuple

CELL_ORDER = ("report", "notes_only", "bodies_only", "nowhere")


def load(path: str) -> Dict[Tuple[str, str, str], Tuple[str, int]]:
    rows: Dict[Tuple[str, str, str], Tuple[str, int]] = {}
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.rstrip("\n")
            if not line:
                continue
            parts = line.split("\t")
            if len(parts) < 6:
                continue
            idx, _tid, dim, lvl, sc, crit = parts[0], parts[1], parts[2], parts[3], parts[4], "\t".join(parts[5:])
            try:
                score = int(sc)
            except ValueError:
                continue
            rows[(idx, dim, crit)] = (lvl, score)
    return rows


def breakdown(pairs) -> Dict[str, int]:
    """pairs = iterable of layer values; returns layer -> count, ordered."""
    c = Counter(pairs)
    return {k: c.get(k, 0) for k in CELL_ORDER if c.get(k, 0)} | {
        k: v for k, v in c.items() if k not in CELL_ORDER
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--a", required=True, help="label=path (the reference arm)")
    ap.add_argument("--b", required=True, help="label=path (the intervention arm)")
    ap.add_argument("--json", dest="json_out", default=None)
    ap.add_argument("--full", action="store_true",
                    help="the TSVs hold the whole rubric population, not only the zero rows. "
                         "By default we assume --dump-rows output, which lists ONLY zero-scored "
                         "criteria: membership then means 'zero', absence means 'earned' -- "
                         "otherwise every shared row is a 0/0 and the table is useless.")
    args = ap.parse_args()

    la, pa = args.a.split("=", 1)
    lb, pb = args.b.split("=", 1)
    A, B = load(pa), load(pb)

    if not args.full:
        # turns a zeros-only dump into a scored view: anything the arm did NOT dump was earned
        # (or not in its population at all -- both arms use the same task subset here).
        allk = set(A) | set(B)
        A = {k: (A[k][0] if k in A else "(earned)", 0 if k in A else 1) for k in allk}
        B = {k: (B[k][0] if k in B else "(earned)", 0 if k in B else 1) for k in allk}

    shared = sorted(set(A) & set(B))
    only_a, only_b = sorted(set(A) - set(B)), sorted(set(B) - set(A))

    print(f"a = {la}  rows={len(A)}")
    print(f"b = {lb}  rows={len(B)}")
    print(f"shared criteria: {len(shared)}   only in {la}: {len(only_a)}   only in {lb}: {len(only_b)}")
    print()

    cont: Counter = Counter()
    for k in shared:
        cont[(A[k][1], B[k][1])] += 1
    print("contingency (a.score, b.score) -> criteria")
    for (sa, sb), n in sorted(cont.items()):
        tag = ""
        if sa == 0 and sb == 1:
            tag = "  <- b gained"
        elif sa == 1 and sb == 0:
            tag = "  <- b lost"
        print(f"    a={sa:+d} b={sb:+d}  {n:5d}{tag}")
    print()

    gained = [k for k in shared if A[k][1] != 1 and B[k][1] == 1]
    lost = [k for k in shared if A[k][1] == 1 and B[k][1] != 1]

    print(f"b gained {len(gained)} criteria that a did not earn -- where a had the material:")
    for lvl, n in breakdown(A[k][0] for k in gained).items():
        print(f"    {lvl:<12} {n:5d}  ({n / len(gained):6.1%})" if gained else "")
    print(f"b lost {len(lost)} criteria that a earned -- where b had the material:")
    for lvl, n in breakdown(B[k][0] for k in lost).items():
        print(f"    {lvl:<12} {n:5d}  ({n / len(lost):6.1%})" if lost else "")
    print()

    bydim: Dict[str, Dict[str, Dict[str, int]]] = defaultdict(dict)
    for dim in sorted({k[1] for k in shared}):
        g = [k for k in gained if k[1] == dim]
        l = [k for k in lost if k[1] == dim]
        bydim[dim] = {
            "n": len([k for k in shared if k[1] == dim]),
            "gained": len(g),
            "lost": len(l),
            "gained_from": breakdown(A[k][0] for k in g) if g else {},
            "lost_from": breakdown(B[k][0] for k in l) if l else {},
        }
    print("by dimension: n / gained / lost (gained_from -> a's cell)")
    for dim, d in bydim.items():
        print(f"    {dim:<13} n={d['n']:<5} gained={d['gained']:<4} lost={d['lost']:<4} gained_from={d['gained_from']}")

    if args.json_out:
        with open(args.json_out, "w", encoding="utf-8") as fh:
            json.dump({
                "a": {"label": la, "path": pa, "rows": len(A)},
                "b": {"label": lb, "path": pb, "rows": len(B)},
                "shared": len(shared),
                "only_a": len(only_a),
                "only_b": len(only_b),
                "contingency": {f"{sa},{sb}": n for (sa, sb), n in sorted(cont.items())},
                "gained": {"n": len(gained), "a_cells": breakdown(A[k][0] for k in gained) if gained else {}},
                "lost": {"n": len(lost), "b_cells": breakdown(B[k][0] for k in lost) if lost else {}},
                "by_dim": bydim,
            }, fh, indent=1)
        print(f"\nwrote {args.json_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
