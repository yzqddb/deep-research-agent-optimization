#!/usr/bin/env python3
"""Rubric-loss ledger: a single, mutually exclusive decomposition of ONE arm.

Why this exists
---------------
The published "fixable headroom" numbers were computed by different instruments
over different populations (see RUNBOOK §62 / PLAYBOOK §7aa):

  * the span-layered instrument classified 3880 of the 9409 criteria the judge
    actually scored (41.2 %), because it only builds a row when it can extract a
    span from report / notes / bodies text;
  * the numeric census only looks at criteria that carry a distinctive NUMBER;
  * the compliance cell additionally requires a prose carrier in the report.

Adding those bounds is therefore invalid, and intersecting the stored artifacts
failed twice (429 unresolved rows).

This script rebuilds the whole thing in ONE pass over the FULL scored
population, so the cells are disjoint by construction and their numerators can
be added safely:

    for every criterion the judge scored, is a distinctive token of that
    criterion present in (a) the report, (b) the agent's own notes,
    (c) the fetched bodies?

then partition the ZERO-scored criteria by the *deepest* level that contains the
value:

    report      value appears in the final report yet the criterion scored 0
                -> the value was available to the writer; this is a
                   writing/assertion or assertion-mismatch loss
    notes_only  value was persisted in the agent's notes but never reached the
                report -> compliance / handoff loss (the compliance-cell family)
    bodies_only value was fetched but never persisted into notes -> note-writing
                (selection) loss (the notes-handoff family)
    nowhere     value is nowhere in the arm's own artifacts -> retrieval loss

and the complement (score 1) is the earned set.  `sum(cells) == count(score 0)`
is asserted, so the ledger cannot silently lose rows.

Token test (documented, lexical, conservative)
----------------------------------------------
A criterion is "present" at a level when ANY of its tokens is found in that
level's text:

  * numeric tokens: >= 3 significant chars; `.`/`,`-stripped form AND the
    thousands-grouped form are both tried (the census bug fixed on 2026-11-25);
  * latin tokens: `[a-z][a-z0-9'-]{3,}` lowered, kept only if their document
    frequency across the task set is <= --max-df (default 5), so boilerplate
    ("clearly", "state", "explain") drops out;
  * CJK tokens: bigrams of the criterion, kept by the same DF rule.

This is a LEXICAL test: it asks "could the writer have had this value", not
"did the writer assert it correctly".  Absence is therefore strong evidence of a
handoff/retrieval loss, presence is only weak evidence of availability.

Usage
-----
  rubric_loss_ledger.py --runs <arm workdir root> --result <arm result.jsonl> \
      --tasks tasks_and_rubrics.jsonl [--label NAME] [--max-df 5] [--json OUT]

Paths: report = <runs>/<task_id>/reports/report.md else final_report.md;
notes = <runs>/<task_id>/evidence/notes/*.md;
bodies = walk of <runs>/<task_id>/.ms_agent/web_search (fallback <task_id>) for
*.md under a /bodies/ directory or named search_result_*.md.
"""

from __future__ import annotations

import argparse
import collections
import json
import os
import re
import sys
from typing import Dict, Iterable, List, Sequence, Set, Tuple

HERE = os.path.dirname(os.path.abspath(__file__))
README_CAP = 1_000_000
REPORT_CANDIDATES = ("reports/report.md", "final_report.md")
LEVELS = ("report", "notes_only", "bodies_only", "nowhere")
NUM_RE = re.compile(r"\d+(?:[.,]\d+)?")
LAT_RE = re.compile(r"[a-z][a-z0-9'-]{3,}")
CJK_RE = re.compile(r"[\u4e00-\u9fff]{2,}")


# --------------------------------------------------------------------------- #
# corpora
# --------------------------------------------------------------------------- #
def read_text(path: str, cap: int = README_CAP) -> str:
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            return fh.read(cap)
    except OSError:
        return ""


def report_of(work: str) -> str:
    for rel in REPORT_CANDIDATES:
        p = os.path.join(work, rel)
        if os.path.getsize(p) if os.path.exists(p) else 0:
            txt = read_text(p)
            if txt.strip():
                return txt
    return ""


def notes_of(work: str) -> str:
    d = os.path.join(work, "evidence", "notes")
    if not os.path.isdir(d):
        return ""
    out: List[str] = []
    for name in sorted(os.listdir(d)):
        if not name.endswith(".md"):
            continue
        p = os.path.join(d, name)
        if os.path.getsize(p):
            out.append(read_text(p))
    return "\n".join(out)


def bodies_of(work: str) -> str:
    root = os.path.join(work, ".ms_agent", "web_search")
    if not os.path.isdir(root):
        root = work
    out: List[str] = []
    for base, _dirs, names in os.walk(root):
        tag = os.sep + "bodies" + os.sep
        for name in names:
            if not name.endswith(".md"):
                continue
            if tag not in base + os.sep and not name.startswith("search_result_"):
                continue
            p = os.path.join(base, name)
            if os.path.getsize(p):
                out.append(read_text(p, 400_000))
    return "\n".join(out)


# --------------------------------------------------------------------------- #
# tasks / result
# --------------------------------------------------------------------------- #
def load_tasks(path: str) -> List[dict]:
    out: List[dict] = []
    with open(path, "r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                out.append(json.loads(line))
    return out


def rubric_of(task: dict) -> Dict[str, List[str]]:
    """`content.rubric` -> {dim: [criterion, ...]} (dict or list tolerated)."""
    content = task.get("content") or {}
    rub = content.get("rubric") if isinstance(content, dict) else None
    if isinstance(rub, dict):
        return {str(k): [str(x) for x in (v or [])] for k, v in rub.items()}
    out: Dict[str, List[str]] = {}
    if isinstance(rub, list):
        for item in rub:
            if isinstance(item, dict):
                dim = str(item.get("dim") or item.get("dimension") or "unknown")
                for key in ("criterion", "criteria", "text", "requirement"):
                    if item.get(key):
                        out.setdefault(dim, []).append(str(item[key]))
                        break
    return out


def load_scores(path: str) -> Dict[int, Dict[str, Dict[str, dict]]]:
    """idx -> {dim: {criterion: cell}}; skips rows carrying `result.error`."""
    out: Dict[int, Dict[str, Dict[str, dict]]] = {}
    with open(path, "r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            res = row.get("result") or {}
            if res.get("error"):
                continue
            scores = res.get("scores") or {}
            idx = row.get("idx")
            if idx is None:
                idx = row.get("index")
            if idx is None:
                continue
            out[int(idx)] = scores
    return out


# --------------------------------------------------------------------------- #
# tokens
# --------------------------------------------------------------------------- #
def variants(tok: str) -> Tuple[str, ...]:
    """Numeric token plus its thousands-grouped spelling (census bug fix)."""
    if "." in tok or len(tok) < 4:
        return (tok,)
    try:
        grouped = f"{int(tok):,}"
    except ValueError:
        return (tok,)
    return (tok, grouped) if grouped != tok else (tok,)


def raw_tokens(text: str) -> Set[str]:
    toks: Set[str] = set()
    for m in NUM_RE.finditer(text):
        t = m.group(0).replace(",", "")
        if "." in t:
            if len(t.replace(".", "")) >= 3:
                toks.add(t)
        elif len(t) >= 4:
            toks.add(t)
    for m in LAT_RE.finditer(text.lower()):
        toks.add(m.group(0))
    for m in CJK_RE.finditer(text):
        s = m.group(0)
        for i in range(len(s) - 1):
            toks.add(s[i:i + 2])
    return toks


def distinctive(criteria: Iterable[str], max_df: int) -> Dict[str, Set[str]]:
    """criterion -> kept tokens (DF across criteria <= max_df)."""
    raw = {c: raw_tokens(c) for c in criteria}
    df: collections.Counter = collections.Counter()
    for toks in raw.values():
        df.update(toks)
    return {c: {t for t in toks if df[t] <= max_df} for c, toks in raw.items()}


def present(tokens: Set[str], text: str) -> bool:
    return any(any(v in text for v in variants(t)) for t in tokens)


# --------------------------------------------------------------------------- #
# ledger
# --------------------------------------------------------------------------- #
def build_ledger(runs: str, result: str, tasks_path: str,
                 max_df: int = 5, dump_path: str | None = None) -> dict:
    tasks = load_tasks(tasks_path)
    scores = load_scores(result)
    tally = collections.Counter()
    by_dim: Dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    per_task: List[dict] = []
    missing_corpus: List[int] = []
    no_tokens = 0
    dump_rows: List[Tuple[int, str, str, str, int, str]] = []

    for idx, task in enumerate(tasks, start=1):
        cells = scores.get(idx)
        if not cells:
            continue
        tid = str(task.get("id") or "")
        work = os.path.join(runs, tid)
        if not tid or not os.path.isdir(work):
            missing_corpus.append(idx)
            continue
        rep, not_, bod = report_of(work), notes_of(work), bodies_of(work)
        rub = rubric_of(task)
        all_criteria = [c for dim in rub for c in rub[dim]]
        kept = distinctive(all_criteria, max_df)
        row = {"idx": idx, "id": tid, "ledger": collections.Counter(), "scored": 0}
        for dim, crits in rub.items():
            dim_cells = cells.get(dim) or {}
            for crit in crits:
                cell = dim_cells.get(crit)
                if not cell:
                    continue
                row["scored"] += 1
                sc = cell.get("score")
                if sc is None:
                    continue
                try:
                    sc = int(sc)
                except (TypeError, ValueError):
                    continue
                toks = kept.get(crit) or set()
                if not toks:
                    no_tokens += 1
                    tally["no_token"] += 1
                    by_dim[dim]["no_token"] += 1
                    if sc == 1:
                        tally["no_token_earned"] += 1
                if sc == 1:
                    tally["earned"] += 1
                    by_dim[dim]["earned"] += 1
                    continue
                tally["zero"] += 1
                by_dim[dim]["zero"] += 1
                if present(toks, rep):
                    lvl = "report"
                elif present(toks, not_):
                    lvl = "notes_only"
                elif present(toks, bod):
                    lvl = "bodies_only"
                else:
                    lvl = "nowhere"
                tally[lvl] += 1
                by_dim[dim][lvl] += 1
                row["ledger"][lvl] += 1
                dump_rows.append((idx, tid, dim, lvl, sc, crit))
                if not toks:
                    tally["no_token_" + lvl] += 1
                    by_dim[dim]["no_token_" + lvl] += 1
        row["ledger"] = dict(row["ledger"])
        per_task.append(row)

    total = tally["earned"] + tally["zero"]
    assert tally["zero"] == sum(tally[l] for l in LEVELS), (
        f"ledger not exhaustive: zero={tally['zero']} "
        f"cells={[tally[l] for l in LEVELS]}"
    )
    if dump_path:
        # One line per zero-scored criterion, so a downstream instrument can bucket
        # the *whole* population instead of only the span-extractable subset.
        with open(dump_path, "w", encoding="utf-8") as fh:
            for idx, tid, dim, lvl, sc, crit in dump_rows:
                clean = " ".join(str(crit).split())
                fh.write(f"{idx}\t{tid}\t{dim}\t{lvl}\t{sc}\t{clean}\n")
    return {
        "runs": runs,
        "result": result,
        "tasks_path": tasks_path,
        "max_df": max_df,
        "tally": dict(tally),
        "total_scored": total,
        "by_dim": {d: dict(c) for d, c in by_dim.items()},
        "tasks_missing_corpus": missing_corpus,
        "criteria_without_tokens": no_tokens,
        "per_task": per_task,
    }


def show(label: str, led: dict) -> None:
    total = led["total_scored"] or 1
    per = 1.0 / total
    t = led["tally"]
    print(f"--- {label}   scored={led['total_scored']}  (1 criterion = +{per:.5f})")
    print(f"    earned(score 1)   {t.get('earned', 0):>6}  ({t.get('earned', 0) / total:6.1%})")
    print(f"    zero  (score 0)   {t.get('zero', 0):>6}  ({t.get('zero', 0) / total:6.1%})  "
          f"= {' + '.join(f'{l} {t.get(l, 0)}' for l in LEVELS)}")
    for lvl in LEVELS:
        n = t.get(lvl, 0)
        print(f"      {lvl:<12} {n:>6}  ({n / total:6.1%} of all, "
              f"{n / (t.get('zero', 0) or 1):6.1%} of zero)  <= +{n * per:.4f}")
    if led["tasks_missing_corpus"]:
        print(f"    tasks with no workdir (skipped): {led['tasks_missing_corpus']}")
    if led["criteria_without_tokens"]:
        print(f"    criteria with no distinctive token: {led['criteria_without_tokens']}"
              f"  (of which earned {t.get('no_token_earned', 0)};"
              f" the rest are forced into a cell by the token test)")
        for lvl in LEVELS:
            n = t.get("no_token_" + lvl, 0)
            if n:
                print(f"      {lvl:<12} of which no-token {n}"
                      f"  -> lexical cell net of them: {t.get(lvl, 0) - n}"
                      f"  (+{(t.get(lvl, 0) - n) * per:.4f})")
    for dim, c in sorted(led["by_dim"].items()):
        z = c.get("zero", 0)
        cells = "  ".join(f"{l}={c.get(l, 0)}" for l in LEVELS)
        print(f"    [{dim}] zero={z}  {cells}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", required=True, help="arm workdir root (holds <task_id>/)")
    ap.add_argument("--result", required=True, help="arm result jsonl (judge output)")
    ap.add_argument("--tasks", required=True, help="tasks_and_rubrics.jsonl")
    ap.add_argument("--label", default="arm")
    ap.add_argument("--max-df", type=int, default=5)
    ap.add_argument("--json", dest="json_out", default=None)
    ap.add_argument("--dump-rows", dest="dump_rows", default=None,
                    help="write TSV: idx, task_id, dim, layer, score, criterion "
                         "(one line per zero-scored criterion)")
    args = ap.parse_args()

    led = build_ledger(args.runs, args.result, args.tasks, args.max_df,
                       dump_path=args.dump_rows)
    show(args.label, led)
    if args.json_out:
        with open(args.json_out, "w", encoding="utf-8") as fh:
            json.dump(led, fh, ensure_ascii=False, indent=1)
        print(f"wrote {args.json_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
