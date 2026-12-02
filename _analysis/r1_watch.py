#!/usr/bin/env python3
"""Leading indicator for the R1 arm while it is still running.

    r1_watch.py [--raw RAW.jsonl] [--baseline DIR] [--csv out.csv] [--per-task]

Compares the quoted-span recall of the tasks R1 has finished so far against the
baseline arm **restricted to the same tasks**, so partial progress is directly
interpretable long before the judge is worth running.

Quoted spans come from the rubric itself ("... list India's program:
'Rashtriya Swasthya Bima Yojana'"), which is what the judge actually checks, so
this is a judge-free but faithful read-out of the name-level coverage gap.
"""
import argparse
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import enum_probe  # noqa: E402

WS = '<HOST_WORKSPACE>'
BENCH = os.path.join(WS, 'Deep Research Bench II', 'DeepResearch-Bench-II')
RUNS = os.path.join(WS, 'ms-agent', 'ms-agent', 'eval', 'dr_bench', 'results')
DEFAULT_RAW = os.path.join(RUNS, 'raw_data', 'ms_deepresearch_v2_r1.jsonl')
DEFAULT_BASELINE = os.path.join(BENCH, 'report_baseline',
                                'ms_deepresearch_v2_baseline')
DIMS = enum_probe.DIMS


def recall_of(probe_result, dim):
    row = probe_result['total'].get(dim) or {}
    return row.get('recall'), row.get('spans', 0), row.get('present', 0)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--raw', default=DEFAULT_RAW)
    parser.add_argument('--baseline', default=DEFAULT_BASELINE)
    parser.add_argument('--csv', default=None)
    parser.add_argument('--per-task', action='store_true')
    args = parser.parse_args()

    if not os.path.isfile(args.raw):
        print('raw not found yet: %s' % args.raw)
        return 0

    tasks = enum_probe.load_tasks()
    r1 = enum_probe.load_raw(args.raw)
    base = enum_probe.load_reports(args.baseline)
    common = sorted(set(r1) & set(base))
    if not common:
        print('no task finished in both arms yet (r1=%d, baseline=%d)'
              % (len(r1), len(base)))
        return 0

    r1_probe = enum_probe.probe(r1, tasks, only=common)
    base_probe = enum_probe.probe(base, tasks, only=common)

    print('tasks finished in R1: %d   compared on the same %d tasks'
          % (len(r1), len(common)))
    print()
    print('  %-13s %8s %8s %8s   %s' % ('dim', 'baseline', 'R1', 'delta',
                                         'spans'))
    for dim in list(DIMS) + ['ALL']:
        b, span_b, hit_b = recall_of(base_probe, dim)
        c, span_c, hit_c = recall_of(r1_probe, dim)
        if b is None or c is None:
            print('  %-13s %8s %8s %8s   %s' % (dim, '-', '-', '-', '-'))
            continue
        print('  %-13s %8.4f %8.4f %+8.4f   %d -> %d'
              % (dim, b, c, c - b, span_b, span_c))

    if args.per_task:
        print()
        print('  %-6s %8s %8s %8s' % ('idx', 'base', 'R1', 'delta'))
        for idx in common:
            b = base_probe['per_idx'].get(idx, {}).get('ALL', {}).get('recall')
            c = r1_probe['per_idx'].get(idx, {}).get('ALL', {}).get('recall')
            if b is None or c is None:
                continue
            print('  %-6d %8.4f %8.4f %+8.4f' % (idx, b, c, c - b))

    if args.csv:
        with open(args.csv, 'w', encoding='utf-8', newline='') as handle:
            writer = csv.writer(handle)
            writer.writerow(['idx', 'dim', 'baseline', 'r1', 'spans'])
            for idx in common:
                for dim in list(DIMS) + ['ALL']:
                    b = base_probe['per_idx'].get(idx, {}).get(dim, {})
                    c = r1_probe['per_idx'].get(idx, {}).get(dim, {})
                    if not b or not c:
                        continue
                    writer.writerow([idx, dim, b.get('recall'), c.get('recall'),
                                     c.get('spans')])
        print('\nwrote %s' % args.csv)
    return 0


if __name__ == '__main__':
    sys.exit(main())
