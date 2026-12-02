#!/usr/bin/env python3
"""worklist_triage.py -- did the deterministic worklist even *contain* the claims we failed to assert?

The r5 arm handed the writer a deterministic tool (`report_generator---get_assertion_worklist`)
whose payload is a list of facts the arm already holds, under the instruction "each numbered item
must appear in the report as an explicit declarative sentence".  The arm still moved the score by
+0.0078 and its target cell ("prose carriage, span in the arm's own notes, judge score 0") moved
155 -> 154 criteria.  Two very different stories fit that null:

  extraction failure    the worklist never listed those claims
                        -> the claim extractor is the bottleneck; improve it.
  compliance failure    the worklist listed them and the report still only *mentions* them
                        -> the last mile needs deterministic enforcement (a gate that refuses to
                           finalise until each listed item has an asserting sentence), not another
                           prompt-level nudge.

This instrument separates the two by reading what the tool actually returned.  The runner streams
tool results into `ms_agent.log`, one wrapped line per payload line (90 chars + "..."), so the
worklist block is recoverable with its per-line prefix stripped.  Caveat: the log wrap means a
very long single line is only 90 chars long, so the strict test uses whole spans and the relaxed
test uses a 60%-of-tokens rule; both are reported.

*** CORRECTION (2026-11-24 23:5x) -- the headline number from THIS instrument is an artifact. ***
The 27.4% / 25.6% coverage it reports is measured on the LOG ECHO, not on the tool payload.  Two
independent checks killed that reading:

  1. Rebuilding the same worklist from the same notes with the same r5 extractor (`worklist_preflight.py`)
     gives 71.0% (target, strict) on the baseline 132-task corpus, and 36.0% on this arm's own six
     tasks (`triage_artifact.py`).  A 2.6x gap between "what the code produces" and "what the log shows"
     is the instrument, not the agent.
  2. The log source scores HIGHER than the rebuild everywhere (strict 61.9% vs 36.0% on the target cell)
     and nearly as high as the whole note corpus (56.3%) -- so the log echo is contaminated by the rest
     of the transcript (note text quoted elsewhere).  It is not a payload estimate.

  Consequence: "extraction failure" was the wrong verdict from the wrong evidence, and it is NOT what
  this instrument's number supports.  Use `triage_artifact.py` for the three-way comparison and quote
  the instrument + the strict/relaxed convention with any coverage number.  See RUNBOOK section 49.

Read-only, no judge, no credits.

Usage:
  worklist_triage.py --runs <runs_r5/ms_deepresearch_v2_r5> --tasks tasks_and_rubrics.jsonl \
      [--rows _analysis/results/criterion_layer_r5.json] [--json out.json]
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from collections import Counter, defaultdict
from typing import Dict, List, Optional, Tuple

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mention_context import contexts, strongest  # noqa: E402

_PREFIX = re.compile(r"^\[(?:INFO|WARNING|ERROR|DEBUG):[^\]]*\]\s*(?:\[[^\]]*\]\s*)?")
_JSONISH = re.compile(r'^\s*[{}\[\]]|"tool_name"|"tool_call_id"|"arguments"')
_TOKEN = re.compile(r"[0-9A-Za-z\u4e00-\u9fff]{4,}")
MAX_BLOCK = 400


def notes_of(work: str) -> List[str]:
    d = os.path.join(work, "evidence", "notes")
    if not os.path.isdir(d):
        return []
    return [os.path.join(d, n) for n in sorted(os.listdir(d)) if n.endswith(".md")]


def read_all(paths: List[str], cap_each: int = 200_000) -> str:
    parts = []
    for p in paths:
        try:
            with open(p, encoding="utf-8", errors="replace") as fh:
                parts.append(fh.read(cap_each))
        except OSError:
            pass
    return "\n".join(parts)


def worklist_text(log_path: str, marker: str) -> str:
    """Concatenate every worklist payload block found in the streamed log."""
    if not os.path.exists(log_path):
        return ""
    blocks: List[List[str]] = []
    cur: Optional[List[str]] = None
    with open(log_path, encoding="utf-8", errors="replace") as fh:
        for raw in fh:
            payload = _PREFIX.sub("", raw.rstrip("\n"))
            if marker in payload:
                if cur:
                    blocks.append(cur)
                cur = [payload]
                continue
            if cur is None:
                continue
            if _JSONISH.match(payload) or len(cur) >= MAX_BLOCK:
                blocks.append(cur)
                cur = None
                continue
            cur.append(payload)
    if cur:
        blocks.append(cur)
    joined = "\n".join("\n".join(b) for b in blocks)
    return joined


def hit(span: str, text: str) -> Tuple[bool, bool]:
    """(strict, relaxed) -- whole span present, or >=60% of its >=4-char tokens present."""
    if not text:
        return False, False
    strict = span in text
    toks = _TOKEN.findall(span)
    relaxed = bool(toks) and sum(1 for t in toks if t in text) / len(toks) >= 0.6
    return strict, relaxed


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser()
    ap.add_argument("--rows", default=os.path.join(here, "results", "criterion_layer_r5.json"))
    ap.add_argument("--runs", required=True)
    ap.add_argument("--tasks", required=True)
    ap.add_argument("--marker", default="ASSERTION WORKLIST")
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

    cache: Dict[int, Dict[str, str]] = {}
    stat: Dict[Tuple[int, str], Counter] = defaultdict(Counter)
    examples: Dict[str, List[str]] = defaultdict(list)
    per_row = []

    for r in rows:
        if r.get("layer") != "report":
            continue
        idx = int(r["idx"])
        spans = [s for s in (r.get("spans") or []) if s]
        if not spans:
            continue
        work = os.path.join(args.runs, idx2id.get(idx, ""))
        if idx not in cache:
            rep = ""
            for p in (os.path.join(work, "final_report.md"),
                      os.path.join(work, "reports", "report.md")):
                if os.path.exists(p):
                    rep = open(p, encoding="utf-8", errors="replace").read()
                    if rep:
                        break
            cache[idx] = {
                "report": rep,
                "notes": read_all(notes_of(work)),
                "worklist": worklist_text(os.path.join(work, "ms_agent.log"), args.marker),
            }
        c = cache[idx]
        if not c["report"]:
            continue
        carriage = None
        for sp in spans:
            k = strongest(contexts(c["report"], sp))
            if k:
                carriage = k
                break
        if not carriage:
            continue
        support = "notes" if any(sp in c["notes"] for sp in spans) else "other"
        score = int(r.get("score") or 0)
        strict = relaxed = False
        for sp in spans:
            s, rl = hit(sp, c["worklist"])
            strict = strict or s
            relaxed = relaxed or rl
        key = (score, support)
        stat[key][carriage] += 1
        stat[key][f"wl_strict_{carriage}"] += int(strict)
        stat[key][f"wl_relaxed_{carriage}"] += int(relaxed)
        tag = ("wl-hit" if strict else ("wl-tokens" if relaxed else "wl-miss"))
        if len(examples[tag]) < 8:
            examples[tag].append(f"idx {idx} [{carriage}] {spans[0][:70]}")
        per_row.append({"idx": idx, "score": score, "support": support, "carriage": carriage,
                        "strict": strict, "relaxed": relaxed, "span": spans[0][:120]})

    print(f"worklist triage  (runs={os.path.basename(args.runs)}, marker={args.marker!r})")
    for key in sorted(stat, key=lambda k: (-k[0], k[1])):
        score, support = key
        c = stat[key]
        total = sum(v for name, v in c.items() if not name.startswith("wl_"))
        if not total:
            continue
        print(f"  score {score:+d}  support={support:<6} n={total}")
        for carriage in ("prose", "bullet", "table", "heading"):
            n = c.get(carriage, 0)
            if not n:
                continue
            print(f"      {carriage:<8} n={n:<4} span in worklist: strict={c.get('wl_strict_' + carriage, 0):<4}"
                  f" ({c.get('wl_strict_' + carriage, 0) / n:5.1%})"
                  f"  relaxed={c.get('wl_relaxed_' + carriage, 0):<4}"
                  f" ({c.get('wl_relaxed_' + carriage, 0) / n:5.1%})")
    for tag in ("wl-hit", "wl-tokens", "wl-miss"):
        if examples.get(tag):
            print(f"  examples [{tag}]:")
            for e in examples[tag]:
                print(f"      {e}")

    if args.json:
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump({"stat": {f"{k[0]}|{k[1]}": dict(v) for k, v in stat.items()},
                       "rows": per_row}, fh, ensure_ascii=False, indent=1)
        print(f"wrote {args.json}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
