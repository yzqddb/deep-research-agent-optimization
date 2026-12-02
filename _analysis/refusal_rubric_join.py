#!/usr/bin/env python3
"""refusal_rubric_join.py - split every refusal into "the task's rubric asked for it"
vs "the arm volunteered a non-answer to something the rubric never asked".

Why this exists
---------------
`refusal_census.py` counts refusal tokens.  That count went 1.11 -> 7.87 per task
between baseline and r1pre, and `r(delta_refusals, lost_criteria) = +0.7508` on the
shared 15 idx -- but that correlation is carried by ONE task (`idx 9` / `task4+`),
where the arm abstained on table values the rubric *did* ask for.  The other
inflation example (`pf` on idx 116 / `task45+`, 0 -> 10 refusals) is the opposite:
the rubric for idx 116 has 56 criteria and **none** mentions exegesis (`exeges` 0),
and the report explicitly records *"The verification status: NOT FOUND - Ten targeted
searches conducted in November 2026 found no independent peer-reviewed or accessible
scholarly ..."*.  Counting those ten the same way as idx 9's abstentions mixes two
opposite behaviours: one loses points, the other is exactly what we asked for.

So: join each refusal OCCURRENCE to the rubric of its own task and report both the
total and the in-rubric subset.  Never quote a bare refusal delta again.

Method (deliberately lexical, and stated as such)
- tokenise(latin words, CJK bigrams) over rubric criteria of the task
- drop tokens whose task-level document frequency > --max-df (default 5 of 132) so
  rubric boilerplate ("clearly", "state", "explain", "at least") cannot match
- a refusal occurrence is `in_rubric` when its +/-`--window` char context shares at
  least one surviving token with that task's rubric, else `off_rubric`
- report per arm: total, in_rubric, off_rubric, in_rubric share, and (with
  --examples) the matched spans so the classification can be eyeballed

This is a *lexical* classifier: it under-counts (a refusal can be about a rubric
item in other words) and it is reported as a floor, not as truth.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from collections import Counter, defaultdict
from typing import Dict, List, Optional, Sequence, Set, Tuple

# Census alternation, VERBATIM -- counts stay comparable to the documented
# 146 (baseline 132 tasks) / 121 (r1pre 15) / 25 (pf 5).
ZH = "未核验|未找到|未获取|无法核验|无法获取|待核实|未能获取|不填"
EN = (r"to be verified|unverif|not found|insufficient|"
      r"could not (?:be )?(?:verify|find|obtain)|unable to (?:verify|find|obtain)")
# Broader alternation, measured on the baseline corpus (132 reports, 279 total):
#   ZH 71 | to be verified 1 | unverif\w* 34 | not found 3 | insufficient 37
#   | could not X 12 | not available/disclosed 120 | no data 1
# The census set is exactly 71+1+34+3+37 = 146; the extra 133 is what the two
# added families buy, and 120 of it is bare "not available" -- a data-availability
# statement, not an abstention.  Do not switch to BROAD without saying so.
BROAD = (r"could not (?:be )?(?:verify|verified|find|found|obtain|obtained)|"
         r"unable to (?:verify|find|obtain)|not (?:available|disclosed)|no data")


def build_re(broad: bool) -> "re.Pattern[str]":
    body = f"(?:{ZH})|(?:{EN})" + (f"|(?:{BROAD})" if broad else "")
    return re.compile(body, re.IGNORECASE)

LAT = re.compile(r"[a-z][a-z0-9'-]{2,}")
CJK = re.compile(r"[\u4e00-\u9fff]{2,}")


def tokens(text: str) -> Set[str]:
    out: Set[str] = set()
    low = text.lower()
    for m in LAT.finditer(low):
        out.add(m.group(0))
    for m in CJK.finditer(text):
        s = m.group(0)
        for i in range(len(s) - 1):
            out.add(s[i:i + 2])
    return out


def load_tasks(path: str) -> Dict[int, Dict[str, object]]:
    out: Dict[int, Dict[str, object]] = {}
    with open(path, encoding="utf-8") as f:
        for lineno, ln in enumerate(f, 1):
            ln = ln.strip()
            if not ln:
                continue
            o = json.loads(ln)
            idx = int(o.get("idx") or lineno)
            rub = ((o.get("content") or {}).get("rubric")) or {}
            crit: List[str] = []
            if isinstance(rub, dict):
                for v in rub.values():
                    if isinstance(v, list):
                        crit.extend(str(x) for x in v)
            elif isinstance(rub, list):
                crit.extend(str(x) for x in rub)
            out[idx] = {"id": o.get("id") or "", "lang": o.get("language") or "",
                        "criteria": crit, "tokens": tokens(" \n ".join(crit))}
    return out


def distinctive(tasks: Dict[int, Dict[str, object]], max_df: int) -> Dict[int, Set[str]]:
    df: Counter = Counter()
    for t in tasks.values():
        for tok in t["tokens"]:                       # type: ignore[union-attr]
            df[tok] += 1
    keep: Dict[int, Set[str]] = {}
    for idx, t in tasks.items():
        keep[idx] = {tok for tok in t["tokens"] if df[tok] <= max_df}   # type: ignore[union-attr]
    return keep


def report_files(arm_dir: str) -> Dict[int, str]:
    """<dir>/<model>/idx-N.md or <dir>/idx-N.md."""
    found: Dict[int, str] = {}
    for root, _dirs, files in os.walk(arm_dir):
        if os.path.basename(root).startswith("_backup"):
            continue
        for name in files:
            m = re.fullmatch(r"idx-(\d+)\.md", name)
            if m:
                found[int(m.group(1))] = os.path.join(root, name)
    return found


def scan(arm_dir: str, tasks: Dict[int, Dict[str, object]],
         keep: Dict[int, Set[str]], window: int,
         rx: "re.Pattern[str]") -> Dict[str, object]:
    files = report_files(arm_dir)
    tot = in_rub = off_rub = no_tok = 0
    per_task: Dict[int, Dict[str, int]] = {}
    examples: List[Dict[str, object]] = []
    for idx, path in sorted(files.items()):
        kn = keep.get(idx) or set()
        try:
            text = open(path, encoding="utf-8", errors="ignore").read()
        except OSError:
            continue
        c = {"refusals": 0, "in_rubric": 0, "off_rubric": 0}
        for m in rx.finditer(text):
            c["refusals"] += 1
            tot += 1
            if not kn:
                no_tok += 1
                continue
            lo = max(0, m.start() - window)
            hi = min(len(text), m.end() + window)
            ctx = text[lo:hi]
            hit = tokens(ctx) & kn
            if hit:
                in_rub += 1
                c["in_rubric"] += 1
                cls, shared = "in_rubric", sorted(hit)[:6]
            else:
                off_rub += 1
                c["off_rubric"] += 1
                cls, shared = "off_rubric", []
            if len(examples) < 400:
                examples.append({"idx": idx, "match": m.group(0), "cls": cls,
                                 "shared": shared, "context": re.sub(r"\s+", " ", ctx).strip()[:320]})
        if c["refusals"]:
            per_task[idx] = c
    return {"arm_dir": arm_dir, "files": len(files), "refusals": tot,
            "in_rubric": in_rub, "off_rubric": off_rub, "task_without_tokens": no_tok,
            "in_rubric_share": (in_rub / tot) if tot else 0.0,
            "per_task": per_task, "examples": examples}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", action="append", required=True,
                    metavar="LABEL=DIR", help="report dir; repeatable")
    ap.add_argument("--tasks", required=True)
    ap.add_argument("--window", type=int, default=200)
    ap.add_argument("--broad", action="store_true",
                    help="add the measured-but-broader alternation "
                         "(could not be found/obtained, not available, no data); "
                         "inflates baseline counts 146 -> 279, so declare it")
    ap.add_argument("--max-df", type=int, default=5,
                    help="drop rubric tokens appearing in more than this many tasks")
    ap.add_argument("--examples", type=int, default=0,
                    help="print N in-rubric and N off-rubric examples per arm")
    ap.add_argument("--json", dest="json_out")
    a = ap.parse_args()

    tasks = load_tasks(a.tasks)
    keep = distinctive(tasks, a.max_df)
    rx = build_re(a.broad)
    print(f"tasks: {len(tasks)}  distinctive tokens/task: "
          f"median {sorted(len(v) for v in keep.values())[len(keep)//2]}")
    print(f"refusal regex: {'BROAD' if a.broad else 'census-verbatim'}")
    out = {"tasks": a.tasks, "window": a.window, "max_df": a.max_df,
           "regex": "broad" if a.broad else "census", "arms": {}}
    for spec in a.arm:
        label, _, d = spec.partition("=")
        if not os.path.isdir(d):
            print(f"  !! no such dir: {d}", file=sys.stderr)
            continue
        r = scan(d, tasks, keep, a.window, rx)
        out["arms"][label] = r
        print(f"\n--- {label}  ({d})")
        print(f"    reports={r['files']:<4} refusals={r['refusals']:<5} "
              f"in_rubric={r['in_rubric']:<5} off_rubric={r['off_rubric']:<5} "
              f"in_rubric_share={r['in_rubric_share']:6.1%}"
              + (f"  (no-rubric-token contexts: {r['task_without_tokens']})"
                 if r["task_without_tokens"] else ""))
        worst = sorted(r["per_task"].items(), key=lambda kv: -kv[1]["refusals"])[:5]
        if worst:
            print("    top tasks: " + ", ".join(
                f"idx{idx}:{c['refusals']}(in {c['in_rubric']})" for idx, c in worst))
        if a.examples:
            for cls in ("in_rubric", "off_rubric"):
                ex = [e for e in r["examples"] if e["cls"] == cls][:a.examples]
                for e in ex:
                    print(f"      [{cls} idx{e['idx']}] {e['match']!r} shared={e['shared']}"
                          f"\n        {e['context'][:200]}")
    if a.json_out:
        os.makedirs(os.path.dirname(a.json_out) or ".", exist_ok=True)
        with open(a.json_out, "w", encoding="utf-8") as f:
            json.dump(out, f, ensure_ascii=False, indent=1)
        print(f"\nwrote {a.json_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
