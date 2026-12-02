"""Unit-aware version of gap_taxonomy.

The bare-number probe was dominated by citation markers ([19]) and reference-list
years (2014), which are present in every report and tell us nothing. Here we only
track *unit-bearing values* -- "20 GWh", "967.07km", "27.65%", "14 days", "5.6亿元"
-- and explicitly drop bare years and bracketed citation numbers.

Classification per missed rubric item:
  report       : every required value token appears in the report
  partial      : at least one appears in the report
  notes_only   : none in the report, but all/one in the evidence notes
  nowhere      : neither
  no_value     : criterion carries no unit-bearing value (text-only claim)
"""
import collections
import json
import os
import re

BENCH = ('<HOST_WORKSPACE>/'
         'DeepResearch Bench II/DeepResearch-Bench-II')
REPO = '<HOST_WORKSPACE>/ms-agent/ms-agent'
RUNS = os.path.join(REPO, 'eval/dr_bench/results/runs_baseline/ms_deepresearch_v2_baseline')

UNITS = (r'%|％|GWh|MWh|TWh|kWh|GW|MW|kW|km|公里|kilomet\w*|mAh|µA|μA|uA|mA|mV|V|'
         r'亿元|万元|亿美元|美元|USD|EUR|元|平方米|m2|m²|days?|天|weeks?|周|months?|个月|'
         r'years?|年|倍|bps|GHz|MHz|TB|GB|MB|kg|吨|人|小时|hours?|minutes?|分钟|秒|seconds?')
VALUE_RE = re.compile(r'(?<![\w.])(\d[\d,]*(?:\.\d+)?)\s*(' + UNITS + r')(?![\w])')
BRACKET = re.compile(r'\[[^\]]{0,40}\]')
YEAR_RE = re.compile(r'^(19|20)\d{2}$')


def reason_class(reason):
    if re.search(r'(屏蔽|blocked)', reason):
        return 'blocked'
    if re.search(r'(与要求|与题目要求|不符|不一致|不完全匹配|不符合 rubric)', reason):
        return 'value_mismatch'
    if re.search(r'(但未|但没有|并未明确|仅提及|只提及|but does not|without (?:explicitly )?'
                 r'(?:stating|specifying)|未明确|not state)', reason):
        return 'partial_mention'
    if re.search(r'(未提及|没有提及|not mention|does not mention|no mention|未出现|'
                 r'not stated|文章未)', reason):
        return 'absent'
    return 'other'


def values_of(criterion):
    """Unit-bearing values outside citation brackets, minus bare years."""
    stripped = BRACKET.sub(' ', criterion)
    out = []
    for m in VALUE_RE.finditer(stripped):
        number, unit = m.group(1), m.group(2)
        if unit == '年' and YEAR_RE.match(number):
            continue
        if len(number.replace(',', '').replace('.', '')) < 2 and '.' not in number:
            continue
        out.append((number, unit))
    seen, uniq = set(), []
    for pair in out:
        if pair not in seen:
            seen.add(pair)
            uniq.append(pair)
    return uniq[:4]


def present(text, number, unit):
    """True when `number` and its exact `unit` appear contiguously.

    Whitespace is stripped from both sides first, so "14 µA" matches "14\u00b5A".
    The trailing guard is (?!\\d) rather than (?!\\w) because CJK units such as
    年/天/人 are word characters and are commonly followed by another CJK word.
    """
    flat = re.sub(r'\s+', '', BRACKET.sub(' ', text))
    for variant in {number, number.replace(',', '')}:
        pat = re.compile(r'(?<![\d.,])' + re.escape(variant) + re.escape(unit) + r'(?![\d])')
        if pat.search(flat):
            return True
    return False


def read(path):
    try:
        with open(path, encoding='utf-8') as handle:
            return handle.read()
    except OSError:
        return ''


def main():
    ids = {}
    with open(os.path.join(BENCH, 'tasks_and_rubrics.jsonl'), encoding='utf-8') as f:
        for line in f:
            obj = json.loads(line)
            ids[int(obj['idx'])] = obj['id']

    cache = {}

    def corpus(idx):
        if idx not in cache:
            task_dir = os.path.join(RUNS, ids.get(idx, ''))
            doc = read(os.path.join(task_dir, 'reports', 'report.md'))
            if not doc:
                doc = read(os.path.join(task_dir, 'final_report.md'))
            notes_dir = os.path.join(task_dir, 'evidence', 'notes')
            parts = []
            if os.path.isdir(notes_dir):
                for name in sorted(os.listdir(notes_dir)):
                    if name.endswith('.md'):
                        parts.append(read(os.path.join(notes_dir, name)))
            cache[idx] = (doc, '\n'.join(parts))
        return cache[idx]

    cross = collections.Counter()
    reason_tot = collections.Counter()
    with open(os.path.join(BENCH, 'result_ms_deepresearch_v2_baseline.jsonl'),
              encoding='utf-8') as f:
        for line in f:
            obj = json.loads(line)
            idx = int(obj['idx'])
            doc, notes = corpus(idx)
            scores = (obj.get('result') or {}).get('scores') or {}
            for dim, items in scores.items():
                if not isinstance(items, dict):
                    continue
                for crit, val in items.items():
                    if not isinstance(val, dict) or val.get('score') == 1:
                        continue
                    rc = reason_class(val.get('reason') or '')
                    reason_tot[rc] += 1
                    vals = values_of(crit)
                    if not vals:
                        cross[(rc, 'no_value')] += 1
                        continue
                    in_rep = sum(1 for n, u in vals if present(doc, n, u))
                    in_note = sum(1 for n, u in vals if present(notes, n, u))
                    if in_rep == len(vals):
                        where = 'report'
                    elif in_rep:
                        where = 'partial'
                    elif in_note:
                        where = 'notes_only'
                    else:
                        where = 'nowhere'
                    cross[(rc, where)] += 1

    wheres = ['report', 'partial', 'notes_only', 'nowhere', 'no_value']
    print('missed items by judge reason class:')
    for rc, n in reason_tot.most_common():
        print(f'  {rc:16s} {n:6d}')
    print('\ncross-tab (unit-bearing values only):')
    print(f'{"":18s}' + ''.join(f'{w:>12s}' for w in wheres) + f'{"total":>10s}')
    for rc, n in reason_tot.most_common():
        row = [cross[(rc, w)] for w in wheres]
        print(f'{rc:18s}' + ''.join(f'{v:>12d}' for v in row) + f'{sum(row):>10d}')
    totals = {w: sum(cross[(rc, w)] for rc in reason_tot) for w in wheres}
    grand = sum(totals.values())
    print(f'{"TOTAL":18s}' + ''.join(f'{totals[w]:>12d}' for w in wheres) + f'{grand:>10d}')
    print('\nshares of all missed items:')
    for w in wheres:
        print(f'  {w:12s} {totals[w]:6d} {totals[w]/grand:6.2%}')


if __name__ == '__main__':
    main()
