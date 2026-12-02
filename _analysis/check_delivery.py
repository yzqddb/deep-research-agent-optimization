#!/usr/bin/env python3
"""Did the deterministic coverage checklist actually reach the model?

Replaces the misleading `chk=` column: that counted bare log mentions of the string
`claim_checklist` (including the trailing `claim_checklist_note`), which survives truncation
even when every entry is thrown away.

This reads the *model-visible* conversation (the agent memory json), and reports, per task:
  arrays   how many tool messages carry a real `"claim_checklist": [...]` array
  entries  total checklist entries visible across those arrays
  trunc    whether any payload carried `claim_checklist_truncated: true`
  marker   whether the framework's `...[SYSTEM: Output truncated, ...]...` notice appears
  maxlen   longest single tool-result content the model received
Optionally cross-checks the task log for truncation notices.

Usage:
  check_delivery.py [--runs RUN_ROOT] [--log-dir DIR] [--csv OUT] [--note-key KEY]
RUN_ROOT is the arm directory containing task dirs, e.g.
  .../results/runs_r1b/ms_deepresearch_v2_r1b
"""
from __future__ import annotations

import argparse
import csv
import glob
import json
import os
import re
import sys

DEFAULT_ROOT = (
    "<HOST_WORKSPACE>/ms-agent/ms-agent/"
    "eval/dr_bench/results/runs_r1b/ms_deepresearch_v2_r1b"
)
ARRAY_RE = re.compile(r'"claim_checklist"\s*:\s*\[')
TRUNC_FLAG_RE = re.compile(r'"claim_checklist_truncated"\s*:\s*(true|false)')
MARKER = 'Output truncated'
ENTRY_RE = re.compile(r'\[\s*(note_[A-Za-z0-9_\-]+)\s*\]')


def decode_array(content: str, start: int):
    """Parse the JSON array beginning at `start` (index of '[')."""
    try:
        value, _ = json.JSONDecoder().raw_decode(content[start:])
        return value if isinstance(value, list) else None
    except Exception:
        return None


def scan_memory(path: str, note_key: str):
    """Return (arrays, entries, truncated_flags, marker_seen, max_len, sample)."""
    arrays = entries = 0
    flags = set()
    marker = 0
    max_len = 0
    sample = None
    try:
        data = json.load(open(path, encoding='utf-8'))
    except Exception as exc:  # pragma: no cover
        return 0, 0, set(), 0, 0, f'unreadable: {exc}'
    msgs = data if isinstance(data, list) else (data.get('messages') or [])
    for msg in msgs:
        if not isinstance(msg, dict):
            continue
        content = msg.get('content')
        if not isinstance(content, str):
            continue
        max_len = max(max_len, len(content))
        if MARKER in content:
            marker += 1
        for m in ARRAY_RE.finditer(content):
            arr = decode_array(content, m.end() - 1)
            if arr is None:
                continue
            arrays += 1
            entries += len(arr)
            if sample is None:
                sample = arr[0] if arr else None
        for m in TRUNC_FLAG_RE.finditer(content):
            flags.add(m.group(1))
    return arrays, entries, flags, marker, max_len, sample


def log_markers(log_path: str):
    if not log_path or not os.path.isfile(log_path):
        return 0, 0
    text = open(log_path, encoding='utf-8', errors='replace').read()
    return text.count(MARKER), len(ARRAY_RE.findall(text))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--runs', default=DEFAULT_ROOT)
    ap.add_argument('--log-dir', default=None,
                    help='directory holding <task>/ms_agent.log (default: same as run root)')
    ap.add_argument('--csv', default=None)
    ap.add_argument('--note-key', default='claim_checklist',
                    help="array key to look for (default claim_checklist)")
    args = ap.parse_args()

    tasks = sorted(d for d in glob.glob(os.path.join(args.runs, '*')) if os.path.isdir(d))
    if not tasks:
        print(f'no task dirs under {args.runs}')
        return 1

    rows = []
    for tdir in tasks:
        task = os.path.basename(tdir)
        mem_files = sorted(glob.glob(os.path.join(tdir, '.ms_agent', 'memory', '*.json')))
        arrays = entries = marker = 0
        flags: set = set()
        max_len = 0
        sample = None
        for mf in mem_files:
            a, e, f, mk, ml, s = scan_memory(mf, args.note_key)
            arrays += a
            entries += e
            flags |= f
            marker += mk
            max_len = max(max_len, ml)
            if sample is None:
                sample = s
        log_dir = args.log_dir or args.runs
        log_path = os.path.join(log_dir, task, 'ms_agent.log')
        log_trunc, log_arrays = log_markers(log_path)
        truncated = 'true' in flags
        delivered = arrays > 0 and not truncated
        rows.append(dict(task=task, mem_files=len(mem_files), arrays=arrays, entries=entries,
                         truncated=truncated, marker_in_mem=marker, log_truncations=log_trunc,
                         log_arrays=log_arrays, max_tool_chars=max_len,
                         delivered=delivered, sample=sample))

    width = max(len(r['task']) for r in rows)
    print(f'run root: {args.runs}')
    print(f"{'task':<{width}}  mem  arrays  entries  trunc  marker  log_trunc  log_arrays  max_tool_chars  delivered")
    for r in rows:
        print(f"{r['task']:<{width}}  {r['mem_files']:>3}  {r['arrays']:>6}  {r['entries']:>7}  "
              f"{str(r['truncated']):>5}  {r['marker_in_mem']:>6}  {r['log_truncations']:>9}  "
              f"{r['log_arrays']:>10}  {r['max_tool_chars']:>14}  {str(r['delivered']):>9}")
    ok = sum(1 for r in rows if r['delivered'])
    print(f'\ndelivered: {ok}/{len(rows)} tasks; total checklist entries visible: '
          f"{sum(r['entries'] for r in rows)}")
    for r in rows:
        if r['sample']:
            print(f"  e.g. {r['task']}: {str(r['sample'])[:90]}")
            break

    if args.csv:
        with open(args.csv, 'w', newline='', encoding='utf-8') as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
        print(f'wrote {args.csv}')
    return 0 if ok == len(rows) else 2


if __name__ == '__main__':
    sys.exit(main())
