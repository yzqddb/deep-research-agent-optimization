#!/usr/bin/env python3
"""Manipulation check: did the arms actually *use* the assertion worklist?

Motivation
----------
The `r6` arm's only code change is the prose-aware extractor
(`build_assertion_worklist(notes_dir, max_facts, per_note_max_claims, max_chars,
char_budget)` in
`ms-agent-r6/projects/deep_research/v2/tools/report_tool.py`).  A paired score
delta is only interpretable if the intervention was exercised: if the reporter
never called the worklist tool, `r6` is the reference arm plus dead code and any
delta is noise.

This script counts the calls in each run's `ms_agent.log`:

    called   = occurrences of the literal tool name `get_assertion_worklist`
    numbered = lines that look like a numbered list item (`  12. ...`)

`numbered` is a **lower bound on the visible fragment only**: every log line is
echoed through a truncating writer (the project's trap #2 — never measure tool
payloads from agent logs), so this counter can only show "the tool returned
something list-shaped", not how many facts were emitted.  The authoritative
content measurement is offline (rebuild the worklist from the run's own
`evidence/notes/` directory):

    python3 _analysis/worklist_preflight.py --runs <work_root> --json OUT

Usage
-----
    python3 _analysis/worklist_usage.py --runs [LABEL=]<work_root> [--runs ...] [--json OUT]

Each value is a work root (`.../runs_<arm>/ms_deepresearch_v2_<arm>`);
its label defaults to `runs_<arm>/<model>`.  A reference arm whose tree does not
contain the tool legitimately reports 0 calls — that is the *expected* control
reading, not a null result.  Verify the tree first:
`grep -c get_assertion_worklist <tree>/projects/deep_research/v2/tools/report_tool.py`.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re
import sys
from typing import Dict, List

CALL_TOKEN = "get_assertion_worklist"
NUMBERED = re.compile(r"^\s*\d{1,3}\.\s")


def scan(root: str) -> Dict[str, object]:
    tasks: List[Dict[str, object]] = []
    for task_dir in sorted(glob.glob(os.path.join(root, "task*"))):
        if not os.path.isdir(task_dir):
            continue
        log = os.path.join(task_dir, "ms_agent.log")
        calls = numbered = 0
        if os.path.isfile(log):
            with open(log, "r", encoding="utf-8", errors="replace") as fh:
                for line in fh:
                    if CALL_TOKEN in line:
                        calls += 1
                    if NUMBERED.match(line):
                        numbered += 1
        tasks.append(
            {"task": os.path.basename(task_dir), "calls": calls, "numbered_lines": numbered}
        )
    with_calls = sum(1 for t in tasks if t["calls"])
    return {
        "root": root,
        "tasks": tasks,
        "n_tasks": len(tasks),
        "tasks_with_calls": with_calls,
        "calls_total": sum(int(t["calls"]) for t in tasks),
        "numbered_lines_total": sum(int(t["numbered_lines"]) for t in tasks),
    }


def show(label: str, d: Dict[str, object]) -> None:
    print(f"--- {label}   ({d['root']})")
    for t in d["tasks"]:                                   # type: ignore[union-attr]
        print(f"    {t['task']:<10} calls={t['calls']:<4} numbered_lines={t['numbered_lines']}")
    print(
        f"    TOTAL  tasks={d['n_tasks']}  tasks_with_calls={d['tasks_with_calls']}"
        f"  calls={d['calls_total']}  numbered_lines={d['numbered_lines_total']}"
        "   (numbered = lower bound; logs truncate every line)"
    )


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", action="append", required=True,
                    help="work root, optionally LABEL=PATH (repeatable)")
    ap.add_argument("--json", default=None)
    args = ap.parse_args()

    out: Dict[str, object] = {"token": CALL_TOKEN, "arms": {}}
    for spec in args.runs:
        label, _, path = spec.partition("=")
        if not path:
            label, path = os.path.basename(os.path.dirname(spec)) + "/" + os.path.basename(spec), spec
        if not os.path.isdir(path):
            print(f"!! not a directory: {path}", file=sys.stderr)
            return 2
        d = scan(path)
        out["arms"][label] = d                          # type: ignore[index]
        show(label, d)

    if args.json:
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump(out, fh, indent=1)
        print(f"\nwrote {args.json}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
