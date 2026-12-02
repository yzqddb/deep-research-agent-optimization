#!/usr/bin/env python3
"""Why does the judge say "not stated" when the span IS in the report?

The single largest bucket in the whole project is the `report` cell of the loss ledger:
baseline 4395 of 5493 zero-scored criteria (80.0%), and the judge's reason for most of them
says the report does not state the thing -- while our lexical test says the quoted span is
right there in the report text. `report_cell_reasons.py` priced those reasons into buckets:
`not_stated` 46.7%, `has_related` 16.3%, `format` 15.3%, `value_wrong` 0.6%.

Bucketing is not understanding. This probe prints the raw material for READING: for a sample
of `report`-cell criteria whose reason bucket is `not_stated`, it prints the criterion, the
judge's full reason, and every occurrence of the quoted span in the report with +-N chars of
context, tagged by line shape (prose / bullet / table / heading).

The point is to classify the mechanism by hand once, not to add a seventh lexical detector:
seven lexical instruments have already returned null on this cell, and the project rule is
that semantic cells are priced by reading, not by regex.

Read-only: local files only, no judge, no credits.

Usage:
  python3 _analysis/not_stated_probe.py --rows _analysis/results/criterion_layer_baseline.json \
      --reports "<bench>/report_baseline/ms_deepresearch_v2_baseline" \
      [--bucket not_stated] [--limit 20] [--context 200] [--json OUT]
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from collections import Counter
from typing import Dict, List, Optional

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from report_cell_reasons import bucket_of          # noqa: E402  (same bucket definitions)
from mention_context import classify_line          # noqa: E402  (same line taxonomy)


def load_rows(path: str) -> List[Dict[str, object]]:
    d = json.load(open(path, encoding="utf-8"))
    rows = d["rows"] if isinstance(d, dict) else d
    if not rows:
        raise SystemExit(f"FATAL: no rows in {path} (a zero here is a bug report, not a finding)")
    return rows                                                    # type: ignore[return-value]


def report_path(reports_dir: str, idx: int) -> Optional[str]:
    p = os.path.join(reports_dir, f"idx-{idx}.md")
    return p if os.path.isfile(p) else None


def collapse(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def occurrences(text: str, span: str, ctx: int) -> List[Dict[str, str]]:
    out: List[Dict[str, str]] = []
    for m in re.finditer(re.escape(span), text):
        a = max(0, m.start() - ctx)
        b = min(len(text), m.end() + ctx)
        line = text[text.rfind("\n", 0, m.start()) + 1: text.find("\n", m.end()) if "\n" in text[m.end():] else len(text)]
        out.append({"shape": classify_line(line), "before": collapse(text[a:m.start()]),
                    "hit": span, "after": collapse(text[m.end():b])})
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rows", required=True, help="criterion_layer_*.json (has criterion/span/layer/reason)")
    ap.add_argument("--reports", required=True, help="directory holding idx-<N>.md")
    ap.add_argument("--bucket", default="not_stated")
    ap.add_argument("--limit", type=int, default=20)
    ap.add_argument("--context", type=int, default=200)
    ap.add_argument("--json", dest="json_out")
    args = ap.parse_args()

    rows = load_rows(args.rows)
    dist = Counter(bucket_of(str(r.get("reason") or "")) for r in rows)
    report_rows = [r for r in rows if str(r.get("layer") or r.get("worst_layer")) == "report"]
    picked = [r for r in report_rows
              if int(r.get("score") or 0) == 0 and bucket_of(str(r.get("reason") or "")) == args.bucket]
    print(f"rows: {len(rows)}   report-cell rows: {len(report_rows)}   "
          f"report-cell zeros with reason bucket {args.bucket!r}: {len(picked)}")
    print("reason buckets over all rows: " + ", ".join(f"{k}={v}" for k, v in dist.most_common()))

    # deterministic, spread across the corpus: take every k-th so the sample is not just idx 1..20
    step = max(1, len(picked) // max(1, args.limit))
    sample = picked[::step][: args.limit]

    out: List[Dict[str, object]] = []
    missing = 0
    for r in sample:
        idx = int(r["idx"])                                    # type: ignore[arg-type]
        path = report_path(args.reports, idx)
        spans = [str(s) for s in (r.get("spans") or [])]
        rec: Dict[str, object] = {"idx": idx, "task_id": r.get("task_id"), "dim": r.get("dim"),
                                  "criterion": r.get("criterion"), "spans": spans,
                                  "reason": r.get("reason"), "report": path,
                                  "occurrences": []}
        if not path:
            missing += 1
            out.append(rec)
            continue
        text = open(path, encoding="utf-8", errors="replace").read()
        occ: List[Dict[str, str]] = []
        for s in spans:
            occ.extend(occurrences(text, s, args.context))
        rec["occurrences"] = occ[:6]
        out.append(rec)

        print("\n" + "=" * 100)
        print(f"idx {idx}  task {rec['task_id']}  dim {rec['dim']}  spans={spans}  "
              f"shape(s)={sorted({o['shape'] for o in occ})}")
        print(f"CRITERION: {collapse(str(rec['criterion']))[:400]}")
        print(f"JUDGE SAYS: {collapse(str(rec['reason']))[:400]}")
        if not occ:
            print("SPAN NOT FOUND IN REPORT (lexical miss -- different wording/precision)")
        for o in rec["occurrences"]:                            # type: ignore[union-attr]
            print(f"  [{o['shape']}] ...{o['before'][-args.context:]} <<{o['hit']}>> {o['after'][:args.context]}...")

    print(f"\nreports missing: {missing}")
    if args.json_out:
        json.dump({"rows": args.rows, "reports": args.reports, "bucket": args.bucket,
                   "report_cell_rows": len(report_rows), "picked": len(picked),
                   "buckets_all_rows": dict(dist), "sample": out},
                  open(args.json_out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"wrote {args.json_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
