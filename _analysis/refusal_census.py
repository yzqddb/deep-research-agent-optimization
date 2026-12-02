#!/usr/bin/env python3
"""refusal_census.py -- count "I could not verify this" markers in reports, and price them.

The R1-pre arm lost `analysis` at -9.86 pp, and 49% of that movement was one task whose
descriptive-statistics table came out as `未核验` in every cell. The measurable mechanism is a
*refusal* count: how often a report says "insufficient / unknown / to be verified" instead of a
value. This script makes that count reproducible (it started life as a one-off inline command,
which is not good enough for a claim that goes into the playbook), and correlates it with the
criteria an arm lost relative to another arm.

Usage
-----
  refusal_census.py --arm baseline=<report_dir> --arm r1pre=<report_dir> \
                    [--judge baseline=<result.jsonl> --judge r1pre=<result.jsonl>] \
                    [--json results/refusal_census.json] [--limit N]

`<report_dir>` is the model's own directory inside the bench, e.g.
  <bench>/report_ms_deepresearch_v2_baseline/ms_deepresearch_v2_baseline
(the one holding idx-1.md, idx-2.md, ...). `--judge` files are the `result_<arm>.jsonl`
produced by run_evaluation.py; with exactly two arms the script pairs them per idx.

Zero judge/tavily credits: it only reads files already on disk.
"""
from __future__ import annotations

import argparse
import json
import os
import re
from typing import Dict, List, Optional, Tuple

# Markers of a writer declining to state a value. Kept in one place so every arm is scored the
# same way; both languages, because the bench mixes zh and en tasks.
REFUSAL_RE = re.compile(
    r"未核验|未找到|未获取|无法核验|无法获取|待核实|未能获取|不填"
    r"|to be verified|unverif|not found|insufficient"
    r"|could not (?:be )?(?:verify|find|obtain)"
    r"|unable to (?:verify|find|obtain)",
    re.IGNORECASE,
)

DIMS = ("info_recall", "analysis", "presentation")


def read_reports(d: str, limit: Optional[int]) -> Dict[int, Tuple[int, int]]:
    """idx -> (refusal_markers, report_chars) for every idx-*.md in d."""
    out: Dict[int, Tuple[int, int]] = {}
    if not os.path.isdir(d):
        raise SystemExit(f"[abort] not a directory: {d}")
    for name in os.listdir(d):
        m = re.fullmatch(r"idx-(\d+)\.md", name)
        if not m:
            continue
        idx = int(m.group(1))
        if limit is not None and idx > limit:
            continue
        text = open(os.path.join(d, name), encoding="utf-8", errors="replace").read()
        out[idx] = (len(REFUSAL_RE.findall(text)), len(text))
    return out


def read_judge(p: str) -> Dict[int, Dict[str, Dict[str, int]]]:
    """idx -> {dim: {criterion: score}} plus dim-level {'__ones__','__n__'} counters."""
    out: Dict[int, Dict[str, Dict[str, int]]] = {}
    for line in open(p, encoding="utf-8"):
        if not line.strip():
            continue
        row = json.loads(line)
        idx = row.get("idx")
        res = row.get("result") or {}
        if not isinstance(idx, int) or res.get("error"):
            continue        # UNJUDGED entries are excluded, never read as zeros
        scores = res.get("scores") or {}
        per: Dict[str, Dict[str, int]] = {}
        for dim in DIMS:
            block = scores.get(dim) or {}
            ones = sum(1 for c in block.values() if (c or {}).get("score") == 1)
            per[dim] = block           # type: ignore[assignment]
            per.setdefault("__meta__", {})[f"{dim}_ones"] = ones      # type: ignore[index]
            per["__meta__"][f"{dim}_n"] = len(block)                  # type: ignore[index]
        out[idx] = per
    return out


def ones(per: Dict[str, Dict[str, int]], dim: str) -> Tuple[int, int]:
    meta = per.get("__meta__") or {}
    return int(meta.get(f"{dim}_ones", 0)), int(meta.get(f"{dim}_n", 0))


def pearson(xs: List[float], ys: List[float]) -> Optional[float]:
    n = len(xs)
    if n < 3:
        return None
    mx, my = sum(xs) / n, sum(ys) / n
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    sxx = sum((x - mx) ** 2 for x in xs)
    syy = sum((y - my) ** 2 for y in ys)
    if sxx <= 0 or syy <= 0:
        return None
    return sxy / (sxx * syy) ** 0.5


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", action="append", required=True, metavar="LABEL=DIR")
    ap.add_argument("--judge", action="append", default=[], metavar="LABEL=FILE")
    ap.add_argument("--json", default=None)
    ap.add_argument("--limit", type=int, default=None)
    args = ap.parse_args()

    arms = dict(a.split("=", 1) for a in args.arm)
    judges = dict(j.split("=", 1) for j in args.judge)

    reports = {lab: read_reports(d, args.limit) for lab, d in arms.items()}
    judged = {lab: read_judge(p) for lab, p in judges.items()}

    print(f"{'arm':<10} {'tasks':>5} {'refusals':>9} {'per task':>9} {'chars':>9}")
    for lab, r in reports.items():
        tot = sum(v[0] for v in r.values())
        ch = sum(v[1] for v in r.values())
        per = tot / len(r) if r else 0.0
        print(f"{lab:<10} {len(r):>5} {tot:>9} {per:>9.2f} {ch:>9}")

    if len(reports) == 2:
        (la, ra), (lb, rb) = list(reports.items())
        shared = sorted(set(ra) & set(rb))
        print(f"\nshared idx: {len(shared)}")
        print(f"{'idx':>4} {la+' ref':>10} {lb+' ref':>10} {'delta':>6} {'lost':>5} {'gain':>5}")
        deltas, losts = [], []
        for idx in shared:
            a, b = ra[idx][0], rb[idx][0]
            lost = gain = 0
            if la in judged and lb in judged and idx in judged[la] and idx in judged[lb]:
                for dim in DIMS:
                    ja, jb = judged[la][idx].get(dim) or {}, judged[lb][idx].get(dim) or {}
                    for crit, cell in ja.items():
                        sa = (cell or {}).get("score")
                        sb = (jb.get(crit) or {}).get("score")
                        if sa == 1 and sb != 1:
                            lost += 1
                        elif sa != 1 and sb == 1:
                            gain += 1
            deltas.append(float(b - a))
            losts.append(float(lost))
            print(f"{idx:>4} {a:>10} {b:>10} {b - a:>+6} {lost:>5} {gain:>5}")
        r = pearson(deltas, losts)
        print(f"\nr(delta_refusals, lost criteria) = {r if r is None else round(r, 4)}  (n={len(shared)})")
        more = sum(1 for idx in shared if rb[idx][0] > ra[idx][0])
        print(f"tasks where {lb} refuses more than {la}: {more}/{len(shared)}")
        if args.json:
            os.makedirs(os.path.dirname(args.json), exist_ok=True)
            json.dump({"reports": reports, "shared": shared, "delta": deltas, "lost": losts, "r": r},
                      open(args.json, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            print(f"wrote {args.json}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
