#!/usr/bin/env python3
"""worklist_coverage.py -- can a *generic* claim filter be good enough to be worth shipping?

`worklist_triage.py` showed the r5 arm's deterministic worklist (`get_assertion_worklist`) carried
only 27.4% of the note-borne claims whose criteria the writer left unasserted -- and 25.6% of the
criteria it *did* assert.  Same rate on both sides means the tool was not discriminating: it
enumerated note headers and first lines rather than claims.

Before spending credits on r6 ("deliver a claim list, then enforce assertion"), this instrument
prices the ceiling of that idea offline: for a handful of candidate generators, what share of the
target spans does the generated list contain, and how big is the list?

  target set    criteria with judge score 0, carried by prose, whose span IS in the arm's notes
                (the 155/439 compliance cell on r5; 346/3880 over the whole baseline)
  control set   criteria with judge score 1 whose span is in notes (the writer asserted these)

A generator is only interesting if it covers the target set at (near) the rate it covers the
control set AND stays small enough to be read.  No judge, no credits, read-only.

Usage:
  worklist_coverage.py --runs <run_dir> --tasks tasks_and_rubrics.jsonl \
      [--rows _analysis/results/criterion_layer_r5.json] [--json out.json]
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from collections import defaultdict
from typing import Dict, List, Tuple

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mention_context import contexts, strongest  # noqa: E402

_SENT = re.compile(r"(?<=[.!?。！？])\s+")
_CAP = re.compile(r"\b[A-Z][a-zA-Z]{2,}(?:\s+[A-Z][a-zA-Z]{2,})+\b")
_QUOTED = re.compile(r"[\"“”'‘’]([^\"“”'‘’]{3,60})[\"“”'‘’]")
_NUM = re.compile(r"\d")
_UNIT = re.compile(r"\d\s*(?:%|percent|million|billion|bn|tn|MW|GW|kWh|USD|EUR|RMB|\$|€|¥)", re.I)


def notes_of(work: str) -> List[str]:
    d = os.path.join(work, "evidence", "notes")
    if not os.path.isdir(d):
        return []
    return [os.path.join(d, n) for n in sorted(os.listdir(d)) if n.endswith(".md")]


def read_all(paths: List[str], cap_each: int = 200_000) -> str:
    out = []
    for p in paths:
        try:
            with open(p, encoding="utf-8", errors="replace") as fh:
                out.append(fh.read(cap_each))
        except OSError:
            pass
    return "\n".join(out)


def sentences(text: str) -> List[str]:
    flat = re.sub(r"\s+", " ", text)
    return [s.strip() for s in _SENT.split(flat) if len(s.strip()) >= 25]


def generators(sents: List[str]) -> Dict[str, str]:
    """name -> the list a generator would hand the writer (joined with newlines)."""
    return {
        "all_note_sentences": "\n".join(sents),
        "has_number": "\n".join(s for s in sents if _NUM.search(s)),
        "has_number_or_quote": "\n".join(s for s in sents if _NUM.search(s) or _QUOTED.search(s)),
        "has_number_or_named_entity": "\n".join(s for s in sents if _NUM.search(s) or _CAP.search(s)),
        "has_unit_or_quote": "\n".join(s for s in sents if _UNIT.search(s) or _QUOTED.search(s)),
    }


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser()
    ap.add_argument("--rows", default=os.path.join(here, "results", "criterion_layer_r5.json"))
    ap.add_argument("--runs", required=True)
    ap.add_argument("--tasks", required=True)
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

    cache: Dict[int, Dict[str, object]] = {}
    hits: Dict[str, Dict[str, int]] = defaultdict(lambda: defaultdict(int))
    sizes: Dict[str, List[int]] = defaultdict(list)

    for r in rows:
        if r.get("layer") != "report":
            continue
        spans = [s for s in (r.get("spans") or []) if s]
        if not spans:
            continue
        idx = int(r["idx"])
        work = os.path.join(args.runs, idx2id.get(idx, ""))
        if idx not in cache:
            rep = ""
            for p in (os.path.join(work, "final_report.md"),
                      os.path.join(work, "reports", "report.md")):
                if os.path.exists(p):
                    rep = open(p, encoding="utf-8", errors="replace").read()
                    if rep:
                        break
            notes = read_all(notes_of(work))
            if not notes or not rep:
                cache[idx] = {"texts": {}, "report": rep}
                continue
            sents = sentences(notes)
            gens = generators(sents)
            cache[idx] = {
                "report": rep,
                "texts": gens,
                "linecounts": {k: (v.count("\n") + 1 if v else 0) for k, v in gens.items()},
            }
            for k, v in cache[idx]["linecounts"].items():  # type: ignore[union-attr]
                sizes[k].append(v)
        c = cache[idx]
        if not c.get("texts"):
            continue
        if not any(sp in c["report"] for sp in spans):  # type: ignore[operator]
            continue
        carriage = None
        for sp in spans:
            carriage = strongest(contexts(c["report"], sp))  # type: ignore[arg-type]
            if carriage:
                break
        if carriage != "prose":
            continue
        if not any(sp in read_all(notes_of(work)) for sp in spans):
            continue
        score = int(r.get("score") or 0)
        bucket = "target_score_0" if score == 0 else ("control_score_1" if score == 1 else "other")
        hits[bucket]["n"] += 1
        for name, text in c["texts"].items():  # type: ignore[union-attr]
            if any(sp in text for sp in spans):
                hits[bucket][name] += 1

    print(f"generic worklist coverage  (runs={os.path.basename(args.runs)})")
    names = list(generators([""]).keys())
    for bucket in ("target_score_0", "control_score_1", "other"):
        n = hits[bucket]["n"]
        if not n:
            continue
        print(f"  {bucket}  n={n}")
        for name in names:
            h = hits[bucket][name]
            med = sorted(sizes[name])[len(sizes[name]) // 2] if sizes[name] else 0
            print(f"      {name:<28} covers {h:>4}/{n} ({h / n:5.1%})   median list size={med} lines")
    if args.json:
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump({"hits": {k: dict(v) for k, v in hits.items()},
                       "median_sizes": {k: (sorted(v)[len(v) // 2] if v else 0)
                                        for k, v in sizes.items()}}, fh, indent=1)
        print(f"wrote {args.json}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
