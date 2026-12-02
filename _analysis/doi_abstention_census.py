#!/usr/bin/env python3
"""DOI-anchored abstention census over a whole arm.

Question
--------
Of the *distinctive numeric* rubric criteria an arm failed to assert (score != 1),
how many had a source-bearing value already sitting in the corpus that arm had
fetched -- i.e. the value with a DOI within WINDOW characters of it?  And of
those, how many made it into the arm's own notes, or into its report?

Why this ruler and not words
----------------------------
"Was this abstention justified?" cannot be answered lexically: the refusal x
rubric co-location sweep is monotone in an arbitrary window parameter and thus
has no defensible operating point (see RUNBOOK section 55 / PLAYBOOK 7v).  A DOI
next to the value is an *identifier*, and identifiers are not a matter of degree.

Distinctiveness guard
---------------------
A claim such as "14" matches thousands of times in a corpus; its DOI co-location
rate says nothing about whether that specific value was sourced.  We keep only
claims shaped like measurements: a decimal point with >= 3 significant chars, or
an integer with >= 4 digits.  Four-digit years are kept but separately flagged,
because a rubric that names a year usually means that year's data.

Layers
------
bodies  everything the arm fetched (<work>/.ms_agent/web_search/**.md, or any
        bodies/*.md), i.e. what *could* have been persisted
notes   <work>/evidence/notes/*.md, i.e. what the writer actually receives
report  final_report.md / reports/report.md, i.e. what was published

Reading
-------
  missed & documented in bodies     -> the loss happened after retrieval
  ... & never in notes             -> the provenance/value was dropped in the
                                       retrieval -> notes handoff (agent pipeline)
  missed & in notes & not report   -> an assertion/authorisation problem
  earned control                   -> sanity check on the instrument

Usage
-----
  cd "$BT"
  "$PY" "$B/_analysis/doi_abstention_census.py" \
      --runs "$RES/runs_baseline/ms_deepresearch_v2_baseline" \
      --result result_ms_deepresearch_v2_baseline.jsonl \
      --tasks tasks_and_rubrics.jsonl --label baseline \
      --window 400 --workers 6 \
      --json "$B/_analysis/results/doi_abstention_census_baseline.json"
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

DOI_RE = re.compile(
    r"(?:https?://(?:dx\.)?doi\.org/|doi:\s*)?"
    r"(10\.\d{4,9}/[^\s\"'<>\\)\]|,;}]*)",
    re.I,
)
NUM_RE = re.compile(r"\d+(?:[.,]\d+)?")

DIMS = ("info_recall", "analysis", "presentation")
READ_CAP = 1_000_000
YEAR_RE = re.compile(r"^(?:19|20)\d{2}$")


def variants(tok: str) -> Tuple[str, ...]:
    """Spellings of the same number: the plain form and the thousands-grouped form.

    `claims_of` strips separators out of the rubric, so a criterion that writes
    "1,000" becomes "1000"; a corpus that writes "1,000" (or "Rs 10,000+ floor")
    would then never match by plain substring. Measured 2026-11-25: 35 of the 578
    baseline handoff candidates were exactly this false negative, which inflated
    the cell by +0.0090 and biased every `missed` / `in bodies` count the same way.
    """
    if "." in tok or len(tok) < 4:
        return (tok,)
    grouped = f"{int(tok):,}"
    return (tok, grouped) if grouped != tok else (tok,)

# layer -> (label, rank); "bodies" is the widest, "report" the narrowest
LAYERS = ("bodies", "notes", "report")


def read_text(path: str, cap: int = READ_CAP) -> str:
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as fh:
            return fh.read(cap)
    except OSError:
        return ""


def notes_of(work: str) -> List[str]:
    d = os.path.join(work, "evidence", "notes")
    if not os.path.isdir(d):
        return []
    out = [os.path.join(d, n) for n in sorted(os.listdir(d)) if n.endswith(".md")]
    return [p for p in out if os.path.getsize(p) > 0]


def bodies_of(work: str) -> List[str]:
    base = os.path.join(work, ".ms_agent", "web_search")
    if not os.path.isdir(base):
        base = work
    out: List[str] = []
    for root, _dirs, files in os.walk(base):
        for name in files:
            if not name.endswith(".md"):
                continue
            if os.sep + "bodies" + os.sep in root + os.sep or name.startswith("search_result_"):
                p = os.path.join(root, name)
                if os.path.getsize(p) > 0:
                    out.append(p)
    return out


def report_of(work: str) -> Optional[str]:
    for rel in (os.path.join("reports", "report.md"), "final_report.md"):
        p = os.path.join(work, rel)
        if os.path.isfile(p) and os.path.getsize(p) > 0:
            return p
    return None


def claims_of(criterion: str) -> List[str]:
    """Distinctive numeric claims inside one rubric criterion."""
    out: List[str] = []
    for m in NUM_RE.finditer(criterion):
        tok = m.group(0).replace(",", "")
        if tok.count(".") > 1:
            continue
        digits = re.sub(r"\D", "", tok)
        if "." in tok:
            if len(digits) < 3:
                continue
        else:
            if len(digits) < 4:
                continue
        if tok not in out:
            out.append(tok)
    return out


def scan_token(text: str, tok: str, doi_pos: Sequence[int], window: int) -> Tuple[int, int]:
    """(hits, hits_with_a_DOI_within_window) for one token in one document."""
    pat = re.compile("|".join(re.escape(v) for v in variants(tok)))
    hits = with_doi = 0
    for m in pat.finditer(text):
        hits += 1
        lo, hi = m.start() - window, m.start() + window
        for p in doi_pos:                      # doi_pos is sorted
            if p > hi:
                break
            if p >= lo:
                with_doi += 1
                break
    return hits, with_doi


def load_result(path: str) -> Dict[int, Dict[str, object]]:
    out: Dict[int, Dict[str, object]] = {}
    with open(path, "r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                o = json.loads(line)
            except json.JSONDecodeError:
                continue
            if o.get("error") or (o.get("result") or {}).get("error"):
                continue
            try:
                out[int(o["idx"])] = o["result"]["scores"]
            except (KeyError, TypeError, ValueError):
                continue
    return out


def load_tasks(path: str) -> Dict[int, Dict[str, object]]:
    out: Dict[int, Dict[str, object]] = {}
    with open(path, "r", encoding="utf-8") as fh:
        for i, line in enumerate(fh, 1):
            line = line.strip()
            if not line:
                continue
            o = json.loads(line)
            idx = int(o.get("idx") or i)
            content = o.get("content") or {}
            rub = content.get("rubric") or o.get("rubric") or {}
            if isinstance(rub, list):
                rub = {"info_recall": rub}
            out[idx] = {"id": str(o.get("id") or ""), "rub": rub}
    return out


def one_task(idx: int, tid: str, rub: Dict[str, object], scores: Dict[str, object],
             runs_dir: str, window: int) -> Optional[Dict[str, object]]:
    work = os.path.join(runs_dir, tid) if tid else ""
    if not work or not os.path.isdir(work):
        return None
    report = report_of(work)
    if not report:
        return None

    # claim -> list of (dim, criterion)
    owners: Dict[str, List[Tuple[str, str]]] = {}
    for dim in DIMS:
        crits = (rub or {}).get(dim) or []
        for crit in crits:
            if not isinstance(crit, str):
                continue
            for tok in claims_of(crit):
                owners.setdefault(tok, []).append((dim, crit))
    if not owners:
        return None
    claims = sorted(owners)

    # ---- report and notes: small, read once
    rep_txt = read_text(report, 4_000_000)
    rep_dois = [m.start() for m in DOI_RE.finditer(rep_txt)]
    note_txt = "".join(read_text(p, 400_000) for p in notes_of(work))
    note_dois = [m.start() for m in DOI_RE.finditer(note_txt)]

    # ---- bodies: streamed, one pass per file
    b_hits = {c: 0 for c in claims}
    b_doi = {c: 0 for c in claims}
    n_bodies = 0
    for p in bodies_of(work):
        text = read_text(p)
        if not text:
            continue
        n_bodies += 1
        positions = [m.start() for m in DOI_RE.finditer(text)]
        for c in claims:
            if any(v in text for v in variants(c)):   # cheap gate before the regex
                h, d = scan_token(text, c, positions, window)
                b_hits[c] += h
                b_doi[c] += d

    rows = []
    for c in claims:
        r_h, r_d = scan_token(rep_txt, c, rep_dois, window) if any(v in rep_txt for v in variants(c)) else (0, 0)
        n_h, n_d = scan_token(note_txt, c, note_dois, window) if any(v in note_txt for v in variants(c)) else (0, 0)
        for dim, crit in owners[c]:
            cell = ((scores or {}).get(dim) or {}).get(crit)
            if not cell:
                continue
            rows.append({
                "idx": idx,
                "claim": c,
                "dim": dim,
                "criterion": crit[:160],
                "score": cell.get("score"),
                "yearish": bool(YEAR_RE.match(c)),
                "bodies": [b_hits[c], b_doi[c]],
                "notes": [n_h, n_d],
                "report": [r_h, r_d],
            })
    if not rows:
        return None
    return {"idx": idx, "id": tid, "n_bodies": n_bodies, "rows": rows}


def tally(rows: Iterable[Dict[str, object]], tol: int = 0) -> Dict[str, int]:
    """tol > 0 drops year-like claims and claims with too many corpus hits."""
    out = {k: 0 for k in (
        "missed", "missed_bodies", "missed_bodies_no_notes", "missed_notes",
        "missed_notes_only", "missed_report", "earned", "earned_notes",
        "earned_bodies", "n_claims")}
    for r in rows:
        if tol and (r["yearish"] or r["bodies"][0] > tol):
            continue
        out["n_claims"] += 1
        in_bodies = r["bodies"][1] > 0
        in_notes = r["notes"][0] > 0
        in_report = r["report"][0] > 0
        if r["score"] == 1:
            out["earned"] += 1
            out["earned_notes"] += 1 if in_notes else 0
            out["earned_bodies"] += 1 if in_bodies else 0
        else:
            out["missed"] += 1
            out["missed_bodies"] += 1 if in_bodies else 0
            if in_bodies and not in_notes:
                out["missed_bodies_no_notes"] += 1
            out["missed_notes"] += 1 if in_notes else 0
            if in_notes and not in_report:
                out["missed_notes_only"] += 1
            out["missed_report"] += 1 if in_report else 0
    return out


def pct(a: int, b: int) -> str:
    return f"{a / b:6.1%}" if b else "   n/a"


def show(label: str, per_task: List[Dict[str, object]], runs: str) -> None:
    rows = [r for t in per_task for r in t["rows"]]        # type: ignore[index]
    print(f"--- {label}  ({runs})")
    print(f"    tasks={len(per_task)}  claim-criterion pairs={len(rows)}")
    for name, tol in (("all distinctive", 0), ("excl. years & common", 500)):
        t = tally(rows, tol=tol)
        print(f"    [{name:>20}] pairs={t['n_claims']}")
        print(f"        missed={t['missed']:<5} documented-in-bodies={t['missed_bodies']:<5}"
              f" ({pct(t['missed_bodies'], t['missed'])})"
              f"  ...never-in-notes={t['missed_bodies_no_notes']:<5}"
              f" ({pct(t['missed_bodies_no_notes'], t['missed_bodies'])})")
        print(f"        missed-in-notes={t['missed_notes']:<5}"
              f" ({pct(t['missed_notes'], t['missed'])})"
              f"  ...in-notes-not-report={t['missed_notes_only']:<5}"
              f"  missed-already-in-report={t['missed_report']}")
        print(f"        earned(control)={t['earned']:<5} with-notes={t['earned_notes']:<5}"
              f" ({pct(t['earned_notes'], t['earned'])})"
              f"  with-bodies={t['earned_bodies']}")
    print("    top missed-but-documented pairs:")
    hot = [r for r in rows if r["score"] != 1 and r["bodies"][1] > 0 and r["bodies"][0] <= 500]
    for r in hot[:8]:
        print(f"        idx{r.get('idx','?'):<4} {r['dim']:<13} {r['claim']:<10}"
              f" bodies={r['bodies']} notes={r['notes']} report={r['report']}"
              f"  {r['criterion'][:60]!r}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", required=True)
    ap.add_argument("--result", required=True)
    ap.add_argument("--tasks", required=True)
    ap.add_argument("--label", default="arm")
    ap.add_argument("--window", type=int, default=400)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--json", dest="json_out")
    args = ap.parse_args()

    tasks = load_tasks(args.tasks)
    scores = load_result(args.result)
    idcs = sorted(set(scores) & set(tasks))
    if args.limit:
        idcs = idcs[:args.limit]
    print(f"{args.label}: {len(idcs)} judged tasks with reports in {args.runs}")

    out: List[Dict[str, object]] = []
    with ThreadPoolExecutor(max_workers=max(1, args.workers)) as ex:
        futs = [ex.submit(one_task, i, str(tasks[i]["id"]), tasks[i]["rub"],  # type: ignore[arg-type]
                          scores[i], args.runs, args.window) for i in idcs]
        for f in futs:
            r = f.result()
            if r:
                out.append(r)
    out.sort(key=lambda t: t["idx"])                       # type: ignore[index]
    show(args.label, out, args.runs)
    if args.json_out:
        with open(args.json_out, "w", encoding="utf-8") as fh:
            json.dump({"label": args.label, "runs": args.runs, "result": args.result,
                       "window": args.window, "per_task": out}, fh, ensure_ascii=False)
        print(f"wrote {args.json_out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
