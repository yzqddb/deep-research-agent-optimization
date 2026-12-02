#!/usr/bin/env python3
"""Did the checklist that reached the model actually reach the report?

Mechanism-level leading indicator (no judge needed). For each task:
  1. read the model-visible checklist entries out of the reporter memory
     (`"claim_checklist": [...]`, entries look like `[note_xxx] <claim text>`);
  2. pull distinctive keys out of every entry (quoted spans, multi-word capitalised names,
     numbers with units/percentages, and CJK runs);
  3. count how many of those keys appear in the final report text.

A checklist that is delivered but ignored shows a low uptake rate; a checklist that is not
delivered shows zero entries to measure (that is the pre-fix pathology -- see
`check_delivery.py`).

Usage:
  checklist_uptake.py [--runs RUN_ROOT] [--csv OUT] [--min-key-len 4]
"""
from __future__ import annotations

import argparse
import csv
import glob
import json
import os
import re
import sys
import unicodedata

DEFAULT_ROOT = (
    "<HOST_WORKSPACE>/ms-agent/ms-agent/"
    "eval/dr_bench/results/runs_r1b/ms_deepresearch_v2_r1b"
)
ARRAY_RE = re.compile(r'"claim_checklist"\s*:\s*\[')
ENTRY_PREFIX_RE = re.compile(r'^\s*\[[^\]]+\]\s*')
QUOTED_RE = re.compile(r'["“”‘’\'「」『』]([^"“”‘’\'「」『』\n]{3,80})["“”‘’\'「」『』]')
CAPS_RE = re.compile(r"\b([A-Z][\w&.\-']*(?:\s+(?:of|the|and|de|van|der|for)\s+)?(?:\s+[A-Z][\w&.\-']*)+)")
NUM_RE = re.compile(r'\b\d[\d,.]*\s?(?:%|percent|bn|billion|million|bn|k|GW|MW|km|kg|tonnes?|USD|EUR|CNY)\b', re.I)
CJK_RE = re.compile(r'[\u3040-\u30ff\u3400-\u9fff]{2,12}')


def norm(text: str) -> str:
    return unicodedata.normalize('NFKC', text).casefold()


def keys_of(entry: str, min_len: int):
    out = set()
    for rx in (QUOTED_RE, CAPS_RE, NUM_RE, CJK_RE):
        for m in rx.finditer(entry):
            val = (m.group(1) if m.groups() else m.group(0)).strip()
            if len(val) >= min_len:
                out.add(val)
    return out


def checklist_from_memory(path: str):
    entries = []
    try:
        data = json.load(open(path, encoding='utf-8'))
    except Exception:
        return entries
    msgs = data if isinstance(data, list) else (data.get('messages') or [])
    for msg in msgs:
        if not isinstance(msg, dict):
            continue
        content = msg.get('content')
        if not isinstance(content, str):
            continue
        for m in ARRAY_RE.finditer(content):
            try:
                arr, _ = json.JSONDecoder().raw_decode(content[m.end() - 1:])
            except Exception:
                continue
            if isinstance(arr, list):
                entries.extend(str(x) for x in arr)
    return entries


def report_text(tdir: str):
    for rel in ('final_report.md', os.path.join('reports', 'report.md')):
        p = os.path.join(tdir, rel)
        if os.path.isfile(p):
            return open(p, encoding='utf-8', errors='replace').read(), rel
    return '', None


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
        for mf in sorted(glob.glob(os.path.join(tdir, '.ms_agent', 'memory', '*.json'))):
            entries.extend(checklist_from_memory(mf))
        text, which = report_text(tdir)
        hay = norm(text)
        n_entries = len(entries)
        n_entries_with_keys = 0
        n_keys = n_used = 0
        for e in entries:
            ks = keys_of(ENTRY_PREFIX_RE.sub('', e), args.min_key_len)
            if not ks:
                continue
            n_entries_with_keys += 1
            n_keys += len(ks)
            n_used += sum(1 for k in ks if norm(k) in hay)
        rows.append(dict(task=task, entries=n_entries, entries_with_keys=n_entries_with_keys,
                         keys=n_keys, keys_in_report=n_used,
                         entry_uptake=(n_entries_with_keys and
                                       sum(1 for e in entries
                                           if keys_of(ENTRY_PREFIX_RE.sub('', e), args.min_key_len)
                                           and any(norm(k) in hay for k in keys_of(
                                               ENTRY_PREFIX_RE.sub('', e), args.min_key_len)))
                                       / n_entries_with_keys) or 0.0,
                         key_uptake=(n_used / n_keys) if n_keys else 0.0,
                         report=which or '-', report_chars=len(text)))

    width = max([len(r['task']) for r in rows] or [4])
    print(f'run root: {args.runs}')
    print(f"{'task':<{width}}  entries  w/keys  keys  in_report  entry_uptake  key_uptake  report_chars")
    for r in rows:
        print(f"{r['task']:<{width}}  {r['entries']:>7}  {r['entries_with_keys']:>6}  "
              f"{r['keys']:>4}  {r['keys_in_report']:>9}  {r['entry_uptake']:>12.3f}  "
              f"{r['key_uptake']:>10.3f}  {r['report_chars']:>12}")
    te = sum(r['entries'] for r in rows)
    tk = sum(r['keys'] for r in rows)
    tu = sum(r['keys_in_report'] for r in rows)
    print(f"\npooled: entries={te} keys={tk} keys_in_report={tu} key_uptake={tu / tk if tk else 0:.3f}")
    if args.csv:
        with open(args.csv, 'w', newline='', encoding='utf-8') as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
        print(f'wrote {args.csv}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
