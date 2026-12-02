#!/usr/bin/env python3
"""criterion_match.py -- matched-idx comparison of criterion_layer_score.py outputs.

The per-arm runs of `criterion_layer_score.py` judge different idx sets, so their headline rates are
not comparable (this exact mistake flipped the sign of the name-coverage result once; see PLAYBOOK
7f / RUNBOOK 27). This script intersects the idx sets, prints the shared set and both arms'
per-criterion tables on it, and writes the matched rows to JSON.

Usage:
  criterion_match.py --arm baseline=_analysis/results/criterion_layer_baseline.json \\
                     --arm r1pre=_analysis/results/criterion_layer_r1pre.json [--json OUT]
"""
from __future__ import annotations

import argparse
import json
import sys
from typing import Dict, List


def load(spec: str) -> tuple:
    label, _, path = spec.partition('=')
    if not path:
        raise SystemExit(f'expected label=path, got {spec!r}')
    with open(path, 'r', encoding='utf-8') as handle:
        blob = json.load(handle)
    return label, blob['rows']


def table(rows: List[dict], label: str) -> Dict[str, dict]:
    n = len(rows)
    if not n:
        print(f'  {label}: no rows')
        return {}
    mean = sum(r['score'] for r in rows) / n
    out = {'n': n, 'mean': mean}
    print(f'  {label:<34} n={n:<5} mean={mean:+.4f}'
          f'  1:{sum(1 for r in rows if r["score"] == 1)}'
          f'  0:{sum(1 for r in rows if r["score"] == 0)}'
          f'  -1:{sum(1 for r in rows if r["score"] == -1)}')
    groups = {
        'report-layer': [r for r in rows if r['layer'] == 'report'],
        'all-spans-delivered': [r for r in rows if r['all_in_report']],
        'delivered & span>=8': [r for r in rows if r['all_in_report'] and r['min_span_len'] >= 8],
        'delivered & span>=16': [r for r in rows if r['all_in_report'] and r['min_span_len'] >= 16],
        'never retrieved': [r for r in rows if r['layer'] == 'absent'],
        'bodies only': [r for r in rows if r['layer'] == 'bodies_only'],
        'notes only': [r for r in rows if r['layer'] == 'notes_only'],
    }
    for name, sel in groups.items():
        if not sel:
            print(f'     {name:<24} n=0')
            out[name] = {'n': 0}
            continue
        z = sum(1 for r in sel if r['score'] == 0)
        ones = sum(1 for r in sel if r['score'] == 1)
        gm = sum(r['score'] for r in sel) / len(sel)
        print(f'     {name:<24} n={len(sel):<5} mean={gm:+.4f} zero={z} ({z / len(sel):.1%})  1:{ones}')
        out[name] = {'n': len(sel), 'mean': gm, 'zero': z, 'scored1': ones}
    out['earned_while_never_retrieved'] = sum(
        1 for r in groups['never retrieved'] if r['score'] == 1)
    print(f'     earned while never retrieved: {out["earned_while_never_retrieved"]}')
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--arm', action='append', required=True, metavar='LABEL=PATH')
    ap.add_argument('--json', default=None)
    args = ap.parse_args()

    arms = [(label, rows) for label, rows in (load(s) for s in args.arm)]
    sets = [({r['idx'] for r in rows}, label) for label, rows in arms]
    shared = set.intersection(*[s for s, _ in sets]) if sets else set()
    for s, label in sets:
        extra = sorted(s - shared)
        print(f'{label}: {len(s)} idx, {len(extra)} outside the shared set'
              + (f' -> {extra}' if extra else ''))
    print(f'shared idx: {len(shared)} -> {sorted(shared)}')
    if not shared:
        print('nothing to compare')
        return 1

    result = {'shared_idx': sorted(shared), 'arms': {}}
    for label, rows in arms:
        print(f'\n--- {label} (restricted to shared idx)')
        result['arms'][label] = table([r for r in rows if r['idx'] in shared], label)

    if args.json:
        with open(args.json, 'w', encoding='utf-8') as handle:
            json.dump(result, handle, ensure_ascii=False, indent=1)
        print(f'\nwrote {args.json}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
