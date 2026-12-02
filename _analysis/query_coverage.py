#!/usr/bin/env python3
"""Are missing rubric names missing because too FEW queries were issued?

The honest record of what an arm actually asked the search API lives in
``<work>/.ms_agent/web_search/<stamp>/manifest.json`` -- one file per search,
carrying ``query`` (verbatim), ``engine``, ``created_at_utc`` and the returned
``rows[]`` (url/title/body_file).  This instrument joins that corpus against a
``name_loss_trace.py`` trace and answers three questions that decide how to
build a query-side intervention:

1. **Volume.** How many queries does a task issue, and is the number of missing
   names (or their share) related to it?  If ``r(n_queries, absent)`` ~ 0, then
   "search more" is not the lever and the arm has to change *targeting*.
2. **Naming.** What share of the missing names literally appears inside some
   issued query string?  A name the agent never types into a query cannot be
   returned by the search API -- this is the query-stage analogue of the
   corpus split in ``absent_by_plan.py`` (which reads plans/checklists, not the
   queries actually sent).
3. **Shape.** Distribution of query counts across tasks, so a "minimum N
   distinct queries per sub-problem" rule can be sized against reality.

Zero judge credits, zero Tavily credits: pure disk reads.

Usage
-----
    query_coverage.py --runs <run root> --trace <name_loss_trace.json> \
        --label baseline --json results/query_coverage_baseline.json
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import name_loss_trace as nlt  # noqa: E402

_WS = re.compile(r"\s+")


def manifest_paths(work: str) -> list:
    """Every web_search manifest under this task (the issued-query record)."""
    root = os.path.join(work, ".ms_agent", "web_search")
    if not os.path.isdir(root):
        return []
    return sorted(glob.glob(os.path.join(root, "*", "manifest.json")))


def read_query(path: str) -> str:
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            data = json.load(fh)
    except (OSError, ValueError):
        return ""
    if not isinstance(data, dict):
        return ""
    return _WS.sub(" ", nlt.norm(str(data.get("query") or ""))).strip()


def read_rows(path: str) -> int:
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            data = json.load(fh)
    except (OSError, ValueError):
        return 0
    rows = data.get("rows") if isinstance(data, dict) else None
    return len(rows) if isinstance(rows, list) else 0


def pearson(xs: list, ys: list) -> float:
    n = len(xs)
    if n < 3:
        return float("nan")
    mx, my = sum(xs) / n, sum(ys) / n
    num = sum((a - mx) * (b - my) for a, b in zip(xs, ys))
    dx = sum((a - mx) ** 2 for a in xs) ** 0.5
    dy = sum((b - my) ** 2 for b in ys) ** 0.5
    if dx == 0 or dy == 0:
        return float("nan")
    return num / (dx * dy)


def rank(vals: list) -> list:
    order = sorted(range(len(vals)), key=lambda i: vals[i])
    out = [0.0] * len(vals)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and vals[order[j + 1]] == vals[order[i]]:
            j += 1
        avg = (i + j) / 2 + 1
        for k in range(i, j + 1):
            out[order[k]] = avg
        i = j + 1
    return out


def spearman(xs: list, ys: list) -> float:
    return pearson(rank(xs), rank(ys))


def analyse(runs: str, trace: dict) -> dict:
    per_task = []
    q_tot = q_uniq_tot = rows_tot = 0
    absent_tot = absent_named = absent_in_query = 0
    for entry in trace.get("per_task") or []:
        tid = entry.get("task_id")
        work = os.path.join(runs, tid) if tid else ""
        if not work or not os.path.isdir(work):
            continue
        qs = [q for q in (read_query(p) for p in manifest_paths(work)) if q]
        rows = sum(read_rows(p) for p in manifest_paths(work))
        blob = " ".join(qs)
        absent = [m for m in (entry.get("missing") or []) if m.get("layer") == "absent"]
        in_q = 0
        for miss in absent:
            key = nlt.span_key(miss.get("span"))
            if key and key in blob:
                in_q += 1
        span_map = entry.get("spans") or len(entry.get("missing") or [])
        per_task.append({
            "task_id": tid,
            "queries": len(qs),
            "unique_queries": len(set(qs)),
            "rows": rows,
            "spans": span_map,
            "absent": len(absent),
            "absent_in_query": in_q,
        })
        q_tot += len(qs)
        q_uniq_tot += len(set(qs))
        rows_tot += rows
        absent_tot += len(absent)
        absent_named += in_q
        if in_q:
            absent_in_query += in_q
    return {
        "runs": runs,
        "tasks": len(per_task),
        "totals": {
            "queries": q_tot,
            "unique_queries": q_uniq_tot,
            "rows": rows_tot,
            "absent": absent_tot,
            "absent_named_in_a_query": absent_in_query,
        },
        "per_task": per_task,
    }


def show(label: str, a: dict) -> None:
    t = a["totals"]
    ts = a["tasks"] or 1
    print(f"--- {label}  ({a['runs']})")
    print(f"    tasks={a['tasks']}  queries={t['queries']} (unique {t['unique_queries']},"
          f" {t['queries']/ts:.1f}/task)  fetched_rows={t['rows']}")
    print(f"    absent spans={t['absent']}  of which appear verbatim in some issued query="
          f"{t['absent_named_in_a_query']} ({t['absent_named_in_a_query']/max(t['absent'],1):.1%})")
    qs = [p["queries"] for p in a["per_task"]]
    ab = [p["absent"] for p in a["per_task"]]
    sp = [p["spans"] for p in a["per_task"]]
    sh = [p["absent"] / p["spans"] for p in a["per_task"] if p["spans"]]
    subset = [p for p in a["per_task"] if p["spans"]]
    if len(qs) >= 3:
        print(f"    queries/task: min={min(qs)} median={statistics.median(qs)} max={max(qs)}")
        print(f"    r(queries, absent)        = {pearson(qs, ab):+.4f}   "
              f"spearman = {spearman(qs, ab):+.4f}   (n={len(qs)})")
        print(f"    r(queries, spans)         = {pearson(qs, sp):+.4f}")
        print(f"    r(queries, absent_share)  = {pearson([p['queries'] for p in subset], sh):+.4f}"
              f"   spearman = {spearman([p['queries'] for p in subset], sh):+.4f}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", required=True)
    ap.add_argument("--trace", required=True)
    ap.add_argument("--label", default="arm")
    ap.add_argument("--json")
    args = ap.parse_args()

    with open(args.trace, "r", encoding="utf-8") as fh:
        trace = json.load(fh)
    a = analyse(args.runs, trace)
    show(args.label, a)
    if args.json:
        os.makedirs(os.path.dirname(os.path.abspath(args.json)), exist_ok=True)
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump(a, fh, ensure_ascii=False, indent=1)
        print(f"wrote {args.json}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
