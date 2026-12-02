#!/usr/bin/env python3
"""Pair two judge result jsonl files per rubric criterion and report deltas.

Usage:
  python _analysis/pair_result.py BASE.jsonl CAND.jsonl [idx ...]

Per-task total = sum(score==1) / n_items (scores are 1 / 0 / -1; -1 counted as miss).
Also prints, for the paired criteria, the transition matrix and a few examples
of newly-hit criteria (0 -> 1) and newly-missed ones (1 -> 0).
"""
import json
import sys
from collections import Counter, defaultdict

DIMS = ('info_recall', 'analysis', 'presentation')


def load(path):
    out = {}
    for line in open(path, encoding='utf-8'):
        line = line.strip()
        if not line:
            continue
        o = json.loads(line)
        out[int(o['idx'])] = o
    return out


def rate(scores):
    tot = miss = 0
    for dim, items in scores.items():
        for crit, v in items.items():
            tot += 1
            if v.get('score') == 1:
                miss += 1
    return (miss / tot) if tot else 0.0, tot


def main():
    base = load(sys.argv[1])
    cand = load(sys.argv[2])
    idxs = [int(x) for x in sys.argv[3:]] or sorted(set(base) & set(cand))

    agg = defaultdict(lambda: {'b': [0, 0], 'c': [0, 0]})
    trans = defaultdict(Counter)
    gains, losses = [], []

    print(f"{'idx':>4} {'dim':<13} {'base':>7} {'cand':>7} {'delta':>7}   n")
    for idx in idxs:
        b = base.get(idx, {}).get('result', {}).get('scores', {})
        c = cand.get(idx, {}).get('result', {}).get('scores', {})
        if not b or not c:
            print(f"{idx:>4}  (missing on one side)")
            continue
        for dim in DIMS:
            bi, ci = b.get(dim, {}), c.get(dim, {})
            keys = set(bi) & set(ci)
            if not keys:
                continue
            bn = sum(1 for k in keys if bi[k].get('score') == 1)
            cn = sum(1 for k in keys if ci[k].get('score') == 1)
            n = len(keys)
            agg[dim]['b'][0] += bn
            agg[dim]['b'][1] += n
            agg[dim]['c'][0] += cn
            agg[dim]['c'][1] += n
            agg['ALL']['b'][0] += bn
            agg['ALL']['b'][1] += n
            agg['ALL']['c'][0] += cn
            agg['ALL']['c'][1] += n
            print(f"{idx:>4} {dim:<13} {bn / n:7.3f} {cn / n:7.3f} "
                  f"{(cn - bn) / n:+7.3f} {n:>4}")
            for k in keys:
                bs = bi[k].get('score')
                cs = ci[k].get('score')
                trans[dim][(bs, cs)] += 1
                trans['ALL'][(bs, cs)] += 1
                if bs != 1 and cs == 1:
                    gains.append((idx, dim, k, ci[k].get('reason', '')[:120]))
                if bs == 1 and cs != 1:
                    losses.append((idx, dim, k, ci[k].get('reason', '')[:120]))

    print("\n== pooled over paired criteria ==")
    for dim in list(DIMS) + ['ALL']:
        b, c = agg[dim]['b'], agg[dim]['c']
        if not b[1]:
            continue
        print(f"{dim:<13} base {b[0]:>5}/{b[1]:<5} = {b[0] / b[1]:.4f}   "
              f"cand {c[0]:>5}/{c[1]:<5} = {c[0] / c[1]:.4f}   "
              f"delta {(c[0] / c[1]) - (b[0] / b[1]):+.4f}")

    print("\n== transitions (base -> cand) ==")
    for dim in list(DIMS) + ['ALL']:
        if dim not in trans:
            continue
        t = trans[dim]
        tot = sum(t.values())
        print(f"{dim:<13} n={tot:<5} " + "  ".join(
            f"{a}->{b}: {t[(a, b)]}" for a in (1, 0, -1) for b in (1, 0, -1)
            if t[(a, b)]))

    print(f"\n== newly hit (0/-1 -> 1): {len(gains)} ==")
    for g in gains[:12]:
        print(f"  idx{g[0]} {g[1]}: {g[2][:90]}")
    print(f"\n== newly missed (1 -> 0/-1): {len(losses)} ==")
    for l in losses[:12]:
        print(f"  idx{l[0]} {l[1]}: {l[2][:90]}")


if __name__ == '__main__':
    main()
