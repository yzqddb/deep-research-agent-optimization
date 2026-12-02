#!/usr/bin/env python
"""Does the *measured* truncation dose predict name-level loss and the judged score?

Zero judge credits. Joins three baseline-arm artifacts that are already on disk:

  * `results/bundle_delivery_baseline.csv`  -- per chapter-bundle payload: delivered chars,
    whether the framework's truncation notice was present, and the quoted original total.
  * `name_loss_trace.json`                  -- per task: how many rubric quote-spans reached
    `final_report.md` (report), only the notes, only the evidence bodies, or nowhere (absent).
  * bench `result_ms_deepresearch_v2_baseline.jsonl` -- per task official judge scores.

The point is to test the causal story behind the bundle-delivery fix: if never-delivered
evidence is a real share of the loss, then tasks whose bundles were cut harder should show a
lower report rate and a lower judged total. Both a correlation and a quartile table are
printed; the quartile view is the honest one, because task size drives both the number of
payloads and the number of rubric spans.
"""

from __future__ import annotations

import csv
import json
import math
import os
import statistics as st
from typing import Dict, List, Optional

WS = "<HOST_WORKSPACE>"
ANALYSIS = f"{WS}/_analysis"
CSV_IN = f"{ANALYSIS}/results/bundle_delivery_baseline.csv"
NAME_LOSS = f"{ANALYSIS}/name_loss_trace.json"
JUDGE = f"{WS}/DeepResearch Bench II/DeepResearch-Bench-II/result_ms_deepresearch_v2_baseline.jsonl"


def pearson(xs: List[float], ys: List[float]) -> Optional[float]:
    pairs = [(x, y) for x, y in zip(xs, ys) if x is not None and y is not None
             and not (isinstance(x, float) and math.isnan(x))
             and not (isinstance(y, float) and math.isnan(y))]
    n = len(pairs)
    if n < 3:
        return None
    mx = sum(p[0] for p in pairs) / n
    my = sum(p[1] for p in pairs) / n
    sxy = sum((p[0] - mx) * (p[1] - my) for p in pairs)
    sxx = sum((p[0] - mx) ** 2 for p in pairs)
    syy = sum((p[1] - my) ** 2 for p in pairs)
    if sxx <= 0 or syy <= 0:
        return None
    return sxy / math.sqrt(sxx * syy)


def load_delivery() -> Dict[str, Dict[str, float]]:
    per: Dict[str, Dict[str, float]] = {}
    with open(CSV_IN, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            task = row["task"]
            d = per.setdefault(task, {"payloads": 0.0, "truncated": 0.0,
                                      "delivered": 0.0, "intended": 0.0, "max_notice": 0.0})
            chars = float(row["chars"])
            truncated = row["truncated"].strip().lower() == "true"
            notice = float(row["notice_total"] or 0)
            d["payloads"] += 1
            d["truncated"] += 1.0 if truncated else 0.0
            d["delivered"] += chars
            d["intended"] += notice if truncated else chars
            d["max_notice"] = max(d["max_notice"], notice)
    return per


def load_name_loss() -> Dict[str, Dict[str, float]]:
    data = json.load(open(NAME_LOSS, encoding="utf-8"))
    out = {}
    for t in data["per_task"]:
        lay = t["layers"]
        spans = float(t["spans"]) or 1.0
        out[t["task_id"]] = {
            "idx": t["idx"],
            "spans": float(t["spans"]),
            "report_rate": lay["report"] / spans,
            "notes_rate": lay["notes_only"] / spans,
            "bodies_rate": lay["bodies_only"] / spans,
            "absent_rate": lay["absent"] / spans,
        }
    return out


def load_judge() -> Dict[int, float]:
    out = {}
    with open(JUDGE, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            scores = rec["result"]["scores"]
            ones = total = 0
            for _dim, crits in scores.items():
                for _c, body in crits.items():
                    total += 1
                    if body.get("score") == 1:
                        ones += 1
            out[rec["idx"]] = ones / total if total else float("nan")
    return out


def main() -> int:
    delivery = load_delivery()
    nl = load_name_loss()
    judge = load_judge()

    rows: List[Dict[str, float]] = []
    for task, info in nl.items():
        d = delivery.get(task)
        payloads = d["payloads"] if d else 0.0
        truncated = d["truncated"] if d else 0.0
        delivered = d["delivered"] if d else 0.0
        intended = d["intended"] if d else 0.0
        rows.append({
            "task": task,
            "idx": info["idx"],
            "spans": info["spans"],
            "payloads": payloads,
            "truncated": truncated,
            "share": (delivered / intended) if intended > 0 else float("nan"),
            "report_rate": info["report_rate"],
            "absent_rate": info["absent_rate"],
            "judge": judge.get(info["idx"], float("nan")),
        })

    have = [r for r in rows if r["payloads"] > 0]
    none = [r for r in rows if r["payloads"] == 0]

    print(f"baseline tasks with name-loss data      : {len(rows)}")
    print(f"  ... with >=1 bundle payload visible   : {len(have)}")
    print(f"  ... with no bundle payload visible    : {len(none)}")
    print(f"  ... truncated payloads (all tasks)    : {int(sum(r['truncated'] for r in rows))}"
          f" / {int(sum(r['payloads'] for r in rows))} visible payloads")
    print()

    def corr(label: str, key: str, target: str, subset=have) -> None:
        xs = [r[key] for r in subset if not math.isnan(r[key])]
        ys = [r[target] for r in subset if not math.isnan(r[key]) and not math.isnan(r[target])]
        r = pearson(xs, ys)
        print(f"  r({label:>18} , {target:<12}) = {r:+.4f}  (n={len(ys)})" if r is not None
              else f"  r({label}, {target}) unavailable")

    print("correlations over the", len(have), "tasks that have a visible payload:")
    corr("truncated_count", "truncated", "report_rate")
    corr("delivered_share", "share", "report_rate")
    corr("truncated_count", "truncated", "absent_rate")
    corr("delivered_share", "share", "absent_rate")
    corr("truncated_count", "truncated", "judge")
    corr("delivered_share", "share", "judge")
    print()

    # control for task size: report the same correlations on residuals after regressing out
    # log(spans), which is the obvious confound (more spans -> more payloads -> more cuts).
    def residual(vals: List[float], spans: List[float]) -> List[float]:
        n = len(vals)
        xs = [math.log(max(s, 1.0)) for s in spans]
        mx = sum(xs) / n
        my = sum(vals) / n
        sxx = sum((x - mx) ** 2 for x in xs)
        if sxx <= 0:
            return [v - my for v in vals]
        b = sum((x - mx) * (v - my) for x, v in zip(xs, vals)) / sxx
        return [v - my - b * (x - mx) for x, v in zip(xs, vals)]

    clean = [r for r in have if not math.isnan(r["share"]) and not math.isnan(r["judge"])]
    if len(clean) >= 4:
        spans = [r["spans"] for r in clean]
        t_res = residual([r["truncated"] for r in clean], spans)
        s_res = residual([r["share"] for r in clean], spans)
        rr_res = residual([r["report_rate"] for r in clean], spans)
        j_res = residual([r["judge"] for r in clean], spans)
        print(f"partial correlations controlling for log(spans), n={len(clean)}:")
        print(f"  r(truncated , report_rate | spans) = {pearson(t_res, rr_res):+.4f}")
        print(f"  r(delivered_share , report_rate | spans) = {pearson(s_res, rr_res):+.4f}")
        print(f"  r(truncated , judge | spans) = {pearson(t_res, j_res):+.4f}")
        print(f"  r(delivered_share , judge | spans) = {pearson(s_res, j_res):+.4f}")
    print()

    ordered = sorted(have, key=lambda r: r["truncated"])
    q = max(1, len(ordered) // 4)
    print("quartiles by number of truncated payloads (visible-payload tasks only):")
    print(f"  {'quartile':<10}{'n':>4}{'trunc(mean)':>13}{'share':>9}"
          f"{'report_rate':>13}{'absent_rate':>13}{'judge':>9}")
    for i in range(4):
        lo = i * q
        hi = len(ordered) if i == 3 else (i + 1) * q
        chunk = ordered[lo:hi]
        if not chunk:
            continue
        shares = [r["share"] for r in chunk if not math.isnan(r["share"])]
        judges = [r["judge"] for r in chunk if not math.isnan(r["judge"])]
        print(f"  Q{i + 1:<9}{len(chunk):>4}"
              f"{st.mean(r['truncated'] for r in chunk):>13.1f}"
              f"{(st.mean(shares) if shares else float('nan')):>9.3f}"
              f"{st.mean(r['report_rate'] for r in chunk):>13.3f}"
              f"{st.mean(r['absent_rate'] for r in chunk):>13.3f}"
              f"{(st.mean(judges) if judges else float('nan')):>9.3f}")
    print()

    # The cleanest contrast the data can offer: tasks where nothing was cut at all versus
    # tasks where every visible payload was cut.
    zero = [r for r in have if r["truncated"] == 0]
    allcut = [r for r in have if r["truncated"] == r["payloads"] and r["payloads"] > 0]
    def line(name: str, group: List[Dict[str, float]]) -> None:
        if not group:
            return
        shares = [r["share"] for r in group if not math.isnan(r["share"])]
        judges = [r["judge"] for r in group if not math.isnan(r["judge"])]
        print(f"  {name:<26} n={len(group):>3}  spans={st.mean(r['spans'] for r in group):>6.1f}"
              f"  report={st.mean(r['report_rate'] for r in group):>6.3f}"
              f"  absent={st.mean(r['absent_rate'] for r in group):>6.3f}"
              f"  judge={(st.mean(judges) if judges else float('nan')):>6.3f}")
    print("clean contrast:")
    line("no visible payload cut", zero)
    line("every visible payload cut", allcut)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
