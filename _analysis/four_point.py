#!/usr/bin/env python3
"""Compare several judged arms on their shared task subset.

Usage:
  four_point.py LABEL=FILE [LABEL=FILE ...] [--first LABEL] [--dims info_recall,analysis,presentation]

Each FILE is a judge result jsonl (`{model, idx, result:{scores:{dim:{crit:{score}}}}}`).
Only idx values present in EVERY arm are used, so the arms are compared on the same tasks
(partial arms are fine as long as the subset is shared).

Printing: the macro table (per-dimension hit rate = share of criteria scored 1), then paired
deltas of every arm against --first (default: the first arm on the command line), plus a sign
test on the per-task ALL totals. Use this when a full 132-task arm is not affordable: the same
matched subset across arms is the honest comparison.
"""
from __future__ import annotations

import json
import math
import sys

DEFAULT_DIMS = ('info_recall', 'analysis', 'presentation')


def load(path):
    out = {}
    for line in open(path, encoding='utf-8'):
        line = line.strip()
        if not line:
            continue
        o = json.loads(line)
        try:
            out[int(o['idx'])] = o
        except (KeyError, TypeError, ValueError):
            continue
    return out


def is_error(o):
    """A judge error row is NOT a zero-scoring task (RUNBOOK §22).

    `{"idx":2,"result":{"error":"batch 8 failed after 10 retries"}}` has no
    `result.scores`, so task_rates() would return (0, 0) and the task would be
    counted as a tie at rate 0.0 -- silently deflating both means and inflating T.
    """
    if not o:
        return True
    res = o.get('result') or {}
    return bool(o.get('error') or res.get('error'))


def load_ok(path):
    out = load(path)
    bad = sorted(k for k, v in out.items() if is_error(v))
    for k in bad:
        out.pop(k)
    return out, bad


def task_rates(entry, dims):
    """-> (dict dim -> (hits, n), (all_hits, all_n))"""
    scores = (entry.get('result') or {}).get('scores') or {}
    per = {}
    ah = an = 0
    for dim in dims:
        items = scores.get(dim) or {}
        h = n = 0
        for crit in items.values():
            n += 1
            if isinstance(crit, dict) and crit.get('score') == 1:
                h += 1
        per[dim] = (h, n)
        ah += h
        an += n
    return per, (ah, an)


def sign_test(deltas):
    pos = sum(1 for d in deltas if d > 0)
    neg = sum(1 for d in deltas if d < 0)
    n = pos + neg
    if n == 0:
        return pos, neg, 1.0
    # two-sided exact binomial, p=0.5
    tail = sum(math.comb(n, k) for k in range(min(pos, neg) + 1)) / (2 ** n)
    return pos, neg, min(1.0, 2 * tail)


def main() -> int:
    args = [a for a in sys.argv[1:]]
    first_label = None
    dims = DEFAULT_DIMS
    floor = 0.023                      # paired judge-noise resolution at 12 tasks (RUNBOOK §30)
    if '--floor' in args:
        i = args.index('--floor')
        floor = float(args[i + 1])
        del args[i:i + 2]
    if '--first' in args:
        i = args.index('--first')
        first_label = args[i + 1]
        del args[i:i + 2]
    if '--dims' in args:
        i = args.index('--dims')
        dims = tuple(args[i + 1].split(','))
        del args[i:i + 2]

    arms = []
    for spec in args:
        label, _, path = spec.partition('=')
        arms.append((label, path))
    if len(arms) < 2:
        print(__doc__)
        return 2

    data = []
    for label, path in arms:
        d, bad = load_ok(path)
        if bad:
            print(f'note: {label}: dropped {len(bad)} error row(s) {bad[:12]}')
        data.append((label, d))
    shared = set(data[0][1])
    for _, d in data[1:]:
        shared &= set(d)
    idxs = sorted(shared)
    if not idxs:
        print('no shared tasks across all arms')
        return 1
    print('arms: ' + ', '.join(f'{lb}({len(d)})' for lb, d in data))
    print(f'shared tasks: {len(idxs)} -> {idxs[:36]}{" ..." if len(idxs) > 36 else ""}\n')

    # macro table
    header = f"{'arm':<28} {'ALL':>8} {'n':>6} " + ' '.join(f'{d[:12]:>13}' for d in dims)
    print(header)
    print('-' * len(header))
    totals = {}
    for label, d in data:
        per_sum = {dim: [0, 0] for dim in dims}
        ah = an = 0
        for idx in idxs:
            per, (h, n) = task_rates(d[idx], dims)
            for dim in dims:
                per_sum[dim][0] += per[dim][0]
                per_sum[dim][1] += per[dim][1]
            ah += h
            an += n
        totals[label] = (ah / an if an else 0.0, an)
        cells = ' '.join(f'{per_sum[d][0] / per_sum[d][1]:13.4f}' if per_sum[d][1] else f'{"-":>13}'
                         for d in dims)
        print(f'{label:<28} {ah / an if an else 0:8.4f} {an:>6} {cells}')

    ref = first_label or data[0][0]
    ref_d = dict(data)[ref]
    print(f'\n== paired per-task totals vs {ref} ==')
    print(f'noise floor: |delta| < {floor:.3f} is inside paired judge noise (RUNBOOK §30)')
    print(f"{'arm':<28} {'ref':>7} {'arm':>7} {'delta':>8}  {'W/L/T':>9}  p(two-sided)")
    for label, d in data:
        if label == ref:
            continue
        a_deltas, br = [], []
        for idx in idxs:
            _, (rh, rn) = task_rates(ref_d[idx], dims)
            _, (ch, cn) = task_rates(d[idx], dims)
            rr = rh / rn if rn else 0.0
            cr = ch / cn if cn else 0.0
            br.append((rr, cr))
            a_deltas.append(cr - rr)
        mean_r = sum(x for x, _ in br) / len(br)
        mean_c = sum(y for _, y in br) / len(br)
        pos, neg, p = sign_test(a_deltas)
        mark = '  (within noise)' if abs(mean_c - mean_r) < floor else ''
        print(f'{label:<28} {mean_r:7.4f} {mean_c:7.4f} {mean_c - mean_r:+8.4f}  '
              f'{f"{pos}/{neg}/{len(br) - pos - neg}":>9}  {p:.4f}{mark}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
