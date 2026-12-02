"""One-command verdict table for every matched arm pair.

Reads the judged result JSONL files in the bench repo, drops rows whose
`result.error` is set (RUNBOOK: a judge error row is not a zero), keeps only
the tasks shared by both arms, and reports the *paired per-task macro total*
delta with a bootstrap CI and an exact sign test -- the same statistic
`four_point.py` prints, but for every pair at once so the final synthesis does
not depend on remembering a command line.

Paired, not pooled: a macro average over the shared tasks, computed per arm,
then differenced task by task (RUNBOOK section 30).  The noise floor is the
project's pre-registered 0.023 for 6-12 task subsets.

Usage:
  "$PY" _analysis/arm_verdicts.py                       # every configured pair
  "$PY" _analysis/arm_verdicts.py --only pf,base6a
  "$PY" _analysis/arm_verdicts.py --json OUT.json --boot 4000
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import random
import sys
from typing import Dict, List, Optional, Tuple

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import four_point as fp  # noqa: E402  (load / load_ok / task_rates / sign_test)

B = os.path.dirname(HERE)


def find_bench_repo() -> str:
    """Locate the bench repo by walking, never by a hardcoded path literal.

    The folder name contains spaces, and a path typed by hand (or pasted into a
    script) can carry a different space code point than the directory on disk --
    `os.path.isdir` then returns False while `ls` shows the folder.  Discover the
    name from the filesystem instead of trusting a literal.
    """
    for name in sorted(os.listdir(B)):
        outer = os.path.join(B, name)
        if not os.path.isdir(outer) or "Bench" not in name:
            continue
        for child in sorted(os.listdir(outer)):
            if child.startswith("DeepResearch-Bench-II"):
                return os.path.join(outer, child)
    raise SystemExit(f"bench repo not found under {B}")


BT = find_bench_repo()
PREFIX = "result_ms_deepresearch_v2_"

# (arm, reference) -- order matters only for the printed table.
PAIRS: List[Tuple[str, str]] = [
    ("pf", "base6a"),
    ("pf", "baseline"),
    ("r6", "base6c"),
    # Single-variable control for the extractor.  r5, r6 and base6c all ran the SAME six
    # tasks (idx 2,22,43,47,68,78), and r5 -> r6 differs only in `build_assertion_worklist`
    # (bullet-only -> prose-aware).  So `r6 vs r5` isolates the extractor, while
    # `r6 vs base6c` also carries the whole R1-R2 prompt stack and the tool's existence.
    ("r5", "base6c"),
    ("r6", "r5"),
    ("r6", "baseline"),
    # Second-subset confirmation of the r6 result: same tree, analysis6 tasks, paired against
    # the base6a reference that already exists on exactly those tasks.
    ("r6a", "base6a"),
    ("r6a", "baseline"),
    ("base6c", "baseline"),
    ("base6a", "baseline"),
    ("r1", "baseline"),
    ("r1_full", "baseline"),
    ("r1b", "baseline"),
    ("r2b", "baseline"),
    ("r3", "baseline"),
    ("r5", "baseline"),
    ("p0_v2_20", "baseline"),
    ("p0_v2_20_cs8", "baseline"),
    ("p0_v2_20_cs8b", "baseline"),
    # Protocol sensitivity, same arm, two judging protocols.  The shipped 0.4223 came from the
    # chunk-25 protocol (bench .env); `baseline_cs8` is the SAME 132 reports re-judged under
    # chunk_size 8.  Judging costs no Tavily credits, so this is the cheapest way to tell whether
    # a full-set delta is a property of the arm or of the protocol that graded it.
    ("baseline_cs8", "baseline"),
    # And the protocol-matched arm comparison: the prompt arm judged chunk-8, against the
    # baseline reports judged chunk-8, instead of against a chunk-25 baseline.
    ("p0_v2_20_cs8b", "baseline_cs8"),
    # THE FULL-SET TEST OF THE ONLY SIGNED LEAD.  Pre-registered 2026-11-26 00:40, before any
    # r7 judgement existed.  r7 = r6's assertion worklist with the prose-extraction extension
    # DISABLED (the single-variable head-to-head `r6 vs r5` = -0.0383 SIGNED says the extension
    # hurt).  Paired against baseline_cs8 -- the SAME chunk_size-8 reference -- so the section-77
    # protocol effect cannot be mistaken for the arm's effect.  The chunk-25 pairing is kept
    # beside it precisely because it should show the protocol effect on top of the arm effect.
    ("r7", "baseline_cs8"),
    ("r7", "baseline"),
]


def result_files() -> Dict[str, str]:
    """label -> path, from the actual files on disk (never guessed)."""
    out = {}
    for p in glob.glob(os.path.join(BT, PREFIX + "*.jsonl")):
        base = os.path.basename(p)
        label = base[len(PREFIX):-len(".jsonl")]
        out[label] = p
    return out


def macro_for(entry: dict, dims: Tuple[str, ...]) -> float:
    _, (h, n) = fp.task_rates(entry, dims)
    return h / n if n else 0.0


def bootstrap_ci(deltas: List[float], boot: int, seed: int = 20261125) -> Tuple[float, float]:
    if not deltas:
        return 0.0, 0.0
    rng = random.Random(seed)
    n = len(deltas)
    means = []
    for _ in range(boot):
        means.append(sum(deltas[rng.randrange(n)] for _ in range(n)) / n)
    means.sort()
    lo = means[int(0.025 * boot)]
    hi = means[min(boot - 1, int(0.975 * boot))]
    return lo, hi


def compare(arm: str, ref: str, files: Dict[str, str], dims: Tuple[str, ...],
            floor: float, boot: int) -> Optional[dict]:
    if arm not in files or ref not in files:
        missing = [lb for lb in (arm, ref) if lb not in files]
        print(f"  {arm} vs {ref}: SKIP (no judged file for {', '.join(missing)})")
        return None
    a, a_bad = fp.load_ok(files[arm])
    r, r_bad = fp.load_ok(files[ref])
    if a_bad:
        print(f"  note: {arm}: dropped {len(a_bad)} error row(s) {a_bad[:8]}")
    if r_bad:
        print(f"  note: {ref}: dropped {len(r_bad)} error row(s) {r_bad[:8]}")
    idxs = sorted(set(a) & set(r))
    if not idxs:
        print(f"  {arm} vs {ref}: SKIP (no shared judged task)")
        return None
    deltas, rates_a, rates_r = [], [], []
    for idx in idxs:
        ar, rr = macro_for(a[idx], dims), macro_for(r[idx], dims)
        rates_a.append(ar)
        rates_r.append(rr)
        deltas.append(ar - rr)
    mean_a = sum(rates_a) / len(rates_a)
    mean_r = sum(rates_r) / len(rates_r)
    delta = mean_a - mean_r
    lo, hi = bootstrap_ci(deltas, boot)
    pos, neg, p = fp.sign_test(deltas)
    if lo > 0 or hi < 0:
        verdict = "SIGNED" if abs(delta) >= floor else "signed-but-below-floor"
    else:
        verdict = "within noise"
    row = {"arm": arm, "ref": ref, "n": len(idxs), "arm_macro": mean_a,
           "ref_macro": mean_r, "delta": delta, "ci95": [lo, hi],
           "w_l_t": [pos, neg, len(idxs) - pos - neg], "p": p,
           "floor": floor, "verdict": verdict,
           "idx": idxs}
    print(f"  {arm:<16} vs {ref:<14} n={len(idxs):<4} {mean_r:.4f} -> {mean_a:.4f}  "
          f"delta {delta:+.4f}  CI [{lo:+.4f}, {hi:+.4f}]  "
          f"W/L/T {pos}/{neg}/{len(idxs) - pos - neg}  p={p:.4f}  {verdict}")
    return row


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", help="comma-separated arm labels to keep")
    ap.add_argument("--dims", default="info_recall,analysis,presentation")
    ap.add_argument("--floor", type=float, default=0.023)
    ap.add_argument("--boot", type=int, default=2000)
    ap.add_argument("--json", dest="json_out")
    args = ap.parse_args()

    dims = tuple(d.strip() for d in args.dims.split(",") if d.strip())
    files = result_files()
    print(f"judged files found ({len(files)}): {', '.join(sorted(files)) or 'none'}\n")
    rows = []
    print(f"paired per-task macro totals  (dims: {', '.join(dims)}; floor {args.floor})")
    for arm, ref in PAIRS:
        if args.only:
            keep = {x.strip() for x in args.only.split(",") if x.strip()}
            if arm not in keep and ref not in keep:
                continue
        row = compare(arm, ref, files, dims, args.floor, args.boot)
        if row:
            rows.append(row)
    if args.json_out:
        with open(args.json_out, "w", encoding="utf-8") as fh:
            json.dump({"dims": list(dims), "floor": args.floor, "pairs": rows}, fh,
                      ensure_ascii=False, indent=1)
        print(f"\nwrote {args.json_out}")
    if not rows:
        print("\nno comparable pair yet -- nothing is decided until a judged file exists")
    return 0


if __name__ == "__main__":
    sys.exit(main())
