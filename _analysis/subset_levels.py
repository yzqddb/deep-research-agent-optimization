#!/usr/bin/env python3
"""Matched-subset level check: how far do the 6-task arm subsets sit from the 132-task total?

Why this exists
---------------
Every cheap arm in this project ran a 6-task subset, and their deltas are quoted as macro
averages over *shared* idx (so task difficulty cancels inside a pair).  What does NOT cancel is
the reader's instinct to compare an arm's absolute level against a published *full-set* total
(`baseline 0.4223`).  This script prints, per arm, the macro over all its judged tasks and over
the two subsets the arms actually used:

  comply6   = idx [2,22,43,47,68,78]        (r5 / r6 / base6c)
  analysis6 = idx [1,2,34,42,94,116]        (pf / base6a / r6a)

The number that matters is the **anchor's level on the matched subset**: `baseline` scores
0.3704 on comply6 and 0.2624 on analysis6 against 0.4223 over all 132 — i.e. both subsets are
5–16 pp harder than the full set.  So "arm X scored 0.29" says nothing until you know which
tasks it ran and where the anchor sits on those same tasks.

Zero model calls, zero Tavily credits.  Usage:

    "$PY" _analysis/subset_levels.py --json _analysis/results/subset_levels.json
"""
from __future__ import annotations

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import arm_verdicts as av  # noqa: E402
import four_point as fp  # noqa: E402

COMPLY6 = [2, 22, 43, 47, 68, 78]
ANALYSIS6 = [1, 2, 34, 42, 94, 116]
ARMS = ["baseline", "base6c", "r5", "r6", "base6a", "r6a", "pf", "p0_v2_20", "p0_v2_20_cs8b"]


def macro(arm: str, only=None):
    """-> (n_tasks, macro) over the arm's own judged, non-error rows."""
    path = os.path.join(av.BT, f"{av.PREFIX}{arm}.jsonl")
    if not os.path.exists(path):
        return 0, None
    recs, _bad = fp.load_ok(path)
    if only is not None:
        recs = {k: v for k, v in recs.items() if k in only}
    rates = []
    for rec in recs.values():
        _per, (_h, n) = fp.task_rates(rec, fp.DEFAULT_DIMS)
        if n:
            rates.append(_h / n)
    return len(rates), (sum(rates) / len(rates) if rates else None)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default="")
    args = ap.parse_args()

    out = {"bench": av.BT, "subsets": {"comply6": COMPLY6, "analysis6": ANALYSIS6}, "arms": {}}
    print(f"{'arm':<16} {'all':>16} {'comply6':>16} {'analysis6':>16}")
    for arm in ARMS:
        row = {}
        cells = []
        for label, only in (("all", None), ("comply6", set(COMPLY6)), ("analysis6", set(ANALYSIS6))):
            n, m = macro(arm, only)
            row[label] = {"n": n, "macro": None if m is None else round(m, 4)}
            cells.append("     (absent)" if m is None else f"n={n:<4} {m:.4f}")
        out["arms"][arm] = row
        print(f"{arm:<16} " + " ".join(f"{c:>16}" for c in cells))

    b = out["arms"]["baseline"]
    if b["all"]["macro"] is not None:
        for label in ("comply6", "analysis6"):
            if b[label]["macro"] is not None:
                gap = b[label]["macro"] - b["all"]["macro"]
                print(f"anchor gap {label:<10} {b[label]['macro']:.4f} vs all {b['all']['macro']:.4f}"
                      f"  = {gap:+.4f}")
    if args.json:
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump(out, fh, indent=2, ensure_ascii=False)
        print("wrote", args.json)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
