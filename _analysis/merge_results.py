#!/usr/bin/env python3
"""Merge judge result jsonl files into one, keyed by idx (later --in wins).

Why this exists: `run_evaluation.py --out_jsonl` appends without de-duplicating, and the
benchmark's own validator is fragile on long reports (see RUNBOOK sec.18), so one idx can end up
judged twice (once via the normal arm run, once via a `--chunk_size 2` recheck on a subset dir).
Downstream tools (`pair_result.py`, `four_point.py`, `dim_shift.py`) key on idx and are only
correct when each idx appears exactly once.

    merge_results.py --out merged.jsonl --in arms.jsonl --in recheck.jsonl [--drop-errors]

* `--in` may be repeated; rows are read in the given order and **later files override earlier
  ones** for the same idx.
* `--drop-errors` removes rows whose `result.error` is set (the judge gave up on that task, e.g.
  `"batch 8 failed after 10 retries"`). Without it those rows are kept and reported.
* Prints a per-input row count, the final unique-idx count, and any idx that was overridden.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from typing import Dict, List


def is_error(row: dict) -> bool:
    res = row.get("result")
    return isinstance(res, dict) and bool(res.get("error"))


def load(path: str) -> List[dict]:
    rows: List[dict] = []
    with open(path, encoding="utf-8") as fh:
        for lineno, line in enumerate(fh, 1):
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError as exc:
                print(f"[warn] {os.path.basename(path)}:{lineno}: skipping unparsable line ({exc})",
                      file=sys.stderr)
    return rows


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="inputs", action="append", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--drop-errors", action="store_true")
    args = ap.parse_args()

    merged: Dict[object, dict] = {}
    order: List[object] = []
    overridden: List[object] = []
    dropped: List[object] = []
    for path in args.inputs:
        rows = load(path)
        errs = 0
        for row in rows:
            idx = row.get("idx")
            if is_error(row):
                errs += 1
                if args.drop_errors:
                    dropped.append(idx)
                    continue
            if idx in merged:
                overridden.append(idx)
            else:
                order.append(idx)
            merged[idx] = row
        print(f"  {os.path.basename(path):<58} rows={len(rows):<4} errors={errs}")

    order = [i for i in order if i in merged]
    with open(args.out, "w", encoding="utf-8") as fh:
        for idx in order:
            fh.write(json.dumps(merged[idx], ensure_ascii=False) + "\n")

    kept_errors = [i for i in order if is_error(merged[i])]
    print(f"  -> {args.out}")
    print(f"     unique idx={len(order)}  overridden={sorted(x for x in overridden if x is not None)}")
    if args.drop_errors:
        print(f"     dropped error rows={sorted(x for x in dropped if x is not None)}")
    if kept_errors:
        print(f"     [warn] error rows still present={sorted(x for x in kept_errors if x is not None)}"
              f"  (use --drop-errors, or re-judge them before comparing arms)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
