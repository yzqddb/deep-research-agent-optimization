#!/usr/bin/env python3
"""Size the target of the r4 arm *before* spending metered credits on it.

r4 (PLAYBOOK §6e) seeds a requirement ledger from the **task statement** and requires one
declarative sentence per requirement. That mechanism can only reach criteria whose requirement
is expressible from the task text. This script asks, for the criterion-level baseline rows:

  for every report-layer criterion (the span is already in the report), does the *proposition*
  (the criterion text with its quoted spans stripped) have a counterpart among the numbered
  requirement sentences of the task statement?

If most zero-scored criteria have such a counterpart, a task-statement-seeded ledger has a
target and §7h's +0.216 assertion ceiling is at least partly collectable by prompt-side work.
If few do, r4 is aimed at nothing and the ceiling needs a different mechanism (entailment, or
a writer that asserts without being told what to assert).

Output: reachable counts and the implied ceiling on the criterion-level mean
(one criterion = 1/3880), separately for score 0 (the gap) and score 1 (the control).

Read-only, no judge, no credits.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from collections import Counter
from typing import Dict, List, Sequence, Tuple

STOP = set("""the a an and or of to in for on with by at from as is are was were be been being
this that these those it its their his her our your my not no than then when where which who
whom whose what how why can could may might must shall should will would do does did done
also more most much many few some any all both each other such only own same so too very
s t d ll m re ve y between into during before after above below up down out off over under
again further once here there about against because while if until unless since""".split())


def tokens(text: str) -> Counter:
    """ASCII words >=3 chars (minus stopwords) plus CJK bigrams."""
    out: Counter = Counter()
    for w in re.findall(r"[A-Za-z0-9][A-Za-z0-9\-']+", text or ""):
        w = w.lower()
        if len(w) >= 3 and w not in STOP:
            out[w] += 1
    for run in re.findall(r"[\u4e00-\u9fff]+", text or ""):
        for i in range(len(run) - 1):
            out[run[i:i + 2]] += 1
    return out


def strip_spans(criterion: str, spans: Sequence[str]) -> str:
    """Remove the quoted spans: they are in the report by construction, so keeping them would
    make every criterion look 'reachable'."""
    s = criterion
    for sp in spans or []:
        s = s.replace(sp, " ")
    return s


_NUM = re.compile(r"(?:^|\n)\s*(?:\d{1,2}[.)、]|[（(]\d{1,2}[）)]|[一二三四五六七八九十]+[、.)])")
_SENT = re.compile(r"[^\n。！？!?；;]+")


def requirements(task_text: str) -> List[str]:
    """Numbered requirement sentences of the task statement, falling back to plain sentences."""
    parts = [p.strip() for p in _NUM.split(task_text or "") if p and p.strip()]
    if len(parts) < 2:
        parts = [p.strip() for p in _SENT.findall(task_text or "") if p.strip()]
    return [p for p in parts if len(tokens(p)) >= 4]


def containment(need: Counter, hay: str) -> float:
    """Share of the criterion's distinct keys that occur in hay (recall, not precision)."""
    if not need:
        return 1.0
    h = tokens(hay)
    if not h:
        return 0.0
    hit = sum(1 for k in need if k in h)
    return hit / len(need)


def load_tasks(path: str) -> Dict[int, Dict[str, object]]:
    out: Dict[int, Dict[str, object]] = {}
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            c = obj.get("content") or {}
            out[int(obj["idx"])] = {"id": obj.get("id"), "lang": obj.get("language"),
                                    "task": c.get("task") or obj.get("prompt") or ""}
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rows", default=os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                   "results", "criterion_layer_baseline.json"))
    ap.add_argument("--tasks", required=True)
    ap.add_argument("--layer", default="report")
    ap.add_argument("--min-share", type=float, default=0.6)
    ap.add_argument("--json", default="")
    args = ap.parse_args()

    tasks = load_tasks(args.tasks)
    blob = json.load(open(args.rows, encoding="utf-8"))
    rows: List[Dict[str, object]] = blob["rows"] if isinstance(blob, dict) else blob

    req_cache: Dict[int, List[str]] = {}
    per: Dict[int, List[Tuple[float, int, str, str]]] = {}
    for r in rows:
        if r.get("layer") != args.layer:
            continue
        idx = int(r["idx"])
        if idx not in tasks:
            continue
        if idx not in req_cache:
            req_cache[idx] = requirements(str(tasks[idx]["task"]))
        need = tokens(strip_spans(str(r["criterion"]), r.get("spans") or []))
        best, arg = 0.0, ""
        for req in req_cache[idx]:
            c = containment(need, req)
            if c > best:
                best, arg = c, req
        per.setdefault(idx, []).append((best, int(r.get("score") or 0), str(r["criterion"]), arg))

    n_req = [len(v) for v in req_cache.values()]
    stats = {}
    for score in (0, 1):
        vals = [b for _i, lst in per.items() for (b, s, _c, _a) in lst if s == score]
        if not vals:
            continue
        vals_sorted = sorted(vals)
        n = len(vals_sorted)
        stats[score] = {
            "n": n,
            "mean_best_containment": sum(vals) / n,
            "median": vals_sorted[n // 2],
            "ge_min_share": sum(1 for v in vals if v >= args.min_share),
            "ge_0.8": sum(1 for v in vals if v >= 0.8),
            "lt_0.4": sum(1 for v in vals if v < 0.4),
        }

    total_rows = sum(len(v) for v in per.values())
    print(f"report-layer criteria with a task statement: {total_rows}"
          f"   tasks={len(per)}   requirement sentences/task median="
          f"{sorted(n_req)[len(n_req) // 2] if n_req else 0}")
    for score, label in ((0, "score 0 (the assertion gap)"), (1, "score 1 (control)")):
        st = stats.get(score)
        if not st:
            continue
        print(f"  {label:<32} n={st['n']:<5} mean best containment={st['mean_best_containment']:.3f}"
              f"  median={st['median']:.2f}  >={args.min_share:.2f}: {st['ge_min_share']}"
              f" ({st['ge_min_share'] / st['n']:.1%})  >=0.80: {st['ge_0.8']} ({st['ge_0.8'] / st['n']:.1%})"
              f"  <0.40: {st['lt_0.4']} ({st['lt_0.4'] / st['n']:.1%})")
        if score == 0 and total_rows:
            reach = st["ge_min_share"]
            print(f"    -> reachable-by-task-statement zeros: {reach}/{total_rows}"
                  f"  => ceiling on the criterion-level mean if every one is asserted: "
                  f"+{reach / total_rows:.4f}")
    if args.json:
        json.dump({"stats": stats, "per_task": {str(k): v for k, v in per.items()}},
                  open(args.json, "w", encoding="utf-8"), ensure_ascii=False)
        print("wrote", args.json)
    return 0


if __name__ == "__main__":
    sys.exit(main())
