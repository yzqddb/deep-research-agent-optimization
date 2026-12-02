#!/usr/bin/env python3
"""worklist_reach.py - how much of the compliance cell can the r5 worklist actually reach?

The r5 arm (PLAYBOOK 6f) hands the reporter a deterministic, note-seeded list of the
facts it already holds.  This instrument prices the *precondition* of that mechanism,
offline and for free, on an arm that has already finished:

For every criterion that the quality map puts in the compliance cell -- score 0, carried
as prose in the report, and present in the agent's own notes -- does the worklist that
`get_assertion_worklist` would return for that very workdir contain the criterion's span?

Measured twice:
  * `reach_all`  - with the fact cap lifted, i.e. can the extractor find the note line
                   at all;
  * `reach_120`  - with the shipped default cap (120 facts), i.e. does it survive the
                   truncation the agent actually sees.

The two numbers separate an extraction failure from a budget failure.  A compliance
criterion the extractor cannot surface is unreachable however compliant the writer is,
so `reach_all` is the ceiling of the r5 mechanism for that task.

Usage:
  worklist_reach.py --runs <runs_dir> [--rows criterion_layer_baseline.json]
                    [--tasks tasks_and_rubrics.jsonl] [--idx 1,2,..] [--limit N] [--json OUT]
"""
from __future__ import annotations

import argparse
import asyncio
import importlib
import json
import os
import sys
from collections import Counter
from typing import Dict, List, Optional, Set

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from container_support import notes_of  # noqa: E402
from mention_context import contexts, strongest  # noqa: E402
from name_loss_trace import spans_of, span_key  # noqa: E402

DEFAULT_ROWS = os.path.join(HERE, "results", "criterion_layer_baseline.json")
DEFAULT_TASKS = "<HOST_WORKSPACE>/DeepResearch Bench II/DeepResearch-Bench-II/tasks_and_rubrics.jsonl"
R5_REPO = "<HOST_WORKSPACE>/ms-agent-r5"


def load_r5_tool():
    """Import the r5 ReportTool cold, without the agent framework's config plumbing."""
    tools_dir = os.path.join(R5_REPO, "projects", "deep_research", "v2", "tools")
    for p in (R5_REPO, tools_dir):
        if p not in sys.path:
            sys.path.insert(0, p)
    mod = importlib.import_module("report_tool")
    cls = next(v for v in vars(mod).values()
               if hasattr(v, "get_assertion_worklist"))
    return cls


def make_instance(cls, work: str):
    inst = object.__new__(cls)
    inst.output_dir = work
    inst._reports_dir = "reports"
    inst._evidence_dir = "evidence"
    inst._lock_subdir = ".lock"
    return inst


def reach(worklist: str, spans: List[str]) -> bool:
    key = span_key(worklist)
    return any(span_key(s) and span_key(s) in key for s in spans)


def report_path(work: str) -> Optional[str]:
    for rel in ("final_report.md", "reports/report.md"):
        p = os.path.join(work, rel)
        if os.path.exists(p) and os.path.getsize(p) > 0:
            return p
    return None


def analyse(runs: str, rows_path: str, tasks_path: str, idx_filter: Optional[Set[int]],
            limit: Optional[int]) -> Dict[str, object]:
    cls = load_r5_tool()
    rows = json.load(open(rows_path, encoding="utf-8"))["rows"]
    tasks = {}
    for line in open(tasks_path, encoding="utf-8"):
        o = json.loads(line)
        tasks[int(o["idx"])] = o

    by_idx: Dict[int, List[dict]] = {}
    for r in rows:
        by_idx.setdefault(int(r["idx"]), []).append(r)

    idcs = sorted(by_idx)
    if idx_filter:
        idcs = [i for i in idcs if i in idx_filter]
    if limit:
        idcs = idcs[:limit]

    per_task: List[dict] = []
    cell = in_all = in_120 = 0
    tasks_touched = 0
    for idx in idcs:
        tid = str(tasks.get(idx, {}).get("id") or "")
        work = os.path.join(runs, tid)
        rp = report_path(work) if tid else None
        if not rp:
            continue
        notes = notes_of(work)
        if not notes:
            continue
        tasks_touched += 1
        rep = open(rp, encoding="utf-8", errors="replace").read()
        notes_text = "\n".join(open(p, encoding="utf-8", errors="replace").read()
                               for p in notes)
        inst = make_instance(cls, work)
        wide = asyncio.run(inst.get_assertion_worklist(max_facts=1000000))
        capped = asyncio.run(inst.get_assertion_worklist())
        kept = []
        for r in by_idx[idx]:
            if r["score"] != 0 or r["layer"] != "report":
                continue
            spans = r["spans"] or spans_of(r["criterion"])
            if not spans:
                continue
            # mirror mention_context.py exactly: sum the per-span context counters and
            # keep the criterion if ANY occurrence line is prose (`strongest` scans
            # _RANKED = prose, bullet, table, heading in that order).
            ctx: Counter = Counter()
            for s in spans:
                ctx += contexts(rep, s)
            if not ctx or strongest(ctx) != "prose":
                continue
            if not any(span_key(s) and span_key(s) in span_key(notes_text) for s in spans):
                continue
            kept.append(r)
            cell += 1
            a = reach(wide, spans)
            c = reach(capped, spans)
            in_all += 1 if a else 0
            in_120 += 1 if c else 0
            r["_reach_all"] = a
            r["_reach_120"] = c
        per_task.append({"idx": idx, "task_id": tid, "compliance": len(kept),
                         "reach_all": sum(1 for r in kept if r["_reach_all"]),
                         "reach_120": sum(1 for r in kept if r["_reach_120"]),
                         "worklist_chars": len(capped),
                         "notes_files": len(notes)})
    return {"runs": runs, "tasks_touched": tasks_touched, "cell": cell,
            "reach_all": in_all, "reach_120": in_120, "per_task": per_task}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", required=True)
    ap.add_argument("--rows", default=DEFAULT_ROWS)
    ap.add_argument("--tasks", default=DEFAULT_TASKS)
    ap.add_argument("--idx", default="")
    ap.add_argument("--limit", type=int)
    ap.add_argument("--json")
    a = ap.parse_args()
    want = {int(x) for x in a.idx.split(",") if x.strip()} if a.idx else None
    out = analyse(a.runs, a.rows, a.tasks, want, a.limit)
    cell = out["cell"]
    print(f"compliance cell (score 0, prose-carried, span in own notes): {cell} criteria "
          f"over {out['tasks_touched']} tasks with reports")
    if cell:
        print(f"  reachable in the *uncapped* worklist : {out['reach_all']:>4} "
              f"({out['reach_all'] / cell:6.1%})   <- extractor ceiling")
        print(f"  reachable in the shipped 120-fact list: {out['reach_120']:>4} "
              f"({out['reach_120'] / cell:6.1%})   <- what the agent sees")
    if a.json:
        json.dump(out, open(a.json, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("wrote", a.json)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
