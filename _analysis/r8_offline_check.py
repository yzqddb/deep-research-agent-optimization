#!/usr/bin/env python
"""Offline validation of the rejected r8 "note-side value recovery" design.

Purpose
-------
r8 was approved as a single-variable intervention at the NOTE-WRITING step:
recover the numeric and table content that already sits in a note's ``## Content``
into its ``## KEY FACTS`` section, so the reporter's assertion worklist sees it.

This script tests that design WITHOUT spending a single credit, and records the
measurement that killed it, plus the measurement that explains the r6/r7 nulls:

1. Coverage test - for every one of the 132 tasks, build the reporter's assertion
   worklist (``report_tool.build_assertion_worklist``) from the real r7 evidence
   store under four variants, and measure how many rubric criteria that carry
   numbers have ALL of those numbers present in the worklist:

       orig30  original notes, char_budget=30000   (what r7 actually ran)
       orig60  original notes, char_budget=60000
       rec30   recovery variant applied, char_budget=30000  (the r8 design)
       tab30   table-rows-only recovery, char_budget=30000

2. Churn test - how many of the original worklist claims the recovery displaces
   (the worklist is a zero-sum container capped by ``char_budget``).

3. Assertion-rate test - the decisive one. For each task, what fraction of the
   numeric worklist claims does the *finished r7 report* actually assert
   (all of the claim's numeric tokens appear in the report text)? Reported
   overall and by quintile of worklist length, with the Pearson correlation.

The recovery function is reproduced locally (not imported from the r8 tree) so
this script keeps reproducing after that tree is reverted.

Usage:  "$B/ms-agent/venv/bin/python" _analysis/r8_offline_check.py
Writes: _analysis/results/r8_offline_validation.json
"""

import json
import os
import re
import shutil
import statistics
import sys

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BT = os.path.join(B, 'DeepResearch Bench II', 'DeepResearch-Bench-II')
REPO = os.path.join(B, 'ms-agent-r7')            # unchanged worklist + evidence_tool
sys.path.insert(0, REPO)
from projects.deep_research.v2.tools import report_tool as rt  # noqa: E402

RES = os.path.join(B, 'ms-agent/ms-agent/eval/dr_bench/results/runs_r7'
                      '/ms_deepresearch_v2_r7')
REPORTS = os.path.join(BT, 'report_r7/ms_deepresearch_v2_r7')
QUERY = os.path.join(B, '_pilot/drb2_query.jsonl')
WORK = os.path.join(B, '_pilot/sim_r8_offline')
OUT = os.path.join(B, '_analysis/results/r8_offline_validation.json')

KF = '## KEY FACTS'
TABLE_ROW = re.compile(r'^\s*\|.*\|\s*$')
SENT_SPLIT = re.compile(r'(?<=[.!?。！？])\s+')
NUM = re.compile(r'\d+(?:[.,]\d+)?')
VALUE_HINT = re.compile(
    r'(%|×|percent|p\.p\.|pp\b|million|billion|bn\b|kg|km|cm|mm|ml|tonne|USD|EUR|'
    r'CNY|RMB|GDP|万|亿|年|月|日)')
YEAR = re.compile(r'\b(19|20)\d\d\b')


def recover_key_facts(content, max_extra=8, growth_cap=0.40):
    """The rejected r8 recovery, byte-for-byte logic (see _analysis/RUNBOOK_rounds.md §79)."""
    if not content:
        return content
    head, sep, kf_body = content.partition(KF)
    existing = [ln for ln in kf_body.split('\n') if ln.lstrip().startswith('- ')]
    known = set()
    for ln in existing:
        known.update(NUM.findall(ln))
    extra = []
    for ln in head.split('\n'):
        if TABLE_ROW.match(ln):
            cand = '- ' + ln.strip()
            if cand not in existing and cand not in extra:
                extra.append(cand)
    for sent in SENT_SPLIT.split(head):
        sent = ' '.join(sent.split())
        if len(sent) < 20:
            continue
        toks = set(NUM.findall(sent))
        if toks and toks <= known:
            continue
        if not (toks or YEAR.search(sent)):
            continue
        if not VALUE_HINT.search(sent):
            continue
        cand = '- ' + sent
        if cand not in existing and cand not in extra:
            extra.append(cand)
    budget = max(2, min(max_extra, int(growth_cap * len(existing)))) if existing else max_extra
    extra = extra[:budget]
    if not extra:
        return content
    if sep:
        return head + KF + '\n' + '\n'.join(extra) + '\n' + kf_body
    return content.rstrip() + '\n\n' + KF + '\n' + '\n'.join(extra) + '\n'


def table_only(content):
    """Same recovery restricted to verbatim table rows."""
    if not content:
        return content
    head, sep, kf_body = content.partition(KF)
    existing = [ln for ln in kf_body.split('\n') if ln.lstrip().startswith('- ')]
    extra = []
    for ln in head.split('\n'):
        if TABLE_ROW.match(ln):
            cand = '- ' + ln.strip()
            if cand not in existing and cand not in extra:
                extra.append(cand)
    if not extra:
        return content
    budget = max(2, min(8, int(0.40 * len(existing)))) if existing else 8
    extra = extra[:budget]
    if sep:
        return head + KF + '\n' + '\n'.join(extra) + '\n' + kf_body
    return content.rstrip() + '\n\n' + KF + '\n' + '\n'.join(extra) + '\n'


def claim_lines(worklist):
    return [re.sub(r'^\d+\.\s*', '', ln).strip()
            for ln in worklist.split('\n') if re.match(r'^\d+\.\s', ln)]


def num_tokens(text):
    return set(NUM.findall(text))


def main():
    records = [json.loads(ln) for ln in open(os.path.join(BT, 'tasks_and_rubrics.jsonl'),
                                             encoding='utf-8')]
    rubric = {r['idx']: r['content']['rubric'] for r in records}
    query = [json.loads(ln) for ln in open(QUERY, encoding='utf-8')]
    dir_by_idx = {i + 1: row['id'] for i, row in enumerate(query)}

    # ---- materialise the two recovery variants -------------------------------
    shutil.rmtree(WORK, ignore_errors=True)
    added_lines = 0
    table_rows_added = 0
    non_verbatim_ws = 0
    for idx in range(1, 133):
        src = os.path.join(RES, dir_by_idx[idx], 'evidence', 'notes')
        if not os.path.isdir(src):
            raise SystemExit('missing notes dir for idx %d (%s)' % (idx, dir_by_idx[idx]))
        for tag, fn in (('rec', recover_key_facts), ('tab', table_only)):
            dst = os.path.join(WORK, tag, dir_by_idx[idx])
            os.makedirs(dst, exist_ok=True)
            for name in sorted(os.listdir(src)):
                if not name.endswith('.md'):
                    continue
                text = open(os.path.join(src, name), encoding='utf-8', errors='ignore').read()
                enriched = fn(text)
                open(os.path.join(dst, name), 'w', encoding='utf-8').write(enriched)
                if tag == 'rec':
                    flat = ' '.join(text.split())
                    before = set(l.strip() for l in text.split('\n'))
                    for line in enriched.split('\n'):
                        if not line.startswith('- ') or line.strip() in before:
                            continue
                        added_lines += 1
                        if TABLE_ROW.match(line[2:]):
                            table_rows_added += 1
                        if ' '.join(line[2:].split()) not in flat:
                            non_verbatim_ws += 1

    # ---- coverage + churn over the four variants -----------------------------
    variants = (('orig30', 'orig', 30000), ('orig60', 'orig', 60000),
                ('rec30', 'rec', 30000), ('tab30', 'tab', 30000))
    coverage = {}
    claim_sets = {}
    for name, src, budget in variants:
        total = with_all = with_any = 0
        claims = set()
        uniq_tok = set()
        for idx in range(1, 133):
            notes = (os.path.join(RES, dir_by_idx[idx], 'evidence', 'notes')
                     if src == 'orig' else os.path.join(WORK, src, dir_by_idx[idx]))
            worklist = rt.build_assertion_worklist(notes, char_budget=budget)
            toks = num_tokens(worklist)
            uniq_tok |= toks
            for claim in claim_lines(worklist):
                claims.add((dir_by_idx[idx], claim))
            for bucket in ('info_recall', 'analysis'):
                for criterion in rubric[idx][bucket]:
                    need = num_tokens(criterion)
                    if not need:
                        continue
                    total += 1
                    if need <= toks:
                        with_all += 1
                    if need & toks:
                        with_any += 1
        coverage[name] = {
            'char_budget': budget,
            'criteria_with_numbers': total,
            'all_tokens_present': with_all,
            'all_tokens_rate': round(100.0 * with_all / total, 1),
            'any_token_present': with_any,
            'any_token_rate': round(100.0 * with_any / total, 1),
            'claims': len(claims) if src == 'orig' or name != 'tab30' else len(claims),
            'distinct_numeric_tokens': len(uniq_tok),
        }
        claim_sets[name] = claims

    churn = {
        'orig30_claims': len(claim_sets['orig30']),
        'rec30_claims': len(claim_sets['rec30']),
        'claims_lost': len(claim_sets['orig30'] - claim_sets['rec30']),
        'claims_gained': len(claim_sets['rec30'] - claim_sets['orig30']),
        'displaced_pct_of_original': round(
            100.0 * len(claim_sets['orig30'] - claim_sets['rec30']) / len(claim_sets['orig30']), 1),
    }

    # ---- assertion rate of the finished r7 reports ---------------------------
    rows = []
    for idx in range(1, 133):
        notes = os.path.join(RES, dir_by_idx[idx], 'evidence', 'notes')
        report_path = os.path.join(REPORTS, 'idx-%d.md' % idx)
        if not (os.path.isdir(notes) and os.path.exists(report_path)):
            continue
        worklist = rt.build_assertion_worklist(notes)          # char_budget=30000
        report = ' '.join(open(report_path, encoding='utf-8', errors='ignore').read().split())
        reported = num_tokens(report)
        numeric = asserted = 0
        for claim in claim_lines(worklist):
            need = num_tokens(claim)
            if not need:
                continue
            numeric += 1
            if need <= reported:
                asserted += 1
        if numeric:
            rows.append({'idx': idx, 'claims': len(claim_lines(worklist)),
                         'numeric_claims': numeric, 'asserted': asserted,
                         'rate': asserted / numeric})

    def pearson(xs, ys):
        mx, my = statistics.mean(xs), statistics.mean(ys)
        cov = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
        den = (sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys)) ** 0.5
        return cov / den if den else 0.0

    ordered = sorted(rows, key=lambda r: r['claims'])
    quintile = len(ordered) // 5
    by_quintile = []
    for q in range(5):
        part = ordered[q * quintile:(q + 1) * quintile] if q < 4 else ordered[4 * quintile:]
        by_quintile.append({
            'quintile': q + 1,
            'tasks': len(part),
            'mean_claims': round(statistics.mean(r['claims'] for r in part), 1),
            'numeric_claims': sum(r['numeric_claims'] for r in part),
            'asserted': sum(r['asserted'] for r in part),
            'rate': round(100.0 * sum(r['asserted'] for r in part)
                          / sum(r['numeric_claims'] for r in part), 1),
        })
    total_numeric = sum(r['numeric_claims'] for r in rows)
    total_asserted = sum(r['asserted'] for r in rows)
    assertion = {
        'tasks': len(rows),
        'mean_claims': round(statistics.mean(r['claims'] for r in rows), 1),
        'numeric_claims': total_numeric,
        'asserted': total_asserted,
        'assertion_rate': round(100.0 * total_asserted / total_numeric, 1),
        'pearson_claims_vs_rate': round(pearson([r['claims'] for r in rows],
                                                [r['rate'] for r in rows]), 3),
        'by_quintile': by_quintile,
    }

    payload = {
        'note': ('Offline validation of the rejected r8 note-side value recovery. '
                 'Produced by _analysis/r8_offline_check.py; no generation arm was run.'),
        'recovery_applied': {
            'notes_scanned': len([1 for idx in range(1, 133)
                                  for _ in os.listdir(os.path.join(RES, dir_by_idx[idx],
                                                                   'evidence', 'notes'))]),
            'added_lines': added_lines,
            'table_rows_added': table_rows_added,
            'non_verbatim_after_whitespace_normalisation': non_verbatim_ws,
        },
        'coverage': coverage,
        'churn': churn,
        'assertion_rate_r7_reports': assertion,
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8') as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=2)
        fh.write('\n')
    print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
