#!/usr/bin/env python3
"""doi_anchor.py - calibrate the "required-value vs free abstention" rule by identifier.

The rubric-join instrument (refusal_rubric_join.py) is lexical and has no defensible
window, so it can only triage. This one adjudicates: for each *claim* (a value or a short
phrase the rubric demands) it scans the arm's own evidence corpus - persisted notes, the
fetched bodies, and the final report - and asks whether a resolvable identifier (a DOI, a
doi.org link) sits in the surrounding window.

  claim + DOI in the same window  -> documented public value: refusing to state it is a
                                    required-value abstention and costs criteria.
  claim with no DOI anywhere near -> nothing resolvable carried it: the abstention is free.

Usage:
  # explicit claims
  python doi_anchor.py --work <task_dir> --claim "36.16" --claim "Western doctrine"

  # derive claims from the task's own rubric (numeric tokens with >=2 significant digits)
  python doi_anchor.py --idx 9 --tasks tasks_and_rubrics.jsonl \
      --work <task_dir_a> --work <task_dir_b> --json out.json
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

DOI_RE = re.compile(
    r"(?:https?://(?:dx\.)?doi\.org/|doi:\s*)?"
    r"(10\.\d{4,9}/[^\s\"'<>\\)\]|,;}]*)",
    re.I,
)

# A claim that matches thousands of times in the corpus ("14", "19", "20") is a
# common token, not a fact: its DOI co-location rate says nothing about whether
# the *specific* value was sourced. Flag those instead of reading them.
DEGENERATE_HITS = 500


def read_text(path: str, cap: int = 200_000) -> str:
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as fh:
            return fh.read(cap)
    except OSError:
        return ""


def notes_of(work: str) -> List[str]:
    d = os.path.join(work, "evidence", "notes")
    if not os.path.isdir(d):
        return []
    return [os.path.join(d, n) for n in sorted(os.listdir(d)) if n.endswith(".md")]


def bodies_of(work: str) -> List[str]:
    root = os.path.join(work, ".ms_agent", "web_search")
    if not os.path.isdir(root):
        root = work
    out: List[str] = []
    for base, _dirs, files in os.walk(root):
        for name in files:
            if not name.endswith(".md"):
                continue
            if (os.sep + "bodies" + os.sep) in (base + os.sep) or name.startswith("search_result_"):
                out.append(os.path.join(base, name))
    return sorted(out)


def report_of(work: str) -> Optional[str]:
    for rel in ("reports/report.md", "final_report.md"):
        p = os.path.join(work, rel)
        if os.path.isfile(p) and os.path.getsize(p) > 0:
            return p
    return None


def doilist(text: str) -> List[str]:
    out = []
    for m in DOI_RE.finditer(text):
        out.append(m.group(1).rstrip(".,;:)]}"))
    return sorted(set(out))


def claim_re(claim: str) -> "re.Pattern[str]":
    parts = [re.escape(t) for t in claim.split()]
    return re.compile(r"\s*".join(parts), re.I)


def sig(tok: str) -> bool:
    return len(re.sub(r"[.,]", "", tok)) >= 2


def rubric_claims(tasks_path: str, idx: int) -> Tuple[str, List[str]]:
    with open(tasks_path, "r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            o = json.loads(line)
            if int(o.get("idx", -1)) != idx:
                continue
            rub = (o.get("content") or {}).get("rubric") or {}
            crits: List[str] = []
            if isinstance(rub, dict):
                for v in rub.values():
                    crits.extend(v or [])
            else:
                crits.extend(rub or [])
            toks: List[str] = []
            for c in crits:
                for t in re.findall(r"\d+(?:[.,]\d+)?", c):
                    if sig(t) and t not in toks:
                        toks.append(t)
            return str(o.get("id") or ""), toks
    return "", []


def scan(work: str, claims: Sequence[str], window: int) -> Dict[str, object]:
    sources = {
        "report": [report_of(work)] if report_of(work) else [],
        "notes": notes_of(work),
        "bodies": bodies_of(work),
    }
    texts = {k: [(p, read_text(p)) for p in v] for k, v in sources.items()}
    all_text = "\n".join(t for _p, t in texts["notes"] + texts["bodies"] + texts["report"])
    res: Dict[str, object] = {
        "work": work,
        "corpus": {k: len(v) for k, v in sources.items()},
        "corpus_dois": len(doilist(all_text)),
        "claims": {},
    }
    for claim in claims:
        rx = claim_re(claim)
        rows = {}
        for src, pairs in texts.items():
            hits = withd = 0
            example: List[str] = []
            for _p, t in pairs:
                for m in rx.finditer(t):
                    hits += 1
                    ctx = t[max(0, m.start() - window): m.end() + window]
                    ds = doilist(ctx)
                    if ds:
                        withd += 1
                        for d in ds[:2]:
                            if d not in example:
                                example.append(d)
            rows[src] = {"hits": hits, "hits_with_doi": withd, "example_doi": example[:3]}
        total = sum(r["hits"] for r in rows.values())
        total_doi = sum(r["hits_with_doi"] for r in rows.values())
        rows["verdict"] = {
            "total_hits": total,
            "hits_with_doi": total_doi,
            "label": "documented (DOI near claim)" if total_doi else
                     ("present without DOI" if total else "absent from corpus"),
        }
        res["claims"][claim] = rows       # type: ignore[index]
    return res


def show(a: Dict[str, object]) -> None:
    print(f"--- {a['work']}")
    print(f"    corpus: report={a['corpus']['report']} notes={a['corpus']['notes']} "   # type: ignore[index]
          f"bodies={a['corpus']['bodies']}  DOIs in corpus={a['corpus_dois']}")
    for claim, rows in (a["claims"] or {}).items():        # type: ignore[union-attr]
        v = rows["verdict"]                                 # type: ignore[index]
        deg = "   (degenerate - not discriminating)" if v["total_hits"] > DEGENERATE_HITS else ""
        print(f"    claim {claim!r:<24} hits={v['total_hits']:<4} with-DOI={v['hits_with_doi']:<4} "
              f"-> {v['label']}{deg}")
        for src in ("report", "notes", "bodies"):
            r = rows[src]                                   # type: ignore[index]
            if r["hits"]:
                print(f"        {src:<7} hits={r['hits']:<4} with-DOI={r['hits_with_doi']:<4} "
                      f"doi={r['example_doi']}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", action="append", default=[], help="task work dir (repeatable)")
    ap.add_argument("--claim", action="append", default=[], help="claim string (repeatable)")
    ap.add_argument("--idx", type=int, default=0, help="derive numeric claims from this rubric idx")
    ap.add_argument("--tasks", default="tasks_and_rubrics.jsonl")
    ap.add_argument("--window", type=int, default=400)
    ap.add_argument("--json")
    args = ap.parse_args()

    claims = list(args.claim)
    if args.idx:
        tid, toks = rubric_claims(args.tasks, args.idx)
        print(f"rubric idx={args.idx} id={tid!r}: {len(toks)} numeric claim(s) -> {toks[:20]}")
        claims.extend(toks)
    if not claims:
        print("no claims given (use --claim or --idx)", file=sys.stderr)
        return 2
    arms = []
    for w in args.work:
        if not os.path.isdir(w):
            print(f"skip (not a dir): {w}", file=sys.stderr)
            continue
        a = scan(w, claims, args.window)
        arms.append(a)
        show(a)
    if args.json:
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump({"idx": args.idx, "window": args.window, "arms": arms}, fh, ensure_ascii=False, indent=1)
        print(f"wrote {args.json}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
