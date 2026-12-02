#!/usr/bin/env python3
"""How binding is the bundle character budget?

The bundle fix moved the binding constraint: before it, the framework cut every
chapter bundle at 20,000 chars and the checklist array fell off the end; after it,
`report_tool._bound_bundle_payload` builds the bundle to fit 40,000 chars and
reports what it had to degrade. This script reads the payloads the model actually
saw (escaped strings inside `.ms_agent/memory/**.json`) and prints, per payload:

    chars               delivered length
    entries             claim_checklist length
    notes               notes_content length when present
    notes_omitted       how many whole notes were dropped off the tail
    omitted_note        whether notes_omitted_note was written
    excerpt             the notes excerpt length that survived (if exposed)

A payload at (or within a few chars of) 40,000 is a saturated bundle: the budget,
not the evidence, decided what the writer saw.

Usage:
  bundle_capacity.py [--runs DIR ...] [--csv out.csv]

Defaults to the post-fix arms. Zero judge credits; reads local files only.
"""
from __future__ import annotations

import argparse
import csv
import glob
import json
import os

DEFAULT_RUNS = [
    "<HOST_WORKSPACE>/ms-agent/ms-agent/eval/dr_bench/results/runs_r1b/ms_deepresearch_v2_r1b",
    "<HOST_WORKSPACE>/ms-agent/ms-agent/eval/dr_bench/results/runs_r2b/ms_deepresearch_v2_r2b",
]

BUDGET = 40000


def looks_like_bundle(s: str) -> bool:
    return ('"notes_content"' in s or '"claim_checklist"' in s
            or ('"chapter_title"' in s and '"relevant_evidence"' in s))


def walk_strings(obj, out):
    if isinstance(obj, str):
        out.append(obj)
    elif isinstance(obj, dict):
        for v in obj.values():
            walk_strings(v, out)
    elif isinstance(obj, list):
        for v in obj:
            walk_strings(v, out)


def walk_files(root):
    for task in sorted(os.listdir(root)):
        tdir = os.path.join(root, task)
        if not os.path.isdir(tdir):
            continue
        for jf in glob.glob(os.path.join(tdir, ".ms_agent/memory/**/*.json"), recursive=True):
            try:
                with open(jf, encoding="utf-8", errors="replace") as fh:
                    obj = json.load(fh)
            except Exception:
                continue
            strs: list[str] = []
            walk_strings(obj, strs)
            for s in strs:
                if looks_like_bundle(s):
                    yield task, jf, s


def measure(s: str):
    rec = {"chars": len(s), "entries": None, "notes": None,
           "notes_omitted": None, "omitted_note": False, "excerpt": None}
    try:
        payload = json.loads(s)
    except Exception:
        return rec
    if not isinstance(payload, dict):
        return rec
    cl = payload.get("claim_checklist")
    if isinstance(cl, list):
        rec["entries"] = len(cl)
    nc = payload.get("notes_content")
    if isinstance(nc, list):
        rec["notes"] = len(nc)
        lens = [len(n.get("content", "")) for n in nc if isinstance(n, dict)]
        if lens:
            rec["excerpt"] = max(lens)
    no = payload.get("notes_omitted")
    if isinstance(no, list):
        rec["notes_omitted"] = len(no)
    rec["omitted_note"] = bool(payload.get("notes_omitted_note"))
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", nargs="+", default=DEFAULT_RUNS)
    ap.add_argument("--csv")
    args = ap.parse_args()

    rows = []
    for root in args.runs:
        arm = os.path.basename(root)
        n_payload = n_sat = 0
        for task, jf, s in walk_files(root):
            m = measure(s)
            n_payload += 1
            if m["chars"] >= BUDGET - 200:
                n_sat += 1
            rows.append({"arm": arm, "task": task, "file": os.path.basename(jf), **m})
            print(f"  {arm[:26]:26s} {task:9s} chars={m['chars']:6d} "
                  f"entries={str(m['entries']):>5s} notes={str(m['notes']):>4s} "
                  f"omitted={str(m['notes_omitted']):>4s} "
                  f"{'SATURATED' if m['chars'] >= BUDGET - 200 else ''}")
            if m["notes_omitted"]:
                print(f"      omitted ids: {m['notes_omitted']} note={m['omitted_note']}")
        print(f"== {arm}: payloads={n_payload} saturated={n_sat}")

    if args.csv and rows:
        with open(args.csv, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
        print(f"[csv] {args.csv} ({len(rows)} rows)")


if __name__ == "__main__":
    main()
