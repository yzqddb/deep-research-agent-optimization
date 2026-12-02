"""End-to-end check that prepare_chapter_bundle attaches claim_checklist.

Builds a throwaway report workspace (outline.json + two evidence notes, one
with a ``## KEY FACTS`` section and one without) and asserts that the returned
bundle carries the deterministic coverage checklist.
"""
import asyncio
import json
import os
import sys
import tempfile

REPO = '<HOST_WORKSPACE>/ms-agent/ms-agent'
sys.path.insert(0, os.path.join(REPO, 'projects', 'deep_research', 'v2'))
sys.path.insert(0, REPO)

from tools.report_tool import ReportTool  # noqa: E402

tmp = tempfile.mkdtemp(prefix='bundle_check_')
reports = os.path.join(tmp, 'reports')
chapters = os.path.join(reports, 'chapters')
notes = os.path.join(tmp, 'evidence', 'notes')
os.makedirs(chapters)
os.makedirs(notes)

outline = {
    'title': 'Coverage Test',
    'chapters': [{
        'chapter_id': 1,
        'title': 'Chapter One',
        'goals': ['assert everything'],
        'sections_description': '',
        'status': 'pending',
        'candidate_evidence': ['aaaaaa', 'bbbbbb'],
    }],
}
with open(os.path.join(reports, 'outline.json'), 'w', encoding='utf-8') as fh:
    json.dump(outline, fh)

with open(os.path.join(notes, 'note_aaaaaa.md'), 'w', encoding='utf-8') as fh:
    fh.write(
        '# Note\n\n## Metadata\n- Note ID: aaaaaa\n- Tags: health\n- Quality Score: 0.9\n'
        '\n## Content\n- **Rashtriya Swasthya Bima Yojana** covers 10 crore families.\n'
        '\n## KEY FACTS\n'
        '- Rashtriya Swasthya Bima Yojana covers 10 crore families in India.\n'
        '- Sehat Sahulat Programme covers 8 million families in Pakistan.\n')

with open(os.path.join(notes, 'note_bbbbbb.md'), 'w', encoding='utf-8') as fh:
    fh.write(
        '# Note\n\n## Metadata\n- Note ID: bbbbbb\n'
        '\n## Content\n【基础：土地公有与政府垄断一级市场】\n'
        '2021年土地出让收入 8.7 万亿元，占地方财政比重较高。\n'
        '- 地方政府依赖土地出让金：2021年约为 8.7 万亿元。\n'
        '\n## Summary\n- 总结：土地财政制度史。\n')

tool = ReportTool.__new__(ReportTool)
tool.output_dir = tmp
tool._reports_dir = 'reports'
tool._evidence_dir = 'evidence'
tool._lock_subdir = 'locks'

raw = asyncio.run(tool.prepare_chapter_bundle(1, []))
bundle = json.loads(raw)

print('status           :', bundle.get('status'))
print('evidence_count   :', bundle.get('evidence_count'))
print('bundle keys      :', sorted(bundle.keys()))
checklist = bundle.get('claim_checklist') or []
print('claim_checklist  :', len(checklist), 'entries')
for entry in checklist:
    print('   -', entry)
print('note present     :', bool(bundle.get('claim_checklist_note')))

assert bundle.get('status') == 'ok', bundle
assert checklist, 'claim_checklist missing or empty!'
assert any('Rashtriya Swasthya Bima Yojana' in e for e in checklist)
assert any('Sehat Sahulat' in e for e in checklist)
assert any('8.7' in e for e in checklist)
assert not any(e.endswith(('：', ':')) for e in checklist), checklist
assert not any('Note ID' in e for e in checklist), checklist
print('\nOK: claim_checklist is attached to the bundle.')
