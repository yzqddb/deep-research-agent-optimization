#!/usr/bin/env python3
"""Paired full-benchmark comparison with a task-level bootstrap CI.

The benchmark's own aggregate is "per-task rate first, then macro-average over
tasks" (see the agg_*.csv files), so that is the headline number here: a task's
rate is its hits / its n over the requested dimensions, and the arm's score is
the mean of those per-task rates. Pooled (all hits / all n) is printed too, but
it is not the official number and it weights big rubrics more.

usage:
    full_pair.py --a LABEL=FILE --b LABEL=FILE [--dims info_recall,analysis,presentation]
                 [--boot 10000] [--json OUT]

Both files are judged result jsonl files. Rows carrying an error are dropped
(they are judge failures, not zero scores). Only idx present in both arms are
used. Adds what four_point.py does not: paired bootstrap CI on the macro delta,
the observed paired sd, and the minimum detectable difference at this n.
"""
import argparse
import json
import math
import os
import random
import sys
from typing import Dict, List, Tuple

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import four_point as fp  # noqa: E402  (load_ok / task_rates / sign_test / DEFAULT_DIMS)


def scores_of(entry: dict) -> dict:
    """The per-dimension criterion map inside one judged result row.

    Row shape: {"idx": N, "result": {"scores": {dim: {criterion: {"score": v}}}}}.
    """
    return ((entry or {}).get('result') or {}).get('scores') or {}


def per_task_rate(entry: dict, dims: List[str]) -> Tuple[float, int, int]:
    """(rate, hits, n) for one task over the requested dimensions."""
    scores = scores_of(entry)
    hits = n = 0
    for dim in dims:
        for cell in (scores.get(dim) or {}).values():
            if not isinstance(cell, dict):
                continue
            n += 1
            if cell.get('score') == 1:
                hits += 1
    return ((hits / n) if n else 0.0), hits, n


def macro(rows: Dict[int, float]) -> float:
    return sum(rows.values()) / len(rows) if rows else 0.0


def boot_ci(deltas: List[float], boot: int, seed: int = 12345
            ) -> Tuple[float, float, float]:
    """(mean, lo, hi) of a 95% percentile CI by resampling tasks."""
    if not deltas:
        return 0.0, 0.0, 0.0
    rnd = random.Random(seed)
    k = len(deltas)
    means = []
    for _ in range(boot):
        s = 0.0
        for _ in range(k):
            s += deltas[rnd.randrange(k)]
        means.append(s / k)
    means.sort()
    lo = means[int(0.025 * boot)]
    hi = means[min(boot - 1, int(0.975 * boot))]
    return sum(deltas) / k, lo, hi


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--a', required=True, help='LABEL=FILE (reference arm)')
    ap.add_argument('--b', required=True, help='LABEL=FILE (comparison arm)')
    ap.add_argument('--dims', default=','.join(fp.DEFAULT_DIMS))
    ap.add_argument('--boot', type=int, default=10000)
    ap.add_argument('--json', default='')
    args = ap.parse_args()

    dims = [d.strip() for d in args.dims.split(',') if d.strip()]
    la, pa = args.a.split('=', 1)
    lb, pb = args.b.split('=', 1)
    A, bad_a = fp.load_ok(pa)
    B, bad_b = fp.load_ok(pb)
    for lab, bad in ((la, bad_a), (lb, bad_b)):
        if bad:
            print('note: %s: dropped %d error row(s) %s' % (lab, len(bad), bad[:12]))

    shared = sorted(set(A) & set(B))
    if not shared:
        print('no shared tasks between %s and %s' % (la, lb))
        return 1

    rate_a: Dict[int, float] = {}
    rate_b: Dict[int, float] = {}
    per_dim: Dict[str, Dict[str, List[int]]] = {
        d: {la: [0, 0], lb: [0, 0]} for d in dims}
    pooled = {la: [0, 0], lb: [0, 0]}
    for idx in shared:
        ra, ha, na = per_task_rate(A[idx], dims)
        rb, hb, nb = per_task_rate(B[idx], dims)
        rate_a[idx] = ra
        rate_b[idx] = rb
        pooled[la][0] += ha
        pooled[la][1] += na
        pooled[lb][0] += hb
        pooled[lb][1] += nb
        for dim in dims:
            for lab, ent in ((la, A[idx]), (lb, B[idx])):
                for cell in (scores_of(ent).get(dim) or {}).values():
                    if not isinstance(cell, dict):
                        continue
                    per_dim[dim][lab][1] += 1
                    if cell.get('score') == 1:
                        per_dim[dim][lab][0] += 1

    deltas = [rate_b[i] - rate_a[i] for i in shared]
    mean_d, lo, hi = boot_ci(deltas, args.boot)
    ma, mb = macro(rate_a), macro(rate_b)
    pos, neg, p = fp.sign_test(deltas)
    ties = len(deltas) - pos - neg
    sd = math.sqrt(sum((d - mean_d) ** 2 for d in deltas) / (len(deltas) - 1)) \
        if len(deltas) > 1 else 0.0
    se = sd / math.sqrt(len(deltas)) if deltas else 0.0
    mdd = 2.8 * se  # ~80% power, two-sided alpha .05

    print('dims: %s' % ', '.join(dims))
    print('shared tasks: %d' % len(shared))
    print('')
    print('%-12s macro(per-task mean)  %-12s pooled(hits/n)' % ('arm', ''))
    for lab, rows in ((la, rate_a), (lb, rate_b)):
        print('%-12s %.4f                %d/%d = %.4f'
              % (lab, macro(rows), pooled[lab][0], pooled[lab][1],
                 (pooled[lab][0] / pooled[lab][1]) if pooled[lab][1] else 0.0))
    print('')
    print('paired delta (macro): %+.4f   95%% CI [%+.4f, %+.4f]   (bootstrap %d)'
          % (mb - ma, lo, hi, args.boot))
    print('per-task sd of delta: %.4f   se %.4f   MDD(80%% power) %.4f'
          % (sd, se, mdd))
    print('sign test: %s %d / %s %d / tie %d   p=%.4f'
          % (lb, pos, la, neg, ties, p))
    print('')
    print('per dimension:')
    for dim in dims:
        for lab in (la, lb):
            h, n = per_dim[dim][lab]
            if lab == la:
                ra = (h / n) if n else 0.0
                head = '  %-13s %s %d/%d=%.4f ->' % (dim, la, h, n, ra)
            else:
                rb = (h / n) if n else 0.0
                print('%s %s %d/%d=%.4f   delta %+.4f'
                      % (head, lab, h, n, rb, rb - ra))

    if args.json:
        out = {'a': la, 'b': lb, 'dims': dims, 'n_tasks': len(shared),
               'macro': {la: ma, lb: mb}, 'delta': mb - ma,
               'ci95': [lo, hi], 'sd': sd, 'se': se, 'mdd': mdd,
               'sign': {'pos': pos, 'neg': neg, 'tie': ties, 'p': p},
               'pooled': pooled,
               'per_dim': {d: {lab: per_dim[d][lab] for lab in (la, lb)}
                           for d in dims},
               'per_task': {str(i): {'a': rate_a[i], 'b': rate_b[i],
                                     'delta': rate_b[i] - rate_a[i]}
                            for i in shared}}
        with open(args.json, 'w', encoding='utf-8') as fh:
            json.dump(out, fh, indent=1)
        print('\nwrote %s' % args.json)
    return 0


if __name__ == '__main__':
    sys.exit(main())
