"""Candidate 2, free stage: re-measure the note-side protocol WITHOUT the judge.

WHY
---
F1 (§83) tested the note-side lever - batch the writer's assertion worklist and
demand a written account per item - and came back null on the r8 instrument,
which §84 then showed was wrong (it counted the ``[note_xxxxxx.md]`` filename's
digits as required numbers).  Re-running that corrected lexical instrument on
the same 12 replay cells (`f1_why.json`) gives control 84.9% vs treatment 78.8%,
i.e. 6.1 pp WORSE - but that is still a token-level proxy, and the honest test of
the lever is the ledger's question: of the values the agent HAD in its notes,
how many never reached the report?

The ledger answers that only for judge-scored criteria, and F1's replay cells
were never judged (no ``result_*f1*.jsonl`` exists), so the judge-based ledger
cannot be used.  This script therefore measures the same quantity without the
judge: for every rubric criterion that is *held* (its distinctive tokens appear
in the agent's notes) it asks whether those tokens appear in the report, per arm.
The report is the only thing that differs between the arms - both replay the SAME
r7 workdirs - so the paired delta isolates the writer's protocol.

This is a PROXY for `ledger.notes_only + bodies_only`: it has no score column, so
it also counts criteria the judge would have earned by paraphrase.  Its level is
therefore not comparable with the ledger's 3.6%; its PAIRED DELTA is the signal,
and it is exactly the free pre-check the note-side lever never got.

Usage:
  "$B/ms-agent/venv/bin/python" _analysis/note_delivery_recheck.py
  ... --dump results/note_delivery_recheck_rows.tsv
Writes: _analysis/results/note_delivery_recheck.json
"""

from __future__ import annotations

import argparse
import json
import os
import statistics
import sys
from typing import Dict, List

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import reach_common as RC          # noqa: E402
import rubric_loss_ledger as R     # noqa: E402

B = RC.B
BT = RC.BT
REPLAY = os.path.join(B, "_pilot", "f1_replay")
TASKS_JSONL = os.path.join(BT, "tasks_and_rubrics.jsonl")
OUT = os.path.join(HERE, "results", "note_delivery_recheck.json")
# The two F1 replay cells, which share workdirs (r7) and differ only in the
# writer's protocol: r10 = unpatched (one 159-item worklist call), r11 = batched.
PAIR = ("r10", "r11")
CELLS = ("task7", "task13", "task19", "task47", "task89", "task92")


def measure(work: str, crits: List[str], max_df: int = 5) -> Dict[str, object]:
    """Held-in-notes / delivered-to-report counts for one cell."""
    rep = R.report_of(work)
    notes = R.notes_of(work)
    kept = R.distinctive(crits, max_df)
    out = {"held": 0, "undelivered": 0, "held_strict": 0, "undelivered_strict": 0,
           "no_tokens": 0}
    for crit in crits:
        toks = kept.get(crit) or set()
        if not toks:
            out["no_tokens"] += 1
            continue
        held = R.present(toks, notes)
        held_s = RC.strict_present(toks, notes)
        if held:
            out["held"] += 1
            if not R.present(toks, rep):
                out["undelivered"] += 1
        if held_s:
            out["held_strict"] += 1
            if not RC.strict_present(toks, rep):
                out["undelivered_strict"] += 1
    out["share"] = out["undelivered"] / out["held"] if out["held"] else 0.0
    out["share_strict"] = (out["undelivered_strict"] / out["held_strict"]
                           if out["held_strict"] else 0.0)
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--max-df", type=int, default=5)
    ap.add_argument("--dump", default="")
    args = ap.parse_args()

    tasks = {str(t.get("id")): t for t in R.load_tasks(TASKS_JSONL)}
    rows: List[dict] = []
    for task in CELLS:
        t = tasks.get(task)
        if t is None:
            print(f"!! task {task} not in tasks_and_rubrics.jsonl")
            continue
        rub = R.rubric_of(t)
        crits = [c for dim in rub for c in rub[dim]]
        cells = {}
        for arm in PAIR:
            work = os.path.join(REPLAY, arm, task)
            if not os.path.isdir(work):
                print(f"!! missing {work}")
                continue
            m = measure(work, crits, args.max_df)
            m["arm"], m["task"] = arm, task
            m["criteria"] = len(crits)
            cells[arm] = m
        if len(cells) != 2:
            continue
        a, b = cells[PAIR[0]], cells[PAIR[1]]
        row = {"task": task, "criteria": len(crits)}
        for arm, m in cells.items():
            for k in ("held", "undelivered", "share", "held_strict",
                      "undelivered_strict", "share_strict"):
                row[f"{arm}_{k}"] = m[k]
        row["d_share_pp"] = 100.0 * (b["share"] - a["share"])
        row["d_share_strict_pp"] = 100.0 * (b["share_strict"] - a["share_strict"])
        rows.append(row)

    def pooled(key_h, key_u):
        h = sum(r[f"{arm}_{key_h}"] for r in rows for arm in PAIR) / len(PAIR)
        u = sum(r[f"{arm}_{key_u}"] for r in rows for arm in PAIR) / len(PAIR)
        return h, u, (u / h if h else 0.0)

    summary = {}
    for name, kh, ku in (("lenient", "held", "undelivered"),
                         ("strict", "held_strict", "undelivered_strict")):
        per_arm = {}
        for arm in PAIR:
            h = sum(r[f"{arm}_{kh}"] for r in rows)
            u = sum(r[f"{arm}_{ku}"] for r in rows)
            per_arm[arm] = {"held": h, "undelivered": u,
                            "share": u / h if h else 0.0}
        deltas = [r[f"d_share_pp"] if name == "lenient" else r["d_share_strict_pp"]
                  for r in rows]
        summary[name] = {
            "by_arm": per_arm,
            "delta_pp_mean": statistics.mean(deltas) if deltas else 0.0,
            "delta_pp_sd": statistics.stdev(deltas) if len(deltas) > 1 else 0.0,
            "n": len(deltas),
            "tasks_worse": sum(1 for d in deltas if d > 0),
            "tasks_better": sum(1 for d in deltas if d < 0),
            # deltas are already in pp, so MDD80 is in pp (no extra x100)
            "mdd80_pp": RC.mdd80(statistics.stdev(deltas), len(deltas))
            if len(deltas) > 1 else 0.0,
        }

    payload = {
        "probe": "note-side protocol (F1 r11 batched ledger) re-measured judge-free",
        "pair": {"control": PAIR[0], "treatment": PAIR[1], "cells": list(CELLS)},
        "method": ("per rubric criterion: held = its distinctive tokens appear in "
                   "the cell's notes; undelivered = held but absent from the "
                   "cell's report. Both arms replayed the SAME r7 workdirs, so "
                   "the paired delta isolates the writer protocol. Proxy: no "
                   "judge score, so it also counts paraphrase-earned criteria."),
        "max_df": args.max_df,
        "summary": summary,
        "rows": rows,
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=1)

    print(f"{'task':9s} {'crit':>4s}  {'r10 held':>8s} {'r10 undel':>9s} "
          f"{'r10 %':>6s} {'r11 held':>8s} {'r11 undel':>9s} {'r11 %':>6s} "
          f"{'d pp':>7s}")
    for r in rows:
        print("%-9s %4d  %8d %9d %6.2f %8d %9d %6.2f %+7.2f" % (
            r["task"], r["criteria"], r["r10_held"], r["r10_undelivered"],
            100.0 * r["r10_share"], r["r11_held"], r["r11_undelivered"],
            100.0 * r["r11_share"], r["d_share_pp"]))
    for name in ("lenient", "strict"):
        s = summary[name]
        print("\n%s: control %.2f%% (%d/%d)  treatment %.2f%% (%d/%d)"
              % (name,
                 100.0 * s["by_arm"][PAIR[0]]["share"],
                 s["by_arm"][PAIR[0]]["undelivered"], s["by_arm"][PAIR[0]]["held"],
                 100.0 * s["by_arm"][PAIR[1]]["share"],
                 s["by_arm"][PAIR[1]]["undelivered"], s["by_arm"][PAIR[1]]["held"]))
        print("  paired delta %+.2f pp (sd %.2f, n %d)  worse %d / better %d  "
              "MDD80 %.2f pp"
              % (s["delta_pp_mean"], s["delta_pp_sd"], s["n"],
                 s["tasks_worse"], s["tasks_better"], s["mdd80_pp"]))
    print("\nwrote", OUT)
    if args.dump:
        with open(args.dump, "w", encoding="utf-8") as fh:
            cols = list(rows[0].keys())
            fh.write("\t".join(cols) + "\n")
            for r in rows:
                fh.write("\t".join(str(r[c]) for c in cols) + "\n")
        print("wrote", args.dump)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
