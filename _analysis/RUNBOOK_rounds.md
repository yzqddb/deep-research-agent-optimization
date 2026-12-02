# Round-based runbook (user-driven, credit-metered)

Rationale: the tavily credits left (~9.2k across three tokens) cannot buy two full
132-task arms (~33k at the measured rate). So both arms run on one **fixed matched
subset** of the benchmark, and rounds are sized by credits.

## 0. Facts you need

**Balances** (measured via the proxy's own usage endpoint — this is also your meter):

```bash
B=<HOST_WORKSPACE>; R=$B/ms-agent/ms-agent
set -a; . $R/.env; set +a
K0=$(grep -E '^TAVILY_API_KEY=' $R/.env | head -1 | cut -d= -f2)          # .env:62 active
K1=$(sed -n '60p' $R/.env | sed -E 's/^#\s*TAVILY_API_KEY=//')            # .env:60
K2=$(sed -n '61p' $R/.env | sed -E 's/^#\s*TAVILY_API_KEY=//')            # .env:61 middle
for n in K0 K1 K2; do k=$(eval echo \$$n); printf '%s %s\n' "$n" \
  "$(curl -s "$TAVILY_BASE_URL/api/proxy/usage" -H "Authorization: Bearer $k")"; done
```

`{"code":0,...,"data":{"remaining":N,"creditsUsed":M,...}}` — `remaining` is what you
spend. An invalid/missing key returns `{"code":40301,"message":"无效的 API Key"}`, so
this endpoint doubles as a key-validity check. All three keys work.

A per-minute sampler is already written and can be re-run any time:

```bash
nohup bash $B/_analysis/credit_meter.sh > $B/_analysis/credit_meter.log 2>&1 &
tail -f $B/_analysis/credit_meter.log     # time, R1 rows, and all three balances
```

**Key rotation costs nothing and needs no restart.** Each searcher sub-agent re-reads
`<repo>/.tavily_key` when it builds its client, so a running arm picks up a new key on
its next sub-agent:

```bash
printf '%s\n' "$K2" > $R/.tavily_key      # R1 arm
printf '%s\n' "$K2" > $B/ms-agent-r2/.tavily_key   # R2 arm
```

Precedence: explicit arg > `$TAVILY_API_KEY_FILE` > `<repo>/.tavily_key` > `$TAVILY_API_KEY`.
With no such file the behaviour is byte-identical to stock.

**Never run two runners against the same `--output_jsonl`.** One at a time.

## 1. What is running now (mine)

* R1 runner PID 46769, started 13:26, 6 workers, on key0; as of 15:30 it has 12 judged
  rows. **Do not launch an R1 round while this PID exists** — two runners on one
  `--output_jsonl` corrupt it. Check with `pgrep -af dr_bench_runner`. The natural
  handover point is when key0 runs dry: the watchdog kills the runner, `key_watch.fired`
  appears, and R1 is yours from there.
* `_pilot/key_watch.sh` is detached: it tails the R1 log and `TERM`s the runner on
  `Unauthorized|hourly_cap_reached|rate.?limit|quota exceeded|Payment Required`, so an
  exhausted key stops the arm instead of filling it with evidence-free reports.
  Watchdog fired is recorded as `$B/_pilot/key_watch.fired`.
* `_analysis/credit_meter.sh` is sampling every minute into `_analysis/credit_meter.log`.

## 1b. Measured cost (2026-11-19, from the live R1 arm)

Unit prices, read straight off the proxy's own responses:

| call | credits |
|---|---|
| `POST /search` `search_depth=basic` (any `max_results`) | 1 |
| `POST /search` `search_depth=advanced` (ms-agent's default) | 2 |
| `POST /extract`, 1 URL | 1 |
| `POST /extract`, 3 URLs | 0 reported (batch) |

R1's 12 completed tasks make **40–160 `web_search` calls each (mean 82)**; against a
measured **1.73 credits per call** (166 credits burned while 96 calls were created over
5 min) that is **~70–280 credits per task, mean ~142**. A separate 10-minute window
that produced 4 tasks burned 298 credits (~75/task), so the balance reads lag and burst:
**plan at 100–150 credits per task**, and never trust a single sample.

Budget: 993 + 3330 + 4917 = **9,240 credits** → roughly **60–90 tasks**, i.e. two full
132-task arms (264 tasks) are out of reach, but a 30-task-per-arm matched subset fits
with room to spare.

## 2. The design: one fixed subset, both arms

Both arms use `--limit N` against the **same** query file
`$B/_pilot/drb2_query.jsonl`, and the runner takes tasks in file order, so
`--limit N` selects the identical first-N tasks in both arms. The stock baseline is
already fully run and judged (132 tasks), so its score on the same N is free.

* N = 30 (target). The design degrades gracefully: `--limit N` always walks the same
  task order, so if credits run out mid-way both arms still hold paired data on the
  common completed prefix. Stop launching new rounds once the three balances together
  fall below ~600 credits, and extend N to 40 only if the measured burn comes in near
  the 75/task end.
* Comparison: paired, per task, R1 vs baseline and R2 vs baseline on the same 30.
* Judge noise floor: a 10-task baseline re-judge moved the mean by +0.0014 with
  per-task swings of ±0.02, so read differences > ~0.03 as real at this N.
* Name-level (judge-free) leading indicators are already built and need no credits:
  `_analysis/name_loss_trace.py`, `_analysis/r1_health.py`, `_analysis/checklist_coverage.py`.

## 3. Round recipe

The runner **resumes**: `dr_bench_runner.py:_load_existing_ids()` skips tasks already
present in `--output_jsonl`, and `_try_backfill_from_existing_workdir()` adopts a task
whose workdir already holds a final report. So rounds are just increasing `--limit`:
a round with `--limit <done+k>` runs the next `k` tasks (~`k` × burn credits), and
re-running is safe.

R1 (main checkout; edits prompts in place — never touch them while it runs):

```bash
B=<HOST_WORKSPACE>; R=$B/ms-agent/ms-agent
cd $R && set -a && . .env && set +a
PYTHONPATH=. $B/ms-agent/venv/bin/python -u projects/deep_research/v2/eval/dr_bench_runner.py \
  --query_file $B/_pilot/drb2_query.jsonl \
  --output_jsonl eval/dr_bench/results/raw_data/ms_deepresearch_v2_r1.jsonl \
  --model_name ms_deepresearch_v2_r1 \
  --config projects/deep_research/v2/researcher.yaml \
  --work_root eval/dr_bench/results/runs_r1 \
  --limit 30 --workers 6 --trust_remote_code --stream_subprocess_output
```

R2 (worktree; identical command shape, its own output file and work root):

```bash
B=<HOST_WORKSPACE>; WT=$B/ms-agent-r2; R=$B/ms-agent/ms-agent
cd $WT && set -a && . .env && set +a
printf '%s\n' <a key R1 is NOT using> > $WT/.tavily_key
PYTHONPATH=. $B/ms-agent/venv/bin/python -u projects/deep_research/v2/eval/dr_bench_runner.py \
  --query_file $B/_pilot/drb2_query.jsonl \
  --output_jsonl $R/eval/dr_bench/results/raw_data/ms_deepresearch_v2_r2.jsonl \
  --model_name ms_deepresearch_v2_r2 \
  --config projects/deep_research/v2/researcher.yaml \
  --work_root $R/eval/dr_bench/results/runs_r2 \
  --limit 2 --workers 2 --trust_remote_code --stream_subprocess_output
```

Run R2's very first round at `--limit 2 --workers 2` as a smoke test: the code was
verified offline (name-extraction, prompt anchors, `ast.parse`) but has never executed
end-to-end. After that round, confirm before continuing:

```bash
ls $R/eval/dr_bench/results/runs_r2/ms_deepresearch_v2_r2/*/reports/report.md
$B/ms-agent/venv/bin/python $B/_analysis/r1_health.py $R/eval/dr_bench/results/runs_r2/ms_deepresearch_v2_r2
```

`nm=` (notes carrying `## NAMES MENTIONED`) must be > 0 in R2 — that column is the
liveness check for the enumeration patch, and it is expected to stay 0 in R1.

## 4. Suggested key allocation

| arm | key | arithmetic |
|---|---|---|
| R1 (12 done, 18 to go) | key0 (993) → then key1 | 18 × ~140 ≈ 2,500 credits |
| R2 (30 to go) | key2 (4917) | 30 × ~140 ≈ 4,200 credits |

Total ≈ 6,700 of 9,240, leaving ~2,500 (~17 tasks) of buffer for failed tasks, retries
and the option of extending N. Do not let both arms share a key: run R2 on key2, and
when key0 dies, point R1 at key1.

If you would rather not run R1 further, say so: R1 is the control-plus-assertion arm and
R2 contains all of R1, so R2 vs baseline is still a valid experiment — it just cannot
separate "assertion protocol" from "enumeration sweep".

## 5. After each round, ping me

I read results straight from disk (no monitoring needed while you run). What I need per
round is just "round done" — then I will run:

```bash
$B/ms-agent/venv/bin/python $B/_analysis/r1_health.py          # pipeline integrity
$B/ms-agent/venv/bin/python $B/_analysis/r1_watch.py           # judge-free recall lead
```

and, once an arm reaches N, judging (no tavily credits needed):

```bash
bash $B/_analysis/score_arm.sh r1      # convert → judge (--chunk_size 8) → aggregate
bash $B/_analysis/score_arm.sh r2
$B/ms-agent/venv/bin/python $B/_analysis/pair_result.py
```

## 6. Known landmines

* `--chunk_size` must be passed explicitly as 8 to `run_evaluation.py`; the bench `.env`
  says 25, and the historical baseline/p0 arms were run at different chunk sizes, which
  is why the two existing `agg_compare_*.csv` are not directly comparable.
* `--out_jsonl` **appends without dedup** — use a fresh filename per judging pass.
* Judge work is listed from the files under `--pdf_dir/<model>/`, not from the tasks
  jsonl, so `report_<arm>/` must contain exactly the tasks you mean to score.
* `runs_r2_aborted/` is a quarantined 81M leftover from a broken patch; it holds no
  reports and must not be re-used as a work root.

---

## 9. Operating log — agent-driven rounds (from 2026-11-19 15:45)

The user asked the agent to drive the rounds and size each one from the live balance
(`/api/proxy/usage`). Regime in force:

* **`--limit N` is an absolute window over the query file**, applied BEFORE completed
  ids are skipped (`dr_bench_runner.py:650-653`). So `--limit 30` = "tasks 0..29 of
  `drb2_query.jsonl`, minus the ones already in the output jsonl". This is what makes
  the two arms' subsets matched, and what makes a round = one more step of `--limit`.
* **Round size 6 tasks per arm.** Measured range is 70–280 credits/task, so a 6-task
  round is bounded by ~1,700 credits worst case — safe against any single key. A
  16-task round could exhaust a whole key mid-flight and leave garbage rows.
* **Key split**: R1 → key at `.env:60`, R2 → key at `.env:61`, key at `.env:62` is
  reserve (down to ~126 by 15:43). Switch with
  `printf '%s\n' <key> > <repo>/.tavily_key` — no restart needed.
* **Target**: both arms stop at the first **30** tasks → R1 rounds `--limit 20, 26, 30`
  (it had 14 done), R2 rounds `--limit 8, 14, 20, 26, 30` (it had 2 from the smoke).
* **Meter**: `_analysis/round_meter.sh` → `_analysis/round_meter.log`, one line a
  minute: `r1rows / r2rows / r1key / r2key / reserve`. Derive burn as
  `delta(key)/delta(rows)` between round boundaries.
* **Round-1 state (15:45)**: R1 14 rows, relaunched bounded at 3 workers (the
  unbounded `--limit 0 --workers 6` runner was stopped — it would have run all 132).
  R2 smoke (2 tasks, 2 workers) in flight to validate the enumeration patches on real
  data. Balances: r1key 3365, r2key 4952, reserve 126.
* **Judge at the end only** — judging costs no tavily credits, so the arms can be
  scored once both are stable at 30 tasks.

### 9b. CORRECTION (2026-11-19 16:05): the rotatable key file was being bypassed

`printf … > <repo>/.tavily_key` did **not** take effect for the searcher, so both arms
kept spending the key that `.env` exports. Root cause, in order:

1. `projects/deep_research/v2/searcher.yaml:48` sets `tavily_api_key: <TAVILY_API_KEY>`.
   `ms_agent/config/config.py:280-296` expands that `<NAME>` placeholder from `extra`
   (= env) at config-load time, so the config carries a **real key string**.
2. `websearch_tool.py` builds `self._api_keys['tavily'] = tool_cfg.tavily_api_key or _resolve_tavily_key()`
   — the explicit config value wins, so the key file is never consulted.
3. Same for the fetcher: `_create_fetcher(..., api_key=kwargs.get('tavily_api_key'))`.

Symptom to look for: the arm's own key balance stays flat while *another* key drains
(we watched `.env:62` go 126 → 1 in six minutes while `.env:60/61` ticked up).

Fix applied to **both** trees (2 edits in `ms_agent/tools/search/websearch_tool.py`):
`api_key=_resolve_tavily_key() or api_key` (engine) and
`api_key=_resolve_tavily_key() or kwargs.get('tavily_api_key')` (fetcher). When no key
file exists `_resolve_tavily_key()` falls back to `$TAVILY_API_KEY`, so behaviour is
unchanged for a normal checkout. Launch scripts additionally
`export TAVILY_API_KEY=$(cat $REPO/.tavily_key)` as a second line of defence.

**Verification recipe (use this, not code reading):** set `TAVILY_API_KEY` to the
*wrong* key, pass the literal `'<TAVILY_API_KEY>'` as `api_key`, and check what the
engine resolves:

```bash
cd <repo> && TAVILY_API_KEY=<wrong-key> python -c "
from ms_agent.tools.search.websearch_tool import get_search_engine
print(get_search_engine('tavily', api_key='<TAVILY_API_KEY>')._api_key[:12])"
# must print the .tavily_key value
```

Then confirm empirically on the meter: the arm's own key must fall ~50 credits/min per
3 concurrent tasks. Measured after the fix (16:00→16:03): r1key 3382→3224.

* Cost of the bug: `.env:62` was drained to ~1 credit while the arms were pointed at it.
* The row `task57+` in R1 was written during that window and backfilled on restart.
  Spot-check says it is healthy (114 web_search calls, 263 bodies, 42 notes, 90,678 B
  report), so it was kept rather than re-run.

### 9c. R2 v2 (2026-11-19 16:25): the names checklist must match the rubric's granularity

The first R2 build piped the whole inventory bullet into `claim_checklist`, so a
single entry could bundle a dozen names ("India: A; B; C") and label-only lines
("**Acronyms list from source:**") entered the checklist as un-assertable items.
Because the rubric scores names individually, that defeated the mechanism: the
writer could satisfy one entry while still omitting most of its names.

`_extract_names` (R2 tree only) now:
* splits each inventory bullet on `;` `；` `、` and on `→`/`->`, and splits
  "Category — Member" when the tail looks like a name (capitalised/CJK, ≤60 chars)
  but keeps the head of "Name — description";
* strips enumerator prefixes ("(ii) ", "and (v) ", "(2) ") and drops label-only
  lines, label-plus-quoted-prose, statistic lines (`1,234,567`), and any fragment
  with no capitalised word (prose) — CJK is exempt from the case test;
* caps each entry at 120 chars.

Verified on the 10 real R2 notes of the aborted smoke round: 66 bundled items
→ **226 individually named entries** (features/people/documents/cities), with
junk down to a handful; the 4 frozen heading shapes still parse
(`## NAMES MENTIONED`, after `## KEY FACTS`, absent → `[]`, `**bold**`).

The 2-task smoke was stopped and restarted so the whole arm runs one build
(arm-internal consistency beats 2 tasks of sunk cost). Frozen as
`_freeze/r2_v2_{worktree.diff,hashes.txt,head.txt}`; the previous freeze
(`r2_*`) is kept for provenance. Stale workdir renamed `runs_2_aborted_coarse`.

Lesson for the playbook: a deterministic coverage checklist is only as good as
its granularity — generate one entry per *scored unit*, not per source line.

### 10. Matched-subset interim comparison (zero credits)

Judge scoring costs no Tavily credits but is slow, so we also track a judge-free
leading indicator on whatever tasks both arms have finished. Build a filtered
runs root of *symlinks* to the shared task dirs (one per arm) and point
`name_loss_trace.py --runs` at it: the rubric's quoted spans are the same units
in both arms by construction.

Symlinks must live outside /mnt/d (drvfs refuses some link/move operations);
/tmp works. Do not `rm -rf` the temp dirs - the sandbox refuses recursive
deletes; use a fresh timestamped directory each run.

First result (15 tasks, 2026-11-19 16:26): report 35.27% -> 39.86%, absent
48.79% -> 45.17%, paired mean +5.84 pp, 10W/2L/3T, p=0.019.
Stored: `_analysis/results/name_loss_r1_vs_baseline_15.md`.

**Matched pair read, same two tasks in four arms (2026-11-19 17:57)** — `task51` + `task7`,
92 quoted spans, roots in `/tmp/m3/<arm>`, json in `results/name_loss_m3_<arm>.json`:

| arm | report | notes_only | bodies_only | absent |
| --- | --- | --- | --- | --- |
| baseline | 30.43% | 3.26% | 5.43% | 60.87% |
| `r1pre` (R1 prompts, checklist truncated away) | 34.78% | 2.17% | 7.61% | 55.43% |
| `r1b` (R1 prompts + bundle fix) | 33.70% | 3.26% | 7.61% | 55.43% |
| `r2b` (R1 + enumeration + bundle fix) | 35.87% | 2.17% | 5.43% | 56.52% |

Read it with the noise budget in hand: 1 span = 1.09 pp, so the ±1-span spread between `r1pre`
and `r1b` is *nothing*. What survives is only the coarse statement that all three intervention
arms sit above baseline on the report bucket (+3.3 to +5.4 pp) while `absent` stays at ~51–56%
for everyone — retrieval, not writing, remains the dominant loss. The bundle fix does **not**
show up in this proxy on this pair; if it pays, it must pay through rubric items that the
quoted-span proxy does not represent, which is precisely what the judge contrast tests. Do not
upgrade this table into a claim.

### 11. Process detection (two traps that cost us real time)

`pgrep -f 'ms-agent/ms-agent/.*dr_bench_runner\.py'` gives a **false negative**: the
runner's argv is relative (`projects/deep_research/v2/eval/dr_bench_runner.py`)
and the repo path only appears as its cwd. Detect runners with
`pgrep -f 'dr_bench_runner[.]py'` and separate the arms by `readlink /proc/<pid>/cwd`.

`pgrep -f 'cli[.]py run'` likewise splits arms only via cwd. Never use a bare
`pkill -f` on these patterns: it matches the `bash -lc` wrapper of the command
that ran it and kills the shell (exit 15).

Killing a runner with `kill -TERM` does **not** reap its `cli.py run` children -
they keep burning credits as orphans, so kill them explicitly. Orphans keep
writing to the killed runner's work_root, which may be a stale root (see §9c);
check `readlink /proc/<child>/cwd` before deciding whether their work is adoptable.

### 12. The framework silently truncates every tool result (2026-11-19 16:45) — the reason R1's checklist never arrived

**Symptom.** `claim_checklist` (the deterministic coverage list built from each chapter's
`## KEY FACTS`) appeared in logs and in the reporter's memory conversation, and
`commit_chapter` carried `claim_checklist_acknowledged: true` -- yet the array key
`"claim_checklist":` occurred **zero** times anywhere. The reporter was told a required
list existed and dutifully acknowledged it, without ever seeing an entry.

**Mechanism.** `ms_agent/tools/tool_manager.py:49-80 _truncate_tool_output(response, tool_ins)`:
`budget = tool_ins.max_output_chars or $MAX_TOOL_OUTPUT_LEN (20000)`; when
`budget != SELF_MANAGED_OUTPUT` and the payload is longer than the budget, `keep='both'`
returns `response[:budget//2] + notice + response[-budget//2:]` where `notice` is the
literal `...[SYSTEM: Output truncated, N chars total, showing first and last 10000 chars]...`.
`projects/deep_research/v2/tools/report_tool.py` declared nothing, so its bundle (106,553
chars on `task51`) was cut to 20,092: the checklist sat *after* `notes_content` in the
middle and was thrown away, while `claim_checklist_note` (last key) survived. Under-budget
payloads are returned untouched, which is why the small early bundles hid the bug.

**Fix (both trees).** (a) `class ReportTool` declares `max_output_chars = SELF_MANAGED_OUTPUT`
(= `math.inf`, `ms_agent/tools/base.py:9-15`) so the generic truncator stands down; (b) the
tool bounds its own payload via `_bound_bundle_payload()` with the checklist first, budgets
`_BUNDLE_CHAR_BUDGET = 40000` / `_NOTES_EXCERPT_CHARS = 1200`, excerpt ladder
1200 -> 800 -> 480 -> 240 -> 160, then whole notes dropped from the tail
(`notes_omitted`, `notes_omitted_note`), and only then checklist entries popped
(`claim_checklist_truncated`).

**Verification** -- `_analysis/test_bundle_fix.py` (real notes from
`runs_r1/ms_deepresearch_v2_r1/task51`, 13-note chapter subset, 46 checklist entries):

| step | result |
|---|---|
| A pre-fix | 93,333 chars -> 20,091; array key gone; 0/46 entries in the kept head; note survives |
| B post-fix | 29,330 chars, truncator returns it untouched; 46/46 entries intact inside the first 10K chars; 13/13 notes (1,221-char excerpt); input mapping unmodified |
| C property | `ReportTool.__dict__['max_output_chars'].fget(None) -> inf` |
| D stress (all 48 notes of the task) | 31,442 chars; 48/48 notes; 40/40 checklist entries |

`RESULT: PASS`. Patch order on a fresh worktree: `apply_bundle_fix.py --apply` then
`set_bundle_budget.py` (the former plants the structure at 19K/700, the latter converges to
40K/1200). Freezes: `_freeze/bundle_fix_{ms-agent,ms-agent-r2}.diff` (regenerated against the
converged state) plus per-file sha256 in `_freeze/bundle_fix_hashes.txt`.

**Consequence for the experiment.** All 15 R1-pre tasks -- and every R2 smoke task -- ran
with the treatment silently inert, so neither arm has yet tested what it was designed to
test. Rows already written stay as the `R1-pre` reference point; the fixed arms must use new
names, new output files and new work roots (`r1b`/`r2b` -> `runs_r1b`/`runs_r2b`) because
`--limit N` + `_load_existing_ids()` would treat the pre-fix rows as done. Four-point design:
baseline (132 tasks, judged) / R1-pre (15, checklist dropped) / R1b-post (checklist delivered)
/ R2b-post (R1b-post + the enumeration channel).

**Round started 2026-11-19 16:44**: `launch_round.sh r1b 12 3` and `launch_round.sh r2b 12 3`,
matched subset = the first 12 query ids (`task7 task1+ task51 task2+ task52 task3+ task53 task4
task4+ task54 task5+ task55`). Per-arm key: r1b -> k1 (2,658 credits at start), r2b -> k2
(4,569). Both arms have a fresh `key_watch.sh` on their log (`_pilot/key_watch_r{1,2}b.log`)
and `round_meter.sh` now prints `r1brows`/`r2brows`.

**How to verify delivery in vivo (replaces the old `chk=` reading):** grep the reporter's
memory json (`runs_<arm>/<model>/<task>/.ms_agent/memory/*reporter_tool*.json`) for
`"claim_checklist":` -- the array must be present, and `claim_checklist_truncated` must be
absent or false. `r1_health.py`'s `chk=` counts bare log mentions (including
`claim_checklist_note`) and therefore does **not** prove delivery.

#### 12b. Measured delivery, per task (2026-11-19 16:52)

`_analysis/check_delivery.py` reads the **model-visible** conversation (the agent memory json),
not the logs, and reports per task whether a real `"claim_checklist": [...]` array was present.

Pre-fix arm (`runs_r1/ms_deepresearch_v2_r1`, 20 task dirs on disk):

```
delivered: 1/20 tasks; total checklist entries visible: 170
task6+    mem=9 arrays=3 entries=170 trunc=False marker_in_mem=17 max_tool_chars=21955  DELIVERED
task51    mem=8 arrays=0 entries=0   trunc=False marker_in_mem=24 max_tool_chars=21956  dropped
task2+    mem=7 arrays=0 entries=0   trunc=False marker_in_mem=21 max_tool_chars=102467 dropped
... (18 more tasks, all arrays=0)
```

So for **19 of 20 tasks the model never saw a single checklist entry**, while the
`...[SYSTEM: Output truncated, N chars total, showing first and last 10000 chars]...` marker
appears 2-24 times per task's memory: the payload was cut every time. The single exception,
`task6+`, is the case whose bundle fitted under the 20,000-char budget and was therefore
returned untouched -- which is exactly why the bug is easy to miss and why log-side counters
(`chk=`) looked healthy. Artifacts: `_analysis/results/delivery_r1pre.{txt,csv}`.

Use the same command on a fixed arm -- every task must report `delivered=True`, `trunc=False`,
`arrays>=1`, and `claim_checklist_truncated` absent/false:

```
$VENV/bin/python _analysis/check_delivery.py --runs <results>/runs_r1b/ms_deepresearch_v2_r1b
```

### 12c. How much evidence the baseline arm actually saw (2026-11-19 16:56)

```
$PY _analysis/bundle_visibility.py --workers 8 \
    --csv _analysis/results/bundle_visibility_baseline.csv
```

Reads `.ms_agent/memory/*reporter_tool*.json` (model-visible), parses
`Output truncated, (\d+) chars total`, joins per-chapter `reranked_evidence ∪ candidate_evidence`
from `reports/chapters/chapter_*_meta.json`.

Full baseline arm: **117/132 tasks** had ≥1 truncated bundle; **395** bundles;
16,206,445 → 9,036,369 chars ⇒ **55.76 % visible**; mean bundle **38,071** chars (max 99,906);
mean intended evidence **10.7 notes/chapter**. Sample of 12: 10/12 affected, 46.9 % visible.

Implication for reading our four-point table: the bundle fix is a **confounded, first-order
intervention** — `R1b/R2b vs baseline` mixes (truncation fix) with (checklist delivery).
Decompose with `R1-pre vs baseline` (checklist inert ⇒ isolates nothing but noise),
`R1b vs R1-pre` (both changes), plus the zero-credit in-arm mechanism pair
`check_delivery.py` (arrived?) and `checklist_uptake.py` (consumed?).

### 11b. Watchdog false positive killed a healthy round (2026-11-19 16:56) -- read this before trusting a stop

`_pilot/key_watch.sh` matched a line of **page text the agent was reading**, not an error:

```
[task1+] ... Para No.35 of AIR of BISP} 2.4.18 Unauthorized change in PMT scores of the
beneficiaries under new NSER survey recalculated in the FY 2020-21 ...
```

The old `PAT` had a bare `Unauthorized` alternative, so it TERM'd runner `465238` (the r1b
round) after 13 minutes. Damage:

| what happened | why it mattered |
|---|---|
| runner 465238 killed | r1b had 0 rows; the round was lost |
| its 3 `cli.py run` workers survived as orphans (reparented to `/init`) | they kept spending search credits writing evidence nobody would ever collect |
| `key_watch.fired` looked authoritative | the stop was only discovered by noticing the runner was missing from `ps` |

Recovery that worked: kill the orphan workers first (`kill -TERM` each pid, then `-9` if
needed), move their partial work dirs aside
(`$RES/runs_r1b_aborted_watchdog/`), park the killed round's log as
`r1b_round_limit12.watchdog-killed.log`, then relaunch. Nothing to clean in the raw jsonl
(it was still 0 rows).

Hardened script (do not revert): `PAT` now requires an error-shaped token
(`Tavily HTTP 4xx`, `"code":40301`, `hourly_cap_reached`, `insufficient credit`,
`out of credits`, `Payment Required`, `quota exceeded`, `Unauthorized API key`) **and** the
line must contain a framework-output marker (`[web_search]`, `[ERROR`, `[WARNING`,
`[INFO:ms_agent]`, `Tavily`). It also captures `pgrep -P $RUNNER` **before** killing the
runner and TERMs/KILLs those children, so no orphan can burn credits. Marker file is now per
arm (`key_watch_r1b.fired`, `key_watch_r2b.fired`).

Rule for the future: **a fired watchdog is a hypothesis, not a diagnosis** -- read the
marker, confirm the matched line is a transport/auth error, and only then switch keys.

## 13d. Did the writer actually receive the bundle? (`bundle_delivery.py`)

`check_delivery.py` reads `.ms_agent/memory/*reporter_tool*.json` — the **researcher's** copy
of the reporter transcript — so its notices mix two truncation sites (tool boundary vs
delegation boundary, see PLAYBOOK §13b) and it can report "delivered 0/5" while the reporter
actually received everything (observed on `runs_r1b/task51`).

Use the shape-based instrument instead:

```bash
PY=$WS/ms-agent/venv/bin/python
$PY _analysis/bundle_delivery.py --csv _analysis/results/bundle_delivery.csv
$PY _analysis/bundle_delivery.py --runs $RES/runs_r2b/ms_deepresearch_v2_r2b
```

It walks every `.json` under a task's `.ms_agent/memory/`, keeps strings that *look like* a
chapter bundle (`"notes_content"` / `"claim_checklist"` / `"chapter_title"`+
`"relevant_evidence"`), and prints per task: payload count, how many carry
`Output truncated, N chars total`, how many kept the `"claim_checklist": [` array, and how
many `[xxxxxx]` entries that array held.

Readings (2026-11-19 17:45, zero judge credits):

| arm | payloads visible | truncated | array survived | entries |
| --- | --- | --- | --- | --- |
| **baseline** (132 tasks) | **142** | **118 (83.1 %)** | n/a | 0 |
| pre-fix `runs_r1` (15 tasks) | 16 | 15 | 3 (all `task6+`) | 170 |
| pre-fix `runs_20` (3 tasks) | 4 | 4 | 0 | 0 |
| post-fix `runs_r2b/task51` | 4 | 0 | 4 | 291 |
| post-fix `runs_r1b` | 0 visible (log 13/13 with array) | — | — | — |

The baseline row is the cross-arm headline: **142 visible chapter-bundle payloads, 118 of them
returned at exactly 20,091–20,092 chars** (24 fit under budget). Only 58 of 132 tasks still had
any bundle payload left in that memory file, hence the lower-bound caveat.

**Caveat to state whenever you quote these numbers**: the delegation layer may delete a
payload from the memory file entirely, so every count is a **lower bound** on delivery — a
zero means "not visible here", not necessarily "never delivered". Cross-check the reporter's
own trace (`ms_agent.log`, `"tool_name": "report_generator---prepare_chapter_bundle"`) when a
zero matters.

### 13e. Two uptake instruments, and which one lies (2026-11-19 17:50)

`checklist_uptake.py` (memory-sourced) and `checklist_uptake_log.py` (log-sourced) answer the
same question — "did the delivered checklist reach the final report?" — but only the second one
is usable on a finished task.

```bash
PY=$B/ms-agent/venv/bin/python
# WRONG on finished tasks (the delegation layer censors the payload out of memory):
$PY _analysis/checklist_uptake.py --runs $RES/runs_r1b/ms_deepresearch_v2_r1b
# RIGHT (mines <taskdir>/ms_agent.log, reassembles the `"claim_checklist": [` block):
$PY _analysis/checklist_uptake_log.py --runs $RES/runs_r1b/ms_deepresearch_v2_r1b
$PY _analysis/checklist_uptake_log.py --runs $RES/runs_r2b/ms_deepresearch_v2_r2b
```

Measured (zero judge credits):

| arm | task | entries | keys | keys in report | entry uptake | key uptake |
| --- | --- | --- | --- | --- | --- | --- |
| `r1b` | task51 | 12 | 19 | 10 | 0.625 | 0.526 |
| `r1b` | task7 | 23 | 87 | 34 | 0.864 | 0.391 |
| `r2b` | task1+ | 5 | 2 | 1 | 0.500 | 0.500 |
| `r2b` | task7 | 16 | 71 | 53 | 1.000 | 0.746 |

pooled `r1b` 44/124 = 0.355, `r2b` 54/89 = 0.607.

Traps, in the order they bit us:
1. **The memory-file zero is a false zero** — `checklist_uptake.py` reported `key_uptake=0.000`
   for `r2b/task51` while its own log holds 12 checklist entries. Never quote a memory-sourced
   zero without the log cross-check.
2. **Do not `json.loads` the log.** The logger pretty-prints with raw newlines and abbreviates
   long entries to `...`, so parsing dies with `Invalid control character at ... (char 2xx)`.
   Strip the `[LEVEL:name]` prefix per line, reassemble by bracket balance, and regex entries:
   `ENTRY_RE = re.compile(r'"\[[0-9a-fA-F]{4,8}\](?:[^"\\]|\\.)*"', re.S)`.
3. **Entry-level uptake is the sturdier statistic**; keys are a subset of each entry (log
   abbreviation), so key uptake is a lower bound.
4. Only ~2 tasks per arm currently have both a retrieved checklist and a finished report — this
   is a leading indicator, not a scored result.

### 13f. Pricing the truncation bug: `truncation_dose.py` (null result, 17:55)

```bash
$PY _analysis/truncation_dose.py     # joins bundle_delivery_baseline.csv + name_loss_trace + baseline judge scores
```

Reads per-payload delivery, the per-task name-level layers and the judged total, then reports the
dose–response of truncation on outcomes. Result on the baseline arm (**all ≈ 0**): truncated-count
vs report_rate +0.055 / absent_rate −0.031 / judge +0.001; delivered-share +0.093 / +0.013 /
+0.028; partials controlling `log(spans)` +0.090 / −0.012 / +0.014 / −0.019. Clean contrast: no
visible cut (n=5) 0.362 / 0.564 / 0.446 vs every visible cut (n=41) 0.345 / 0.508 / 0.461.

**How to use this, and how not to**: it is *not* evidence that the bug is harmless — 74/130 tasks
are censored out of the x-axis and 41 of the 56 measurable tasks are uniformly cut, so there is no
variance to price. It means the causal claim must come from the designed contrast (`R1-pre` vs
`R1b-post`, and the `bf` arm that fixes only the bundle layer). Quote it as "observational
dose–response on one arm is null; intervention effect pending".

### 14. Scoring the post-fix arms in one command (2026-11-19 18:00)

```bash
bash _analysis/score_postfix.sh            # r1b + r2b (default), or pass arm names
```

Walks `raw_data/<arm>.jsonl`, skips arms whose `result_<arm>.jsonl` already exists, refuses to
start if another `run_evaluation.py` is alive (one judge at a time), then prints the
`four_point.py` matched-subset table over whichever of baseline / r1pre / r1b / r2b / bf are on
disk. `result_*.jsonl` is append-only — delete the file to re-score an arm.

### 15. Budget plan for the remaining rounds (2026-11-19 18:00)

Unit cost measured earlier: ~142 credits/task (70–280). Balances and obligations:

| arm | key | tasks done / planned | credits left after | note |
| --- | --- | --- | --- | --- |
| `r1b` (R1 + bundle fix) | K1 | 2 / 12 | 1697 − ~1420 ≈ **280** | tight; watchdog armed |
| `r2b` (R2 + bundle fix) | K2 | 3 / 12 | 4280 − ~1280 ≈ **3000** | |
| `bf` (bundle fix only) | K2 | 0 / 12 | 3000 − ~1700 ≈ **1300** | launch after `r2b` ends |
| K0 | — | — | 61 | reserve only |

So the full four/five-arm matched comparison at 12 tasks is affordable, with ~1300 credits to
extend whichever arm looks most informative afterwards. Do **not** start `bf` while `r2b` is
still running on K2 — they would split the same key and the per-arm consumption would stop being
attributable.

### 16. The credit fuse must be scoped to its own arm (2026-11-19 18:20)

`watch_arm.sh` originally matched **any** `key_watch.sh` process when deduplicating
(`ps -eo pid,ppid,args | awk '$4 ~ /key_watch\.sh$/ {print $1}'`). Consequence, observed
directly: launching the r2b fuse at 18:03 **terminated the r1b fuse** started three seconds
earlier, and the launcher still printed `[ok] watchdogs alive now: 1` because it counted only
the watchdog it had just spawned. r1b then ran with no fuse — the exact state this script
exists to prevent — and it was found only by listing processes by hand.

Fix: every match is scoped to this arm's runner pid, which is unique per arm and sits at
`argv[5]` (`bash <key_watch.sh> <LOG> <RUNNER> <MARKER>`):

```bash
ps -eo pid,ppid,args | awk -v r="$RUNNER" '$4 ~ /key_watch\.sh$/ && $6 == r {print $1}'
```

Verified: relaunching r1b's fuse left r2b's pids (`689269 689273`) untouched, and both arms
then reported `root watchdogs = 1`.

Rule of thumb: a launcher that "cleans up existing instances" of a **named** process must always
scope the match to the *resource it is protecting* (here: the runner pid), never to the process
name alone — otherwise starting arm B silently disarms arm A.

### 17. Did a dimension's move come from one task? (`dim_shift.py`, zero judge credits)

```bash
$PY _analysis/dim_shift.py "$BT/result_ms_deepresearch_v2_baseline.jsonl" \
                             "$BT/result_ms_deepresearch_v2_r1.jsonl" --dim analysis
```

Prints the paired gain/loss/held counts for one dimension, the per-task net movement, and the
share of gross movement carried by the top-1/3/5 tasks. Use it **before** writing any
"this arm is worse at <dimension>" claim: the R1-pre `analysis` delta of −9.86 pp turned out to
be 49% one task (`idx 9`) and 70% three tasks, while the same arm's `info_recall` gain of
+4.98 pp was diffuse (top-1 = 17%). An `idx` whose result is `{"error": "batch N failed after
M retries"}` is reported as UNJUDGED and excluded rather than read as a zero — the same trap
that made `idx=2` look like a catastrophic task in the first R1-pre pass
(re-judged separately on 18:06 via `judge_subset.sh <raw> <arm> 0 2`, which keeps only that idx).

### 18. What `idx` means, and the judge's batching limit on long reports

`idx` is **not** a row number in an arm's raw jsonl. It is the `idx` field carried by
`tasks_and_rubrics.jsonl`, and `run_evaluation.py` pairs `report_<arm>/<arm>/idx-<N>.md` with the
entry whose `idx == N`. Rubric items live at `content.rubric.{info_recall,analysis,presentation}`.

For the first-12 matched subset (1-based positions in the tasks file, which is *not* the order the
runner finishes tasks in):

| idx | id | idx | id | idx | id |
|---|---|---|---|---|---|
| 1 | task7 | 5 | task52 | 9 | task4+ |
| 2 | task1+ | 6 | task3+ | 10 | task54 |
| 3 | task51 | 7 | task53 | 11 | task5+ |
| 4 | task2+ | 8 | task4 | 12 | task55 |

(13 = task6+, 14 = task57, 15 = task57+, 16 = task8.) Confirmed by size: `idx-2.md` is 93,197 B =
`task1+`'s report, and the R1-pre `analysis` collapse sits on `idx 9 = task4+`.

**Judge batching fragility.** `validate_batch_result()` (`run_evaluation.py:268`) requires the
model to return exactly `len(batch)` results whose `rubric_item` strings contain every requested
item verbatim. For `idx 2` (`task1+`, 109 rubric items, 93 KB report) every attempt at
`--chunk_size 8` failed: `[warn] batch attempt N/30 validation failed: rubric_item mismatch or
wrong count`, twice independently (the original pass and a dedicated `judge_subset.sh … 0 2`
re-judge), ending in `{"error": "batch 8 failed after 10 retries"}`. The baseline's `idx 2`
(78,658 B report, 0 errors across all 132 tasks) was fine, so this is a **report-length × batch-size**
interaction, not an arm property. Workaround — re-judge that one idx with smaller batches:

```bash
cd "$BT"
$PY -u run_evaluation.py --pdf_dir report_subset_ms_deepresearch_v2_r1_recheck \
  --out_jsonl result_subset_idx2_cs2.jsonl --tasks_jsonl tasks_and_rubrics.jsonl \
  --chunk_size 2 --max_workers 1 --log_file run_eval_idx2_cs2.log
```

`--chunk_size 2` splits the same 109 items into 55 batches and clears validation. **Count
`{"error": ...}` entries before comparing arms** (`jq`-style scan of `result.scores`): an arm with
one unjudged idx silently loses that task's denominators, and `pair_result.py`'s macro row then
mixes `n=1009` against `n=900`.

### 19. Arm `pf`: licensed public-value fallback (the refusal fix)

`pf = r1b + provenance rule`. Built from `5cd685af`, then the 14 R1-tracked files copied in, then
`_analysis/apply_pf.py` (patches the reporter prompt only): P1 scopes the `No hallucination
completion` constraint to defer to the new rule, P2 appends rule 8
*Documented-public-value fallback (only after the evidence path is exhausted)* — when the task
explicitly asks for a value, it is a documented public figure, and the attached evidence lacks it,
the writer MUST state the value with an inline provenance marker (`OVX mean 36.16（公开文献值，未经本轮来源复核）`)
and MUST NOT attach `[n]` citations or invent a source. Entity-specific/private/attributed figures
keep the refusal path; preference order is *marked fallback > empty cell > fabricated precision*.

Reporter prompt: `4eae7385…` (20,284 chars, R1) → `8ff13197…` (22,654 chars). Tree diff 14 files,
566 insertions(+), 41 deletions(-). Frozen: `_freeze/pf_{head.txt,only.diff,hashes.txt}`.
Launch: `bash _analysis/launch_round.sh pf 12 3` (needs `$B/ms-agent-pf/.tavily_key`).

Why this is the highest-value remaining arm: R1-pre lost `analysis` at −9.86 pp, 49% of it on
`idx 9` alone, and the whole of that task's loss is 21 numeric table cells the writer refused to
write while the baseline wrote them from the same (absent) evidence. Refusal markers rose 19 → 118
across the 15 matched tasks, and `r(Δrefusals, lost criteria) = +0.598`.

**Correction (18:26).** That `+0.598` came from an inline one-off that counted the *unjudged* `idx 2`
(whose entry is `{"error": "batch 8 failed after 10 retries"}`) as "all 20 criteria lost". The
reproducible instrument is `_analysis/refusal_census.py`, which excludes `{"error": ...}` rows:

```
$PY _analysis/refusal_census.py \
  --arm baseline="$BT/report_baseline/ms_deepresearch_v2_baseline" \
  --arm r1pre="$BT/report_ms_deepresearch_v2_r1/ms_deepresearch_v2_r1" \
  --judge baseline="$BT/result_ms_deepresearch_v2_baseline.jsonl" \
  --judge r1pre="$BT/result_ms_deepresearch_v2_r1.jsonl" \
  --json _analysis/results/refusal_census_baseline_vs_r1pre.json
```

```
arm        tasks  refusals  per task     chars
baseline     132       146      1.11   4557826
r1pre         15       118      7.87    779903
r(delta_refusals, lost criteria) = 0.7508  (n=15)
tasks where r1pre refuses more than baseline: 10/15
```

So the correct figure is **r = +0.7508**, and the per-task table (the 15 baseline refusal counts sum
to the 19 quoted above) is in `_analysis/results/refusal_census_baseline_vs_r1pre.json`. The lesson
generalises: a leading indicator that silently scores an unjudged task as a total loss manufactures
correlation. Always exclude `{"error": ...}` rows *inside* the instrument, not in the reading.
Note also that `report_baseline/<model>` is not named like the `score_arm.sh` output
(`report_<arm>/<arm>`) — and quote `$BT`, which contains a space.


### 20. Budget plan after the first rounds (measured at 18:18)

Balances: `K0 thb-xef8… = 142`, `K1 thb-9ckw… = 1178`, `K2 thb-34vf… = 4062`. Cost ≈ 142
credits/task; a 12-task round ≈ 1700.

| arm | key | tasks left | ≈ credits | note |
|---|---|---|---|---|
| r1b | K1 | 7 (rows=5/12) | ~990 | will drain K1; the fuse TERMs the runner, expect a short round |
| r2b | K2 | 8 (rows=4/12) | ~1140 | finish the matched 12 |
| pf | K2 | 12 | ~1700 | **run after r2b stops** (same key ⇒ unattributable burn otherwise) |
| bf | K2 | 8 | ~1140 | biggest remaining slice; shares idx 1–8 with r1b/r2b |
| — | K0 | — | 142 | emergency only |

Sum ≈ 4970 against 5382 available ⇒ ~400 reserve. **Never start two arms on the same key at once**,
and write the key file only after the previous arm's runner has exited.


### 21. `ungrounded_credit.py` — "how much of this arm's credit came from values it never held?"

Zero judge credits. Answers: of the rubric points an arm earned, how many refer to numbers that do
**not** appear in the evidence store it was actually handed. This is the leading indicator for the
`pf` / provenance question, and it explains *why* a refusal rule costs score.

```
$PY _analysis/ungrounded_credit.py --evidence notes \
  --runs "$RES/runs_baseline/ms_deepresearch_v2_baseline" --result "$BT/result_ms_deepresearch_v2_baseline.jsonl" --label baseline \
  --runs "$RES/runs_r1/ms_deepresearch_v2_r1"             --result "$BT/result_ms_deepresearch_v2_r1.jsonl"       --label r1pre \
  --tasks "$BT/tasks_and_rubrics.jsonl" --idx 1,3,4,5,6,7,8,9,10,11,12,14,15,16 \
  --json _analysis/results/ungrounded_credit_notes.json
```

Per dimension it prints `earned / of which ungrounded (share) / grounded / missed&ungrounded /
written-but-ungrounded`; `--json` keeps per-task detail.

**`--evidence` decides the answer — this is the landmine.**

| setting | what counts as "the arm could have seen it" | result on baseline |
|---|---|---|
| `notes` | `<run_dir>/evidence/notes/*.md` (what the writer is handed) | analysis **14/26 ungrounded = 53.8%** |
| `bodies` | fetched pages under `.ms_agent/web_search/**/bodies/` + `search_result_*.md` | — |
| `all` (default) | both | analysis **0/26 = 0.0%** (saturated) |

`all` saturates because there are ~150 fetched markdown files per task: *any* 2-digit number occurs
somewhere, so `grounded == earned` for every arm and dimension. **Use `notes`** — the store the
writer actually saw — or the instrument will report the opposite of the truth in both directions.
(Same family as §13b/§13d: the measurement boundary, not the model, sets the number.)

Result on the shared 14 idx: baseline earned 26 `analysis` points of which 14 (53.8%) were ungrounded,
writing 11 such values anyway; r1pre earned 4, all grounded, leaving 19 missed&ungrounded. At the task
level (`idx 9 = task4+`): baseline `earned=21 grounded=7 ungrounded=14 written=11` vs r1pre
`earned=0 missed&ungrounded=18`. So the `analysis` gap is payment for recalled values, not a
capability loss.

Caveats: "grounded in notes" is a **weak** test (a 2-digit coincidence counts); denominators are small
(26 vs 4) — read direction and magnitude, not decimals. Also: `--idx` is mandatory when comparing
arms, because a whole-arm run (baseline, 132 judged) and a 14-task arm are not comparable columns —
the earlier `ungrounded_credit_v2.json` mixed exactly those and is not citable.


### 22. `merge_results.py` — one row per idx, or the comparisons lie

`run_evaluation.py --out_jsonl` **appends without de-duplicating**, and a single idx can be judged
twice (the arm run plus a `--chunk_size 2` recheck of one file — see §18). Every downstream tool
(`pair_result.py`, `four_point.py`, `dim_shift.py`, `refusal_census.py`, `ungrounded_credit.py`) keys
on idx, so a duplicate row silently double-counts one task.

```
$PY _analysis/merge_results.py \
  --in "$BT/result_ms_deepresearch_v2_r1.jsonl" \
  --in "$BT/result_subset_idx2_cs2.jsonl" \
  --out "$BT/result_ms_deepresearch_v2_r1_full.jsonl" --drop-errors
```

* Later `--in` wins for the same idx; the tool prints `rows/errors` per input, the final unique-idx
  count, which idx were overridden, and which were dropped.
* **Both modes are useful**: without `--drop-errors` it warns that an error row is still present
  (e.g. `idx=2` carrying `{"error": "batch 8 failed after 10 retries"}`); with it those rows are
  removed so the arm has only real scores. Never compare arms while one of them still contains an
  error row — the error row contributes no criteria, which reads as "this task scored zero".
* The `errors=` counter must count error rows **regardless** of `--drop-errors` (an early revision
  only counted them while dropping, so the default mode always reported a clean file).

Live example (2026-11-19 18:50): `result_ms_deepresearch_v2_r1.jsonl` has 15 rows, `errors=1`
(`idx=2`); the first recheck attempt (`result_subset_ms_deepresearch_v2_r1_recheck.jsonl`, 109 B)
failed the same way with **30** retries, which is what motivated the `--chunk_size 2` rerun now
running as `result_subset_idx2_cs2.jsonl` (it writes only when the whole eval finishes).


### 23. `r1_health.py` counted the wrong thing, and it inverted a conclusion

`count_log()` used to count lines containing the literal `[WORKFLOW GUARD]`. That marker is injected
into the reporter's **messages list** and is therefore **never written to `ms_agent.log`** — so the
column read `guard=0` for every task in every arm, including tasks whose logs contain

```
[WARNING:ms_agent] ReporterCallback: workflow guard fired (6 evidence reads, 0 prepare_chapter_bundle calls, injection 1/2).
```

Fixed to count `'workflow guard fired' or '[WORKFLOW GUARD]'`. Corrected totals on the post-fix arms:
**`runs_r1b` 10 injections** (task1+ 1, task2+ 2, task3+ 2, task51 1, task52 2, task7 2) and
**`runs_r2b` 12 injections** — i.e. **10 of the 12 completed post-fix reports needed the guard**, and
the arm-level line now reads `guard injections: 10` / `12`. The earlier reading ("guard never fires,
so the prompt fix was sufficient") was an artefact and is retracted in PLAYBOOK §3.

Lesson (same family as §13b/§22): when an instrument reports zero for a mechanism you can see running,
suspect the instrument first. Prefer the log line the code actually emits over the marker you *wish*
it emitted, and cross-check a counter against the raw `grep` before quoting it as evidence.

### 24. Which report file does the judge actually read? (2026-11-19 18:58)

**§10's matched-subset table was measured on the wrong file for some arms. Superseded by
the table below.**

`dr_bench_runner.py` reads the article it hands to the judge from
`_find_report_md(workdir)` (`projects/deep_research/v2/eval/dr_bench_runner.py:91`):

```python
candidates = [
    os.path.join(workdir, 'final_report.md'),
    os.path.join(workdir, 'report.md'),
    # os.path.join(workdir, 'reports', 'report.md'),   # commented out
    # os.path.join(workdir, 'reports', 'draft.md'),    # commented out
]
```

So the judged artifact is the **top-level `final_report.md`**, and
`reports/report.md` is *not even a candidate*. `_is_direct_final_report_path()`
(`:110`) enforces the same top-level-only rule, and both the live path (`:533`) and
the backfill path (`:149`) pass through it.

`name_loss_trace.py` and `ungrounded_credit.py` used the opposite order
(`reports/report.md` first). Where the two files differ, every name-level number was
computed on text the judge never saw. Measured divergence:

| arm | task | `reports/report.md` | `final_report.md` |
| --- | --- | ---: | ---: |
| baseline | task1+ | 78,658 | 78,658 |
| r1pre | task1+ | 93,197 | 93,197 |
| r1b | task1+ | *(absent)* | 105,438 |
| r1b | task2+ | *(absent)* | 64,183 |
| r2b | task1+ | 64,943 | **107,718** |
| r2b | task7 | 64,003 | 63,765 |
| r2b | task3+ | 71,815 | 71,815 |

Both instruments now prefer `final_report.md`; re-run the 6-task matched subset:

| arm | report | notes_only | bodies_only | absent |
| --- | --- | --- | --- | --- |
| baseline | 83 (32.42%) | 9 (3.52%) | 36 (14.06%) | 128 (50.00%) |
| r1pre | 99 (38.67%) | 3 (1.17%) | 27 (10.55%) | 127 (49.61%) |
| r1b | 87 (33.98%) | 11 (4.30%) | 38 (14.84%) | 120 (46.88%) |
| r2b | **102 (39.84%)** | 7 (2.73%) | 30 (11.72%) | **117 (45.70%)** |

`spans_total = 256` per arm, fully paired; **1 span = 0.39 pp**. Deltas vs baseline:

* `r2b` report **+19 spans (+7.42 pp)**, absent **−11 (−4.30 pp)** — moves both sides.
* `r1pre` report **+16 (+6.25 pp)**, absent −1 (−0.39 pp) — moves the report side only.
* `r1b` report +4 (+1.56 pp), absent −8 (−3.12 pp) — moves the retrieval side only.

File: `_analysis/results/name_loss_m6b_<arm>.json` (the older `name_loss_m6_<arm>.json`
are the pre-fix numbers; do not mix them).

**Rule.** An offline instrument must resolve every path the way the *consumer* resolves
it. Read the consumer's own locator and copy its candidate list and its precedence — do
not re-derive it from what the directory tree looks like. This is the same failure family
as §13b (wrong truncation site), §13e (wrong uptake instrument) and §22 (wrong row
identity): the measurement was internally consistent and pointed at the wrong object.

#### 18b. The judge can wedge on a single long report — how it was resolved (2026-11-19 18:35)

`idx 2` (`task1+`, 93,197 B report, 109 criteria) returned
`{"error": "batch 8 failed after 10 retries"}` under `--chunk_size 8`, and again
`after 30 retries` on a standalone re-run. `--chunk_size 2 --max_workers 1` on a
one-file subset directory succeeded (55 batches). `_analysis/finish_idx2.sh` then
waited for the judge to exit, refused the merge while the recheck row was still an
error, merged with `--drop-errors`, and re-ran `pair_result.py` / `four_point.py` /
`dim_shift.py`. Full transcript: `_analysis/idx2_finish.log`.

**Rule.** A judge error row is not a zero: it carries no criteria at all, so leaving it in
makes an arm look like it lost a whole task. Count `{"error": ...}` rows before every
comparison (`merge_results.py` now counts them in both modes) and drop them explicitly.

#### 20b. Negative controls need the same setup on both sides (key-file rotation check, 19:05)

To confirm the `pf` and `bf` worktrees honour `<repo>/.tavily_key`, both were imported with
`TAVILY_API_KEY=WRONG-ENV-KEY` and `resolve_tavily_api_key()` was called. `pf` returned K2
(the file) — correct. `bf` returned `WRONG-ENV-KEY` — which looks like "bf does not support
rotation" but is **vacuous**: the key file had only been written into the `pf` tree, so `bf`
had nothing to find and falling back to the env var was the expected behaviour. After
`printf '%s\n' "$K2" > $B/ms-agent-bf/.tavily_key`, `bf` returns `thb-34vfn7sdx3ev…` (K2).

**Rule.** A negative control that gives only one side the input proves nothing about the
other side. When a check is "does X pick up Y", create Y for every arm you test, then
compare — do not read a fallback caused by your own missing setup as a capability gap.

## 25. The `absent` bucket is a query-stage gap, not an execution gap (2026-11-19 19:30)

**Instrument.** `_analysis/absent_by_plan.py --trace <name_loss_trace.json> --runs <root the
trace was built on> --label <arm> --source {search_plan,checklist,both} [--json out]`. It walks
the trace's `per_task[].missing`, keeps `layer == "absent"`, and asks which corpus the span
appears in. `search_plan` reads `<work>/search_plan_*.md` (the researcher's per-subtopic plan:
topic, prohibited sources, numbered sub-problems, acceptance criteria, broad→narrow rounds with
explicit query lists); `checklist` reads `<work>/checklist.yaml`; `both` unions them. Zero judge
credits and zero Tavily credits — it only reads files already on disk. It supersedes
`absent_split.py`, which could only test the checklist corpus.

**Result** (matched 6 tasks, `/tmp/nlt6/<arm>` symlink roots, `spans=256` per arm, so 1 span =
0.39 pp; plans always kept in `/tmp`, never under `/mnt/d`, see §10-family lesson):

| corpus | baseline | r1pre | r1b | r2b |
| --- | --- | --- | --- | --- |
| `absent` spans | 128 | 127 | 120 | 117 |
| own `search_plan_*.md` | 0.8 % | 0.0 % | 0.0 % | 0.0 % |
| own `checklist.yaml` | 0.0 % | 0.8 % | 0.8 % | 0.0 % |
| task question (`prompt` + `content`) | 11.7 % | 10.2 % | 10.0 % | 6.8 % |
| raw `search_result_*.json` | 0.8 % | 1.6 % | 0.0 % | 0.0 % |

**Count the corpus before believing the ratio.** `[ -f /tmp/nlt6/$arm/task1+ ]` reported all
four arms missing: the entries are symlinks to *directories*, and `-f` is false for a directory
— use `-e`/`-d`. Then verify the corpus is non-empty: `search_plan_*.md` per task is baseline
1–5, r1pre 2–5, r1b 0–4, r2b 0–5 (2 empty cells of 24), and every task has a `checklist.yaml`.
Only then does "≈100 % were never planned" mean something.

**Reading.** Missing rubric entities are ≈never in the agent's own plan, ≈never in its own
checklist, only ~10 % in the question, and ≈never in what the search API returned. The bucket
is therefore unreachable from the writing side and from any chase/verify loop — only from
*which queries get issued*. Effect of the R1/R2 interventions on it: 50.00 % → 45.70 % (r2b).

**Full-scale run (2026-11-19 19:52, 130 tasks).** `--source all` over
`_analysis/name_loss_trace.json` (`spans=3561`, `absent=1887`; log `_analysis/absent_full_all.log`,
json `_analysis/results/absent_by_plan_full_all.json`, wall time 5 m 28 s):

```
question     files=130     names_found=205  ( 10.9%)
search_plan  files=392     names_found=6    (  0.3%)
checklist    files=130     names_found=9    (  0.5%)
raw          files=28202   names_found=0    (  0.0%)
in at least one corpus: 206 (10.9%)   in no corpus: 1681 (89.1%)
```

⇒ 89 % of the missing names were never in the question, a plan, a checklist, or any fetched
page. **Corpus trap (cost a false negative):** `search_result_*.json` at the task root is a
~1 KB stub (198 files for 130 tasks); the real payload is
`<work>/.ms_agent/web_search/<stamp>/bodies/*.md` (28 551 files). `raw` must walk the bodies
tree (`fetched_paths()` in `absent_by_plan.py` does). A corpus that is wrong in *kind* reports
a share that looks like a finding — §13e/§23/§24 again.

**Rule (general).** Before building the fix, split the failure bucket by *which corpus it is
absent from* — plan, sources-returned, notes, report — and count each corpus first. A fix aimed
at the wrong stage costs a whole arm and looks like "the idea did not work".


## 26. The query-stage instrument: what did the agent actually ask? (`query_coverage.py`)

**Why.** §25 splits the `absent` bucket by *corpus* (plan / checklist / fetched bytes). It cannot
answer the next question a query-side intervention needs: was the name missing because too **few**
queries were issued, or because the queries aimed elsewhere? The verbatim record of what the arm
asked the search API is **not** in the log and **not** in `search_result_*.json`:

* `<work>/.ms_agent/web_search/<stamp>/manifest.json` — one file per search. Fields that matter:
  `query` (verbatim string), `engine`, `created_at_utc`, `inline_chars_before/after`,
  `spill_threshold_chars`, `rows[]` (each with `url`, `title`, `body_file`, `content_path`).
  The sibling `bodies/` directory holds the paginated text.
* `ms_agent.log` — 17 993 lines mention `search`, but they are truncated `[tool_calling]` JSON
  blocks; the query list cannot be replayed from them.
* `search_result_<slug>.json` (task root, ~1 KB) — **a stub of the task brief**
  (`task_id` / `research_objectives` / `questions_to_answer`), not a search result. Two instruments
  have already read a wrong number off it (§13e family).

**Usage.**
```bash
$PY _analysis/query_coverage.py --runs $RES/runs_baseline/ms_deepresearch_v2_baseline \
    --trace _analysis/name_loss_trace.json --label "baseline-full(130)" \
    --json _analysis/results/query_coverage_baseline.json
```
Zero judge credits, zero Tavily credits (disk only). Emits per task
`{queries, unique_queries, rows, spans, absent, absent_in_query}` plus Pearson/Spearman
correlations between query count and missingness.

**Baseline result (130 tasks, 2026-11-19 19:35).**
```
queries=5094 (unique 5092, 39.2/task)   fetched_rows=28160
absent spans=1887   of which appear verbatim in some issued query = 0 (0.0%)
queries/task: min=11  median=38.0  max=94
r(queries, absent) = -0.0521   spearman = -0.0618
r(queries, spans)  = +0.0527
r(queries, absent_share) = -0.0671   spearman = -0.1047
```
**Reading.** (a) Not one missing name was ever typed into a query — this bucket is not "searched and
not found", it is "never asked for". (b) Query count does not predict missingness, and the arm
already asks ~38 questions per task (max 94) ⇒ **volume, fan-out and extra rounds are not levers**;
the query-side arm has to change *targeting* (entities/categories/synonyms/language variants), and
the natural hooks are the `search_plan_*.md` `Round N:` mechanism and a searcher-side rule that
sweeps each named programme/agency/instrument in the task statement by name.

**General rule (same family as §13e/§23/§24/§25).** Before designing an intervention for a coverage
gap, measure the gap against *the artifact the stage actually produced* — here, the issued query
strings — not against a proxy (the log) and not against a look-alike (the brief stub).

## 27. A directory listing is not a list of results (2026-11-19 19:55)

**Symptom.** `name_loss_trace.py` run over the `r1b`/`r2b` run trees reported `report` = 28.1 % / 30.5 %
against a 36.7 % baseline — i.e. *the interventions looked worse than doing nothing*. The per-task
table showed the reason instantly: idx 10, 11 and 12 had `report` = 0.0 % and `absent` = 100 % in both
arms. Those tasks were still running; their directories existed with `evidence/`, `reports/` and no
report file.

**Cause.** The trace walks `os.listdir(runs_dir)`, and the runner creates the task directory at task
start. A task with no report contributes zero `report` spans and all of its rubric spans to `absent`.
An in-flight arm therefore looks catastrophically worse in proportion to how many tasks it has left.

**Fix.** `name_loss_trace.py` now requires a non-empty `final_report.md` (or `reports/report.md`) and
skips the task otherwise, printing `skipped N task(s) with no report yet (unfinished round)`, listing
up to 12 of them. `--keep-incomplete` restores the previous behaviour when that is genuinely wanted
(e.g. to see how much of an arm is still outstanding).

**Rule.** Any instrument that enumerates a shared run tree must verify per task that the artifact
stage it measures actually exists, and must say how many tasks it skipped. Do not infer progress from
`raw_data/<model>.jsonl` either — its row count lags disk (the runner writes the row at task end) and
its `task_id` field is `None`. The honest progress check is
`ls -d $RES/runs_<arm>/<model>/*/ | wc -l` versus `ls $RES/runs_<arm>/<model>/*/final_report.md | wc -l`.

**Corrected result** (idx 1–9, 277 spans in every arm): baseline 31.77 % / r1b 33.94 % / r2b 38.99 %
report share; absent 51.62 % / 47.65 % / 46.57 %. See PLAYBOOK §7f for the paired deltas.

## 28. `criterion_layer_score.py`: joining delivery to the judge (2026-11-19 20:10)

**What it is for.** `name_loss_trace.py` says where a rubric name was lost; the judge says whether the
criterion passed. Neither alone says whether *delivering* evidence is what makes criteria pass. This
instrument pairs them per criterion: extract the criterion's quoted spans, classify the criterion by
the outermost layer any span reaches, and cross-tabulate against that criterion's score.

**Shape of the judge file (the trap that cost a run).** Rows are
`{'model', 'idx', 'result': {'task', 'scores': {dim: {criterion: {'score', 'reason', 'evidence'}}}, ...}}`.
The scores live one level down inside `result`, and a failed batch carries its error inside `result`
too. Reading `obj['scores']` does not raise — it yields `{}` and the whole run prints "0 tasks,
0 criteria". First run did exactly that; always assert a non-zero denominator before believing an
instrument.

**Usage.**
```
python _analysis/criterion_layer_score.py --runs $RES/runs_<arm>/ms_deepresearch_v2_<arm> \
    --result "$BENCH/result_ms_deepresearch_v2_<arm>.jsonl" --label <arm> --workers 5 \
    --json _analysis/results/criterion_layer_<arm>.json
```
Output per arm: mean score and 1/0/-1 split per layer, `delivered-but-zero`, `earned-but-never-retrieved`,
plus the strict variants (`all spans in report`, and longest-span >=8/12/16 to defeat short-string
matches). Rows carry `criterion`, `spans`, `min_span_len` and the judge's `reason`, so reason buckets
can be computed without re-walking the run trees.

**Whole-arm reference values (baseline, 130 tasks / 3880 criteria).** report 1687 / +0.5033 / 48.8 %
zero; notes_only 156 / +0.2885; bodies_only 496 / +0.1512 / 84.1 % zero; absent 1541 / +0.3076 with
479 scored 1. all-spans-delivered 1144 / +0.5699 / 42.1 % zero; longest-span >=16: 377 / +0.5252 /
46.9 % zero. Matched-15 baseline vs r1pre table and its reading are in PLAYBOOK 7g.

**Rules.**
1. Delivery metrics (this file, `name_loss_trace.py`, `ungrounded_credit.py`) measure whether an
   *entity* arrived. Rubric criteria ask for *propositions*. Never present a delivery number as if it
   were a score prediction; the gap between them is the subject here, not noise.
2. `earned while never retrieved` is an upper bound — some quoted spans are fragments of longer
   phrases, so an exact-substring miss does not prove the report was silent.
3. When an instrument's denominator is a set intersection (judged idx x tasks), print it and check it
   is non-zero before reading any rate.

## 29. Third null on the truncation bug: it does not explain the `bodies_only` bucket (2026-11-19 20:12)

The new criterion instrument made a tempting hypothesis testable: the section-2 truncation bug cut
chapter bundles to 20 091 chars, so "fetched into a body and then lost" (`bodies_only`) should cluster
in tasks whose bundles were truncated, which would give the already-patched bug a target and a size.

Join `results/bundle_delivery_baseline.csv` (142 payloads over 56 tasks; 118 payloads truncated, on 51
of those 56 tasks) with `results/criterion_layer_baseline.json` per task:

```
r(truncated payloads, bodies_only criteria) = -0.1062
r(truncated payloads, absent criteria)      = +0.1057
r(truncated payloads, report criteria)      = +0.2310
any truncation : 51 tasks, 1561 criteria, bodies_only 9.3 %, absent 34.9 %, report 50.5 %
no truncation  :  5 tasks,   83 criteria, bodies_only 7.2 %, absent 30.1 %, report 62.7 %
```

No relation, and the split has almost no control group (truncation is near-universal, 51/56 tasks), so
it could not have shown one anyway. This is the third independent null on the truncation fix (after the
dose-response r = +0.0553 and the design argument that the delivery path is not the binding stage).
`bf` stays a diagnostic arm; nothing should be planned on top of it.

## 30. ceiling_baseline.json: the mass map, and the 42% denominator

`_analysis/results/ceiling_baseline.json` holds, for baseline and per dimension: `n`, `mean`, the
`share`/`own_mean`/contribution of each of the four layers, and `cf_deliver` / `cf_assert` /
`cf_retrieval` (the three arithmetic ceilings of PLAYBOOK §7h).

Rules learned producing it:

1. **The layering is exact, not an approximation.** `criterion_layer_score.py` assigns every criterion
   to exactly one layer (the outermost its spans reach), so mean = Σ share × own_mean holds to the
   digit. Recompute that identity as a self-check whenever you edit either script; a mismatch means an
   assignment bug, not rounding.
2. **State the denominator every time.** The instrument only sees criteria with ≥1 quoted span: 3880 of
   9249 over the 130 judged tasks (42.0%). Anything computed from it is a statement about that 42%.
   `+0.3719` is not the official `total` (0.4223 baseline) and the two must never be swapped in text.
3. **Counterfactual ceilings are bounds, not forecasts.** `cf_assert` assumes every delivered criterion
   reaches 1.0, which no prompt will ever achieve. Their use is to rank *where* to spend effort, and the
   ranking they give (assertion 0.216 > retrieval 0.189 > delivery 0.054) is the justification for
   moving off delivery-side work after §29.

## 31. `setsid nohup ... &` records the wrong pid — locate long-lived jobs by name

**Symptom.** Three unattended watchers started with `setsid nohup bash $B/_analysis/<x>.sh &` printed a
pid, and 10–20 minutes later that pid was gone from `/proc` while the logs showed the script had done
nothing after its first line. It looked like all three had died on startup.

**Cause.** When the background job is already a process-group leader (the usual case for `cmd &` with
job control), `setsid(1)` must fork to create the new session, so `$!` is the pid of an intermediate
that exits immediately. The real script lives on under a different pid, still in the same process
group id as the intermediate (`ps -eo pid,ppid,pgid` shows `pgid == the pid you recorded`).

**Check it properly.** Match the script name, never the recorded pid:

```bash
pgrep -af 'score_when_done|score_after_chain|criterion_after_judge|chain_pf|launch_round'
ps -eo pid,ppid,pgid,sess,etime,cmd | grep -E 'score_|criterion_|chain_pf' | grep -v grep
```

**Live set at 2026-11-19 20:11** (recorded pids are the stale intermediates):

| job | recorded `$!` | real pid |
|---|---|---|
| `chain_pf_r3_bf.sh` | 885724 | 885724 (matched by luck) |
| `score_when_done.sh` | 930842 | **930857** |
| `score_after_chain.sh` | 931879 | **931890** |
| `criterion_after_judge.sh` | 945645 | **945655** |

**Rule.** For unattended jobs, `$!` proves you launched *something*; it does not identify it. Confirm
liveness by name, and prefer writing the real pid (`echo $$` inside the script, or `pgrep -f <name>`
right after launch) into the log if a later step must address it.

## 32. Two instruments run to decide "whose fault is the assertion gap"

Companion to §28/§30. Both are zero-credit, local, and read `criterion_layer_baseline.json`.

1. **Prompt-naming join** (inline, reproducible in ~5 s): normalise (`re.sub(r"\s+","",s).lower()`) every
   criterion span and the task text from `tasks_and_rubrics.jsonl` (`content.task`), then test substring
   membership. Result: 77.7% of report-layer criteria are named in the task prompt (zeros 80.3%, ones
   75.0%), versus 9.2% of `absent`. **Rule:** before proposing a coverage intervention, check whether the
   benchmark already names the target in the task text. Here it does, for four out of five criteria.
2. **Reason-cue taxonomy** (inline): bucket judge reasons by a bilingual "not stated" negation regex
   (`但未|但没有|并未|未明确|没有明确|未指出|未提供|does not|not explicitly|fails to`) and a "mentioned"
   verb regex (`提到|提及|提出|说明|讨论|mentions|discusses|notes|describes`). Zeros: 45.1%
   mentioned-not-asserted + 36.4% negation-only; ones: 2.5% negation-only. **Rule:** if a scoring
   population is separated from its complement by a lexical cue this sharply, that cue is usable as a
   judge-free proxy — and the *reason text itself* is a dataset worth mining before building predictors.

`_analysis/assertion_gap_source.py` was written to attribute the gap between "writer dropped it" and
"notes never had it", by comparing content-vocabulary containment (ASCII words ≥3 chars + CJK bigrams,
quoted spans removed) in the report against the notes. **It is a null**: containment is the same for
zeros and ones (report 0.652 vs 0.641, notes 0.636 vs 0.579). A proxy that does not separate a population
from its own control cannot attribute anything within it — do not quote its writer-side/evidence-side
split. What survives: the missing propositions' vocabulary is present in the notes at least as often for
zeros as for ones, so "the notes were too thin" is unsupported.

## 33. The assertiveness guard does not survive contact with the positive control

`_analysis/assertion_guard_probe.py` was written to turn round 11's finding ("the report mentions the
subject and does not assert the proposition") into a deterministic guard R4 could ship: for each
report-layer criterion, find the report sentences containing its quoted span, keep those sharing
vocabulary with the rest of the criterion, and call it *asserted* if one of them is declarative
(copula / quantity / causal marker) and unhedged (no `可能|或许|尚不清楚|may|might|unclear|...`).

Result on the baseline's 1687 report-layer criteria — the ones are the positive control:

| | n | guard says asserted | no span-bearing sentence | mean candidate sentences |
|---|---|---|---|---|
| score = 1 (control) | 856 | 281 (32.8%) | 419 | 1.17 |
| score = 0 (target) | 824 | 192 (23.3%) | 524 | 0.93 |

A 9.5 pp separation with **49% of the positive control having no span-bearing sentence at all**.

**Why the control fails, and this is the transferable part.** The delivery instrument
(`name_loss_trace.span_key`) normalises a span and greps it in the *whole* concatenated report, where a
span may straddle a line break, a markdown table cell, or emphasis markers (`**土地财政**`). A sentence-
level matcher cannot see those. So "present" is a **formatting-level** property while "asserted" is a
**proposition-level** property, and there is no lexical bridge between them at the granularity a guard
needs. First fix attempt (reusing `span_key` instead of raw substring matching) moved the numbers from
25.4/16.6 to 32.8/23.3 — a real improvement, still far from usable.

**Rule:** when a scoring population has the target *entity* present and the *proposition* missing, do
not expect string matching to find the gap — an entity-level metric can locate the mass (§7h) but cannot
target the fix. Either instrument proposition-level entailment, or move the fix to generation time.
R4 is therefore specified as generation-time (task-statement requirement ledger, §6e), not as a checker.

## 34. The r4 arm: task-statement requirement ledger (built, queued, not yet run)

Built from `ms-agent-r2` by `_analysis/apply_r4.py`; one file differs
(`projects/deep_research/v2/prompts/reporter/en/gpt5.txt`, +3683 chars, `# Requirement Ledger Protocol
(Mandatory)` inserted before `# Evidence Usage and Re-ranking Rules`). Frozen in `_analysis/_freeze/r4_*`
with `r4.sha256 = 1c3d7af9...`. `launch_round.sh` now has an `r4)` case; `_analysis/chain_r4.sh` waits
for `chain_pf_r3_bf.sh` and any `dr_bench_runner.py` to exit, then requires >= 1500 credits on the K2 key
file (`$B/ms-agent-r2/.tavily_key`) before launching `r4 12 3`, logging to `_analysis/chain_r4.log`.

Ordering note: the assertion block is the largest in the map (+0.216 of +0.348, §7h) and r4 targets it,
but it was queued *after* r3 because the running chain cannot be edited safely -- bash reads a script by
byte offset, so inserting lines into a chain that is still blocked in an earlier loop would corrupt it.
The safe pattern is a second watcher (this one), not an edit to the running one. Expect an ABORT line
rather than a run: pf(12) + r3(12) already claim the ~3800 credits on that key.

**Rule:** when a long-running orchestrator must gain a step, never edit its file; add a watcher that
waits for it and runs the new step. Verify a watcher by name (`pgrep -af`), never by the `$!` you
recorded -- see §31.

## 35. r4_target_size.py: sizing an arm before paying for it (and the fourth null)

- **Why**: before spending ~1,700 credits on arm `r4` (task-statement requirement ledger), ask
  whether its mechanism has a target at all. `_analysis/r4_target_size.py` (read-only) strips
  the quoted spans from each report-layer criterion, tokenises the rest (ASCII words >=3 chars
  minus stopwords, plus CJK bigrams) and takes the best containment against the numbered
  requirement sentences of `content.task` (split on `1.` / `1)` / `（1）` / `一、`; falls back to
  plain sentences; keeps parts with >=4 tokens).
- **Usage**: `python _analysis/r4_target_size.py --tasks tasks_and_rubrics.jsonl --rows
  _analysis/results/criterion_layer_baseline.json [--layer report] [--min-share 0.6] [--json OUT]`.
  Reuses `criterion_layer_baseline.json` (3880 rows) so no judge run is needed.
- **Reference values** (report layer, 123 tasks, median 4 requirement sentences/task):
  score 0 n=824 mean 0.306 / >=0.60 104 (12.6%); score 1 n=856 mean 0.338 / >=0.60 122 (14.3%).
- **Rules**: (1) a sizing instrument whose *control scores higher than the gap* has failed as a
  instrument — say so instead of quoting the flattering number (the literal reading would cap
  `r4` at +0.0616 against the +0.216 map, which the paraphrase argument does not license);
  (2) never forecast a score effect for a mechanism whose reach cannot be established ex ante —
  pre-register the mechanism and measure the score (this is the fourth lexical instrument to
  return null on the assertion gap, after §32's two and §33's one);
  (3) the general form: **a benchmark's rubric enumerates facts implied by the request, not the
  request restated**, so no prompt-derived checklist can be shown in advance to cover it.

## 36. arm_task_selection.py: buying power by choosing tasks (the --limit window is arbitrary)

- **Why**: arms were launched on `--limit 12` = the first 12 rows of `tasks_and_rubrics.jsonl`.
  Nothing about that window relates to the mechanism being tested. Generation costs ~142
  credits/task and the judge is free, so *which* tasks is the real power lever.
- **Instrument**: `python _analysis/arm_task_selection.py [--mechanism assert|retrieval|deliver]
  [--window 12] [--top 12] [--rows …/criterion_layer_baseline.json] [--json OUT]`. Reads the
  3880 criterion-level baseline rows (free) and counts, per task, the criteria a mechanism can
  move: `assert` = layer `report` with score 0 (delivered-but-zero); `retrieval` = layer `absent`;
  `deliver` = `notes_only` + `bodies_only`.
- **Reference values** (see PLAYBOOK §6f for the table): assert 824 total / window 108 / top-12
  408 (3.78x); retrieval 1541 / 97 / 604 (6.23x); deliver 652 / 82 / 345 (4.21x). Per-mechanism
  JSON in `_analysis/results/arm_task_selection_<mechanism>.json`.
- **Rules**: (1) select a *mechanism* arm's tasks by mass and record the idx list in the
  pre-registration; (2) for a score claim, declare both that the estimate is subpopulation-local
  and that selecting on baseline zeros imports judge noise (regression to the mean inflates the
  apparent gain) — the clean control is a fresh run of the unmodified agent on the same tasks,
  because the frozen baseline is one draw; (3) never report a `--limit N` arm as if the window
  were representative: `idx 1..12` carries 9.0 of 34.0 assert-criteria per task.

## 37. mention_context.py: containers as a marker of the assertion gap

- **Why**: after four lexical nulls (§32, §33, §35) on the delivered-but-zero mass, ask a purely
  structural question instead of a semantic one: when the span occurs, does it occur in prose,
  a bullet, a table cell, or only a heading?
- **Instrument**: `python _analysis/mention_context.py --runs …/runs_baseline/ms_deepresearch_v2_baseline
  --tasks tasks_and_rubrics.jsonl [--rows …/criterion_layer_baseline.json] [--layer report]
  [--json OUT]`. `classify_line()`: `#` -> heading; `>=2` pipes -> table; `^\s*([-*+>]|\d{1,2}[.)])\s`
  -> bullet; else prose. `contexts()` counts every line containing the span; `strongest()` picks
  the best-ranked context. Buckets keep score -1 as well as 0/1.
- **Reference values** (baseline, 130 tasks): gap n=732 prose 61.2% / bullet 10.2% / table 18.4%
  / heading 10.1%; control n=808 prose 69.4% / 4.8% / 12.1% / 13.6%; z = 3.4 (p ~ 0.0007).
  JSON `_analysis/results/mention_context_baseline.json`.
- **Rules**: (1) this is the first locating instrument that *discriminates* — a locating
  instrument is allowed to be reported when control and gap separate, and that separation is the
  number to quote, not the count; (2) read the container as a symptom (thin evidence pushed the
  entity into structure) not as the cause, so pair it with the conditional rule "supported
  table/heading entities must also be asserted in prose"; (3) exclude `presentation` from the
  aggregate claim: its control is *more* container-heavy than its gap.

### 37b. mention_context.py --idx: the assertion protocol moved carriage, not knowledge

- Added `--idx` (comma list) to `_analysis/mention_context.py` so two arms can be compared on the
  same tasks; used with `criterion_layer_score.py --label r1pre --json
  _analysis/results/criterion_layer_r1pre.json --runs …/runs_r1/ms_deepresearch_v2_r1`.
- Matched 15 idx (1,2,3,4,5,6,7,8,9,10,11,12,14,15,16): baseline gap n=102 prose 65.7% / bullet
  18.6% / table 12.7% / heading 2.9%; r1pre gap n=107 prose 79.4% / 7.5% / 13.1% / 0.0%.
  Non-prose carriage of the gap: 34.3% -> 20.6%; gap size unchanged.
- **Rules**: (1) the full-set contrast (61.2% vs 69.4%, z=3.4) is the discriminating statistic —
  the 15-task subset does not reproduce it (65.7% vs 67.0%), so matched subsets get within-gap
  claims only; (2) "the protocol moved carriage" is the correct description when the gap count is
  flat and only its container mix changes; (3) carriage metrics are the right leading indicator for
  assertion-protocol arms, since they move before (and more than) the score.

## 38. container_support.py: the assertion gap splits into compliance, layout and retrieval

- **Why**: §7l found container-carried mentions enriched in the delivered-but-zero population and
  suggested a layout-plus-assertion rule. Before treating that as a lever, size it: is the span
  also in the arm's own notes (safe to demand), only in fetched bodies, or nowhere (demanding an
  assertion there is a hallucination risk)?
- **Instrument**: `python _analysis/container_support.py --runs …/runs_baseline/ms_deepresearch_v2_baseline
  --tasks tasks_and_rubrics.jsonl [--rows …/criterion_layer_baseline.json] [--layer report]
  [--json OUT]`. Imports the carriage classifier from `mention_context`; notes =
  `<work>/evidence/notes/*.md`; bodies = the `name_loss_trace.workdir_bodies` rule
  (`<work>/.ms_agent/web_search/**/bodies/*.md` or `search_result_*.md`, falling back to `<work>`);
  support = first of notes / bodies / nowhere that contains the span.
- **Reference values** (baseline): prose zeros 448 with 346 (77.2%) in notes; container zeros 284
  with 53 (18.7%) in notes; heading zeros 74 with 3 (4.1%) in notes and 37 (50.0%) nowhere.
  JSON `_analysis/results/container_support_baseline.json`.
- **Rules**: (1) a writer-side rule is sized by the **join** of carriage and evidence support —
  the prose x notes cell is +0.0892 (42% of the assertion block) while the container x notes cell
  is +0.0137, so §7l's layout rule is correct but small and its unconditional form is unsafe;
  (2) "in the report" != "had the evidence": prose zeros are 77.2% note-supported while the
  *control* is only 64.2%, so note support alone never predicts the score — only the join
  separates the populations; (3) the third cell (prose x bodies/nowhere, 102 criteria) is the
  only part of the gap that needs the evidence->notes step fixed instead of the writer.

### 38b. The compliance cell under R1, and the worklist asymmetry

- Added `--idx` to `_analysis/container_support.py`. Matched 15 idx (1,2,3,4,5,6,7,8,9,10,11,12,
  14,15,16): baseline gap prose 67 (53 in notes, 79.1%) / containers 35 (9 in notes) / total 102;
  r1pre gap prose 85 (58, 68.2%) / containers 22 (13) / total 107.
- **Reading**: the prose x notes cell (53 -> 58) did not shrink under the Exhaustive Assertion
  Protocol, while carriage moved (containers 35 -> 22). Two independent explanations now exist for
  R1's small score effect: the gap is mostly retrieval-limited, and the compliance sub-cell is
  untouched by an exhaustiveness instruction.
- **Rules**: (1) measure an assertion-protocol arm by the join cell, not by delivered-but-zero
  totals (the total is dominated by carriage moves); (2) **worklist asymmetry** — retrieval
  checklists are seeded from the task statement (task -> queries), assertion checklists are seeded
  from the notes (notes -> assertions), because notes are downstream of retrieval and upstream of
  the report; (3) the next arm's target is sized at +0.0892 (346/3880) and its mechanism metric is
  the prose x notes cell, both of which this instrument already computes for free.

## 39. Mass-selected arm construction (r5) and the budget-reallocation detour

**Why.** Sunk-cost reasoning is a real failure mode in an unattended experiment: the
original chain (`chain_pf_r3_bf.sh`, pid 885724) was launched before §7m existed and
would have spent ~3400 of 3853 remaining credits on a fixed 12+12 task plan, leaving
nothing for the mechanism that §7m had just identified. It was killed, along with
`chain_r4.sh` (pid 956361, which would have auto-started a 12-task r4 as soon as the
chain exited).

**Rule.** A queued chain encodes yesterday's hypothesis. When a new measurement changes
which mechanism matters, kill the queue and re-plan; do not let it spend the budget
first. Also kill *watchers*: a waiter script that reacts to another script's exit can
launch a paid round on its own.

**Mass selection.** `_analysis/select_tasks.py --mech {compliance|retrieval|analysis}
--n 6 --out <query.jsonl>` ranks tasks by the mass that mechanism can act on, taken from
zero-credit instruments, and writes a query file. This works because
`convert_dr_output.py` maps task ids back to canonical idx, so judged output stays
comparable with every idx-keyed instrument. Measured masses and the resulting subsets:

| mechanism | mass basis | total | top-6 idx (mass) | top-6 share | amplification |
|---|---|---|---|---|---|
| compliance | `container_support` prose x notes, score 0 | 346 | 47(45) 22(30) 43(24) 78(21) 68(18) 2(17) | 44.8% | 9.7x |
| retrieval | `criterion_layer` layer=absent | 1541 | 13(105) 126(61) 40(56) 53(56) 95(46) 131(46) | 24.0% | 5.2x |
| analysis | criteria in the analysis dim | 627 | 94(60) 1(22) 34(21) 2(17) 116(15) 42(14) | 23.8% | 5.2x |

Amplification is against a uniform 6-of-130 draw (4.6%). Files:
`_pilot/query_{compliance,retrieval,analysis}6.jsonl`.

**Bug found while doing this.** `container_support.py` aggregated `per_task` by carriage
and support *without* splitting on score, so score-1 criteria were counted inside the
gap; the compliance mass was reported as 708 instead of 346. Any "gap" statistic must be
bucketed by score before aggregation, or the control is counted as the gap. The key was
re-keyed to `per_task[score][idx][carriage][support]` and the earlier top-6 ranking
(82.7%) is retracted.

**r5 arm.** `_analysis/apply_r5.py` adds three things to the r2 tree, with
anchor-match-exactly-once checks: `ReportTool.get_assertion_worklist` (deterministic
note walk -> numbered key facts), its tool schema entry, and `# Assertion Ledger
Protocol (Mandatory)` in the reporter prompt. `diff -rq` against the r2 tree lists
exactly the two intended files; `ast.parse` passes; a smoke test against a real
completed workdir returns a 2.8 KB worklist. Frozen as `_freeze/r5_*`
(`r5_report_tool.py` sha 10a30e2fe8c3eab9, `r5_reporter_en_gpt5.txt` sha
8a09d416411afa4e, `r5.diff` 113 lines).

## 40. chain_r5.sh and score_watch_v2.sh: what is queued, and when it counts as finished

**Queued (unattended).** `_analysis/chain_r5.sh` (pid 975712, log `_pilot/chain_r5.log`)
waits for the rounds already in flight, then runs one stage per mechanism, each on the
six tasks where that mechanism is densest: `r5` 6 tasks (compliance mass) -> `r3` 6
(retrieval mass) -> `pf` 6 (analysis mass).  Each stage is guarded by a budget check
(>=950 credits on the shared K2 key) and a stage that cannot be paid for is skipped, not
fatal.  The query file is passed per stage via the new `QUERY_FILE` environment variable
of `launch_round.sh`.

**Judging (`_analysis/score_watch_v2.sh`, pid 976047).** Replaces the stale
`score_after_chain.sh`, which waited on a now-dead chain, had no r5 arm, and judged as
soon as *any* raw row existed.  A round counts as finished only when its raw jsonl holds
at least the expected number of rows **and** no runner for that model is alive; expected
rows are `r1b:12 r2b:12 r5:6 r3:6 pf:6`.  Judging a half-written round would force a
delete-and-rejudge later, because `run_evaluation.py --out_jsonl` appends without
de-duplicating - and a duplicated line silently double-counts one task in every
idx-keyed instrument.

**One judge at a time.** Two competing judge processes would contend for the same
result files; the watcher skips a tick whenever `run_evaluation.py` is alive, and
`score_postfix.sh` itself aborts in that case.

**Watch out for watchers.** `chain_r4.sh` was killed precisely because it was a waiter
that would have launched a paid 12-task round on its own the moment another script
exited.  Every unattended helper that can spend credits needs to be listed, and killed,
when the plan changes.


## 41. worklist_reach.py: pricing an arm's precondition before paying for it

*Why.* The r5 arm spends ~850 credits on the hypothesis that handing the reporter a
note-seeded fact list closes the compliance cell (7m, +0.0892). That hypothesis has a
precondition that costs nothing to test: the list must actually contain the facts. A
mechanism whose precondition fails cannot be rescued by the arm's other parts.

*How.* `_analysis/worklist_reach.py --runs <runs_dir> [--rows …] [--tasks …] [--idx …]
[--limit N] [--json OUT]`. It re-derives the compliance cell (score 0, `layer=report`,
carriage prose under `mention_context`'s own rule -- sum the per-span counters, then
`strongest`, which returns prose if *any* occurrence line is prose -- and span present
in `<work>/evidence/notes/*.md`), imports the r5 `ReportTool` cold via
`importlib` + `object.__new__` + manual `output_dir/_reports_dir/_evidence_dir/
_lock_subdir`, and asks the real `get_assertion_worklist` twice per task, uncapped and
at the shipped default.

*Reference values (baseline arm, 130 tasks).* cell 364; uncapped reach 330 (90.7%);
120-fact reach 308 (84.6%). On the six mass-selected r5 tasks: cell 155, 143 (92.3%),
134 (86.5%). Worklist size: min 6,596, median 29,030, max 37,857 chars; 114/130
(87.7%) exceed the frame's 20,000-char default.

*Rules.*
1. A deterministic tool an agent will call must be checked on the extraction path
   *and* the frame's post-processing path (`tool_manager._truncate_tool_output`).
   Verify an inherited exemption by reading the call site -- the budget is fetched with
   `getattr(tool_ins, 'max_output_chars', None)` off the *instance*, which is why
   `report_tool.py:505`'s `SELF_MANAGED_OUTPUT` covers the new tool too.
2. A smoke test that calls the method directly has not tested what the model sees.
3. When a denominator is re-derived by a second instrument, reconcile it against the
   first and state the matching discipline; 364 vs 346 here is normalisation, not a
   disagreement about the data, but an unreconciled pair would be.

## 42. ceiling_ci.py: intervals for the quality map, and the dimension-specific retrieval step

`_analysis/ceiling_ci.py` — why: the deliverable's headline claim (the assertion block is worth
~+0.216 of criterion mean, delivery ~+0.054) came from a heredoc that was never saved, so it
could not be re-derived or given an interval.

Usage: `ceiling_ci.py [--rows results/criterion_layer_baseline.json] [--support
results/container_support_baseline.json] [--dim all|info_recall|analysis|presentation]
[--boot 2000] [--seed 20261119] [--json results/ceiling_ci_baseline.json]`

Reference values (baseline, 3880 criteria): mean +0.3719 [+0.3258, +0.4184]; ceilings
+0.4255 / +0.6415 / +0.7192; paired steps +0.2160 [+0.1709, +0.2641] and +0.0777
[+0.0434, +0.1161]; compliance cell 346/3880 = 8.92% [6.05%, 12.06%]. Per dimension the
retrieval step is +0.0884 (info_recall, excludes 0) but +0.0093 (analysis) and +0.0217
(presentation), both containing 0.

Rules:
1. **Cluster by task.** Criteria within a task share a report, a retrieval pass and a judge;
   resampling criteria produces intervals that are too narrow. Resample tasks, keep all their
   criteria.
2. **Steps are paired differences, not overlapping marginals.** Compute the nested ceilings in
   the same resample and difference them.
3. **Check the dimension before buying retrieval.** The retrieval step's value is a property of
   the rubric: it pays only where the `absent` own mean is well below the report own mean
   (`info_recall`), and is indistinguishable from zero where `absent` already scores near the
   top (`analysis`, `presentation`).
4. **A headline number needs a saved script.** If the number ends up in §-1 of the playbook, the
   code that produced it must exist in the repo and reproduce it.


## 44. cross_family_spans.py: scoring other agent families on the shipped dataset

**Why.** The layer map is only as transferable as its evidence base, and that
base was one family. `$BT/DRB2-dataset/<framework>/` ships the report sets of
seven third-party systems for the same 132 tasks. Their evidence stores are not
shipped, so layers collapse to `report`/`absent`, but span presence is fully
computable.

**Instrument.** `_analysis/cross_family_spans.py --dataset "$BT/DRB2-dataset"
--tasks "$BT/tasks_and_rubrics.jsonl" [--add-arm label="$BT/report_<arm>/<model>"]
[--only-idx 1,2,3] [--json OUT]`. Format-aware loaders (stdlib only): `.md` read,
`.html` tag-strip, `.docx` via `zipfile` on `word/document.xml`, `.pdf` via
`pdftotext` when present. It reports span presence, criterion any-span and
criterion all-span, overall and per dimension. Zero model calls, zero credits.

**Results (130-task scale, 2026-11-19 21:20).** Span presence 33.6%–42.8% across
the seven; criterion any-span 37.1%–47.7%; ms-agent baseline 43.5% (6th of 9).
Per-task span presence vs per-task official total: GPT-o3 `+0.2151` (n=130),
p0_v2_20 `+0.2572`, baseline `+0.2993`.

**Traps hit while building it.**
1. **The rubric is not at the top level.** `tasks_and_rubrics.jsonl` keeps it in
   `content.rubric` (occasionally a JSON *string*), not `task['rub']`. Reading
   the wrong key produced a clean, plausible `0/0 = 0.0%` for *every* arm
   including our own — the tell was that the denominator was zero. Zero the
   denominator is a bug report, never a finding.
2. **Use one span extractor and one normaliser.** This script imports
   `norm()` from `enum_probe.py` and `spans_of()` from `name_loss_trace.py`
   precisely so ms-agent's row is comparable to the third parties'; a private
   regex would have made the table meaningless.
3. **Do not compare shipped scores across frameworks.** `agg_scores_*.csv`
   carries a single GPT-o3 column produced under an earlier judge; the
   instruments here read `{score}` only, and the *rates* (not totals) are what
   the table is for.
4. **Non-markdown formats are not a blocker but must be checked.** Three of the
   seven ship `.docx`/`.html`/`.pdf`; the any-span/all-span pair was verified to
   be stable under the converters used, and `pdftotext` absence is recorded
   rather than silently scored as zero.

**General rule.** A benchmark that publishes its dataset usually also publishes
the reports it scored. Those are a free second family: run your instrument on
them before you call your diagnosis general.

## 45. The watcher judged nothing for 25 minutes and reported success (naming drift between sibling scripts)

**Symptom.** `score_watch_v2.sh` (pid 976049) sat in its 5-minute loop printing
`r5/r3/pf: raw=0/6 rows, runner gone - not judging yet` forever while r1b was
already finished (raw = 12/12 rows, its runner gone). When the tick finally
fired it logged:

```
[score_watch 21:12:39] judging: r1b
[skip] r1b: no raw jsonl at .../raw_data/r1b.jsonl
[score_watch 21:12:40] score_postfix rc=0 for r1b
```

**Root cause.** `score_watch_v2.sh` builds specs as bare arm names (`ARMS="r1b:12 …"`)
and passes `r1b` straight to `score_postfix.sh`, whose `ARMS=("$@")` and
`RAW="$RES/raw_data/${arm}.jsonl"` expect **full model names**
(`ms_deepresearch_v2_r1b`). The raw file therefore "did not exist", the postfix
script took its `[skip]` branch, and — the damaging part — **exited 0**, so the
watcher logged a successful scoring run. It would have repeated that every five
minutes until `MAX_TICKS`.

**Fix.** Killed 976049 (never edit a running bash script — byte-offset reads) and
generated `_analysis/score_watch_v3.sh` from it with the specs switched to full
model names (`ms_deepresearch_v2_<arm>:<want>`) plus a comment at the loop head.
Launched with `setsid nohup`, real pid confirmed by `pgrep -af score_watch_v3`
(**988654** — the `$!` from a `setsid` job is the short-lived middle process).
First tick immediately started the r1b judge (pid 988682).

**Rules.**
1. Two scripts that share a naming convention must **assert** it, not assume it.
   The cheap version: have the consumer `echo`/log the path it resolved, and have
   the caller pass the same identifier it used to derive its own paths — or
   better, pass the *resolved path*, not the arm name.
2. **A `[skip]` branch that exits 0 is indistinguishable from success to its
   caller.** Skips caused by missing inputs must be distinguished from skips
   caused by "already done" (exit 2/3 for the former), or the caller will report
   progress that never happened.
3. Never edit a script that is currently executing; regenerate it under a new
   name (`_v3`) and kill the old one.

**§44 addendum (per-dimension output).** The instrument prints
`info_recall` / `analysis` / `presentation` blocks per framework. Key reading:
info_recall any-span is 35.6%–44.3% across all nine systems (a task-family
property, and the dimension holding 75% of all criteria), while presentation
ranges 54.5%–85.3% with ms-agent at 63.5% against leaders at 83–85% — a
*relative* deficit with shipped exemplars. See PLAYBOOK §7o-bis.

## 46. Per-criterion cross-family join: which criteria does the field satisfy that we miss?

**Why.** §44 established the gap per dimension; this asks the sharper question
per *criterion*: join the rubric's criteria against every shipped report set and
find the items that ≥5/7 third-party systems satisfy while ms-agent does not.

**How.** Reuse the instrument's own loaders so the comparison is apples-to-apples:

```python
import cross_family_spans as C                     # has norm(); spans_of re-exported
from name_loss_trace import load_tasks             # idx -> {'id', 'rubric'}
raw = load_tasks(f'{BT}/tasks_and_rubrics.jsonl')  # rubric may be a JSON *string*
reps = C.load_dir(f'{BT}/DRB2-dataset/GPT-o3-DeepResearch')      # idx -> report text
key  = (idx, crit); hit = any(C.norm(s) in C.norm(report) for s in C.spans_of(crit))
```
Zero credits; ~10 minutes for all three dimensions over 132 tasks.

**Results (2026-11-19 21:2x).** info_recall 107/2927 = 3.7% missed-by-us-and-
field-≥5 vs 35 = 1.2% the other way; analysis 30 (4.8%) vs 13 (2.1%);
presentation **45 (13.8%) vs 2 (0.6%) = 22.5 : 1**. Total 182 criteria ≈
**+0.047** total if we merely reached field parity. Arm consistency check:
baseline and p0_v2_20 agree on 1044/1193 (87.5%) of info_recall hits, so the
list is not one arm's idiosyncrasy.

**Correction (2026-11-25 07:2x) — the forward cell is now reproducible; the reverse total is not.**
`_analysis/external_gap.py` re-derives this table from the seven third-party corpora and the
`baseline` report set (30 s, zero credits):
`--dataset "$BT/DRB2-dataset" --tasks tasks_and_rubrics.jsonl --add-arm baseline="$BT/report_baseline/ms_deepresearch_v2_baseline"`.
At **K = 5 of 7** the forward cell reproduces **to the unit**: **182 criteria = 4.69 % = +0.0469**,
dimensions `{info_recall 107, analysis 30, presentation 45}` — identical to the numbers printed above.
The presentation asymmetry also reproduces exactly: **45 vs 2 = 22.5 : 1**.
What does **not** reproduce is the reverse total: the rule as written in the table ("we hit, field ≤1
of 7") gives **46 = {info_recall 33, analysis 11, presentation 2}**, not `50 = 35/13/2`, so the total
asymmetry is **182 : 46 = 3.96 : 1**, not `3.6 : 1`. The 4-criterion residual is consistent with the
original one-off script's **3,878**-criterion denominator (this instrument uses 3880, the same
denominator as `criterion_layer_*.json`). ⇒ **Quote 182 / +0.0469 / 22.5:1; quote the reverse as 46 and
3.96:1, or state the rule explicitly when quoting 50.** The four documents were corrected accordingly
(`REPORT_TO_ADVISOR.md:45`, this file, `TRANSFERABLE_OPTIMIZATIONS.md` §4h table, `TRANSFERABLE_PLAYBOOK.md` §7z table),
and `audit_summary_claims.py` now asserts the derived values from `_analysis/results/external_gap.json`.

**Trap (third occurrence of the same family).** `load_tasks()` normalises each
task to `{'id', 'rubric'}` — **not** `{'id', 'rub'}`, and `rubric` is sometimes a
JSON string. Reading `t['content']['rubric']` (the raw-file shape) or `t['rub']`
returned an empty criterion set and the analysis printed a clean `0 / 0`. Guard:
**assert the denominator before interpreting any percentage**; a zero
denominator is a bug report. See also §44 trap 1 and §7k.

## 47. structure_compliance.py: are the task's own labels in the report?

**What it does.** Reads the task statement, keeps sentences that mention a
structural noun (section / part / table / column / row / heading / 部分 / 章节 /
表 / 列 / 标题 …), extracts every quoted literal in those sentences, and checks
each arm's report for each literal (`enum_probe.norm` substring, same
normalisation as every other instrument). Zero credits, ~2 minutes for nine arms.

**Results (2026-11-19 21:2x).** 334 required literals / 132 tasks. Delivered:
Perplexity 87.7% > GPT-o3 83.2% = Gemini2.5 83.2% > **ms-baseline 79.6%** >
Gemini3 78.2% > ms-p0 78.7% > Doubao 75.7% > Grok 62.7% > Qwen 61.4%. One-sided
discriminating set: 23 literals (6.9%) delivered by ≥5/7 third parties and missed
by us, 0 the other way; p0 misses 11/23 of them.

**Artifacts.** `_analysis/results/structure_compliance.json` (per-arm, per-task
required/delivered counts).

**Traps.** (1) The extractor is deliberately narrow -- only *quoted* literals in
*structural* sentences -- so 334 is a floor on stated structural requirements,
not a total; do not compare it to the 3878-criterion universe. (2) Shell hazard
that cost a run: build the `--add-arm` list into a **bash array** and pass
`"${args[@]}"`; a space in the dataset path (`DeepResearch Bench II`) breaks
`$ARGS` word-splitting and argparse reports `unrecognized arguments`. (3) Guard
the denominator: the script exits 3 when it extracts zero literals rather than
printing a beautiful 0%.


## 48. `miss_split`: splitting the field-beats-us set before buying an arm

Why: the criterion-level cross-family join finds 182 criteria that >=5/7 field systems deliver and
ms-baseline misses (+0.047 of demonstrated headroom). Before spending budget on an arm aimed at it,
split it by fixability.

How: the **span-based** delivery test (identical to the criterion join), then a >=0.6 token-overlap test
of the criterion text against our report, plus `structure_compliance.KEYWORDS` to split structural from
content criteria.

Result: `70 structural/wording-missing (38.5%) | 48 structural/content-absent (26.4%) |
42 non-structural/vocabulary-present (23.1%) | 22 non-structural/absent (12.1%)`.

Trap (fourth in this family): the first version tested delivery by the **whole criterion text** instead of
its spans, so every arm reported zero misses, `presentation` printed 0, and the script died with
`ZeroDivisionError`. A new code path needs the denominator asserted just as much as a new instrument does.

Artifact: `_analysis/results/miss_split.json`.

## 49. Never measure a tool payload from the agent log (and why the r5 null is not an extractor bug)

Why: the r5 arm nulled (+0.0078) with a deterministic worklist tool that 6/6 tasks called. Two stories
fit that: extraction failure (the list never contained the claims) or compliance failure (it did, and the
report still only mentioned them). The first instrument to answer it read the list out of `ms_agent.log`.

How: three sources scored on ONE ground truth (`criterion_layer_r5.json` rows with `layer=='report'`,
split by judge score; both cells require the criterion's span to be in the arm's own notes):
`rebuilt` = the same r5 code run on the task's final notes, `log` = the log echo with its
`[INFO:…] [tool-…]` prefix stripped, `notes` = the whole note corpus (upper bound).

Result (`_analysis/results/triage_artifact_r5.json`, r5's six tasks, target n=394 / control n=235):

| source | target strict | target relaxed | control strict | control relaxed |
|---|---|---|---|---|
| rebuilt (r5 code) | 36.0% | 82.2% | 50.2% | 81.3% |
| log echo | 61.9% | 92.9% | 72.8% | 93.6% |
| notes (upper bound) | 56.3% | 100.0% | 69.8% | 100.0% |

Two conclusions, both load-bearing:
1. **The delivered list does not separate asserted from unasserted.** 82.2% of "in the notes, judged 0"
   facts were in the list, against 81.3% of "in the notes, judged 1" facts (+0.9pp relaxed, and -14.2pp
   strict, i.e. pointing the *wrong* way). So the r5 null is not explained by list content: the writer
   already held those facts and did not assert them. The bottleneck is downstream of retrieval, which is
   where the writing-side arms (r3/pf) are aimed.
2. **The log is not a payload estimate.** The log source scores *above* the code-rebuilt source
   everywhere and nearly as high as the entire note corpus, because the transcript re-quotes note text
   elsewhere in the session. The log also wraps each payload line to ~90 chars before the prefix, so long
   facts are structurally unrecoverable. The 27.4%/25.6% "no discrimination" figure came from here and is
   withdrawn.

Trap (fifth in this family, and the most expensive one yet): the *substrate* of a measurement was a
rendering. An earlier reading of that same 27.4% had already been used to declare "extraction failure"
and to justify a code patch; only an independent rebuild showed the extractor was at 71.0% and the real
defect was the 120-item cap plus the absence of prose sentences. **Before believing a number, ask what
physical object it was read from.** Rebuild from the source of truth (the notes + the code) whenever that
is possible, and keep the log for the things only a log knows (tool was called, with which arguments).

Trap 2 (same family as the `$BT` space): `for d in "$RES/.../task*"` quotes the glob, so the loop ran once
over the literal string `task*` and printed `task* final=no`. It looked exactly like an empty work
directory. Quote the variable, not the pattern.

## 50. `worklist_preflight.py`: pricing an extractor change offline, before spending credits

Why: the r6 change is a code change inside the tool, and the machine reboots overnight, so a change that
cannot be shown to matter offline is not worth a metered round.

How: import each tree's `report_tool.py` **by path** (they are not installed), call the module-level
`build_assertion_worklist`, and hit-test the spans of every `layer=='report'` row from the baseline arm
(target = judge score 0, control = judge score 1, both requiring the span in the arm's notes).

Result (baseline 132-task corpus, `_analysis/results/worklist_preflight_baseline.json`):

```
r5_old  target  n=355  strict=252 ( 71.0%)  relaxed=265 ( 74.6%)
r5_old  control n=393  strict=316 ( 80.4%)  relaxed=329 ( 83.7%)   median 174 lines, max 260
r6_new  target  n=355  strict=288 ( 81.1%)  relaxed=300 ( 84.5%)
r6_new  control n=393  strict=328 ( 83.5%)  relaxed=339 ( 86.3%)   median 221 lines, max 435
```

The gain is target-biased: +10.1pp on the criteria we were asked to assert and failed to (+3.1pp on the
ones already asserted). That is the shape an extraction fix should have; it is not evidence that the arm
will move, because conclusion 1 of section 49 says list content is not the binding constraint.

Caveats: the printed `tasks considered` counts rows, not tasks, so `--limit` slices on the wrong unit
(cosmetic, unfixed); n differs from `worklist_coverage.py`'s 334/342 because the preflight additionally
requires a non-empty report and notes.

Timing note: the first version rebuilt both trees' lists for every row (~1680 x 2 x ~25 notes) and blew a
600 s timeout with no output. Cache per task (`wl_cache`), cache the carriage test per `(task, span)`, and
restrict to `layer=='report'` (1687 of 3880 rows) before running anything that reads 25 files per row.


## §51. `assertion_headroom.py`: the denominator, and the raw-vs-normalised match口径 (2026-11-25 00:3x)

Reproduce:

    PY=$B/ms-agent/venv/bin/python
    "$PY" "$A/assertion_headroom.py" \
      --runs "$RES/runs_baseline/ms_deepresearch_v2_baseline" \
      --tasks "$BT/tasks_and_rubrics.jsonl" --examples 4 \
      --json "$A/results/assertion_headroom_baseline.json"

Reading (baseline, 3880 criteria): `ADDRESSABLE BY A LAYOUT RULE (containers x notes) n=53 ceiling=+0.0137`
(control n=64); `ADDRESSABLE BY AN ASSERTION OBLIGATION (prose x notes) n=346 ceiling=+0.0892`;
`total score-0 report-layer criteria: 732`; co-location of the claim's prose sentence: report 57/346 16.5%,
notes 18/346 5.2%, neither 284/346 82.1% (control, score 1, n=360: 67/360 18.6%, 20/360 5.6%, 285/360 79.2%).

**The denominator discrepancy (found by cross-checking, 2026-11-25).**

    criterion_layer_baseline.json layer x score (3880 total):
      report 0=824 1=856 -1=7 | bodies_only 0=417 1=77 -1=2 | absent 0=1057 1=479 -1=5 | notes_only 0=111 1=45

Of the 824 report-layer score-0 rows, **all 824 carry spans**, but only **732** get a carriage from this
instrument. The missing 92 are all `idx 2 = task1+`. Not a missing-file artifact: `task1+/final_report.md`
exists (78,658 B, same size as `reports/report.md`) and the baseline arm has **132/132 non-empty
`final_report.md`** (`missing=0 empty=0`).

Cause: `criterion_layer_score.py` assigns `layer=report` under **normalised** matching, while this instrument
first matched with a raw substring. Confirmed examples from `task1+`:

    'Zakat program'                    raw False  casefold True   (report: "the Zakat Programme: …")
    'Integrated Rural Development P'   raw False  casefold False  (report instead: "The Integrated Child Development Services provides supplementary")
    'National Old Age Pension Schem'   raw False  casefold False

So the 92 split into case/typography differences and genuine paraphrase — and **no literal matcher can place
the second kind**, which is itself evidence that the judge is scoring paraphrase.

Rule adopted: `lines_prep` keeps a `_cf(s) = re.sub(r'\s+','',s).casefold()` copy of each line for
**containment tests**, while `classify_line` and the coverage ratios keep operating on the raw line (so
`LAYER_RANK` semantics do not shift). Quote cell sizes with the口径 attached: **732/346/53 are lower
bounds under literal matching**; the label-producing instrument's own denominator is 824.

Cross-references: PLAYBOOK §7r (method + verdicts), §7q (measurement traps), §7p (the four nulls);
OPTIMIZATIONS §4c (the arithmetic screen).

## §52. The tree-state confound: every arm except baseline carries the truncation fix

Found 11-25 00:1x by an mtime audit — `stat` the patched file, not the intent. `report_tool.py`
is the file `apply_bundle_fix.py` rewrites (`_BUNDLE_CHAR_BUDGET` + `SELF_MANAGED_OUTPUT`), so
its mtime is the moment the fix entered that tree:

| tree | `report_tool.py` mtime | arm it produced | raw_data mtime of that arm |
|---|---|---|---|
| `ms-agent/ms-agent` | **11-19 16:40:12** | `baseline` | **11-18 11:04 -> 11:37** |
| `ms-agent-r2` | 11-19 16:40:12 | `r2b` | 11-19 19:37 / 21:20 |
| `ms-agent-r3` | 11-19 16:40:12 | `r3` | 11-20 01:03 / 12:30 |
| `ms-agent-r5` | 11-19 20:45:12 | `r5` | 11-19 22:54 / 23:32 |
| `ms-agent-pf` | 11-19 18:17:29 | `pf` | 11-25 00:00 |
| `ms-agent-r6` | 11-24 23:29:25 | `r6` | 11-24 23:58 |

`baseline` is the **only** arm that ran before the fix (`ms-agent/ms-agent` was written at 16:40:12
on 11-19; the baseline round finished 11:37 on 11-18). Every other arm ran with the fix in place,
so every "arm vs baseline" delta is

    delta = intervention + truncation_fix

with the fix itself never priced: `launch_round.sh` has carried a `bf)` branch
(`REPO=$B/ms-agent-bf`) from the start, but it was never run and there is no
`result_ms_deepresearch_v2_bf.jsonl`.

**Remedy — matched-reference arms (`base6c`, `base6a`), run from `ms-agent-bf`.**
First correction (11-25 00:2x): the *tree named like the baseline is not the baseline tree*. baseline
ran 11-18 11:04–11:37, and the R1 prompts then landed in `ms-agent/ms-agent` on 11-19 13:0x–13:27
(thinking.txt 19013 B vs bf's 17158 B, reporter gpt5.txt 20368 B vs 15352 B) — so re-running
`ms-agent/ms-agent` would have produced *the R1 arm again*, not a baseline reference. `find …
-newermt "2026-11-18 11:37"` in the baseline tree lists exactly what it has gained since:
`fact_coverage.py` 12:20:53, `assertion_audit.py` 12:32:08, `searcher/en/gpt5.txt` 13:08:37,
`researcher/en/thinking.txt` 13:17:33, `reporter_callback.py` 13:26:20, `reporter/en/gpt5.txt`
13:26:59, `reporter.yaml` 13:27:46, `report_tool.py` 16:40:12.

The correct reference is `ms-agent-bf`, the tree that isolates the confound: **baseline prompts**
(verified — no "Enumerate before you search" / "Exhaustive Assertion" markers under `prompts/`)
**plus every non-prompt patch that landed after the baseline round** (the bundle fix in
`report_tool.py`, byte-identical to `ms-agent/ms-agent`'s 63581 B copy, and the workflow guard in
`reporter_callback.py` 45617 B). Every arm r1b/r2b/r3/r5/r6/pf carries those patches too, so
`(arm - base6)` cancels them and leaves the arm's own change, while `(base6 - baseline)` prices the
patches themselves on the same task subset. Note `ms-agent-bf/.env` was missing and had to be copied
from `ms-agent/ms-agent` (3272 B) — a missing `.env` makes `bash -c ". .env"` fail *silently*
(no `-e`), which is what killed the pf round twice.

    QUERY_FILE=$B/_pilot/query_compliance6.jsonl bash _analysis/launch_round.sh base6c 6 3   # prices r5, r6
    QUERY_FILE=$B/_pilot/query_analysis6.jsonl   bash _analysis/launch_round.sh base6a 6 3   # prices pf
    # _analysis/chain_base6.sh waits for base6c's runner, asserts >=6 raw rows, checks the
    # Tavily balance >= 900, then starts base6a -- both arms share ms-agent-bf/.tavily_key (K2).
    # Evidence that the wrong tree briefly ran: $RES/runs_base6c_wrongtree and
    # $B/_pilot/base6c_round_limit6.wrongtree.log -- never quote either as a result.

Rules this adds: (1) **before quoting any arm-vs-baseline delta, state which tree state the
baseline was run in**; (2) when a patch lands across trees, record the patch's landing time per
tree *and* the round's start/end time in the same table — the two are only comparable as that
pairing; (3) a single-variable control arm is only a control for rounds that started before the
patch, so if it was never run, the effect stays un-priced no matter how many downstream arms exist;
(4) **a tree's directory name is not evidence of its state** — `ms-agent/ms-agent` is the R1 tree;
identify a reference tree by the mtimes and the markers of the files it will actually load, never by
its name or by memory.

Cross-references: PLAYBOOK §7q (measurement traps, trap 6), §7s (matched-reference arms);
§48 (truncation audit), §50 (offline pricing), §53 (per-key budgets).

## §53. The Tavily pool is per key file — never difference two keys' balances

**What happened (2026-11-25 00:2x).** With three arms running (pf, r6, base6c) I read `remaining` from
`ms-agent/ms-agent/.tavily_key` and compared it against a reading taken fifteen minutes earlier from a
*different* tree's key file. The arithmetic said "3,400 credits in 15 minutes" — a burn rate that would
have emptied the pool before any arm finished — and I was about to kill two of the three arms. The two
numbers were never comparable: `/api/proxy/usage` reports the pool for **the key you present**, and the
arms were running on two different keys.

**Read every key the project actually holds** (prints the key prefix, so the number can never be
attributed to the wrong pool):

```bash
B=<HOST_WORKSPACE>; PY=$B/ms-agent/venv/bin/python
for t in ms-agent/ms-agent:r1base ms-agent-r2:r2 ms-agent-bf:bf ms-agent-pf:pf ms-agent-r6:r6 ms-agent-r5:r5; do
  d=${t%%:*}; lab=${t##*:}; kf=$B/$d/.tavily_key
  [ -s "$kf" ] || { echo "$lab: no key"; continue; }
  key=$(cat "$kf"); short=$(echo "$key" | cut -c1-13)
  out=$(curl -s -m 20 -H "Authorization: Bearer $key" "https://tavily.sharyuke.com/api/proxy/usage" \
    | "$PY" -c "import sys,json
try:
    d=json.load(sys.stdin)['data']; print(d['remaining'], d['creditsUsed'], d['poolRemaining'])
except Exception as e: print('ERR', e)")
  printf "%-8s %s  remaining=%s\n" "$lab" "$short" "$out"
done
```

Measured at 00:35 on 2026-11-25:

| tree | key prefix | remaining | creditsUsed (cumulative, this key) |
|---|---|---|---|
| `ms-agent/ms-agent` (r1/r1b/baseline rounds) | `thb-9ckwf4hp2` | 6062 | 4038 |
| `ms-agent-r2`, `-bf`, `-pf`, `-r6` | `thb-34vfn7sdx` | 9409 | 871 |
| `ms-agent-r5` | (same family) | 9407 | 873 |

**The cost model survives.** Tonight's pf + r6 spend is 871 credits for six tasks ≈ **142 credits/task**,
which is the number the round planning uses. The 4038 on the other key is the cumulative total of the
r1/r1b/baseline rounds, not a burst.

Rules:

1. **Print the key prefix next to every balance you quote**, in the console and in the notes.
2. **Never subtract balances taken through different key files.** If you want a burn rate, read the same
   key before and after the same interval, and state the interval.
3. **Point each balance *guard* at the key the round will spend.** `chain_base6.sh` originally guarded on
   `ms-agent/ms-agent/.tavily_key` while base6a runs from `ms-agent-bf` (a different key); the guard would
   have passed or aborted for a pool the round never touches. It now reads `$KEYFILE=$B/ms-agent-bf/.tavily_key`
   and logs the prefix.
4. `creditsUsed` is **cumulative for the key file**, not for the round; `remaining` is what the guard must
   use, and the pool refills at 1 credit/minute up to the plan ceiling.

---

## §54. The official total is macro; the arm deltas you recorded earlier used pooled

1. `$BT/agg_*.csv` (and the benchmark's own aggregate) compute **per-task rate first, then macro-average
   over tasks**. `Σhits/Σn` is not that number. Cross-check, baseline: macro **0.4223** (= published),
   pooled **3920/9409 = 0.4166**.
2. `_analysis/four_point.py` prints pooled in its `ALL` column and macro in its paired line. Verdicts
   recorded before 2026-11-25 in this file came from a run that (a) included judge-error rows as ties at
   0.0 and (b) quoted pooled deltas. Corrected macro deltas with error rows dropped: `r1b +0.0050`,
   `r2b +0.0198`, `r3 +0.0188`, `r5 +0.0171`, `r1_full +0.0174`, `p0_v2_20(chunk25) −0.0054`. All CIs
   include zero; all p ≥ 0.42.
3. **Power correction.** The "12-task arm can only adjudicate ≥0.023" note was judge *reproducibility*
   (sd 0.0282 from re-judging 9 tasks), not task-sampling uncertainty. Observed paired-delta sd is
   0.036–0.125 ⇒ MDD at n=6 is 0.041–0.109, at n=12 is 0.057–0.078, at n=132 is 0.0236. Use
   `_analysis/full_pair.py` (macro + bootstrap CI + sd/se/MDD + sign test).

   > **Superseded (2026-12-02, §86/§87).** The judge-reproducibility sd is not 0.0282. P3.1
   > re-judged 39 of the same reports under the identical protocol: sd **0.0457** under the pooled
   > estimator (`Σhits/Σn`) and **0.0654** under the official per-task-macro estimator — the latter
   > also drifts **−0.0104** in the mean on identical reports. χ² 95% CI for the 39-task sd is
   > [0.037, 0.059]; the 9-task value 0.0282 has its own CI ≈[0.019, 0.054] and is too weak to keep.
   > Corrected MDD at the pooled floor: 0.045 (n=8), 0.037 (n=12), **0.023 (n=30)**, 0.011 (n=132);
   > at the official-macro floor: 0.065 / 0.053 / 0.033 / 0.016. Note also that
   > `arm_verdicts.macro_for` is **misnamed** — it returns the pooled rate (`four_point.task_rates`
   > second element), so pooled MDDs are the ones that apply to its output. Propagated to
   > `TRANSFERABLE_SUMMARY.md`, `TRANSFERABLE_PLAYBOOK.md`, `TRANSFERABLE_OPTIMIZATIONS.md`.
4. Instrument commands reproduced:
   ```
   cd "$B"
   "$PY" _analysis/full_pair.py \
     --a baseline="$BT/result_ms_deepresearch_v2_baseline.jsonl" \
     --b p0chunk25="$BT/result_ms_deepresearch_v2_p0_v2_20.jsonl" --boot 2000
   ```


## §55. A refusal count is not a cost metric — join every refusal to the rubric

**What happened.** The `pf` arm (rule 8, documented-public-value fallback) refused 15 times across its 5 judged tasks against baseline's 146 across 132 (1.11/task). On `idx-116` (`task45+`) the census reports **10 refusals for the arm, 0 for baseline**. The naive reading — "the honesty fix regressed here" — is wrong.

**What the ten actually are.** All ten are *English*-phrase matches: `not found` ×7, `unverified` ×2, `insufficient` ×1. A Chinese-only pattern over the same 79,084-character report returns **0** — always record which pattern produced a count. The contexts are:

- a table row `3. Unverified | Direct application of the Western doctrine to Qur'anic exegesis | Not found in the consulted sources for any of the three lenses`
- a section `### 3.4 The verification status: NOT FOUND — Ten targeted searches conducted in November 2026 found no independent peer-reviewed or accessible scholarly ...`

**The rubric for that task** has 56 criteria (`task_and_rubrics.jsonl -> content.rubric -> {info_recall, analysis, presentation} -> list[str]`). Keyword join against the criteria: `Qur` 25, `Artaud` 6 (`info_recall`: *"Clearly state that Artaud's theoretical work is The Theater and its Double"*), `Western` 2 (`analysis`: *"Able to explain that the purpose of introducing these Western aesthetic theories is to challenge the view of Islam merely as a 'discursive tradition'"*), `exeges` **0**.

**So the arm declined a bridging claim the rubric never asks for, and it documents the ten searches that failed to support it.** That is a different object from the `idx 9` (`task4+`) failure mode — where the arm hedged instead of asserting a *required* table value and lost 21 criteria. Raw refusal counts cannot tell the two apart, yet they call for opposite policy responses.

**Rules.**
1. Classify each refusal by whether the claim it declines appears in that task's rubric; report refusal totals **together with** the rubric-joined subset.
2. Never quote a raw refusal delta as "the honesty tax". The `r(delta_refusals, lost criteria) = +0.7508` result stands as a *correlation across 15 tasks*, but it is carried by required-value refusals, not by off-rubric abstentions.
3. When you look up a rubric, print the structure first. Two ad-hoc lookups in this session printed `criteria total: 0` because they probed `o["rubrics"]` / top-level dicts instead of `content.rubric`. **A zero from your own accessor is a bug report (trap #4), not a finding.**

**Calibration — do not automate this join.** `_analysis/refusal_rubric_join.py` implements the join lexically: a refusal is `in_rubric` if its ±window context shares a *distinctive* rubric token (distinctive = document frequency ≤ `--max-df`, default 5 of 132 tasks). Run it on the same corpus and change only the window:

| `--window` | baseline (146 refusals) | pf (15) | r1pre (118) |
|---|---|---|---|
| 0 | 0.0% | 0.0% | 0.0% |
| 60 | 75.3% | 80.0% | 94.1% |
| 200 | 97.3% | 100.0% | 98.3% |
| 600 | 99.3% | 100.0% | 100.0% |

The answer is a monotone function of an arbitrary parameter, so **no window is defensible**: the classifier measures how much rubric vocabulary sits *near* the refusal, not whether the refused proposition is *required*. That is the fifth/sixth lexical null of this project. Use the instrument for **triage** — it ranks which refusals a human should read (`idx9:70`, `idx4:19`, `idx2:11`, `idx7:4`, `idx8:4`) — and adjudicate the classification by reading the criterion.

**Counts are comparable only if the alternation matches.** The first version used a wider pattern and reported 279 baseline refusals. Per-alternative attribution over the 132 baseline reports:

| alternative | hits |
|---|---|
| `未核验|未找到|未获取|无法核验|无法获取|待核实|未能获取|不填` | 71 |
| `to be verified` | 1 |
| `unverif` | 34 |
| `not found` | 3 |
| `insufficient` | 37 |
| **census set (sum = 146)** | **146** |
| `could not (?:be )?(?:verify|find|obtain)` — `--broad` only | 12 |
| `not (?:available|disclosed)` — `--broad` only | 120 |
| `no data` — `--broad` only | 1 |
| broad total | 279 |

The extra 133 is dominated by bare *"not available"* — data-availability statements, not abstentions. `refusal_rubric_join.py` therefore defaults to the census-verbatim alternation (verified: 146 / 118 / 15) and widens only under an explicit `--broad`, which is recorded in the JSON as `"regex": "broad"`. Reproduce with:

```bash
cd "$BT"
"$PY" "$B/_analysis/refusal_rubric_join.py" \
  --arm baseline="$BT/report_baseline/ms_deepresearch_v2_baseline" \
  --arm pf="$BT/report_census_pf/ms_deepresearch_v2_pf" \
  --arm r1pre="$BT/report_ms_deepresearch_v2_r1" \
  --tasks tasks_and_rubrics.jsonl --window 200 \
  --json "$B/_analysis/results/refusal_rubric_join_baseline_pf_r1pre.json"
```

## §56. A judge that says "[done]" can still have scored nothing (2026-11-25 01:4x)

**Symptom.** `result_ms_deepresearch_v2_p0_v2_20_cs8.jsonl` had 132 rows and 132 distinct idx —
a file that any "is it judged yet?" check calls complete. 125 of those rows were
`{"error": "batch 1 failed after 10 retries"}`. The pf arm was worse: 6 rows, **0 ok**.

**Why it stayed invisible for hours.** Every outward signal was green:
* `run_evaluation.py` printed `[done] processing completed, results appended to …` for *every*
  slice, including the ones where all 12 idx failed. The success line is per-invocation, not per-item.
* `judge_resume.sh` decides "already judged" by *whether an idx appears* in `--out_jsonl`.
  Error rows carry an idx, so error rows count as done — a re-run would skip exactly the rows that failed.
* `score_postfix.sh` exited `rc=1` for pf, and that one non-zero code was the only signal that
  anything was wrong. `four_point.py` prints `dropped N error row(s)` as a note, not a failure.

**Cause.** The judge endpoint fails the *first* batch of a request when several requests overlap.
It is not down: `GET /models` returned `HTTP 200` in 0.019 s and a real completion returned "pong"
during the same window. With `--max_workers 3` (and 3 slices in flight) most requests died; with
`--max_workers 1` the same idx judged cleanly (`idx=5 processing batch 4/6 → 5/6 → 6/6`, no `[err]`).

**What to do (all learned the hard way).**
1. Audit every judged file as a `(lines, ok, err)` triple before comparing anything:
   `result["error"]` is the marker; error rows are **not** zeros.
2. `--max_workers 1`. Throughput is not worth a silently empty arm.
3. Before resuming, copy the *ok rows only* into a fresh `--out_jsonl` (`--out_jsonl` is append-only
   and judge_resume cannot skip error rows), then let `judge_resume.sh` re-judge the remainder.
4. Wrap judging in slices (`judge_resume.sh <src> <out> <slice> <workers>`): `run_evaluation.py`
   writes only after the whole invocation, so an interruption otherwise costs the entire arm.
5. One judge at a time (see §13a).
6. An arm can be *unscorable by construction* — but check WHICH report dir you mean before
   quoting a shortfall. First reading (2026-11-25 01:5x, **retracted**): "the pf report dir holds
   5 of its 6 idx". True only of the *census* copy: `report_census_pf/ms_deepresearch_v2_pf/` =
   `idx-1, 2, 34, 94, 116`. The canonical conversion that `score_arm.sh` feeds to the judge is
   `report_ms_deepresearch_v2_pf/ms_deepresearch_v2_pf/`, and it holds **6**:
   `idx-1, 2, 34, 42, 94, 116`. So pf is scored on n=6 — and `judge_queue_pf.sh` (since killed)
   pointing at the census copy would have silently under-judged it by one idx.
   `judge_resume.sh` builds its todo list from `$SRC/idx-*.md`, so the dir you pass *is* the
   scorable set: print it, never infer it from the raw row count.
7. "Already judged" must mean **has ok rows**, and the bar is the number of *report files*, not
   raw rows (`_analysis/judge_rows.py`, `--ok`). The old `-s "$result"` test skipped an all-error
   arm forever, and a raw-row bar re-judges an arm whose conversion legitimately produced fewer
   files. Bounded retry: if an earlier `.partial-*` attempt reached at least as many ok rows,
   keep the better file and stop (`score_postfix.sh` `[settled]`).

## §58. "The note layer strips provenance" was wrong — notes are prose-shaped, and that is the real loss (2026-11-25)

**Retract** the earlier phrasing ("notes-side `with-DOI` is identically 0, so the note pipeline strips provenance"). Direct measurement over the baseline arm (`runs_baseline/ms_deepresearch_v2_baseline`):

| corpus | files | contains `doi` | contains `http` | contains a markdown table (`^\|`) |
|---|---|---|---|---|---|
| `evidence/notes/*.md` | 3925 | **1544 (39.3%)** | **3856 (98.2%)** | **74 (1.9%)** |
| `.ms_agent/web_search/*/bodies/*.md` | 28553 | — | — | **7413 (26.0%)** |

r1pre, for scale: notes 530, with-doi 137 (25.8%), with-http 502 (94.7%).

The case that produced the wrong claim — baseline `task4+` (idx 9):
- notes: 18 files, **0** contain a table, 4 `doi` hits, `36.16` **0** hits;
- bodies: 146 files, **48** contain a table;
- `36.16` appears in 5 files, all downstream of retrieval: `evidence/analyses/analysis_fb591b.md`, `final_report.md`, `reports/chapters/chapter_02.md`, `reports/draft.md`, `reports/outline.md`. It is a statistic the researcher *computed* — `analysis_fb591b.md:15` records `Mean: VIX 18.023475; GVZ 17.355275; OVX 36.161609`, computed locally from FRED date-sliced CSVs with pandas, together with its source line.

**Corrected mechanism.** Notes are curated, prose-shaped summaries. They do carry citations — 39.3% of them carry a DOI, 98.2% carry a URL — so provenance is *not* stripped. What they systematically drop is **tabular numeric evidence**: 26.0% of fetched bodies contain a markdown table, only 1.9% of notes do. Rubric "required values" are overwhelmingly table cells, so the loss happens in **selection at note-creation time**, not in citation handling.

**Consequence for the fix point.** Do not "preserve the DOI at persistence" — DOIs survive wherever the writer writes them. Instead make note creation transcribe the **numeric table rows the searcher already fetched** (value + its DOI/URL + the source row), i.e. structured evidence cards instead of prose summaries.

**Reproduce**
```bash
BASE=$RES/runs_baseline/ms_deepresearch_v2_baseline
find "$BASE" -path '*/evidence/notes/*.md' | wc -l
find "$BASE" -path '*/evidence/notes/*.md' -print0 | xargs -0 grep -li doi | wc -l
find "$BASE" -path '*/evidence/notes/*.md' -print0 | xargs -0 grep -lE '^\|' | wc -l
find "$BASE" -path '*bodies*' -name '*.md' -print0 | xargs -0 grep -lE '^\|' | wc -l
```

**Trap that produced the wrong claim.** `grep -lic PATTERN` prints *filenames only* (`-l` overrides `-c`), so summing the last colon-field returns 0 and looks like "no matches anywhere". I read that zero as a finding; it was a broken one-liner. Fifth instance of this project's oldest rule: a zero from your own accessor is a bug report, not a result.

## §59. The largest leak we have measured is notes-side, not writing-side (2026-11-25 01:55)

Instruments: `_analysis/notes_handoff.py` (reducer over the per-criterion rows written by
`_analysis/doi_abstention_census.py`; each row carries `bodies` / `notes` / `report` as
`[hits, hits_with_doi]`), source JSONs `_analysis/results/doi_abstention_census_baseline.json`
(111 tasks, 3092 judged criteria) and `..._r1pre.json` (13 tasks, 451).

```bash
cd <HOST_WORKSPACE>
"$PY" _analysis/notes_handoff.py \
  _analysis/results/doi_abstention_census_baseline.json \
  _analysis/results/doi_abstention_census_r1pre.json \
  --json _analysis/results/notes_handoff_baseline_r1pre.json
```

For every **missed** criterion (score 0) whose required value *is* present in the fetched
corpus, count how many never reached the arm's own notes, and of those how many never reached
the report either. `pts` divides by 3880 (the full 132-task criterion count) and is an **upper
bound** on the macro total if a notes-side fix recovered all of them.

| arm | caliber | missed | in bodies | in bodies, **not in notes** | <= pts | of those, never in report |
|---|---|---|---|---|---|---|
| baseline | all | 2194 | 2064 (94.1%) | **475 (21.6%)** | **+0.1224** | 470 (99.0%) |
| baseline | strict (non-yearish, bodies<=500) | 783 | 653 (83.4%) | **422 (53.9%)** | **+0.1088** | 417 |
| r1pre | all | 364 | 362 (99.5%) | **196 (53.8%)** | +0.0505 | 193 |
| r1pre | strict | 211 | 209 (99.1%) | **190 (90.0%)** | +0.0490 | 190 |

Read it this way:

1. **This cell is bigger than every arm effect we have measured** (+0.02 at best, all CIs
   containing zero) and stays well above the n=132 MDD of 0.0236. If the notes-side fix lands,
   it is the first intervention with a defensible, pre-sized target.
2. **99% of the cell never appears in the report either.** It is therefore *not* a writing
   failure: the value never arrived at the writing stage. `§42`/`§6f-bis`'s
   `missed-already-in-report 59.3%` counts a different population (all missed criteria,
   regardless of the note layer) and must not be quoted for this one.
3. **Provenance is not the problem.** 1705 of the 2064 in-corpus values even carry a DOI in the
   corpus; §58 already established notes keep provenance (39.3% DOI, 98.2% http) but are
   prose-shaped (1.9% contain a table) while bodies are 26.0% tabular. The loss is a
   **selection** loss at note-creation time, concentrated in `info_recall` (399 of 475) and
   `analysis` (76).
4. **Do not launch a third generation arm while two runners and a judge are live.** At 01:2x
   r6 and base6c both died of `openai.APIConnectionError` (548 / 464 occurrences) with two
   runners + one `--max_workers 1` judge on the same endpoint. Pre-register the design and
   wait for the endpoint to be free; a third arm buys a crashed round, not a data point.

**Correction (2026-11-25 02:1x) -- the cell is +0.0466 to +0.1121, not +0.1224.**
Falsified with `_analysis/notes_variant_probe.py`, which re-reads `evidence/notes/` for every
census candidate with `notes=0 & bodies>0` using boundary-aware and precision-aware matching
(baseline 578 candidates, r1pre 199):

| stage | baseline | r1pre | what it means |
|---|---|---|---|
| exact (same value present) | 35 (6.1%) | 9 (4.5%) | the note DOES record it -- the census missed it because it searches the plain substring `1000` while the note writes `B600-B1,000/month` / `Rs 10,000+ floor` |
| note carries more precision | 0 | 0 | -- |
| note rounds or truncates | 108 (18.7%) | 76 (38.2%) | recorded, but weakened |
| note keeps only the integer part | 254 (43.9%) | 100 (50.3%) | weak: 188 of the 254 are vacuous (`0.66` -> `0`, `17.0` -> `17`) |
| nothing matched (absent) | 181 (31.3%) | 13 (6.5%) | the real loss |

Defensible band for the cell (baseline, divided by 3880): **+0.0466** (absent only) /
**+0.0637** (absent + the 66 non-vacuous integer-only rows) / **+0.1121** (absent + all
integer-only rows). The naive census cell **+0.1224** and the all-real +0.1490 are
**retracted**. The census matcher inflates the cell in both directions: plain-substring
matching misses thousands separators, and "keeps only the integer part" is a near-vacuous
probe for a 1-decimal token.

The finding survives in weaker form -- even the strictest reading (+0.0466) is above the 0.023
pre-registration floor, and the loss is still notes-side rather than writing-side -- but quote
the band, and always say which stage you counted. Generalisable rule: **when the rubric value is
a number, match it numerically (thousands separators, precision, boundaries) on both sides;
plain substring matching over- and under-counts at the same time.**

**Correction 2 (2026-11-25 02:2x) — the cell is +0.0608 to +0.1541 after the matcher fix and the per-candidate probe.**

Two defects sat under Correction 1, both now fixed:

1. The census scored numbers by **bare substring**, so thousand-separator forms were invisible
   (`1,000` in the corpus vs `1000` in the rubric). Fix = `variants(tok)` in
   `_analysis/doi_abstention_census.py`, which expands an integer token with >=4 digits into its
   grouped form and is applied in the regex and in all three cheap gates.
   **Impact: 176 of 3066 rows (5.7%) changed state, every one False->True.**
   `documented-in-bodies` 1715 -> 1730 (tol=0) and 340 -> 354 (tol=500);
   `missed-already-in-report` 1309 -> 1329 / 94 -> 111; `never-in-notes` 224 -> 221 / 181 -> 178.
   The headline reading survives: most missed values are documented in the fetched corpus and about
   six in ten even reached the agent's own report.

2. The precision probe reported `exact presence in notes 35 (6.1%)` on the old census. After the fix
   that number is **0**, and that is a *positive* result: those 35 were precisely the comma-written
   values the census now credits to notes, so they left the candidate pool. Candidates rose
   578 -> 598 (bodies side), and only **16 of 254** `integer_only` matches can stand for the claim
   (>=3 significant digits, and no >=2-significant-digit rounding loss); the other 93.7% are vacuous
   (`0.66 -> 0`, `17.0 -> 17`). The probe now writes one row per candidate, with the matched text and
   a `vacuous` flag, so the band is recomputable instead of asserted.

| reading | baseline_grouped (111 tasks) | r1pre_grouped (13 tasks) |
|---|---|---|
| candidates (census notes=0 & bodies>0) | 598 | 189 |
| lower — `nothing matched` only | 236/3880 = **+0.0608** | 13/3880 = **+0.0034** |
| mid — plus usable `integer_only` | 252/3880 = **+0.0649** | 15/3880 = **+0.0039** |
| upper — every candidate | 598/3880 = **+0.1541** | 189/3880 = **+0.0487** |

Reproduce:
`"$PY" _analysis/notes_variant_probe.py _analysis/results/doi_abstention_census_baseline_grouped.json --runs "$RES/runs_baseline/ms_deepresearch_v2_baseline" --json _analysis/results/notes_variant_probe_baseline_grouped.json`

This **supersedes the +0.0466~+0.1121 figures in Correction 1** (they came from the pre-fix census and
a different vacuity rule). Note the direction: the defensible lower bound went *up* (0.0466 -> 0.0608),
so the notes-side handoff loss is worth **at least +0.061 of the 0.422 macro total** on the baseline
arm — ~2.6x above the 0.023 pre-registration floor, and no longer dependent on a contested rule.

Honest caveat: on the R1 arm the same cell nearly vanishes (13 `nothing matched` of 189 candidates,
+0.0034). The two arms cover different task subsets (111 vs 13 judged tasks) so this is a **hint, not a
comparison**: the R1 "KEY FACTS / Evidence Card Completeness" instruction plausibly made notes carry
the values, which is exactly the mechanism this cell was built to price. It needs a matched-subset
read before anyone claims it.

## §60. The final verdict is one command — `_analysis/arm_verdicts.py`

**Why this section exists.** By the end of a long campaign there are many arms and
no single place that says which of them actually moved.  Re-deriving that by hand
produced two near-misses in this project: a pooled figure quoted as if it were the
official macro figure, and a support file from the wrong arm silently reused.  So
the endgame is now **one command** instead of a memory.

`_analysis/arm_verdicts.py` reuses the *same* loader and the *same* paired-per-task
macro as the exploratory tool (`_analysis/four_point.py`: `load`, `load_ok`,
`task_rates`, `sign_test`) rather than re-implementing the metric, and it is
deliberately explicit about its own hygiene:

* error rows are dropped **and printed** (`dropped N error row(s) [idx, ...]`), so
  an arm with no usable data looks empty instead of looking fine;
* any pair it cannot run prints an explicit `SKIP (<reason>)`;
* it states the noise floor it judges against (`--floor`, default `0.023`) and
  bootstraps the CI of the mean paired delta (2.5/97.5 percentile, seed
  20261125);
* it writes the whole table to JSON so two runs can be diffed.

Run it (the interpreter and the working directory are both load-bearing):

```bash
cd "$B"   # <HOST_WORKSPACE>
"$B/ms-agent/venv/bin/python" _analysis/arm_verdicts.py \
    --json _analysis/results/arm_verdicts.json
```

**Verdict table** (2026-11-25 02:2x; macro over `info_recall, analysis,
presentation`; paired per task; floor 0.023):

| arm vs baseline | n | baseline | arm | delta | 95% CI | W/L/T | sign p | verdict |
|---|---|---|---|---|---|---|---|---|
| r1 | 14 | 0.5047 | 0.5214 | +0.0167 | [−0.0491, +0.0800] | 8/5/1 | 0.5811 | within noise |
| r1_full | 15 | 0.4833 | 0.5007 | +0.0174 | [−0.0446, +0.0770] | 9/5/1 | 0.4240 | within noise |
| r1b | 12 | 0.4732 | 0.4782 | +0.0050 | [−0.0304, +0.0466] | 6/4/2 | 0.7539 | within noise |
| r2b | 12 | 0.4732 | 0.4930 | **+0.0198** | [−0.0279, +0.0749] | 7/5/0 | 0.7744 | within noise |
| r3 | 6 | 0.3067 | 0.3254 | +0.0188 | [−0.0475, +0.0867] | 2/4/0 | 0.6875 | within noise |
| r5 | 6 | 0.3704 | 0.3874 | +0.0171 | [−0.0096, +0.0408] | 4/2/0 | 0.6875 | within noise |
| p0_v2_20 | 132 | 0.4223 | 0.4170 | −0.0054 | [−0.0218, +0.0113] | 58/66/8 | 0.5298 | within noise |
| p0_v2_20_cs8 | 7 | 0.4669 | 0.4435 | −0.0234 | [−0.0976, +0.0477] | 2/5/0 | 0.4531 | within noise |
| p0_v2_20_cs8b | 19 | 0.4658 | 0.4702 | +0.0044 | [−0.0355, +0.0442] | 7/11/1 | 0.4807 | within noise |

**How to read it.**

* **Not one intervention clears the floor.**  The largest point estimate is
  +0.0198 (r2b, n=12) and every CI contains zero; the only full-size arm
  (p0_v2_20, n=132) is −0.0054 [−0.0218, +0.0113].  With 1 criterion =
  +0.00026 of the macro total, an effect would have to move ~88 criteria to
  clear 0.023 — which is why a whole family of prompt-level interventions
  landed inside the noise band.
* **`p0_v2_20_cs8` is the broken judge run**: 125 of its 132 rows are endpoint
  errors (`batch 1 failed after 10 retries`), so it "measures" 7 tasks.  Only
  `cs8b` (same `--chunk_size 8`, `--max_workers 1`) is usable.  A stage must
  never be compared on an arm whose usable row count you have not verified.
* **`pf` has a judged file with zero usable rows** (6 rows, all errors) — a file
  that exists is not a measurement.
* A run prints `judged files found (16)`, which is the inventory: baseline, p0,
  p0_v2, p0_v2_20, p0_v2_20_cs8, p0_v2_20_cs8b, p0p1, p0p2, p0p3, pf, r1, r1_full,
  r1b, r2b, r3, r5.

**Transferable rule.**  Keep one command that produces the final verdict, make it
reuse the exploratory metric instead of re-deriving it, make it print what it
dropped and what it skipped, and make it state the floor.  Everything a report
claims about "which change helped" should be reproducible by running that one
command on the frozen artifacts.

---

## §62. Every published "portable upper bound" comes from a different, partial universe (layer covers 3880/9409 = 41%)

**Measured (2026-11-25 02:3x, baseline arm)**

| quantity | value |
|---|---|
| criteria the judge actually scored (`result['result']['scores'][dim][criterion]`) | **9409** (info_recall 6983 / analysis 1680 / presentation 746) over 132 tasks |
| rows in `_analysis/results/criterion_layer_baseline.json` | **3880** (2927 / 627 / 326) = **41.2 %** of scored criteria |
| authoritative rubric criteria in `$BT/tasks_and_rubrics.jsonl` | 9407 (consistency check on the above) |
| handoff candidates (598, from the numeric census) that exist in the layer artifact | **113 (18.9 %)** |

**Why this matters.** The three "fixable" headroom numbers published in §4e/§4g/§7v/§7x are drawn from **three different populations**:

1. *compliance cell* 346 = subset of the **layer artifact** (score 0, prose carrier, value in own notes) => its +0.0892 is an upper bound **inside the 3880 span-bearing criteria only**;
2. *notes-handoff cell* 236-598 = from the **numeric census** (needs a distinctive number in the criterion; 3092 missed numeric criteria of 9409);
3. *layout/container family* 53 = again a subset of the **layer artifact**.

They must not be added (they overlap in an undefined way), and **each is a lower bound on the whole-rubric effect** whenever its mechanism is not exclusive to span-bearing or numeric criteria - note-writing drops table rows generally, so the 59 % of criteria the layer instrument never looks at are plausibly affected too.

**Void numbers.** The intersection I attempted in §61 (`overlap 11/38`, `42/139`) came from a join with **429 unresolved rows** and is not usable. It is reported here only as a negative example.

**Reproduce**

```bash
BT="$B/DeepResearch Bench II/DeepResearch-Bench-II"; PY=$B/ms-agent/venv/bin/python
cd "$BT"
"$PY" - <<'EOF'
import json, collections
res = [json.loads(l) for l in open("result_ms_deepresearch_v2_baseline.jsonl", encoding="utf-8")]
tot = collections.Counter()
for r in res:
    for dim, cells in ((r.get("result") or {}).get("scores") or {}).items():
        tot[dim] += len(cells)
print("scored criteria:", dict(tot), sum(tot.values()))          # 9409
L = json.load(open("$B/_analysis/results/criterion_layer_baseline.json", encoding="utf-8"))["rows"]
print("layer rows:", len(L), collections.Counter(r["dim"] for r in L))
EOF
```

**Trap that fired while measuring this (n+1st instance).** My first coverage check asked each probe row for a `criterion` key - probe rows do **not** store the criterion text - so it returned `0 / 598` and looked like a finding ("the layer artifact contains none of the candidates"). Only mapping the claim back through the census to recover the criterion text gave the real number (113). **Rule: before interpreting any zero, prove the accessor can return non-zero on the same input.**

## §63. A single-population rubric-loss ledger - the cells are finally disjoint and additive

Motivation: every "portable upper bound" published before this section came from a
different, partial universe (layer instrument 3880 of 9409 scored criteria = 41.2 %;
numeric census = number-bearing criteria only; compliance cell = span + prose carrier).
Two attempts to intersect the stored artifacts failed (429/598 unresolved rows), so the
bounds could not be added and several of them were floors mislabelled as ceilings.

Fix: `_analysis/rubric_loss_ledger.py` re-derives everything in ONE pass over the FULL
scored population, so the cells are disjoint by construction and their numerators add.
The script asserts `zero == report + notes_only + bodies_only + nowhere` and aborts if the
partition is not exhaustive.

Reproduce:

    cd "$BT"
    "$PY" "$B/_analysis/rubric_loss_ledger.py" \
      --runs "$B/ms-agent/ms-agent/eval/dr_bench/results/runs_baseline/ms_deepresearch_v2_baseline" \
      --result result_ms_deepresearch_v2_baseline.jsonl \
      --tasks tasks_and_rubrics.jsonl --label baseline \
      --json "$B/_analysis/results/rubric_loss_ledger_baseline.json"

baseline, 2026-11-25 (scored = 9415 criteria; 1 criterion = +0.00011 pooled):

    earned(score 1) 3922 (41.7%)   zero(score 0) 5493 (58.3%)
      = report 4395 + notes_only 341 + bodies_only 282 + nowhere 475

    report       4395  46.7% of all   80.0% of zero  <= +0.4668
    notes_only    341   3.6% of all    6.2% of zero  <= +0.0362
    bodies_only   282   3.0% of all    5.1% of zero  <= +0.0300
    nowhere       475   5.0% of all    8.6% of zero  <= +0.0505
      (nowhere net of token-less criteria: 258, +0.0274)

    [analysis]      zero 980  (report 893 / notes 18 / bodies 53 / nowhere 16)
    [info_recall]   zero 4382 (report 3381 / notes 313 / bodies 229 / nowhere 459)
    [presentation]  zero 131  (report 121 / notes 10 / bodies 0 / nowhere 0)

Cell meanings (the deepest level that contains a distinctive token of the criterion):

  * report      - the value/term is already IN the final report and the criterion still
                  scored 0: an assertion / wording / granularity loss, not an acquisition
                  loss. This is the largest family (80.0 % of all zeros) and it is exactly
                  why the writing-side arms (r5/r6) were the right place to aim.
  * notes_only  - persisted in the agent's own notes, never reached the report: the
                  compliance family. Its size (341) reproduces the independently measured
                  compliance cell (346) within 1.5 %.
  * bodies_only - fetched but never persisted into notes: the notes-handoff family. It sits
                  inside the 236-598 band the numeric probe gave.
  * nowhere     - not in any of the arm's own artifacts: retrieval loss. 217 of the 475 are
                  criteria with NO distinctive token (forced into this cell by construction),
                  so the lexical retrieval cell is 258.

Two declared limits: (1) `per = 1/9415` is pooled, while the official metric is the
per-task macro average - quote the cell as a population share, not as points of macro;
(2) the token test is LEXICAL - presence means "the writer could have had this value",
absence is strong evidence of a handoff/retrieval loss.

Additivity: on this one denominator the two acquisition-side cells add up to
341 + 282 = 623 criteria = +0.0662 pooled, and the retrieval cell is 258 = +0.0274. Those
are the only additive "fixable" numbers in this project.

### §63 replication - the same ledger on a second, independent 132-task arm

p0_v2_20 is a different prompt line, a different run, different reports (judged at
chunk_size 25; only its cell SHARES are comparable, never its official total). Same
instrument, same 9415 scored criteria:

    cell            baseline            p0_v2_20
    earned          3922 (41.7%)        3842 (40.8%)
    zero            5493 (58.3%)        5573 (59.2%)
    report          4395  80.0% of zero 4452  79.9% of zero
    notes_only       341   6.2%          340   6.1%
    bodies_only      282   5.1%          337   6.0%
    nowhere (net)    258   4.7%          205   3.7%
    no-token         464 (247 earned)    464 (225 earned)

Reproduce:

    cd "$BT"
    "$PY" "$B/_analysis/rubric_loss_ledger.py" \
      --runs "$RES/runs_p0_v2_20/ms_deepresearch_v2_p0_v2" \
      --result result_ms_deepresearch_v2_p0_v2_20.jsonl \
      --tasks tasks_and_rubrics.jsonl --label p0_v2_20 \
      --json "$B/_analysis/results/rubric_loss_ledger_p0v2_20.json"

What replicates and what does not:

  * The dominant cell replicates to within 0.1 pp (report = 80.0 % vs 79.9 % of all
    zeros). "Four fifths of the lost criteria have their value already in the report" is a
    property of this benchmark + task family, not of one prompt.
  * All four cell shares stay inside 1 pp of each other, and the two acquisition cells
    (notes_only + bodies_only) are 623 vs 677 criteria (+0.0662 vs +0.0720 pooled).
  * What moves is the split INSIDE the retrieval side: p0 has more bodies_only (337 vs 282)
    and less nowhere (205 vs 258) in info_recall (298 vs 229 / 427 vs 459). Interpretation:
    total loss is stable, its internal allocation drifts with the arm - which is exactly
    why the fixable-headroom figure must be quoted per arm and not treated as a constant.

## §64. Bucket the whole zero population by the judge's own reason — only 0.6 % of zeros are wrong values

The `report` cell of the ledger (§63) is 80 % of all zeros, i.e. the value *is* in the final
report and the criterion is still scored 0. "In the report" is not an instruction, so the next
question is what the judge objected to. The benchmark hands us that per criterion: each scored
entry carries a `reason` string. Bucket those strings over the WHOLE population.

Reproduce (baseline):

    cd "$BT"
    "$PY" "$B/_analysis/rubric_loss_ledger.py" \
      --runs "$RES/runs_baseline/ms_deepresearch_v2_baseline" \
      --result result_ms_deepresearch_v2_baseline.jsonl --tasks tasks_and_rubrics.jsonl \
      --label baseline --dump-rows "$B/_analysis/results/ledger_baseline_rows.tsv"
    "$PY" "$B/_analysis/report_cell_reasons.py" \
      --ledger-rows "$B/_analysis/results/ledger_baseline_rows.tsv" \
      --result result_ms_deepresearch_v2_baseline.jsonl --label baseline --cell report --examples 4

`--dump-rows` exists because the first version could only join against `criterion_layer_*.json`,
which covers 3880 of 9407 criteria (41.2 %, §62) and is biased toward criteria with an
extractable span (report-cell zeros 819/3880 = 21.1 % there vs 4395/9415 = 46.7 % in the ledger).

| bucket | baseline (n=4334) | p0_v2_20 (n=4401) |
|---|---|---|
| not_stated | 2022 (46.7 %) | 1746 (39.7 %) |
| other | 787 (18.2 %) | 1089 (24.7 %) |
| has_related_no_assertion | 707 (16.3 %) | 714 (16.2 %) |
| format | 665 (15.3 %) | 663 (15.1 %) |
| citation | 123 (2.8 %) | 158 (3.6 %) |
| **value_wrong** | **28 (0.6 %)** | **22 (0.5 %)** |
| mention_only | 2 (0.0 %) | 9 (0.2 %) |

Per dimension (baseline): `analysis n=874` (not_stated 276, has_related 256, other 239,
format 78); `info_recall n=3350` (1731, 540, 521, 441); `presentation n=110` (format 47,
other 27, not_stated 15, has_related 10).

Score-value reconciliation: the ledger counts `score in {0, -1}` as zero, while the bucket
instrument takes `score == 0` only. In the baseline dump the score column is `-1: 71`,
`0: 5422`; 61 of the `-1` rows fall in the report cell, which is exactly 4395 - 4334. Quote
the convention whenever you cite these numbers.

Two limits, declared: `other` is whatever did not match the ordered greedy patterns, so its
share moves with judge wording (18.2 % -> 24.7 % between arms) and is NOT arm-comparable; and
the buckets describe the *report* cell only, so they say nothing about the retrieval cells.

## §65. "An error row is not a judgement" — the resume key that locked six tasks out forever

The pf arm finished all six tasks and had a judged file with **six rows and zero
usable ones**: six `{"error": "batch 1 failed after 10 retries"}` rows left by the
endpoint-contention incident. `final_arms.sh` did the right thing —

```
[final 03:11:11] pf: judging 6 idx (usable so far: 0)
```

— and `judge_resume.sh` answered:

```
[resume] result_ms_deepresearch_v2_pf.jsonl already holds: 1 2 34 42 94 116
[resume] nothing to do
```

The resume key took "this idx appears in the output file" to mean "this idx is
done". The file held six *failures*, so every future resume would skip exactly
the six items that needed re-judging. The failure was self-sealing.

Fix (both places in `_analysis/judge_resume.sh` — the `already holds` set and the
final `now holds` counter):

```python
if isinstance(o, dict) and o.get('idx') is not None:
    r = o.get('result')
    if isinstance(r, dict) and r.get('error'):
        continue        # an error row is NOT a judgement: this idx must be re-judged
    s.add(int(o['idx']))
```

Verify before re-running — a dry run must now say `<nothing>` for the same file:

```bash
cd "$BT"
DRY_RUN=1 MAX_SLICES=0 bash "$B/_analysis/judge_resume.sh" \
  "$BT/report_ms_deepresearch_v2_pf/ms_deepresearch_v2_pf" \
  result_ms_deepresearch_v2_pf.jsonl 6 1
# [resume] result_ms_deepresearch_v2_pf.jsonl already holds: <nothing>
# [resume] to judge: 6 idx (slice=6 workers=1)
```

Two rules fall out of this, and both generalize to any long benchmark run:

1. **A resume/idempotency key must be validity-aware.** "Present in the output"
   is not "completed". Every unit of work needs a success predicate, and a failed
   unit must stay in the to-do set — otherwise a transient failure is promoted to
   a permanent one, silently.
2. **A second gate hid behind the first.** With pf fixed, the other three arms
   were still skipped, for a different reason: `no report dir yet`. Their raw
   `raw_data/ms_deepresearch_v2_<arm>.jsonl` were complete (6/6, 6/6, 5/6) but the
   conversion to judge input had never been run, because `score_arm.sh` bundles
   `convert_dr_output.py` and the judge in one script and we only ever wanted the
   judge half. Recovered with exactly the conversion step from `score_arm.sh:37-43`:

```bash
cd "$BT"
for a in ms_deepresearch_v2_r6 ms_deepresearch_v2_base6c ms_deepresearch_v2_base6a; do
  mkdir -p "report_${a}/${a}"
  "$PY" convert_dr_output.py --input "$RES/raw_data/${a}.jsonl" \
    --tasks tasks_and_rubrics.jsonl --output_dir "report_${a}/${a}"
done
# converted=6 / converted=6 / converted=5
```

### Priority under a global lock

One judge at a time is the correct policy (concurrent judges are what produced the
six error rows), but it makes *ordering* a real decision. At 03:11 the queue held:

| job | rows | wall time at 1.3 min/row |
|---|---|---|
| cs8b (p0 chunk-8 protocol, resumed) | 101 remaining | ~7 h |
| pf / base6c / base6a / r6 verdicts | 23 | ~30 min |

The verdicts are the deliverable; the protocol reproduction is a robustness check.
So the long job was stopped (`pkill -f 'judge_resume[.]sh'`, `pkill -f
'run_evaluation[.]py'`, and the watchdog paused) to free the lock, and the short
job was run first. cs8b lost only its in-flight slice and kept all 31 judged rows
(zero errors), because slice-wise append is what makes the loss bounded.

### Corrected verdict rows

`_analysis/results/arm_verdicts.json` (all `within noise`; `pf vs base6a` and
`r6 vs base6c` still `SKIP` pending this judging round):

```
r1             n=14  +0.0167   r1_full  n=15  +0.0174   r1b   n=12  +0.0050
r2b            n=12  +0.0198   r3       n=6   +0.0188   r5    n=6   +0.0171
p0_v2_20       n=132 -0.0054   p0_v2_20_cs8  n=7 -0.0234 (125 error rows dropped)
p0_v2_20_cs8b  n=31  0.4446 -> 0.4095  delta -0.0351  CI [-0.0825, +0.0062]  p=0.0872
```

**Read the last two rows together.** The same arm, judged under two different
`--chunk_size` settings, moves from **-0.0054** (chunk 25) to **-0.0351**
(chunk 8) — a 6x change in the point estimate, neither significant, on n=132 vs
n=31. Changing the judging protocol is not a cosmetic change; it is exactly why
the two shipped numbers (0.4223 vs 0.4170) must never be differenced without
saying which protocol produced each.

> **Superseded on the size of the shift (2026-11-26, §77).** The "6x change" above was read off
> n=31 under chunk-8. With the full 132-idx chunk-8 re-judge, `p0_v2_20_cs8b vs baseline` is
> **−0.0119** [−0.0295, +0.0045] (within noise): the magnitude at n=31 was small-n noise. But the
> matched re-judge of the *baseline* reports at the same protocol (`baseline_cs8 vs baseline`,
> n=132) is **−0.0123** [−0.0202, −0.0047] (signed-but-below-floor) and `p0_v2_20_cs8b vs
> baseline_cs8` is **+0.0004** (within noise) — so the −0.0119 is the *protocol*, not this arm.

## §66. A completion predicate that a previous run already satisfied fires immediately

Two waiting bugs in one night, same family as §65 (an error row counted as a judgement) and the
`pgrep` self-match: the *predicate* was satisfied by something other than the event being waited for.

1. **Stale `done` in a shared log.** A watcher waited on `grep -q 'done$' _pilot/final_arms.log` and
   "completed" after **1 minute**, because the 03:11:13 run - the one that skipped every arm - had
   already written `done` into that same append-only log. The watcher then printed a verdict table
   computed from 3 judged rows and looked like a finding. Fix: wait on **per-arm success counts**, and
   anchor on the arm that is judged *last* (here `ok_rows(result_ms_deepresearch_v2_r6.jsonl) >= 6`),
   never on a line in a shared log.

2. **A background job is not a way around the execution cap.** Launching the same poller with
   `run_in_background: true` did not help: it was killed at 600000 ms exactly like the foreground call.
   Long waits must be **cut into bounded polls** (each under the cap), with the predicate re-evaluated
   every time. Corollary for the report: progress prints (`pf=6 base6c=0 base6a=0 r6=0`) are the useful
   artifact; the "completion" of a watcher is not evidence of anything.

Reproduce the safe predicate:

```bash
okrows() { "$PY" -c 'import json,sys,os
p=sys.argv[1]; ok=0
if os.path.exists(p):
    for l in open(p,encoding="utf-8"):
        l=l.strip()
        if not l: continue
        r=json.loads(l).get("result")
        if not (isinstance(r,dict) and r.get("error")): ok+=1
print(ok)' "$1"; }
# the last-judged arm is r6; wait until it is complete, then read the verdicts
while [ "$(okrows result_ms_deepresearch_v2_r6.jsonl)" -lt 6 ]; do sleep 60; done
"$PY" "$B/_analysis/arm_verdicts.py" --json "$B/_analysis/results/arm_verdicts.json" | tail -32
```

**Rule:** every wait must name the event it is waiting for in terms of *success*, not in terms of a
side effect ("a line appeared", "a process name matched", "the file exists") - all three have already
lied once in this project.

## §67. The slice directories are per-arm, the slice logs are not

`_analysis/judge_resume.sh` builds an arm-specific work directory but a shared log path:

```bash
WORK="$BT/_judge_slices"
d="$WORK/${MODEL}__s${slice_no}"     # per (arm, slice)  -> safe
log="$WORK/s${slice_no}.log"          # per slice only    -> REUSED by every arm
```

Consequence: after `pf` finished its slice 2, `s2.log` was overwritten by `base6c`'s slice 2, and the
only remaining evidence of what `pf` did in that slice is the line `[slice 2] appended N of M idx` in
`_pilot/final_arms.log`. Two practical rules:

1. When diagnosing a running judge, read the **process command line** (it carries `--pdf_dir` and
   `--out_jsonl`, hence the arm) before trusting `sN.log`'s content - the log tells you *a* slice is
   moving, not *which arm's* slice.
2. If per-arm slice logs are ever needed for an audit, copy `s${n}.log` into the arm's own work
   directory at slice completion (the driver keeps `d` around, so this is a one-line change).

Same family as §66: the artifact is shared, the reader assumes it is private.

## §68. Pricing the truncation fix: `base6c vs baseline` on the matched 6-task subset

The bundle/truncation fix (`SELF_MANAGED_OUTPUT` + `_bound_bundle_payload`) landed on **every** tree at
11-19 16:40, while the `baseline` arm was produced on 11-18 11:04-11:37. So the `baseline` numbers we
have been quoting do **not** contain the fix, and every other arm's delta silently bundles it in. The
`ms-agent-bf` tree (non-prompt changes only) is the only clean reference; `base6c` is that tree run on
the same 6-task compliance subset as the other small arms.

```
base6c  vs baseline   n=6   0.3704 -> 0.2875   delta -0.0829   CI [-0.2133, +0.0000]   W/L/T 2/4/0   p=0.6875   within noise
```

Reading it honestly:

* **Not significant, and underpowered.** n=6 with a per-task judge sd of 0.028 cannot resolve an effect
  of this size; the CI spans "no effect" to "a large loss". It is **not** evidence that the fix hurt.
* **It is evidence that the fix did not produce a visible gain** on this subset - the point estimate is
  negative and the fix lost 4 of 6 paired tasks.
* The subset is not random: these are the compliance-cell-heavy tasks. A fix that only rescues a payload
  which matters on some tasks can easily be neutral-to-negative on a hand-picked 6.
* Consequence for the write-up: the fix stays in the "mechanism proven, score causality unproven"
  column (§49/§50), and any claim of the form "arm X beat baseline by Y" must state that Y contains the
  fix unless X was compared against `base6c`/`base6a`.

Reproduce:

```bash
cd "$BT"
"$PY" "$B/_analysis/arm_verdicts.py" --json "$B/_analysis/results/arm_verdicts.json" | grep -E 'base6c|base6a'
```

## §69. The priced arms - what each intervention was actually worth

Every number below is a **paired per-task macro delta** against the stated reference, error rows dropped,
bootstrap CI from `_analysis/arm_verdicts.py`. `within noise` is not a figure of speech: it means the CI
contains 0 and the arm cannot be distinguished from its reference at its sample size.

| arm | what it changes | reference | n | delta | CI | W/L/T | verdict |
|---|---|---|---|---|---|---|---|
| `p0_v2_20` | an earlier prompt rewrite (shipped in the repo history) | baseline | 132 | -0.0054 | [-0.022, +0.011] | - | within noise |
| `p0_v2_20_cs8b` | same reports, chunk-8 judge protocol | baseline | 132 | -0.0119 | [-0.0295, +0.0045] | 53/70/9 | within noise |
| `r1_full` | enumeration prompts + `claim_checklist` + workflow guard | baseline | 15 | +0.0174 | - | 8/5/1 | within noise |
| `r1b` | + enumeration sweep in the searcher | baseline | 12 | +0.0050 | - | - | within noise |
| `r2b` | + name extraction (`_extract_names`) | baseline | 12 | +0.0198 | - | - | within noise |
| `r3` | + name-complete querying | baseline | 6 | +0.0188 | - | - | within noise |
| `r5` | + deterministic assertion worklist | baseline | 6 | +0.0171 | - | - | within noise |
| `pf` | **r1b + rule 8 (documented-public-value fallback)** | **base6a** | 6 | **-0.0186** | [-0.0717, +0.0213] | 3/3/0 | within noise |
| `r6` | r5's extractor extended to prose sentences | `base6c` | 6 | +0.0616 | [+0.0068, +0.1502] | 4/0/2 | SIGNED — **but the reference arm itself ran low, §73** |
| `base6a` | **the truncation fix alone** (bf tree) | baseline | 6 | -0.0085 | [-0.0405, +0.0239] | 3/3/0 | within noise |
| `base6c` | **the truncation fix alone** (bf tree, other subset) | baseline | 6 | -0.0829 | [-0.2100, -0.0002] | 2/4/0 | SIGNED (negative) |

Three rules that this table forces on any write-up:

1. **The truncation fix is inside every arm except `base6c`/`base6a`.** It landed on every tree at
   11-19 16:40 while `baseline` was produced on 11-18. So "arm X vs baseline" is *intervention + fix*.
   `base6a`/`base6c` price the fix alone: -0.009 (n=6) and -0.083 (n=6), i.e. **neutral to possibly
   negative, never a demonstrated gain**, and always inside noise.
2. **Small-n arms cannot resolve the effects we care about.** With a per-criterion granularity of
   +0.00026 and a per-task judge sd of 0.028, a 6-task arm's CI is roughly +/-0.09; the smallest
   defensible claim from n=6 is "no visible movement".
3. **The two shipped totals must never be subtracted casually.** The same arm scores -0.0054 under the
   chunk-25 protocol (n=132) and -0.0119 under chunk-8 (n=132); the protocol is part of the number. The
   completed re-judge (§77) sizes it: re-judging the *baseline* reports at chunk-8 is **-0.0123**
   [-0.0202, -0.0047] (signed-but-below-floor) and the protocol-matched arm is **+0.0004** (within
   noise) - so the -0.0119 is the protocol, not the arm, and the "6x" gap at n=31 was small-n noise
   on top of it.

## §70. The one signed result: the prose-aware assertion worklist (`r6 vs base6c`)

> **Superseded by §73 (2026-11-25).** `base6c` — the reference arm of this pair — itself ran
> `−0.0829` below `baseline` (CI excluding zero), and the single-variable control `r6 vs r5` is
> `−0.0383`. Read this section as "r6 versus a low reference", not as the extractor's own effect.
> Re-running `_analysis/arm_verdicts.py --boot 4000` gives CI `[+0.0068, +0.1502]`.

```
r6  vs base6c  n=6   0.2875 -> 0.3491   delta +0.0616   CI [+0.0068, +0.1524]   W/L/T 4/0/2   p=0.1250   SIGNED
r6  vs baseline n=6  0.3704 -> 0.3491   delta -0.0213   CI [-0.0673, +0.0185]   W/L/T 3/3/0   p=1.0000   within noise
```

`r6` is the single-variable successor of `r5`: the deterministic `report_tool.get_assertion_worklist`
already existed in `r5`, but its extractor only read **bullet lines**, so on six compliance-subset tasks
every worklist hit its `max_facts=120` cap while the prose sentences that carry the required claims were
never listed. `r6` replaces the extractor with `build_assertion_worklist(notes_dir, max_facts=400,
per_note_max_claims=40, max_chars=300, char_budget=30000)` plus `_sentences_in`, i.e. **the worklist now
reads prose**. The only file that differs between the two trees is `tools/report_tool.py`.

This is the **first and only arm in the project whose CI excludes zero**, and the first to clear the
pre-registered 0.023 floor. Honest caveats, all of which belong beside the number:

* **n=6.** Four wins, zero losses and two ties is the strongest ordering six paired tasks can produce,
  and the exact sign test still only reaches p=0.125. The CI is wide: [+0.007, +0.153].
* **The reference is `base6c`, whose own point estimate vs `baseline` is -0.083 (n=6, within noise).**
  Pairing removes per-task difficulty but not the chance that this 6-task compliance subset is simply
  favourable to a change of this kind. A confirmation arm on a second subset is the obvious next test
  (and is what `base6a`/`pf` did for the honesty rule).
* **It is a *tool* change, not a prompt change.** Every prompt-level intervention in this project is null
  (see §69); the one that signed is the one that changed *what the writer is handed*, deterministically.
* `r6 vs baseline` is *not* the right comparison and it is within noise (-0.0213): it mixes the extractor
  change with the truncation fix and the different prompts of the `baseline` tree.

**Transferable reading:** if a worklist/checklist mechanism exists but its extractor reads structure
(bullets, headers) while the evidence is prose, fixing the extractor is a measurable, cheap,
deterministic intervention - and it moves the *assertion* step of the pipeline, which is where 80 % of
zero-scored criteria live (§63). Check the extractor's recall before you touch the prompt.

#### §70 addendum — what the reason buckets say about the +0.0616 (mechanism check)

Same instrument as §64, run on the two 6-task arms (`report_cell_reasons.py --ledger-rows
_analysis/results/ledger_<arm>_rows.tsv --result result_ms_deepresearch_v2_<arm>.jsonl`).
NOTE: in `--ledger-rows` mode `--result` is still REQUIRED — the buckets are parsed out of the
judge's `reason` text; the TSV only supplies `idx/dim/criterion/layer/score`. Running without it
dies on `error: the following arguments are required: --result` (this cost one silent round).

| bucket | r6 (zeros 240) | base6c (zeros 278) |
|---|---|---|
| not_stated | 113 (47.1%) | 126 (45.3%) |
| format | 44 (18.3%) | 59 (21.2%) |
| other | 42 (17.5%) | 60 (21.6%) |
| has_related_no_assertion | 36 (15.0%) | 30 (10.8%) |
| citation | 5 (2.1%) | 3 (1.1%) |
| value_wrong | 0 | 0 |

Ledger totals for the same runs: r6 `earned 185/516 (35.9%)`, `zero 331 = report 242 + notes_only 21
+ bodies_only 29 + nowhere 39`; base6c `earned 151/516 (29.3%)`, `zero 365 = report 281 + notes_only
18 + bodies_only 24 + nowhere 42`. `container-borne zeros` (table/figure content judged 0): r6 15
(33.3% of their spans in notes) vs base6c 19 (63.2%). Modeled assertion list length (median, from
`worklist_coverage.py`): r6 2329 lines vs base6c 758.

Read: r6 wins by having fewer zero-scored criteria in EVERY bucket (-38 report-cell zeros, +34 earned),
NOT by converting one failure mode into another — `not_stated` keeps roughly the same share (47.1% vs
45.3%). The one bucket whose share rises is `has_related_no_assertion` (15.0% vs 10.8%): a 3x longer
prose list makes the writer include adjacent material without asserting the required proposition.
That is the mechanism's own side effect, and it is the thing to fix next (rank the worklist by
distance to the requirement instead of by note order). n=6, so treat the ordering as a hypothesis,
not a finding.

### §70 addendum 2. Where the +0.0616 actually came from: the assertion layer, not retrieval

`_analysis/arm_transition.py` joins two arms' `--dump-rows` ledgers on
`(idx, dim, criterion)` and asks, for every criterion one arm earned and the other did not,
**which cell the other arm had the material in**.  Reproduce:

```
cd "$B"
"$PY" _analysis/arm_transition.py \
  --a base6c=_analysis/results/ledger_base6c_rows.tsv \
  --b r6=_analysis/results/ledger_r6_rows.tsv \
  --json _analysis/results/transition_r6_vs_base6c.json
```

Result (compliance6 subset; 399 criteria were zero in at least one arm):

| transition | criteria | where the failing arm had the material |
|---|---|---|
| base6c 0 -> r6 1 (r6 gained) | **68** | **report 59 (86.8%)**, notes_only 2 (2.9%), nowhere 7 (10.3%) |
| base6c 1 -> r6 0 (r6 lost) | 34 | report 27 (79.4%), nowhere 7 (20.6%) |
| 0 -> 0 | 297 | -- |
| net | **+34** | = the +6.6pp of the subset, and the paired macro +0.0616 |

Per dimension: `info_recall n=331 gained 48 / lost 23` (gained_from: report 39, notes_only 2,
nowhere 7); `analysis n=54 gained 10 / lost 10` (all 10 from report);
`presentation n=14 gained 10 / lost 1` (all from report).

**Reading.** 86.8% of what r6 newly earned was already sitting in *base6c's own final report* --
the reference arm had retrieved it, persisted it, and written it down, and the judge still scored
it zero because the required proposition was never asserted. r6 did not fetch more; the prose-aware
worklist made the writer assert what it already had. The 34 criteria r6 lost were also mostly
report-cell, i.e. this is a re-ordering of *which* propositions get stated, not an information
gain or loss. Only 7/68 gained criteria were retrieval-side (`nowhere`), which is the same order of
magnitude as the entire retrieval-side headroom measured earlier (+0.0274).

**Consequence for anyone porting this.** If your agent already searches well and your losses look
like "the report discusses it but does not state the required proposition", more retrieval is the
wrong purchase; make the assertion step explicit and enumerate the required propositions from the
evidence you already have. This is the mechanism behind §9 item 1 and the reason every
retrieval-side intervention in this project (fan-out, fact coverage, report length, notes volume)
measured null.

**Instrument trap (again).** The first run of `arm_transition.py` printed a 0/0-only contingency
table -- because `--dump-rows` writes **only zero-scored criteria**, so a naive join sees nothing
but zeros and reports "nothing moved". The fix is a zeros-only semantics: membership in the dump
means zero, absence means earned (`--full` opts out for whole-population dumps). A transition table
built from failure-only dumps reads as an empty result unless the accessor is written for it.

## §71. The deliverable's own numbers get an audit script, or they are folklore

`_analysis/audit_summary_claims.py` re-derives every number quoted in
`_analysis/TRANSFERABLE_SUMMARY.md` from the artifacts and compares it with what
the document says. Result on the current artifacts:

```
$ cd "$B" && python3 _analysis/audit_summary_claims.py
85/85 claims reproduced from artifacts
all quoted numbers reproduce exactly
```

What it re-derives (artifact -> claim):
  * loss map, both arms: `results/rubric_loss_ledger_{baseline,p0v2_20}.json`
    (total_scored 9415; earned 3922 / 3842; report 4395 / 4452; notes_only 341 /
    340; bodies_only 282 / 337; nowhere raw 475 / 444 and net of uncountable
    tokens 258 / 205; report share of zeros 80.0 / 79.9 %)
  * reason buckets inside the report cell, both arms: ledger TSVs
    `results/ledger_{baseline,p0v2_20}_rows.tsv` joined to the judge reasons via
    `report_cell_reasons.load_judge` + `bucket_of` (zeros 4334 / 4401;
    not_stated 2022 / 1746; has_related 707 / 714; format 665 / 663;
    citation 123 / 158; value_wrong 28 / 22; and the three quoted shares)
  * eight verdict rows including n, delta, both CI ends and the verdict string
    (r6 vs base6c +0.0616 SIGNED is among them), plus the 0.023 floor
  * the causal-layer claim: `arm_transition` over the two TSVs (399 criteria
    compared, 68 gained / 34 lost, 59 of the gains already in the reference arm's
    own report = 86.8 %)

Two bugs it caught in itself, both worth keeping:

  1. `exp[key]` KeyError — I keyed the expected dict on the short bucket name
     (`has_related`) and looked it up with the long one
     (`has_related_no_assertion`). Cheap here; in a silent context it would have
     dropped the bucket instead of stopping.
  2. `arm_transition.breakdown(pairs)` takes an **iterable of layer strings**, not
     of `(a_layer, b_layer)` tuples. Handing it tuples makes `Counter` count
     tuples, every lookup miss, and the table print all zeros -- which looks
     exactly like "no signal", i.e. the same failure family as the zeros-only
     dump join (b463) and the `[ -s "$result" ]` check (b440). **An audit script
     is an instrument too: a silent zero from it is a bug report, not a
     finding.**

Rule: a deliverable that quotes numbers must ship with the command that
re-derives them. Hard-code the expected values from the document, treat the
artifacts as truth, and fix the document (never the expectation) on mismatch.

---

## §72. The signed win is a dimension effect: it buys info_recall, not analysis

> **Superseded by §73 (2026-11-25).** The decomposition below describes `r6 vs base6c` — the whole
> R1–R2 package against a reference arm that is itself low — so the dimension split tells you
> *where the difference lands*, not what the prose-aware extractor bought. Its own effect is the
> single-variable pair `r6 vs r5 = −0.0383`.

`_analysis/arm_transition.py` prints a per-dimension table alongside the cell table. Rerun
from `$B` (both ledgers are the zeros-only dumps for the *same six tasks*: `ledger_base6c_rows.tsv` holds **365** rows, `ledger_r6_rows.tsv` holds **331**, and **399 is their union** — the arms zero different criteria, so only **297** rows are zero in both, 68 are zero in base6c only (= the gains) and 34 in r6 only (= the losses); `arm_transition`'s `shared criteria: 399` line is mislabelled):

    "$PY" _analysis/arm_transition.py \
      --a base6c=_analysis/results/ledger_base6c_rows.tsv \
      --b r6=_analysis/results/ledger_r6_rows.tsv

| dim | n | gained | lost | net | cells the *failing* arm had the material in |
|---|---|---|---|---|---|
| info_recall | 331 | 48 | 23 | **+25** | report 39, notes_only 2, nowhere 7 |
| analysis | 54 | 10 | 10 | **0** | report 10 |
| presentation | 14 | 10 | 1 | **+9** | report 10 |

The whole **+0.0616-pp SIGNED** effect is carried by `info_recall` (net +25 criteria, i.e.
+0.0065 of the macro total); `analysis` nets **exactly zero**. Only 3 of the 68 gained
criteria contain a digit, so what r6 bought is *prose propositions actually stated*, not
numbers recovered and not deeper analysis — which is exactly what the report-cell bucket
split predicts (`not_stated` 2026/1746 being the largest fixable bucket).

**Trap found while reconciling 67 vs 68 — the ledger TSV `sc` column can be `-1`.**
`('47', 'presentation', '全文语言流畅，逻辑清晰，没有使用含糊不清的表述。')` is stored as
`('report', -1)` in `ledger_base6c_rows.tsv`: the judge marked it *wrong/misleading*, not
merely unearned. An ad-hoc filter written `sc == 0` silently drops that row and reports
**67 gained / 58 in-report** instead of the module's **68 / 59**. **Filter `sc != 1` (or
`sc <= 0`), never `sc == 0`**, and name the family "not-earned" rather than "zero-scored". The reference ledger stores **3** rows with `sc = -1` (r6's stores 2); exactly **one** of them falls inside the gained set, which is why the `sc == 0` filter costs precisely one criterion (68→67, 59→58) rather than none. Three such rows in a 365-row dump is plenty to corrupt an ad-hoc tally.

## §73. The signed win was a low reference arm — validate the matched reference's own level first

What we reported on the morning of 2026-11-25 and what the 17-pair verdict table says that
evening are different claims.  `r5`, `r6` and `base6c` all ran the **same six tasks**
(`idx [2,22,43,47,68,78]`), and `diff -rq ms-agent-r5 ms-agent-r6` shows the two trees differ
in exactly one file (`projects/deep_research/v2/tools/report_tool.py`).  So:

| pair | n | delta | CI95 | verdict |
|---|---|---|---|---|
| `r6 vs base6c` | 6 | **+0.0616** | [+0.0068, +0.1502] | SIGNED |
| `r5 vs base6c` | 6 | **+0.0999** | [+0.0296, +0.2271] | SIGNED (6/0/0) |
| **`r6 vs r5`** | 6 | **−0.0383** | [−0.0785, −0.0024] | SIGNED (negative) |
| **`base6c vs baseline`** | 6 | **−0.0829** | [−0.2100, −0.0002] | SIGNED (negative) |
| `r5 vs baseline` | 6 | +0.0171 | [−0.0096, +0.0408] | within noise |
| `r6 vs baseline` | 6 | −0.0213 | [−0.0673, +0.0201] | within noise |

`base6c` is the matched reference for both "wins", and it sits **0.0829 below `baseline`** with a
CI that excludes zero.  Any arm compared against it inherits roughly +0.08 for free.  The only
clean single-variable test — the prose-aware extractor, `r6 vs r5` — is **negative**.  Against
`baseline` no arm clears the 0.023 floor.

**The rule.** Before attributing any delta, run the matched reference against a common anchor
(`baseline`) and record *its* level, in the same table as the pair you want to quote.  If the
reference is itself SIGNED away from the anchor, the pair is confounded; either build a
single-variable reference (here: `r5` = `r6` minus one file) or label the confound in the text.
This supersedes the framing of §70 and §72: their decomposition describes `r6 vs base6c`
(package vs low reference) and must not be read as the extractor's own effect.

Reproduce:

```bash
cd "$B" && "$PY" _analysis/arm_verdicts.py --boot 4000 --json _analysis/results/arm_verdicts.json
```

`_analysis/audit_summary_claims.py` now asserts the four decisive pairs *and* fails if the
retraction text disappears from the deliverables (§3c), so the old headline cannot quietly
reappear.

## §74. A judge reason bucket is not a mechanism — read the criteria in the biggest cell

`report`-cell zeros are 80 % of all zero-scored criteria, and the single most common judge reason inside them is
`not_stated` (46.7 % of that cell; 415 of its 1687 criteria on the baseline arm). "The report does not state it" is a
*reason string*, not an explanation: our own lexical test says the criterion's quoted span is often right there in the
report. `_analysis/not_stated_probe.py` prints the material needed to adjudicate the bucket by hand — the criterion text,
the judge's full reason, and every occurrence of the quoted span in the report with its line shape
(`report_cell_reasons.bucket_of` + `mention_context.classify_line`, no new lexical detector). It draws a deterministic
every-k-th sample (`picked[::step][:limit]`) so it cannot silently show only the first N criteria.

```
cd "$B" && "$PY" _analysis/not_stated_probe.py \
  --rows _analysis/results/criterion_layer_baseline.json \
  --reports "$BT/report_baseline/ms_deepresearch_v2_baseline" \
  --bucket not_stated --limit 20 --context 90 \
  --json _analysis/results/not_stated_probe_baseline.json > _analysis/results/not_stated_probe_baseline.txt
```

Universe on the baseline arm: 3880 scored criteria, 1687 of them in the `report` cell, 415 of those with reason bucket
`not_stated`. Reason buckets over all 3880 rows: `not_stated 1220, format 1016, other 970, citation 344,
has_related_no_assertion 308, value_wrong 21, mention_only 1`.

Twenty hand-read criteria (`_analysis/results/not_stated_taxonomy_baseline.json`):

| mechanism | n | share | what it is |
|---|---|---|---|
| `entity_absent` | 7 | 35.0 % | the named entity, study or citation is not in the report at all |
| `attribute_missing` | 6 | 30.0 % | the entity/section is present but the required attribute, link or conclusion is not asserted |
| `enumeration_partial` | 3 | 15.0 % | a required set is partly completed (one member missing) |
| `value_not_computed` | 2 | 10.0 % | the required number was never produced (the report sometimes says the contrasts were not computed) |
| `naming_or_precision` | 2 | 10.0 % | the report states a close variant (other acronym/year, or a hedged judgement where the rubric wants a cell) |

Worked examples, one per mechanism: `40 task16+` names Zhou et al. 2019's *Adversarial WiFi sensing for privacy
preservation of human behaviors* and the report never mentions it; `1 task7` defines 先租后售 as "pay rent, then buy the
property in instalments under pre-set rules" while the criterion asks for "lease first, then sell to the tenant under the
contract"; `92 task35` marks WaterCress as having `Average Runoff Assessment` but WMOST as unknown, so the required
*pair* is not stated; `94 task35+` requires the Lukanga interview-season difference of 53.8 pp / ratio 4.3 and the report
says the inequality contrasts were not computed; `22 task10` discusses `Plan MOVES` where the rubric says `PLAN MOVEA`.

Read this way, **only 10 % of the sampled losses are wording/naming problems**; 35 % are entities that never reached the
text (a coverage/handoff loss, not a writing-style loss); 30 % are entities present with the proposition unstated (the
part a writing-side rule can address); 10 % are the refusal-tax family. This refines rather than contradicts the ledger
claim that 80 % of zero-scored criteria sit in the `report` cell: **the quoted span is often present, while the
criterion's proposition is not.** A lexical co-occurrence test cannot tell those two apart, which is why this bucket must
be read, not instrumented.

`_analysis/audit_summary_claims.py` asserts the five shares above and the two file names, so this table cannot go stale
silently.


## §75. A structural difference can be real and still be below the noise floor - size it before you spend an arm

- **Why**: §37 established that containers (bullets, tables, headings) carry more of the
  delivered-but-zero mass than of the control mass. "More" is not a budget. Before building a tenth
  arm around a formatting rule, convert the gap into the only currency this campaign has: points of
  the macro total.
- **Instrument**: `python _analysis/mention_context.py --runs <runs_dir> --tasks tasks_and_rubrics.jsonl
  --layer report [--idx 1,2,...] [--json OUT]` (§37 has the classifier and the reference values).
  Re-measured 2026-11-25 on the baseline arm; JSON `_analysis/results/mention_context_baseline.json`.
- **Numbers (strongest context in which the span occurs; baseline arm, report layer)**:

  | context | score 0 (assertion gap) | score 1 (control) |
  |---|---|---|
  | prose | 448 (61.2%) | 561 (69.4%) |
  | bullet | 75 (10.2%) | 39 (4.8%) |
  | table | 135 (18.4%) | 98 (12.1%) |
  | heading | 74 (10.1%) | 110 (13.6%) |
  | total | 732 | 808 |

- **Sizing (the step that decides whether to spend)**: container-borne share is
  `(75+135)/732 = 28.7%` in the gap vs `(39+98)/808 = 17.0%` in the control - an excess of
  **11.73 pp**. Applied to the gap population that is `0.1173 * 732 ~ 86 criteria`. At this
  campaign's conversion rate (1 criterion = +0.00026 of the macro total) all 86 flipping to 1 is
  worth **~ +0.0224**, i.e. **below the 0.023 noise floor** - and since the delivered-but-zero mass
  is only 1687 of 9409 judged criteria, the honest ceiling is lower still.
- **Decision**: do not build a formatting arm. Record it as a priced null instead.
- **Rules**: (1) a structural difference is a hypothesis about *where* the assertion went, not
  evidence of recoverable score - price it before it becomes an arm; (2) quote the separation
  (`z = 3.4`, `p ~ 0.0007`) and the ceiling together, never the count alone (§37 rule 1);
  (3) exclude `presentation` from any aggregate claim: its control is *more* container-heavy than
  its gap (heading `76/165 = 46.1%` vs `8/35 = 22.9%`), so a generic "assert every table/heading
  entity in prose" rule would spend budget on the one dimension that is evaluated on formatting.
- **Relation to §37**: the instrument and the reference values are §37's; §75 adds the sizing
  arithmetic (11.73 pp -> ~86 criteria -> +0.0224) and the comparison with the noise floor. What was
  missing was never the census, it was the price.


## §76. A summary is not evidence - verify a file write in the same breath as you report it

- **What happened**: two consecutive status reports claimed that the structural census (§75) had
  been appended to `RUNBOOK_rounds.md` / `TRANSFERABLE_PLAYBOOK.md` / `TRANSFERABLE_OPTIMIZATIONS.md`
  and that the claim audit had reached `262/262`. None of it was true: the files still ended at
  §74 / §7aj / §4p, `audit_mention_context()` did not exist at all, and the real count was
  `227/227`. The narration had recorded an intended write as a completed one.
- **How it surfaced**: the audit's own count arithmetic. `227 = 262 - 33 - 2`, and `-33` is exactly
  the number of checks the missing function would have registered (`-2` was a real edit made in the
  same turn). A number that only reconciles with a term that does not exist is a bug report about
  the instrument, not a result - the same rule as "a zero from your own accessor is a bug report".
- **Verification, run these instead of believing a narration**:
  ```
  grep -n '^## §75\.\|^## 7ak\.\|^### 4q\.' _analysis/RUNBOOK_rounds.md \
      _analysis/TRANSFERABLE_PLAYBOOK.md _analysis/TRANSFERABLE_OPTIMIZATIONS.md
  wc -l _analysis/RUNBOOK_rounds.md _analysis/TRANSFERABLE_PLAYBOOK.md \
      _analysis/TRANSFERABLE_OPTIMIZATIONS.md
  cd _analysis && "$PY" audit_summary_claims.py | tail -2
  ```
  Current truth after the real write: `## §75.` at `RUNBOOK_rounds.md:2949` (2983 lines),
  `## 7ak.` at `TRANSFERABLE_PLAYBOOK.md:2716` (2743 lines), `### 4q.` at
  `TRANSFERABLE_OPTIMIZATIONS.md:928` (943 lines), audit `249/249 claims reproduced from artifacts`.
- **Rules**: (1) a deliverable write is not done until the *same command* prints the new header
  line and the file's line count; (2) re-run the claim audit after every write, because an
  unregistered claim - including the claim "I appended §N" - is invisible to the gate; (3) when a
  gate count moves, explain the delta in terms of registered checks before accepting either number.


## §77. The judging protocol is part of the number - match it before you read a delta

- **What happened**: `p0_v2_20_cs8b` needed a reference judged at its own protocol, so the whole
  132-task baseline report set was re-judged at `--chunk_size 8 --max_workers 1` (the shipped
  baseline was judged at chunk 25). Same reports, same judge code, same endpoint and model
  (`gpt-5.6-terra`); only the chunk size and worker count differ. The re-judge stalled twice - a
  local proxy on `127.0.0.1:7890` was switched off mid-run, leaving 107 `batch N failed after 10
  retries` rows - and was relaunched with the proxy env unset. It closed at 132/132 on 2026-11-26
  00:16 after `idx 106`, the only row that stayed an error through every retry, was re-judged alone.
- **The protocol effect** (`("baseline_cs8","baseline")`, n=132 paired, `--boot 4000`):
  0.4223 -> 0.4100, delta **-0.0123** CI95 [-0.0202, -0.0047], W/L/T 43/64/25, p=0.0527 -
  verdict `signed-but-below-floor`. The interval excludes zero, but the effect is smaller than the
  pre-registered 0.023 floor. The *same arm* lost 1.23 pp purely to the judging protocol.
- **The protocol-matched arm delta** (`("p0_v2_20_cs8b","baseline_cs8")`, n=132): 0.4100 -> 0.4104,
  delta **+0.0004** CI95 [-0.0175, +0.0177], W/L/T 61/63/8, p=0.9285 - `within noise`. Held at one
  protocol, `p0_v2_20` is a null. The previously quoted `p0_v2_20_cs8b vs baseline` **-0.0119**
  [-0.0295, +0.0045] 53/70/9 (within noise) is therefore *the protocol, not the intervention*:
  -0.0123 protocol + +0.0004 arm, and the two deltas add exactly to -0.0119 over the same 132 idx.
  This supersedes the earlier reading of that figure (and of the in-flight -0.0351 at n=31) as
  evidence about the arm. The chunk-25 comparison stays -0.0054.
- **Rules**: (1) an arm's absolute score is a property of *(tree x judging protocol)*; a delta
  computed across two protocols charges the arm for the protocol. Match the protocol, or judge both
  sides at both protocols. (2) A CI that excludes zero is not enough - say whether the effect also
  clears the pre-registered floor; here it does not. (3) When a re-judge is only ever run on one
  side of a comparison, the protocol becomes a confound that no amount of extra tasks removes.
- **Instrument**: `"$B/ms-agent/venv/bin/python" _analysis/arm_verdicts.py --boot 4000
  --only "baseline_cs8,baseline,p0_v2_20_cs8b,p0_v2_20"
  --json _analysis/results/arm_verdicts_protocol.json`, pinned by `audit_protocol()` in
  `_analysis/audit_summary_claims.py`.
- **Also in this round - r6a, a replicating lead, not proof**: r6a is built from the *same tree* as
  r6 (`_analysis/launch_round.sh:37` -> `ms-agent-r6`) and re-run on the disjoint `analysis6`
  subset. `r6a vs base6a` n=6 **+0.0422** [+0.0095, +0.0772] 4/0/2 SIGNED; `r6a vs baseline` n=6
  **+0.0338** [+0.0115, +0.0603] 5/0/1 SIGNED. Its matched reference `base6a` is *clean* (-0.0085
  vs baseline, within noise), so unlike §73's retracted `r6 vs base6c` this is not a low-reference
  artifact. Caveats that must travel with it: at n=6 the MDD is 0.04-0.11; the same tree is
  **-0.0213** vs baseline on `comply6`; and the single-variable extractor test remains `r6 vs r5`
  = **-0.0383** SIGNED negative.
- **Provenance of the anchor** (state it rather than implying a single transport): **25 of the 132
  rows were judged through the local proxy** at `127.0.0.1:7890` and **107 direct**, with the same
  `--chunk_size 8`, the same judge code, and the same endpoint and model (`gpt-5.6-terra`). Only
  the local network path differs. `idx 106` is the 132nd row, re-judged alone.

## §78. A subset SIGNED result that goes null at full set is a null - and a repeatable judge failure is the batch, not the network

- **What was run**: `r7` = `ms-agent-r6` with exactly one functional edit, `projects/deep_research/v2/tools/report_tool.py:338`
  `sentence_fallback: bool = False` - r6's module-level `build_assertion_worklist` kept, its prose/sentence
  fallback claim extractor off (offline check: bullet-only extractor n=1, `PROSE_EXTRACTED=False`,
  `WORKLIST_FN=True`). Launched 2026-11-26 00:36 over all 132 tasks at 6 workers; generation closed 132/132 at
  14:34 (~14 h); judged at the arm protocol (`_analysis/judge_resume.sh` -> `--chunk_size 8 --max_workers 1`),
  closing 2026-11-27 01:40.
- **Results** (`--boot 4000`, n=130 paired; `arm_verdicts.py` dropped the 2 idx that stayed error rows):
  * `("r7","baseline_cs8")` - the protocol-matched test - 0.4092 -> 0.4115, delta **+0.0023** CI95
    [-0.0191, +0.0228], W/L/T 66/55/9, p=0.3634 - `within noise`.
  * `("r7","baseline")` - 0.4214 -> 0.4115, delta **-0.0099** [-0.0310, +0.0101], 61/58/11, p=0.8546 -
    `within noise`.
- **What it settles**: the assertion-worklist mechanism is a null on the full set. The n=6 SIGNED positives it
  came from (`r6 vs base6c` +0.0616, `r5 vs base6c` +0.0999, `r6a vs base6a` +0.0422) do not replicate at
  n=130: the interval is +-2.1 pp around zero against an MDD of about 0.024, so those signs were subset noise,
  not a small effect. Turning off the extension that itself tested -0.0383 did not make the arm positive, so the
  extractor was not masking a win either. r7 and `p0_v2_20_cs8b` are both +0.00x against `baseline_cs8`: neither
  prompt-level arm beats the same-protocol baseline.
- **Rules**: (1) a SIGNED result on a 6-task subset is a lead, not an effect - quote that subset's MDD
  (0.04-0.11 at n=6) in the same sentence and re-run at full n before recommending anything. (2) A null computed
  against a matched-protocol reference is the strongest available form of the statement; it does not need another
  retry, it needs to be reported. (3) State n with every delta: this arm is n=130/132, not "the full set".
- **The two missing rows** (idx 73, 115) failed for a model-output reason, not a network one: `[warn] batch
  attempt N/10 validation failed: rubric_item mismatch or wrong count` plus `direct JSON parse failed for full
  text: Extra data: line 1 column 2867` and `failed to parse JSON from full text after cleaning: Expecting ','
  delimiter: line 1 column 70`. idx 73: 91 rubric items -> 12 batches, dies at batch 2; idx 115 dies at batch
  6/6. Both reproduced the identical failure on three independent runs, so retrying was stopped. (Contrast idx
  41: failed once, then passed on an identical re-run - retry once, then treat a repeat as deterministic and
  disclose it instead of spending more attempts.)
- **Cost**: 132 tasks at 6 workers, roughly 15-16k Tavily credits (meter read 80-165 credits/task, but the
  proxy's accounting was pooled and lagged, so treat it as approximate).
- **Instrument**: `"$B/ms-agent/venv/bin/python" _analysis/arm_verdicts.py --boot 4000` regenerates the main
  `_analysis/results/arm_verdicts.json` (required - `audit_verdicts()` reads that file); add
  `--only "r7,baseline_cs8,baseline,p0_v2_20_cs8b" --json _analysis/results/arm_verdicts_r7.json` for the
  arm-specific bundle. Both r7 pairs are pinned by `audit_verdicts()`.


## §79 The evidence-list family is closed: the reporter asserts a fixed 27% of what it is handed

**What was proposed.** r8 was approved on 2026-11-29 as a single-variable intervention at the
note-writing step: recover the numeric and table content that already sits in a note's
`## Content` into its `## KEY FACTS`, so the reporter's assertion worklist sees it. Rationale:
notes keep provenance but lose shape (26.0% of fetched bodies contain a table vs 1.9% of notes),
and 21.6% of zero-criteria values sit in bodies that never reach a note.

**What was measured instead (offline, zero cost).** `_analysis/r8_offline_check.py` reproduces the
recovery locally and writes `_analysis/results/r8_offline_validation.json` in ~3 minutes:

| worklist variant | char_budget | claims | criteria with numbers covered (all tokens) | any token |
|---|---|---|---|---|
| orig30 - r7 as actually run | 30000 | 21,603 | **73.0%** | 91.8% |
| orig60 - same notes, budget doubled | 60000 | 33,124 | **74.6%** | 92.6% |
| rec30 - the approved r8 recovery | 30000 | 21,431 | **72.3%** | 91.2% |
| tab30 - table rows only | 30000 | - | **72.9%** | 91.7% |

(3,427 of the rubric criteria across `info_recall` + `analysis` carry numbers; "covered" = every
numeric token of the criterion appears somewhere in the task's worklist.)

- The recovery itself is faithful: 8,930 lines added (1,805 of them verbatim table rows) and
  **0** non-verbatim lines after whitespace normalisation - nothing was invented or paraphrased.
- It still makes things WORSE: the worklist is a zero-sum container capped by `char_budget`, so
  the recovered lines displace real claims - **4,769 lost / 4,597 gained = 22.1% of the original
  21,603 claims displaced**, and all-token coverage falls from 73.0% to 72.3%.
- Doubling the budget to 60,000 is the best variant at 74.6%: **+1.6 percentage points (~55 of 3,427 criteria)**, worth
  roughly **+0.001-0.005 on the 0-1 score - an order of magnitude below the 0.023 floor**.

**Why the whole family cannot clear the floor.** The decisive measurement is not coverage but
COMPLIANCE. Comparing each task's worklist with its finished r7 report: 132 tasks, mean 163.7
claims, the assertion rate is **84.1%** (12,765 of 15,178 numeric claims) - NOT the 27.1% this
section originally reported. That 27.1% was an instrument artifact: every worklist line is
formatted `<n>. [note_xxxxxx.md] <claim>` and the test demanded the numeric tokens of the WHOLE
line appear in the report, so the note-file name's digits were required too, and 6,412 of 21,603
claims carried no real number at all yet entered the denominator. The artifact is corrected in
§84 and the raw column there reproduces 27.1% exactly, so the two readings are the same test
before and after stripping the prefix. The corrected rate is also NOT flat (Pearson **-0.176**;
quintiles 85.0 / 85.0 / 88.9 / 83.7 / 80.1), so "compliance is constant, therefore the list is
not the constraint" is no longer available as an argument. What the family still cannot clear the
floor with is the fact that the writer already states ~84% of the numeric facts it is handed, so
the headroom at this layer is ~16%, not 73%. The r6 (-0.0383 SIGNED) and r7 nulls rest on their
own judged measurements and stand; what dies with the artifact is the explanation that was
attached to them.

**Both prompt sides already mandate the behaviour**, so more prompt text is a no-op: the searcher
prompt (`prompts/searcher/en/gpt5.txt:57-65`) requires values with units, verbatim tables and a
`## KEY FACTS` itemization; the reporter prompt already carries "# Exhaustive Assertion Protocol
(Mandatory)" (`prompts/reporter/en/gpt5.txt:66`) and "# Assertion Ledger Protocol (Mandatory)"
(`:91-94`: "Presence is not assertion. Before you assemble the draft: 1. Call
report_generator---get_assertion_worklist ... 2. Every numbered item must appear in the report as
an explicit declarative sentence that carries the value, date, name, mechanism or direction").
The model ignores it for ~73% of items anyway.

**Decision (user, 2026-11-29, option C).** Do not run r8 and do not spend the remaining **14,986**
credits on this family; write the negative result down instead. The `ms-agent-r8` tree was removed
without ever being launched, so no r8 verdict exists and none is quoted anywhere. What is claimed
is a PREDICTION from an offline measurement, not a measured arm - stated as such in the summary
and the advisor report.

Rules for the next person:
1. Before spending on a worklist/evidence-family change, measure the reporter's assertion rate and
   its correlation with list length. A rate flat across quintiles is a property of the reporter,
   not of the evidence, and no amount of list engineering will move the score.
2. Offline coverage gains must be converted into rubric-criteria deltas and compared with the
   0.023 floor BEFORE any run. +1.6 points out of 3,427 is not worth 15k credits.
3. A recovery that adds lines must be checked for displacement: the worklist is capped by
   `char_budget`, so every added line can delete an existing claim.

**Instrument**: `"$B/ms-agent/venv/bin/python" _analysis/r8_offline_check.py` (reproduces the
rejected recovery locally, ~3 min) -> `_analysis/results/r8_offline_validation.json`, pinned by
`audit_r8_offline()` in `_analysis/audit_summary_claims.py`.

## 80. The writer side, tested cheaply: the replay rig works, and both writer-side fixes are null

**Why the writer side.** The literature sweep (m01000) says per-item compliance is near-independent
and degrades multiplicatively, so an N-item mandatory protocol cannot be fixed by instruction
strength - the live constraint set per call has to shrink. Our reporter is handed exactly such a
protocol ("Assertion Ledger Protocol (Mandatory)") and ignores it for ~73% of items, so the writer
side was the next place to look. Testing it cost **zero Tavily credits**: the notes are already on
disk from the r7 arm.

**The replay rig works.** Notes persist at
`$RES/runs_r7/ms_deepresearch_v2_r7/task*/evidence/notes/*.md`, and the reporter is a standalone
sub-agent (`agent_tools.definitions: reporter_tool` -> `reporter.yaml`), not a phase of
`researcher`. Copying a finished workdir and running
`ms_agent/cli/cli.py run --config projects/deep_research/v2/reporter_only.yaml --query "<prompt>"
--output_dir <copy>` reproduces the writer alone on model `qwen3.8-flash`. All 7 replay runs made
**0 search/fetch calls** (203 tool calls parsed from the logs, every one in
`report_generator`/`evidence_store`/`file_system`).

**Rig caveat - the replay writer is STRONGER than the real one.** r7's reporter also received the
researcher's synthesized `request` JSON (topic/audience/background/writing_requirements) plus the
researcher trajectory; the replay gets only the benchmark prompt, which is less constraining, so it
writes longer reports. Replayed V0 beat stored r7 by **+0.00 / +6 / +15** rubric points on 3 tasks
(mean **+7.00**, all non-negative). **Replay scores are therefore NOT comparable to r7 - only paired
V0/V1 deltas on the same idx mean anything.** Also delete `reports/` when copying: otherwise
`reporter_callback.py:852 _select_best_report()` promotes the stale report and fakes a perfect
replay.

**The defect this exposed.** `build_assertion_worklist(notes_dir, max_facts=400,
per_note_max_claims=40, max_chars=300, char_budget=30000)` (`report_tool.py:388`) walks notes in
sorted-filename order and stops when the byte budget is spent, so the "mandatory" checklist is a
**prefix truncation decided by hash-name sort order**: on task13 it reached only **13 of 58** notes
(159 of 692 facts listed, **533 omitted**); 45 notes contributed nothing. The tool the model sees
(`get_assertion_worklist`) exposes only `max_facts`, and it is called **exactly once** in 4/7 replay
logs, **zero** times in 2, and never in **9/132** real r7 workdirs - a single-shot, ~93%-reachable
intervention.

**Fix V1 (one function, +40/-10).** Round-robin level-order allocation over ALL notes under the same
`max_facts`/`char_budget`/per-note caps, re-emitted grouped per note with fresh sequential numbering
so header, footer and prompt-visible grammar are byte-identical
(`_analysis/results/r9_v1_report_tool.diff`; md5 `81d78864a216ab65caa9e200bb1c3dbf` ->
`a615be4f2604ec8034684ca222408ca1`). Mechanically verified on 10 tasks: notes reached
**182/301 -> 299/301**, listed facts -1.6%, `notes_unreached_with_claims = 0`, and byte-identical
output when the pool fits (task52).

**Judged effect: NULL.** Paired V1-V0 on 4 tasks (judge `gpt-5.6-terra`, chunk 8, workers 1):
task7 **0**, task19 **0**, task89 **+4**, task13 **-6** (a regime failure, see below); mean **-0.5**,
median **0**, against a noise floor of **1** point from the single clean replicate pair. Verdict:
**keep it as a correctness fix; do not fund a paid run on a claimed score benefit.**

**Second negative: the coverage gate plus reflection repair.**
`_analysis/results/r9_coverage_gate_check.json` (6 real r7 workdirs, one revision call each):
`fact_coverage` 0.2410 -> 0.2543 (**+0.0133**) while the validated quoted-span recall went
0.2866 -> 0.2483 (**-0.0383**), all of it from `task16+`, where the revision deleted the report's
numbers (recall 0.2356 -> 0.0057, `revised_numbers_total = 0`). Five of six tasks were unchanged
before/after. This is the **second** falsification of `fact_coverage` as a predictor (the first:
r = -0.03 in `_analysis/coverage_validate.json`). Do not re-surface the gate.

**Ceiling analysis - a visible defect is not a score lever.** Pairing every r7 task with its
`baseline_cs8` score (same chunk-8 protocol): the 14 workdirs that raise
`commit_chapter() missing 1 required positional argument: 'reranked_evidence'` scored **+2.00**
above their own paired reference (t = 1.58); the 8 that never called the worklist, **-1.25**
(t = -0.38); the other 108, **-0.81**; all 130, **-0.53**. The raw 4-6 point mean gap between the
defect classes and the rest was **task difficulty, not defect damage**.

**Infrastructure facts learned the hard way.**
1. `judge_resume.sh` **cannot judge two arms concurrently**: it writes a shared
   `$BT/_judge_slices/tasks_s<N>.jsonl` and `s<N>.log`, so two arms sitting at the same slice
   number clobber each other. Observed as `[skip] idx=47 not found ... (model=...r9v0)`, i.e. a row
   silently left unjudged; it was re-judged alone in 384 s. Serialize arms or give each its own
   slice root.
2. Judging one task is ~384 s and 140k-460k tokens at workers = 1, so a 30-task x 2-arm paired
   design is 6-10 h before any replicate.
3. ~10% of workdirs are class-A regime failures (round cap plus malformed `commit_chapter` calls:
   `missing 1 required positional argument: 'reranked_evidence'` at `report_tool.py:1529`, and
   `got an unexpected keyword argument: 'chapter_goals'`). `V0b/task13` produced **no report at
   all** after 49 rounds. At n = 4 one dead run is 25% of the sample, which is why task13 cannot be
   used as a datapoint. The `reranked_evidence` no-default signature is long-standing - it is
   identical in `ms-agent-bf` (`report_tool.py:1219`), `ms-agent-r5` (`:1432`) and `ms-agent-r6`
   (`:1502`) - so it is a robustness bug, not an r7 regression.

Rules for the next person:
1. A stable, cheap metric is not automatically the right target: quoted-span recall moved -0.0383
   on a change the judge called null, and +0.0133 on a change that deleted a report's numbers.
   Validate any proxy against the judge before optimising it.
2. Classify a defect against a paired reference BEFORE pricing its fix. A defect subset can sit
   4-6 raw points below the field and still lose nothing.
3. Price a paid run with a power calculation. At n = 4 the minimum detectable difference dwarfs
   every effect measured here, so the result is directional only.
4. Never run two arms through `judge_resume.sh` at the same slice number.

**Instruments**: `_analysis/r9_reporter_replay.md` (§9-§20), `_analysis/results/r9_v1_worklist.json`,
`_analysis/results/r9_coverage_gate_check.json`, `_analysis/results/r9_v1_worklist_verify.json`,
`_analysis/results/r9_quoted_recall.json`, `_analysis/results/r9_v1_report_tool.diff`; pinned by
`audit_r9()` in `_analysis/audit_summary_claims.py`.

## 81. Where the 80% "report cell" really goes: 4% is packaging, ~60% is a proposition that was never written, ~20-30% is the judge

Everything above measures *whether a delta appears*; this section measures *what the zeros are made of*, so the next
person does not fund a lever aimed at the wrong bucket. Instrument: `_analysis/r10_zero_anatomy.py` (12 KB, offline,
~3.7 s, zero API calls, zero Tavily) reads the per-criterion layer tables in `_analysis/results/` plus the graded
reports in `$BT/report_*`, and writes `_analysis/results/r10_zero_anatomy.json`.

Reproduce:

    cd "$B" && "$B/ms-agent/venv/bin/python" _analysis/r10_zero_anatomy.py

Method (a LEXICAL proxy, not entailment - the artifact says so in its `method` block). For every zero-scored
criterion it asks how the report carries it: a sentence is prose if its line is neither a markdown table row
(`^\s*\|`) nor a heading (`^#{1,6} `); sentences split on `[。！？!?；;\n]+` with a >=8-character floor; a numeric
token is >=2 digits, or one digit followed by `%`/`％`/`万`/`亿`; the criterion's subject proxy is its CJK character
bigrams (stopword characters dropped) plus Latin words >=3 characters. Buckets:
`co_located` = one prose sentence holds a criterion number AND >=2 of its subject bigrams;
`split` = a number is in prose but never in a sentence that also carries the subject;
`table_or_heading_only` = the number appears only in a table row or a heading;
`wrong_value` = the criterion's number is absent while a sentence carrying its subject states another number;
`no_value_token_{discussed,weak_touch,absent}` = the criterion has no number (or none the report could carry),
graded by the best sentence's bigram overlap (>=3 discussed, >=1 weak touch, 0 absent).

| population | n | discussed-but-unstated | co_located | wrong_value | split | table/heading only | weak touch |
|---|---|---|---|---|---|---|---|
| baseline, layer=='report', score==0 | 824 | **536 (65.0%)** | **149 (18.1%)** | 64 (7.8%) | **19 (2.3%)** | 13 (1.6%) | 42 (5.1%) |
| p0_v2_20 (chunk-8), layer=='report', score==0 | 877 | **521 (59.4%)** | **172 (19.6%)** | 73 (8.3%) | **16 (1.8%)** | 16 (1.8%) | 78 (8.9%) |
| r7, ALL zeros (no layer file for r7) | 5,404 | **3,122 (57.8%)** | **1,585 (29.3%)** | 287 (5.3%) | **192 (3.6%)** | 12 (0.2%) | 186 (3.4%) |

Readings, in order of consequence:

1. **P1 (claim-per-criterion generation, the VerityGate shape) is dead before it is built.** What it can target is
   exactly `split` + `table_or_heading_only`: **3.9% of baseline report-cell zeros, 3.6% of p0_v2_20's, 3.8% of r7's**
   - the same order in all three populations. Joining ingredients that are already on the page cannot move a 0.023
   floor when only 4% of the loss is an unjoined-ingredient loss.
2. **The dominant bucket is an entailment-level omission, not a formatting problem**: 65.0% / 59.4% / 57.8% of zeros
   have their subject *discussed* in the report while the criterion's proposition is never stated. Example (idx 1,
   baseline): the report says "文章提及房地产繁荣挤出生产性投资及其证据限制，但未明确指出" and the judge answers
   the same - the topic is on the page, the claim is not. No list-shaping, worklist-enrichment or post-hoc rewrite
   touches this; the earlier evidence-list family (SS79) failed here too.
3. **The second bucket is the instrument, not the writer**: 18.1% / 19.6% / 29.3% of zeros are `co_located` - the
   number and the criterion's subject sit in the SAME sentence and the item is still scored 0. Example (idx 1): the
   report sentence "1994年分税制改革大幅提高了中央集中财力的比重…而土地出让收入基本留归地方，成为地方的'第二财政'"
   faces judge reason "文章提到1994年分税制改革以及土地出让收入基本留归地方，但没有明确说该改革将土地收入划归地方" -
   a strictness/qualifier test on an explicit formulation. In r7 this reaches 29.3%. No generation-side change can
   recover these without knowing the judge's exactness threshold; they belong to the measurement (P3).

   **RETRACTED by §85 (2026-12-01).** Hand-labelling 120 zeros re-graded this bucket by reading the
   closest sentence in each report: of the 30 cells r10 calls `co_located`, **0 are co-located
   propositions** (22 are `value_absent`, 6 `attribute_mismatch`, 2 `enumeration_partial`; survival
   0.0%). The match was usually a citation year or a table/section number, not the criterion value -
   e.g. "Source: ZDHS 2018 Final Report Table 2.1.1" satisfies criterion number 3.4 through the
   substring "1.1". So 18.1% / 19.6% / 29.3% is an instrument artifact, not a judge-strictness share;
   the honest strictness share is 5.8% pooled on that sample, and it is not mechanically fixable without
   showing the writer the rubric, which the protocol forbids.
4. `wrong_value` (7.8% / 8.3% / 5.3%) is a supply/arithmetic mismatch: the report states a different number for the
   subject. Part of this is structural - several rubric values (e.g. "79% of the poorest quintile") are only in the
   hidden rubric, so the agent cannot have them and a defensible different figure is scored 0. That is the one place
   P2 (retrieval/alignment) has a target, and it is ~8%, not 80%.
5. **This qualifies the loss map.** The documented "80.0% of zeros have the value already in the report" is about the
   graded SPAN being present (the layer is computed from span presence, e.g. the keyword 土地财政), NOT about the
   value+criterion proposition being present. Quoting it as "the value is in hand, we only fail to state it" overstates
   recoverability: by the anatomy, roughly a fifth of the report cell is a judge-strictness artefact and roughly
   three-fifths is a proposition that was never generated.

Decision: **P1 is not funded** (<=4% target, order-of-magnitude short of the floor); **P2 is funded only as a ~8%
`wrong_value` story**; the highest-value remaining action is **P3 - make the measurement defensible** (paired
same-protocol reference, pre-registered MDD, and an explicit statement of the measurement's own
strictness share - the `co_located` 18-29% reading is **retracted in §85**, the defensible figure is
5.8% pooled). **P4 stands: do not spend the remaining 14,986 Tavily credits on another full arm**
(the best plausible effect is <0.005 against a 0.023 floor). Artifact: `_analysis/results/r10_zero_anatomy.json`.

## 82. The measurement, made defensible: the instrument's own bias is the only SIGNED full-set effect

Reproduce: `cd "$B" && "$B/ms-agent/venv/bin/python" _analysis/r11_measurement.py`
Artifact: `_analysis/results/r11_measurement.json`

Everything below is re-derived from the judged JSONL files by the same statistic
`arm_verdicts.py` uses (paired per-task macro total over `info_recall,analysis,presentation`,
differenced task by task). Three things had never been stated together, and §82 states them.

**1. The paired same-protocol reference.** The shipped 0.4223 came from a chunk-25 judge;
every full-set arm since r7 was graded at chunk 8. `baseline_cs8` is the SAME 132 baseline
reports re-judged at chunk 8, so it is the reference an arm delta must be differenced against.
The protocol pair is quoted first, because it measures the instrument rather than an arm:

| pair | n | delta | 95% CI | sd(delta) | MDD80 |
|---|---|---|---|---|---|
| `baseline_cs8 vs baseline` (the instrument) | 132 | **-0.0123** | [-0.0202,-0.0047] | 0.0464 | 0.0113 |
| `p0_v2_20_cs8b vs baseline_cs8` (the matched arm) | 132 | **+0.0004** | [-0.0175,+0.0177] | 0.1000 | 0.0244 |
| `r7 vs baseline_cs8` | 130 | +0.0023 | [-0.0191,+0.0228] | 0.1242 | 0.0305 |
| `r6a vs base6a` (n=6 lead) | 6 | +0.0422 | [+0.0095,+0.0772] | 0.0467 | 0.0535 |
| `r6 vs r5` (single-variable control) | 6 | -0.0383 | [-0.0785,-0.0024] | 0.0546 | 0.0625 |

> **§86 downgrade:** the protocol pair's SIGNED label is withdrawn. The judge's own run-to-run
> sd is 0.0457 (n=39, 23.1 % exact agreement), essentially equal to this pair's 0.0464, so
> -0.0123 is not separable from judge noise. With the judge noise added in quadrature (the §86
> pre-registered action) the protocol interval widens to [-0.0234, -0.0012] and the protocol
> MDD80 rises 0.0113 -> 0.0159; the arm MDD80s rise 0.0244/0.0305 -> 0.0268/0.0325.

MDD80 = (z_0.975 + z_0.80) * sd(delta) / sqrt(n), two-sided alpha 0.05, power 0.80, with the
sd computed on the SAME paired deltas. It is the smallest true delta the design could find
80% of the time; a delta smaller than its own MDD is not evidence, whatever its CI says.

**2. The pre-registered MDD was honest, and the arms were never powered for the floor.**
The power calculation made before the 132-task arms said 0.0236; the achieved MDD80 for the
full-set ARM pairs is 0.0244 (`p0_v2_20_cs8b`) and 0.0305 (`r7`). So the arms were powered to
detect roughly the floor and nothing smaller - which is exactly why every arm effect in this
project landed inside its own confidence interval and none cleared 0.023. The exception is the
protocol pair, whose sd is less than half (0.0464) because it re-grades the same 132 reports:
its own bias is resolved to 0.0113 and it is SIGNED. **The only full-set SIGNED effect in this
project is the measurement.**

**3. The judge-strictness disclosure (corrected by §85).** From `results/r10_zero_anatomy.json`, the
share of zero-scored criteria whose criterion VALUE and criterion SUBJECT sit in one sentence and
are still scored 0 (`co_located`) was read as **18.1% (baseline), 19.6% (p0_v2_20), 29.3% (r7)**.
**That reading is retracted**: hand-labelling 120 zeros (§85) found 0 of the 30 sampled `co_located`
cells to be co-located propositions - the matcher was consuming citation years and table/section
numbers. The defensible judged-zero taxonomy is `value_absent` 70.8% (pooled), `attribute_mismatch`
15.0%, `enumeration_partial` 5.8%, `judge_strict` 5.8%, `unit_period_mismatch` 1.7%,
`subject_entity_mismatch` 0.8%. The packaging share a generation-side change could fix
(`split` + `table_or_heading_only`) remains **3.9% / 3.6% / 3.8%** - the order of magnitude is
unchanged, and it is still the reason no list-shaping intervention had more than ~4% of the zeros
as a target. What changes is the attribution: the zeros are overwhelmingly missing propositions
(`value_absent`), not strictness on present ones.

Rules for any future claim from this repository:
- never compare a 6-task subset's absolute score to 0.4223 - only paired deltas;
- never difference an arm against a reference judged under a different protocol;
- quote a delta only with its n, its CI and its MDD80, and say which reference it used;
- at n=6 the MDD80 is 0.0535-0.0625, i.e. LARGER than the two n=6 "SIGNED" leads themselves
  (+0.0422 and -0.0383): those were signed by their bootstrap CI but never resolvable at 80%
  power - a subset lead of that size is not readable, and r6a's own full-set test (+0.0023 at
  n=130) is what settled it;
- treat the chunk-25 to chunk-8 protocol shift (-0.0123, nominal SIGNED; §86-downgraded) as a property of the
  instrument, and never fold it into an arm effect.

## 83. The last mechanism-matched lever, tested free: batching the constraint set and demanding a ledger does not raise assertion, and the ledger lies

Section 80 closed the writer side on *supply* (what the writer is handed) and section 79 closed it on
*list shape* (how the worklist is ordered and truncated). Section 81 then showed that the dominant
zero bucket is entailment-level omission (`no_value_token_discussed` = 57.8% of r7's zeros), and the
m01000 literature says why: per-item instruction compliance is near-independent and degrades
multiplicatively with the number of constraints live at once (Vasileva et al., 2608.12426; 369,753
checks). The one mechanism-matched lever that had never been tested was therefore **the size of the
live constraint set**: hand the writer at most 6 worklist items per call instead of one 159-item
list, and force it to account for each item in writing.

**Design (F1, zero Tavily spend).** Two writer-only replay arms over the SAME six r7 workdirs
(`task7 task13 task19 task47 task89 task92`), replayed with `reporter_only.yaml` (no search tools,
notes already on disk), so the only cost is LLM tokens for the writer:

- `ms-agent-r10` = **control**, unpatched r7 code (one 159-item list, one call).
- `ms-agent-r11` = **treatment**, exactly one function changed plus its prompt:
  `build_assertion_worklist(..., start=0, count=0)` gained a batch path that returns
  "ASSERTION WORKLIST - batch 1-6 of 159" and a footer naming the next `start`; the tool schema
  forwards both arguments; and the reporter prompt's `# Assertion Ledger Protocol` became
  "(Mandatory, batched)", requiring one `assertion_ledger.md` line per item
  (`<n>. STATED <chapter_id> :: <sentence>` or `<n>. OMITTED <reason>`).

Offline pre-check: for `count=0` the two trees produce byte-identical output on task13's 58 notes
(38,033 chars), so batching is the only variable. Prefix truncation (159 listed of 692 available)
was deliberately left untouched - section 79 already priced it.

**Result: fully exercised, and null.**

| | control r10 | treatment r11 |
|---|---|---|
| `get_assertion_worklist` calls (6 cells) | 9 | **53** |
| cells producing a ledger | 0 | **6/6** |
| pooled numeric claims asserted | 193/754 = **25.6%** | 199/754 = **26.4%** |
| mean of per-task rates | 32.8% | 33.3% |

Per-task deltas span **-9.5 to +14.8 pp** (`task47` 95.2 -> 85.7, `task89` 9.2 -> 0.0,
`task92` 0.0 -> 14.8) with no pattern: the intervention moves *which* facts get asserted, not how
many. The pooled effect is **+0.8 pp** on the instrument as written - but that is the instrument
§84 corrects. Recomputing these same 12 cells with the note-file name stripped (check A of
`_analysis/f1_why.py`, artifact `_analysis/results/f1_why.json`) gives control **84.9%** (440/518)
and treatment **78.8%** (408/518): on the corrected instrument the batching is **6.1 pp WORSE**.
Both readings agree on what matters for F2 - the intervention does not raise assertion.

**The more useful finding: the ledger is not a compliance record.** The writer produced 274 ledger
lines, 268 saying STATED (6 OMITTED), but the leading number on each line is its OWN sequence:
the cells run 1..48, 1..24, 1..78, 1..21, 1..42, 1..61, and `task13` restarts mid-file (1..12, then
19..24, then 13..18). Those are never the worklist item ids - that list holds 142-226 items - and
the lines themselves do not correspond to the items: reconstructed worklist item 1 of `task89` is
"[note_0aa265.md] The 400 Project began with Hal Barwood's GDC 2001 talk...", while the ledger's
line 1 reads "1. STATED 3 :: Machinations is a visual design language...", a different note
entirely. Of the 268 STATED lines only **70 (26.1%)** appear in the report even as a 50-character
prefix (34 exactly). A self-reported per-item gate that cannot be matched back to the items, and
that claims success (97.8% STATED) precisely where the report is empty (`task89`), is not a
control signal. (The earlier text here reported a 25.7% "self-report accuracy" obtained by matching
those sequence numbers to worklist items; that comparison was meaningless and is withdrawn.)

**Verdict.** F1 falsifies the last mechanism-matched lever at its own target: shrinking the live
constraint set to 6 items and demanding a written account of each one does not raise the offline
assertion rate above the control. F2 (the paid 132-task arm, ~15-16k credits) is therefore NOT
funded: its expected effect is bounded by the observed +0.8 pp (and -6.1 pp on the corrected instrument) of assertion, and the r8 measurement showed that
even a *+1.6 pp* coverage gain is worth +0.001-0.005 on the score, an order of magnitude below the
0.023 floor. The remaining Tavily budget stays unspent.

Diff artifacts: `_analysis/results/f1_r11_report_tool.diff` (+56/-7) and `_analysis/results/f1_r11_prompt.diff`; `diff -rq` over the two trees shows no other differing file, so the single-variable claim is checkable without the trees. The replay outputs (12 reports plus the six ledgers) stay under `_pilot/f1_replay/`.

**Rules added.**

1. Self-reported compliance is not evidence of compliance: measure the artefact, never the
   agent's own ledger. Here the ledger claimed 268 items STATED and the reports contained 69.
2. A mechanism that is fully exercised and still flat is falsified at its own target - that is a
   stronger result than a metric that moves while the score does not.
3. Do not pay for a full arm whose mechanism has already failed its own intermediate target on a
   free replay; the free instrument bounds the paid one.

---

## 84. The assertion-rate instrument was wrong: the writer asserts 84% of its list, not 27%

**What happened.** For three rounds - the r8 offline closure (§79), the writer-side replay work
(§80) and the F1 pilot (§83) - the same headline was quoted: *the reporter asserts a fixed 27.1%
of the numeric claims it is handed, and the rate is flat in list length*. It was measured by
comparing each task's assertion worklist with its finished report, requiring that the numeric
tokens of every claim appear in the report text. That test was wrong, and it was wrong in a way
that made the writer look five times worse than it is.

**The defect.** Every worklist line is emitted as `<n>. [note_xxxxxx.md] <claim>`
(`build_assertion_worklist` in `projects/deep_research/v2/tools/report_tool.py`). The test took
`num_tokens()` of the WHOLE line, so the note FILE NAME's digits became part of the requirement. A
claim read from `note_0aa265.md` demanded that the report contain "0" and "265"; a claim from
`note_02b0b2.md` demanded "02". The consequence runs both ways:

* the denominator was inflated - **6,412 of 21,603 claims (29.7%) contain no real number at all**
  and were counted as numeric claims only because their filename has digits in it;
* the numerator was depressed - nearly every remaining claim demanded two accidental digits, which
  no report can be expected to carry.

**The correction** (`_analysis/assertion_rate_stripped.py` -> `_analysis/results/assertion_rate_stripped.json`,
run on the same 132 r7 reports: worklists rebuilt from `ms-agent-r10`'s unpatched
`build_assertion_worklist`, reports from `$BT/report_r7/ms_deepresearch_v2_r7`, idx->task by
`_pilot/drb2_query.jsonl` order):

| reading | numeric claims | asserted | rate | Pearson vs list length | quintiles |
|---|---|---|---|---|---|
| raw (as published) | 21,590 | 5,861 | **27.1%** | +0.105 | 22.8 / 26.0 / 29.3 / 26.8 / 28.8 |
| prefix-stripped | 15,178 | 12,765 | **84.1%** | **-0.176** | 85.0 / 85.0 / 88.9 / 83.7 / 80.1 |

The raw column reproduces the published 27.1% exactly, which is what makes the correction
verifiable: the two rows are the same test, before and after removing the filename from the claim
line. Per task the corrected rate is mean 84.6%, median 89.6%, min 31.8%, max 100%, with only 4 of
132 tasks below 50%. The same recomputation on the 12 F1 replay cells is in §83 / `f1_why.json`:
control 84.9%, treatment 78.8%.

**What this invalidates, and what survives.**

* Invalidated: the reading "compliance is fixed at 27.1%, therefore supplying more or better facts
  cannot help" - the premise of the r8 family closure (§79) and of F1 (§83). The writer is not
  ignoring its list; it states ~84% of it.
* Invalidated: "the rate is flat in list length". The corrected rate is not flat (Pearson -0.176,
  quintile spread 85.0 -> 80.1).
* Invalidated: §83's "the ledger lies: only 25.7% of claimed STATED items have their numbers in the
  report". That number came from matching the ledger's own sequence numbers (1..N per cell) to
  worklist items; the two are unrelated (see §83, rewritten).
* Survives: the judged results themselves - `r6 vs r5` -0.0383 SIGNED, the r7 null, the r8 recovery
  regression (rec30 72.3% vs orig30 73.0% all-token coverage, 22.1% displacement, +1.6 pp best
  variant) and F1's judged/offline null. None of them depended on the 27.1%.
* Survives and becomes the live question: P0's anatomy (§81) - 57.8-65.0% of the zeros are spans
  that ARE in the report while the criterion's proposition is never asserted. The `co_located`
  bucket that looked like a further 18.1-29.3% is **retracted in §85**: 0 of 30 sampled cells were
  co-located propositions, and hand labels put `value_absent` at 70.8% pooled with only 5.8%
  `judge_strict`.

**Rules for the next person.**

5. When a metric tokenizes a formatted line, tokenize the payload, never the envelope. An
   identifier prefix (`[note_xxxxxx.md]`, an index, a timestamp) is not evidence, but a naive
   tokenizer will happily demand it in the answer.
6. A headline that three closures rest on must be re-derived from its own artifact before it is
   quoted again - and the artifact should keep the old reading alongside the new one so the
   correction is verifiable rather than asserted.

**Instruments.** `_analysis/assertion_rate_stripped.py`, `_analysis/f1_why.py`,
`_analysis/results/assertion_rate_stripped.json`, `_analysis/results/f1_why.json`; pinned by
`audit_assertion_instrument()` in `_analysis/audit_summary_claims.py`, which also requires the
corrected rate to appear in the advisor report and the transferable summary.

## §85 P1 - proposition-level gap classification (offline, 0 credits)

**Question.** §81 left one number unexplained: of the scored zeros whose subject spans *are* in the
report, which ingredient is actually missing - the entity, the attribute, the unit/period, part of
an enumeration - or is the proposition substantively present and the judge strict? The answer
decides whether P2 is worth paying for. §81 closed P1 as unfunded on the packaging share alone
(<=4%); this section re-opens it with the instrument §81 lacked - hand labels on a frozen case
set - at 0 credits and no new arm.

**Pre-registered rule (written before any case was labelled, 2026-12-01).** P2 - one variable, free
replay, writer kept blind to the rubric - is entered only if a single mechanically fixable class
holds >=40.0% of the zeros in at least one population. `judge_strict`, `value_absent`, `absent` and
`no_value_to_test` cannot trigger P2: curing them needs either the rubric itself or better
retrieval, neither of which is a formatting variable.

**Instrument.** 120 zero-scored cells, 40 per population (baseline report cell n=824,
p0v2_20 n=877, r7 all zeros n=5404), seed 20261201. For each cell the reader gets the criterion,
the judge reason and the two report sentences that best overlap it, and assigns one taxonomy label.
The frozen case set is `_analysis/results/r12_cases.jsonl` (with `r12_cases.md` as the readable
sheet), the labels are `_analysis/results/r12_labels_human.json`, and the tally is
`_analysis/r12_proposition_gap.py --human-labels` -> `_analysis/results/r12_proposition_gap.json`.

*A regex classifier for this taxonomy exists in the same script and was not allowed to decide.* It
aligns each criterion into a (subject, values) pair and probes the report for them. Run on the same
120 items it agrees with the hand labels on **24 of 120 (20.0%)**: section names become subjects
("相关研究综述"), single quotes inside English break the span pattern ("s applied sensing scenarios
are clearly stated as"), and numbers match by coincidence ("10" from "1-10纳米" against "10 g/L",
"0.8" from an RDA table). A 20.0% labeler cannot authorise a spend, so it stayed triage.

| population | n | value_absent | attribute_mismatch | enumeration_partial | judge_strict | unit_period | subject_entity |
|---|---|---|---|---|---|---|---|
| baseline report cell | 40 | **72.5%** | 10.0% | 7.5% | 5.0% | 5.0% | 0.0% |
| p0v2_20 report cell | 40 | **60.0%** | 27.5% | 5.0% | 5.0% | 0.0% | 2.5% |
| r7 all zeros | 40 | **80.0%** | 7.5% | 5.0% | 7.5% | 0.0% | 0.0% |
| pooled | 120 | **70.8%** | 15.0% | 5.8% | 5.8% | 1.7% | 0.8% |

Mechanically fixable total: 22.5% / 35.0% / 12.5%, pooled 23.3%. No single fixable class reaches
40.0% anywhere; the largest is `attribute_mismatch` at 27.5% in p0v2_20. **P2 is not entered.**

**What the zeros actually are.**

* `value_absent` (60.0-80.0%) - the report discusses the topic, often names the entity, and does not
  state the rubric's specific fact, label or number. Examples: the report has a Jaeger table but the
  required multi-tenant cell is wrong (baseline #13); the report discusses Luna 25 but does not list
  it as a Table 1 row (r7 #04); the report has an IMU section but never summarises it as "small
  footprint" (r7 #06). This is the retrieval-coverage question, and r8 (fact recovery) and F1
  (statement forcing) already tested it and could not move the judged score.
* `attribute_mismatch` (7.5-27.5%) - the report states a *different* value for the same attribute:
  49 m2 vs 50 m2, 59.6% vs 68.7%, 16.1% vs 20.2%, ROS "Limited" vs "Moderate", Datadog marked
  hybrid where "No" is required, a 2020 cost target where the 2021 figure is required. That is a
  correctness problem, not a formatting one; a free replay without new retrieval has no mechanism to
  pick the right one, which is exactly what the r8 recovery regression showed.
* `judge_strict` (5.0-7.5%, pooled 5.8%) - the substance is in the report and the rubric's wording is
  not ("Pathway" for "Technical Pathway", "Improving positioning accuracy" for "high accuracy",
  requested subsection titles paraphrased). Small, and not curable without showing the writer the
  rubric, which the protocol forbids.

**Second measurement correction (retracts part of §81 and §82).** §81's `co_located` bucket - 18.1%
of baseline, 19.6% of p0v2, 29.3% of r7 zeros - was read as "the proposition is there and the judge
still says no", and §82 turned that into an 18-29% judge-strictness disclosure. Re-graded against
the hand labels on this sample, the bucket does not survive: of the 30 cells r10 calls `co_located`,
**0 are genuinely co-located propositions**; 22 are `value_absent`, 6 `attribute_mismatch` and 2
`enumeration_partial`. The matches were citation years and section numbers ("Table 2.1.1" matching
criterion number 3.4 through "1.1"; a reference list's "2018" supplying the value). The honest
reading of the judged zeros is therefore *not* "18-29% are judge-strictness"; it is
"57.8-80.0% of them are missing a specific rubric fact, and about 6% are exact-wording strictness".

**Rules for the next person.**

7. A bucket named after a mechanism must be spot-checked against that mechanism before any closure
   cites it. `co_located` was never a sample of co-located propositions; it was a sample of shared
   tokens, and three documents used it anyway.
8. An automated labeller that cannot read the payload must not be allowed to trigger a spend. Gate
   it on its agreement with hand labels - here 20.0% - and keep its output as triage only.
9. "The report nearly says it" is not a fixable gap. 70.8% of these zeros are a missing fact, not a
   missing sentence, so the next arm has to change what is retrieved or how it is verified; no
   writer-side formatting variable can reach that mass.

**Instruments.** `_analysis/r12_build_cases.py` (builds the frozen case set), `_analysis/
r12_proposition_gap.py --human-labels` (tally + classifier agreement), `_analysis/results/
r12_cases.jsonl`, `_analysis/results/r12_cases.md`, `_analysis/results/r12_labels_human.json`,
`_analysis/results/r12_proposition_gap.json`; pinned by `audit_r12_proposition_gap()` in
`_analysis/audit_summary_claims.py`.

## §86 P3.1 — judge self-agreement (run-to-run determinism), pre-registered 2026-12-02

**Question.** §82 measured the *protocol* pair (−0.0123 SIGNED) and closed the
chunk-size question. It did not measure the judge's own run-to-run determinism:
the judge payload carries no `temperature`/`seed` (gpt_client.py sends
model/messages/reasoning_effort/max_completion_tokens/stream), so two identical
runs may differ and every arm delta rides on top of that noise. P3.1 measures it
directly, at 0 Tavily and with no new generation arm.

**Protocol.** Re-judge the SAME 40 sampled baseline reports under the identical
protocol — chunk_size 8 (hardcoded in judge_resume.sh line 106) and
max_workers 1 — into a NEW file
`result_ms_deepresearch_v2_baseline_cs8_self.jsonl`, then pair run1
(`baseline_cs8`, the existing chunk-8 judgement) against run2 per task with the
same statistic as §77/§82 (`arm_verdicts.macro_for`, h/n over info_recall,
analysis, presentation).

**Sample (pre-registered, seed 20261202).** 40 of 132 idx:
2,3,5,9,10,15,20,29,31,34,38,39,40,43,48,50,53,55,57,61,64,69,70,72,73,80,83,84,86,87,88,102,108,110,117,119,122,127,128,132.

**Decision rule (pre-registered, before run-2).**
`judge_noise_sd = stdev(macro(run2) − macro(run1))` over the 40 pairs.
- ≥ 0.0464 (the §77 protocol-pair sd) → `indistinguishable_from_judge_noise`:
  the −0.0123 protocol effect is not separable from judge run-to-run noise;
  downgrade the "only SIGNED full-set effect is the measurement" claim.
- ≤ 0.023 (the project's pre-registered floor) → `judge_quiet`: the judge is
  quieter than the floor; the measurement is defensible as-is.
- between → `disclose_widen`: requote every arm delta's MDD80 with the
  judge-noise sd added in quadrature, and widen the protocol-effect CI.

**Launch (resumable).**
```
cd "$BT" && nohup setsid bash "$B/_analysis/judge_resume.sh" \
  "$BT/_judge_slices/self_src" \
  "$BT/result_ms_deepresearch_v2_baseline_cs8_self.jsonl" 4 1 \
  > "$B/_analysis/results/r13_self_judge.log" 2>&1 &
```
`judge_resume.sh` hardcodes `--chunk_size 8`; its positional arg 3 is the
resumable slice granularity (not the judge protocol) and arg 4 is max_workers.
Re-running the driver skips idx already present in the out jsonl, so resume after
any interruption is safe and idempotent.

**Instrument / artifacts.** `_analysis/r13_judge_stability.py` writes
`results/r13_design.json` (the pre-registration, frozen before run-2) and
`results/r13_judge_stability.json` (`run2_pending: true` until the re-judgement
lands, then `judge_noise_sd`, `exact_agreement`, and the verdict). Audit gate
§21 (`audit_r13_design`) pins the design; the result numbers are pinned after
run-2 completes.

**Result (run-2 completed 2026-12-02).** `results/r13_judge_stability.json`
reports `paired_n = 39`, `judge_noise_sd = 0.0457`, `mean_delta = 0.0030`,
`exact_agreement = 9/39 = 0.2308`, `max_abs_delta = 0.1695`, and
`verdict = disclose_widen`.

- **idx=2 excluded (n = 39, not 40).** idx=2's batch-8 `rubric_item` text is
  deterministically paraphrased by the judge — it returns
  "Correctly specify Nepal's program type as 'Cash transfer'." instead of the
  required "Correctly specify 'Dalit Child Grant' program type as 'Cash
  transfer'." — so the strict exact-match validator rejects the batch (both the
  main run and the idempotent resume). The item's score (0) is unaffected; this
  is a text-reproduction artifact of the validator, not judge-score noise.

- **Conclusion vs §77/§82.** `judge_noise_sd = 0.0457` sits inside
  (0.023, 0.0464), so the pre-registered verdict is `disclose_widen`: the judge's
  own run-to-run noise (0.0457) is essentially the §77 protocol-pair sd (0.0464),
  and the −0.0123 protocol effect is only 0.27× that noise — it is not separable
  from judge run-to-run noise. The §77 "only SIGNED full-set effect is the
  measurement (−0.0123)" claim is therefore **downgraded**: every arm delta's
  MDD80 must be requoted with judge-noise sd added in quadrature and the
  protocol-effect CI widened. The judge is **not** quiet (0.0457 ≫ 0.023 floor);
  the measurement's binding limit is now judge noise, not the pre-registered
  floor.

- **Caveat on the widening (do not overstate it).** The quadrature widening is the
  pre-registered *conservative* action, not a corrected estimator: the protocol pair's
  own sd (0.0464) already contains judge noise in both of its scores, so adding 0.0457
  again double-counts, and the widened interval [-0.0234, -0.0012] still excludes zero.
  The downgrade therefore rests on (a) the pre-registered sd-magnitude rule
  (0.0457 ≈ 0.0464; the -0.0123 effect is only 0.27x the judge sd) and (b) the
  same-protocol re-judge moving the *mean* by +0.0030 - not on the widened CI crossing
  zero.

- **Evidence (4dp).** `judge_noise_sd = 0.0457`, `exact_agreement = 0.2308`
  (9 of 39 pairs bit-identical), `mean_delta = 0.0030`, `max_abs_delta = 0.1695`
  (idx 119: 0.6610 → 0.4915). Pinned by `audit_r13_results()` in
  `_analysis/audit_summary_claims.py`.

- **Propagated to the outward documents (2026-12-02).** The §77/§82 SIGNED label is
  withdrawn in the outward documents: `TRANSFERABLE_SUMMARY.md` (the "worth more than
  most of the arms" bullet and the "only full-set effect that is SIGNED" paragraph)
  and `REPORT_TO_ADVISOR.md` lines 86/92, plus the §82 table above. Each now states
  the judge-noise sd (0.0457), the downgrade, the widened protocol interval
  [-0.0234, -0.0012], and the requoted MDD80s (protocol 0.0113 -> 0.0159; arm pairs
  0.0244/0.0305 -> 0.0268/0.0325). Pinned by five new `p3r:` propagation checks in
  `audit_r13_results()`; audit gate 521/521, exit 0.

## §87 - Estimator relabelling (S1) and the transferable asset catalog (S2)

*2026-12-02. Two free, offline work items, both driven by the §86 follow-up (P3.1
showed the judge is not deterministic; the next question was whether the project's
published noise and power numbers are stated with the right estimator, and what the
project can actually hand over).*

### S1 - the noise sd is estimator-dependent, and one published figure was underpowered

- The §54 figure `sd = 0.0282` came from re-judging **9 tasks**; the pre-registered
  P3.1 sample (n = 39) gives **0.0457** pooled. The chi-square 95% CI of the 9-task sd
  is about [0.019, 0.054], so 0.0282 was not sampling noise but an underpowered
  estimate. It is now marked superseded at its origin (§54, line 1927) and corrected
  in `TRANSFERABLE_SUMMARY.md` (recommendation 7), `TRANSFERABLE_PLAYBOOK.md`
  (lines 9, 78, 128, 437) and `TRANSFERABLE_OPTIMIZATIONS.md` (lines 32, 411).
- `arm_verdicts.macro_for()` is misnamed: it returns the **pooled** rate
  (`four_point.task_rates` all_hits / all_n), not a per-task macro. The official
  3-dimension macro is ~43% noisier (`sd 0.0654`) and drifts **-0.0104** on
  *identical* reports - the same order as the -0.0123 protocol effect it helps
  adjudicate. Dimension noise is not global: info_recall 0.0499, analysis 0.1143,
  presentation 0.1263 (n = 39 paired tasks).
- Corrected MDD80 ladder (2.8016 * sd / sqrt(n)) - pooled: 8 -> 0.045, 12 -> 0.037,
  30 -> **0.023**, 132 -> 0.011; official macro: 8 -> 0.065, 12 -> 0.053, 30 -> 0.033,
  132 -> 0.016. The superseded claim "8 tasks resolve 0.028, 12 resolve 0.023" is
  wrong under both estimators.
- This question was *not* part of the frozen P3.1 design, so it went into a **new**
  script, `_analysis/r13_noise_estimators.py` (`post_hoc: true`), leaving
  `r13_judge_stability.py` byte-unchanged; artifact
  `_analysis/results/r13_noise_estimators.json`. Pinned by the new
  `audit_r13_estimators()` - 28 checks, §21b.

### S2 - `_analysis/TRANSFERABLE_ASSETS.md`, the installable layer

- Purpose: the four existing documents record *findings about this project*; the
  project's stated endpoint is transferable, reusable experience for the lab's own
  agent. The new file is the inventory of **skills / tools / structures**, each with
  mechanism, evidence grade (`proven` / `sized` / `mechanism` / `retracted`),
  precondition, verification, and install form - all stated independently of
  DeepResearch Bench II. Applying them to the lab agent is explicitly out of scope.
- Content: 10 measurement assets (noise-priced arm gate; self-agreement harness;
  estimator labelling; reference-arm sanity check; matched-subset level discipline;
  pooling-rule disclosure; offline-instrument audit; seeded failure taxonomy;
  labeller-agreement check; the k-repeat ceiling), 6 architecture assets (provenance
  ledger; offline-closure ordering; idempotent sliced runner; pre-register +
  append-only log + claims gate; post-hoc artifact separation; filename-order
  truncation), and 4 anti-patterns (subset SIGNED read as a full-set effect;
  prompt-rewrite null; ledger without read-back; spending before the noise floor
  drops).
- Honest headline recorded there: on the project's stated purpose the list of
  *effective improvements* is still empty - nothing cleared the pre-registered 0.023
  floor; the durable value is the measurement discipline and the negative results.
- Pinned by the new `audit_assets_doc()` - 22 checks, §22.

**Gate.** 571/571 claims reproduced from artifacts, exit 0 (521 -> 549 with §21b
-> 571 with §22). Constraints honoured: 0 Tavily, no new generation arm, the rubric
never fed to the writer.

---

## §88 - Criterion-class flip screen (post-hoc): which rubric phrasings the judge scores unstably

*2026-12-02. Free, offline follow-up to §86. P3.1 showed the judge is not
deterministic (184 criterion-level flips out of 2741, sd 0.0457). The next question:
are those flips spread evenly across the rubric, or concentrated in identifiable
criterion phrasings? If concentrated, it becomes rubric-authoring guidance; if not,
it hardens the reading that the residual instability is a floor.*

### The judge emits three verdict values, not two

- Reading `BT/run_evaluation.py:75` and `BT/aggregate_scores.py:39`: `1` = earned,
  `0` = not earned, and `-1` = the item **is** mentioned but its supporting sentence
  cites a BLOCKED reference (aggregate counts it "blocked"). Only `1` counts as
  earned, so `0<->-1` transitions do not move the score while `1<->-1` ones do.
- Consequence: **three non-interchangeable flip definitions**, which must always be
  named when quoted:
  - any verdict change (`s1 != s2`): **184 / 2741 = 0.0671** - the headline, because
    this is the definition already baked into `results/r13_noise_estimators.json`
    and the corrected documents;
  - score-moving: **168 / 2741 = 0.0613**;
  - earned-only `0<->1`: **163 / 2741 = 0.0595**.
- Transitions: `0->0` 1479, `1->1` 1075, `0->1` 86, `1->0` 77, `0->-1` 9, `1->-1` 3,
  `-1->-1` 3, `-1->1` 2, `-1->0` 7. Only 24 criteria touch the `-1` verdict at all.

### Screen: phrasing shifts stability modestly, it does not explain it

- The screen re-uses the pre-registered sample and loader
  (`r13_judge_stability._sample_idx` / `load_ok`, run1 `baseline_cs8`, run2
  `baseline_cs8_self`) and flags each criterion text with 11 overlapping regex
  classes. Paired **n = 39**, **n_criteria = 2741**; it reproduces the published
  184/2741 figure exactly.
- Class rates (in-class vs complement, ratio, z). Less stable: structural
  **0.1165** vs 0.0569 (2.05, z=4.71), entity_name **0.2174** vs 0.0659 (3.30, z=2.89,
  n=23 only), enumeration **0.0987** vs 0.0632 (1.56, z=2.33). More stable: numeric
  **0.0465** vs 0.0769 (0.60, z=-2.96), temporal **0.0268** vs 0.0714 (0.38, z=-2.74).
  Between the two: comparison 0.0918, question_form 0.0909, negation 0.0877,
  conjunction 0.0587, attribution 0.0423, unit_percent 0.0282.
- **Derived, now an artifact field**: at the base rate, the three `z >= 2` classes
  hold **36.36 excess flips = 0.1976 of the 184**. So phrasing explains only about
  **20%**; roughly 80% is task-idiosyncratic. Buying stability by rewriting criteria
  is not a lever - this hardens the "judge noise is a floor" conclusion from §86.
- By dimension: info_recall 0.0609 (125/2053), analysis 0.0954 (44/461),
  presentation 0.0661 (15/227). The structural effect lives almost entirely inside
  info_recall (0.1254 vs 0.0476) and vanishes in presentation (0.0656 vs 0.0663).
- Judge-reasoning check (run-1 fields): flipped criteria had *longer* reasons and
  evidence than stable ones (mean reason 101.9 vs 84.5 chars; evidence 109.4 vs 95.7)
  and a lower empty-evidence share (0.500 vs 0.5714) - so the flips are not "the
  judge wrote less when it was about to flip".

### Status: post-hoc, hypothesis-generating only

- This question was not pre-registered, so it went into a new script,
  `_analysis/r13_flip_classes.py` (`post_hoc: true`,
  `hypothesis_generating_only: true`), leaving `r13_judge_stability.py` and
  `r13_design.json` untouched; artifact `_analysis/results/r13_flip_classes.json`.
  That post-hoc-artifact separation is itself asset B5.
- The caveat travels with every number: the classes are **regex flags**, and in
  P1/§85 the same style of labeller agreed with hand labels on only **20.0%**
  (24/120). The split is a screening device, not a measurement; a hand-labelled
  confirmation study would be required before quoting any class rate as a stable
  property. Catalogued as asset **A11** at grade `mechanism`.
- One honest-accounting fix: the design sample is **n = 40**, but idx `2` is absent
  from run 2, so only **39** are paired. The artifact records this explicitly
  (`design_sample_n` 40, `paired_n` 39, `design_idx_missing_from_run2` `[2]`) and
  matches the house `sample_matches_design` semantics.
- Pinned by the new `audit_flip_classes()` - 72 checks (§23): the three flip
  definitions, the class rates/z, the within-dimension structural split, the ~20%
  explained share, and a substring check that the A11 entry keeps the 20.0% caveat.

**Gate.** Green, exit 0; prints `all quoted numbers reproduce exactly`. Constraints
honoured: 0 Tavily, no new generation arm, the rubric never fed to the writer.

---

## §89 - S3 / D1 "evidence-delivery guarantee": priced to 0.0017, not run (free pre-run falsification)

**What was asked.** The user chose S3: make D1 the "evidence-delivery guarantee" a
**pre-registered** experiment measured with the judge-free ledger metric rather than the
official macro. Direction only - no credit amount was approved. The ordered steps were: pin D1,
freeze the design, price it, stop before spending.

**D1, pinned.** `evidence-delivery guarantee` is a prior-session label: no such string exists in
`_analysis/*.md` (the only literal `D1` hit is `R1_experiment_log.md:248`, unrelated). It pins by
number instead, to `TRANSFERABLE_OPTIMIZATIONS.md` §9 item 2 - the two evidence families the agent
holds but never delivers: `notes_only` 341 + `bodies_only` 282 = **623 of 9,415 scored criteria =
0.06616**, reproduced by `results/rubric_loss_ledger_baseline.json`. Operationally, per task,
`deliv_i = (notes_only_i + bodies_only_i) / scored_i` over cells `sc <= 0` (never `sc == 0`; the
judge's `-1` is a real loss too). §9 item 3 supplies the mechanism: notes keep provenance but lose
shape (25.6% of fetched bodies carry a markdown table vs 2.4% of notes), and rubric values are
overwhelmingly table cells.

**Design frozen, then amended - nothing loosened.** `s3_delivery_design.py` wrote
`results/s3_design.json` (v1) carrying the statistic, the cell rule, the floor **0.023** and the
ceiling **0.0662** verbatim, and it refuses to run if any of three frozen instruments changes
(sha256 3/3 match: `r13_judge_stability.py`, `results/r13_design.json`, `rubric_loss_ledger.py`).
`s3_delivery_design_amend.py` wrote `results/s3_design_v2.json`, adding two things decided before
any run:

1. **Reference.** A replay treatment must be differenced against a **control replay**
   (`ms-agent-s3c` = unpatched r11 on the same frozen workdirs), not against shipped reports -
   otherwise the appendix is confounded with replay variance. This is F1's own structure; the
   shipped p0v2_20 arm demotes to a sanity reference.
2. **Round budget.** Both arms' `reporter_only.yaml` `max_chat_round` 48 -> 72, because the
   appendix adds up to `cap/6` batches to the same budget; raising it in both arms keeps the
   comparison paired and stops the treatment from starving.

The treatment arm `ms-agent-s3` patched only its own `report_tool.py`: a deterministic `[body]`
appendix of the fetched bodies' numeric markdown-table rows, each with its source URL, appended to
the same batched assertion worklist the control already uses (`DELIVERY_APPENDIX_MAX = 36`,
deliberately not exposed in the tool schema). Verified offline on task7: 3,039 candidate rows ->
36 delivered, worklist 163 items.

**Why no arm was opened.** `s3_appendix_preflight.py` measured, offline and before any run, how
much of the loss the appendix can even *mention* (132/132 task dirs; 39,873 fetched bodies, 5,329
notes). Both arms already run the same notes-derived worklist, so only the `bodies_only` family is
incremental - and the presence test is `rubric_loss_ledger.py`'s own `present()`, which is an
ANY-token test, i.e. generous rather than conservative:

- cap **12** -> mentions **4**/337 of the `bodies_only` loss, incremental ceiling **0.0004**
- cap **36** (shipped) -> **16**/337, ceiling **0.0017**
- cap **48** -> **24**/337, ceiling **0.0025**
- cap **60** -> **24**/337, ceiling **0.0025**
- cap **96** -> **37**/337, ceiling **0.0039**
- unbounded (**237,285** rows total) -> **186**/337 = 55.2%, ceiling **0.0198**

**No cap clears the 0.023 floor**, and the arm's own MDD80 at n = 132 is **0.0197** (paired ledger
sd 0.0808) - the best conceivable effect is the same size as the noise. `s3_design_v2.json`
records `preflight_verdict: underpowered_by_construction` and `clearing_caps: []`. Only ~55% of the
body-side loss is table-shaped at all, so this is a property of the mechanism, not of the cap.

**What was spent.** Nothing: **0 Tavily credits**, no writer call, no judge call. The paid
alternative (a fresh 132-task generation arm) would have cost ~18,744 credits (band 10,560-21,780)
against 26,107 unspent, and could not have cleared the floor either.

**What this buys.** The reusable finding, catalogued as asset **A12** at grade `mechanism`: price a
mechanism's *reach* before you price its arm. D1's full ceiling is 677/9,415 = 7.19% of scored
criteria; the part reachable by a writer-only payload is <=1.98% unbounded and <=0.17% at a
practical cap. The remaining large families are `nowhere` 444 (pure retrieval - needs search spend)
and `notes_only` 340, whose note-side protocol (F1's batched assertion worklist) was null on the
offline instrument and is still unmeasured on the judge metric (§84 showed that instrument was
itself wrong).

**Gate.** Green, exit 0; prints `all quoted numbers reproduce exactly`. Constraints honoured:
0 Tavily, no new generation arm, the rubric never fed to the writer.

---

## §90 - Candidates 2, 4 and 1: the note-side lever is null, the reach tool is built, and the task-term checklist is falsified for free

**What was asked.** The user's order was "先做候选2+候选4，再做候选1" - finish candidate 2
(re-measure the note-side delivery protocol with a correct instrument) and candidate 4 (pre-flight
instrumentation) first, then take up candidate 1 (a deterministic checklist of the *task's* own
terms handed to the writer through the existing reporter prompt + report_tool assertion-ledger
protocol). No credits were approved for any arm; every step below was designed to end before
spending.

**The bracket (candidate 4's instrument, now measured).** `rubric_loss_ledger.py`'s `present()` is
an ANY-token test, so every bucket share it reports is a *lenient* reading, and §89's ceiling
0.0662 inherits that leniency. `_analysis/ledger_strict_probe.py` re-derives the same attribution
under a paired-context rule (all numeric tokens plus two first-occurrence positions within
`PAIR_WINDOW` = 200 chars; vacuous below 2 tokens) in one pass, and **hard-asserts** that its
lenient column reproduces the frozen `results/rubric_loss_ledger_<arm>.json` before it reports
anything - so the probe is self-verifying, not a second opinion. Result:

| arm | held-but-undelivered (lenient) | held-but-undelivered (strict) | report share (lenient -> strict) |
|---|---|---|---|
| baseline | 0.0662 | **0.1111** | 0.4668 -> 0.2270 |
| p0v2_20 | 0.0719 | **0.1208** | 0.4729 -> 0.2295 |

Lenient self-check: reproduced exactly on both arms (9,415 scored each; 11,066 rows written to
`results/ledger_strict_rows.tsv`). The paired strict delta between the two arms is **+0.0086**
(sd 0.0807, n = 132) against **MDD80 0.0197** - null, as it must be, since the same writer produced
both arms. So the true loss is **bracketed 0.0662 .. 0.1111** on baseline, and the strict reading
says only 22.70% of criteria are properly delivered, not 46.68%. **The delivery gap is roughly twice
what §89 and asset A12 recorded** - A12's 0.0662 is a lenient lower bound, not the loss.

**Candidate 2 - answered for free, and negative.** `_analysis/note_delivery_recheck.py` +
`results/note_delivery_recheck.json` measure the held-but-undelivered share of F1's 12 replay cells
judge-free (r10 control vs r11 batched assertion ledger; both replays share the same r7 workdirs, so
the paired delta isolates the writer protocol). The F1 cells were **never judged**, so this is the
only instrument that can see them - and `note_delivery_recheck.py` measures, it does not score.

- lenient: control **2.88%** (8/278) -> treatment **3.24%** (9/278), paired delta **+0.65 pp**
  (sd 3.76, n 6), MDD80 **4.31 pp**, 1 task worse / 1 better
- strict: control **19.81%** (21/106) = treatment **19.81%** (21/106), paired delta mean **+3.98 pp**
  (sd 14.19, n 6), MDD80 **16.23 pp**, 2 worse / 2 better

Both deltas sit inside their own noise, and the per-task strict deltas cancel
(-13.04, -2.17, 0, 0, +10.53, +28.57). Set against §84's *corrected* lexical instrument on the same
12 cells - control 84.9% -> treatment 78.8%, i.e. **6.1 pp worse** - the batched note-side lever is
**null-to-negative on both instruments**. A paid 132-task replay of it is therefore not justified.
MDD80 obeys 2.8016 x sd / sqrt(n) on both rows (4.31 and 16.23), so the report is using the pinned
Z80.

**Candidate 1 - falsified for free, before any arm.** `_analysis/task_term_preflight.py` asks the
only question that matters for a checklist derived from the task: *can it even name the loss?* The
writer already receives the task text, so a task-terms checklist can only name things the task text
already names. Over p0v2_20's 724 testable held-but-undelivered criteria (from
`results/criterion_layer_p0v2_20.json`; zero rows lacked a span, zero task texts were missing):

- **STRICT** (full span appears in the task text): 123/724 = 16.99% -> reach **0.0122**
  (lenient-norm) / **0.0205** (strict-norm)
- **LOOSE** (any >=4-char latin token or >=2-char CJK run of the span appears): 510/724 = 70.44%
  -> reach 0.0507 / 0.0851
- floor **0.023**; n = 132 paired MDD80 **0.0197**

**Both STRICT readings land at or below the floor** (0.0122 and 0.0205 vs 0.0230), so the verdict
uses the strict *normalisation* - the reading most generous to the lever - and candidate 1 is still
falsified. Note which constraint binds: 0.0205 is *above* the n = 132 MDD80 of 0.0197, so a
full-strength task-term checklist would have been **detectable** - it simply cannot reach the floor.
Detectability is not the obstacle here; the 2.3 pp decision bar is. The LOOSE rule clears, but it is
an upper bound by construction and not an expected effect: it counts a criterion as reachable when
*any* two-character CJK run of its span appears in the task, which is exactly the information the
writer already had. The sample it admits is the task restating itself (`存量模式`, `差别税率`).

**The mechanism-level reason, independent of the arithmetic.** §85's hand labelling (re-audited as
§20, P1) classified the judged zeros by cause: `value_absent` **60.0%** on p0v2_20 and **70.8%**
pooled, with the mechanically fixable share at **35.0%** / **23.3%** against a pre-registered 40.0%
bar that no population reached. The losses are overwhelmingly a **missing fact, not a missing
sentence**. A checklist can only re-ask for something; it cannot supply a fact the agent never
retrieved. And the one half of candidate 1 that does not repeat the task - the notes-derived worklist
- **is already shipped** in r11 and was measured null-to-negative above (candidate 2). The
incremental half is the task-term half, and that is the half this pre-flight falsifies.

**Candidate 4 - the reusable instrument.** Three files, all non-task-specific:

- `_analysis/reach_common.py` - the shared core: `FLOOR = 0.023`, `CEILING = 0.0662`,
  `SCORED = 9415`, `Z80 = 2.8016`, `PAIR_WINDOW = 200`, plus `mdd80`, `strict_present`
  (all numeric tokens plus two first-occurrence positions within the window; vacuous below two
  tokens), `presence2`, `layer_of`, `body_files`/`body_url`, `load_ledger_arm`, `paired_stats`.
- `_analysis/ledger_strict_probe.py` - recomputes the ledger's layer attribution under the strict
  test in one pass and refuses to report unless its lenient column reproduces the frozen ledger.
- `_analysis/reach.py` - the generalized pre-flight CLI: builds an arm's ledger, prints each
  bucket's share as the lever's reach, compares it with the 0.023 floor, and with
  `--base-runs`/`--base-result` prints the paired delivery delta, MDD80 and the powered n for a
  target effect; `--ceiling` accepts a measured carrier ceiling. It always exits 0 (a reporter, not
  a gate) and states its conclusion on a `VERDICT` line.

**What was spent.** Nothing: **0 Tavily credits**, no writer call, no judge call, no new arm. The
only cost was interpreter time.

**What this buys.** A12's lesson ("measure a mechanism's reach before you price its arm") now has a
reusable tool and a second, harder application. Two additions are worth carrying forward: (1) **the
instrument's own bias must be bracketed** - an ANY-token presence test understated the delivery loss
by roughly half, so quote a floor *and* a ceiling for any bucket share; and (2) **a lever whose
input is already in the prompt has no incremental information** - measure reach against what the
writer *already receives*, not against what the scorer rewards. The remaining large family is
`nowhere` (pure retrieval - needs search spend, not a writer-side payload).

**Gate.** Green, exit 0; prints `all quoted numbers reproduce exactly`. Constraints honoured:
0 Tavily, no new generation arm, the rubric never fed to the writer.

**Synced into the reader-facing documents (2026-12-02).** The two carry-forward lessons above are now
also stated in `TRANSFERABLE_PLAYBOOK.md` (§0 item 6, §2, and the new §7al / §7am / §7an) and in
`TRANSFERABLE_OPTIMIZATIONS.md` (§5's three new rows and third emphasis bullet, plus §4r / §4s / §4t).
`audit_summary_claims.py` §25 adds nine nails on those strings, so deleting a conclusion from any of
the four documents now turns the gate red. The gate re-run after this sync is green (exit 0,
`all quoted numbers reproduce exactly`).
