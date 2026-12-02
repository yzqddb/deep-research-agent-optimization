# r9 Phase A — reporter-only replay: feasibility + V0 calibration

**Date:** 2026-12-01
**Scope:** Phase A only. Prove the report-WRITING stage can be replayed from an
already-finished workdir with no search, and calibrate the replay against the
stored r7 scores. **No treatment (V1) implemented.**

---

## 1. Verdict

| question | answer |
|---|---|
| Can the report-writing stage be replayed with no search? | **YES** |
| Does it produce a `final_report.md`? | **YES**, all 3 tasks |
| Is V0 a *faithful score control* for r7 (mean \|Δ\| ≤ 0.03)? | **NO — mean \|Δ\| = 7.00** |
| Is the design still salvageable? | **YES, but the yardstick must change** (§6) |

The report-writing stage is fully separable: 3/3 replays ran end-to-end on
copied workdirs, wrote chapters, assembled a draft, and had
`final_report.md` promoted by the reporter callback — with **zero search or
fetch calls**.

---

## 2. How the reporter stage is actually invoked

It is **not** a phase or callback of the `researcher` agent. It is a
**separate sub-agent**:

- Declared in `projects/deep_research/v2/researcher.yaml` under
  `tools.agent_tools.definitions` as `tool_name: reporter_tool`,
  `config_path: reporter.yaml`, `trust_remote_code: true`,
  `output_mode: final_message`, `max_output_chars: 200000`.
- Its parameter is a JSON string `request` with keys
  `report_topic_and_audience, background, task_description,
  writing_requirements, other_requirements`.
- `projects/deep_research/v2/reporter.yaml` is already **top-level shaped**, so
  it can be run directly by the CLI as a standalone agent — that is exactly what
  `reporter_only.yaml` does.
- The scored r7 reporter ran on **`qwen3.8-flash`** (confirmed in
  `<workdir>/.ms_agent/memory/deep-research-researcher-reporter_tool-*.yaml`),
  *not* researcher.yaml's `gpt-5.6-terra`. `reporter_only.yaml` keeps
  `qwen3.8-flash` for fidelity.

`final_report.md` is **not** written by `report_tool.py`. It is written by
`callbacks/reporter_callback.py` `on_task_end` (`:852`):

1. extract the JSON summary from the last assistant message → `reports/report.json`;
2. `best_source = self._select_best_report()` then
   `shutil.copy2(best_source, self.final_report_path)` (`:877-891`, logs
   `Reporter: promoted <src> -> final_report.md (<n> bytes)`);
3. `_append_post_report_guidance(messages)`.

`_select_best_report()` returns `reports/report.md` if present, else
`draft.md`, else a fallback. **It happily promotes a pre-existing
`reports/report.md`.** This is a contamination hazard (see §4).

---

## 3. Config + exact command lines

**Config:** `$B/ms-agent-r9/projects/deep_research/v2/reporter_only.yaml`
(a verbatim copy of `projects/deep_research/v2/reporter.yaml` plus a comment
header — `llm.model: qwen3.8-flash`, `prompt.root: prompts/`,
`prompt.agent: reporter`, `code_file: reporter`,
`callbacks: [callbacks/reporter_callback]`,
tools `file_system` + `todo_list` + `evidence_store` + `report_generator`,
plugins `tools/evidence_tool.py` + `tools/report_tool.py`).

**Per task** (`t` ∈ `task92|task7|task13`, workdir name from
`_pilot/drb2_query.jsonl`):

```bash
B=<HOST_WORKSPACE>
R="$B/ms-agent-r9"
PY="$B/ms-agent/venv/bin/python"
cf="$R/projects/deep_research/v2/reporter_only.yaml"
wd="$B/_pilot/r9_replay/$t"

cd "$R" && setsid nohup timeout -k 120 1800 "$PY" "$R/ms_agent/cli/cli.py" run \
  --config "$cf" \
  --query "$(cat "$B/_pilot/r9_replay/$t.query.txt")" \
  --trust_remote_code true \
  --output_dir "$wd" \
  --env "$R/.env" \
  >> "$B/_pilot/r9_replay/$t.log" 2>&1 < /dev/null &
```

- Driver: `_pilot/r9_setup_launch.sh` (`prepare` | `launch` | `status`).
- `.env` is required (`--env "$R/.env"`) because the YAML uses
  `<OPENAI_API_KEY>` / `<OPENAI_BASE_URL>` placeholders substituted from the
  environment by `ms_agent/config/config.py:283`.
- Input prompt file per task: `_pilot/r9_replay/<task>.query.txt`, the raw task
  prompt from `_pilot/drb2_query.jsonl`.

**Judge** (detached, slice-atomic, resumable):

```bash
cd "$B/_analysis" && setsid nohup bash "$B/_analysis/judge_resume.sh" \
  "$BT/report_r9_v0/ms_deepresearch_v2_r9v0" \
  "$BT/result_ms_deepresearch_v2_r9v0.jsonl" 6 1 \
  >> "$B/_pilot/r9_v0_judge.log" 2>&1 < /dev/null &
```

---

## 4. Replay setup (deviation from the literal brief — deliberate)

`$B/ms-agent-r9` was **reused**, not recreated: `diff -rq` against
`ms-agent-r7` showed exactly one extra file (`reporter_only.yaml`) and no
content differences.

Each copy at `$B/_pilot/r9_replay/<task>` was made with `cp -a` from
`$RES/runs_r7/ms_deepresearch_v2_r7/<task>`, then **four** things were removed
inside the copy — the brief named only the first two:

| removed | why |
|---|---|
| `final_report.md` | brief |
| `.researcher_task_finished` | brief |
| `reports/` | **required.** `_select_best_report()` would otherwise promote r7's own `reports/report.md` and fake a perfect replay. |
| `.ms_agent/`, `.locks/` | pure run state (memory, locks, web-search cache) — not evidence; avoids accidental resume/duplicate-round contamination. |

Originals under `$RES/runs_r7/...` were never modified.

---

## 5. Results

### 5.1 Did a report get produced?

**Yes, 3/3.** All three exits were clean (no tracebacks); the promotion line is
present in every log.

| task | idx | notes | V0 `final_report.md` | structure | promoted from | r7 report |
|---|---|---|---|---|---|---|
| task92 | 112 | 7 | **31,172 B** / 147 lines | 5 `##`, 14 `###`, 62 table rows | `reports/report.md` | 32,173 B |
| task7 | 1 | 25 | **65,872 B** / 292 lines | 8 `##`, 23 `###`, 28 table rows | `reports/report.md` | 48,919 B |
| task13 | 30 | 58 | **156,945 B** / 563 lines | 14 `##`, 61 `###`, 48 table rows | `reports/draft.md` ⚠ | 69,981 B |

Chapters committed / `prepare_chapter_bundle` calls: task92 4/4, task7 6/6,
task13 13/14 (+7 `update_outline` calls). ⚠ task13 exhausted `max_chat_round: 48`
and never wrote `report.md`, so its title literally ends **"(Draft)"** and it was
promoted from the draft — a saturation artifact, not a like-for-like report.

All three produced the full writer artifact set (`outline.json`, `outline.md`,
`outline_progress.md`, `conflict.json`, `chapters/`, `draft.md`, `report.json`).

### 5.2 Calibration vs stored r7 (same idx, same rubric items)

Per-task total = sum of every rubric item's `score` over `info_recall`,
`analysis`, `presentation` in `result['scores']` (identical item count `n` in
each pair, so the sums are directly comparable). Script:
`_pilot/r9_calibrate.py`; output: `_analysis/results/r9_v0_calibration.json`.

| idx | task | r7 total / n | V0 total / n | Δ (V0−r7) | recall | analysis | presentation |
|---|---|---|---|---|---|---|---|
| 112 | task92 | 5 / 73 | 5 / 73 | **0** | 1→1 | 1→1 | 3→3 |
| 1 | task7 | 18 / 58 | 24 / 58 | **+6** | 9→**12** | 6→**9** | 3→3 |
| 30 | task13 | 19 / 76 | 34 / 76 | **+15** | 11→**23** | 4→**7** | 4→4 |

**Mean signed Δ = +7.00. Mean |Δ| = +7.00. Bar was ≤ 0.03 ⇒ NOT FAITHFUL.**

Two things stand out and both matter:

- **`presentation` was identical in all three pairs**, and **task92 reproduced
  5/73 exactly (Δ=0)**. The machinery is faithful; it is the *input* and the
  *length* that move `info_recall`/`analysis`.
- **Every non-zero Δ is positive.** The replayed writer is not a degraded copy —
  it is *stronger* on recall. Any V1 treatment must therefore be measured
  against this V0, not against r7, or it will look artificially good.

### 5.3 Diagnosis — why it is not a faithful control

1. **Wrong input.** In r7 the reporter received a researcher-synthesized
   `request` JSON (topic/audience/background/task_description/
   *writing_requirements*/other_requirements) that deliberately scoped and
   capped the report. The replay got only the raw benchmark task prompt, which
   is *less* constraining. Longer, more exhaustive reports ⇒ higher
   `info_recall`. (For task92 only, the original `request` survives in
   `reports/../.ms_agent/memory/*reporter_tool*.json` — 37,328 chars, JSON
   followed by a "Below is the research trajectory of the main agent
   (Researcher)…" appendix; `json.loads` fails at char 2756. For task7 and
   task13 the original request had already been folded into a
   `[Conversation Summary]` by the reporter's own context compression and is
   **not recoverable**.)
2. **Missing researcher context.** r7's reporter carried the researcher's
   accumulated trajectory in-context, including explicit notes about what
   failed. The replay had none of it.
3. **Δ scales with note count / worklist omission** (§7): 7 notes → Δ0,
   25 notes → Δ+6, 58 notes → Δ+15.
4. **Saturation.** At 58 notes the writer ran out of rounds, kept expanding the
   outline, and produced a 2.2× longer draft.

---

## 6. Is the design salvageable? — Yes, with a different yardstick

"Reproduce r7's score within 0.03" is the wrong target, because removing the
researcher's accumulated context **is the treatment's whole point**. Re-scoring
faithfully would require re-injecting the very context the experiment removes.

Recommended controls instead:

- **Stability control:** run V0 twice on the same copy; the spread is the noise
  floor. (`presentation` identical and task92 Δ0 suggest this floor is small.)
- **Fixed-input control:** hold the writer input fixed (the raw task prompt) and
  compare V0 against V1 on the *same* idx. V0 is then a competitive, legitimate
  baseline.
- **Fidelity sub-check where possible:** for idx where the original `request`
  survives, replay with that request; a small Δ there is direct evidence the
  pipeline is faithful.

---

## 7. What must change to vary the writer's constraint scoping

### 7.1 `build_assertion_worklist` — **no offset/limit/section argument**

`projects/deep_research/v2/tools/report_tool.py:388`

```python
def build_assertion_worklist(notes_dir: str,
                             max_facts: int = 400,
                             per_note_max_claims: int = 40,
                             max_chars: int = 300,
                             char_budget: int = 30000) -> str:
```

It takes a **directory only** — no offset, no limit, no chapter/section
selector. The tool the model sees (`get_assertion_worklist`, declared at
`:1043`, implemented at `:1070`) exposes **only `max_facts`**; `per_note_max_claims`,
`max_chars` and `char_budget` are internal and unreachable from the prompt.

**Measured behaviour (this is the sharpest finding of Phase A):** the loop walks
the notes in *sorted-filename order* and stops when `size >= char_budget`. With
`char_budget = 30000` binding well before `max_facts = 400`, the worklist is a
**prefix truncation**, not a sampled or coverage-driven view:

| task | notes | facts listed | facts omitted | notes actually reached |
|---|---|---|---|---|
| task92 | 7 | 61 | 0 | 7 / 7 |
| task7 | 25 | 226 | 1 | 25 / 25 |
| task13 | 58 | 159 | **533** | **13 / 58** — stops exactly at sorted position 13 |

So for the largest evidence set, **45 of 58 notes contribute no fact at all**
to the checklist the prompt calls mandatory ("Every listed item must appear in
the report"). The omission is determined by a hash-named filename sort. This is
a real correctness/arbitrage lever and the natural place to introduce scoping
(offset/limit, per-note quota, or round-robin interleaving).

To vary it you would thread a new parameter through
`ReportTool.get_assertion_worklist` (`:1070`) → `build_assertion_worklist`
(`:388`) and add it to the tool schema at `:1043`.

### 7.2 Where the report outline is decided

`<workdir>/reports/outline.json`, written by `ReportTool._save_outline`
(`:1093`) which also renders `outline.md` (`_render_outline_md`, `:528`) and
`outline_progress.md` (`_render_outline_progress_md`, `:563`). It is populated
by the model through the `commit_outline` tool (`:709`, handler `:1184`) and
amended by `update_outline` (`:928`). The model supplies `title` plus
`chapters[] = {title, goals[], sections_description, candidate_evidence[] (note_ids)}`;
`commit_outline` enforces "all evidence covered by at least one chapter".
`_coerce_chapters_argument` (`:493`) normalises the model's chapter list.

Both the worklist and the outline are therefore **model-authored inside the
round budget**, with the outline being the coarser, upstream lever and the
worklist the per-fact lever.

### 7.3 Other report-generator tools (full list)

`commit_outline`, `prepare_chapter_bundle`, `commit_chapter`, `load_chunk`,
`commit_conflict`, `update_outline`, `assemble_draft`, `get_status`,
`load_index`, `get_assertion_worklist`.

Per-chapter scoping already exists in `prepare_chapter_bundle(chapter_id,
relevant_evidence[])` (`:781`), so chapter-level constraint scoping is
reachable today without touching `build_assertion_worklist`.

---

## 8. Artefacts

| path | contents |
|---|---|
| `$B/ms-agent-r9/projects/deep_research/v2/reporter_only.yaml` | the reporter-only config |
| `$B/_pilot/r9_setup_launch.sh` | `prepare` / `launch` / `status` driver |
| `$B/_pilot/r9_collect.sh` | copies reports into the judgeable layout |
| `$B/_pilot/r9_calibrate.py` | paired-diff calibration |
| `$B/_pilot/r9_replay/<task>/` | the three replayed workdirs |
| `$B/_pilot/r9_replay/<task>.log` | per-run logs |
| `$B/_pilot/r9_v0_judge.log` | judge log |
| `$BT/report_r9_v0/ms_deepresearch_v2_r9v0/idx-{1,30,112}.md` | judgeable V0 reports |
| `$BT/result_ms_deepresearch_v2_r9v0.jsonl` | V0 judge results (3 rows) |
| `$B/_analysis/results/r9_v0_calibration.json` | machine-readable calibration |

---

# r9 Phase B — fair worklist allocation: one single-variable treatment

Phase A built and calibrated the reporter-only replay. Phase B changes **exactly one**
function — `build_assertion_worklist` — and measures it as **V1 − V0 on the same idx**.

## 9. Verdict

The mechanical goal is met and verified: the worklist now reaches **every note that has a
claim** (299/301 notes across 10 probed tasks, `notes_unreached_with_claims = 0`; 182/301
before), the output is **byte-identical whenever nothing is truncated** (task52), the total
fact count moves only **−1.6 %** (1719 → 1691 over the 10 probed tasks), and the
prompt-visible grammar is unchanged (heading + contiguous ascending item numbers).

The **judged effect is null-to-negative**: over the 4 paired tasks the mean V1 − V0 is
**−0.5** (median 0). 2/4 pairs are exactly 0 and inside the measured noise floor; 1/4 is
**+4** (task89, beyond the 1-point floor); 1/4 is **−6** (task13 — and that arm's V0/V0b are a
**regime failure, not a clean datapoint**). With n = 4 this is heavily **underpowered** (the
minimum detectable difference is far larger than 4 points); treat it as **directional only**.
The free quoted-span proxy moves much more than the judged score and in the *opposite*
direction (V0 0.767 → V1 0.503), so it is **not a usable surrogate** for the worklist change.

## 10. The change (exact diff)

File: `$B/ms-agent-r9/projects/deep_research/v2/tools/report_tool.py`, function
`build_assertion_worklist` (still declared at **line 388**). Saved as
`$B/_analysis/results/r9_v1_report_tool.diff` (72 lines, +40 / −10).

- md5 **before** `81d78864a216ab65caa9e200bb1c3dbf` (frozen at `$B/_pilot/r9_orig_report_tool.py`)
- md5 **after**  `a615be4f2604ec8034684ca222408ca1` (live tree and `$B/_pilot/r9_v1_report_tool.py`)

Hunks `@@ -401,10 +401,11 @@` and `@@ -420,19 +421,48 @@`. Two passes replace the single
filename-sorted pass:

1. **Fair-representation pass** (`:404` comment) — every `.md` note is read first into
   `notes: List[tuple]` as `(name, title, kept)` and `available += len(kept)`, where
   `kept` is the claim list after the title-repeat filter. Nothing is allocated yet.
2. **Round-robin allocation** (`:433` comment) — level-order:
   ```python
   counts = [0] * len(notes); used = 0; size = 0
   depth = max((len(claims) for _n, _t, claims in notes), default=0)
   for k in range(depth):
       for i, (name, _title, claims) in enumerate(notes):
           if k >= len(claims): continue
           if used >= max_facts or size >= char_budget: continue
           used += 1; counts[i] += 1
           size += len('%d. [%s] %s' % (used, name, claims[k]))
   omitted = available - used          # :454
   ```
   Emission is then re-grouped per note with a fresh sequential `seq` 1..used, so the
   printed grammar is unchanged.
- Line shifts caused by the patch: `omitted = available - used` at `:454`; `_extract_names`
  moved `:452` → `:482`; the tool schema is now at `:1073`; the tool impl is
  `async def get_assertion_worklist(self, max_facts: int = 400)` at `:1100` with
  `return build_assertion_worklist(` at `:1112`.
- Unchanged by design: the tool schema still exposes **only** `max_facts` (default 400);
  `per_note_max_claims=40`, `max_chars=300`, `char_budget=30000` stay module defaults;
  header and footer strings are byte-identical; a note whose only claim is a title-repeat
  still gets a `### ` heading with zero items.

## 11. Worklist statistics, before → after

Offline, zero model/network calls (`$B/_pilot/r9_worklist_stats.py` + `r9_worklist_verify.py`).
`pool` = claims per note after the title-repeat filter = `facts_available`.

| task | idx | notes | pool | before listed / reached | after listed / reached | Δlisted |
|---|---|---|---|---|---|---|
| task7 | 1 | 25 | 227 | 226 / 25 | 226 / 25 | 0 % |
| task13 | 30 | 58 | 692 | 159 / 13 | 151 / 57 | −5.0 % |
| task19 | 47 | 30 | 328 | 145 / 11 | 129 / 30 | −11.0 % |
| task89 | 101 | 28 | 336 | 142 / 13 | 143 / 28 | +0.7 % |
| task9 | — | 26 | 205 | 190 / 25 | 191 / 26 | +0.5 % |
| task21 | — | 28 | 310 | 160 / 15 | 153 / 28 | −4.4 % |
| task26 | — | 25 | 250 | 143 / 15 | 148 / 24 | +3.5 % |
| task52 | — | 26 | 192 | 192 / 26 | 192 / 26 | 0 % (pool fits) |
| task64 | — | 28 | 239 | 165 / 19 | 150 / 28 | −9.1 % |
| task80 | — | 27 | 248 | 197 / 20 | 208 / 27 | +5.6 % |
| **total** | | **301** | **3027** | **1719 / 182** | **1691 / 299** | **−1.6 %** |

The 2 notes still unreached are notes with **zero claims after the title filter**
(task13 57/58 and task26 24/25 have claims), so `notes_unreached_with_claims = 0` in all
10 tasks. Before the change, `task13` listed 159 facts and omitted **533**, reaching only
**13 of 58** notes; the 4 experiment tasks went from 40/113 notes reached to 142/142.

## 12. Structural verification

`$B/_pilot/r9_worklist_verify.py` → `$B/_analysis/results/r9_v1_worklist_verify.json`,
`_all_pass: true` on all 10 tasks. Checks per task: header identity vs the original;
footer format `(N facts listed[, M more omitted].)`; item numbers strictly ascending **and**
contiguous 1..N; each note's items contiguous under one `### ` heading; the fairness
invariant (notes still holding unlisted claims must have allocated counts within 1 of each
other; a note below the band only if its own pool is exhausted). `identical_text = True`
**only** for task52 — the direct proof that when nothing is truncated the new function
returns the original bytes.

## 13. Runs and artefacts

Machinery: `$B/_pilot/r9_phase_b.sh` (`prepare|launch|status|collect`), arms
`v0`/`v0b`/`v1` → `$B/_pilot/r9_replay_v0new` / `r9_replay_v0b` / `r9_replay_v1`, each a
`cp -a` of the r7 workdir with `final_report.md`, `.researcher_task_finished`, `reports/`,
`.ms_agent/`, `.locks/` deleted. All launched detached (`setsid nohup`, CAP 2400 s).

Ordering was forced by the single shared tree: V0-new (task19, task89) and V0b (task13,
task89) ran on the **unmodified** tree; the patch was then applied and V1 ran on all 4.

| arm | idx | task | report bytes | promoted | note |
|---|---|---|---|---|---|
| V0 | 1 | task7 | 65,872 | yes | Phase A |
| V0 | 30 | task13 | 156,945 | yes (from `draft.md`, title "(Draft)") | Phase A; **regime failure: round cap** |
| V0 | 47 | task19 | 86,365 | yes | Phase B |
| V0 | 101 | task89 | 77,932 | yes | Phase B |
| V0b | 101 | task89 | 95,692 | yes | Phase B |
| V0b | 30 | task13 | **none** | **no** | **regime failure: no report to promote** |
| V1 | 1 | task7 | 68,881 | yes | |
| V1 | 30 | task13 | 123,728 | yes | did **not** hit the regime failure |
| V1 | 47 | task19 | 64,215 | yes | |
| V1 | 101 | task89 | 81,341 | yes | |

V0b/task13 ran 49 `[usage]` rounds and left only
`chapters conflict.json outline.json outline.md outline_progress.md` — no `draft.md` /
`report.md` — ending in
`[WARNING:ms_agent] Reporter: no report file found to promote to final_report.md`
(`$B/_pilot/r9_replay_v0b/task13.log`). The last two malformed calls are
`TypeError: ReportTool.commit_chapter() got an unexpected keyword argument 'chapter_goals'`
(line 1377) and
`TypeError: ReportTool.commit_chapter() missing 1 required positional argument: 'reranked_evidence'`
(line 2491) — the same defect class as the parent's workdir class A. **task13's V0 and V0b
are therefore a regime failure (round cap / no report), not clean datapoints.**

No search/fetch ever appears: `$B/_pilot/r9_log_tools.py` over all replay logs reports
"OK: no search/fetch/tavily tool call in any scanned log" (203 calls, all inside
`report_generator` / `evidence_store` / `file_system`).

## 14. Paired per-task result (primary metric: judged per-task score)

Judge protocol identical for every row: `$B/_analysis/judge_resume.sh <dir> <out.jsonl> 6 1`
→ `run_evaluation.py --chunk_size 8 --max_workers 1`, model `gpt-5.6-terra`. Per-task total =
sum of the 0/1 item scores over `info_recall` + `analysis` + `presentation`.

| task | idx | notes | r7 | V0 | V0b | V1 | V1 − V0 | within noise? |
|---|---|---|---|---|---|---|---|---|
| task7 | 1 | 25 | 18 | 24 | — | 24 | **0** | yes |
| task13 | 30 | 58 | 19 | 34 | — (no report) | 28 | **−6** | no — **confounded (regime failure)** |
| task19 | 47 | 30 | 59 | 60 | — | 60 | **0** | yes |
| task89 | 101 | 28 | 19 | 21 | 20 | 25 | **+4** | no |
| **mean** | | | 28.75 | 34.75 | | 34.25 | **−0.5** | median 0 |

Per-dimension detail:

| idx | arm | info_recall | analysis | presentation | total |
|---|---|---|---|---|---|
| 1 | V0 | 12 | 9 | 3 | 24 |
| 1 | V1 | 9 | 10 | 5 | 24 |
| 30 | V0 | 23 | 7 | 4 | 34 |
| 30 | V1 | 18 | 5 | 5 | 28 |
| 47 | V0 | 51 | 5 | 4 | 60 |
| 47 | V1 | 48 | 7 | 5 | 60 |
| 101 | V0 | 14 | 2 | 5 | 21 |
| 101 | V0b | 14 | 1 | 5 | 20 |
| 101 | V1 | 15 | 5 | 5 | 25 |

The redistribution is systematic: `info_recall` −6 / 0 / −3 / +1 while `analysis` +1 / −2 /
+2 / +3 and `presentation` +2 / +1 / +1 / 0. The worklist change trades a little
item-level recall for a little analysis/presentation — a wash in the total.

## 15. Noise floor (V0b − V0)

Only **one** clean replicate pair exists, because V0b/task13 produced no report:
task89 `V0b − V0 = 20 − 21 = −1`, so the measured floor is **max |Δ| = 1, mean |Δ| = 1**.
With n = 1 pair this is a very weak estimate; `judge_resume.sh` was invoked identically for
both runs, and no judge row carries `result.error`. Using 1 point as the floor,
`task7` (0) and `task19` (0) are indistinguishable from noise; `task89` (+4) and
`task13` (−6) are nominally outside it, but `task13` is the confounded arm and a single
replicate cannot separate a real ±4 effect from run-to-run variance on these tasks.

## 16. Free proxy: quoted-span recall

`$B/_pilot/r9_quoted_recall.py` (wraps `_analysis/enum_probe.py:quoted_spans`; `[...]`
citation markers stripped by `strip_citations`, bare years dropped by `keep_span`).
Metric = share of the rubric's quoted spans present anywhere in the report.

| idx | task | V0 | V0b | V1 |
|---|---|---|---|---|
| 1 | task7 | 41/57 = 0.719 | — | 40/57 = 0.702 |
| 30 | task13 | 7/26 = 0.269 | — | 6/26 = 0.231 |
| 47 | task19 | 165/191 = 0.864 | — | 90/191 = 0.471 |
| 101 | task89 | 14/22 = 0.636 | 14/22 = 0.636 | 13/22 = 0.591 |
| **total** | | **227/296 = 0.767** | 14/22 = 0.636 | **149/296 = 0.503** |

Per-task totals: V0 227/296 = 0.767, V1 149/296 = 0.503 (−0.264). `V0b` covers only task89
(no V0b report for task13). The proxy's movement is dominated by task19 (0.864 → 0.471,
`_missing_n` 26 → 101) even though that task's judged total was **unchanged** (60 → 60) and
its report is 25.6 % shorter (86,365 → 64,215 B). The free proxy is therefore **not a
surrogate** for the judged score here; it is much more sensitive and moves opposite to the
worklist's intent (pushing more facts in produced fewer literal rubric atoms). The `r7`
arm in `$B/_analysis/results/r9_quoted_recall.json` is **void** — it was pointed at the r7
judge jsonl, which has no `article` field, so `load_raw` found nothing (0 spans).

## 17. Mechanism: the treatment is single-shot

`report_generator---get_assertion_worklist` was called **exactly once** in 4 of the 7 replay
logs and **zero times** in 2 (`r9_replay_v0new/task89`, `r9_replay_v0b/task13`). A run that
never calls the tool cannot respond to the treatment at all, and a run that calls it once
sees a single worklist. The same is true in r7: 9/132 workdirs never call it.

## 18. Ceiling analysis (paired r7 vs the chunk-8 baseline)

From the parent's analysis, paired reference `$BT/result_ms_deepresearch_v2_baseline_cs8.jsonl`
(same judge protocol), workdir classes scanned from `ms_agent.log` under 132 r7 workdirs:

| class | definition | n | r7 mean | baseline cs8 | Δ | sd | t |
|---|---|---|---|---|---|---|---|
| A | `commit_chapter() missing ... 'reranked_evidence'` TypeError | 14 | 24.43 | 22.43 | +2.00 | 4.74 | +1.58 |
| B | never called `get_assertion_worklist` | 8 | 22.62 | 23.88 | −1.25 | 9.38 | −0.38 |
| C | other | 108 | 28.32 | 29.13 | −0.81 | — | −0.77 |
| all | | 130 | — | — | −0.53 | — | −0.59 |

Consequence for this experiment: the raw 4–6 point mean gap was **task difficulty**, not
defect damage, so the raw `commit_chapter` bug is not by itself a score lever and V1's
expected ceiling is **unproven**. Class B (9/132 workdirs never consult the worklist) caps
the reachable population at ~93 %.

## 19. Worth pursuing? and what blocks a larger run

**Mechanically yes, as a correctness fix; not on score evidence.** The change removes a
provable coverage defect (task13: 533 omitted facts, 13/58 notes reached) with a −1.6 %
fact-count cost, byte-identical output when nothing is truncated, and no change to the
prompt-visible interface. The judged effect at n = 4 is −0.5 (median 0) — **null within
noise** — so a large paid run cannot be justified *on this evidence an intervention with a
measurable score benefit exists*. It can be justified as cleaning a correctness defect in
the harness.

Blockers to a larger run:

1. **Underpowered by construction.** n = 4; the measured floor from 1 replicate is 1 point
   while the observed spread (V0 21–34, V0b 20) and the judge's item-level Bernoulli noise
   imply an MDD of many points. A real test needs ≥3 replicates per arm and ≥20–30 tasks.
2. **The treatment is single-shot and often skipped.** A run that never calls
   `get_assertion_worklist` (2/7 replay logs, 9/132 r7 workdirs) is immune — any future
   design must stratify on whether the tool was called, and report the intent-to-treat and
   per-protocol numbers separately.
3. **Reporter regime failures contaminate arms.** V0b/task13 produced no report at all
   (round cap + malformed `commit_chapter` calls; 49 rounds). ~10 % of r7 workdirs are
   class A. At n = 4 one dead run removes 25 % of the sample and kills the noise-floor
   estimate; larger runs need oversampling plus a documented re-run policy.
4. **Judging must be serialized.** `judge_resume.sh` writes the shared
   `$BT/_judge_slices/tasks_s<N>.jsonl` and `s<N>.log`, so two arms judged concurrently at
   the same slice number clobber each other. Observed symptom:
   `[skip] idx=47 not found in .../_judge_slices/tasks_s1.jsonl (model=ms_deepresearch_v2_r9v0)`
   — the V0 arm's idx 47 was silently never judged ("appended 1 of 2 idx"); it was re-judged
   alone afterwards (384 s) and the file then held 5 distinct idx. Any parallel design must
   give each arm its own `_judge_slices` root or run judges sequentially.
5. **Judge cost.** `gpt-5.6-terra`, `--max_workers 1`, 8 items per batch:
   ~384 s and 140k–460k tokens per task. A 30-task × 2-arm paired run is roughly 6–10 h of
   judging plus the same again for replicates — the dominant cost of the experiment.
6. **Absolute levels are not comparable to r7.** The replay lacks the researcher's
   synthesized `request` JSON, so its reports sit ~+7 points above the stored r7 reports.
   Only paired V1 − V0 deltas are meaningful.

## 20. Phase B artefacts

| path | contents |
|---|---|
| `$B/_pilot/r9_orig_report_tool.py` | frozen BEFORE module (md5 `81d78864…`) |
| `$B/_pilot/r9_v1_report_tool.py` | staged AFTER module (md5 `a615be4f…`) |
| `$B/_analysis/results/r9_v1_report_tool.diff` | the exact 72-line diff |
| `$B/_pilot/r9_phase_b.sh` | `prepare`/`launch`/`status`/`collect` for the 3 arms |
| `$B/_pilot/r9_worklist_stats.py`, `r9_worklist_verify.py` | offline stats + invariant checks |
| `$B/_pilot/r9_quoted_recall.py`, `r9_log_tools.py` | free proxy; search/fetch absence check |
| `$B/_pilot/r9_v1_table.py` | merges judges + worklist + proxy → the JSON below |
| `$B/_analysis/results/r9_worklist_before_all.json`, `r9_worklist_after_all.json` | 10-task before/after |
| `$B/_analysis/results/r9_v1_worklist_verify.json` | structural verification |
| `$B/_analysis/results/r9_quoted_recall.json` | quoted-span recall (`r7` arm void) |
| `$B/_analysis/results/r9_v1_worklist.json` | per-task numbers, deltas, noise floor |
| `$B/_pilot/r9_replay_v1/<task>.log` | V1 run logs |
| `$BT/report_r9_v1/ms_deepresearch_v2_r9v1/idx-{1,30,47,101}.md` | judgeable V1 reports |
| `$BT/result_ms_deepresearch_v2_r9v1.jsonl` | V1 judge results (4 rows) |
