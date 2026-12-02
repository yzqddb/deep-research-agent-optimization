#!/usr/bin/env python3
"""What exactly is wrong with the dominant cell?

`rubric_loss_ledger.py` established that ~80 % of all zero-scored criteria have a
distinctive token of the criterion already inside the final report ("report" cell). That
is where the score is lost, but "in the report" is not an instruction.

This instrument asks the judge WHY those criteria failed: it joins the layer artifact
(`criterion_layer_*.json`, which carries `layer` per criterion) to the judge's per-criterion
`reason` in the arm's `result_*.jsonl`, keeps every criterion whose level is `report` and
whose score is 0, and buckets the judge's own wording.

Nothing here re-reads the corpus, so it costs seconds and cannot disagree with the ledger
about corpus content - only about the join.

    python3 report_cell_reasons.py --layers results/criterion_layer_baseline.json \
        --result <BT>/result_ms_deepresearch_v2_baseline.jsonl --label baseline

Discipline: the join is reported (rows joined / unresolved) and a zero is never printed
without first showing that other cells do have reasons (see --cell).
"""
from __future__ import annotations

import argparse
import collections
import json
import os
import re
import sys
from typing import Dict, List, Tuple

BUCKETS: List[Tuple[str, "re.Pattern[str]"]] = [
    ("value_wrong", re.compile(
        r"incorrect|wrong|inaccurate|not accurate|mismatch|contradict|"
        r"不正确|错误|不准确|有误|不符")),
    ("not_stated", re.compile(
        r"does not (?:mention|state|specify|provide|give|include|report)|"
        r"is not (?:mentioned|stated)|no mention|never mention|not mention|"
        r"absent|omitted|missing from|"
        r"没有提及|未提及|未说明|未给出|未提供|没有说明|没有给出|缺失")),
    ("format", re.compile(
        r"\btable\b|\bcolumn\b|\brow\b|\bcell\b|format|structured|"
        r"表格|格式|列|行|单元格")),
    ("mention_only", re.compile(
        r"only mention|merely mention|just mention|without (?:explanation|detail|"
        r"quantif)|no (?:explanation|detail)|仅仅提及|只是提及|仅提及|没有解释")),
    ("has_related_no_assertion", re.compile(
        r"but does not|however does not|rather than|instead of|"
        r"does not (?:explicitly )?assert|no assertion|"
        r"但未|却未|而没有|没有明确")),
    ("citation", re.compile(
        r"citation|cite|source|reference|attribut|引用|出处|来源|标注")),
]


def bucket_of(reason: str) -> str:
    """Greedy primary bucket: first pattern that matches wins."""
    low = reason.lower()
    for name, rx in BUCKETS:
        if rx.search(low):
            return name
    return "other"


def load_judge(result_path: str) -> Dict[Tuple[int, str, str], str]:
    """(idx, dim, criterion) -> judge reason ("" when the judge gave none)."""
    out: Dict[Tuple[int, str, str], str] = {}
    with open(result_path, encoding="utf-8") as fh:
        for i, line in enumerate(fh, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                continue
            res = obj.get("result") or {}
            if res.get("error"):
                continue
            idx = int(obj.get("idx") or i)
            for dim, crits in (res.get("scores") or {}).items():
                if not isinstance(crits, dict):
                    continue
                for crit, cell in crits.items():
                    if isinstance(cell, dict):
                        out[(idx, dim, crit)] = str(
                            cell.get("reason") or cell.get("explanation") or "")
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--layers", default=None,
                    help="criterion_layer_*.json (span-extractable subset only)")
    ap.add_argument("--ledger-rows", dest="ledger_rows", default=None,
                    help="TSV from rubric_loss_ledger.py --dump-rows (WHOLE population)")
    ap.add_argument("--result", required=True)
    ap.add_argument("--label", default="arm")
    ap.add_argument("--cell", default="report",
                    help="which layer to inspect (report|notes_only|bodies_only|nowhere)")
    ap.add_argument("--examples", type=int, default=5)
    args = ap.parse_args()

    if args.ledger_rows:
        rows = []
        with open(args.ledger_rows, encoding="utf-8") as fh:
            for line in fh:
                parts = line.rstrip("\n").split("\t")
                if len(parts) < 6:
                    continue
                idx, tid, dim, lvl, sc, crit = parts[:6]
                rows.append({"idx": int(idx), "task_id": tid, "dim": dim,
                             "layer": lvl, "score": int(sc), "criterion": crit})
        source = f"ledger rows {args.ledger_rows}"
    else:
        if not args.layers:
            ap.error("pass --layers or --ledger-rows")
        with open(args.layers, encoding="utf-8") as fh:
            rows = json.load(fh)["rows"]
        source = f"layer rows {args.layers}"
    judge = load_judge(args.result)

    # Same pivot as cell_overlap.py: locate each layer row inside the judge dict.
    by_key = judge
    by_dim: Dict[Tuple[str, str], List[str]] = collections.defaultdict(list)
    for (idx, dim, crit), reason in judge.items():
        by_dim[(dim, crit)].append(reason)

    kept: List[Tuple[dict, str]] = []
    unresolved = no_reason = 0
    for r in rows:
        if r.get("layer") != args.cell or r.get("score") != 0:
            continue
        crit = r.get("criterion") or ""
        reason = by_key.get((int(r["idx"]), r["dim"], crit))
        if reason is None:
            cands = by_dim.get((r["dim"], crit)) or []
            reason = cands[0] if len(cands) == 1 else None
        if reason is None:
            unresolved += 1
            continue
        if not reason.strip():
            no_reason += 1
        kept.append((r, reason))

    print(f"--- {args.label}  cell={args.cell}")
    print(f"    {source}")
    print(f"    layer rows: {len(rows)}   zeros in cell: {len(kept)}   "
          f"unresolved join: {unresolved}   empty reason: {no_reason}")

    counts = collections.Counter(bucket_of(t) for _, t in kept)
    total = sum(counts.values()) or 1
    for name, n in counts.most_common():
        print(f"      {name:<24} {n:<5} ({n / total:5.1%})")

    per_dim: Dict[str, collections.Counter] = collections.defaultdict(
        collections.Counter)
    for r, t in kept:
        per_dim[r["dim"]][bucket_of(t)] += 1
    for dim in sorted(per_dim):
        row = per_dim[dim]
        share = ", ".join(f"{k} {v}" for k, v in row.most_common(4))
        print(f"    [{dim}] n={sum(row.values())}  {share}")

    for r, t in kept[: args.examples]:
        print(f"    eg {r['task_id']:<8} {r['dim']:<12} {bucket_of(t):<24} "
              f"{' '.join(t.split())[:150]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
