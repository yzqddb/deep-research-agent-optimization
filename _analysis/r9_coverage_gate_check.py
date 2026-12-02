#!/usr/bin/env python3
"""R9 coverage-gate pilot: fact-coverage reflection loop, measured honestly.

ARTIFACT HEADER -- READ THIS FIRST
----------------------------------
**A rise in `coverage` alone is ALREADY KNOWN TO BE NON-PREDICTIVE in this
project.**  `_analysis/coverage_validate.py` -> `_analysis/coverage_validate.json`
computed per-task `fact_coverage` for existing arms and correlated it with the
judge's per-task score: **r = -0.03 (t = -0.32)**.  `_analysis/TRANSFERABLE_
PLAYBOOK.md` (section 0.1 table) lists the facts-coverage gate under "what does
not work (all r ~ 0)" and keeps it only so the negative result stays
reproducible.  Therefore `fact_coverage` is reported here as a **DIAGNOSTIC**,
never as the outcome.

The PRIMARY readout is **quoted-span recall**: the rubric literally quotes the
entity/string it requires ("Correctly list India's program: 'Rashtriya Swasthya
Bima Yojana'"); does that exact normalised string appear in the report?  This is
the validated free leading indicator in this project: r = +0.30 (t = 3.54)
overall, info_recall r = +0.43 (t = 5.00) -- TRANSFERABLE_PLAYBOOK.md section 0.1.

The implementation is REUSED, not rewritten: `_analysis/enum_probe.py` supplies
`_QUOTE_RE`, `norm()`, `quoted_spans()` and `probe()` (span presence with the
strip-URLs / normalise discipline), and `enum_probe.load_tasks()` reads the
per-criterion rubric from
`DeepResearch Bench II/DeepResearch-Bench-II/tasks_and_rubrics.jsonl`.
Per playbook section 0.2, citation markers (`[14]`, `2014`) are stripped before
any number test so the metric cannot be fooled by citation indices.

What the pilot does, per task:
  1. DIAGNOSTIC   fact_coverage on the actual `final_report.md` (calibration).
  2. PRIMARY      quoted-span recall on the actual `final_report.md`.
  3. TREATMENT    feed `build_reflection('en', result, limit=18)` plus the report
                  to the judge/report LLM once; save the reply as
                  `_pilot/r9_reports/<task>.revised.md` (final_report.md untouched).
  4. PRIMARY      quoted-span recall on the revised report -> delta.
  5. DIAGNOSTIC   fact_coverage on the revised report -> delta.
  6. GUARD        numeric tokens in the revised report that are NOT in the notes.

Cost discipline: exactly one LLM call per task (<= 10 calls total).
Read-only on every `ms-agent-*` tree; no Tavily.
"""
from __future__ import annotations

import json
import os
import re
import statistics
import sys
import time
import urllib.error
import urllib.request

B = '<HOST_WORKSPACE>'
BT = os.path.join(B, 'DeepResearch Bench II', 'DeepResearch-Bench-II')
RES = os.path.join(
    B, 'ms-agent', 'ms-agent', 'eval', 'dr_bench', 'results',
    'runs_r7', 'ms_deepresearch_v2_r7')
R7 = os.path.join(B, 'ms-agent-r7')
R7_V2 = os.path.join(R7, 'projects', 'deep_research', 'v2')
ANALYSIS = os.path.join(B, '_analysis')
OUT_JSON = os.path.join(ANALYSIS, 'results', 'r9_coverage_gate_check.json')
REVISED_DIR = os.path.join(B, '_pilot', 'r9_reports')

for path in (R7, R7_V2, ANALYSIS):
    if path not in sys.path:
        sys.path.insert(0, path)

from callbacks.fact_coverage import (  # noqa: E402
    _iter_number_tokens, build_reflection, evaluate, load_note_texts)
import enum_probe  # noqa: E402

# 6 workdirs spanning small/medium/large notes sets.
# (dir, idx, expected notes count, expected final_report chars).
# Selection rule: notes count spread over 2..48, every final report < 60k chars
# (so one LLM call is affordable), AND every task carries >= 33 rubric-quoted
# spans so the PRIMARY metric actually has signal -- `task43` (2 spans) and
# `task84` (info_recall 0/85) were dropped for that reason.  Chars are Python
# str lengths, not byte sizes.  notes/idx/len all re-asserted at run time below.
TASK_DIRS = [
    ('task47', 119, 2, 9320),    # small
    ('task92', 112, 7, 32058),   # small
    ('task46', 122, 11, 18446),  # medium
    ('task49', 131, 14, 37413),  # medium
    ('task14', 33, 24, 33027),   # large
    ('task16+', 40, 48, 53154),  # large
]
MAX_REPORT_CHARS = 60000
REFLECTION_LIMIT = 18

REVISION_INSTRUCTION = (
    'You are revising a completed research report that failed a deterministic '
    'evidence-coverage check.\n\n'
    'Revise the report so that EVERY fact listed under "MACHINE CHECK" below is '
    'explicitly asserted in the report body as a declarative sentence containing '
    'BOTH its numeric value AND its context (the entity / period / scope it '
    'belongs to). Integrate each fact by extending the most relevant existing '
    'paragraph -- do not create empty filler sections, and keep everything else '
    'in the report unchanged (same structure, same wording where it is already '
    'correct, same citation numbering).\n'
    'Do not soften a known number into vague wording, and do not invent any '
    'number that is not supported by the existing report or the MACHINE CHECK '
    'list.\n\n'
    'Return ONLY the complete revised report as markdown, with no preamble, no '
    'explanation and no code fence.\n\n')

# Citation markers / URLs must not be able to satisfy a numeric test
# (TRANSFERABLE_PLAYBOOK.md section 0.2: the 52.7% -> 31% "already in report" lesson).
_CITE_RE = re.compile(r'\[[^\]]{0,60}\]')


# --- env / LLM --------------------------------------------------------------

def parse_env(path):
    env = {}
    with open(path, 'r', encoding='utf-8') as handle:
        for line in handle:
            line = line.strip()
            if not line or line.startswith('#') or '=' not in line:
                continue
            key, value = line.split('=', 1)
            env[key.strip()] = value.strip().strip('"').strip("'")
    return env


def llm_chat(url, key, model, prompt, max_tokens, timeout=1200):
    """One OpenAI-compatible chat completion. Returns (text, usage)."""
    body = {
        'model': model,
        'messages': [{'role': 'user', 'content': prompt}],
        'max_completion_tokens': max_tokens,
    }
    request = urllib.request.Request(
        url, data=json.dumps(body).encode('utf-8'),
        headers={'Authorization': f'Bearer {key}',
                 'Content-Type': 'application/json'})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        payload = json.loads(response.read().decode('utf-8'))
    text = (payload['choices'][0]['message'].get('content') or '').strip()
    if text.startswith('```'):
        lines = text.split('\n')
        if lines and lines[0].startswith('```'):
            lines = lines[1:]
        if lines and lines[-1].strip().startswith('```'):
            lines = lines[:-1]
        text = '\n'.join(lines).strip()
    return text, (payload.get('usage') or {})


# --- metrics ----------------------------------------------------------------

def idx_map():
    """dir name -> 1-based line number in _pilot/drb2_query.jsonl (authoritative)."""
    out = {}
    with open(os.path.join(B, '_pilot', 'drb2_query.jsonl'), encoding='utf-8') as handle:
        for line_no, line in enumerate(handle, 1):
            line = line.strip()
            if line:
                out[json.loads(line)['id']] = line_no
    return out


def span_recall(tasks_all, idx, text):
    """Reuse enum_probe: per-dim + ALL quoted-span recall for one report."""
    result = enum_probe.probe({idx: text}, tasks_all, only=[idx])
    row = result['per_idx'].get(idx)
    if not row:
        return None
    spans = present = 0
    per_dim = {}
    for dim in enum_probe.DIMS:
        entry = row.get(dim) or {}
        per_dim[dim] = {
            'spans': entry.get('spans', 0),
            'present': entry.get('present', 0),
            'recall': entry.get('recall'),
            'missing': (entry.get('missing') or [])[:12],
        }
        spans += entry.get('spans', 0)
        present += entry.get('present', 0)
    per_dim['ALL'] = {
        'spans': spans,
        'present': present,
        'recall': (present / spans) if spans else None,
    }
    return per_dim


def numbers_in(text):
    return {number for _, _, number, _ in _iter_number_tokens(text)}


def faithfulness(workdir, revised_text):
    """Numeric tokens in the revised report that are absent from the notes store."""
    note_texts = load_note_texts(workdir, 'evidence', None)
    note_numbers = set()
    for body in note_texts.values():
        note_numbers |= numbers_in(body)
    cleaned = _CITE_RE.sub(' ', revised_text)
    revised_numbers = numbers_in(cleaned)
    invented = sorted(revised_numbers - note_numbers, key=lambda n: (-len(n), n))
    return {
        'notes_with_numbers': len(note_numbers),
        'revised_numbers_total': len(revised_numbers),
        'invented_numbers': invented[:60],
        'invented_count': len(invented),
    }


# --- main -------------------------------------------------------------------

def main():
    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    os.makedirs(REVISED_DIR, exist_ok=True)

    env = parse_env(os.path.join(BT, '.env'))
    url = env['OPENAI_API_URL']
    key = env['OPENAI_API_KEY']
    model = env.get('OPENAI_MODEL', 'gpt-5.6-terra')
    max_tokens = int(float(env.get('OPENAI_MAX_OUTPUT_TOKENS', '32768')))

    mapping = idx_map()
    tasks_all = enum_probe.load_tasks()
    rubric_idx = {}
    with open(os.path.join(BT, 'tasks_and_rubrics.jsonl'), encoding='utf-8') as handle:
        for line in handle:
            line = line.strip()
            if line:
                obj = json.loads(line)
                rubric_idx[str(obj.get('id'))] = int(obj['idx'])

    rows = []
    for task, idx, exp_notes, exp_chars in TASK_DIRS:
        workdir = os.path.join(RES, task)
        note_dir = os.path.join(workdir, 'evidence', 'notes')
        notes_count = len([n for n in os.listdir(note_dir) if n.endswith('.md')])
        report_path = os.path.join(workdir, 'final_report.md')
        with open(report_path, encoding='utf-8') as handle:
            report = handle.read()

        # idx sanity: drb2_query order must agree with the rubric file
        assert mapping[task] == idx == rubric_idx[task], (task, mapping.get(task), idx)
        assert notes_count == exp_notes and abs(len(report) - exp_chars) < 2000, \
            (task, notes_count, len(report))

        row = {
            'task': task, 'idx': idx, 'workdir': workdir,
            'notes_count': notes_count, 'report_chars': len(report),
        }
        if len(report) > MAX_REPORT_CHARS:
            row['skipped'] = f'report {len(report)} chars > {MAX_REPORT_CHARS}'
            rows.append(row)
            continue

        # 1 + 2: calibration, diagnostic + primary
        calib = evaluate(workdir, report)
        row['calibration'] = {
            'facts_total': calib['facts_total'],
            'facts_missing': calib['facts_missing'],
            'coverage': calib['coverage'],
            'notes_considered': calib['notes_considered'],
        }
        row['span_recall_before'] = span_recall(tasks_all, idx, report)

        # 3: treatment -> one LLM call
        reflection = build_reflection('en', calib, limit=REFLECTION_LIMIT)
        prompt = (REVISION_INSTRUCTION + 'CURRENT REPORT:\n\n' + report
                  + '\n\n=== MACHINE CHECK ===\n\n' + reflection)
        row['reflection_chars'] = len(reflection)
        row['prompt_chars'] = len(prompt)
        started = time.time()
        try:
            revised, usage = llm_chat(url, key, model, prompt, max_tokens)
            row['latency_s'] = round(time.time() - started, 1)
            row['usage'] = {
                'prompt_tokens': usage.get('prompt_tokens'),
                'completion_tokens': usage.get('completion_tokens'),
                'total_tokens': usage.get('total_tokens'),
            }
        except (urllib.error.HTTPError, urllib.error.URLError, OSError, KeyError) as exc:
            row['error'] = f'{type(exc).__name__}: {str(exc)[:300]}'
            rows.append(row)
            continue

        revised_path = os.path.join(REVISED_DIR, f'{task}.revised.md')
        with open(revised_path, 'w', encoding='utf-8') as handle:
            handle.write(revised)
        row['revised_path'] = revised_path
        row['revised_chars'] = len(revised)

        # 4 + 5 + 6
        after = evaluate(workdir, revised)
        before_numbers = {f['number'] for f in calib['missing']}
        after_missing = {f['number'] for f in after['missing']}
        row['revision'] = {
            'facts_total': after['facts_total'],
            'facts_missing': after['facts_missing'],
            'coverage': after['coverage'],
            'coverage_delta': after['coverage'] - calib['coverage'],
            'missing_before': calib['facts_missing'],
            'missing_after': after['facts_missing'],
            'moved_missing_to_asserted': len(before_numbers - after_missing),
            'newly_missing': len(after_missing - before_numbers),
        }
        row['span_recall_after'] = span_recall(tasks_all, idx, revised)
        row['faithfulness'] = faithfulness(workdir, revised)
        rows.append(row)

    done = [r for r in rows if 'revision' in r]

    def mean_of(items, getter):
        values = [getter(r) for r in items]
        values = [v for v in values if v is not None]
        return statistics.mean(values) if values else None

    def all_recall(r, key):
        entry = (r.get(key) or {}).get('ALL')
        return entry.get('recall') if entry else None

    summary = {
        'tasks_attempted': len(rows),
        'tasks_with_revision': len(done),
        'coverage_before_mean': mean_of(done, lambda r: r['calibration']['coverage']),
        'coverage_after_mean': mean_of(done, lambda r: r['revision']['coverage']),
        'coverage_delta_mean': mean_of(done, lambda r: r['revision']['coverage_delta']),
        'span_recall_before_mean': mean_of(done, lambda r: all_recall(r, 'span_recall_before')),
        'span_recall_after_mean': mean_of(done, lambda r: all_recall(r, 'span_recall_after')),
        'span_recall_delta_mean': None,
        'invented_numbers_total': sum(r['faithfulness']['invented_count'] for r in done),
        'tasks_with_invented_numbers': sum(1 for r in done if r['faithfulness']['invented_count']),
        'total_tokens': sum((r.get('usage') or {}).get('total_tokens') or 0 for r in done),
        'total_prompt_tokens': sum((r.get('usage') or {}).get('prompt_tokens') or 0 for r in done),
        'total_completion_tokens': sum((r.get('usage') or {}).get('completion_tokens') or 0 for r in done),
    }
    deltas = [all_recall(r, 'span_recall_after') - all_recall(r, 'span_recall_before')
              for r in done
              if all_recall(r, 'span_recall_before') is not None
              and all_recall(r, 'span_recall_after') is not None]
    summary['span_recall_delta_mean'] = statistics.mean(deltas) if deltas else None

    payload = {
        'header': {
            'artifact': 'r9_coverage_gate_check',
            'primary_metric': 'quoted-span recall (enum_probe) -- validated '
                              'r=+0.30 (t=3.54); info_recall r=+0.43 (t=5.00)',
            'secondary_diagnostic': 'fact_coverage (callbacks/fact_coverage.py) '
                                    '-- FALSIFIED as a predictor: r=-0.03 (t=-0.32), '
                                    'TRANSFERABLE_PLAYBOOK.md section 0.1',
            'warning': 'A rise in coverage alone is known to be non-predictive in '
                       'this project; do not read the coverage delta as a score gain.',
            'model': model,
            'reflection_limit': REFLECTION_LIMIT,
            'report_max_chars': MAX_REPORT_CHARS,
            'citation_markers_stripped_before_number_tests': True,
        },
        'summary': summary,
        'per_task': rows,
    }
    with open(OUT_JSON, 'w', encoding='utf-8') as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2)

    print(f'wrote {OUT_JSON}')
    print(json.dumps(summary, indent=2))
    for row in rows:
        if 'revision' in row:
            print(f"  {row['task']:>8} notes={row['notes_count']:>3} "
                  f"cov {row['calibration']['coverage']:.3f}->{row['revision']['coverage']:.3f} "
                  f"span {all_recall(row,'span_recall_before')}->{all_recall(row,'span_recall_after')} "
                  f"invented={row['faithfulness']['invented_count']} "
                  f"tok={(row.get('usage') or {}).get('total_tokens')}")
        elif 'error' in row:
            print(f"  {row['task']:>8} ERROR {row['error']}")
        else:
            print(f"  {row['task']:>8} skipped: {row.get('skipped')}")


if __name__ == '__main__':
    main()
