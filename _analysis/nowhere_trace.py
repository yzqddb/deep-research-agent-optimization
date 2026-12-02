"""Where exactly does a missed rubric fact die?

Four tiers are probed for each missed criterion, using the criterion's rarest
(distinctive) tokens:

    raw    -- the searcher's retrieved material: search_result_*.{json,md} plus
              .ms_agent/web_search/* under the task workdir
    notes  -- evidence/notes/note_*.md (the durable evidence store)
    report -- reports/report.md (what the judge reads)

Per criterion we count how many of its rare tokens appear in each tier, then
label the criterion by the deepest tier it reached:

    retrieved_not_persisted   raw yes, notes no   -> evidence-persistence loss
    persisted_not_written     notes yes, report no -> evidence-to-text loss
    written_still_zero        report yes          -> assertion / judge strictness
    never_retrieved           nowhere             -> search-coverage loss
"""
from __future__ import annotations

import json
import os
import re
import sys
from collections import Counter

BENCH = '<HOST_WORKSPACE>/DeepResearch Bench II/DeepResearch-Bench-II'
REPO = '<HOST_WORKSPACE>/ms-agent/ms-agent'
RUNS = os.path.join(REPO, 'eval/dr_bench/results/runs_baseline/ms_deepresearch_v2_baseline')
RESULT = os.path.join(BENCH, 'result_ms_deepresearch_v2_baseline.jsonl')

WORD_RE = re.compile(r"[A-Za-z][A-Za-z0-9\-']{4,}")
CJK_RE = re.compile(r'[\u4e00-\u9fff]{2,6}')
STOP = {
    'that', 'with', 'from', 'this', 'which', 'their', 'there', 'these', 'those',
    'have', 'been', 'were', 'will', 'would', 'should', 'could', 'about', 'into',
    'than', 'then', 'when', 'where', 'while', 'also', 'such', 'more', 'most',
    'other', 'some', 'each', 'both', 'only', 'over', 'under', 'between', 'must',
    'does', 'using', 'used', 'including', 'include', 'include', 'based',
}


def tokens(text):
    out = []
    for word in WORD_RE.findall(text):
        low = word.lower()
        if low in STOP:
            continue
        out.append(low)
    for run in CJK_RE.findall(text):
        out.append(run)
    return out


def load_criteria():
    items = []
    with open(os.path.join(BENCH, 'tasks_and_rubrics.jsonl'), encoding='utf-8') as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            idx = int(obj['idx'])
            rubric = (obj.get('content') or {}).get('rubric') or {}
            for dim, entries in rubric.items():
                for text in entries or []:
                    items.append((idx, dim, text))
    return items


def load_missed(path):
    missed = {}
    with open(path, encoding='utf-8') as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            idx = int(obj['idx'])
            scores = (obj.get('result') or {}).get('scores') or {}
            for dim, criteria in scores.items():
                for text, payload in criteria.items():
                    if isinstance(payload, dict) and payload.get('score') != 1:
                        missed[(idx, dim, text)] = payload.get('reason', '')
    return missed


def read_dir_blob(root, patterns, cap=40_000_000, skip_parts=()):
    chunks = []
    total = 0
    if not os.path.isdir(root):
        return ''
    for base, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in skip_parts]
        for name in files:
            if not any(name.endswith(p) for p in patterns):
                continue
            if name in ('final_report.md',):
                continue
            path = os.path.join(base, name)
            try:
                if os.path.getsize(path) > 8_000_000:
                    continue
                with open(path, encoding='utf-8', errors='ignore') as handle:
                    text = handle.read()
            except OSError:
                continue
            chunks.append(text)
            total += len(text)
            if total >= cap:
                return '\n'.join(chunks)
    return '\n'.join(chunks)


def scan_dir_tokens(root, patterns, wanted):
    """Return the subset of `wanted` found in any file under root (early exit)."""
    found = set()
    remaining = set(wanted)
    if not os.path.isdir(root) or not remaining:
        return found
    for base, _dirs, files in os.walk(root):
        for name in files:
            if not any(name.endswith(p) for p in patterns):
                continue
            path = os.path.join(base, name)
            try:
                if os.path.getsize(path) > 40_000_000:
                    continue
                with open(path, encoding='utf-8', errors='ignore') as handle:
                    text = handle.read().lower()
            except OSError:
                continue
            for token in list(remaining):
                if token in text:
                    found.add(token)
                    remaining.discard(token)
            if not remaining:
                return found
    return found


def main():
    items = load_criteria()
    df = Counter()
    for _idx, _dim, text in items:
        for token in set(tokens(text)):
            df[token] += 1
    missed = load_missed(RESULT)

    idx_to_task = {}
    with open(os.path.join(BENCH, 'tasks_and_rubrics.jsonl'), encoding='utf-8') as handle:
        for line in handle:
            line = line.strip()
            if line:
                obj = json.loads(line)
                idx_to_task[int(obj['idx'])] = obj['id']

    limit_tasks = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    keep = set(sorted(idx_to_task)[:limit_tasks]) if limit_tasks else None

    # group the missed criteria per task, precomputing each criterion's rare tokens
    by_idx = {}
    for idx, dim, text in items:
        if (idx, dim, text) not in missed:
            continue
        if keep is not None and idx not in keep:
            continue
        rare = [t for t in set(tokens(text)) if df[t] <= 5]
        by_idx.setdefault(idx, []).append((dim, rare))

    buckets = Counter()
    bucket_by_dim = {}
    done = 0
    for idx in sorted(by_idx):
        entries = by_idx[idx]
        work = os.path.join(RUNS, idx_to_task.get(idx, ''))
        wanted = set()
        for _dim, rare in entries:
            wanted.update(rare)

        notes = read_dir_blob(os.path.join(work, 'evidence'), ('.md',)).lower()
        report = ''
        for cand in (os.path.join(work, 'reports/report.md'),
                     os.path.join(work, 'final_report.md')):
            if os.path.isfile(cand):
                with open(cand, encoding='utf-8', errors='ignore') as handle:
                    report = handle.read()
                break
        report = report.lower()

        found_notes = {t for t in wanted if t in notes}
        found_report = {t for t in wanted if t in report}
        rest = wanted - found_notes - found_report
        # the real "did we ever fetch it" tier: raw page bodies kept by the web_search tool
        found_fetched = scan_dir_tokens(
            os.path.join(work, '.ms_agent', 'web_search'), ('.md',), rest)
        done += 1

        for dim, rare in entries:
            if not rare:
                label = 'no_rare_token'
            elif any(t in found_report for t in rare):
                label = 'written_still_zero'
            elif any(t in found_notes for t in rare):
                label = 'persisted_not_written'
            elif any(t in found_fetched for t in rare):
                label = 'retrieved_not_persisted'
            else:
                label = 'never_retrieved'
            buckets[label] += 1
            bucket_by_dim.setdefault(dim, Counter())[label] += 1

    total = sum(buckets.values())
    print(f'criteria examined: {total}  (tasks scanned: {done})')
    for label, count in buckets.most_common():
        print(f'  {label:26s} {count:6d}  {count / max(1, total):6.2%}')
    print()
    for dim, counts in sorted(bucket_by_dim.items()):
        subtotal = sum(counts.values())
        print(f'{dim} (n={subtotal})')
        for label, count in counts.most_common():
            print(f'  {label:26s} {count:6d}  {count / max(1, subtotal):6.2%}')


if __name__ == '__main__':
    main()
