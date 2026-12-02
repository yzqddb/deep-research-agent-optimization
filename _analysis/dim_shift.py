#!/usr/bin/env python3
"""Where inside a dimension did an arm gain and lose?

A flat `total` can hide two large opposite moves (that is exactly the R1-pre
result: info_recall +5.0 pp against analysis -9.9 pp). This tool opens up one
dimension and answers the follow-up question: is the move *diffuse* (a systematic
change in how the arm writes) or *concentrated* (one or two tasks, i.e. noise)?

Judge credits: zero. It only re-reads two `result_*.jsonl` files.

    dim_shift.py A.jsonl B.jsonl [--dim analysis] [--top 5]

Reads the same two structures the rest of the toolkit uses:
    {idx, model, result: {scores: {dim: {criterion: {score: -1|0|1}}}}}
An `idx` whose result carries `{"error": ...}` (a judge batch that exhausted its
retries) is reported as UNJUDGED and excluded -- otherwise it reads as a task
that suddenly scores zero.
"""
from __future__ import annotations

import argparse
import collections
import json
import os
import sys

DIMS = ("info_recall", "analysis", "presentation")


def load(path: str) -> dict:
    out = {}
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            out[int(obj["idx"])] = obj.get("result") or {}
    return out


def scores_of(result: dict, dim: str) -> dict:
    dims = result.get("scores") or {}
    block = dims.get(dim) or {}
    out = {}
    for key, item in block.items():
        if isinstance(item, dict) and isinstance(item.get("score"), (int, float)):
            out[key] = item["score"]
    return out


def is_unjudged(result: dict) -> bool:
    return not (result.get("scores") or {}) and bool(result.get("error"))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("ref")
    ap.add_argument("arm")
    ap.add_argument("--dim", default="analysis", choices=DIMS)
    ap.add_argument("--top", type=int, default=6)
    args = ap.parse_args()

    ref, arm = load(args.ref), load(args.arm)
    shared = sorted(set(ref) & set(arm))
    unjudged = [i for i in shared if is_unjudged(arm[i]) or is_unjudged(ref[i])]
    scored = [i for i in shared if i not in unjudged]

    print(f"dim={args.dim}  ref={os.path.basename(args.ref)}  arm={os.path.basename(args.arm)}")
    print(f"shared idx: {len(shared)}   scored: {len(scored)}   unjudged (excluded): {unjudged}")

    rows = []
    gained = lost = kept0 = kept1 = 0
    for idx in scored:
        r = scores_of(ref[idx], args.dim)
        a = scores_of(arm[idx], args.dim)
        pair = [k for k in r if k in a]
        g = sum(1 for k in pair if r[k] != 1 and a[k] == 1)
        l = sum(1 for k in pair if r[k] == 1 and a[k] != 1)
        k1 = sum(1 for k in pair if r[k] == 1 and a[k] == 1)
        k0 = sum(1 for k in pair if r[k] != 1 and a[k] != 1)
        gained += g
        lost += l
        kept1 += k1
        kept0 += k0
        rows.append((idx, len(pair), g, l, g - l))

    total = gained + lost + kept1 + kept0
    ref_ones = gained * 0 + lost + kept1  # baseline already had these
    arm_ones = gained + kept1
    print(
        f"paired criteria: {total}   baseline ones={ref_ones}   arm ones={arm_ones}   "
        f"delta={arm_ones - ref_ones:+d}  ({(arm_ones - ref_ones) / total:+.4f} of all)"
    )
    print(f"gained 0/-1 -> 1: {gained}    lost 1 -> 0/-1: {lost}    "
          f"held 1: {kept1}    held 0: {kept0}")

    if lost + gained:
        print(f"\nper-task net (arm - baseline), sorted by |net|:")
        rows_sorted = sorted(rows, key=lambda t: -abs(t[4]))
        print(f"  {'idx':>4} {'n':>4} {'gain':>5} {'loss':>5} {'net':>5}")
        for idx, n, g, l, net in rows_sorted[: args.top]:
            print(f"  {idx:>4} {n:>4} {g:>5} {l:>5} {net:>+5}")
        # concentration: what share of the gross moves do the top-k tasks carry?
        gross = [(abs(t[4]), t[0]) for t in rows]
        gross.sort(reverse=True)
        tot_gross = sum(x for x, _ in gross) or 1
        for k in (1, 3, 5):
            if k <= len(gross):
                share = sum(x for x, _ in gross[:k]) / tot_gross
                who = ",".join(str(i) for _, i in gross[:k])
                print(f"  top-{k} tasks carry {share:.0%} of gross movement ({who})")

    # the counts must reconcile with the paired transition matrix
    print("\nreconciliation: delta = gained - lost = "
          f"{gained} - {lost} = {gained - lost:+d}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
