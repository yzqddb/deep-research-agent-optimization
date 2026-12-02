#!/usr/bin/env python3
"""Is the container-borne assertion gap safe to fix with a layout rule?

§7l showed that entities carried only by a table cell, a bullet or a heading are enriched in the
delivered-but-zero population. The follow-up question decides whether a layout-plus-assertion
rule is safe or a hallucination pump:

  when a zero-scored criterion's span is carried by a container, **is the span also in the arm's
  own notes / fetched bodies?**

  - span in notes (the writer's curated evidence)  -> the fact was available; asserting it is a
    compliance problem, and the rule is safe.
  - span only in bodies, or nowhere               -> the fact was not in hand; a prose assertion
    rule would push the writer to assert from nothing, trading honesty for score (§6c).

This is a *join of two existing instruments* (criterion layer + carriage vs the evidence-store
layers), not a new semantic probe, so it does not repeat the four lexical nulls: every input is a
string-presence fact computed on the arm's own artifacts.

Read-only, no judge, no credits.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from collections import Counter, defaultdict
from typing import Dict, List, Optional, Tuple

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mention_context import LAYER_RANK, contexts, strongest  # noqa: E402

_RANKED = ("prose", "bullet", "table", "heading")


def bodies_of(work: str) -> List[str]:
    """Same rule as name_loss_trace.workdir_bodies (PLAYBOOK §?): the fetched pages."""
    root = os.path.join(work, ".ms_agent", "web_search")
    if not os.path.isdir(root):
        root = work
    out: List[str] = []
    for base, _dirs, files in os.walk(root):
        for name in files:
            if not name.endswith(".md"):
                continue
            if (os.sep + "bodies" + os.sep) in (base + os.sep) or name.startswith("search_result_"):
                out.append(os.path.join(base, name))
    return sorted(out)


def notes_of(work: str) -> List[str]:
    d = os.path.join(work, "evidence", "notes")
    if not os.path.isdir(d):
        return []
    return sorted(os.path.join(d, n) for n in os.listdir(d) if n.endswith(".md"))


def read_all(paths: List[str], cap_each: int = 200_000) -> str:
    parts = []
    for p in paths:
        try:
            with open(p, encoding="utf-8", errors="replace") as fh:
                parts.append(fh.read(cap_each))
        except OSError:
            pass
    return "\n".join(parts)


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser()
    ap.add_argument("--rows", default=os.path.join(here, "results", "criterion_layer_baseline.json"))
    ap.add_argument("--runs", required=True)
    ap.add_argument("--tasks", required=True)
    ap.add_argument("--layer", default="report")
    ap.add_argument("--idx", default="", help="comma list of idx to restrict to (matched subsets)")
    ap.add_argument("--rank", type=int, default=0, help="print the top-N tasks by the compliance cell")
    ap.add_argument("--json", default="")
    args = ap.parse_args()

    idx2id: Dict[int, str] = {}
    with open(args.tasks, encoding="utf-8") as fh:
        for line in fh:
            if line.strip():
                o = json.loads(line)
                idx2id[int(o["idx"])] = str(o.get("id") or "")
    blob = json.load(open(args.rows, encoding="utf-8"))
    rows: List[Dict[str, object]] = blob["rows"] if isinstance(blob, dict) else blob

    keep = {int(x) for x in args.idx.split(",") if x.strip()} if args.idx else None
    rep_cache: Dict[int, str] = {}
    notes_cache: Dict[int, str] = {}
    bodies_cache: Dict[int, str] = {}
    # carriage x support, per score
    tab: Dict[int, Dict[str, Counter]] = defaultdict(lambda: defaultdict(Counter))
    # score-aware: per_task[score][idx][carriage][support]
    per_task: Dict[int, Dict[int, Dict[str, Counter]]] = defaultdict(
        lambda: defaultdict(lambda: defaultdict(Counter)))
    ex: Dict[str, List[str]] = defaultdict(list)

    for r in rows:
        if r.get("layer") != args.layer:
            continue
        idx = int(r["idx"])
        if keep and idx not in keep:
            continue
        spans = [s for s in (r.get("spans") or []) if s]
        if not spans:
            continue
        work = os.path.join(args.runs, idx2id.get(idx, ""))
        if idx not in rep_cache:
            p = os.path.join(work, "final_report.md")
            rep_cache[idx] = open(p, encoding="utf-8", errors="replace").read() if os.path.exists(p) else ""
            notes_cache[idx] = read_all(notes_of(work))
            bodies_cache[idx] = read_all(bodies_of(work))
        text = rep_cache[idx]
        if not text:
            continue
        best: Optional[str] = None
        for sp in spans:
            k = strongest(contexts(text, sp))
            if k and (best is None or LAYER_RANK[k] < LAYER_RANK[best]):
                best = k
        if not best:
            continue
        in_notes = any(sp in notes_cache[idx] for sp in spans)
        in_bodies = any(sp in bodies_cache[idx] for sp in spans)
        support = "notes" if in_notes else ("bodies" if in_bodies else "nowhere")
        tab[int(r.get("score") or 0)][best][support] += 1
        per_task[int(r.get("score") or 0)][idx][best][support] += 1
        key = f"{best}|{support}"
        if len(ex[key]) < 3:
            ex[key].append(f"idx {idx}: {spans[0][:50]}")

    def line(c: Counter) -> str:
        n = sum(c.values()) or 1
        return "  ".join(f"{k}={c.get(k, 0)} ({c.get(k, 0) / n:5.1%})" for k in ("notes", "bodies", "nowhere"))

    print(f"report-layer criteria by carriage x span support  (runs={os.path.basename(args.runs)})")
    for score in (-1, 0, 1):
        d = tab.get(score)
        if not d:
            continue
        label = {-1: "score -1 (contradicted)", 0: "score 0 (gap)", 1: "score 1 (control)"}[score]
        print(f"  {label}")
        for k in _RANKED:
            if d.get(k):
                print(f"    {k:<8} n={sum(d[k].values()):<5} {line(d[k])}")
    d0 = tab.get(0) or {}
    nonprose = Counter()
    for k in ("bullet", "table", "heading"):
        nonprose.update(d0.get(k) or {})
    if nonprose:
        n = sum(nonprose.values())
        fixed = nonprose.get("notes", 0)
        print(f"\n  container-borne zeros: {n}   span in notes: {fixed} ({fixed / n:.1%})"
              f"  only bodies: {nonprose.get('bodies', 0)}  nowhere: {nonprose.get('nowhere', 0)}")
        print(f"  => safe-to-assert share (available in the writer's own notes): {fixed / n:.1%}")
    rows_rank = []
    for idx, cells in per_task.get(0, {}).items():
        gap = cells.get("prose", Counter()).get("notes", 0)
        rows_rank.append((gap, sum(c.get("notes", 0) for k, c in cells.items() if k != "prose"), idx))
    if args.rank:
        rows_rank.sort(key=lambda t: (-t[0], t[2]))
        print(f"\n  top {args.rank} tasks by the compliance cell (prose x notes, score 0):")
        for gap, other, idx in rows_rank[: args.rank]:
            print(f"    idx {idx:>4}   prose x notes={gap:<4} container x notes={other}")
    if args.json:
        json.dump({"by_score": {str(s): {k: dict(v) for k, v in d.items()} for s, d in tab.items()},
                   "per_task": {str(sc): {str(i): {k: dict(v) for k, v in c.items()} for i, c in d.items()}
                                for sc, d in per_task.items()}},
                  open(args.json, "w", encoding="utf-8"), ensure_ascii=False)
        print("wrote", args.json)
    return 0


if __name__ == "__main__":
    sys.exit(main())
