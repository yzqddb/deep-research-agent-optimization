#!/usr/bin/env python3
"""Count (lines, ok, err) in a judge result file -- the ONLY safe way to ask
"has this arm really been judged?".

The judge writes one JSON object per line, and a failed item carries its error
NESTED one level down:

    {"model": "ms_deepresearch_v2_pf", "idx": 116,
     "result": {"error": "batch 1 failed after 10 retries"}}

so `row.get("error")` is always None and a naive one-liner reports a perfectly
clean file.  Measured 2026-11-25: two audits of the same pf file disagreed
("6/6 error" vs "6/6 ok") for exactly this reason, and the same `-s "$file"`
style test in the watchdogs had been treating an all-error file as a finished
arm.  Always use this counter (or the identical predicate) instead.

Usage:
    judge_rows.py <file>          -> prints "lines ok err"
    judge_rows.py --ok <file>     -> prints just the ok count (for shell tests)
"""
import json
import sys


def counts(path):
    lines = ok = err = 0
    try:
        fh = open(path, encoding="utf-8", errors="replace")
    except OSError:
        return 0, 0, 0
    with fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            lines += 1
            try:
                d = json.loads(line)
            except Exception:
                err += 1
                continue
            res = d.get("result")
            if d.get("error") or (isinstance(res, dict) and res.get("error")):
                err += 1
            else:
                ok += 1
    return lines, ok, err


def main():
    args = sys.argv[1:]
    only_ok = False
    if args and args[0] == "--ok":
        only_ok = True
        args = args[1:]
    if not args:
        sys.stderr.write("usage: judge_rows.py [--ok] <file>\n")
        return 2
    lines, ok, err = counts(args[0])
    print(ok if only_ok else f"{lines} {ok} {err}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
