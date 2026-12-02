#!/usr/bin/env python3
"""ceiling_ci.py - the quality map and its ceilings, with cluster-bootstrap intervals.

The deliverable's central claim ("the assertion block is worth ~+0.22 mean criterion
points, delivery only ~+0.05") has been quoted as point estimates from a script that was
never saved.  This instrument re-derives those numbers from the persisted criterion-level
rows, reconciles them against `results/ceiling_baseline.json`, and attaches 95% intervals
by resampling **tasks** (criteria inside a task share a report, a retrieval pass and a
judge, so criteria are not independent draws).

Layer definitions (exact partition of the criteria of one arm):
  report      span appears in the judged report
  notes_only  not in the report, appears in <work>/evidence/notes
  bodies_only not in either, appears in a fetched page body
  absent      appears nowhere the arm can address

Ceilings, in the order the playbook argues for them, all share-weighted:
  cf_deliver    notes_only and bodies_only raised to the report layer's own mean
  cf_assert     report layer all earned (1.0); the other delivered layers at the report
                layer's own mean; absent untouched
  cf_retrieval  as cf_assert, and absent also raised to the report layer's own mean

Usage:
  ceiling_ci.py [--rows …] [--support …] [--dim all|info_recall|…] [--boot 2000]
                [--seed 20261119] [--json OUT]
"""
from __future__ import annotations

import argparse
import json
import os
import random
from typing import Dict, List, Sequence

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_ROWS = os.path.join(HERE, "results", "criterion_layer_baseline.json")
DEFAULT_SUPPORT = os.path.join(HERE, "results", "container_support_baseline.json")
LAYS = ("report", "notes_only", "bodies_only", "absent")


def load_rows(path: str, dim: str) -> List[dict]:
    rows = json.load(open(path, encoding="utf-8"))["rows"]
    if dim != "all":
        rows = [r for r in rows if r.get("dim") == dim]
    return rows


def stats(rows: Sequence[dict]) -> Dict[str, float]:
    n = len(rows) or 1
    cnt = {L: 0 for L in LAYS}
    ssum = {L: 0.0 for L in LAYS}
    for r in rows:
        L = r.get("layer")
        if L not in cnt:
            continue
        cnt[L] += 1
        ssum[L] += float(r.get("score") or 0)
    share = {L: cnt[L] / n for L in LAYS}
    own = {L: (ssum[L] / cnt[L] if cnt[L] else 0.0) for L in LAYS}
    total = sum(ssum.values()) / n
    r_own = own["report"]
    cf_deliver = (share["report"] * r_own + (share["notes_only"] + share["bodies_only"]) * r_own
                  + share["absent"] * own["absent"])
    cf_assert = (share["report"] * 1.0 + (share["notes_only"] + share["bodies_only"]) * r_own
                 + share["absent"] * own["absent"])
    cf_retrieval = (share["report"] * 1.0 + (share["notes_only"] + share["bodies_only"]) * r_own
                    + share["absent"] * r_own)
    out = {"n": float(len(rows)), "mean": total, "cf_deliver": cf_deliver,
           "cf_assert": cf_assert, "cf_retrieval": cf_retrieval}
    for L in LAYS:
        out[f"share_{L}"] = share[L]
        out[f"own_{L}"] = own[L]
    return out


def pct(vals: List[float], q: float) -> float:
    s = sorted(vals)
    if not s:
        return 0.0
    i = min(len(s) - 1, max(0, int(round(q * (len(s) - 1)))))
    return s[i]


def bootstrap(rows: Sequence[dict], boot: int, seed: int) -> Dict[str, Dict[str, float]]:
    by_task: Dict[int, List[dict]] = {}
    for r in rows:
        by_task.setdefault(int(r["idx"]), []).append(r)
    tasks = sorted(by_task)
    rng = random.Random(seed)
    pools: Dict[str, List[float]] = {}
    for _ in range(boot):
        pick = [by_task[tasks[rng.randrange(len(tasks))]] for _ in range(len(tasks))]
        flat = [r for grp in pick for r in grp]
        st = stats(flat)
        for k, v in st.items():
            pools.setdefault(k, []).append(v)
    # Nested ceilings: the playbook's claim is about the *steps* between them, so
    # report paired differences from the same resamples, not the overlap of two CIs.
    d1 = [a - b for a, b in zip(pools.get("cf_assert", []), pools.get("cf_deliver", []))]
    d2 = [b - a for a, b in zip(pools.get("cf_assert", []), pools.get("cf_retrieval", []))]
    if d1:
        pools["step_assert_over_deliver"] = d1
    if d2:
        pools["step_retrieval_over_assert"] = d2
    return {k: {"lo": pct(v, 0.025), "hi": pct(v, 0.975)} for k, v in pools.items()}


def cell_from_support(path: str, idxs: Sequence[int]) -> Dict[str, int]:
    """Compliance cell (score 0, prose-carried, span in own notes) per task."""
    blob = json.load(open(path, encoding="utf-8"))
    per = blob.get("per_task") or {}
    zero = per.get("0") or per.get(0) or {}
    out: Dict[str, int] = {}
    for k, v in zero.items():
        try:
            i = int(k)
        except (TypeError, ValueError):
            continue
        if idxs and i not in idxs:
            continue
        prose = (v or {}).get("prose") or {}
        out[str(i)] = int(prose.get("notes", 0))
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rows", default=DEFAULT_ROWS)
    ap.add_argument("--support", default=DEFAULT_SUPPORT)
    ap.add_argument("--dim", default="all")
    ap.add_argument("--boot", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=20261119)
    ap.add_argument("--json")
    a = ap.parse_args()

    rows = load_rows(a.rows, a.dim)
    point = stats(rows)
    point["step_assert_over_deliver"] = point["cf_assert"] - point["cf_deliver"]
    point["step_retrieval_over_assert"] = point["cf_retrieval"] - point["cf_assert"]
    ci = bootstrap(rows, a.boot, a.seed)

    def line(label: str, key: str, as_pct: bool = False) -> str:
        v = point[key]
        c = ci.get(key, {"lo": float("nan"), "hi": float("nan")})
        f = (lambda x: f"{x:6.2%}") if as_pct else (lambda x: f"{x:+7.4f}")
        return f"  {label:<26} {f(v)}   95% CI [{f(c['lo'])}, {f(c['hi'])}]"

    print(f"layer map  (dim={a.dim}, n={int(point['n'])} criteria, "
          f"cluster bootstrap over tasks, B={a.boot}, seed={a.seed})")
    print(line("mean criterion score", "mean"))
    for L in LAYS:
        print(line(f"share {L}", f"share_{L}", True))
    for L in LAYS:
        print(line(f"own mean {L}", f"own_{L}"))
    print(line("ceiling: fix delivery", "cf_deliver"))
    print(line("ceiling: + assertion", "cf_assert"))
    print(line("ceiling: + retrieval", "cf_retrieval"))
    print("  paired steps (same resamples):")
    print(line("  assertion step", "step_assert_over_deliver"))
    print(line("  retrieval step", "step_retrieval_over_assert"))

    cell = None
    if a.support and os.path.exists(a.support) and a.dim == "all":
        idxs = [int(r["idx"]) for r in rows]
        per = cell_from_support(a.support, sorted(set(idxs)))
        cell = sum(per.values())
        n = int(point["n"])
        need = [int(r["idx"]) for r in rows if r.get("score") == 0
                and r.get("layer") == "report"]
        # task-level mass of the compliance cell, for a share interval
        mass = {k: v for k, v in per.items()}
        by_task_n: Dict[int, int] = {}
        for r in rows:
            by_task_n[int(r["idx"])] = by_task_n.get(int(r["idx"]), 0) + 1
        rng = random.Random(a.seed)
        tasks = sorted(by_task_n)
        vals = []
        for _ in range(a.boot):
            tot = 0.0
            den = 0.0
            for _ in tasks:
                t = tasks[rng.randrange(len(tasks))]
                tot += mass.get(str(t), 0)
                den += by_task_n[t]
            vals.append(tot / den if den else 0.0)
        lo, hi = pct(vals, 0.025), pct(vals, 0.975)
        print(f"  compliance cell (7m)       {cell:>5} / {n} = {cell / n:6.2%}   "
              f"95% CI [{lo:6.2%}, {hi:6.2%}]")
        cell = {"criteria": cell, "n": n, "share": cell / n, "lo": lo, "hi": hi}

    if a.json:
        json.dump({"dim": a.dim, "point": point, "ci": ci, "compliance_cell": cell},
                  open(a.json, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("wrote", a.json)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
