#!/usr/bin/env python3
"""How much of the remaining loss can a *mechanical* assertion rule even reach?

Motivation (2026-11-25). Four prompt-level arms all nulled, and the extractor arm (r6) was
launched to close one mechanism. Before spending another arm we need the arithmetic that says
which intervention families can clear the 0.023 detection floor at all. Every criterion is worth
1/3880 = +0.00026 total, so a family's ceiling is (size of its addressable cell) / 3880.

The two candidate families and the cells they can touch (carriage x span support, both computed on
the arm's own artifacts, no judge):

  layout / formatting rule   "every entity carried only by a heading, a table cell or a bullet
                              must also appear in an asserting prose sentence"
      -> can only touch score-0 criteria whose span is carried by heading/table/bullet AND whose
         span is in the writer's own notes (the `bodies`/`nowhere` ones would be a hallucination
         pump, §6c).

  assertion obligation       "the proposition, not the entity, must be stated"
      -> touches score-0 criteria already carried by prose and present in the notes (the
         compliance cell). Prompt-level versions of this all nulled; a *deterministic* version
         needs a sentence-level detector, so this instrument also measures whether such a detector
         could ever fire: for each criterion, does one sentence hold both the quoted span and most
         of the criterion's residual content?

Both numbers are ceilings, not forecasts: a criterion in a cell still has to convert from 0 to 1.

Read-only, no judge, no credits.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from collections import Counter, defaultdict
from typing import Dict, List, Optional, Set, Tuple

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from container_support import notes_of, read_all  # noqa: E402
from mention_context import LAYER_RANK, contexts, strongest  # noqa: E402

_RANKED = ("prose", "bullet", "table", "heading")
_CONTAINERS = ("bullet", "table", "heading")
_CJK = re.compile(r"[\u3400-\u9fff]+")
_LATIN = re.compile(r"[A-Za-z][A-Za-z\-]{2,}")
_NUM = re.compile(r"\d+(?:[.,]\d+)?")


def tok(text: str) -> Set[str]:
    """Cheap bilingual content tokens: CJK bigrams, latin words >=3 chars, numbers."""
    out: Set[str] = set()
    for m in _CJK.finditer(text):
        s = m.group(0)
        if len(s) == 1:
            out.add(s)
        for i in range(len(s) - 1):
            out.add(s[i:i + 2])
    for m in _LATIN.finditer(text):
        out.add(m.group(0).lower())
    for m in _NUM.finditer(text):
        out.add(m.group(0).replace(",", ""))
    return out


def report_text(work: str) -> str:
    for rel in ("final_report.md", os.path.join("reports", "report.md")):
        p = os.path.join(work, rel)
        if os.path.exists(p):
            try:
                t = open(p, encoding="utf-8", errors="replace").read()
            except OSError:
                continue
            if t.strip():
                return t
    return ""


def is_prose_line(line: str) -> bool:
    s = line.strip()
    return bool(s) and not s.startswith("#") and s.count("|") < 2 \
        and not re.match(r"^([-*+>]|\d{1,2}[.)])\s", s)


def lines_prep(text: str) -> List[Tuple[str, Set[str], bool]]:
    """One tokenisation per line, reused for every criterion of this task."""
    return [(ln, tok(ln), is_prose_line(ln)) for ln in text.splitlines() if ln.strip()]


def co_location(prepped: List[Tuple[str, Set[str], bool]], resid: Set[str],
                spans: List[str]) -> Tuple[float, bool]:
    """(best residual coverage on a span-bearing prose line, >= 0.5)."""
    best = 0.0
    if not resid or not prepped:
        return 0.0, False
    for line, tokens, prose in prepped:
        if not prose or not any(sp in line for sp in spans):
            continue
        cov = len(tokens & resid) / len(resid)
        if cov > best:
            best = cov
    return best, best >= 0.5


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser()
    ap.add_argument("--rows", default=os.path.join(here, "results", "criterion_layer_baseline.json"))
    ap.add_argument("--runs", required=True)
    ap.add_argument("--tasks", required=True)
    ap.add_argument("--json", default="")
    ap.add_argument("--examples", type=int, default=5)
    args = ap.parse_args()

    idx2id: Dict[int, str] = {}
    with open(args.tasks, encoding="utf-8") as fh:
        for line in fh:
            if line.strip():
                o = json.loads(line)
                idx2id[int(o["idx"])] = str(o.get("id") or "")

    blob = json.load(open(args.rows, encoding="utf-8"))
    rows: List[Dict[str, object]] = blob["rows"] if isinstance(blob, dict) else blob
    total_criteria = blob.get("summary", {}).get("n_criteria") if isinstance(blob, dict) else None
    if not total_criteria:
        total_criteria = len(rows)

    rep_cache: Dict[int, str] = {}
    rep_lines: Dict[int, List[Tuple[str, Set[str], bool]]] = {}
    note_lines: Dict[int, List[Tuple[str, Set[str], bool]]] = {}
    notes_cache: Dict[int, str] = {}

    # cell[score][carriage][support] -> counters
    cells: Dict[int, Dict[str, Dict[str, Counter]]] = defaultdict(lambda: defaultdict(Counter))
    coloc: Dict[Tuple[int, str, str], Counter] = defaultdict(Counter)
    cov_sum: Dict[Tuple[int, str, str], float] = defaultdict(float)
    cov_note: Dict[Tuple[int, str, str], float] = defaultdict(float)
    ex: Dict[Tuple[int, str, str], List[str]] = defaultdict(list)

    for r in rows:
        if r.get("layer") != "report":
            continue
        score = int(r.get("score") or 0)
        idx = int(r["idx"])
        spans = [s for s in (r.get("spans") or []) if s]
        if not spans:
            continue
        work = os.path.join(args.runs, idx2id.get(idx, ""))
        if idx not in rep_cache:
            rep_cache[idx] = report_text(work)
            rep_lines[idx] = lines_prep(rep_cache[idx])
            notes_cache[idx] = read_all(notes_of(work))
            note_lines[idx] = lines_prep(notes_cache[idx])
        text = rep_cache[idx]
        if not text:
            continue
        carriage: Optional[str] = None
        for sp in spans:
            k = strongest(contexts(text, sp))
            if k and (carriage is None or LAYER_RANK[k] < LAYER_RANK[carriage]):
                carriage = k
        if not carriage:
            continue
        in_notes = any(sp in notes_cache[idx] for sp in spans)
        support = "notes" if in_notes else "bodies"
        cells[score][carriage][support] += 1

        crit = str(r.get("criterion") or "")
        span_tokens: Set[str] = set()
        for sp in spans:
            span_tokens |= tok(sp)
        resid = tok(crit) - span_tokens
        rep_cov, rep_hit = co_location(rep_lines[idx], resid, spans)
        note_cov, note_hit = co_location(note_lines[idx], resid, spans)
        key = (score, carriage, support)
        coloc[key]["n"] += 1
        coloc[key]["hit_report"] += int(rep_hit)
        coloc[key]["hit_notes"] += int(note_hit)
        coloc[key]["hit_neither"] += int(not rep_hit and not note_hit)
        cov_sum[key] += rep_cov
        cov_note[key] += note_cov
        if score == 0 and not rep_hit and not note_hit and len(ex[key]) < args.examples:
            ex[key].append(f"idx {idx} [{r.get('dim')}] rep_cov={rep_cov:.2f} note_cov={note_cov:.2f}"
                           f" span={spans[0][:24]!r} :: {crit[:64]}")

    def share(a: int, b: int) -> str:
        return f"{a}/{b} = {a / b:5.1%}" if b else "n/a"

    print(f"assertion-reach arithmetic  (runs={os.path.basename(args.runs)}, "
          f"criteria={total_criteria}, 1 criterion = 1/{total_criteria} = "
          f"+{1 / total_criteria:.5f} total)\n")
    print("cell = score x carriage of the span x where else the span lives")
    for score in (-1, 0, 1):
        if score not in cells:
            continue
        label = {-1: "score -1 (contradicted)", 0: "score  0 (gap)", 1: "score  1 (control)"}[score]
        print(f"  {label}")
        for carriage in _RANKED:
            for support in ("notes", "bodies"):
                n = cells[score][carriage][support]
                if not n:
                    continue
                k = (score, carriage, support)
                c = coloc[k]
                print(f"    {carriage:<8} x {support:<6} n={n:<5} ceiling=+{n / total_criteria:.4f}"
                      f"   co-located prose sentence: report={share(c['hit_report'], c['n']):<13}"
                      f" notes={share(c['hit_notes'], c['n']):<13}"
                      f" neither={share(c['hit_neither'], c['n']):<13}"
                      f" cov rep={cov_sum[k] / c['n']:.2f} note={cov_note[k] / c['n']:.2f}")
    print()
    for score, name in ((0, "ADDRESSABLE BY A LAYOUT RULE (containers x notes)"),
                        (1, "same cell, control")):
        n = sum(cells[score][c]["notes"] for c in _CONTAINERS)
        print(f"  {name}:  n={n}  ceiling=+{n / total_criteria:.4f}")
    n = cells[0]["prose"]["notes"]
    k0 = (0, "prose", "notes")
    c0 = coloc[k0]
    print(f"  ADDRESSABLE BY AN ASSERTION OBLIGATION (prose x notes):  n={n}  "
          f"ceiling=+{n / total_criteria:.4f}")
    print(f"    of those, the *claim* (span + >=50% of the criterion's residual content) is in a "
          f"prose sentence of the report: {share(c0['hit_report'], c0['n'])}")
    print(f"    and in a prose sentence of the writer's own NOTES: {share(c0['hit_notes'], c0['n'])}"
          f"   nowhere in either: {share(c0['hit_neither'], c0['n'])}")
    print(f"  total score-0 report-layer criteria: {sum(sum(d.values()) for d in cells[0].values())}")
    for key, items in ex.items():
        if key[0] == 0 and key[1] == "prose" and key[2] == "notes" and items:
            print(f"\n  examples where no single prose sentence co-locates span + residual content "
                  f"({key}):")
            for s in items:
                print(f"    - {s}")

    if args.json:
        json.dump({"runs": args.runs, "total_criteria": total_criteria,
                   "cells": {str(s): {c: dict(v) for c, v in d.items()} for s, d in cells.items()},
                   "colocation": {f"{s}|{c}|{p}": dict(v) for (s, c, p), v in coloc.items()},
                   "mean_prose_cov": {f"{s}|{c}|{p}": v for (s, c, p), v in cov_sum.items()}},
                  open(args.json, "w", encoding="utf-8"), ensure_ascii=False)
        print("wrote", args.json)
    return 0


if __name__ == "__main__":
    sys.exit(main())
