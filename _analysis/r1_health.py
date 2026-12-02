#!/usr/bin/env python3
"""Health check for a running ms-agent deep-research arm.

    r1_health.py [RUN_ROOT] [--csv out.csv]

For every task directory under RUN_ROOT it reports the signals that decide
whether the R1 changes actually took effect on the trajectory:

  * `bundle`  -- calls to `report_generator---prepare_chapter_bundle`
  * `chap`    -- calls to `report_generator---commit_chapter`
  * `assemble`-- calls to `report_generator---assemble_draft`
  * `guard`   -- `[WORKFLOW GUARD]` injections (deterministic workflow guard)
  * `checklist` -- `claim_checklist` occurrences (the R1 evidence->claim channel)
  * `keyfacts`  -- notes whose markdown contains a KEY FACTS heading
  * `notes`     -- notes written
  * `report`    -- bytes of final_report.md, else reports/report.md
  * `rounds`    -- `max round(N) exceeded` occurrences

The failure mode it is looking for (observed in pilot round 2, task1+):
bundle == 0 while the reporter burned its rounds on `get_note`.
"""
import argparse
import json
import os
import re
import sys

DEFAULT_ROOT = ('<HOST_WORKSPACE>/'
                'ms-agent/ms-agent/eval/dr_bench/results/runs_r1/'
                'ms_deepresearch_v2_r1')

KEY_FACTS_RE = re.compile(r'^[ \t]*(?:#{1,6}[ \t]*|\*{2}[ \t]*|\*[ \t]*)?'
                          r'KEY[ _]?FACTS', re.MULTILINE | re.IGNORECASE)
ROUND_RE = re.compile(r'max round\((\d+)\) exceeded')
NAMES_RE = re.compile(r'^[ \t]*(?:#{1,6}[ \t]*|\*{2}[ \t]*|\*[ \t]*)?'
                      r'NAMES?[ _]?(?:MENTIONED|ENTITIES|INVENTORY)',
                      re.MULTILINE | re.IGNORECASE)
COUNTERS = ('prepare_chapter_bundle', 'commit_chapter', 'assemble_draft',
            'get_note', 'list_notes', 'load_index', 'get_status')


def count_log(path):
    counts = {name: 0 for name in COUNTERS}
    guard = checklist = 0
    rounds = []
    if not os.path.isfile(path):
        return counts, guard, checklist, rounds
    with open(path, 'r', encoding='utf-8', errors='replace') as handle:
        for line in handle:
            trimmed = line.rstrip('\n')
            if 'report_generator---' in trimmed or 'evidence_store---' in trimmed:
                for name in COUNTERS:
                    if name in trimmed:
                        counts[name] += 1
            # The guard injects its text into the reporter's *messages* list, which is never
            # dumped to ms_agent.log -- so counting the `[WORKFLOW GUARD]` marker always
            # returned 0 and flatly contradicted the code. The observable trace is the
            # WARNING the callback emits: "ReporterCallback: workflow guard fired (...)".
            if 'workflow guard fired' in trimmed or '[WORKFLOW GUARD]' in trimmed:
                guard += 1
            if 'claim_checklist' in trimmed:
                checklist += 1
            match = ROUND_RE.search(trimmed)
            if match is not None:
                rounds.append(int(match.group(1)))
    return counts, guard, checklist, rounds


def count_notes(root):
    notes = key_facts = names = 0
    notes_dir = os.path.join(root, 'evidence', 'notes')
    if not os.path.isdir(notes_dir):
        return notes, key_facts, names
    for name in os.listdir(notes_dir):
        if not name.endswith('.md'):
            continue
        notes += 1
        try:
            with open(os.path.join(notes_dir, name), 'r', encoding='utf-8',
                      errors='replace') as handle:
                text = handle.read()
                if KEY_FACTS_RE.search(text):
                    key_facts += 1
                if NAMES_RE.search(text):
                    names += 1
        except OSError:
            pass
    return notes, key_facts, names


def report_bytes(root):
    # Order matters: mirror dr_bench_runner.py:_find_report_md, which reads the
    # top-level final_report.md first (reports/report.md is not even in its
    # candidate list). Sizing up reports/report.md here would report bytes the
    # judge never saw -- see RUNBOOK section 24.
    for rel in ('final_report.md', os.path.join('reports', 'report.md')):
        path = os.path.join(root, rel)
        if os.path.isfile(path):
            return os.path.getsize(path), rel
    return 0, '-'


def scan(run_root):
    rows = []
    if not os.path.isdir(run_root):
        return rows
    for task_id in sorted(os.listdir(run_root)):
        root = os.path.join(run_root, task_id)
        if not os.path.isdir(root):
            continue
        log = os.path.join(root, 'ms_agent.log')
        counts, guard, checklist, rounds = count_log(log)
        notes, key_facts, names = count_notes(root)
        size, source = report_bytes(root)
        rows.append({
            'task': task_id,
            'bundle': counts['prepare_chapter_bundle'],
            'chap': counts['commit_chapter'],
            'assemble': counts['assemble_draft'],
            'guard': guard,
            'checklist': checklist,
            'notes': notes,
            'keyfacts': key_facts,
            'names': names,
            'report': size,
            'report_src': source,
            'get_note': counts['get_note'],
            'rounds': sorted(set(rounds)),
        })
    return rows


def fmt_row(r):
    flags = []
    if r['report'] and r['bundle'] == 0 and r['chap'] == 0:
        flags.append('NO-PIPELINE')
    if r['report'] and r['bundle'] == 0 and not r['report_src'].startswith('reports'):
        flags.append('SALVAGED-REPORT')
    if r['keyfacts'] == 0 and r['notes'] > 0:
        flags.append('NO-KEYFACTS')
    if r['rounds']:
        flags.append('ROUND-LIMIT(%s)' % ','.join(str(x) for x in r['rounds']))
    return ('  {task:9s} bundle={bundle:<3d} chap={chap:<3d} asm={assemble:<2d} '
            'guard={guard:<2d} chk={checklist:<3d} notes={notes:<3d}/kf={keyfacts:<3d}/nm={names:<3d} '
            'report={report:<7d} {src:14s} {flags}').format(
        flags=','.join(flags), **dict(r, src=r['report_src']))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('run_root', nargs='?', default=DEFAULT_ROOT)
    parser.add_argument('--csv', default=None)
    parser.add_argument('--only-done', action='store_true',
                        help='only rows that produced a report file')
    args = parser.parse_args()

    rows = scan(args.run_root)
    if args.only_done:
        rows = [r for r in rows if r['report']]
    done = [r for r in rows if r['report']]
    piped = [r for r in done if r['bundle'] or r['chap']]
    total_kf = sum(r['keyfacts'] for r in rows)
    total_notes = sum(r['notes'] for r in rows)
    total_nm = sum(r['names'] for r in rows)
    print('run root: %s' % args.run_root)
    print('tasks on disk: %d   with report: %d   using pipeline: %d'
          % (len(rows), len(done), len(piped)))
    print('notes: %d   with KEY FACTS: %d (%.1f%%)   with NAMES: %d (%.1f%%)   '
          'guard injections: %d'
          % (total_notes, total_kf,
             100.0 * total_kf / total_notes if total_notes else 0.0,
             total_nm,
             100.0 * total_nm / total_notes if total_notes else 0.0,
             sum(r['guard'] for r in rows)))
    print()
    for row in rows:
        print(fmt_row(row))
    if args.csv:
        with open(args.csv, 'w', encoding='utf-8') as handle:
            handle.write(','.join(rows[0].keys()) + '\n' if rows else '')
            for row in rows:
                handle.write(','.join(str(row[k]) for k in row) + '\n')
        print('\nwrote %s' % args.csv)
    return 0


if __name__ == '__main__':
    sys.exit(main())
