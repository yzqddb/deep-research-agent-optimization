#!/usr/bin/env python3
"""assertion_gap_source.py -- whose failure is the "delivered but not asserted" gap?

`criterion_layer_score.py` shows that 824 baseline criteria (21.2% of all quote-bearing criteria) had
their quoted span inside the report yet scored 0, and the judge's reasons say 45-80% of the time the
report "mentions X but does not state Y". Two very different causes fit that description:

  (a) the *writer* dropped a proposition it had -- the note contains the claim, the report does not
      assert it; or
  (b) the *evidence* never carried the proposition -- the note is topic-level, so the writer could not
      have asserted it no matter how hard it tried.

This script decides that with a judge-free proxy. For each report-layer criterion it removes the
quoted spans (which are trivially in the report by construction) and measures how much of the
criterion's *remaining* content vocabulary is present in

  * the report (what the writer wrote), and
  * the notes   (what the writer was given).

Run it on report-layer zeros and on report-layer ones: the ones are the control that says "the metric
does detect an asserted proposition". If zeros and ones have similar note containment but very
different report containment, the gap is (a) writing. If zeros have low note containment too, the gap
is (b) note granularity, and no report-side prompt can fix it.

Usage:
  assertion_gap_source.py --layers-report _analysis/results/criterion_layer_baseline.json \
      --runs $RES/runs_baseline/ms_deepresearch_v2_baseline [--limit N] [--json OUT]
"""
from __future__ import annotations

import argparse
import json
import os
import re
from collections import Counter
from multiprocessing import Pool
from typing import Dict, List, Sequence, Tuple

# --- tokenisation -------------------------------------------------------------------------------

_ASCII = re.compile(r"[a-z0-9][a-z0-9\-']+")
_CJK = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\u3040-\u30ff\uac00-\ud7af]+")
_STOP = set("""the a an and or of to in for on with by as at is are was were be been being that this
these those it its from not no than then so such which who whom whose what when where how all any
both each few more most other some can could may might must shall should will would do does did
doing have has had having into over under about after before between during through above below up
down out off again further once here there also very s t don now""".split())
# Chinese function words that survive bigramming and would inflate containment
_ZH_STOP_BIGRAMS = {"的的", "了了"}


def tokens(text: str) -> Counter:
    """Content tokens: ASCII words >=3 chars (minus stopwords) + consecutive-char bigrams for CJK."""
    out: Counter = Counter()
    for w in _ASCII.findall(text.lower()):
        if len(w) >= 3 and w not in _STOP:
            out[w] += 1
    for run in _CJK.findall(text):
        for i in range(len(run) - 1):
            bg = run[i:i + 2]
            if bg not in _ZH_STOP_BIGRAMS:
                out[bg] += 1
    return out


# --- file access --------------------------------------------------------------------------------

def read_text(path: str, cap: int = 4_000_000) -> str:
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as fh:
            return fh.read(cap)
    except OSError:
        return ""


def report_file(run_dir: str) -> str:
    for name in ("final_report.md", "report.md", "reports/report.md"):
        p = os.path.join(run_dir, name)
        if os.path.isfile(p) and os.path.getsize(p) > 0:
            return p
    return ""


def notes_text(run_dir: str) -> str:
    d = os.path.join(run_dir, "evidence", "notes")
    if not os.path.isdir(d):
        return ""
    parts: List[str] = []
    for name in sorted(os.listdir(d)):
        if name.endswith(".md"):
            parts.append(read_text(os.path.join(d, name)))
    return "\n".join(parts)


# --- measurement --------------------------------------------------------------------------------

def containment(need: Counter, hay: Counter) -> Tuple[float, int, int]:
    """Share of distinct needed tokens present in the haystack, plus (present, needed)."""
    if not need:
        return 0.0, 0, 0
    need_set = set(need)
    present = sum(1 for t in need_set if t in hay)
    return present / len(need_set), present, len(need_set)


def score_row(job) -> Dict[str, object]:
    row, report_tok, notes_tok, min_tokens = job
    crit: str = row["criterion"]
    spans: Sequence[str] = row.get("spans") or []
    # Remove the quoted spans: on report-layer criteria they are inside the report by construction,
    # so leaving them in would make every criterion look "present" and destroy the measurement.
    body = crit
    for s in spans:
        body = body.replace(s, " ")
    need = tokens(body)
    if sum(need.values()) < min_tokens:
        return {}
    c_rep, p_rep, n_need = containment(need, report_tok)
    c_not, p_not, _ = containment(need, notes_tok)
    return {"idx": row["idx"], "task_id": row.get("task_id"), "score": row["score"],
            "layer": row["layer"], "n_need": n_need, "need_tokens": sum(need.values()),
            "report_containment": round(c_rep, 4), "notes_containment": round(c_not, 4),
            "in_report": p_rep, "in_notes": p_not,
            "criterion": crit[:200]}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--layers-report", required=True, help="criterion_layer_*.json from criterion_layer_score.py")
    ap.add_argument("--runs", required=True, help="runs dir for the arm the layer report belongs to")
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--min-tokens", type=int, default=3,
                    help="skip criteria whose span-stripped body has fewer content tokens")
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--json", default="_analysis/results/assertion_gap_source.json")
    args = ap.parse_args()

    rows = json.load(open(args.layers_report, encoding="utf-8"))["rows"]
    rows = [r for r in rows if r.get("layer") == "report"]
    if args.limit:
        rows = rows[:args.limit]
    # Index the writers' inputs once per task.
    cache: Dict[str, Tuple[Counter, Counter]] = {}
    for r in rows:
        tid = str(r.get("task_id") or "")
        if tid and tid not in cache:
            d = os.path.join(args.runs, tid)
            cache[tid] = (tokens(read_text(report_file(d))), tokens(notes_text(d)))
    jobs = []
    for r in rows:
        tid = str(r.get("task_id") or "")
        if tid in cache:
            rep, not_ = cache[tid]
            jobs.append((r, rep, not_, args.min_tokens))
    print(f"report-layer criteria: {len(rows)}  tasks with workdirs: {len(cache)}  scorable: {len(jobs)}")
    with Pool(args.workers) as pool:
        out = [x for x in pool.map(score_row, jobs, chunksize=8) if x]
    print(f"scored (body >= {args.min_tokens} content tokens): {len(out)}")
    if not out:
        print("nothing scored -- the instrument is measuring itself, fix that first")
        return 1
    for sc in (0, 1):
        sel = [o for o in out if o["score"] == sc]
        if not sel:
            continue
        for thr in (0.6, 0.8):
            nr = sum(1 for o in sel if o["notes_containment"] >= thr)
            rr = sum(1 for o in sel if o["report_containment"] >= thr)
            print(f"  score={sc} n={len(sel):<4} containment>={thr}:  in notes {nr:>4} ({nr/len(sel):5.1%})"
                  f"   in report {rr:>4} ({rr/len(sel):5.1%})")
        mr = sum(o["report_containment"] for o in sel) / len(sel)
        mn = sum(o["notes_containment"] for o in sel) / len(sel)
        print(f"  score={sc} n={len(sel):<4} mean containment: report {mr:.3f}   notes {mn:.3f}")
    zeros = [o for o in out if o["score"] == 0]
    if zeros:
        # the decisive split: notes DO carry the proposition, but the report does not state it
        writer = [o for o in zeros if o["notes_containment"] >= 0.8 and o["report_containment"] < 0.6]
        evid = [o for o in zeros if o["notes_containment"] < 0.6]
        print(f"\n  zero-criteria split: writer-side {len(writer)} ({len(writer)/len(zeros):.1%})"
              f"   evidence-side {len(evid)} ({len(evid)/len(zeros):.1%})"
              f"   neither/other {len(zeros)-len(writer)-len(evid)}")
    json.dump({"runs": args.runs, "rows": out}, open(args.json, "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("wrote", args.json)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
