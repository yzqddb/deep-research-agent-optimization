#!/usr/bin/env python3
"""ungrounded_credit.py -- how much of an arm's credit comes from values its own retrieval never saw?

R1-pre lost `analysis` on `task4+` because the writer refused to state a descriptive-statistics
table that the evidence store did not contain -- while the baseline stated it from the same absent
evidence and scored 1 on all 21 cells. That is one task. The question this script answers is the
population one:

    across an arm, of the numeric rubric criteria it *earned*, how many refer to a number that
    appears nowhere in that task's own evidence store (notes/ + bodies/)?

A high share means the benchmark pays for "knowledge completion" -- the model stating a value it
knows but did not retrieve -- and therefore that any provenance/grounding intervention trades score
for honesty. That is the mechanism behind `pf` (arm `pf` licenses a *marked* fallback), and this
script is its leading indicator, computed with zero judge credits.

Usage
-----
  ungrounded_credit.py --runs <runs_dir>/<model> --result result_<arm>.jsonl \
                       --tasks tasks_and_rubrics.jsonl \
                       [--dim analysis --dim info_recall] [--limit N] [--json OUT]
  ungrounded_credit.py --runs A --result A.jsonl --runs B --result B.jsonl   # paired table

`--runs` / `--result` are repeatable and paired positionally (first dir with first result). The
report of a task is `final_report.md` (preferred, matching the benchmark runner) or `reports/report.md`; the evidence store is
`notes/**` + `bodies/**` -- i.e. everything this run actually retrieved.
"""
from __future__ import annotations

import argparse
import json
import os
import re
from typing import Dict, List, Sequence, Set, Tuple

NUM_RE = re.compile(r"\d+(?:[.,]\d+)?")
DIMS = ("info_recall", "analysis", "presentation")


def nums(text: str) -> Set[str]:
    """Numeric tokens worth matching: at least two significant characters."""
    out = set()
    for t in NUM_RE.findall(text):
        core = t.replace(",", "")
        if len(core.replace(".", "")) >= 2:
            out.add(core)
            out.add(t.replace(",", ""))
    return out


def read_text(p: str, cap: int = 4_000_000) -> str:
    try:
        with open(p, encoding="utf-8", errors="replace") as fh:
            return fh.read(cap)
    except OSError:
        return ""


def task_files(run_dir: str, evidence: str = "all") -> Tuple[str, List[str]]:
    """(report_path_or_'', evidence_files).

    Paths mirror ``name_loss_trace.py``: notes live under ``evidence/notes/`` and the fetched
    page bodies under ``.ms_agent/web_search/**/bodies/`` (plus ``search_result_*.md`` at the
    work-dir root).  There is no ``notes/`` or ``bodies/`` directly under the work dir -- an
    earlier version of this function looked there, found nothing, and therefore reported
    ``grounded=0`` for every arm and dimension (a measurement artefact, not a finding).

    ``evidence`` selects the store that counts as "the arm could have seen this value":
    ``notes`` = only the persisted, curated notes the writer is handed; ``bodies`` = the raw
    fetched pages; ``all`` = both.  ``all`` is nearly always saturated (any 2-digit number
    occurs somewhere in ~150 fetched pages), so ``notes`` is the discriminating setting.
    """
    report = ""
    # Same order as the benchmark runner (_find_report_md): top-level
    # final_report.md wins; reports/report.md is only a fallback here.
    for cand in ("final_report.md", "reports/report.md"):
        p = os.path.join(run_dir, cand)
        if os.path.isfile(p) and os.path.getsize(p) > 0:
            report = p
            break
    ev: List[str] = []
    if evidence in ("notes", "all"):
        notes_dir = os.path.join(run_dir, "evidence", "notes")
        if os.path.isdir(notes_dir):
            ev += [os.path.join(notes_dir, n) for n in sorted(os.listdir(notes_dir))
                   if n.endswith(".md")]
    if evidence in ("bodies", "all"):
        root = os.path.join(run_dir, ".ms_agent", "web_search")
        if not os.path.isdir(root):
            root = run_dir
        for base, _dirs, files in os.walk(root):
            for name in files:
                if name.endswith(".md") and (
                        os.sep + "bodies" + os.sep in base + os.sep
                        or name.startswith("search_result_")):
                    ev.append(os.path.join(base, name))
    return report, ev


def load_tasks(p: str) -> Dict[int, Dict[str, object]]:
    """idx -> {"id": task id, "rub": {dim: [criteria]}}.

    The run work dirs are named by task **id** (`task1+`, `task4+`, ...), not by idx, and raw
    jsonl line order is not idx order -- so the id is the only safe join key.
    """
    out: Dict[int, Dict[str, object]] = {}
    for line in open(p, encoding="utf-8"):
        if not line.strip():
            continue
        row = json.loads(line)
        idx = row.get("idx")
        if not isinstance(idx, int):
            continue
        rub = ((row.get("content") or {}).get("rubric")) or {}
        out[idx] = {"id": row.get("id") or "",
                    "rub": {d: list(rub.get(d) or []) for d in DIMS}}
    return out


def load_result(p: str) -> Dict[int, Dict[str, Dict[str, int]]]:
    out: Dict[int, Dict[str, Dict[str, int]]] = {}
    for line in open(p, encoding="utf-8"):
        if not line.strip():
            continue
        row = json.loads(line)
        idx, res = row.get("idx"), row.get("result") or {}
        if not isinstance(idx, int) or res.get("error"):
            continue
        out[idx] = res.get("scores") or {}
    return out


def analyse(runs_dir: str, result_path: str, tasks: Dict[int, Dict[str, object]],
            dims: Sequence[str], limit: int | None,
            idx_filter: Set[int] | None = None, evidence: str = "all") -> Dict[str, object]:
    scores = load_result(result_path)
    tally = {d: {"earned": 0, "earned_ungrounded": 0, "missed_ungrounded": 0,
                 "earned_grounded": 0, "ungrounded_written": 0} for d in dims}
    per_task = []
    idcs = sorted(set(scores) & set(tasks))
    if idx_filter:
        idcs = [i for i in idcs if i in idx_filter]
    if limit:
        idcs = idcs[:limit]
    for idx in idcs:
        tid = str(tasks[idx].get("id") or "")
        run_dir = os.path.join(runs_dir, tid) if tid else ""
        if not run_dir or not os.path.isdir(run_dir):
            continue
        report, ev = task_files(run_dir, evidence)
        if not report:
            continue
        rep_txt = read_text(report)
        ev_txt = "".join(read_text(p, 400_000) for p in ev)
        rset, eset = nums(rep_txt), nums(ev_txt)
        row = {"idx": idx, "id": tid, "report": os.path.relpath(report, runs_dir), "detail": {}}
        for dim in dims:
            crits = (tasks[idx]["rub"] or {}).get(dim) or []          # type: ignore[union-attr]
            cells = scores[idx].get(dim) or {}
            e = eu = mg = eg = 0
            ungrounded_written = 0
            for crit in crits:
                cell = cells.get(crit)
                if not cell:
                    continue
                sc = cell.get("score")
                toks = nums(crit)
                if not toks:
                    continue                       # only numeric criteria are load-bearing here
                in_rep = bool(toks & rset)
                in_ev = bool(toks & eset)
                if sc == 1:
                    e += 1
                    if in_ev:
                        eg += 1
                    else:
                        eu += 1
                elif not in_ev:
                    mg += 1
                if in_rep and not in_ev:
                    ungrounded_written += 1
            tally[dim]["earned"] += e
            tally[dim]["earned_grounded"] += eg
            tally[dim]["earned_ungrounded"] += eu
            tally[dim]["missed_ungrounded"] += mg
            tally[dim]["ungrounded_written"] += ungrounded_written
            row["detail"][dim] = {"earned": e, "earned_grounded": eg,
                                  "earned_ungrounded": eu, "missed_ungrounded": mg,
                                  "ungrounded_written": ungrounded_written}
        per_task.append(row)
    return {"runs": runs_dir, "result": result_path, "tally": tally, "per_task": per_task}


def show(label: str, a: Dict[str, object]) -> None:
    print(f"--- {label}  ({a['runs']})")
    t = a["tally"]                                     # type: ignore[index]
    for dim, c in t.items():                           # type: ignore[union-attr]
        e, eu, eg, mg = c["earned"], c["earned_ungrounded"], c["earned_grounded"], c["missed_ungrounded"]
        share = (eu / e) if e else 0.0
        print(f"    {dim:<13} earned={e:<5} of which ungrounded={eu:<4} ({share:6.1%})"
              f"  grounded={eg:<5}  missed&ungrounded={mg:<5}"
              f"  written-but-ungrounded={c['ungrounded_written']}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", action="append", required=True)
    ap.add_argument("--result", action="append", required=True)
    ap.add_argument("--label", action="append", default=[])
    ap.add_argument("--tasks", required=True)
    ap.add_argument("--dim", action="append", default=None)
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--idx", default=None,
                    help="comma-separated idx whitelist (use the shared set when comparing arms)")
    ap.add_argument("--evidence", choices=("notes", "bodies", "all"), default="all",
                    help="which store counts as 'the arm could have seen this value'; "
                         "'all' is nearly saturated, 'notes' is the discriminating setting")
    ap.add_argument("--json", default=None)
    args = ap.parse_args()
    dims = args.dim or list(DIMS)
    labels = args.label or [os.path.basename(os.path.dirname(r.rstrip("/"))) for r in args.runs]

    tasks = load_tasks(args.tasks)
    idx_filter = {int(x) for x in args.idx.split(",")} if args.idx else None
    results = [analyse(r, p, tasks, dims, args.limit, idx_filter, args.evidence)
               for r, p in zip(args.runs, args.result)]
    for lab, a in zip(labels, results):
        show(lab, a)
    if args.json:
        os.makedirs(os.path.dirname(args.json), exist_ok=True)
        json.dump({lab: a for lab, a in zip(labels, results)}, open(args.json, "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
        print(f"wrote {args.json}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
