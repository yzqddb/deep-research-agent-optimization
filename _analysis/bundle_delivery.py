#!/usr/bin/env python3
"""Measure what the REPORTER actually received from `prepare_chapter_bundle`.

Why this script exists
----------------------
`check_delivery.py` and `bundle_visibility.py` read `.ms_agent/memory/*reporter_tool*.json`
and treat every `Output truncated, N chars total` notice they find as a truncation of a
chapter bundle. That file is the **researcher's** copy of the reporter's transcript, i.e.
the result of the *delegation* tool, which truncates separately
(`ms_agent/tools/agent_tool.py`: `return self._truncate(str(messages), spec.max_output_chars)`).
Two consequences follow and both were observed:

  * a transcript-level notice (e.g. `31727 chars total` = the whole reporter transcript)
    was being attributed to a bundle, inflating the "truncation tax";
  * an intact bundle can be invisible in that file (the delegation cut removed it),
    producing a false `delivered 0/N`.

This script classifies each string in the agent memory by *shape* instead of by file name:

  bundle_shaped : contains `"notes_content"` / `"claim_checklist"` / (`"chapter_title"` and
                  `"relevant_evidence"`) -- i.e. a chapter-bundle payload
  truncated     : carries `Output truncated, N chars total` inside the payload itself
  checklist_arr : the `"claim_checklist": [` array survived
  entries       : `[xxxxxx]` markers inside that array

Interpretation caveat (stated in the output): the memory file is the *model-visible* message
list, so `truncated=True` and `checklist_arr=False` are trustworthy for the reporter. But the
delegation layer may remove a payload from this file entirely, so counts are a **lower bound**
on what was delivered.

Usage
-----
  bundle_delivery.py [--runs DIR ...] [--csv out.csv]
"""
from __future__ import annotations

import argparse
import csv
import glob
import json
import os
import re
import sys

WS = "<HOST_WORKSPACE>"
DEFAULT_RES = f"{WS}/ms-agent/ms-agent/eval/dr_bench/results"
DEFAULT_RUNS = [
    f"{DEFAULT_RES}/runs_r1/ms_deepresearch_v2_r1",     # pre-fix: R1 prompts, bundle truncated
    f"{DEFAULT_RES}/runs_20/ms_deepresearch_v2_r1",     # pre-fix: round-20 leftovers
    f"{DEFAULT_RES}/runs_r1b/ms_deepresearch_v2_r1b",   # post-fix: bundle fix + R1 prompts
    f"{DEFAULT_RES}/runs_r2b/ms_deepresearch_v2_r2b",   # post-fix: bundle fix + enumeration
]

NOTICE = re.compile(r"Output truncated, (\d+) chars total")
EVID = re.compile(r"\[[0-9a-f]{6,8}\]")
CHECKLIST_OPEN = re.compile(r'"claim_checklist":\s*\[')
BUNDLE_MARKS = ('"notes_content"', '"claim_checklist"', '"relevant_evidence"')


def strings(x, out: list[str]) -> None:
    if isinstance(x, str):
        out.append(x)
    elif isinstance(x, dict):
        for v in x.values():
            strings(v, out)
    elif isinstance(x, list):
        for v in x:
            strings(v, out)


def bundle_shaped(s: str) -> bool:
    return any(m in s for m in BUNDLE_MARKS) and (
        '"chapter_title"' in s or '"notes_content"' in s or '"claim_checklist"' in s
    )


def checklist_entries(s: str) -> int:
    m = CHECKLIST_OPEN.search(s)
    if not m:
        return 0
    depth, i = 0, m.end() - 1
    while i < len(s):
        if s[i] == "[":
            depth += 1
        elif s[i] == "]":
            depth -= 1
            if depth == 0:
                break
        i += 1
    return len(EVID.findall(s[m.end():i]))


def analyse_task(task_dir: str) -> list[dict]:
    rows = []
    for path in sorted(glob.glob(os.path.join(task_dir, ".ms_agent/memory/*.json"))):
        try:
            data = json.load(open(path, encoding="utf-8"))
        except Exception:
            continue
        out: list[str] = []
        strings(data, out)
        for s in out:
            if not bundle_shaped(s):
                continue
            n = NOTICE.search(s)
            arr = CHECKLIST_OPEN.search(s)
            rows.append(dict(
                source=os.path.basename(path),
                chars=len(s),
                truncated=bool(n),
                notice_total=int(n.group(1)) if n else 0,
                checklist_arr=bool(arr),
                entries=checklist_entries(s) if arr else 0,
            ))
    return rows


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", action="append", default=None)
    ap.add_argument("--csv", default=None)
    a = ap.parse_args()

    all_rows, summary = [], []
    for root in (a.runs or DEFAULT_RUNS):
        arm = os.path.basename(root)
        if not os.path.isdir(root):
            print(f"\n## {arm}  (missing)")
            continue
        print(f"\n## {arm}")
        agg = []
        for task in sorted(os.listdir(root)):
            rows = analyse_task(os.path.join(root, task))
            if not rows:
                continue
            agg += rows
            print(f"  {task:8s} payloads={len(rows):3d} "
                  f"truncated={sum(r['truncated'] for r in rows):3d} "
                  f"with_checklist_array={sum(r['checklist_arr'] for r in rows):3d} "
                  f"entries={sum(r['entries'] for r in rows):4d} "
                  f"chars={min(r['chars'] for r in rows)}..{max(r['chars'] for r in rows)}")
            for r in rows:
                r["arm"], r["task"] = arm, task
        if agg:
            nb = len(agg)
            line = (f"  TOTAL payloads={nb} truncated={sum(r['truncated'] for r in agg)}/{nb} "
                    f"with_checklist_array={sum(r['checklist_arr'] for r in agg)}/{nb} "
                    f"entries={sum(r['entries'] for r in agg)}")
            print(line)
            summary.append((arm, line))
            all_rows += agg

    print("\n== summary ==")
    for arm, line in summary:
        print(f"{arm}{line}")

    if a.csv and all_rows:
        os.makedirs(os.path.dirname(a.csv), exist_ok=True)
        with open(a.csv, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(all_rows[0].keys()))
            w.writeheader()
            w.writerows(all_rows)
        print(f"\nwrote {a.csv} ({len(all_rows)} rows)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
