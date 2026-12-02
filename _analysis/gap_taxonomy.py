"""Size the recoverable gap: missed rubric items split by WHERE the required
content already lives (report / notes only / nowhere) x the judge's reason class.

This tells us which intervention is worth building:
  * numbers already in the report but uncredited -> explicitness/assertion protocol
  * numbers only in the notes                    -> retrieval->report transmission gate
  * nowhere                                      -> retrieval gap (agent-side search)
"""
import json
import os
import re
import collections
import sys

BENCH = '<HOST_WORKSPACE>/DeepResearch Bench II/DeepResearch-Bench-II'
REPO = '<HOST_WORKSPACE>/ms-agent/ms-agent'
RUNS = os.path.join(REPO, 'eval/dr_bench/results/runs_baseline/ms_deepresearch_v2_baseline')

NUM = re.compile(r'(?<![\w.])(\d[\d,]*(?:\.\d+)?)\s*(%|％)?')
CJK = re.compile(r'[\u4e00-\u9fff]{2,}')
LAT = re.compile(r"[A-Za-z][A-Za-z0-9\-\.]{3,}")
QUOTED = re.compile(r'[「『“"‘\']([^」』”"’\']{2,20})[」』”"’\']')

STOP = set('''the and for with that this from are was were has have had not but its into 文章 报告 明确 指出 提及 说明 给出 要求 相应 以及 或者 并且 同时 相关 主要 一个 进行 需要 提供 包括 基于 由于 因此 但是 如果 可以 已经 数据 来源 研究 显示 根据 表明'''.split())


def reason_class(reason):
    if re.search(r'(屏蔽|blocked)', reason):
        return 'blocked'
    if re.search(r'(与要求|与题目要求|不符|不一致|不完全匹配|不符合 rubric)', reason):
        return 'value_mismatch'
    if re.search(r'(但未|但没有|并未明确|仅提及|只提及|but does not|without (?:explicitly )?(?:stating|specifying)|未明确|not state)', reason):
        return 'partial_mention'
    if re.search(r'(未提及|没有提及|not mention|does not mention|no mention|未出现|not stated|文章未)', reason):
        return 'absent'
    return 'other'


def load_report(idx, task_ids):
    task_dir = os.path.join(RUNS, task_ids.get(idx, ''))
    for rel in (('reports', 'report.md'), ('final_report.md',)):
        path = os.path.join(task_dir, *rel)
        if os.path.isfile(path):
            return open(path, encoding='utf-8').read(), task_dir
    return None, task_dir


def load_notes(task_dir):
    notes_dir = os.path.join(task_dir, 'evidence', 'notes')
    parts = []
    if os.path.isdir(notes_dir):
        for name in sorted(os.listdir(notes_dir)):
            if name.endswith('.md'):
                try:
                    parts.append(open(os.path.join(notes_dir, name), encoding='utf-8').read())
                except OSError:
                    pass
    return '\n'.join(parts)


def required_tokens(criterion):
    nums = []
    for m in NUM.finditer(criterion):
        raw = m.group(1)
        if len(raw.replace(',', '').replace('.', '')) < 2 and '.' not in raw:
            continue
        nums.append((raw, bool(m.group(2))))
    quoted = [q for q in QUOTED.findall(criterion) if len(q) >= 2]
    words = [w for w in LAT.findall(criterion) if w.lower() not in STOP]
    cjk = [c for c in CJK.findall(criterion) if c not in STOP and len(c) >= 2]
    return nums[:3], quoted[:3], words[:4], cjk[:6]


def present(text, token, is_pct):
    if is_pct:
        pat = re.compile(r'(?<![\w.])' + re.escape(token) + r'\s*(%|％)')
    else:
        pat = re.compile(r'(?<![\w.,])' + re.escape(token) + r'(?![\d])')
    return bool(pat.search(text))


def main():
    task_ids = {}
    with open(os.path.join(BENCH, 'tasks_and_rubrics.jsonl'), encoding='utf-8') as f:
        for line in f:
            o = json.loads(line)
            task_ids[int(o['idx'])] = o['id']

    by_task = collections.defaultdict(list)
    with open(os.path.join(BENCH, 'result_ms_deepresearch_v2_baseline.jsonl'), encoding='utf-8') as f:
        for line in f:
            o = json.loads(line)
            sc = (o.get('result') or {}).get('scores') or {}
            for dim, items in sc.items():
                if isinstance(items, dict):
                    for crit, v in items.items():
                        if isinstance(v, dict):
                            by_task[int(o['idx'])].append((dim, crit, v.get('score'), v.get('reason') or ''))

    cross = collections.Counter()
    per_reason = collections.Counter()
    numeric_items = 0
    for idx, items in sorted(by_task.items()):
        doc, task_dir = load_report(idx, task_ids)
        if doc is None:
            continue
        notes = load_notes(task_dir)
        for dim, crit, score, reason in items:
            if score == 1:
                continue
            rc = reason_class(reason)
            nums, quoted, words, cjk = required_tokens(crit)
            if nums:
                numeric_items += 1
                in_rep = sum(1 for t, p in nums if present(doc, t, p))
                in_note = sum(1 for t, p in nums if present(notes, t, p))
                if in_rep == len(nums):
                    where = 'report'
                elif in_rep:
                    where = 'partial_report'
                elif in_note:
                    where = 'notes_only'
                else:
                    where = 'nowhere'
            else:
                probe = quoted + words + cjk
                if not probe:
                    where = 'unprobeable'
                else:
                    hits_r = sum(1 for t in probe if t in doc)
                    hits_n = sum(1 for t in probe if t in notes)
                    if hits_r >= max(1, len(probe) // 2):
                        where = 'report'
                    elif hits_r:
                        where = 'partial_report'
                    elif hits_n:
                        where = 'notes_only'
                    else:
                        where = 'nowhere'
            cross[(rc, where)] += 1
            per_reason[rc] += 1

    print('missed items classified:', sum(per_reason.values()), ' numeric criteria:', numeric_items)
    print('\nreason class totals:')
    for rc, n in per_reason.most_common():
        print(f'  {rc:16s} {n:6d}')
    wheres = ['report', 'partial_report', 'notes_only', 'nowhere', 'unprobeable']
    print('\ncross-tab (rows = judge reason, cols = where the required content lives):')
    print(f'{"":18s}' + ''.join(f'{w:>16s}' for w in wheres))
    for rc, n in per_reason.most_common():
        row = [cross[(rc, w)] for w in wheres]
        print(f'{rc:18s}' + ''.join(f'{v:>16d}' for v in row))
    print(f'{"TOTAL":18s}' + ''.join(f'{sum(cross[(rc, w)] for rc in per_reason):>16d}' for w in wheres))
    totals = {w: sum(cross[(rc, w)] for rc in per_reason) for w in wheres}
    grand = sum(totals.values())
    print('\nshares of all missed items:')
    for w in wheres:
        print(f'  {w:16s} {totals[w]:6d} {totals[w]/grand:6.2%}')


if __name__ == '__main__':
    main()
