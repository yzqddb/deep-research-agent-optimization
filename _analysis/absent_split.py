"""Split the 53% 'absent' names by whether the agent's own plan mentioned them.

absent & in plan  -> the agent knew the name and still never fetched a page with it
                     (pure execution gap: a chase/verify loop fixes it)
absent & not in plan -> the name had to come from the sources; the agent never had it
                     (discovery gap: no amount of re-querying the plan helps)
"""
from __future__ import annotations
import collections, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import enum_probe as ep, name_loss_trace as nlt

trace = json.load(open('_analysis/name_loss_trace.json', encoding='utf-8'))
tasks = ep.load_tasks()
by_id = {str(o.get('id')): int(o['idx']) for o in tasks.values()}
runs = nlt.DEFAULT_RUNS

buckets = collections.Counter()
detail = []
for entry in trace['per_task']:
    tid = entry['task_id']
    work = os.path.join(runs, tid)
    path = os.path.join(work, 'checklist.yaml')
    plan = ''
    if os.path.isfile(path):
        plan = ep.norm(open(path, encoding='utf-8', errors='replace').read())
    a_in = a_out = 0
    for miss in entry.get('missing') or []:
        if miss.get('layer') != 'absent':
            continue
        s = nlt.span_key(miss['span'])
        if not s:
            continue
        if s and s in plan:
            a_in += 1
        else:
            a_out += 1
    buckets['absent'] += a_in + a_out
    buckets['absent_in_plan'] += a_in
    buckets['absent_not_in_plan'] += a_out
    detail.append((entry['idx'], tid, a_in, a_out))

tot = buckets['absent']
print(f"absent names: {tot}")
print(f"  & mentioned in the agent's own plan : {buckets['absent_in_plan']:5d} = {buckets['absent_in_plan']/tot:.3f}  (execution gap)")
print(f"  & NOT in the plan                   : {buckets['absent_not_in_plan']:5d} = {buckets['absent_not_in_plan']/tot:.3f}  (discovery gap)")
print('\n per task (idx id in_plan not_in_plan), first 15:')
for idx, tid, a_in, a_out in sorted(detail)[:15]:
    print(f'   {idx:>3} {tid:<10} {a_in:>4} {a_out:>5}')
json.dump({'absent': tot, **{k: v for k, v in buckets.items() if k != 'absent'}},
          open('_analysis/absent_split.json', 'w'), ensure_ascii=False, indent=1)
