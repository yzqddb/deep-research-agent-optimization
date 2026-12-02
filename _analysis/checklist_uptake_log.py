#!/usr/bin/env python3
"""Checklist uptake measured from the *log* rather than from the model-visible memory.

`checklist_uptake.py` reads the checklist out of `.ms_agent/memory/*.json`. That works only
while the payload is still there: the delegation layer can drop a whole tool result from the
memory file (`agent_tool.py:1335`), which is why a finished task often shows `entries=0` even
though the reporter plainly received a checklist. `ms_agent.log` keeps the same arrays, so
this variant mines the log instead and can therefore be run on tasks that already finished.

The question it answers: of the checklist entries the reporter actually received, how many
produced a matching distinctive string in the final report? Uptake near 0 while delivery is
confirmed would mean the checklist is ignored rather than undelivered -- a very different
conclusion from the pre-fix `delivered 0/20` finding.

Usage:
  checklist_uptake_log.py [--runs RUN_ROOT] [--csv OUT] [--min-key-len 4]
"""
from __future__ import annotations

import argparse
import csv
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from checklist_uptake import ARRAY_RE, ENTRY_PREFIX_RE, keys_of, norm, report_text  # noqa: E402

DEFAULT_ROOT = (
    "<HOST_WORKSPACE>/ms-agent/ms-agent/"
    "eval/dr_bench/results/runs_r2b/ms_deepresearch_v2_r2b"
)
LOG_RE = re.compile(r'"claim_checklist"\s*:\s*\[')
# Every log line carries the record prefix, and the JSON payload is pretty-printed across
# lines: `[INFO:ms_agent] [deep-research-...-reporter_tool-abc123]     "entry",`.
LINE_PREFIX_RE = re.compile(r'^\[[A-Z]+:[^\]]*\]\s*(?:\[[^\]]*\]\s*)?')
# The logger truncates very long entries and leaves raw newlines inside them, so the block is
# not valid JSON. Pull the entry strings out one by one instead of json.loads-ing the array.
ENTRY_RE = re.compile(r'"\[[0-9a-fA-F]{4,8}\](?:[^"\\]|\\.)*"', re.S)


def _stripped_lines(text: str):
    for raw in text.splitlines():
        yield LINE_PREFIX_RE.sub('', raw)


def checklists_from_log(path: str):
    """Pull every checklist entry out of a task log, de-duplicated.

    Each `"claim_checklist": [` block is reassembled from the (unprefixed) log lines, then the
    `"[note_id] claim text"` entries are regexed out; JSON parsing is not attempted because the
    logger inserts `...` truncation markers and raw newlines that make the block invalid JSON.
    """
    try:
        text = open(path, encoding='utf-8', errors='replace').read()
    except OSError:
        return []
    out, seen = [], set()
    lines = list(_stripped_lines(text))
    for i, line in enumerate(lines):
        m = LOG_RE.search(line)
        if not m:
            continue
        buf = line[line.index('[', m.start()):]
        depth = buf.count('[') - buf.count(']')
        j = i
        while depth > 0 and j + 1 < len(lines):
            j += 1
            buf += '\n' + lines[j]
            depth += lines[j].count('[') - lines[j].count(']')
        for em in ENTRY_RE.finditer(buf):
            s = em.group(0)[1:-1]
            if s in seen:
                continue
            seen.add(s)
            out.append(s)
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--runs', default=DEFAULT_ROOT)
    ap.add_argument('--csv', default=None)
    ap.add_argument('--min-key-len', type=int, default=4)
    args = ap.parse_args()

    rows = []
    for tdir in sorted(d for d in glob.glob(os.path.join(args.runs, '*')) if os.path.isdir(d)):
        task = os.path.basename(tdir)
        entries = []
        for lf in sorted(glob.glob(os.path.join(tdir, '*.log'))) + \
                sorted(glob.glob(os.path.join(tdir, '.ms_agent', '*.log'))):
            entries.extend(checklists_from_log(lf))
        text, which = report_text(tdir)
        hay = norm(text)
        n_keys = n_used = 0
        entries_with_keys = 0
        entries_used = 0
        for e in entries:
            ks = keys_of(ENTRY_PREFIX_RE.sub('', e), args.min_key_len)
            if not ks:
                continue
            entries_with_keys += 1
            n_keys += len(ks)
            hits = sum(1 for k in ks if norm(k) in hay)
            n_used += hits
            if hits:
                entries_used += 1
        rows.append(dict(task=task, entries=len(entries), w_keys=entries_with_keys,
                         keys=n_keys, keys_in_report=n_used,
                         entry_uptake=(entries_used / entries_with_keys) if entries_with_keys else 0.0,
                         key_uptake=(n_used / n_keys) if n_keys else 0.0,
                         report=which or '-', report_chars=len(text)))

    if not rows:
        print(f'no task dirs under {args.runs}')
        return 0
    width = max(len(r['task']) for r in rows)
    print(f'run root: {args.runs}')
    print(f"{'task':<{width}}  entries  w/keys  keys  in_report  entry_uptake  key_uptake  report_chars")
    for r in rows:
        print(f"{r['task']:<{width}}  {r['entries']:>7}  {r['w_keys']:>6}  {r['keys']:>4}  "
              f"{r['keys_in_report']:>9}  {r['entry_uptake']:>12.3f}  {r['key_uptake']:>10.3f}  "
              f"{r['report_chars']:>12}")
    te = sum(r['entries'] for r in rows)
    tk = sum(r['keys'] for r in rows)
    tu = sum(r['keys_in_report'] for r in rows)
    tw = sum(r['w_keys'] for r in rows)
    print(f"\npooled: entries={te} w/keys={tw} keys={tk} keys_in_report={tu} "
          f"key_uptake={(tu / tk) if tk else 0:.3f}")
    print("note: only tasks with a finished report can show uptake; candidates with "
          "report_chars=0 are listed for completeness.")
    if args.csv:
        with open(args.csv, 'w', newline='', encoding='utf-8') as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
        print(f'wrote {args.csv}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
