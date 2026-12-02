#!/usr/bin/env python3
"""absent_by_plan.py -- when a rubric name never reaches the report, where else was it?

Motivation
----------
`name_loss_trace.py` measures where a rubric name dies (report / notes_only /
bodies_only / absent). Roughly half of all quoted spans end up `absent`. That
single number hides several very different failures, and they need opposite
fixes:

  * the agent never intended to look for the name  -> planning / enumeration gap.
    A better plan (or an enumeration pass seeded from the task) is the fix;
    re-querying the same plan cannot help.
  * the agent planned to look for it and still got no page containing it
    -> execution / chase gap. A harvest-then-chase-then-verify loop is the fix.
  * the name was in the question but never entered any plan, checklist or query.

This script splits `absent` spans by *which corpus* contains the name. Each
corpus is a different stage of the pipeline, so a name absent from all of them
cannot be recovered by any downstream rule -- the queries themselves have to
change. Corpora available (ms-agent writes all of them):

  --source question    tasks_and_rubrics.jsonl: prompt + content.description
                       (was it ever asked for, in the task text?)
  --source search_plan <work>/search_plan_*.md   (researcher's sub-topic plans)
  --source checklist   <work>/checklist.yaml     (the agent's own name checklist)
  --source raw         every fetched page body: the `bodies/**` files under
                       <work>/.ms_agent/web_search plus the rendered
                       search_result_* summaries. This is what the search API
                       actually returned, so a `raw` hit means the name reached
                       the agent's disk and was dropped later; a name absent here
                       was never retrieved under any query the agent ran.
  --source both        search_plan OR checklist      (the original reading)
  --source all         any of the four               (union)

Zero judge and zero Tavily credits: it only reads files already on disk.
The union share is the one that matters: `1 - union` is the share of absent
names that never entered the pipeline at any stage.

Usage
-----
  absent_by_plan.py --trace _analysis/results/name_loss_m6b_baseline.json \
                    --runs /tmp/nlt6/baseline --label baseline \
                    [--tasks tasks_and_rubrics.jsonl] \
                    [--source question|search_plan|checklist|raw|both|all] \
                    [--json out.json]
"""
from __future__ import annotations

import argparse
import collections
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import name_loss_trace as nlt  # noqa: E402

_WS_RE = re.compile(r"\s+")
RAW_CHAR_CAP = 8_000_000          # per search_result_*.json, to bound runtime

ALL_SOURCES = ("question", "search_plan", "checklist", "raw")


def flat_text(paths) -> str:
    out = []
    for path in paths:
        try:
            with open(path, encoding="utf-8", errors="replace") as handle:
                out.append(_WS_RE.sub(" ", nlt.norm(handle.read(RAW_CHAR_CAP))))
        except OSError:
            continue
    return " ".join(out)


def active_sources(source: str) -> tuple[str, ...]:
    """Map the --source choice onto the set of corpora to test."""
    if source == "both":
        return ("search_plan", "checklist")
    if source == "all":
        return ALL_SOURCES
    return (source,)


def load_questions(path: str) -> dict:
    """task id -> flattened prompt + content.description."""
    out = {}
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            content = row.get("content") or {}
            if not isinstance(content, dict):
                content = {}
            parts = [row.get("prompt") or "", content.get("description") or ""]
            out[str(row.get("id") or "")] = _WS_RE.sub(
                " ", nlt.norm(" ".join(str(p) for p in parts)))
    return out


def fetched_paths(work: str) -> list:
    """Every page the search layer actually persisted for this task.

    The real payload lives under <work>/.ms_agent/web_search/<stamp>/bodies/;
    the search_result_* files at the task root are rendered summaries (and a
    small .json stub), so they are added but are not the main corpus.
    """
    out = []
    root = os.path.join(work, ".ms_agent", "web_search")
    for base, _dirs, names in os.walk(root if os.path.isdir(root) else work):
        is_bodies = os.sep + "bodies" + os.sep in base + os.sep
        for name in names:
            if not name.endswith((".md", ".json", ".txt")):
                continue
            if is_bodies or name.startswith("search_result_"):
                out.append(os.path.join(base, name))
    return sorted(out)


def corpora(work: str, sources, question: str = "") -> tuple[dict, dict]:
    """Return ({source: text}, {source: file count}) for the requested corpora."""
    texts = {}
    counts = {}
    plans = sorted(glob.glob(os.path.join(work, "search_plan_*.md")))
    check = os.path.join(work, "checklist.yaml")
    for src in sources:
        if src == "question":
            texts[src] = question
            counts[src] = 1 if question else 0
        elif src == "search_plan":
            texts[src] = flat_text(plans) if plans else ""
            counts[src] = len(plans)
        elif src == "checklist":
            texts[src] = flat_text([check]) if os.path.isfile(check) else ""
            counts[src] = 1 if os.path.isfile(check) else 0
        elif src == "raw":
            raws = fetched_paths(work)
            texts[src] = flat_text(raws) if raws else ""
            counts[src] = len(raws)
    return texts, counts


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--trace", required=True, help="name_loss_trace --json output")
    ap.add_argument("--runs", required=True, help="run root the trace was built on")
    ap.add_argument("--label", default="")
    ap.add_argument("--tasks", default="",
                    help="tasks_and_rubrics.jsonl (needed for --source question/all)")
    ap.add_argument("--source", default="search_plan",
                    choices=("question", "search_plan", "checklist", "raw",
                             "both", "all"))
    ap.add_argument("--json", default="")
    args = ap.parse_args()

    sources = active_sources(args.source)
    questions = {}
    if "question" in sources:
        if not args.tasks:
            print("[error] --source question/all needs --tasks", file=sys.stderr)
            return 2
        questions = load_questions(args.tasks)

    trace = json.load(open(args.trace, encoding="utf-8"))
    totals = collections.Counter()
    per_task = []
    corpus_files = collections.Counter()
    for entry in trace.get("per_task") or []:
        tid = entry.get("task_id") or ""
        work = os.path.join(args.runs, tid)
        if not os.path.isdir(work):
            continue
        texts, counts = corpora(work, sources, questions.get(tid, ""))
        corpus_files.update(counts)
        row = {"idx": entry.get("idx"), "task_id": tid, "absent": 0,
               "hits": {src: 0 for src in sources}, "absent_unplanned": 0,
               "corpus_files": counts}
        for miss in entry.get("missing") or []:
            if miss.get("layer") != "absent":
                continue
            key = nlt.span_key(miss.get("span") or "")
            if not key:
                continue
            row["absent"] += 1
            hit = False
            for src in sources:
                if texts.get(src) and key in texts[src]:
                    row["hits"][src] += 1
                    hit = True
            if not hit:
                row["absent_unplanned"] += 1
        totals["absent"] += row["absent"]
        totals["absent_planned"] += row["absent"] - row["absent_unplanned"]
        totals["absent_unplanned"] += row["absent_unplanned"]
        for src in sources:
            totals[f"hit_{src}"] += row["hits"][src]
        totals["spans"] += entry.get("spans") or 0
        per_task.append(row)

    label = args.label or os.path.basename(args.runs.rstrip("/"))
    a = totals["absent"]
    planned = totals["absent_planned"]
    print(f"--- {label}   (source={args.source}, tasks={len(per_task)})")
    print(f"    spans={totals['spans']:<6} absent={a:<5} "
          f"in_at_least_one_corpus={planned:<5} "
          f"in_no_corpus={totals['absent_unplanned']:<5}")
    for src in sources:
        n = corpus_files.get(src, 0)
        hit = totals[f"hit_{src}"]
        share = (hit / a) if a else 0.0
        print(f"      {src:<12} files={n:<6} names_found={hit:<5} ({share:6.1%})")
    if a:
        print(f"    of the absent names: "
              f"{planned / a:6.1%} appear in at least one corpus, "
              f"{totals['absent_unplanned'] / a:6.1%} in none "
              f"(no downstream rule can recover those)")
    if args.json:
        out_dir = os.path.dirname(args.json)
        if out_dir:
            os.makedirs(out_dir, exist_ok=True)
        json.dump({"label": label, "source": args.source,
                   "sources": list(sources), "corpus_files": dict(corpus_files),
                   "totals": dict(totals), "per_task": per_task},
                  open(args.json, "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
        print(f"    wrote {args.json}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
