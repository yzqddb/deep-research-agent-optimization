#!/usr/bin/env python
"""Judge self-consistency: how much does the SAME report score differently on a
second judging pass?

Any claim of the form "arm X beat arm Y by +0.03 total" is only meaningful if the
judge is stable relative to that gap. This measures the floor directly by
re-judging already-judged reports and comparing item by item.

    judge_noise.py --a result_ms_deepresearch_v2_baseline.jsonl \
                   --b result_subset_ms_deepresearch_v2_baseline.jsonl \
                   [--json out.json]

Both files hold lines {"model", "idx", "result"}; only idx values present in both
are compared. Item identity is the criterion text, which is the key inside
result["scores"][dim].
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BENCH = os.path.join(os.path.dirname(HERE), 'DeepResearch Bench II', 'DeepResearch-Bench-II')

DIM_MAP = [('info_recall', 'inforecall'), ('analysis', 'analysis'),
           ('presentation', 'presentation')]


def load(path):
    """idx -> result payload. Later lines for the same idx overwrite earlier ones."""
    out = {}
    with open(path, encoding='utf-8') as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            out[int(obj['idx'])] = obj['result']
    return out


def items(result):
    """(dim, criterion_text) -> score, for scoreable items only."""
    out = {}
    scores = (result or {}).get('scores') or {}
    for json_key, out_key in DIM_MAP:
        block = scores.get(json_key)
        if not isinstance(block, dict):
            continue
        for criterion, payload in block.items():
            if isinstance(payload, dict) and isinstance(payload.get('score'), (int, float)):
                out[(out_key, criterion)] = payload['score']
    return out


def total_rate(item_map):
    vals = list(item_map.values())
    if not vals:
        return None
    return sum(1 for v in vals if v == 1) / float(len(vals))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--a', required=True, help='first judging pass (e.g. the original arm result)')
    ap.add_argument('--b', required=True, help='second judging pass (e.g. a subset re-judge)')
    ap.add_argument('--json', help='write the full comparison to this path')
    args = ap.parse_args()

    path_a = args.a if os.path.isabs(args.a) else os.path.join(BENCH, args.a)
    path_b = args.b if os.path.isabs(args.b) else os.path.join(BENCH, args.b)
    a, b = load(path_a), load(path_b)

    common = sorted(set(a) & set(b))
    if not common:
        sys.exit('no idx values in common between %s and %s' % (path_a, path_b))

    print('pass A: %s (%d idx)' % (os.path.basename(path_a), len(a)))
    print('pass B: %s (%d idx)' % (os.path.basename(path_b), len(b)))
    print('common idx: %d\n' % len(common))

    per_task = []
    agg = {'items': 0, 'same': 0, 'abs_delta_sum': 0.0, 'transitions': {}}
    per_dim = {out_key: {'items': 0, 'same': 0} for _, out_key in DIM_MAP}

    print('%-6s %-8s %-8s %-8s %-6s %s'
          % ('idx', 'A_tot', 'B_tot', 'delta', 'items', 'changed'))
    for idx in common:
        ia, ib = items(a[idx]), items(b[idx])
        keys = set(ia) & set(ib)
        changed = []
        for key in keys:
            sa, sb = ia[key], ib[key]
            agg['items'] += 1
            agg['abs_delta_sum'] += abs(sa - sb)
            if sa == sb:
                agg['same'] += 1
            else:
                changed.append((key, sa, sb))
            dim = key[0]
            if dim in per_dim:
                per_dim[dim]['items'] += 1
                per_dim[dim]['same'] += int(sa == sb)
            trans = '%s->%s' % (sa, sb)
            agg['transitions'][trans] = agg['transitions'].get(trans, 0) + 1

        ra, rb = total_rate(ia), total_rate(ib)
        delta = None if (ra is None or rb is None) else rb - ra
        per_task.append({'idx': idx, 'a_total': ra, 'b_total': rb, 'delta': delta,
                         'items': len(keys), 'changed': len(changed),
                         'changed_items': [{'dim': k[0], 'criterion': k[1],
                                            'a': v[0], 'b': v[1]} for k, v in changed]})
        print('%-6d %-8s %-8s %-8s %-6d %d'
              % (idx,
                 '-' if ra is None else '%.4f' % ra,
                 '-' if rb is None else '%.4f' % rb,
                 '' if delta is None else '%+.4f' % delta,
                 len(keys), len(changed)))

    deltas = [t['delta'] for t in per_task if t['delta'] is not None]
    if deltas:
        mean_delta = sum(deltas) / len(deltas)
        mean_abs = sum(abs(d) for d in deltas) / len(deltas)
        worst = max(abs(d) for d in deltas)
        print('\ntask total: mean delta %+.4f   mean |delta| %.4f   max |delta| %.4f   n=%d'
              % (mean_delta, mean_abs, worst, len(deltas)))

    if agg['items']:
        print('items: %d   identical %.4f   mean |delta| %.4f'
              % (agg['items'], agg['same'] / float(agg['items']),
                 agg['abs_delta_sum'] / agg['items']))
        for _, out_key in DIM_MAP:
            d = per_dim[out_key]
            if d['items']:
                print('   %-12s items %-6d identical %.4f'
                      % (out_key, d['items'], d['same'] / float(d['items'])))
        print('transitions (score_a->score_b): %s'
              % ', '.join('%s:%d' % kv for kv in sorted(agg['transitions'].items())))

    if args.json:
        with open(args.json, 'w', encoding='utf-8') as handle:
            json.dump({'a': path_a, 'b': path_b, 'common_idx': common,
                       'items': agg['items'], 'identical_rate':
                       (agg['same'] / float(agg['items'])) if agg['items'] else None,
                       'transitions': agg['transitions'],
                       'per_dim': per_dim, 'per_task': per_task},
                      handle, ensure_ascii=False, indent=2)
        print('\nwrote %s' % args.json)


if __name__ == '__main__':
    main()
