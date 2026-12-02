#!/usr/bin/env python3
"""assertion_guard_probe.py -- build and validate a deterministic assertiveness guard.

Round-11 finding: the largest recoverable mass in the score map is the 824 baseline criteria (21.2% of
all quote-bearing criteria) whose quoted span IS in the report and which still scored 0. The judge's
reasons say, in 81.5% of those cases, "it mentions X but does not state Y". Coverage-shaped fixes are
exhausted, so the next intervention (R4) must check *assertion* rather than presence -- and a guard we
intend to run inside the agent has to be validated offline first, or R4 spends credits on a rule that
either fires on everything or discriminates nothing.

This script is that validation. For every report-layer criterion it looks at the report sentences that
contain at least one of the criterion's quoted spans, keeps those that also share content vocabulary
with the rest of the criterion (so the sentence is about the same proposition, not an incidental
mention), and asks whether any of them is *declarative* (copula / quantity / causal marker) and
*unhedged* (no 可能/或许/尚不清楚/may/might/unclear/...). The criterion is then "asserted" or not.

Read it as a classifier: report-layer ones are the positive control. A guard worth shipping must mark
most ones as asserted and a good share of zeros as unasserted.

Usage:
  assertion_guard_probe.py --layers-report _analysis/results/criterion_layer_baseline.json \
      --runs $RES/runs_baseline/ms_deepresearch_v2_baseline [--json OUT] [--show N]
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from collections import Counter
from multiprocessing import Pool
from typing import Dict, List, Sequence, Tuple

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from name_loss_trace import span_key  # noqa: E402  (same normalisation as the delivery instrument)

_SENT = re.compile(r"[^\n。！？!?；;]+")
_ASCII = re.compile(r"[a-z0-9][a-z0-9\-']+")
_CJK = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\u3040-\u30ff\uac00-\ud7af]+")
_STOP = set("""the a an and or of to in for on with by as at is are was were be been being that this
these those it its from not no than then so such which who whom whose what when where how all any
both each few more most other some can could may might must shall should will would do does did
doing have has had having into over under about after before between during through above below up
down out off again further once here there also very s t don now""".split())

# "the report does not commit to anything" markers
_HEDGE = re.compile(
    r"可能|或许|也许|大概|尚不清楚|尚不明确|尚待|有待|是否|不确定|难以判断|存在争议|据说|据称|"
    r"\bmay\b|\bmight\b|\bcould\b|\bpossibly\b|\bperhaps\b|\bunclear\b|\bunclear whether\b|"
    r"\bremains? to be seen\b|\bpotentially\b|\bpresumably\b|\ballegedly\b|\breportedly\b|\buncertain\b",
    re.I)

# "the report commits to a proposition" markers
_DECL = re.compile(
    r"是|为|属于|达到|占到|占比|始于|源于|起于|由于|因为|导致|使得|造成|推动|促成|包括|涵盖|共计|合计|"
    r"约为|超过|低于|高于|增至|降至|首次|确立|取代|改为|转为|延续|规定|要求|"
    r"\bis\b|\bare\b|\bwas\b|\bwere\b|\bamounted to\b|\baccounted for\b|\boriginated\b|\bstemmed from\b|"
    r"\bled to\b|\bresulted in\b|\bcaused\b|\bincluded\b|\bcomprised\b|\btotall?ed\b|\breached\b|"
    r"\bexceeded\b|\bfell to\b|\brose to\b|\breplaced\b|\bmandated\b|\brequired\b",
    re.I)


def tokens(text: str) -> Counter:
    out: Counter = Counter()
    for w in _ASCII.findall(text.lower()):
        if len(w) >= 3 and w not in _STOP:
            out[w] += 1
    for run in _CJK.findall(text):
        for i in range(len(run) - 1):
            out[run[i:i + 2]] += 1
    return out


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


def evaluate(row: Dict[str, object], sents: List[str], sents_tok: List[Counter],
             min_share: float) -> Dict[str, object]:
    spans: Sequence[str] = row.get("spans") or []
    body = row["criterion"]
    for s in spans:
        body = body.replace(s, " ")
    need = set(tokens(body))
    # Match on the same normalisation the delivery instrument uses (name_loss_trace.span_key), because
    # the report routinely wraps a span in markdown emphasis or quotes: raw substring matching misses
    # those and reports "no span-bearing sentence" for criteria that provably contain the span.
    keyed = [(span_key(s), span_key(s) != "") for s in spans if s]
    hits = []
    for sent, stok in zip(sents, sents_tok):
        skey = span_key(sent)
        if not any(ok and k in skey for k, ok in keyed):
            continue
        # the sentence must also be about the same proposition: share vocabulary with the criterion
        shared = sum(1 for t in need if t in stok)
        share = (shared / len(need)) if need else 0.0
        if need and share < min_share:
            continue
        hits.append((sent, share, bool(_DECL.search(sent)), bool(_HEDGE.search(sent))))
    asserted = any(d and not h for _, _, d, h in hits)
    return {"idx": row["idx"], "task_id": row.get("task_id"), "score": row["score"],
            "n_sents": len(hits), "asserted": asserted,
            "declared_hedged": sum(1 for _, _, d, h in hits if d and h),
            "declared_clean": sum(1 for _, _, d, h in hits if d and not h),
            "mention_only": sum(1 for _, _, d, _ in hits if not d),
            "best": sorted(hits, key=lambda x: -x[1])[:1]}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--layers-report", required=True)
    ap.add_argument("--runs", required=True)
    ap.add_argument("--min-share", type=float, default=0.15,
                    help="min share of the criterion's body vocabulary a candidate sentence must share")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--json", default="_analysis/results/assertion_guard_probe.json")
    ap.add_argument("--show", type=int, default=0, help="print N example sentences per class")
    args = ap.parse_args()

    rows = [r for r in json.load(open(args.layers_report, encoding="utf-8"))["rows"]
            if r.get("layer") == "report"]
    cache: Dict[str, Tuple[List[str], List[Counter]]] = {}
    for r in rows:
        tid = str(r.get("task_id") or "")
        if tid and tid not in cache:
            txt = read_text(report_file(os.path.join(args.runs, tid)))
            sents = [s.strip() for s in _SENT.findall(txt) if len(s.strip()) >= 8]
            cache[tid] = (sents, [tokens(s) for s in sents])
    jobs = [(r, *cache[str(r.get("task_id") or "")]) for r in rows
            if str(r.get("task_id") or "") in cache]
    print(f"report-layer criteria {len(rows)}   tasks with reports {len(cache)}   scorable {len(jobs)}")
    with Pool(args.workers) as pool:
        out = [pool.apply(evaluate, (r, s, st, args.min_share)) for r, s, st in jobs] \
            if args.workers <= 1 else pool.starmap(evaluate, [(r, s, st, args.min_share) for r, s, st in jobs])
    for sc in (1, 0):
        sel = [o for o in out if o["score"] == sc]
        if not sel:
            continue
        asrt = sum(1 for o in sel if o["asserted"])
        nosent = sum(1 for o in sel if o["n_sents"] == 0)
        print(f"  score={sc} n={len(sel):<4}  guard says asserted {asrt:>4} ({asrt/len(sel):5.1%})"
              f"   no span-bearing sentence {nosent:>3}   mean candidate sentences "
              f"{sum(o['n_sents'] for o in sel)/len(sel):.2f}")
    tp = sum(1 for o in out if o["score"] == 1 and o["asserted"])
    fp = sum(1 for o in out if o["score"] == 0 and o["asserted"])
    n1 = sum(1 for o in out if o["score"] == 1)
    n0 = sum(1 for o in out if o["score"] == 0)
    if n1 and n0:
        print(f"\n  positive control (score=1) marked asserted: {tp/n1:.1%}")
        print(f"  false-positive rate (score=0 marked asserted): {fp/n0:.1%}")
        print(f"  recall of the unasserted class: {(n0-fp)/n0:.1%}"
              f"  -> a guard firing on {fp/n0:.1%} of already-good criteria is the cost side")
    if args.show:
        for sc in (0, 1):
            sel = [o for o in out if o["score"] == sc and ((not o["asserted"]) if sc == 0 else o["asserted"])]
            print(f"\n  --- examples score={sc} ---")
            for o in sel[:args.show]:
                sent = o["best"][0][0] if o["best"] else ""
                print(f"   [{o['idx']} {o['task_id']}] asserted={o['asserted']} hedged={o['declared_hedged']}"
                      f" clean={o['declared_clean']} mention={o['mention_only']}\n      sent: {sent[:180]}")
    json.dump({"rows": out}, open(args.json, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("\nwrote", args.json)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
