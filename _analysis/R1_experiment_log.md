# R1 experiment log — ms-agent deep_research v2 on DeepResearch Bench II

## Baseline facts (frozen)

| arm | model name | total (macro) | result jsonl |
|---|---|---|---|
| baseline (clean) | `ms_deepresearch_v2_baseline` | **0.422333** | `DeepResearch-Bench-II/result_ms_deepresearch_v2_baseline.jsonl` |
| failed attempt P0 | `ms_deepresearch_v2_p0_v2_20` | 0.416980 | `.../result_ms_deepresearch_v2_p0_v2_20.jsonl` |

- Judge protocol for every arm in this log: `run_evaluation.py --pdf_dir report_<arm> --out_jsonl <new file> --chunk_size 8 --max_workers 5`
  (`--out_jsonl` opens in append mode with no dedup, so every run needs a fresh file).
- Per-task score = `ones / items`; arm total = arithmetic mean over the 132 tasks (macro).
- The 9409 paired rubric items of the two historical arms show a **17.67% churn rate** (869 regressions
  vs 794 gains), so the p0-vs-baseline difference (−0.0054) is inside the noise, and the P0 arm also
  crossed the 2026-11-11 infrastructure fix. Only the clean `0.422333` baseline is used as the control.

## Diagnosis that motivated R1

Measured on the baseline arm (all scripts under `_analysis/`):

1. Failure is *not* missing topic coverage. Sampling the judge `reason` field of items scored 0 shows a
   single recurring sentence: "the article discusses the topic but does not state <the specific item>".
   Classified: `other` 2896 / `absent` 2455 / `partial_mention` 67 — semantically the same failure.
2. **Whole families of interventions are ruled out by measurement:**
   - *retrieved-fact coverage* → score: `r = −0.028` (fact_coverage) and `r = −0.003` (assertion_audit);
   - *report length* → score: `r(log chars, total) = +0.022`, non-monotone across quartiles;
   - *retrieval fan-out* → score: `r = +0.110 / +0.128`, paired Δ `r = −0.041`.
3. Quoted rubric spans (the entity names the judge literally checks) — 3820 spans over 132 tasks:
   - exact name present in the report: **31.2%**
   - present in the notes but absent from the report: **3.7%**
   - absent from both: **65.1%**
   Of that 65.1%, component-word analysis shows **59.1% have their *concept* already discussed in the
   report** (11.5% are genuinely nowhere). So ~70–76% of the exactly-named required items are
   *discussed but not named* — the pipeline talks about the topic and never asserts the canonical item.
4. Two-stage loss inside the pipeline is small (bodies→notes 5.4%, notes→report 5.5%). The loss happens
   at *naming*: the evidence cards record generic discussion instead of the enumerated proper names.

⇒ Hypothesis: the agent never plans for **name-level enumeration**, and neither the search
instructions nor the report protocol demand that the canonical names be carried through.

## R1 changes (all four are cheap and independently revertible)

| # | file | change |
|---|---|---|
| 1 | `projects/deep_research/v2/prompts/researcher/en/thinking.txt` | "Enumerate before you search" in Phase 1; every delegation must carry its item list and require verbatim names, with targeted follow-up for missing items; Phase 3 review walks the coverage list item by item |
| 2 | `projects/deep_research/v2/prompts/searcher/en/gpt5.txt` | `# Evidence Card Completeness Protocol` — verbatim enumerations, no compressed figures, every entity attribute, and every card ends with `## KEY FACTS` (written literally in uppercase even for non-English cards) |
| 3 | `projects/deep_research/v2/prompts/reporter/en/gpt5.txt` | `# Exhaustive Assertion Protocol` — one explicit assertion per claim, complete enumerations, no downgrading exact values to qualifiers, canonical names verbatim (no paraphrase / translation / abbreviation), every requested table cell filled |
| 4 | `projects/deep_research/v2/tools/report_tool.py` | `_extract_key_facts()` parses each card's `## KEY FACTS` (case/level/bold tolerant, falls back to the `## Content` bullets, drops metadata and section-label noise) and attaches the result as `claim_checklist` to every `prepare_chapter_bundle` payload (600 claims / 40 000 chars budget) |

Change 4 had a real defect that was caught by an end-to-end test (`_analysis/test_bundle_checklist.py`):
`claim_checklist` was never assigned to the bundle, and the parser was fed the *parsed* note content
(`_parse_note_from_md` strips headings, so it can never see `## KEY FACTS`) instead of the raw markdown.
Both are fixed; the test now returns the four expected claims.

## Freeze / provenance

- Repo HEAD during the whole experiment: `5cd685af7e458b74f37dcc84c7728ab27038be58` (branch `exp-r1`).
- `_freeze/baseline_*.{diff,hashes.txt,head.txt}` — the frozen control (infrastructure fixes only).
- `_freeze/r1_worktree.diff`, `_freeze/r1_status.txt`, `_freeze/r1_hashes.txt`, `_freeze/r1_head.txt` —
  the R1 arm. Prompt files must not be edited again after the arm is launched: sub-agents read them at
  spawn time, so a mid-run edit makes the trajectories inconsistent.

## Launch

```
_pilot/run_full_r1.sh          # 132 tasks, --limit 0 --workers 6
output: eval/dr_bench/results/raw_data/ms_deepresearch_v2_r1.jsonl
work:   eval/dr_bench/results/runs_r1/ms_deepresearch_v2_r1/<task_id>/
```

## How R1 will be judged

1. `_analysis/score_arm.sh r1` → convert to `report_r1/idx-N.md`, judge with `--chunk_size 8`, aggregate.
2. `_analysis/pair_result.py` — per-criterion pairing vs baseline: transition matrix, new hits, new losses.
3. `_analysis/enum_probe.py` — quoted-span recall on the new arm (baseline: ALL 0.383, info_recall 0.342).
   This is the direct read-out of the "name-level coverage" hypothesis and is judge-free.
4. `_analysis/r1_headroom.py` — re-run `notes_only` to see whether the name-level gap actually shrank.

Success criterion: the quoted-span recall of the **notes** must rise materially (the R1 changes are
aimed at the evidence/naming stage); the judge total should then move up as well.

---

## 5. Pilot round 2 (2026-11-19 13:00–13:35) — a bimodal failure, and what it forced

The 3-task pilot (idx1 `task7` zh, idx2 `task1+` en, idx3 `task51` zh) was the first run with the
R1 prompts + `claim_checklist`. It exposed the single most important finding of this arm so far.

### 5.1 `task1+` skipped the chapter pipeline entirely

`task1+` finished (13:18, `final_report.md` 27,644 B vs baseline 78,658 B) but its reporter never
called `prepare_chapter_bundle` / `commit_chapter` / `assemble_draft`:

| call | `task1+` pilot | baseline `task1+` |
|---|---|---|
| `get_status` | 1 | 1 |
| `load_index` | 1 | 1 |
| `list_notes` | 1 | — |
| `get_note` | **41** | — |
| `prepare_chapter_bundle` | **0** | 2 |
| `commit_chapter` | **0** | 5 |
| `assemble_draft` | **0** | 1 |
| `reports/report.md` | **absent** | present |
| `claim_checklist` occurrences | **0** | n/a |

Both reporter invocations for that task burned all 48 rounds on `get_note` and then requested
non-existent note ids (`Note 28f0c3 not found.`). `ReporterCallback`'s `no_report` reflection fired,
then `[ROUND_REMINDER]`, then the task ended — the report was salvaged from the last assistant
message, not from the pipeline. **`claim_checklist` is returned only by `prepare_chapter_bundle`, so
on that trajectory change #4 was completely inert.**

Root cause is in the reporter prompt, not in tool availability: the baseline and pilot reporter
sub-agents had *identical* tool lists. `# Reference Workflow` used to open with "You are free to
adapt, reorder, or skip steps", Phase 1 asked for `load_index` first (never `get_status`), and Phase 2
never forbade rebuilding a bundle from `get_note` calls. The new Exhaustive Assertion Protocol
(assert everything) pushed the reporter toward "read every note myself first", which is unbounded
under a 48-round budget.

### 5.2 `task51` is the positive control

The same configuration produced correct behaviour on `task51`:

| call | `task51` pilot |
|---|---|
| `get_status` / `commit_outline` | 1 / 1 |
| `prepare_chapter_bundle` | 6 |
| `commit_chapter` | 10 |
| `assemble_draft` | 1 |
| `claim_checklist` in log | 5 |
| `reports/chapters/chapter_01..N.md` | present (13:22–13:26) |
| `reports/draft.md` / `reports/report.md` | 49,303 B / 71,689 B |

So the pipeline path *works* with the R1 prompts; the failure is **bimodal**, and which branch a
trajectory takes is decided by the reporter's own improvisation.

### 5.3 Two fixes applied before the full arm

**Prompt** (`prompts/reporter/en/gpt5.txt`, 16,979 → 20,368 B):
1. `# Reference Workflow` now declares the tool sequence mandatory
   (`get_status` → `commit_outline` → `prepare_chapter_bundle` → `commit_chapter` →
   `assemble_draft` → rewrite `reports/report.md`), with only *content* decisions left free, plus the
   hard-constraint rationale: re-assembling evidence note-by-note turns a bounded task into an
   unbounded one while the round budget stays in the tens.
2. Phase 1 must call `report_generator---get_status` first, then plan from index `title` + `summary`
   only, with no note bodies at that stage.
3. Phase 2 states `prepare_chapter_bundle` is the *only sanctioned* way to obtain chapter evidence
   (never a loop of `evidence_store---get_note`), with a convergence rule: ≤10 tool calls of evidence
   gathering per chapter, write as soon as the bundle is in hand.

**Code** (`callbacks/reporter_callback.py`, 779 → 901 lines) — a deterministic workflow guard:
- `_EVIDENCE_READ_TOOLS`, `_count_tool_calls(messages)`, `_workflow_guard_message`, and
  `_maybe_inject_workflow_guard`, called at the **top of `on_generate_response`** (line 540).
- It injects `[WORKFLOW GUARD]` once the reporter has made N evidence-read calls without ever calling
  `prepare_chapter_bundle` (N=6 via `reporter.yaml`, max 2 injections).
- Insertion point matters: `after_tool_call` only runs when `runtime.should_stop` is set, i.e. when the
  agent already wants to stop — in the pilot that was too late (rounds exhausted). `on_generate_response`
  runs on every model turn.

### 5.4 Frozen configuration of the R1 arm

- HEAD `5cd685af7e458b74f37dcc84c7728ab27038be58`, branch `exp-r1`, 13 files changed (+392/−32).
- `_freeze/r1_{worktree.diff,status.txt,hashes.txt,head.txt}` — refreshed at launch.
- sha256: `thinking.txt` `ece112f0…`, `searcher/en/gpt5.txt` `b40744ef…`,
  `reporter/en/gpt5.txt` `4eae7385…`, `report_tool.py` `1150a240…`,
  `reporter_callback.py` `a632239c…`, `reporter.yaml` `982191ad…`.

### 5.5 Launch

```
_pilot/run_full_r1.sh        # 132 tasks, --limit 0 --workers 6
raw:  eval/dr_bench/results/raw_data/ms_deepresearch_v2_r1.jsonl
work: eval/dr_bench/results/runs_r1/ms_deepresearch_v2_r1/<task_id>/
log:  _pilot/full_r1.log
```

Launched 2026-11-19 ~13:33 (+08:00). Expected wall clock ≈1.6 days. Prompt files must not be edited
after launch (sub-agents read them at spawn time).

### 5.6 The pilot's third task confirms the same failure mode

`task7` (zh) never produced a report. Its reporter (`8dcf82c7`) was observed grepping
`evidence/index.json` (`file_system---grep`) instead of calling `prepare_chapter_bundle`, with
`reports/` still empty after ~35 min. So the pre-fix R1 reporter prompt skipped the chapter pipeline
on **2 of 3** tasks (`task1+`, `task7`); only `task51` used it. Health summary of the pilot:

```
task1+  bundle=0  chap=0   asm=0  chk=0  notes=25/kf=23  report=27644  final_report.md  NO-PIPELINE,SALVAGED
task51  bundle=6  chap=10  asm=1  chk=5  notes=20/kf=16  report=71822  reports/report.md  ok
task7   bundle=0  chap=0   asm=0  chk=0  notes=37/kf=24  report=0      (never finished)
```

Searcher compliance with `## KEY FACTS` was 63/82 = **76.8%** overall, i.e. real but incomplete —
the `## Content` fallback in `report_tool._extract_key_facts` remains necessary.

The pilot runner was terminated after this snapshot to free its slots for the full arm; its artifacts
stay on disk under `eval/dr_bench/results/runs_r1_pilot/`.

### 5.7 Early-warning tooling

`_analysis/r1_health.py [RUN_ROOT] [--csv out.csv]` prints per-task
`bundle / chap / assemble / guard / checklist / notes / keyfacts / report bytes / round limits` and
flags `NO-PIPELINE`, `SALVAGED-REPORT`, `NO-KEYFACTS`, `ROUND-LIMIT(n)`. This is the guard against
discovering a second silent pipeline bypass only after 1.6 days of compute.


## 6. R2 arm — the retrieval-side delta (launched in parallel with R1)

R1 is still running (PID 46769, 6 workers), so R2 was built in a **separate git worktree**
so that no prompt file R1 may still read gets touched:

```
main repo   $B/ms-agent/ms-agent   branch exp-r1, HEAD 5cd685af + 13 uncommitted R1 edits
worktree    $B/ms-agent-r2         branch exp-r2, HEAD 5cd685af + R1 overlay + R2 delta
```

Setup, in order:

1. `git -C $R worktree add $B/ms-agent-r2 -b exp-r2` (from HEAD = `5cd685af`).
2. Overlay R1's 12 modified files into the worktree (`git diff --name-only`, copied one by one,
   all sha256-identical), plus `$R/.env` and the two untracked v2 callbacks.
3. `_r2_staging/apply_r2.py --repo $WT --check` → guard passed (8/8 R1 hashes) → `--apply`
   → 6 patches, `ast.parse` OK → `--freeze`.

Frozen R2 hashes (relative to the worktree):

```
621195dc9f86c1a327eb9a3a8f3385052e5008682bacd37d40a4317514e8bba2  projects/deep_research/v2/prompts/researcher/en/thinking.txt
e5b4512097f7c9020375b36d182a49cd2e4fcb7f9f2b197f8c6ffeaa2ab5137f  projects/deep_research/v2/prompts/searcher/en/gpt5.txt
420b8b43ca2eccd713949cf57ffa3f0e70886ce277a2fa742d76a907c147f5a8  projects/deep_research/v2/tools/report_tool.py
```

The R1 main repo re-verified against `_freeze/r1_hashes.txt` after applying: 8/8 `ok`.

What R2 adds (all retrieval-side, because `_analysis/absent_split.py` showed 99.5% of the
never-reached rubric names were never in the agent's own plan either):

- **A** researcher Phase 1 — the item list is a *seed*: delegate one Searcher task whose single
  goal is the enumerative source for each category (registry / official list page / statute
  schedule / standards document / comparative-review table / "List of ..."), merge its names
  back into the TODO and `checklist.yaml`, repeat while it keeps producing new names.
- **B** researcher Phase 2 — names seen in returned evidence are *new requirements*, not
  incidental mentions: add to the checklist and delegate targeted retrieval.
- **C** searcher — `# Enumeration Sweep Protocol`: query the enumerative source explicitly
  (`<category> complete list`, `list of <category> in <place>`, `<category> registry`,
  `<category> comparative review table`, `site:gov <category>`, same in the task language),
  and write every enumerative page's items into a machine-read `## NAMES MENTIONED` section
  (verbatim, source language, including table cells / footnotes / passing mentions), never pad.
- **D1–D3** `report_tool.py` — `_NAMES_HEADING_RE` (tolerates `NAMED ENTITIES`, `NAME INVENTORY`
  and bold/hash drift), `_extract_names()` (exact heading required, no `## Content` fallback,
  because the inventory must be machine-trustworthy), and a merge step that adds names to the
  deterministic claim checklist as `[{note_id}] name: {name}` under the same 600/40,000 caps.

Sandbox unit test (`_tmp_r2test/`): `_extract_names` returns 4 names including a Chinese one,
works under four heading-drift variants, returns `[]` when the section is absent.

Launch:

```
setsid nohup bash $B/_pilot/run_full_r2.sh > $B/_pilot/full_r2.log 2>&1 < /dev/null &
runner PID 56736 (own SID), workers=4, cwd=$WT
output   $R/eval/dr_bench/results/raw_data/ms_deepresearch_v2_r2.jsonl
work     $R/eval/dr_bench/results/runs_r2/ms_deepresearch_v2_r2/<task_id>/
first tasks: task1+ task2+ task51 task7
```

4 workers rather than 6 keeps the combined in-flight count at 10 against the same endpoint,
which is well inside what was served earlier without throttling.

**Pre-registered read-out for R2** (judge-free, available long before the judge):

- `absent` in `_analysis/name_loss_trace.py` should fall materially from the baseline 52.99%
  (target: ≤ 45%); `bodies_only` should rise or hold (more names land in fetched pages);
  `notes_only` should stay near 3.5% (the writing side was never the constraint).
- If `absent` does not move, the enumeration-sweep instruction is not changing what gets
  fetched, and the bottleneck is upstream of the plan (i.e. the searcher's query formulation).

Re-run with: `name_loss_trace.py --runs r2=$R/eval/dr_bench/results/runs_r2/ms_deepresearch_v2_r2
--json _analysis/name_loss_trace_r2.json`.
