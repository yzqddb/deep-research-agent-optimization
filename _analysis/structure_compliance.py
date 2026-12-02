#!/usr/bin/env python3
"""structure_compliance.py - do the reports deliver the structure the task states?

Motivation (2026-11-19, PLAYBOOK 7o-ter).  The per-criterion cross-family join
showed that the field's advantage over ms-agent is concentrated where the
requirement is *explicitly* stated in the task: 45 presentation criteria and 107
info_recall criteria are satisfied by >=5/7 third-party systems and missed by us,
and they read like specifications -- "must be divided into three main sections
with clear headings", "the table must include three columns: 'Policy Name',
'Issuing Body', 'Level'", "include Yang et al. 2012".

This instrument asks the prescriptive version of that question, with no judge and
no rubric: take the quoted literals that the task statement demands in a
*structural* context (section / table / column / row / heading), and check
whether each arm's report contains them.  A literal the field delivers and we do
not is a fix target with an existence proof.

Usage
  python3 _analysis/structure_compliance.py --tasks <tasks.jsonl> \
      --add-arm ms-baseline=<dir> --add-arm gpt-o3=<dir> [--json out.json]
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import cross_family_spans as C  # noqa: E402  (norm / load_dir / read_report)
from name_loss_trace import load_tasks  # noqa: E402

# Structural context: the sentence must be telling the report how to be shaped.
KEYWORDS = re.compile(
    r"section|part|table|column|row|heading|subsection|divided|structure|"
    r"consists?\s+of|comprise|organized|formatted|layout|"
    r"部分|章节|表格|表|列|行|标题|结构|分为|组成|包含|列出|组织",
    re.I,
)
# Quoted literals, both ASCII and CJK quotes.
QUOTED = re.compile(r"[\"\u201c]([^\"\u201c\u201d]{2,80})[\"\u201d]|['\u2018]([^'\u2018\u2019]{2,80})['\u2019]")
SENT_SPLIT = re.compile(r"(?<=[.;\u3002\uff1b])\s+|\n+")


def sentence_literals(text: str) -> List[str]:
    """Quoted literals that appear in a structural sentence of the task text."""
    out: List[str] = []
    for sent in SENT_SPLIT.split(text or ""):
        if not KEYWORDS.search(sent):
            continue
        for m in QUOTED.finditer(sent):
            lit = (m.group(1) or m.group(2) or "").strip()
            if len(lit) >= 2:
                out.append(lit)
    # de-dup, keep order
    seen = set()
    uniq = []
    for x in out:
        k = x.lower()
        if k in seen:
            continue
        seen.add(k)
        uniq.append(x)
    return uniq


def task_texts(path: str) -> Dict[int, str]:
    """idx -> task statement (content.task), using the same id->idx map as elsewhere."""
    idx_of = {}
    for idx, t in load_tasks(path).items():
        tid = str(t.get("id") or "")
        if tid:
            idx_of[tid] = idx
    out: Dict[int, str] = {}
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            idx = row.get("idx")
            if idx is None:
                idx = idx_of.get(str(row.get("id") or ""))
            content = row.get("content")
            if isinstance(content, str):
                try:
                    content = json.loads(content)
                except Exception:
                    content = None
            task = (content or {}).get("task") if isinstance(content, dict) else None
            if idx is not None and task:
                out[int(idx)] = task
    return out


def measure(arms: Dict[str, Dict[int, str]], texts: Dict[int, str]) -> Dict[str, object]:
    reqs: Dict[int, List[str]] = {i: sentence_literals(t) for i, t in texts.items()}
    total = sum(len(v) for v in reqs.values())
    res: Dict[str, object] = {"required_literals": total, "tasks": len(texts), "arms": {}}
    for name, reps in arms.items():
        have = miss = 0
        per_task = {}
        for idx, lits in reqs.items():
            rep = reps.get(idx)
            if rep is None:
                continue
            rn = C.norm(rep)
            got = [l for l in lits if C.norm(l) in rn]
            have += len(got)
            miss += len(lits) - len(got)
            per_task[idx] = {"required": len(lits), "delivered": len(got)}
        seen = have + miss
        res["arms"][name] = {
            "delivered": have,
            "seen": seen,
            "rate": (have / seen) if seen else 0.0,
            "per_task": per_task,
        }
    return res


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tasks", required=True)
    ap.add_argument("--add-arm", action="append", default=[], metavar="LABEL=DIR",
                    help="report directory; repeatable")
    ap.add_argument("--json")
    args = ap.parse_args()

    texts = task_texts(args.tasks)
    arms: Dict[str, Dict[int, str]] = {}
    for spec in args.add_arm:
        label, _, d = spec.partition("=")
        if not d:
            print(f"[fail] --add-arm needs LABEL=DIR, got {spec!r}")
            return 2
        arms[label] = C.load_dir(d)
        print(f"[arm] {label:<18} {len(arms[label]):>4} reports  from {d}")

    if not texts:
        print("[fail] no task statements read -> instrument failure, not a finding")
        return 3
    res = measure(arms, texts)
    print(f"\nrequired structural literals: {res['required_literals']} "
          f"across {res['tasks']} tasks")
    if not res["required_literals"]:
        print("[fail] zero required literals -> check the extractor, not the arms")
        return 3
    print(f"\n{'arm':<20}{'reports':>8}{'delivered':>11}{'rate':>8}")
    for name, a in res["arms"].items():
        print(f"{name:<20}{len(a['per_task']):>8}{a['delivered']:>11}{a['rate']:>8.1%}")
    if args.json:
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump(res, fh, ensure_ascii=False, indent=1)
        print(f"\nwrote {args.json}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
