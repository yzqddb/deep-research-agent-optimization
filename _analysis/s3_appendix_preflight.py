#!/usr/bin/env python3
"""S3 pre-flight (0 Tavily, 0 credits): does the delivery appendix carry the
values the ledger says were lost, and how big must it be?

Why this exists
---------------
The S3 design (results/s3_design.json) pre-registers a treatment whose mechanism
is "carry the numeric markdown-table rows of the arm's own fetched bodies into
the writer's constraint stream, with their source URL".  Before spending a
single model call, this script answers two free questions:

  1. TARGETING — for the p0v2_20 arm, take the criteria the ledger classified
     `bodies_only` (the D1 loss) and ask what share of them would be covered by
     an appendix of the top-K ranked rows.  A treatment that cannot even carry
     the lost values has no mechanism, whatever the run says.
  2. SIZE — the distribution of candidate items per task, so the cap is chosen
     from data instead of taste (the writer's max_chat_round is 48 and the batch
     protocol spends a call per 6 items, so the cap is a real budget).

Ranking rule (deterministic, no model): a row is a candidate if it is a markdown
table row carrying at least one numeric token; candidates whose numeric tokens
are NOT already present in the writer's own notes rank first (those are exactly
the values that died between bodies and notes), then declaration order.

Output: results/s3_preflight.json plus a printed table.
"""

from __future__ import annotations

import json
import os
import re
import sys
from typing import Dict, List, Tuple

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rubric_loss_ledger as R  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(HERE, "results")
RUNS = ("<HOST_WORKSPACE>/ms-agent/ms-agent/"
        "eval/dr_bench/results/runs_p0_v2_20/ms_deepresearch_v2_p0_v2")
TASKS = ("<HOST_WORKSPACE>/"
         "DeepResearch Bench II/DeepResearch-Bench-II/tasks_and_rubrics.jsonl")
OUT = os.path.join(RESULTS, "s3_preflight.json")
CAPS = (12, 24, 36, 48, 60, 96, 0)   # 0 = uncapped

PIPE_ROW = re.compile(r"^\s*\|.*\|\s*$")
URL_LINE = re.compile(r"^\*\*URL:\*\*\s*(\S+)", re.M)


def body_files(work: str) -> List[str]:
    root = os.path.join(work, ".ms_agent", "web_search")
    if not os.path.isdir(root):
        root = work
    out: List[str] = []
    for base, _dirs, names in os.walk(root):
        tag = os.sep + "bodies" + os.sep
        for name in sorted(names):
            if not name.endswith(".md"):
                continue
            if tag not in base + os.sep and not name.startswith("search_result_"):
                continue
            p = os.path.join(base, name)
            if os.path.getsize(p):
                out.append(p)
    return sorted(out)


def candidate_rows(work: str) -> Tuple[List[str], Dict[str, int]]:
    """Deterministic candidate rows for one task: ['<url> :: <row>', ...]."""
    stats = {"body_files": 0, "table_rows": 0, "numeric_rows": 0, "unique": 0}
    seen = set()
    rows: List[str] = []
    for p in body_files(work):
        stats["body_files"] += 1
        txt = R.read_text(p, 400_000)
        pipe = [ln.strip() for ln in txt.splitlines() if PIPE_ROW.match(ln)]
        if len(pipe) < 3:
            continue
        m = URL_LINE.search(txt)
        url = m.group(1) if m else os.path.basename(p)
        for ln in pipe:
            stats["table_rows"] += 1
            if not re.search(r"\d", ln):
                continue
            stats["numeric_rows"] += 1
            key = re.sub(r"\s+", " ", ln)
            if key in seen:
                continue
            seen.add(key)
            rows.append("%s :: %s" % (url, key))
    stats["unique"] = len(rows)
    return rows, stats


def rank_rows(rows: List[str], notes: str) -> Tuple[List[str], int]:
    """Rows whose numeric tokens are absent from the notes go first."""
    absent, rest = [], []
    for r in rows:
        nums = {t for t in R.raw_tokens(r) if re.search(r"\d", t)}
        if nums and not R.present(nums, notes):
            absent.append(r)
        else:
            rest.append(r)
    return absent + rest, len(absent)


def coverage(criteria: List[str], tokens: Dict[str, set],
             text: str) -> Tuple[int, int]:
    """(hit, total).

    `R.present` is already an ANY-token test -- `any(variants(t) present for t in
    tokens)` -- so this is the most generous presence rule the ledger offers: a
    criterion counts as covered if a single one of its distinctive tokens appears
    in the appendix text.  There is therefore no stricter/looser variant worth
    measuring; this number is an upper bound on reachability by construction.
    """
    hit = sum(1 for c in criteria if R.present(tokens[c], text))
    return hit, len(criteria)


def main() -> int:
    tasks = {int(t["idx"]): t for t in R.load_tasks(TASKS) if t.get("idx")}
    led = json.load(open(os.path.join(RESULTS, "rubric_loss_ledger_p0v2_20.json"),
                        encoding="utf-8"))
    by_idx = {r["idx"]: r for r in led["per_task"]}

    # criteria per layer, from the dumped rows
    rows_tsv = os.path.join(RESULTS, "ledger_p0v2_20_rows.tsv")
    layers: Dict[int, Dict[str, List[str]]] = {}
    with open(rows_tsv, encoding="utf-8") as fh:
        for line in fh:
            f = line.rstrip("\n").split("\t")
            if len(f) < 6:
                continue
            idx, _tid, _dim, layer, _sc, crit = f[0], f[1], f[2], f[3], f[4], f[5]
            layers.setdefault(int(idx), {}).setdefault(layer, []).append(crit)

    per_task = []
    for idx in sorted(by_idx):
        tid = by_idx[idx]["id"]
        work = os.path.join(RUNS, tid)
        notes = R.notes_of(work)
        rows, stats = candidate_rows(work)
        ranked, n_absent = rank_rows(rows, notes)
        toks = R.distinctive(
            [c for cs in R.rubric_of(tasks[idx]).values() for c in cs], led["max_df"])
        cov = {}
        for cap in CAPS:
            text = "\n".join(ranked[:cap] if cap else ranked)
            key = "all" if not cap else str(cap)
            cov[key] = {lay: coverage(layers.get(idx, {}).get(lay, []), toks, text)
                        for lay in ("bodies_only", "notes_only")}
        per_task.append({"idx": idx, "id": tid, "candidates": len(ranked),
                         "numeric_absent_from_notes": n_absent, **stats,
                         "coverage": cov})
        print(f"idx {idx:>3} {tid:<9} cand {len(ranked):>4} absent {n_absent:>4} "
              f"bo {cov['all']['bodies_only'][0]:>3}/{cov['all']['bodies_only'][1]:<3} "
              f"no {cov['all']['notes_only'][0]:>3}/{cov['all']['notes_only'][1]}",
              flush=True)

    def agg(layer: str, cap: str) -> Tuple[int, int]:
        h = sum(t["coverage"][cap][layer][0] for t in per_task)
        n = sum(t["coverage"][cap][layer][1] for t in per_task)
        return h, n

    summary = {"tasks": len(per_task), "caps": {}}
    print("\ncap      bodies_only covered      notes_only covered    (of the p0v2_20 loss)")
    for cap in CAPS:
        key = "all" if not cap else str(cap)
        hb, nb = agg("bodies_only", key)
        hn, nn = agg("notes_only", key)
        summary["caps"][key] = {
            "bodies_only": [hb, nb], "notes_only": [hn, nn],
            "bodies_only_share": round(hb / nb, 4) if nb else None,
            "notes_only_share": round(hn / nn, 4) if nn else None,
            # ceiling on the *pooled* held-but-undelivered share (9415 scored
            # criteria) if EVERY covered criterion were delivered.  Only the
            # bodies_only family is incremental: both arms carry the same
            # notes-derived worklist, so the appendix is the whole difference.
            "ceiling_incremental": round(hb / 9415.0, 4),
        }
        print(f"{key:>4}     {hb:>4}/{nb:<4} = {hb / nb:>6.1%}        "
              f"{hn:>4}/{nn:<4} = {hn / nn:>6.1%}     ceiling {hb / 9415.0:.4f}")

    cand = sorted(t["candidates"] for t in per_task)
    absent = sorted(t["numeric_absent_from_notes"] for t in per_task)
    def pct(v, q):
        return v[min(len(v) - 1, int(q * len(v)))]
    summary["candidates"] = {"min": cand[0], "p50": pct(cand, .5), "p90": pct(cand, .9),
                             "max": cand[-1], "sum": sum(cand)}
    summary["numeric_absent_from_notes"] = {"min": absent[0], "p50": pct(absent, .5),
                                            "p90": pct(absent, .9), "max": absent[-1],
                                            "sum": sum(absent)}
    summary["per_task"] = per_task
    print("\ncandidates/task  min %d p50 %d p90 %d max %d sum %d"
          % (summary["candidates"]["min"], summary["candidates"]["p50"],
             summary["candidates"]["p90"], summary["candidates"]["max"],
             summary["candidates"]["sum"]))
    print("absent-from-notes/task  min %d p50 %d p90 %d max %d sum %d"
          % (summary["numeric_absent_from_notes"]["min"],
             summary["numeric_absent_from_notes"]["p50"],
             summary["numeric_absent_from_notes"]["p90"],
             summary["numeric_absent_from_notes"]["max"],
             summary["numeric_absent_from_notes"]["sum"]))
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(summary, fh, ensure_ascii=False, indent=2)
    print("\nwrote", OUT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
