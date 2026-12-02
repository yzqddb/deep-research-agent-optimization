#!/usr/bin/env python3
"""Quantify how much of each chapter bundle the reporter *actually saw*.

The framework truncates every tool result to `first N + last N` chars
(`ms_agent/tools/tool_manager.py:_truncate_tool_output`, N=10000 by default).
A chapter bundle is a single tool result, so any bundle larger than 2N reaches the
reporter as head+tail only. This script reads the *model-visible* message store
(`.ms_agent/memory/*reporter_tool*.json`) and measures, per arm / per task:

  bundles          number of truncated bundle payloads the reporter received
  total chars      the pre-truncation size reported in the notice
  visible chars    what actually arrived (2N)
  visible %        visible / total

Usage:
  python bundle_visibility.py [--runs DIR] [--limit N] [--csv OUT] [--workers N]
"""
import argparse, csv, json, os, re, sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
WS = os.path.dirname(HERE)
RES = os.path.join(WS, 'ms-agent', 'ms-agent', 'eval', 'dr_bench', 'results')
DEFAULT_RUNS = os.path.join(RES, 'runs_baseline', 'ms_deepresearch_v2_baseline')

MARKER_RE = re.compile(r'Output truncated, (\d+) chars total')
TOOL_COUNT_RE = re.compile(r'tool[_ ]?call|assistant|role', re.I)


def _strings(obj):
    """Yield every string value in a nested json structure (the message store shape varies)."""
    if isinstance(obj, dict):
        for v in obj.values():
            yield from _strings(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from _strings(v)
    elif isinstance(obj, str):
        yield obj


def scan_task(task_dir):
    mem_dir = os.path.join(task_dir, '.ms_agent', 'memory')
    sizes, visible = [], 0
    n_bundles = 0
    if os.path.isdir(mem_dir):
        for fn in os.listdir(mem_dir):
            if 'reporter_tool' not in fn or not fn.endswith('.json'):
                continue
            path = os.path.join(mem_dir, fn)
            try:
                data = json.load(open(path, encoding='utf-8'))
            except Exception:
                continue
            for s in _strings(data):
                m = MARKER_RE.search(s)
                if not m:
                    continue
                n_bundles += 1
                sizes.append(int(m.group(1)))
                visible += len(s)
    # intended evidence per chapter (what the bundle was built from)
    chap_dir = os.path.join(task_dir, 'reports', 'chapters')
    intended = []
    if os.path.isdir(chap_dir):
        for fn in sorted(os.listdir(chap_dir)):
            if not fn.endswith('_meta.json'):
                continue
            try:
                meta = json.load(open(os.path.join(chap_dir, fn), encoding='utf-8'))
            except Exception:
                continue
            ids = set(meta.get('reranked_evidence') or []) | set(meta.get('candidate_evidence') or [])
            intended.append(len(ids))
    report = os.path.join(task_dir, 'final_report.md')
    if not os.path.exists(report):
        report = os.path.join(task_dir, 'reports', 'report.md')
    return {
        'task': os.path.basename(task_dir),
        'bundles': n_bundles,
        'bundle_chars_mean': int(sum(sizes) / len(sizes)) if sizes else 0,
        'bundle_chars_max': max(sizes) if sizes else 0,
        'total_chars': sum(sizes),
        'visible_chars': visible,
        'visible_pct': round(visible / sum(sizes), 4) if sizes else None,
        'chapters': len(intended),
        'intended_notes_mean': round(sum(intended) / len(intended), 1) if intended else None,
        'report_bytes': os.path.getsize(report) if os.path.exists(report) else 0,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--runs', default=DEFAULT_RUNS)
    ap.add_argument('--limit', type=int, default=0)
    ap.add_argument('--csv')
    ap.add_argument('--workers', type=int, default=8)
    a = ap.parse_args()

    tasks = sorted(d for d in os.listdir(a.runs) if os.path.isdir(os.path.join(a.runs, d)))
    if a.limit:
        tasks = tasks[:a.limit]
    with ThreadPoolExecutor(max_workers=a.workers) as ex:
        rows = list(ex.map(lambda t: scan_task(os.path.join(a.runs, t)), tasks))

    print(f'run root: {a.runs}')
    print(f'tasks: {len(rows)}')
    withb = [r for r in rows if r['bundles']]
    if withb:
        tot = sum(r['total_chars'] for r in withb)
        vis = sum(r['visible_chars'] for r in withb)
        print(f'tasks with truncated bundles: {len(withb)}/{len(rows)}')
        print(f'bundles delivered truncated: {sum(r["bundles"] for r in withb)}')
        print(f'pre-truncation chars total: {tot:,}   visible: {vis:,}   visible share: {vis/tot:.3%}')
        mean = sum(r['bundle_chars_mean'] for r in withb) / len(withb)
        print(f'mean bundle size (pre-truncation): {mean:,.0f} chars')
        print(f'mean intended evidence notes per chapter: '
              f'{sum(r["intended_notes_mean"] or 0 for r in withb)/len(withb):.1f}')
    over = [r for r in withb if r['bundle_chars_mean'] > 20000]
    print(f'tasks whose mean bundle exceeded the 20,000-char budget: {len(over)}')
    print()
    print(f'{"task":<10}{"bundles":>8}{"meanB":>9}{"maxB":>9}{"vis%":>8}{"chapters":>9}{"notes/ch":>9}')
    for r in rows[:40]:
        print(f'{r["task"]:<10}{r["bundles"]:>8}{r["bundle_chars_mean"]:>9}{r["bundle_chars_max"]:>9}'
              f'{(r["visible_pct"] or 0):>8.1%}{r["chapters"]:>9}{(r["intended_notes_mean"] or 0):>9}')

    if a.csv:
        os.makedirs(os.path.dirname(a.csv), exist_ok=True)
        with open(a.csv, 'w', newline='', encoding='utf-8') as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
        print(f'\nwrote {a.csv}')


if __name__ == '__main__':
    main()
