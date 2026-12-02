#!/usr/bin/env python3
"""Which tasks to spend metered credits on: rank by addressable ceiling per task.

Every arm in this project was launched on `--limit N` = the *first N rows* of the task file,
which is an arbitrary window: it is not chosen for how much of the target mechanism each task
carries. Since generation costs ~142 Tavily credits per task and the judge is free, the only
lever on statistical power per credit is **which tasks** you run.

This script ranks the 132 tasks of DRB II by the mass that a given mechanism could plausibly
move, using the criterion-level baseline (free, already computed):

  --mechanism assert      -> delivered-but-zero criteria  (span is in the report, score 0)
                             the target of §7h's +0.216 assertion block and of arm r4
  --mechanism retrieval   -> absent  criteria             (span nowhere: not report/notes/bodies)
                             the target of arm r3 (query-directed retrieval)
  --mechanism deliver     -> notes_only + bodies_only     (in the store, not in the report)

Output: per-task mass, the descending ranking, and a comparison of the arbitrary `1..N` window
against the top-N window (how much more mass per credit you get by choosing).

Read-only, no judge, no credits.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from collections import defaultdict
from typing import Dict, List

MECH = {
    "assert": ("report", 0),
    "retrieval": ("absent", None),
    "deliver": (("notes_only", "bodies_only"), None),
}


def mass_of(rows: List[Dict[str, object]], mech: str) -> int:
    layer, score = MECH[mech]
    n = 0
    for r in rows:
        lay = r.get("layer")
        if isinstance(layer, tuple):
            hit = lay in layer
        else:
            hit = lay == layer
        if not hit:
            continue
        if score is not None and int(r.get("score") or 0) != score:
            continue
        n += 1
    return n


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser()
    ap.add_argument("--rows", default=os.path.join(here, "results", "criterion_layer_baseline.json"))
    ap.add_argument("--mechanism", default="assert", choices=sorted(MECH))
    ap.add_argument("--window", type=int, default=12, help="the arbitrary --limit arm window (idx 1..N)")
    ap.add_argument("--top", type=int, default=12)
    ap.add_argument("--json", default="")
    args = ap.parse_args()

    blob = json.load(open(args.rows, encoding="utf-8"))
    rows: List[Dict[str, object]] = blob["rows"] if isinstance(blob, dict) else blob

    by_idx: Dict[int, List[Dict[str, object]]] = defaultdict(list)
    for r in rows:
        by_idx[int(r["idx"])].append(r)

    per: List[Dict[str, object]] = []
    for idx, rs in by_idx.items():
        m = mass_of(rs, args.mechanism)
        per.append({"idx": idx, "task_id": rs[0].get("task_id"), "criteria": len(rs),
                    "mass": m, "mass_per_criterion": (m / len(rs)) if rs else 0.0})
    per.sort(key=lambda d: (-int(d["mass"]), int(d["idx"])))

    total = sum(int(d["mass"]) for d in per)
    win = [d for d in per if int(d["idx"]) <= args.window]
    top = per[: args.top]
    win_mass = sum(int(d["mass"]) for d in win)
    top_mass = sum(int(d["mass"]) for d in top)

    print(f"mechanism={args.mechanism}  tasks={len(per)}  total addressable criteria={total}")
    print(f"  arbitrary window idx 1..{args.window}: {len(win)} tasks, mass={win_mass}"
          f"  ({win_mass / max(1, len(win)):.1f}/task)")
    print(f"  top-{args.top} by mass:              {len(top)} tasks, mass={top_mass}"
          f"  ({top_mass / max(1, len(top)):.1f}/task)"
          f"  => {top_mass / max(1, win_mass):.2f}x the mass for the same credits")
    print(f"  top-{args.top} idx: {','.join(str(d['idx']) for d in top)}")
    print()
    print(f"{'rank':>4} {'idx':>4} {'task_id':<10} {'crit':>5} {'mass':>5} {'mass/crit':>9}  in-window")
    for k, d in enumerate(per[: max(args.top * 2, 24)], 1):
        print(f"{k:>4} {int(d['idx']):>4} {str(d['task_id']):<10} {int(d['criteria']):>5}"
              f" {int(d['mass']):>5} {float(d['mass_per_criterion']):>9.3f}"
              f"  {'yes' if int(d['idx']) <= args.window else ''}")
    if args.json:
        json.dump({"mechanism": args.mechanism, "total": total, "window_mass": win_mass,
                   "top_mass": top_mass, "per_task": per},
                  open(args.json, "w", encoding="utf-8"), ensure_ascii=False)
        print("wrote", args.json)
    return 0


if __name__ == "__main__":
    sys.exit(main())
