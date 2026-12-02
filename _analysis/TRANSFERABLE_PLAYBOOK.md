# Transferable optimisation playbook for deep-research agents

Evidence base: the ms-agent `deep_research` v2 pipeline on DeepResearch Bench II —
one frozen control arm (all 132 tasks judged) plus several matched intervention arms
(R1 = prompt+tool changes, R1b/R2b = the same on a fixed-delivery tree, `pf` = R1b plus a
licensed public-value fallback, `bf` = delivery fix only). Every number below is either
judge-backed on a stated subset or zero-judge-cost, and says which.

**Read the subset limits.** Judge noise on this benchmark has a per-task paired-delta sd of
**0.0457** under the pooled estimator and **0.0654** under the official per-task-macro estimator
(P3.1/§86, re-judging the *same* 39 reports) — not the older 9-task figure of 0.0282, whose
estimator was never recorded. At the pooled floor a 12-task matched arm resolves only ~0.037 and
a 30-task arm ~0.023; at the official floor even 132 tasks resolve only **0.016** (§0.5).
Statements scoped to 6–15 tasks are directional; only the 132-task control arm supports
benchmark-wide claims.

---

## -1. Executive summary: where the points are, and what to change first

**The short answer.** On this benchmark the remaining points are decided *last* by retrieval
and *mostly* by whether the writer asserts a proposition. Measured on the 132-task control arm
at criterion level (§7h, denominator stated there: 3880 of 9249 criteria carry a quoted span):

| what the writer received | share of criteria | its own mean score |
|---|---|---|
| the span is in the final report (`report`) | 43.5% | +0.503 |
| the span is only in the evidence notes (`notes_only`) | 4.0% | +0.289 |
| the span is only in fetched page bodies (`bodies_only`) | 12.8% | +0.151 |
| the span was never retrieved at all (`absent`) | 39.7% | +0.308 |

Three arithmetic ceilings on that map (bounds, not forecasts): fixing **delivery only** takes
the criterion-level mean from +0.372 to **+0.426**; then making every delivered criterion
*asserted* takes it to **+0.642**; then perfecting retrieval to **+0.719**. So the ordering for
anyone improving a deep-research agent is **assertion (§1) > retrieval targeting (§2) >
delivery (§3)** — and note that the largest single block, +0.216, is the 824 delivered criteria
(21.2% of all) that the judge scored 0 *while the entity was already in the report*.
Intervals for every number in this paragraph, resampled over tasks, are in §7n — where the
retrieval step is the one step that does **not** survive at every dimension.

**1. Assertion first — and make it a generation-time obligation, not a checker.** Of those 824
zeros, **77.7% name an entity that is written in the task statement itself**, and zeros name it
*more* often than full-credit criteria do (80.3% vs 75.0%), while the judge's own words say
"mentioned but not asserted" in 45.1% of them and "…but does not say" in another 36.4% (§7i).
The fix used here is a **requirement ledger seeded by the task statement** (§6e, arm `r4`):
enumerate the task's explicit requirements verbatim, require one declarative sentence per row
carrying the value/date/name/mechanism, treat hedges (`may`, `unclear`, …) as non-assertions,
and audit the ledger against the report before finishing. Do **not** build a lexical checker
for this: three separate instruments failed to target the gap (§7j) — see the rule below.

**2. Retrieval targeting second — change *what* is asked, never how much.** Query volume is
not the lever: on 130 tasks the control arm already issues a median of 38 queries, and
`r(queries, absent) = −0.05` (§7e). The lever is that **0 of 1887 never-retrieved names ever
appeared in an issued query** (§7e) — and only ~11% of them are written in the task statement
(§7d), so neither a fan-out rule nor a harvest/chase loop reaches them. The actionable rule:
**every proper name the task statement contains must appear verbatim in at least one issued
query**, varied by language/abbreviation and paired with enumerative words (`registry`,
`list of`, `schedule`, `comparative table`). Arm `r3` tests exactly this (§6d).

**3. Delivery third — but check the framework's own truncation before blaming the model.** The
chapter bundle reached the writer cut to 20,091 characters while the machine-readable checklist
array fell inside the discarded middle, killing every "did you use the evidence" mechanism
(§10, §13). Fixing it is free and visible in `bundle_delivery.py`; but a confirmed mechanism is
not a confirmed cause — the dose–response was null (§13d), so price it with a delivery-only arm.
Its whole addressable mass is **+0.054** (§7h).

**4. Assume workflow drift and enforce the workflow at runtime.** A strong-instruction agent
reads evidence notes one by one and never enters the chapter pipeline it was told to use.
Telling it more firmly buys only bounded recovery: **10 of 12 completed post-fix reports still
needed a runtime interruption** to get back on the pipeline (§3). Drift is a transient every
trajectory passes through, not a failure mode some fall into — ship the prompt rule *and* the
runtime guard.

**5. Before adding any grounding/provenance rule, measure the ungrounded share of credit.**
Benchmark-wide the control arm earns **19.7% of its `analysis` credit on values absent from its
own notes** (1.1% for `info_recall`), rising to **53.8%** on the hard head of the query file
(§7c, §7c-scale). When a benchmark pays for recalled knowledge as well as retrieved evidence,
provenance discipline is *by construction* a score-for-honesty trade — the R1 arm's `analysis`
fell 0.100 while `info_recall` rose 0.049 (§7b). Either accept the trade explicitly, or license
a **marked fallback** (write the documented public value with an inline marker, §6c).

**6. Price the judge noise and size the arm from it, before spending metered credits.** Per-task
paired-delta sd **0.0457** (pooled) ⇒ 8 tasks resolve 0.045, 12 resolve 0.037, 30 resolve 0.023,
132 resolve 0.011; under the official per-task-macro estimator (sd 0.0654) the same n resolve
0.065 / 0.053 / 0.033 / 0.016 (§0.5). An effect smaller than your arm's resolution is not worth
running: the experiment cannot answer either way. **Always quote the sd with its estimator** — and
note that `arm_verdicts.macro_for` is misnamed (it returns the pooled rate).

**What does not work (measured here, all r ≈ 0):** a facts-coverage gate (r = −0.03); longer
reports (r = +0.02); more search fan-out (r ≈ +0.1, negative when paired); putting the expected
names into the plan (§2, §8); and — for the assertion gap — any lexical instrument (§7j).

**The rule behind the three failed instruments (§7j).** A large, well-located defect is not
automatically *targetable* by the instrument that located it. Existence of a span is a
typographic property (it survives line breaks, table cells, markdown emphasis); assertion is a
propositional property; there is no lexical bridge at the granularity a guard needs. When a
scored population has the entity present but the proposition missing, either do real entailment
or move the fix into generation.

**Instrumentation rules that paid for themselves**, each after a wrong reading: parse paths the
way the consumer parses them (`dr_bench_runner.py:91` reads only the top-level
`final_report.md`, §24); exclude judge `error` rows inside the instrument (§19, §22); count the
string the code actually emits (the guard counter read 0 for hours, §23); never let a
"fully-set-up" comparison differ only in your own missing input (§11, §20b); and confirm each
shared run directory actually contains the artifact stage you are measuring (§27).

---

## 0. The measurement discipline (do this before changing anything)

1. **Judge-free leading indicators must be validated against the judge before you
   trust them.** Two candidates were built and tested:

   | indicator | what it measures | corr. with judge per-task total |
   |---|---|---|
   | df≤5 rare-token recall | "did the rare words from the criterion show up" | r = +0.20 (t = 2.30) |
   | **quoted-span recall** | rubric quotes the required entity by name; does that exact string appear | **r = +0.30 (t = 3.54)**, info_recall **r = +0.43 (t = 5.00)** |
   | facts-coverage gate | "how many retrieved facts are asserted in the report" | r = −0.03 (t = −0.32) |
   | report length | chars / items | r = +0.02 (t = 0.25) |

   Only quoted-span recall is strong enough for a sanity check; none can replace
   the judge for final decisions. But it is free, so use it to catch a broken arm
   in hours instead of after days.
2. **Never let a metric be fooled by citation markers.** Any "the number is in the
   report" check must strip `[...]` first and drop bare years: a spot-check of six
   supposedly-covered criteria found every hit was `[14]`, `[19]`, `2014`, `2024`
   or an unrelated value. This artifact produced a **52.7%** "already in report"
   figure that was really an artifact; after stripping, the honest number was 31%.
3. **Compare criteria pairwise, not just aggregate.** Equal totals can hide a
   large churn (the baseline→p0 arms differed by 0.005 in total while 17.7% of
   criteria flipped). Use a per-criterion transition matrix.
4. **Pin the judge protocol.** Batch size changes the score: the arms here are only
   comparable at the same `--chunk_size` (8), and an append-mode `--out_jsonl`
   silently double-counts on re-runs.
5. **Price the noise, then size the arm from that price — before you run it.** Re-judging the
   *same* 39 baseline tasks with the same protocol (P3.1, pre-registered in §86) gives a paired
   mean delta of `+0.0030` with a per-task **sd of 0.0457** under the pooled estimator; the older
   `n=9` figure of 0.0282 (se 0.0094) is superseded — its own 95% CI is ≈[0.019, 0.054] while the
   n=39 estimate's is [0.037, 0.059]. The **official per-task-macro estimator is noisier: sd
   0.0654**, and re-judging drifts its mean by **−0.0104** on identical reports. With
   `MDD = (z_{.975}+z_{.80})·sd/√n`:

   | matched subset size | pooled sd 0.0457 | official-macro sd 0.0654 |
   |---|---|---|
   | 8 | 0.045 | 0.065 |
   | 12 | 0.037 | 0.053 |
   | 30 | **0.023** | 0.033 |
   | 60 | 0.017 | **0.024** |
   | 132 | 0.011 | 0.016 |

   Consequence, stated before the results arrive: a 12-task matched arm **cannot** confirm an effect
   smaller than ~0.037 (pooled; ~0.053 under the official estimator), so every 12-task verdict in §7
   has to be read as "no effect larger than ~0.037", never as "no effect". It also re-ranks the arms:
   an intervention with a strong mechanism but a plausible ≤0.02 effect is not worth an 8- or 12-task
   round, because the experiment cannot return a usable answer either way — spend the metered budget
   on the effect you can actually resolve, or increase `n` until the effect you care about clears the
   line. (Same family as §12.)
6. **Bracket the instrument's own reading error before you quote a bucket share.** The frozen
   delivery ledger's `present()` is an **ANY-token** test, so every share it printed was a *lenient*
   reading. Re-deriving the identical attribution under a strict paired-context rule (all numeric
   tokens inside one 200-char window) moves held-but-undelivered from **0.0662 → 0.1111** on baseline
   and the report share from **46.68% → 22.70%** — the loss was roughly twice the quoted figure. The
   strict probe hard-asserts that its lenient column reproduces the frozen artifact first, so the two
   ends are one instrument read two ways. Quote the **bracket** (floor *and* ceiling) for any bucket
   share; a permissive predicate can hide half the effect. (§7al.)

---

## 1. Where do missed rubric items actually die?

Classify every missed criterion by the deepest place its required content reached:

Authoritative version — exact quoted-name match, full corpus
(`_analysis/name_loss_trace.py`, **130 tasks / 3561 rubric-quoted names**; every name
is classified by the *outermost* place it reached):

| layer | names | share | meaning |
|---|---|---|---|
| `report` | 1029 | **28.90%** | the exact name reaches the final report |
| `notes_only` | 125 | **3.51%** | in the evidence notes, lost by the writing stage |
| `bodies_only` | 520 | **14.60%** | the page was fetched into `bodies/*.md`, never written into a note |
| `absent` | 1887 | **52.99%** | no fetched page ever contained it |

* writing-side addressable = **3.51%**; retrieval-side addressable = **18.11%**;
  never fetched = **52.99%**.
* So **~71% of the names the rubric asks for never reach the report**, and 64 points of
  that 71 are retrieval-side. Any writing-side prompt work is capped at a ~3.5% ceiling
  — this is why prompt-heavy "write better" interventions read as noise.

A looser rare-token classification (the earlier instrument) said "never retrieved ~30% /
not persisted ~5% / not written ~27% / written but scored 0 ~29%". The two disagree
because the loose match counts a *concept* as retrieved once any rare token co-occurs
(citation numbers and years inflate it). **The strict version is the one that predicts
what the judge scores**: the judge asks for the named item, not the topic.

Two lessons:

* **The same pipeline can look like two different problems depending on the
  strictness of the match.** A loose rare-token match says "27% was retrieved but
  not written"; an exact quoted-name match says only 3.7% was. Both are true: the
  *concept* is usually present, the *required named item* is not. This is why the
  judge keeps scoring 0 — 41% of zero-scored criteria have a reason that says
  "the article discusses it but does not state X".
* **Judge `reason` strings are cheap, high-signal ground truth.** Reading 10 of
  them identified the true failure mode faster than any metric: the rubric is an
  exhaustive checklist, and the report answers at topic granularity.

---

## 2. Interventions that do NOT work (do not spend compute on these)

All three were implemented, measured across 132 tasks, and found uncorrelated
with the judge score:

* **Coverage gates / "assert more of what you retrieved".** A deterministic gate
  measuring the share of note facts asserted in the report reached only
  r = −0.03 with the score, even when restricted to unit-bearing values
  (r = −0.0007). 84% of note numbers are never asserted, and the judge does not
  care about most of them — the denominator is dominated by values the rubric
  never asks about.
* **Writing longer / covering more items.** r(log chars, total) = +0.02; the
  length quartiles score 0.426 / 0.425 / 0.382 / 0.456 — non-monotonic.
* **More search fan-out.** r = +0.11/+0.13, and the paired delta is negative.

Two more were closed **before** any arm, by pre-flight arithmetic rather than by a run:

* **A task-terms assertion checklist** (hand the writer the task's own quoted terms). The writer
  already receives the task text, so the checklist can only re-name what is already in the prompt:
  over p0v2_20's 724 testable held-but-undelivered criteria, only **16.99%** have their full span in
  the task text, and the most generous normalisation gives reach **0.0205** — under the **0.023**
  floor. That reach is *above* the n = 132 MDD80 of **0.0197**, so the binding constraint is the
  decision bar, not power. The loose rule clears only by counting the task restating itself
  (`存量模式`, `差别税率`). Cost of the false positive avoided: **18,744 credits** for a 132-task
  replay. (§7am.)
* **The notes-derived half of that worklist** (already shipped in r11) re-measured judge-free on F1's
  12 replay cells: lenient **2.88% → 3.24%** (+0.65 pp, sd 3.76, MDD80 4.31 pp), strict **19.81%** on
  both arms (+3.98 pp, sd 14.19, MDD80 16.23 pp), and §84's corrected lexical instrument on the same
  cells **84.9% → 78.8%** (6.1 pp *worse*). Null-to-negative on two independent instruments, so the
  132-task replay was not bought. (§7an.)

Corollary: the dominant failure is *specificity of assertion*, not the *quantity*
of evidence or prose.

---

## 3. The main anti-pattern: workflow drift in a strong-instruction agent

The single highest-leverage finding.

**Symptom.** After adding "assert exhaustively" instructions, one agent instance
stopped calling the structured report pipeline (`prepare_chapter_bundle` →
`commit_chapter` → `assemble_draft`) and instead looped on raw evidence reads.
It burned its entire 48-round budget, hit the round limit, and the framework
salvaged a report from the last assistant message:

| | drifted trajectory | healthy trajectory | baseline |
|---|---|---|---|
| `prepare_chapter_bundle` | **0** | 6 | 2–4 |
| `commit_chapter` | **0** | 10 | 2–5 |
| `assemble_draft` | **0** | 1 | 0–1 |
| report bytes | 27,644 | 71,822 | 78,658 |

**Why it happened.** Three prompt-level enablers, all ordinary: the workflow
section said "you are free to adapt, reorder, or skip steps"; the first phase
asked for the evidence index but never for the pipeline status call; and no phase
forbade rebuilding the chapter bundle by hand. Adding a strong "assert
everything" instruction then pushed the model toward "read every note myself
first" — which is unbounded.

**Why it is invisible.** The task still "succeeds": a report file appears, quality
checks pass, and the arm scores. Only a per-tool count reveals that the expensive
structured channel (which also carried a new evidence→claim checklist) was never
touched. It is bimodal, not uniform — in the same run, one task drifted and
another used the pipeline correctly.

**Detection.** Count tool calls per task, and flag any trajectory that produced a
report without calling the pipeline entry point. This is one `grep` away and
should run as an early-warning check while a long arm is still going.

**Fix (two layers, both cheap).**

1. *Prompt:* declare the tool sequence mandatory and say explicitly that only
   *content* decisions are free, with the rationale ("re-assembling evidence
   note-by-note turns a bounded task into an unbounded one while your round
   budget stays in the tens"), plus a per-chapter convergence rule (≤10 tool calls
   of evidence gathering; write as soon as the bundle is in hand).
2. *Code:* a deterministic guard that injects a short reminder once the agent has
   made N evidence-read calls without ever entering the pipeline. Crucially it
   must run **on every model response**, not in the "agent wants to stop" hook —
   in the failing trajectory the stop-hook reflection only fired after the round
   budget was already gone.

**The prompt layer alone does NOT prevent the drift — measured, not assumed.** The first version of
the health monitor counted the literal marker `[WORKFLOW GUARD]`, which is injected into the
reporter's *messages* list and never written to `ms_agent.log`; it therefore reported
`guard injections: 0` for every task and I briefly read that as "the prompt fixed it and the code
guard is dead weight". Counting the callback's own WARNING line instead, on the two post-fix arms
(`r1b`, `r2b`; 12 completed reports between them):

```
arm   task    guard injections   prepare_chapter_bundle calls   report bytes
r1b   task1+        1                      15                     105,438
r1b   task2+        2                       3                      64,183
r1b   task3+        2                       6                      64,835
r1b   task51        1                      13                      58,803
r1b   task52        2                       2                      37,492
r1b   task7         2                       6                      54,519
r2b   (6 reports)  12 total               (2-13 per task)         24,660-67,686
```

The guard fired in **10 of the 12 completed post-fix reports**, typically as
`workflow guard fired (6 evidence reads, 0 prepare_chapter_bundle calls, injection 1/2)` and often a
second time (12 reads, injection 2/2). So even with an explicit "this sequence is mandatory, only
content decisions are free" instruction, the reporter *still* begins by reading evidence note-by-note
in almost every task — and only the runtime interruption turns it back onto the pipeline, after which
the run completes normally (`bundle` 2–15, `assemble_draft` 1–2, 24–105 kB reports).

Transferable rules:

* Treat workflow drift as a **transient state every trajectory passes through**, not a failure mode
  some trajectories fall into. Interrupting it once is enough; predicting which runs need it is not.
* Prompt instructions buy you a *bounded* recovery — a guard that fires is still a guard that had to
  fire, and each interruption costs a round. Ship both layers.
* **Instrument the observable, not the intended effect.** The marker is invisible to the log; the
  callback's WARNING is not. A counter that reads 0 while the code path demonstrably runs is telling
  you about your instrumentation, not about the system — and it can invert a conclusion you are
  about to write into a playbook.

---

## 4. What the evidence supports

Ranked by expected value per unit of engineering effort:

1. **Make the tool sequence mandatory, and enforce it deterministically.** Highest
   leverage observed; the pipeline is what carries every downstream channel
   (bundles, checklists, assembled drafts). §3.
2. **Turn evidence notes into claims at write time, then hand them to the writer.**
   Require every fetched card to end with an explicit itemised `## KEY FACTS`
   list, parse it deterministically (no extra LLM call), and pass it to the
   chapter writer as a checklist. Two cautions learned the hard way:
   * **Model compliance is partial, so the parser needs a fallback.** Measured
     live on a running arm: only **7/14 notes** carried the heading (50%), and it
     was 0/3 on one non-English task; across the earlier pilot it was 76.8%
     overall. Because the parser falls back to the note's `## Content` bullets it
     still returned **14/14 non-empty checklists** — the channel survives
     non-compliance. Accept heading drift too (`### Key Facts`, `**KEY FACTS**`,
     `## KEY FACTS:`, and a CJK body that never translates the heading).
   * **Parse the raw note, not the loaded one.** The note loader strips headings,
     so feeding it to the parser silently yields an empty checklist for every
     note — the bridge looks installed and does nothing.
3. **Enumerate before you search, at the planner level.** If the rubric names
   items ("list the five programmes"), have the planner write the item list into
   its TODO/checklist and delegate searches that name each item, then verify
   item-by-item on receipt. Verified coverage must be by *name*, not by topic —
   "broadly covered" is not covered.
4. **Preserve canonical names verbatim across the pipeline.** The failure is
   usually not "the concept is missing" but "the concept is present under a
   paraphrase". Instruct: copy proper names exactly, do not translate, do not
   abbreviate, and do not downgrade a precise value to a qualitative statement.
   (This was 59% of the "missing" quoted names in the baseline reports.)
5. **Target the specific assertion, not the topic.** The recurring judge reason is
   "discusses X but does not state Y". Prompt for per-item assertions with
   subject + value + period + scope, and require enumerations to be reproduced in
   full rather than summarised.

---

## 5. Reproduction recipe

```
# 1. Establish a frozen control (worktree diff + hashes) before editing anything.
git -C <agent-repo> diff --stat > _freeze/control.diff
sha256sum <the-prompt-and-code-files-you-will-edit> > _freeze/control_hashes.txt

# 2. Run the arm detached, with a log that survives the session.
setsid nohup bash run_arm.sh > _pilot/long_arm.log 2>&1 < /dev/null &
# (deliberately no `pkill -f runner.py` if a second arm shares the cmdline)

# 3. Early warning while it runs (hours, not days).
python _analysis/r1_health.py <run_root>        # per-task pipeline usage flags
python _analysis/r1_watch.py                    # judge-free leading indicator

# 4. Score with a pinned protocol.
score_arm.sh <arm>        # convert -> judge --chunk_size 8 -> aggregate
python _analysis/pair_result.py <baseline.jsonl> <arm.jsonl>   # per-criterion
```

Scripts referenced (all paths relative to the benchmark workspace):
`_analysis/enum_probe.py` (quoted-span recall), `_analysis/r1_health.py`
(per-task pipeline health), `_analysis/r1_watch.py` (live leading indicator),
`_analysis/pair_result.py` (per-criterion transition matrix), `_analysis/score_arm.sh`
(pinned judge), `_analysis/nowhere_trace.py` + `_analysis/gap_taxonomy2.py`
(failure-layer attribution), and inside the agent repo
`projects/deep_research/v2/callbacks/assertion_audit.py` +
`.../fact_coverage.py` (the two coverage metrics that were falsified — kept so the
negative results stay reproducible).

---

## 6. Pre-registered prediction for the R1 arm

Recorded **before** scoring, so the result cannot be rationalised afterwards.

The strict name-level trace caps writing-side gains at **3.51%** of names, and R1's
writing-side changes (exhaustive assertion protocol, claim checklist) act only there.
R1's second change — "enumerate before you search" — raises the agent's own plan-name
coverage from 8.5% to 20.1%, which can only influence the retrieval side indirectly.

* **Prediction:** R1's judge total lands within **±0.02** of baseline (0.4223), while
  its judge-free quoted-span recall moves by more than the judge does.
* **Falsifier:** a gain > 0.03 would mean the binding constraint is not name-exact
  retrieval but something the writing-stage protocol does fix.
* **Why record it anyway:** the arm is also the first run in this project that keeps the
  structured report pipeline intact end-to-end (see §3), so a flat score is still an
  informative result, not a wasted 1.6 days.

### 6f. Task selection is a free power lever — and file order is the worst way to use it

Every arm so far was launched with `--limit N`, i.e. the **first N rows of the task file**. That
window is arbitrary with respect to the mechanism under test. `_analysis/arm_task_selection.py`
(no judge, no credits) ranks the 132 tasks by how much of a chosen mechanism's target each one
carries, using the criterion-level baseline:

| mechanism | target mass (all tasks) | arbitrary window idx 1..12 | top-12 by mass | gain per credit |
|---|---|---|---|---|
| assert (delivered-but-zero) | 824 | 108 (9.0/task) | 408 (34.0/task) | **3.78x** |
| retrieval (`absent`) | 1541 | 97 (8.1/task) | 604 (50.3/task) | **6.23x** |
| deliver (notes+bodies only) | 652 | 82 (6.8/task) | 345 (28.8/task) | **4.21x** |

Top-12 idx per mechanism — assert `47,70,94,102,129,22,68,34,2,43,48,54`; retrieval
`13,126,40,53,95,131,24,33,42,56,91,61`; deliver `58,2,40,112,42,106,54,81,22,70,91,74`. The
single heaviest tasks: assert `idx 47 / task19` (56 of 107 criteria), retrieval `idx 13 /
task6+` (105 of 113), deliver `idx 58 / task23` (75 of 78).

**How to use it.** For a *mechanism* measurement (any of the free instruments, which recompute
everything from the arm's own artifacts) select on mass and say so — the same credits then buy
3.8-6.2x the target events. For a *score* claim, state two limits: the estimate applies to a
high-headroom subpopulation, not to the benchmark; and selecting tasks on their baseline zeros
also selects judge noise, so part of an apparent gain is regression to the mean. The clean
control for a selected window is a fresh run of the unmodified agent on the *same* tasks — the
frozen 132-task baseline is a single draw, not a re-draw.

**The transferable rule:** with metered generation and a free judge, power is bought by choosing
*which* tasks, not by choosing *how many* — and picking them in file order spends the same
credits on the thinnest 12 tasks in the set.

### 6f. Pre-registration for the r5 arm: a note-seeded assertion worklist

The compliance cell of §7m is the one part of the assertion gap that needs no new
retrieval and no entailment judge: **346 criteria (of 3880 = +0.0892) were carried as
prose in the report, scored 0, and their span is present in the agent's own notes.**
The facts were in hand and were not asserted.

Mechanism under test: the assertion protocol in the R1/R2 family asked for
exhaustiveness but never handed the writer a list. `r5` gives it one — a deterministic,
zero-model tool (`report_generator---get_assertion_worklist`) that walks
`evidence/notes/*.md`, extracts the key-fact lines, and returns them numbered, plus a
mandatory `# Assertion Ledger Protocol` that requires every numbered item to appear as
an explicit declarative sentence.

Predictions (mechanism first; score effects are not predicted at n=6):

1. **Use**: the reporter calls `get_assertion_worklist` at least once per task, and the
   returned list is visible in the transcript.
2. **Mechanism**: on the selected tasks, the *prose x notes* zero-count cell shrinks and
   the report-layer zero rate falls by >=5pp against the matched baseline (50.4% on the
   15-idx match).
3. **Score**: paired total on the six selected idx >= +0.023 against baseline. This is a
   direction check only: the judge's per-task sd is 0.0457 (pooled; §86), so a 6-task arm
   resolves nothing below ~0.052, and this arm is a mechanism test.
4. **No honesty regression**: the refusal count must not rise above the r2b level on the
   same tasks.

Falsifiers: the tool is never called; or the compliance cell does not move; or refusals
rise. Any of the three kills the arm without needing a score.

**Selection caveat (methodological).** The six tasks are chosen *by this mechanism's own
mass* (`_analysis/select_tasks.py --mech compliance`), which is legitimate for pricing a
mechanism cheaply but **destroys benchmark-score comparability**: the subset is the
densest exposure of the mechanism, so any effect measured on it is inflated relative to
a uniform sample. Claims from this arm must be phrased as "the mechanism moves X on the
tasks where X is dense", never as a benchmark-level score change.

#### 6f-bis. Pre-flight reach of the r5 worklist (measured, free, before the arm ran)

The r5 mechanism hands the reporter a list of facts it already holds, so its ceiling is
*not* the compliance cell -- it is the part of that cell the extractor can put into the
list. `_analysis/worklist_reach.py` measures that offline on the finished baseline arm
(no model calls, ~1 min for 130 tasks): for every compliance criterion -- score 0,
prose-carried, span present in the agent's own notes -- it asks whether
`ReportTool.get_assertion_worklist()` for that very workdir contains the span, both with
the fact cap lifted and with the shipped default of 120.

| | criteria | reach, uncapped | reach, shipped 120-fact cap |
|---|---|---|---|
| all 130 baseline tasks | 364 | **330 (90.7%)** | **308 (84.6%)** |
| the 6 mass-selected r5 tasks | 155 | 143 (92.3%) | 134 (86.5%) |

Two actionable readings, and one that is only a footnote:

1. **The extractor, not the writer, owns 9.3% of the cell.** 34 compliance facts sit in
   the notes and never reach the list, so no amount of writer compliance can recover
   them. This is a separate, smaller worklist than 7m's and it is fixable inside
   `_extract_key_facts`.
2. **The shipped 120-fact cap costs 22 more (6.1pp of the cell)** -- but only 9 of those
   on the six selected tasks, all of it on the two tasks with 70 and 37 notes. The cap
   binds where a task has many notes, not uniformly. r5 therefore runs under-powered by
   ~6% of its own cell, which is acceptable; a future arm should raise the default
   rather than pretzel the protocol around it.
3. Footnote: this instrument's cell is 364, not the 346 of 7m, because it normalises
   whitespace before matching a span against the notes while `container_support.py`
   matches raw substrings. Same rule, two matching disciplines -- the reach *fractions*
   are insensitive to it (91.1% vs 92.7% on a 12-task smoke), but the cell size is not,
   so quote the definition with the number.

**Pre-flight rule added to the arm-construction checklist.** A deterministic tool that
the *agent* will call must be checked on two paths, and passing one is not evidence for
the other:

* **the frame's output cutter.** `ms_agent/tools/tool_manager.py:_truncate_tool_output`
  bounds every tool result at `MAX_TOOL_OUTPUT_LEN` (20000) unless the *tool instance*
  exposes `max_output_chars`; `report_tool.py:505` returns `SELF_MANAGED_OUTPUT`
  (`math.inf`), and because the budget is read off the instance with `getattr`, every
  tool served by that instance inherits the exemption -- verified by reading the call
  site, not assumed. This mattered: 87.7% of baseline worklists exceed 20,000 chars
  (median 29,030), and the default cutter splices its notice into the *middle*, so a
  truncated worklist would arrive with facts silently missing from the centre -- the
  same shape as the chapter-bundle loss of 16.
* **the smoke test.** Calling the method directly on a real workdir (as the pre-flight
  did) bypasses the cutter entirely. Both paths must be exercised before an arm is
  queued.

## 7. Results

| arm | total | info_recall | analysis | presentation | notes |
|---|---|---|---|---|---|
| baseline (frozen control) | 0.4223 | — | — | — | 132/132 |
| p0 (reverted prompt experiment) | 0.4170 | — | — | — | judge batch 25, not comparable |
| **R1-pre** (assertion protocol + claim checklist + enumerate-first, *bundle truncated*) | 0.4833 → **0.4866** | +0.0498 | **−0.0986** | +0.0118 | matched 15 idx; per-task paired **+0.0033, p=0.79** |
| **R1-post** (R1-pre + bundle fix) | [R1b] | [R1b] | [R1b] | [R1b] | running |
| **R2-post** (R1-post + enumeration sweep + `## NAMES MENTIONED`) | [R2b] | [R2b] | [R2b] | [R2b] | running |

Judge-free read-out so far: quoted-span recall baseline ALL 0.383
(info_recall 0.342) vs p0 0.382 — nearly flat, consistent with the near-flat judge
scores, which is at least evidence that the indicator behaves.

### 7a. R1-pre verdict (2026-11-19 18:15): the prediction held, and that is the finding

Scored on the 15 tasks shared with the baseline (`result_ms_deepresearch_v2_r1.jsonl`;
one of the 15, `idx=2`, came back as `{"error": "batch 8 failed after 10 retries"}` and is
being re-judged — every paired number below is therefore over the intersection of
*scored* criteria, which drops that task).

* **Paired per-task total: 0.4833 → 0.4866 (+0.0033), W/L/T = 8/6/1, p = 0.7905.**
  Pooled over shared criteria: 456/900 = 0.5067 → 466/900 = 0.5178 (+0.0111).
  Both sit inside the ±0.02 judge-noise band measured by `judge_noise.py`.
  **The prompt package alone did not move the score** — exactly the pre-registered
  prediction (§6), and the falsifier (a gain > 0.03) did not fire.
* **But it moved the *composition*:** `info_recall` **+4.98 pp** (306/602 → 336/602)
  against `analysis` **−9.86 pp** (79/213 → 58/213), presentation +1.18 pp.
  Per-dimension paired tests are individually not significant
  (analysis −0.0576, W/L/T 6/6/3, p = 1.00; info_recall +0.0494, W/L/T 8/4/3, p = 0.39),
  so the honest reading is "a real-looking shift measured at a sample size that cannot
  separate it from zero", not "R1 trades analysis for recall".
* **Why this still matters for the design.** The three post-fix arms inherit this prompt
  package. If the analysis-side cost is real, a delivery fix that buys +2 pp of
  `info_recall` will not show up in `total`. The 99 newly-hit items are dominated by
  *explicitly stated* facts ("明确提及…", "明确指出…"), i.e. the assertion protocol
  did make previously-hedged content scoreable — which is the intended channel.
  §7b below is the diagnosis to run before trusting either direction.
* **Reusable lesson:** a flat total is only a null result if the intervention had one
  channel. Here two opposite channels cancelled; the aggregate hides it, and only the
  per-dimension split (or the pre-registration) makes the run interpretable.

### 7b. The `analysis` drop is ONE task, and it is a refusal, not a regression

Before treating "−9.9 pp of analysis" as a property of the prompt package, check its
concentration: `_analysis/dim_shift.py result_baseline.jsonl result_r1.jsonl --dim analysis`
(zero judge credits — it only re-reads two result files).

```
dim=analysis  paired criteria: 213  baseline ones=79  arm ones=58  delta=-21 (-0.0986)
gained 0/-1 -> 1: 17   lost 1 -> 0/-1: 38   held 1: 41   held 0: 117
  idx 9  n=41  gain 3  loss 21  net -18      <- 49% of all gross movement
  top-3 tasks carry 70% of gross movement (9,14,15)
```

By contrast `--dim info_recall` is **diffuse** (top-1 only 17%, top-3 43%: 73 gains
against 43 losses spread over the arm). So the gain is a channel effect and the loss is
an outlier. Reading `idx-9` directly settles what that outlier is:

* baseline `idx-9.md`: 28,965 B, the descriptive-statistics table filled in
  (OVX mean 36.16 / SD 19.03 / skew 5.42 / kurtosis 47.53, VIX 18.02 / 82.69, GVZ 17.36,
  correlation matrix 0.44 / 0.68), so all 21 cells scored 1;
* R1-pre `idx-9.md`: 47,124 B, **more** headings (31 vs 24), and the same two tables
  rendered with **every cell literally `未核验/未找到`** — 35×"未核验", 34×"未找到"
  against the baseline's 0. The arm's own text says the series "在公开渠道存在且覆盖完整，
  但本轮研究环境未能成功下载并逐日重算该序列… 绝不以记忆或估计填充".

The mechanism is in the prompt, and it is a conflict the package introduced:

* pre-existing rule (`reporter/en/gpt5.txt:92-93`): "NEVER fabricate citations or
  sources" + "Do not use common sense to *fill in* unknown specific data … If evidence is
  missing, write **'insufficient / unknown / to be verified'**";
* the R1 additions (`:66-74`, Exhaustive Assertion Protocol) reframe the chapter as "each
  factual claim **carried by the attached evidence**" and rule 7 as "fill every table cell
  **the evidence can support**".

Sharpening "the evidence" as the sole licensed source therefore *widened* the refusal
path: for values that are public knowledge but absent from this run's retrieval, the
writer marks them unverified instead of writing them. The rubric pays for the value, not
for the provenance discipline — so a provenance intervention can lose score while being
strictly more honest.

* **Transferable rule:** before adding an evidence-grounding rule, decide explicitly what
  the agent may do with **values it knows but cannot re-derive this run**. Either allow a
  marked best-effort value ("literature value, not re-derived here") or accept the score
  cost — but do not leave the two rules contradictory, because the writer will resolve the
  conflict toward refusal, and it will do so in exactly the tables the rubric scores.
* **Corollary for measurement:** a dimension-level delta whose top-1 task carries ~half of
  the movement must never be reported as a dimension-level property. `dim_shift.py` is the
  tripwire; run it before writing any sentence of the form "the arm is worse at X".

The refusal count is reproducible, and it travels with the loss:

```
$PY _analysis/refusal_census.py \
  --arm baseline="$BT/report_baseline/ms_deepresearch_v2_baseline" \
  --arm r1pre="$BT/report_ms_deepresearch_v2_r1/ms_deepresearch_v2_r1" \
  --judge baseline="$BT/result_ms_deepresearch_v2_baseline.jsonl" \
  --judge r1pre="$BT/result_ms_deepresearch_v2_r1.jsonl"

arm        tasks  refusals  per task     chars
baseline     132       146      1.11   4557826
r1pre         15       118      7.87    779903
r(delta_refusals, lost criteria) = 0.7508  (n=15)     10/15 tasks refuse more under R1-pre
```

An earlier inline version of this count gave `+0.598`, because it scored the one *unjudged*
task (`idx 2`, `{"error": "batch 8 failed after 10 retries"}`) as "all criteria lost". The
instrument now drops `{"error": ...}` rows itself. A leading indicator that counts an
unjudged task as a total loss manufactures correlation — exclude those rows inside the
tool, not in the reading.

### 7c. How much of the control arm's credit was *ungrounded*? (zero judge credits)

§7b shows the drop is a refusal. The next question is why refusing costs anything — and the
answer prices a whole class of interventions:

```
$PY _analysis/ungrounded_credit.py --evidence notes \
  --runs "$RES/runs_baseline/ms_deepresearch_v2_baseline" --result "$BT/result_ms_deepresearch_v2_baseline.jsonl" --label baseline \
  --runs "$RES/runs_r1/ms_deepresearch_v2_r1"             --result "$BT/result_ms_deepresearch_v2_r1.jsonl"       --label r1pre \
  --tasks "$BT/tasks_and_rubrics.jsonl" --idx 1,3,4,5,6,7,8,9,10,11,12,14,15,16
```

`--evidence notes` means: a rubric value counts as *grounded* only if it appears in the notes
the writer was actually handed (`evidence/notes/*.md`). Earned points that come from values
absent from those notes are *ungrounded credit*.

| arm | dim | earned | ungrounded | share | grounded | missed&ungrounded | written-but-ungrounded |
|---|---|---|---|---|---|---|---|
| baseline | info_recall | 65 | 0 | 0.0% | 65 | 6 | 0 |
| baseline | **analysis** | **26** | **14** | **53.8%** | 12 | 1 | **11** |
| baseline | presentation | 5 | 0 | 0.0% | 5 | 0 | 0 |
| r1pre | info_recall | 70 | 0 | 0.0% | 70 | 5 | 1 |
| r1pre | **analysis** | **4** | **0** | 0.0% | 4 | **19** | 0 |
| r1pre | presentation | 5 | 0 | 0.0% | 5 | 0 | 0 |

Task-level, `analysis` only:

```
baseline idx=9 task4+  earned=21  grounded=7  ungrounded=14  missed=0   written-but-ungrounded=11
r1pre    idx=9 task4+  earned=0   grounded=0  ungrounded=0   missed=18  written-but-ungrounded=0
```

**More than half of the control arm's `analysis` credit was paid for numbers its own notes did
not contain**, and on the decisive task it wrote 11 such numbers and was rewarded for every one
of them. R1-pre declined to write them and forfeited the same points. The `analysis −9.86 pp`
is therefore *not* a capability regression: it is the price of the provenance rule we added.

**Measure this before you add any grounding rule.** If a benchmark pays the same for recalled
knowledge as for retrieved evidence, a provenance rule buys honesty *with score, by
construction* — and any arm without a licensed fallback will look like a regression. The
inverse also holds and is the useful half: if the ungrounded share is near zero, a grounding
rule is free and should be added unconditionally.

Caveats that must travel with the table:

* "grounded in notes" is a **weak** criterion — a 2-digit number coinciding with any number in
  any note counts as grounded. It is a floor on ungroundedness, not a measurement of it.
* `--evidence all` (the default) is **saturated**: the fetched-page store is ~150 markdown
  files, so any 2-digit number appears somewhere and `grounded == earned` for every arm. The
  same script therefore reports 0% ungrounded under `all` and 53.8% under `notes`. The store
  you call "evidence" decides the conclusion — pick the one the writer actually saw.
* Denominators are small (analysis: 26 vs 4). Read the direction and the magnitude, not the
  second decimal.

### 7k. A fourth instrument could not size the assertion gap either — and why that is the point

`_analysis/r4_target_size.py` (zero judge credits) asks the pre-spend question for arm `r4`:
of the report-layer criteria, how many have a *counterpart requirement sentence* in the task
statement? Method: strip the quoted spans from the criterion, tokenise what remains, and take
the best containment against the numbered requirement sentences of `content.task`.

| population | n | mean best containment | >=0.60 | >=0.80 | <0.40 |
|---|---|---|---|---|---|
| score 0 (the assertion gap) | 824 | 0.306 | 104 (12.6%) | 21 (2.5%) | 565 (68.6%) |
| score 1 (control) | 856 | 0.338 | 122 (14.3%) | 25 (2.9%) | 557 (65.1%) |

Read as a *sizing* instrument this fails the same way the other three did: the control scores
**higher** than the gap, so the statistic does not separate the populations it is meant to size.
If read literally as a ceiling it says "only +0.0616 of the +0.216 assertion mass is reachable
by a task-statement-seeded ledger" — but that reading is not licensed, because the criterion
text is a *judge-authored paraphrase*, and a requirement ("explain the historical origins of
land finance") can be satisfied by a fact ("the 1994 reform shifted land revenue to local
governments") that shares almost no vocabulary with it. Low containment is what the task
statement's own level of abstraction *predicts*.

**The transferable rule, which is stronger than the caveat:** a benchmark's criteria are not a
paraphrase of its request. The request names entities and asks for an analysis; the rubric
enumerates *facts about* those entities, most of which are implied by the topic and stated
nowhere. Consequences: (i) you cannot enumerate the grading set from the prompt, so a
"coverage of the request" mechanism (a ledger, a checklist, a facts gate) can never be shown in
advance to reach the whole gap — only run; (ii) every instrument that tries to *locate* the gap
lexically will keep returning nulls (four now: §7b coverage framing, §7i bag-of-words
attribution, §7j sentence-level assertiveness, §7k requirement matching); (iii) the honest
pre-registration for such an arm is *mechanism* predictions (does the ledger exist, do
delivered-but-zero rows fall) with the score effect left as a measurement, not a forecast.

### 7l. The mention/assertion gap is partly a layout phenomenon (first locator that is not a null)

Four lexical instruments returned nulls on the assertion gap (§7b, §7i, §7j, §7k). A *structural*
one does not. `_analysis/mention_context.py` takes the 1687 report-layer criteria (span present
by construction) and classifies every line carrying the span: heading (`#`), table (`|` >= 2),
bullet (`-`/`*`/`1.`), else prose. Each criterion is labelled by its **strongest** context
(prose > bullet > table > heading).

| population | n | prose | bullet | table | heading |
|---|---|---|---|---|---|
| score 0 (the gap) | 732 | 448 (61.2%) | 75 (10.2%) | 135 (18.4%) | 74 (10.1%) |
| score 1 (control) | 808 | 561 (69.4%) | 39 (4.8%) | 98 (12.1%) | 110 (13.6%) |

Prose share 61.2% vs 69.4%: two-proportion z = 3.4, p ~ 0.0007. Per dimension the split is
sharper for the two scored dimensions that matter — `info_recall` 60.3% -> 77.1%,
`analysis` 67.9% -> 84.3% — and *inverted* for `presentation` (48.6% -> 34.5%, because headings
and tables are what that dimension rewards). So: an entity that enters the report only through a
table cell, a bullet, or a heading is materially more likely to be judged "mentioned, not
asserted".

**Causal direction, honestly.** The container is best read as a *marker of thin evidence*: when
the agent cannot support a value it still needs the entity for structure, so it becomes a
heading or a table stub. The actionable rule is therefore conditional: *every table/heading
entity that the evidence does support must also appear in at least one asserting prose
sentence* — which deliberately excludes the unsupported ones, because asserting those trades
honesty for score (§6c, the refusal census) and the value may simply not be in the store.

**Rule:** when the target of an intervention is "the writer did not say it", classify *where*
the mention lives before blaming the writer's prose: containers (table/heading/bullet) carry
about a third of the gap (28.6% vs 16.9% non-prose), and a layout-plus-assertion rule reaches
them without an entailment checker.

**Addendum: what the assertion protocol actually moved (matched 15 idx).** `mention_context.py
--idx` restricts both arms to the same 15 tasks r1pre was judged on:

| arm | gap n | prose | bullet | table | heading |
|---|---|---|---|---|---|
| baseline (matched) | 102 | 67 (65.7%) | 19 (18.6%) | 13 (12.7%) | 3 (2.9%) |
| r1pre | 107 | 85 (79.4%) | 8 (7.5%) | 14 (13.1%) | 0 (0.0%) |

The gap does not shrink (102 -> 107); its **carriage** moves: non-prose 34.3% -> 20.6%, almost
all of it bullets. Two consequences. (i) The Exhaustive Assertion Protocol operates on *how* an
entity is carried, not on whether the fact is known — which is exactly why its score effect was
small (+0.0174) while its mechanism effect was large (delivered-but-zero 50.4% -> 42.3%). (ii)
The *discriminating* number must come from the full set: on this 15-task subset the control is
65.7%/67.0% prose and the gap/control separation disappears, so a matched-subset run can only
support within-gap claims (carriage shares, delivered-but-zero counts), never the
container-vs-prose contrast itself.

### 7m. Where the assertion gap actually sits: carriage x evidence support (and a correction to §7l)

`_analysis/container_support.py` joins the two instruments: carriage (§7l) against whether the
span is in the arm's **own notes** (its curated evidence), only in fetched **bodies**, or
**nowhere**. Baseline, 130 tasks, report-layer criteria:

| carriage | score | n | in notes | only bodies | nowhere |
|---|---|---|---|---|---|
| prose | 0 (gap) | 448 | **346 (77.2%)** | 34 (7.6%) | 68 (15.2%) |
| prose | 1 (control) | 561 | 360 (64.2%) | 71 (12.7%) | 130 (23.2%) |
| bullet | 0 | 75 | 21 (28.0%) | 17 (22.7%) | 37 (49.3%) |
| table | 0 | 135 | 29 (21.5%) | 39 (28.9%) | 67 (49.6%) |
| heading | 0 | 74 | 3 (4.1%) | 34 (45.9%) | 37 (50.0%) |
| heading | 1 | 110 | 4 (3.6%) | 23 (20.9%) | 83 (75.5%) |

Two readings, one of which corrects §7l.

**The fixable mass is prose-borne, not container-borne.** 346 zero-scored criteria are carried in
prose *and* their span is in the writer's own notes: the fact was in hand and the report still
did not assert it. That is 346/3880 = **+0.0892** of the criterion-level mean — 42% of the whole
+0.216 assertion block — and it needs no new retrieval and no entailment checker, only
compliance. Container-borne zeros with notes support are just 53 (+0.0137).

**§7l's container finding is a marker, not a lever.** Container-borne zeros are overwhelmingly
evidence-poor: only 18.7% of the 284 have the span in notes, 31.7% only in fetched bodies and
49.6% nowhere in the store; headings are the extreme case (4.1% notes, 50% nowhere). So the
conditional rule from §7l ("supported container entities must also be asserted in prose") is
correct but tiny (+0.014), and the *unconditional* version would push the writer to assert 231
facts it never had. The container is a symptom of thin evidence, as suspected — the size of the
safe portion is what the join reveals.

**A third population, worth naming:** prose-borne zeros whose span is only in bodies (34) or
nowhere (68) are writer-side *and* evidence-side at once (the notes pipeline dropped what the
fetcher had). Those are the only part of the assertion gap reachable by fixing the
evidence→notes step rather than the writer.

**Rule:** size a writer-side rule by the join (carriage x evidence support), never by carriage or
by evidence support alone. "The entity is in the report" says the writer saw it; "the entity is in
the notes" says the writer had it; only the intersection is a compliance problem, and only the
intersection is safe to demand.

**Addendum: the compliance cell did not move under the assertion protocol (matched 15 idx).**
`container_support.py --idx` on the tasks r1pre was judged on:

| arm | gap prose (in notes) | gap containers (in notes) | gap total |
|---|---|---|---|
| baseline | 67 (53, 79.1%) | 35 (9) | 102 |
| r1pre | 85 (58, 68.2%) | 22 (13) | 107 |

The prose x notes cell — the +0.0892 "you had it, assert it" block — went 53 -> 58, i.e. it did
**not** shrink; the total gap rose slightly and only the carriage mix moved (§7l addendum). So the
Exhaustive Assertion Protocol did not convert available-but-unasserted facts, which is the second
independent reason its score effect was small.

**Design implication — the asymmetry of worklists.** A retrieval worklist must be seeded from the
**task statement** (seeding it from notes is circular: notes are downstream of retrieval, §2/§8).
An assertion worklist must be seeded from the **notes**: for the compliance cell the notes *are*
the evidence the writer holds, and 346 zero-scored criteria are sitting there unasserted. The
hypothesis to test (not a finding) is that the assertion protocol failed because it asked for
exhaustiveness without giving the writer a per-requirement worklist built from its own notes, so
facts that never entered the outline were never re-read. That is the arm to run next; its target
is the join cell, sized at +0.0892, and its mechanism metric is the prose x notes cell itself.

### 7n. Intervals for the quality map — and the one step that is dimension-specific

`_analysis/ceiling_ci.py` re-derives the map from the persisted criterion-level rows, reconciles
it against `results/ceiling_baseline.json` (point estimates match exactly), and attaches 95%
intervals by resampling **tasks** — criteria inside one task share a report, a retrieval pass
and a judge, so criteria are not independent draws.

```
layer map  (n=3880 criteria, cluster bootstrap over tasks, B=2000, seed=20261119)
  mean criterion score       +0.3719   [ +0.3258, +0.4184 ]
  share report               43.48%    [  36.78%,   50.82% ]
  share absent               39.72%    [  32.87%,   46.75% ]
  own mean report            +0.5033   [ +0.4393, +0.5656 ]
  own mean absent            +0.3076   [ +0.2606, +0.3558 ]
  ceiling: fix delivery      +0.4255   [ +0.3789, +0.4710 ]
  ceiling: + assertion       +0.6415   [ +0.5899, +0.6951 ]
  ceiling: + retrieval       +0.7192   [ +0.6719, +0.7657 ]
  paired steps (same resamples):
    assertion step           +0.2160   [ +0.1709, +0.2641 ]
    retrieval step           +0.0777   [ +0.0434, +0.1161 ]
  compliance cell (§7m)        346 / 3880 = 8.92%   [ 6.05%, 12.06% ]
```

Two readings matter more than the intervals themselves.

1. **The ordering survives, but only as a *paired* comparison.** The layer shares are wide
   (report 36.8–50.8%, absent 32.9–46.8%) because task heterogeneity dominates; two overlapping
   marginal intervals say nothing about a *step*. The steps are computed inside each resample,
   which is why "assertion > retrieval > delivery" can be stated at all: +0.216 [0.171, 0.264]
   and +0.077 [0.043, 0.116] both exclude zero.
2. **The retrieval step is dimension-specific; the assertion step is universal.**

   | dimension | n | assertion step | retrieval step |
   |---|---|---|---|
   | `info_recall` | 2927 | +0.2166 [0.1601, 0.2789] | **+0.0884 [0.0455, 0.1368]** |
   | `analysis` | 627 | +0.2616 [0.1658, 0.3555] | +0.0093 [−0.0356, 0.0769] |
   | `presentation` | 326 | +0.1227 [0.0809, 0.1747] | +0.0217 [−0.0130, 0.0602] |

   In `analysis` and `presentation` the retrieval step's interval contains zero — the `absent`
   layer there already scores near the report layer (`analysis` absent own mean +0.4042), so
   "retrieve it" has almost nothing to add once criteria are asserted. **Rule: spend retrieval
   effort only where the absent layer is *worse* than the delivered layer — check `own_mean` per
   dimension before buying retrieval for that dimension.** It is a property of the benchmark's
   rubric, not of the agent, and it is free to check.

**Instrument rules added by this one.** Save the script that produced a headline number: the
quality map was originally computed by an unsaved heredoc, so the deliverable's central claim
could not be re-derived or interval'd until `ceiling_ci.py` re-created it. And when a claim is
about *steps* between nested quantities, compute the step inside each bootstrap resample — the
overlap of two marginal CIs is not a test.

## 8. The plan does not contain the names (why a "coverage" loop must be seeded by sources)

Every arm leaves a `checklist.yaml` in its task directory: the agent's own plan.
Measuring how many of the rubric's exact quoted names appear **inside that plan**
(`_analysis/checklist_coverage.py`) is the feasibility gate for any closed-loop
coverage intervention — a verifier can only chase names the plan already mentions.

| arm | tasks | rubric quoted spans present in the agent's own checklist |
|---|---|---|
| baseline | 132 | **492 / 5805 = 8.5%** (info_recall 6.7%, analysis 7.7%, presentation 18.1%) |
| R1 (`enumerate before you search`) | 6 (first batch) | **83 / 412 = 20.1%** (info_recall 21.8%, presentation 27.3%, analysis 11.6%) |

On the six shared tasks the effect is real but uneven: `task1+` 0/143 → 38/143 and
`task3+` 12/54 → 41/54, while `task7` 17/57 → 3/57 and `task51` 3/69 → 0/69 went the
other way. The mechanism is confirmed at the process level (see §4, item 3): the plan
moves from topic-level prose ("Evidence covers all four countries and the named
programs") to item-level lists (`India: [MGNREGS, PDS/NFSA, IGNOAPS, RSBY / PM-JAY]`).

Three transferable conclusions:

1. **A "coverage checker over the agent's own checklist" is powerless without this
   change.** In the baseline plan the names are simply absent (8.5%), so the loop has
   nothing to verify against. Order matters: enumerate first, then close the loop.
2. **Even after enumeration, parametric recall only supplies ~20% of the names the
   rubric wants.** The remaining ~80% are not in the agent's head; they can only be
   *harvested from what the sources say*. Any closed loop must therefore be seeded by
   **entities extracted from retrieved content**, not only by the agent's prior list.
3. **The strict name-level trace explains the ceiling.** In the 6-task smoke run of
   `_analysis/name_loss_trace.py`: `report` 32.4%, `notes_only` **3.5%**,
   `bodies_only` **14.1%**, `absent` **50.0%**. Retrieval-side losses (14.1 + 50.0 = 64%)
   dwarf writing-side losses (3.5%), so the next intervention is retrieval-side and
   must be name-exact.

### Two measurements that kill the obvious next design

**(a) A "chase the names in your plan" loop is pointless.** Splitting the 1887 never-fetched
names by whether the agent's own plan mentioned them (`_analysis/absent_split.py`):

| absent names | count | share | interpretation |
|---|---|---|---|
| mentioned in the agent's own plan | **9** | **0.5%** | execution gap — a chase/verify loop could fix these |
| never in the plan | **1878** | **99.5%** | discovery gap — re-querying the plan cannot help |

So for 99.5% of what is missing, the agent never knew the name. **A coverage checker over
the agent's own checklist is the wrong instrument** — it verifies exactly the 0.5%.

**(b) Regex entity harvesting is not a usable index.**
`_analysis/entity_harvest_probe.py` over 20 baseline tasks (385,805 raw candidate strings):
even after `count>=2` filtering it still emits **~400 candidates per task**, and it surfaces
only **52%** of the rubric names that are actually present in the bodies. Too noisy to hand
to a model, too lossy to trust. Harvesting must be done **by the model while it reads**, not
by a regex over the corpus.

### The shape this implies for the next arm

If 53% is a *discovery* gap and regex cannot enumerate, then the corpus itself has to
change: the agent must reach **enumerative sources** — the page, registry, comparative
review or "list of …" article that names many items at once — instead of running more
queries for items it cannot name.

Proposed R2 = *enumerative source first + name inventory per source*:

1. **Plan level.** For every "list the X in Y" requirement, require the plan to include at
   least one *enumerative* source (registry / official list page / comparative review /
   "List of …" article) in addition to topical sources.
2. **Note level.** Require each evidence note to carry a `## NAMES MENTIONED` inventory:
   every in-domain named item in the page, verbatim, even when the note's prose does not
   discuss it. This is the model-as-extractor step that (b) shows regex cannot do.
3. **Loop level.** Aggregate the union of noted names per task and hand the researcher the
   "names seen so far" list, so subsequent rounds chase what is *almost* there rather than
   re-deriving queries from the topic.

Chain of reasoning: more enumerative sources → more names in `bodies` → inventory sections →
names in `notes` → names in the `report` (the 3.5% `notes_only` result says notes-to-report
loss is small, so once a name is noted it is usually written).

This is the generic version of what the R1 plan started: turn "cover the topic" into
"account for each name, or record it as not found".

## 9. The R2 arm: make the sources name the items

§8 rules out a closed loop over the agent's *own* plan (99.5% of the never-reached names
were never in that plan). The remaining lever is to make the **sources** name the items,
so the plan is widened by evidence rather than by the model's prior knowledge.

Design (all retrieval-side; R2 = R1 + this delta, run from a separate git worktree so the
R1 arm, which is still spawning sub-agents, is untouched):

1. **Plan layer — the list is a seed, not the plan.** Whenever the query asks for a set of
   named items, the plan must include at least one *enumerative* source: a registry, an
   official list page, a statute's schedule, a standards document, a comparative-review
   table, or a "List of ..." article. Names returned from such a page are merged into the
   TODO and `checklist.yaml`, and the widening step repeats while it keeps yielding names.
2. **Note layer — inventory the page.** Every enumerative card carries a machine-read
   `## NAMES MENTIONED` section listing every in-domain named item on that page, verbatim,
   in the source language, including items appearing only in a table cell or a footnote.
   The heading is an interface, not prose: an item that exists only in the card body is not
   guaranteed to survive downstream.
3. **Loop layer — union back into the plan.** Names seen in returned evidence that are
   missing from the checklist are new requirements, not incidental mentions, and trigger
   targeted follow-up retrieval.

Why an inventory section and not a regex harvest: `_analysis/entity_harvest_probe.py` ran
five deterministic extractors over the fetched page bodies and produced a median of **400
candidates per task** (385,805 raw, 8,000 after a count≥2 filter) while recovering only
**52%** of the rubric names that were demonstrably present in those bodies. Bulk regex
extraction is therefore unusable — the extraction has to happen where the reading happens,
i.e. in the model's own card.

**Pre-registered read-out (judge-free, available well before the judge):**

* `absent` in the name-level trace should fall below **45%** (baseline 52.99%).
* `bodies_only` should hold or rise — more names should be reaching fetched pages.
* `notes_only` should stay near **3.5%** — the writing side was never the binding constraint,
  so an increase there would falsify the diagnosis, not confirm the fix.
* Falsifier for the whole line: if `absent` does not move, the enumeration-sweep instruction
  is not changing what actually gets fetched, and the constraint is upstream of planning.

Re-run: `name_loss_trace.py --runs r2=<repo>/eval/dr_bench/results/runs_r2/ms_deepresearch_v2_r2
--json _analysis/name_loss_trace_r2.json`.

## 10. Check the framework's own truncation before you blame the model

This is the single highest-value transferable lesson from this project, because it can make an
entire experimental arm silently inert while every counter you built says the mechanism fired.

**What happened.** The reporter's chapter bundle carried a deterministic coverage list
(`claim_checklist`) built from the evidence cards. The list was built correctly, appeared in
logs, and the model even returned `claim_checklist_acknowledged: true`. It had never seen a
single entry: the framework truncates every tool result over its budget to
`head[budget/2] + "...[SYSTEM: Output truncated, N chars total, showing first and last 10000
chars]..." + tail[budget/2]`, and the array sat in the discarded middle of a 106 KB payload
(behind the full text of every evidence note). The trailing human-readable note survived,
which is why the model could truthfully say "the bundle mentions a required checklist" and
still never comply. Under-budget payloads are not truncated at all, so the bug only appears
once the payload grows past the threshold -- early small runs look fine.

**Why it is dangerous.** It fails *silently* and *plausibly*: nothing errors, the model's
behaviour is internally consistent, and log-based counters (`chk=9`) keep incrementing. An arm
can burn a whole budget measuring a treatment that was never delivered.

**Detection recipe (do this for any large tool payload).**
1. Measure the length of the message the model actually receives, not the length your tool
   returned; grep that message for the runtime's truncation marker.
2. Assert a *distinctive key* of the payload appears in the model-visible text (here:
   `"claim_checklist":`), not merely the payload's name or a summary line about it.
3. Never accept a side-channel counter (a log line, a tool-call count, an "acknowledged" flag)
   as proof of delivery: those are written by code that runs before truncation.
4. Reproduce it offline: build the largest realistic payload from real data, run it through the
   *real* truncator with the *real* tool object, and check what survives.

**Design rules that follow.**
- Order payload fields by importance, and put the decision-relevant block **first** -- the head
  is guaranteed to survive, the middle is not.
- Bound the payload in the tool itself and declare that fact to the framework (here
  `max_output_chars = SELF_MANAGED_OUTPUT` = `math.inf`), instead of relying on the generic
  cutter.
- Budget the expensive filler (here: full note bodies, ~5.5 KB per card, 11-13 cards per
  chapter) with a degradation ladder, and drop whole low-value items from the end rather than
  letting one fat field evict the high-value block.
- Make truncation **explicit in the payload** (`claim_checklist_truncated`, `notes_omitted`,
  `notes_omitted_note`) so the model can act on what is missing instead of assuming it is whole.
- Split genuinely different consumers into separate tool results: a short "what you must cover"
  result and a bulky "here is the raw evidence" result never fight over one budget.

**Cost of skipping this check.** Two arms (R1: assertion side; R2: discovery side) had been
partly built on a mechanism that was never delivered. That is one silent bug away from a
false-negative conclusion about the intervention itself.

## 6b. Amended pre-registration (2026-11-19 16:45, after the truncation finding)

The original prediction in section 6 assumed the R1 mechanism was delivered. It was not. The
amended, falsifiable predictions on the matched 12-task subset (`task7 task1+ task51 task2+
task52 task3+ task53 task4 task4+ task54 task5+ task55`):

1. **R1-pre ~ baseline** (judge total within the +-0.02 run-to-run band): the treatment never
   reached the model, so no gain is expected. If R1-pre instead shows a large gain, the
   measured effect is not attributable to the checklist and the whole attribution chain needs
   re-examination.
2. **R1b-post > R1-pre** on the name-level `report` bucket (interim indicator) and, more
   weakly, on judge total; the strongest single diagnostic is the in-vivo delivery check
   (`"claim_checklist":` present in the reporter memory, `claim_checklist_truncated` false).
3. **R2b-post >= R1b-post** on `absent` (the discovery channel should convert
   never-retrieved names into retrieved ones) and on the number of rubric names appearing in
   `checklist.yaml`.
4. Any arm differences below the judged-noise floor (+-0.02 per task, measured by re-judging
   the same reports) are not evidence.

**Quantified, per-task proof (pre-fix R1 arm, 20 tasks with a reporter memory).** A checker that
reads the *model-visible* memory (not the logs) found a real `"claim_checklist": [...]` array in
only **1 of 20** tasks; the other 19 carried the truncation notice 2-24 times each and zero
entries. The one exception was the task whose bundle happened to fit under the 20,000-char
budget. So the treatment was inert for 95% of the arm while the log-side `chk=` counter looked
perfectly healthy -- use a delivery check like this whenever a treatment travels through a large
tool result.

## 11. Rotating a credential mid-run (and why reading the code is not verification)

Symptom: two arms were launched, each with its own rotatable key file, yet the balance of the
*shared* fallback key kept falling. The file-based rotation "worked" in every inspection and
was still never used at runtime.

Root cause, in three hops:

1. `searcher.yaml` declares `tavily_api_key: <TAVILY_API_KEY>` -- a literal placeholder.
2. The config loader expands `<NAME>` from the environment (the `extra` map) **at load time**,
   so the in-memory config carries a frozen copy of the old key string.
3. The tool resolves `tool_cfg.tavily_api_key or <rotatable file>` -- the frozen value wins, so
   the rotatable file is dead code. Every child process also inherited the frozen env var.

The transferable rules:

* A secret that must be rotatable belongs to the **process that uses it**, resolved **as late
  as possible** (at client construction inside the child), never expanded into a config at
  start-up.
* If the config may already contain a frozen copy, order the resolution as
  `key-file > explicit config value > env`, not `explicit config value > key-file`.
* Pass the file's value into the child's environment as belt-and-braces at launch, so both
  paths agree even if a third code path ignores the file.
* **Verify by behaviour, not by reading.** The check that settled it: set the env var to a
  deliberately wrong key, pass the literal `<TAVILY_API_KEY>` placeholder as the config value,
  and print what the engine actually resolved. A resolver that "looks correct" had been in
  place for hours and was never called.
* `kill -TERM` on the orchestrator does **not** reap its already-spawned children: they keep
  spending money. Enumerate and kill the children (pattern with a bracket, e.g.
  `cli[.]py run`) before declaring an arm stopped -- and never use a bare `pkill -f` that can
  match the wrapping shell itself.

Cost of getting this wrong in this project: one of three keys was drained to ~1 credit while
the "rotated" arms were believed to be using the others; that key was then unavailable, which
directly reduced how many tasks the experiment could afford.

## 12. Measuring when compute is metered (design the experiment around the budget)

The bench could not be run twice in full, so the design had to be made budget-shaped *before*
launching anything.

* **Price the unit, then the task.** Query the provider's balance endpoint, then time a
  measured burst (we measured 1 credit per basic search, 2 per advanced search, ~1.73 measured
  credits per search end-to-end, and 70-280 credits per task, mean ~142).
* **Rounds over a fixed query file.** `--limit N` selects "the first N of the query file" and
  only then skips what is already done, so raising N monotonically extends a matched subset.
  Both arms using the same N get the same tasks, which makes every later comparison a paired
  one and leaves the option to stop at any prefix.
* **Never let two runners share one output file; never silently reuse a stale row.** When a
  mechanism turns out to be inert, stop the arms and relaunch under **new arm names and new
  output files**, keeping the old rows as a documented pre-fix control. That converts a
  wasted round into the most informative comparison in the study (treatment inert vs treatment
  delivered).
* **Know the noise floor.** Re-judge a subset of the same reports and use the paired mean
  delta as the floor (here +-0.02 per task); treat anything smaller as noise, and report a
  sign test rather than only a mean.
* **Prefer a mechanism indicator to the judge when the judge is expensive.** Name-level
  coverage of the rubric's quoted spans, and "did the checklist entries appear in the report",
  are free, and they were the only reason the truncation bug was caught before scoring.

The single most expensive measurement habit to unlearn: **a log line is not delivery.** Our
health script counted `claim_checklist` occurrences in the log and reported a healthy column
for an arm where 19 of 20 tasks never received a single checklist entry. Count what the
*consumer* actually saw -- read the model-visible message store, not the log.

## 13. How big was the truncation tax? Measured on the *baseline* arm (zero judge credits)

Section 10 showed the mechanism; this section quantifies the damage **on the control arm
itself**, which is what makes it a first-order finding rather than a footnote. The method
reads the *model-visible* message store (`.ms_agent/memory/*reporter_tool*.json`) — not the
logs, not the source — and compares the pre-truncation size quoted in the framework's own
notice with what actually arrived:

```
python _analysis/bundle_visibility.py --runs <runs_root> --csv out.csv
# MARKER_RE = re.compile(r'Output truncated, (\d+) chars total')
```

| metric | baseline arm (132 tasks) |
|---|---|
| tasks that received at least one truncated bundle | **117 / 132** |
| truncated bundle payloads | **395** |
| pre-truncation chars | **16,206,445** |
| chars actually visible to the reporter | **9,036,369** |
| **visible share** | **55.76 %** |
| mean bundle size | **38,071 chars** (max 99,906) |
| mean intended evidence notes per chapter | **10.7** |

Read that as: *the control arm never saw about 44 % of its own chapter evidence.* (**See §13b:
this figure came from a file that also carries delegation-boundary notices, so quote the
per-payload table there instead — the mechanism is unaffected, the number needs re-scoping.**) A single
chapter bundle routinely carried 11–13 note cards (~60–70 KB of note text); the framework
delivered `head[10 000] + notice + tail[10 000]`. One concrete reporter memory
(`baseline/task1+`) held two payloads of 20,091 chars quoting totals of 48,902 and 99,906,
with **0 and 4** distinct note ids visible respectively, against ~14 intended evidence notes
for that chapter.

Three consequences worth carrying to any agent framework:

1. **The fix is itself an intervention.** Section 10's repair (`SELF_MANAGED_OUTPUT` + a
   tool-owned budget) is not bookkeeping: it restores ~44 % of the evidence text. In our
   design it is therefore confounded with the checklist work inside the post-fix arms.
   Attribute with (a) `R1-pre vs baseline` ≈ 0 (the checklist was inert), (b) `R1b vs R1-pre`
   = truncation fix **+** checklist delivery, (c) in-arm mechanism readings
   (`check_delivery.py` "did the payload arrive", `checklist_uptake.py` "was it consumed").
2. **It explains a failure mode usually blamed on the model.** Our baseline's name-level loss
   was 52.99 % "absent" — no evidence of the item anywhere in the trace. Part of that is a
   delivery failure, not a retrieval or reasoning failure. Before designing a better
   retrieval strategy, check whether the evidence you already retrieved ever reached the
   writer.
3. **The diagnostic order generalises.** (i) Write a payload larger than the framework's
   budget on purpose. (ii) Read the *model-visible* store for the truncation notice.
   (iii) Compare quoted total vs received length. (iv) Only then blame prompting.

### 13b. Correction (2026-11-19 17:40): there are **two** truncation sites, and one metric was conflating them

The 55.76 % figure above came from `.ms_agent/memory/*reporter_tool*.json`. That file is the
**researcher's copy of the reporter's transcript**, so it carries notices from two different
sites:

| site | code | `N chars total` means | whose view it distorts |
| --- | --- | --- | --- |
| tool boundary | `ms_agent/tools/tool_manager.py:49-80` — `head[budget//2] + notice + tail[budget//2]`, `budget = tool_ins.max_output_chars or MAX_TOOL_OUTPUT_LEN (20000)` | the full **tool result** | the **calling** agent (the reporter, for a chapter bundle) |
| delegation boundary | `ms_agent/tools/agent_tool.py:1335` — `return self._truncate(str(messages), spec.max_output_chars)` | the child agent's whole **transcript** | the **parent** agent (the researcher) |

Only the first site touches the writer's evidence. So the old number answered a nearby but
different question ("how much of its children's work does the parent never see?"), and in one
arm it produced a plain false negative: `runs_r1b/task51` has **zero** bundle payloads left in
that memory file — the delegation cut removed them — while the reporter's own trace shows
13/13 `prepare_chapter_bundle` results carrying checklists, i.e. delivery was fine.

Corrected instrument — `_analysis/bundle_delivery.py`: classify every string in the
model-visible memory by **shape** (`"notes_content"` / `"claim_checklist"` /
`"chapter_title"`+`"relevant_evidence"`) instead of by file name, then read the notice, the
`"claim_checklist": [` array and its `[xxxxxx]` entries. Measured (zero judge credits):

| arm | payloads visible | truncated | array survived | entries delivered |
| --- | --- | --- | --- | --- |
| **baseline** (132 tasks, full arm) | **142** | **118 (83.1 %)** | n/a (no checklist pre-fix) | 0 |
| pre-fix `runs_r1` (15 tasks) | 16 | 15 | 3 (all in one task, `task6+`) | 170 |
| pre-fix `runs_20` (3 tasks) | 4 | 4 | 0 | 0 |
| post-fix `runs_r2b/task51` | 4 | **0** | **4** | **291** |
| post-fix `runs_r1b` | 0 visible (log: 13/13 with array) | — | — | — |

The baseline row is the clean cross-arm statement, and it is brutally simple: **every truncated
payload came back as exactly 20,091–20,092 chars** (142 payloads: 24 under budget, 118 cut),
i.e. `head[10 000] + notice + tail[10 000]`. Only 58 of the 132 tasks still had any bundle
payload left in that memory file at all, which is why the row is a lower bound.

Counts are a **lower bound** on delivery, because the delegation layer can delete a payload
from that file wholesale (the `runs_r1b` row is exactly that case).

Verdict: the *mechanism* claim in §10/§13 stands and is now confirmed in production — pre-fix
the reporter received `head[10 000] + notice + tail[10 000]` with the checklist **array**
dropped and only `claim_checklist_note` surviving at the tail (`task51`: totals 106 553 /
74 612 / 103 042 → 20 092 chars); post-fix it receives whole payloads (17 267 / 36 035 /
39 913 / 38 889) with every entry. What must be **re-scoped is the number**: do not quote
"44 % of chapter evidence never reached the writer" from the mixed-site file; quote the
per-payload table above. The transferable lesson gains a clause: *when you find a truncation
notice, first find out which boundary produced it* — a framework with nested agents has at
least two, and the file you are reading may belong to the wrong one.

### 13c. Did the delivered checklist get *used*? (`checklist_uptake_log.py`, zero judge credits)

Delivery is necessary, not sufficient: a checklist can arrive intact and still be ignored. The
memory-based `checklist_uptake.py` cannot answer this on finished tasks, because the delegation
layer censors the payload out of `.ms_agent/memory/*.json` (post-fix `runs_r1b/task51` reads 0
entries there while its `ms_agent.log` holds 12). `checklist_uptake_log.py` mines the log
instead: reassemble each `"claim_checklist": [` block from the un-prefixed log lines, regex the
`"[note_id] claim"` entries out (JSON parsing is impossible — the logger inserts `...` and raw
newlines), then count how many distinctive keys of those entries appear in the final report.

| arm | task | entries | keys | keys in report | entry uptake | key uptake |
| --- | --- | --- | --- | --- | --- | --- |
| post-fix `r1b` | task51 | 12 | 19 | 10 | 0.625 | 0.526 |
| post-fix `r1b` | task7 | 23 | 87 | 34 | 0.864 | 0.391 |
| post-fix `r2b` | task1+ | 5 | 2 | 1 | 0.500 | 0.500 |
| post-fix `r2b` | task7 | 16 | 71 | 53 | 1.000 | 0.746 |

Pooled key uptake: `r1b` 44/124 = 0.355, `r2b` 54/89 = 0.607. Pre-fix the same number was 0 by
construction — the array was dropped, so there was nothing to consume (and the honest reading of
the pre-fix arm is "never delivered", not "delivered and ignored").

Caveats to keep attached: only ~2 tasks per arm have both a retrieved checklist and a finished
report; the logger truncates long entries, so a key set is a subset and key uptake is a lower
bound; entry-level uptake (0.63 / 0.86 / 0.50 / 1.00) is the sturdier statistic. This section
establishes **delivery → consumption**; only the judge contrast (`R1-pre` vs `R1b-post`) can
establish consumption → score.

Transferable clause: *measure the artefact where its consumer can see it, not where the
framework happens to store it* — two of the four arms produced false zeros (0 entries / 0
delivered) purely from reading the wrong file.

### 13d. The dose–response is null: a confirmed mechanism is not yet a confirmed cause

`truncation_dose.py` joins the per-payload delivery table with the name-level layers and the
per-task judged total, on the baseline arm (130 tasks with name-level data; 56 with a visible
payload, 74 with none; 118/142 visible payloads cut):

| correlation (n=56) | report_rate | absent_rate | judged total |
| --- | --- | --- | --- |
| truncated payload count | +0.055 | −0.031 | +0.001 |
| delivered share | +0.093 | +0.013 | +0.028 |

Controlling for `log(spans)` leaves the partials at +0.090 / −0.012 / +0.014 / −0.019, i.e. still
nothing. The cleanest contrast the data offers is equally flat: tasks where **no** visible payload
was cut (n=5) score report 0.362 / absent 0.564 / judge 0.446, while tasks where **every** visible
payload was cut (n=41) score 0.345 / 0.508 / 0.461.

Why this is not a refutation, and how to report it: (i) the denominator is censored — 74 tasks
have no visible payload at all, so the x-axis exists only for the sub-sample where the framework
happened to store it; (ii) truncation is near-universal in the tasks that do have payloads
(41/56 fully cut), so there is almost no variance to correlate against; (iii) the outcome is
noisy (judge drift ±0.02, n=56). The honest statement is therefore: **the mechanism is proven
(evidence was cut; post-fix it is not), the causal effect on score is not** — it must come from
the designed contrast (`R1-pre` vs `R1b-post`), and an observational dose–response on the
baseline arm cannot carry that claim.

Transferable clause: *when you find a bug that destroys information, resist the pull to price it
from one arm's variance — price it with an arm that fixes only that bug.* Here that arm is `bf`
(bundle fix, prompts reverted), which is exactly why it exists.

**Robustness check (2026-11-19 18:59).** This table was re-run after both instruments were
switched to the benchmark runner's own report precedence (`final_report.md` first, see
RUNBOOK §24). baseline and r1pre happen to have identical `final_report.md` and
`reports/report.md` for every task in the subset, so the numbers are unchanged; the 53.8 %
is not an artefact of reading the wrong file.

### 7a-bis. Final R1-pre verdict over the complete matched set (15 idx, 2026-11-19 18:35)

`idx 2` failed under the runner's default batching and had to be re-judged standalone with
`--chunk_size 2 --max_workers 1` (RUNBOOK §18), then merged with `merge_results.py`:

```
$PY _analysis/merge_results.py --in "$T/result_ms_deepresearch_v2_r1.jsonl" \
      --in "$T/result_subset_idx2_cs2.jsonl" \
      --out "$T/result_ms_deepresearch_v2_r1_full.jsonl" --drop-errors
```

Authoritative R1-pre artifact: `result_ms_deepresearch_v2_r1_full.jsonl` (15 unique idx, no
error rows). Over the complete matched set:

| view | info_recall | analysis | presentation | ALL |
| --- | --- | --- | --- | --- |
| baseline | 318/689 = 0.4615 | 83/230 = 0.3609 | 75/90 = 0.8333 | 476/1009 = 0.4718 |
| r1pre | 352/689 = 0.5109 | 60/230 = 0.2609 | 77/90 = 0.8556 | 489/1009 = 0.4846 |
| delta | **+0.0493** | **−0.1000** | +0.0222 | **+0.0129** |

Per-task paired (`four_point.py`): `0.4833 → 0.5007`, delta **+0.0174**, W/L/T = **9/5/1**,
**p = 0.4240**.

⇒ The pre-registered prediction ("R1-pre ≈ baseline") still holds: the point estimate is
inside the ±0.02 judge-noise band, and p is nowhere near significance. Including the
re-judged idx 2 moved the estimate from +0.0033 to +0.0174 without changing the verdict.

Analysis movement, decomposed: `gained 18 / lost 41 / held-1 42 / held-0 129`; **top-1 task
(idx 9) carries 46 % of gross movement, top-3 (9, 14, 15) carry 67 %** — so the dimension
delta is an outlier-driven refusal story (§7b), not a capability regression.

#### 7c-scale. The same measurement over the whole benchmark (anti-overclaim)

The 53.8 % figure above is scoped to the 14-task matched subset, which is the *hard* head of
the query file. Running the identical instrument over the complete judged baseline
(132 tasks, `--evidence notes`, no `--idx` filter):

```
baseline  info_recall   earned=733  ungrounded=8   ( 1.1%)  grounded=725  written-but-ungrounded=6
baseline  analysis      earned=71   ungrounded=14  (19.7%)  grounded=57   written-but-ungrounded=18
baseline  presentation  earned=41   ungrounded=1   ( 2.4%)  grounded=40   written-but-ungrounded=0
```

⇒ Benchmark-wide, roughly **one analysis credit in five** is earned on a value the arm had no
note for, and `info_recall` is almost fully grounded (1.1 %). The phenomenon is real but is
**concentrated in the hard early tasks**, where its share rises to ~54 %.

**How to read this.** Quote the scale with the subset it came from. "Over half of analysis
credit is ungrounded" is a statement about 14 tasks, not about the benchmark; the defensible
benchmark-wide statement is "≈20 % of analysis credit, ≈1 % of info_recall credit". Both
point the same way for the design decision (measure the ungrounded share before adopting a
grounding rule), but only the second survives a reader who checks the whole set.

#### 7d. Where the `absent` names are NOT (2026-11-19 19:30, zero judge credits)

`name_loss_trace.py` says ~half of all rubric-quoted spans never appear anywhere in the
task workdir (`absent`). Before designing anything to recover them, check *where they are
not*, because the three candidate stories need three different fixes: a planning gap, an
execution (chase/verify) gap, or a retrieval-coverage gap.

Instrument: `_analysis/absent_by_plan.py` (generalizes the older `absent_split.py`, which used
`checklist.yaml` as the "plan" corpus, to read the researcher's own `search_plan_*.md` files).
Matched 6 tasks, `spans=256` per arm, so 1 span = 0.39 pp:

| corpus the name was searched in | baseline | r1pre | r1b | r2b |
| --- | --- | --- | --- | --- |
| `absent` spans (denominator) | 128 | 127 | 120 | 117 |
| the agent's own `search_plan_*.md` | 0.8 % | 0.0 % | 0.0 % | 0.0 % |
| the agent's own `checklist.yaml` | 0.0 % | 0.8 % | 0.8 % | 0.0 % |
| the task question (`prompt` + `content`) | 11.7 % | 10.2 % | 10.0 % | 6.8 % |
| the raw `search_result_*.json` (what the API actually returned) | 0.8 % | 1.6 % | 0.0 % | 0.0 % |

**Vacuity check first.** A 100 % "not in the plan" reading is worthless if the plan files do
not exist, so count them: every task in every arm has a `checklist.yaml`, and `search_plan_*.md`
counts are baseline 1–5, r1pre 2–5, r1b 0–4, r2b 0–5 per task (2 empty cells out of 24). The
corpus is real; the finding is not an empty-corpus artifact. (Same failure family as §13e and
§23: an instrument that reads 0 or 100 % is usually telling you about itself.)

⇒ The `absent` bucket is **≈99 % "never planned, never asked, never returned by the search
API"**. That makes it a **query-stage coverage gap**, and it rules out three tempting fixes:

* reporter-side rules cannot touch it (the name never entered the report pipeline at all);
* a harvest → chase → verify loop cannot touch it (there is nothing to chase — the name was
  never in the plan, the checklist, or any returned result);
* enumerating the *question's* entities cannot do much either (only ~10 % of absent names are
  literal question entities; the rest have to be discovered from the sources).

The only levers that can move it are the ones that change **which queries get issued** —
broader, differently phrased, or entity-class-targeted queries. Measured effect of the R1/R2
interventions on this bucket: `absent` 50.00 % → 45.70 % (r2b), i.e. −4.3 pp, the single
largest movement any arm produced. **Design consequence for R2:** the planned harvest/chase
loop targets the wrong bucket; spend the arm on query generation instead.

**Full-scale confirmation (all four corpora, 130 tasks, 2026-11-19 19:52).** Re-ran the
instrument with `--source all` over the whole baseline trace
(`spans=3561`, `absent=1887`):

| corpus | files | absent names found | share |
| --- | --- | --- | --- |
| `question` (prompt + description) | 130 | 205 | 10.9 % |
| `search_plan_*.md` | 392 | 6 | 0.3 % |
| `checklist.yaml` | 130 | 9 | 0.5 % |
| `raw` (every fetched page body) | 28 202 | **0** | **0.0 %** |
| at least one of the above | — | 206 | **10.9 %** |
| none of the above | — | **1681** | **89.1 %** |

So benchmark-wide, **89 % of the rubric names the baseline never reports were never asked
for in the question text, never written into a plan or checklist, and never returned by any
query the agent issued.** The remaining 11 % are mostly names the task statement itself
contains — i.e. the agent was handed the name and still did not search for it.

*Instrument note (cost me a false negative):* `raw` first read only `<work>/search_result_*.json`,
which is a ~1 KB stub — 198 files for 130 tasks. The real payload lives in
`<work>/.ms_agent/web_search/<stamp>/bodies/*.md` (28 551 files). With the stub corpus `raw`
reported 0.3 % from an almost empty corpus; with the bodies corpus it reports 0.0 % for the
right reason. Same family as §13e/§23/§24: **check that the corpus you are searching is the
artifact you think it is before reading any share off it.**

#### 7e. Query **volume** is not the lever either (2026-11-19 19:35, zero judge credits)

The agent's own record of what it asked the search API is the per-search manifest,
`<work>/.ms_agent/web_search/<stamp>/manifest.json`, whose `query` field is the verbatim
query string and whose `rows[]` are the returned hits. `_analysis/query_coverage.py` joins
that corpus against a `name_loss_trace.py` trace. On the full baseline arm (130 tasks):

```
queries=5094 (unique 5092, 39.2/task)   fetched_rows=28160
absent spans=1887   of which appear verbatim in some issued query = 0 (0.0%)
queries/task: min=11  median=38.0  max=94
r(queries, absent)       = -0.0521   spearman = -0.0618
r(queries, spans)        = +0.0527
r(queries, absent_share) = -0.0671   spearman = -0.1047
```

Two conclusions, each of which closes off a design:

1. **0 of 1887 missing names ever appears in any query the agent issued.** The agent does not
   fail to find these names — it never asks for them. This is the query-stage counterpart of
   §7d, and it agrees with it: the same names are absent from plans (0.3 %), checklists
   (0.5 %) and the entire fetched corpus (0.0 %).
2. **Query count does not predict missingness** (r = −0.05, ρ = −0.06, n = 130), and the arm
   already issues a median of 38 queries per task (max 94). So "search more", "raise the
   fan-out" or "add rounds" cannot close this bucket; the earlier paired result that fan-out
   correlates ~+0.1 with nothing (and negatively in the matched pairs) says the same thing.

⇒ A query-side arm has to change **what is asked** (which entities, categories, synonyms,
language variants) and not **how often**. Concretely, the lever is the `search_plan_*.md`
`Round N:` mechanism, or a searcher-side rule that forces per-sub-problem *category sweeps*
(e.g. enumerate each programme/agency/instrument the task names and query each by name).
Since 11 % of the missing names are handed to the agent in the task statement itself, the
cheapest testable rule is: **every proper name the task statement contains must appear in at
least one issued query.**

*Instrument note:* `query_coverage.py` reads manifests, not `ms_agent.log`. The log's 17 993
`search`-mentioning lines are truncated `[tool_calling]` JSON blocks and cannot be replayed as
a query list; `search_result_<slug>.json` at the task root is **not** a search result at all
but a 1 KB stub of the task brief (`task_id` / `research_objectives` / `questions_to_answer`).

## 6c. Pre-registration for the `pf` arm (2026-11-19 19:15 — the arm has NOT been launched)

**Arm.** `pf` = R1b plus rule 8 (`Documented-public-value fallback`), applied by
`_analysis/apply_pf.py` into worktree `$B/ms-agent-pf` (branch `exp-pf`, frozen as
`_freeze/pf_{head.txt,only.diff,hashes.txt}`). Everything except the reporter prompt is
byte-identical to R1b. It is therefore the *only* difference between `pf` and `r1b` other
than sampling, which is what makes it a clean test.

**Hypothesis under test.** The `analysis` loss of the R1 family is caused by an
**authorization conflict in the writer**: the exhaustive-assertion protocol pushes toward
asserting each rubric item, while the standing no-fabrication rule forbids asserting
anything not in the evidence, so the writer resolves the conflict by refusing (`未核验`,
`insufficient`, `to be verified`). Evidence for the conflict: on `idx 9` both arms lack the
table values in their evidence, baseline fills all 18 cells anyway, R1 refuses 70 times, and
`r(Δrefusals, lost criteria) = +0.7508` across 15 tasks.

**Predictions (recorded before the run):**
1. **Refusals fall.** On the matched tasks, `refusal_census.py` should show pf materially
   below r1b/r1pre (baseline 1.11/task; r1pre 7.87/task on the hard head). Predict pf ≤ 3/task.
2. **`analysis` recovers.** Dimension rate on the matched subset: r1b/r1pre ≈ 0.26 → predict
   pf ≥ 0.31 (i.e. at least half of the baseline gap of ~0.10 recovered).
3. **Fallback must not cannibalise retrieval.** `info_recall` for pf ≥ r1b − 0.02.
4. **Marking discipline holds.** `written-but-ungrounded` rises by design (pf writes licensed
   values), but the marker string (`公开文献值` / `documented public value`, unverified-value
   label) must appear next to the value in the report, and **no fallback value may carry a
   citation** — a fallback with `[n]` means rule 8's constraints failed.
5. **Total may be unreadable.** Recovering 0.10 of `analysis` is worth only ≈ 0.023 of the
   pooled total (analysis is 230/1009 ≈ 23 % of the matched criteria), which sits at the
   n = 12 MDD of 0.023. So the verdict rides on predictions 1–4, not on the total.

**Falsifier.** If pf's refusal count does *not* drop relative to r1b, the authorization
hypothesis is wrong and the `analysis` loss must be re-attributed (next candidates: the
searcher-side KEY-FACTS requirement changing what the notes contain, or judge noise).

**Measurement order (cheapest first, zero judge credits):** refusal census → marker grep in
`final_report.md` → `ungrounded_credit.py --evidence notes` on the matched idx → judge
`analysis` dimension on the matched subset.

**Single-variable check (19:20).** `diff -rq` between the R1 tree and the `pf` tree shows exactly
one differing file under `projects/deep_research/v2`: `prompts/reporter/en/gpt5.txt`; the
`ms_agent/` library trees are identical, and the only other differences are two untracked
diagnostic scripts (`callbacks/assertion_audit.py`, `callbacks/fact_coverage.py`) that no yaml
references (`reporter.yaml:68` registers `callbacks/reporter_callback` only), so they are inert.
`grep -c 'Documented-public-value'` = 0 in the R1 prompt, and rule 8 is present at
`gpt5.txt:76` plus the rule-8 carve-out at `:100` in `pf`. So `pf` vs `r1b` isolates the
authorization change.

## 6d. Pre-registration for the `r3` arm: name-complete querying (2026-11-19 19:50)

**Why this arm exists.** §7d and §7e together locate the largest single bucket. Of 3561 scored
names in the baseline trace, **1887 (53.0 %) never appear in `final_report.md` at all**; of those,
89.1 % are absent from *every* corpus the agent produced (question text, `search_plan_*.md`,
`checklist.yaml`, fetched bodies), and **0 of 1887 ever appears in any query the arm issued** —
while that same arm issued a median of 38 queries per task. So the bucket is not "searched and not
found"; it is "never asked for". An arm that raises fan-out, rounds or report length cannot move it
(§7e, and the fan-out/coverage results in §7a–c). The only lever that can is *targeting*.

**Arm.** `r3` = `r2` plus two prompt edits, applied by `_analysis/apply_r3.py` into the copied tree
`$B/ms-agent-r3` (60 MB copy of the `r2` tree, i.e. R2b's exact code):
* `projects/deep_research/v2/prompts/searcher/en/gpt5.txt` — new mandatory
  `# Name-Complete Querying Protocol`: inventory the task's proper names/instruments/institutions/
  places/periods first; **every inventory name must appear verbatim in at least one issued query**;
  one *variant* query per name (official form / acronym / English / source language); pair names
  with enumerative source words (`registry`, `list of`, `schedule`, `audit report`, `statistics`,
  `comparative table`, `site:gov`); record in the plan's `Round N:` lines which names each round
  covers, and query every name not yet asked for before finishing; explicitly **re-targeting, not
  more queries**.
* `projects/deep_research/v2/prompts/researcher/en/thinking.txt` — one delegation bullet
  (`Name-complete querying.`): every delegation carries the exact names, and the Searcher must
  report for each name either the query that carried it or "not queried".

**Single-variable check.** `diff -rq $B/ms-agent-r2 $B/ms-agent-r3` (excluding `.git`,
`.tavily_key`, `__pycache__`) lists **exactly those two files**; `_freeze/r3.diff` is the full
unified diff (47 lines) and `_freeze/r3.sha256` the hashes of the frozen copies. Cost: +2 389 bytes
on the searcher prompt, +543 on the researcher prompt.

**Predictions (fixed before launch).**
1. **`absent_in_query` > 0 and large.** On the matched idx set, the share of missing names that
   appear verbatim in some issued query must rise from **0.0 %** to at least **40 %**, and the
   number of *inventory names never asked for* should fall toward zero.
2. **`absent` share falls.** `name_loss_trace.py` `absent` share must drop by at least
   **5 pp** versus R2b on the same tasks (R2b = 45.7 % on the 6-task subset; a 5 pp move is ~13
   spans of 256).
3. **Query count does not blow up.** `queries/task` must stay within **±25 %** of R2b's, i.e. the
   arm must buy coverage by re-targeting rather than by volume. If query count rises by more than
   1.25× while `absent` barely moves, the patch has been read as a volume rule and the finding is
   that *prompt-level targeting is not the binding constraint*.
4. **No precision collapse.** `info_recall` must not fall (matched subset, judge): name-carrying
   queries should not cost recall elsewhere, and `report`/`bodies_only` shares must not regress.

**Falsification.** If `absent_in_query` stays near 0 % the query-side hypothesis is instrument
error, not a finding (the searcher would simply have ignored the protocol — check the plan's
`Round N:` lines for evidence that the inventory was ever written). If (1) and (2) hold while (4)
fails, the transferable rule changes from "ask for the names" to "ask for the names *and* keep a
precision guard", which is itself the result.

**Sequencing and budget.** `_analysis/chain_pf_r3_bf.sh` (K2 only, one arm at a time) runs
`pf` (12 tasks) → `r3` (12 tasks, threshold ≥1900 credits) → `bf` (8 tasks) only if still funded.
Measured burn ≈142 Tavily credits/task; K2 remaining was 3920 at 19:42, so `bf` is expected to be
skipped for lack of funds — it is a diagnostic arm (prices the truncation fix), not the main line.

**Comparator measured before launch (2026-11-19 19:55).** `query_coverage.py` on the arm that r3
actually builds on: `r2b` (idx 1-9, 9 tasks, 324 queries = 36.0/task, median 35, max 61) has
`absent_in_query = 0 / 129 = 0.0 %`; `r1b` likewise 0 / 132 = 0.0 %. So prediction (1) is a
0 % -> 40 % claim against a measured zero, not against an assumption. The per-task correlation
between query count and missing names is uninterpretable at n=9 (r1b +0.82, r2b -0.21, the sign
flips between arms); quote the whole-arm 130-task value (r = -0.05) instead.

### 7f. Name coverage on the post-fix arms — and a measurement trap that flipped its sign (2026-11-19 19:55, zero judge credits)

**The trap.** The runner creates a task directory the moment it starts a task, and the trace walks
directories, not finished reports. Tracing an arm that is still in flight therefore counts every
report-less task as "all of its spans absent". Comparing a complete arm against in-flight arms gave:

| arm | tasks | spans | report | notes_only | bodies_only | absent |
|---|---|---|---|---|---|---|
| baseline | 12 (complete) | 354 | 36.72 % | 3.39 % | 11.86 % | 48.02 % |
| r1b | 9 + **3 in flight** | 354 | 28.06 % | 10.45 % | 12.24 % | 49.25 % |
| r2b | 9 + **3 in flight** | 354 | 30.51 % | 11.02 % | 12.15 % | 46.33 % |

Read naively that says *the interventions report fewer required names than the untouched baseline*
— the intervention arms' three missing reports (idx 10–12, `task54`/`task5+`/`task55`) supply all of
the difference. `name_loss_trace.py` now skips report-less tasks by default and prints
`skipped N task(s) with no report yet (unfinished round)`; `--keep-incomplete` restores the old
behaviour for deliberate use. The same guard belongs on every instrument that walks a run tree
(`query_coverage.py`, `absent_by_plan.py`, `ungrounded_credit.py`): **a directory listing is not a
list of results.**

**The corrected comparison** (idx 1–9, present and non-empty in all three arms, 277 spans each):

| arm | report | notes_only | bodies_only | absent |
|---|---|---|---|---|
| baseline | 31.77 % (88) | 3.25 % | 13.36 % | 51.62 % (143) |
| r1b | 33.94 % (94) | 3.97 % | 14.44 % | 47.65 % (132) |
| r2b | **38.99 % (108)** | 2.53 % | 11.91 % | **46.57 % (129)** |

Paired per task against baseline: r2b report **+6.67 pp** (sd 6.02, wins/losses 6/0) and absent
**−6.51 pp** (0/5); r1b report +2.99 pp (4/1) and absent −4.40 pp (0/6). So the enumeration patches
*do* move the writing-side buckets, R2 more than R1, and no task gets worse on `report` for r2b.
Caveat to state whenever these shares are quoted: idx 5/7/8 carry 7/4/3 spans respectively, so the
aggregate is dominated by idx 2/3/4/6/9 — always show the per-task table beside the aggregate.

### 7g. Delivered is not asserted: the criterion-level join (2026-11-19 20:10, zero judge credits)

`_analysis/criterion_layer_score.py` joins the two measurements we had kept apart. For every rubr
criterion it extracts the quoted spans, classifies each by the outermost layer it reaches (report /
notes_only / bodies_only / absent), takes the outermost layer of the criterion, and pairs that with
the judge's score for that same criterion. Full baseline arm, 130 tasks, 3880 criteria:

| outermost layer | n | mean score | scored 1 | scored 0 |
|---|---|---|---|---|
| `report` (span literally in `final_report.md`) | 1687 | +0.5033 | 856 | **824 (48.8 %)** |
| `notes_only` | 156 | +0.2885 | 45 | 111 |
| `bodies_only` (fetched, never persisted) | 496 | **+0.1512** | 77 | 417 (84.1 %) |
| `absent` (never fetched anywhere) | 1541 | +0.3076 | **479** | 1057 |

Restricting "delivered" to *every* quoted span of the criterion present in the report gives n=1144,
mean +0.5699, and still **482/1144 = 42.1 % scoring 0**; restricting further to criteria whose
shortest span is >=16 characters (so an accidental two-character or bare-year match cannot manufacture
a delivery) gives n=377, mean +0.5252, **46.9 % scoring 0**. The zero rate is not a short-string
artefact.

**The judge's own reasons say what is happening.** Bucketing the 129 delivered-but-zero criteria on
the matched 15-task subset: 62.0 % English + 21.7 % Chinese reasons are of the form *"the article
mentions X but does not state that Y"*; only 16.3 % are anything else. Representative:
`明确指出‘土地财政’模式源于1994年的分税制改革…` -> span `土地财政` is in the report, reason
*"文章提到1994年分税制改革以及土地出让收入基本留归地方，但没有明确说该改革将土地收入划归地方"*.
So the delivery metrics measure whether the **entity** arrived; the criterion asks for a
**proposition**, and half the time the entity arrives without the proposition.

**`bodies_only` is worse than never fetching at all** (+0.1512 vs +0.3076): evidence that was read
into a page body and then lost before it became a note cannot be asserted, while a criterion the agent
never saw at least gets whatever its pretrained knowledge supplies. This is the bucket a truncation
or delegation bug destroys, and it prices the fix: moving half of the 496 `bodies_only` criteria into
`notes_only`/`report` would be worth about `496 * 0.5 * (0.50 - 0.15) / 3880` = **+0.022 total** —
the same order as the n=12 noise floor, i.e. a diagnostic-arm-sized prize, not a main line.

**Matched 15-task comparison, baseline vs r1pre (R1 = assertion protocol), 476 criteria each:**

| metric | baseline | r1pre |
|---|---|---|
| mean criterion score | +0.4013 | **+0.4727** |
| `report` layer: n / mean / zero rate | 256 / +0.4883 / **50.4 %** | 291 / +0.5498 / **42.3 %** |
| all spans delivered: n / mean / zero | 205 / +0.5463 / **44.4 %** | 237 / +0.6118 / **35.4 %** |
| delivered & span >=8: n / mean / zero | 150 / +0.4800 / **50.7 %** | 179 / +0.5810 / **37.4 %** |
| never retrieved: n / mean | 128 / +0.3750 | 116 / +0.4224 |
| `bodies_only`: n / mean | 56 / +0.1429 | 62 / +0.1935 |
| earned while never retrieved | 49 | 49 |

Read this against the judged verdict for the same 15 tasks (+0.0174 total, p=0.42): the assertion
protocol **did** work at the mechanism level — 35 more criteria became fully delivered, and the
delivered-but-zero rate fell 9.0 pp (44.4 -> 35.4) — while the ungrounded-credit count stayed at 49,
so it bought honesty rather than hallucination. What caps it is the size of the bucket it cannot
reach: on this subset 128/476 = 26.9 % of criteria were never retrieved at all (39.7 % at full scale),
and writing rules cannot move them. A writing-side intervention on this benchmark is therefore
bounded by roughly `1 - absent_share`; retrieval-side work is where the remaining mass is, and it has
to change *what* is asked rather than how much (section 7e).

**Upper-bound warning.** `earned while never retrieved` overstates ungrounded credit. Some of those
spans are *fragments* of a longer quoted phrase (e.g. `'s wage to access services under`,
`Invisible Barriers (Lack of Legal Documentation`), and the report states the substance in other words,
so the exact-substring test misses it. Quote this number as an upper bound.

### 7h. The mass map: where the remaining points actually live (2026-11-19 20:12, zero judge credits)

`criterion_layer_score.py` labels every judge criterion by the *outermost* layer its quoted spans
reach, and the layers partition the criteria — so the benchmark's mean score is exactly
`Σ (layer share × layer's own mean)`. That makes the unexploited mass readable directly, per dimension,
without running anything.

Baseline, over the 3,880 criteria that quote at least one span (mean **+0.3719**):

| layer | share | own mean | contribution |
|---|---|---|---|
| `report` (span is in the report) | 43.48% | +0.5033 | +0.2188 |
| `notes_only` (in notes, never in report) | 4.02% | +0.2885 | +0.0116 |
| `bodies_only` (fetched page, never in notes — incl. truncation losses) | 12.78% | +0.1512 | +0.0193 |
| `absent` (never fetched at all) | 39.72% | +0.3076 | +0.1222 |

Three arithmetic counterfactuals (bounds, **not** forecasts — they assume perfect execution):

1. **Fix delivery only** (every `notes_only` + `bodies_only` criterion reaches the report and scores
   what report-layer criteria score today): **+0.4255**. The whole delivery problem — notes coverage,
   chapter bundles, payload truncation — is worth **+0.054**.
2. **Then fix assertion** (every delivered criterion scores 1): **+0.6415**. Worth another **+0.216**,
   and it is the single largest bucket in the map: 824 delivered-but-zero criteria = 21.2% of all
   criteria. Their judge reasons are 83.7% "entity present, proposition not stated" (§7g).
3. **Then fix retrieval** (every `absent` criterion reaches report-layer quality): **+0.7192**.
   Unrealized mass 0.274, of which 0.189 is the gap between "we state *something* about it"
   (absent criteria already score +0.3076, largely from pretraining) and report-layer quality.

So the ranking is **assertion > retrieval > delivery**, and every intervention this project built
(bundle truncation fix, `claim_checklist`, bundle re-packing) attacked the third one. That is the
structural explanation for the nulls in §7c/§7d/§29 — they were correct fixes aimed at ~+0.05 of mass,
and the reason the writing-side intervention (R1, §7g) moved the mechanism by 9–20pp yet the score by
only +0.0174 is that it can only reach `notes_only` + `bodies_only` + the report layer's zeros, and the
`absent` bucket is out of its reach entirely. **A writing-side intervention's score ceiling is
≈ 1 − absent share** (26.9% on the matched 15 idx, 39.7% over the full benchmark).

Per dimension:

| dim | n | mean | report share / mean | absent share / mean | delivery / assert / retrieval ceilings |
|---|---|---|---|---|---|
| `info_recall` | 2927 | +0.3256 | 40.76% / +0.4686 | 41.10% / +0.2535 | 0.3802 / 0.5968 / 0.6852 |
| `analysis` | 627 | +0.3796 | 45.77% / +0.4286 | 38.28% / +0.4042 | 0.4192 / 0.6808 / 0.6901 |
| `presentation` | 326 | +0.7730 | 63.50% / +0.8068 | 30.06% / +0.7347 | 0.7851 / 0.9078 / 0.9295 |

`info_recall` is where the retrieval and assertion mass both sit; `presentation` is already near
saturation; `analysis` keeps scoring through the `absent` layer (+0.4042!) because analytic criteria
tolerate argued-from-nowhere answers far better than recall criteria do — which is also why an honesty
intervention costs the most there (the R1-pre `analysis` drop, §7b).

**Denominator — always state it.** Only 3,880 of the 9,249 criteria over the 130 judged tasks (42.0%)
quote at least one span and can therefore be layered by this instrument (`info_recall` 6865/2927
= 42.6%, `analysis` 1651/627 = 38.0%, `presentation` 733/326 = 44.5%). The other 58% — coverage,
structure and prose criteria with no quotable span — are invisible to it. `+0.3719` is the mean over
the quote-bearing subset, **not** the official `total`, which is `Σ ones / Σ all criteria` over every
criterion. Never present one as the other.

Artifact: `_analysis/results/ceiling_baseline.json` (per-dimension shares, own means, and the three
ceilings, computed from `criterion_layer_baseline.json`).

### 7i. The zeros were named in the task, discussed in the report — and still not asserted

Two more zero-credit measurements on the 824 report-layer zeros (the 21.2% bucket that §7h prices at
+0.216, the largest single mass in the map).

**(1) The target was given, in the task text itself.** Matching each criterion's quoted spans against
the task prompt (case- and whitespace-insensitive substring):

| layer | criteria | span also appears in the task prompt |
|---|---|---|
| `report` | 1687 | **1310 (77.7%)** |
| `notes_only` | 156 | 31 (19.9%) |
| `bodies_only` | 496 | 65 (13.1%) |
| `absent` | 1541 | 142 (9.2%) |

and inside the report layer, **zeros are if anything *better* named than ones** (662/824 = 80.3% vs
642/856 = 75.0%). So the delivered-but-unasserted criteria are not obscure extras the agent had to
discover: four out of five of them are written into the task statement, and by construction the report
already talks about them (that is what puts them in the `report` layer). "The agent did not know what to
cover" is dead as an explanation for this bucket; what is missing is the **proposition**, exactly as the
judge reasons say.

**(2) The judge's language is a near-perfect discriminator, and it is uniform.** Bucketing the report
layer's judge reasons by whether they contain an explicit "not stated" negation (`未明确`/`没有指出`/
`does not state`/`not explicitly`/…) and/or a "mentioned" verb (`提到`/`说明`/`mentions`/`discusses`/…):

| bucket | report-layer **zeros** (n=824) | report-layer **ones** (n=856) |
|---|---|---|
| mentioned-not-asserted | **372 (45.1%)** | 6 (0.7%) |
| negation only | **300 (36.4%)** | 21 (2.5%) |
| mention only | 64 (7.8%) | 335 (39.1%) |
| other | 88 (10.7%) | 494 (57.7%) |

**97.5% of the ones carry no negation at all, and 81.5% of the zeros carry one.** The two populations
are separated by a lexical cue the judge uses consistently, which means (a) the reason field is a
usable training signal for a judge-free proxy, and (b) the failure is stated in one sentence: *the
report touches the subject and does not assert the proposition* ("文章提到1994年分税制改革…，但没有明确说
该改革将土地收入划归地方"). The same cue in Chinese and English, with one asymmetry: zh zeros are
dominated by mentioned-not-asserted (63%) and en zeros by negation-only (47%) — English reasons more
often omit the "it does mention" concession.

**(3) NULL — a vocabulary-containment proxy does not attribute the gap.** `assertion_gap_source.py`
strips the quoted spans out of each criterion and measures how much of the remaining content vocabulary
(ASCII words + CJK bigrams) is present in the report versus in the notes. It was built to split the
zeros into "the writer dropped a proposition it had" versus "the evidence never carried it". It does not
work: containment is ~identical for zeros and ones (report 0.652 vs 0.641; notes 0.636 vs 0.579 — zeros
slightly *higher*), so the control fails and the 3.5%/35.9% split it prints is not interpretable. Keep
the one thing it does establish — the missing propositions' vocabulary is in the notes at least as often
for zeros as for ones, i.e. the naive "the notes were too thin" story is not supported — and treat the
script as a documented null, not a result.

**What this implies for the next intervention.** Coverage-shaped fixes are exhausted (§7c-ish facts
gate, §7g assertion protocol, name coverage §7f all moved mechanism without moving the score much). The
zeros are anchored on entities the *task statement* names, so the checkable object is a per-entity
**assertiveness** requirement derived from the task text, not from the notes: for each requirement the
prompt states, the report must contain a declarative sentence asserting it — and a hedge like "可能 /
或 / 尚不清楚 / may / unclear" does not count. That is a different intervention from the failed
facts-coverage gate (which was seeded by retrieved notes and checked coverage, not assertion), and it is
the mechanism pre-registered as R4 in §6e.

### 7j. Three instruments could not target the assertion gap (and what that means)

The 824 report-layer zeros are the single largest recoverable mass in the map (+0.216 of +0.348 total
headroom, §7h). Three attempts to target them, all zero-credit:

1. **Coverage framing** — 77.7% of report-layer criteria are named verbatim in the task statement, and
   zeros are named *more* often than ones (80.3% vs 75.0%) (§7i). Dead.
2. **Bag-of-words attribution** (`assertion_gap_source.py`) — containment of the criterion's leftover
   vocabulary in the notes versus the report is identical for zeros and ones (notes 0.636 vs 0.579).
   Dead: it cannot attribute, and it also kills the "the notes were too thin" explanation.
3. **Sentence-level assertiveness** (`assertion_guard_probe.py`) — a declarative-and-unhedged sentence
   carrying the span: fires on 32.8% of the positive control, and 49% of the control has no
   span-bearing sentence at all, because span presence is formatting-level while assertion is
   proposition-level.

**The transferable rule.** A mass being large and well-located does not make it targetable by the same
instrument that located it. Entity-level instrumentation (delivery layers, name coverage) measures
*where* the points are; when the failure is "mentioned but not asserted", only proposition-level
entailment or a generation-time obligation can act on it. Expect string matching to fail here, and
budget for the fact that "just tell it to assert more" is the intervention that follows — a prompt
change, whose effect must be measured on the score, not on a checker.

This is also why the R1 assertion protocol moved mechanism (delivery→report zeros −9.0 pp, `notes_only`
zero rate 72.2%→14.3%) without moving the score much (+0.0174, p=0.42): it *did* convert mentions into
assertions for the criteria it could reach, and the reachable mass excludes the `absent` 39.7%.

## 6e. Pre-registration for the r4 arm: the task-statement requirement ledger (2026-11-19 20:18)

**Arm.** r4 = r2 + one edited file, `projects/deep_research/v2/prompts/reporter/en/gpt5.txt`, adding
`# Requirement Ledger Protocol (Mandatory)` (3683 chars, 20284 -> 23967 chars) immediately before
`# Evidence Usage and Re-ranking Rules`. Tree `$B/ms-agent-r4` (copy of `$B/ms-agent-r2`, 60M);
`diff -rq --exclude=.git --exclude=.tavily_key --exclude=__pycache__ ms-agent-r2 ms-agent-r4` lists
exactly that one file. Frozen: `_analysis/_freeze/r4_reporter_en_gpt5.txt`, `r4_apply_r4.py`, `r4.diff`
(52 lines), `r4.sha256` = `1c3d7af93e259f7ad9dd5fc568ce0ef2d56d920496f03e8eefa0fe16fc5ab16e`. Patch script
`_analysis/apply_r4.py` reproduces it (`--check` first). Launcher: `launch_round.sh r4 12 3`;
queued behind the running chain by `_analysis/chain_r4.sh` (needs >= 1500 credits, else logs ABORT).

**Why this seed and not the notes.** R1's assertion protocol was seeded from the evidence the Searcher
returned, which is why it converted the criteria it could reach and no more. Round 11 measured that
77.7% of report-layer criteria are named verbatim in the *task statement*, and that the zeros are named
there *more* often than the ones (80.3% vs 75.0%) while only 9.2% of the never-retrieved `absent` spans
are. The ledger is therefore seeded by the task, and rule 6 forbids seeding it from the notes.

**Predictions (12 matched tasks, idx 1-12, judged with `--chunk_size 8`).**
1. **Primary, mechanism:** the `report`-layer zero rate falls by >= 5pp versus r2b on the shared idx set
   (baseline reference on the shared 15 idx: 129/256 = 50.4%).
2. **Primary, score:** matched-subset total rises by >= 0.023 (the n=12 MDD) or, failing that, the
   per-task paired W/L is at least 8/2. A "+0.0174 p=0.42" outcome is a null, as it was for R1-pre.
3. **No hallucination tax:** the `absent` share does not rise and `earned-but-never-retrieved` does not
   rise (r1pre held it flat at 49 criteria), because rule 5 requires marking the missing value rather
   than inventing it.
4. **No refusal tax:** the judge-free refusal census does not rise above r2b's 10.50/task, because rule
   3 says a hedge is not an assertion *and* forbids diluting a confirmed fact into one.
5. **Ledger exists:** `reports/requirement_ledger.md` is present in the run directory and its line count
   scales with the task statement's requirement count (a zero-length or missing ledger means the arm
   was not actually exercised and the run cannot be used as evidence).

**Falsifiers.** `report`-layer zero rate unchanged => the assertion gap is not a prompt-adherence
problem and no prompt-side intervention can collect the +0.216; `absent` share rising => the ledger
bought assertions with invention, which is worse than the zeros; refusal census rising => the honest
marking rule prices assertions out, which would make the mass uncollectable under any honest policy.

## 7o. Cross-family replication: the same gap in seven independent agent families (2026-11-19 21:2x, zero credits)

Everything above describes one family. The transferable claim needs other
agents on the same tasks, and the benchmark ships them: `DRB2-dataset/` holds
the **full report sets of seven third-party systems** over the same task list
(Doubao-DeepResearch 127, GPT-o3-DeepResearch 132, Gemini2.5-Pro-DeepResearch
132, Gemini3-Pro-DeepResearch 129, Grok-DeepSearch 131, Perplexity-Research 132,
Qwen-3-Max-DeepResearch 130 — in `.md`, `.docx`, `.html`, `.pdf` respectively).

Their evidence stores were never shipped, so the layer map degenerates to
`report` / `absent`. But the *span* question is fully computable, and
`_analysis/cross_family_spans.py` scores every framework with the same
`norm()` + `spans_of()` as our own instruments, so ms-agent appears in the
same table (our numbers reproduce exactly: any-span 1687/3880 = 43.5%).

| framework | span presence | criterion any-span | criterion all-span |
|---|---|---|---|
| Gemini2.5-Pro-DeepResearch | 41.0% | **47.7%** (1850/3880) | 32.1% |
| GPT-o3-DeepResearch | 42.8% | **47.6%** (1845/3880) | 32.9% |
| Gemini3-Pro-DeepResearch | 42.4% | 46.5% | 32.2% |
| Doubao-DeepResearch | 42.6% | 46.1% | 32.1% |
| Perplexity-Research | 40.1% | 44.8% | 30.2% |
| **ms-agent v2 baseline** | 38.3% | **43.5%** (1687/3880) | 29.5% |
| **ms-agent v2 p0_v2_20** | 38.2% | 43.6% | 29.8% |
| Qwen-3-Max-DeepResearch | 36.5% | 43.3% | 28.4% |
| Grok-DeepSearch | 33.6% | 37.1% | 24.5% |

Four readings:

1. **The gap is a property of the task, not of one agent.** Nine systems, six
   independent vendors, the whole field sits between 37.1% and 47.7%; the best
   system in the set still fails to carry the rubric's own quoted vocabulary
   into its report for **more than half** of the criteria it is scored on. So
   "the points are in the writing stage" is not an ms-agent defect that a
   ms-agent-specific patch fixes — it is where this benchmark keeps its mass.
2. **Span presence predicts score in every family we can score.** Joining
   per-task span presence with per-task official totals: GPT-o3
   `r = +0.2151` (n=130), ms-agent p0_v2_20 `+0.2572`, ms-agent baseline
   `+0.2993`. The sign and rough size transfer; ms-agent happens to have the
   tightest coupling, which is consistent with its reports being shorter and
   more rubric-shaped.
3. **Our arms sit mid-pack, slightly below the median.** Baseline is 6th of 9
   on the criterion measure. The arms we have been tuning (report/absent split,
   assertion protocol) sit inside the field's spread, not above it — so the
   headroom our own map reports (assertion step +0.216) is headroom the *whole
   field* has, not a local artifact of a weak baseline.
4. **Reading caution.** The seven sets were produced by other systems on the
   same tasks with (presumably) the same rubric file, and three are shipped in
   non-markdown formats, so extraction differences are possible; the any-span
   and all-span columns were checked to be stable under the format converters
   we used. Do not compare their *scores* to ours: the shipped
   `agg_scores_*.csv` is a single GPT-o3 run and ms-agent's numbers come from a
   later judge configuration.

**Portable rule.** Before claiming a diagnosis is transferable, find the
benchmark's own shipped outputs of other systems and run the same instrument
over them. A benchmark that publishes its dataset usually publishes the reports
it scored, and those are enough to turn "our agent fails at X" into "the task
family fails at X".

### 7o-bis. Which dimension carries the gap, in every family (2026-11-19 21:16)

Same instrument, split by dimension. Criterion any-span (rubric own vocabulary
present in the report), with span presence in parentheses:

| framework | info_recall | analysis | presentation |
|---|---|---|---|
| GPT-o3-DeepResearch | 43.6% (36.9) | 46.9% (40.3) | **84.4%** (75.3) |
| Gemini2.5-Pro-DeepResearch | **44.3%** (36.4) | **52.8%** (45.0) | 67.8% (60.2) |
| Perplexity-Research | 39.6% (33.0) | 47.8% (41.0) | 85.3% (74.5) |
| Doubao-DeepResearch | 42.9% (38.5) | 45.8% (39.4) | 76.1% (66.7) |
| Gemini3-Pro-DeepResearch | 43.1% (36.8) | 43.2% (36.5) | 83.1% (76.4) |
| **ms-agent v2 baseline** | **40.8%** (34.2) | 45.8% (38.9) | **63.5%** (58.1) |
| **ms-agent v2 p0_v2_20** | 41.7% (34.9) | 41.9% (35.5) | 63.5% (57.9) |
| Qwen-3-Max-DeepResearch | 41.5% (34.6) | 46.1% (39.2) | 54.5% (43.7) |
| Grok-DeepSearch | **35.6%** (30.0) | **32.1%** (27.7) | 59.9% (57.8) |

Two readings, and they point in **different directions**:

1. **`info_recall` is the field-wide bottleneck.** Nine systems, six vendors,
   and the whole spread is 35.6%–44.3% — a 8.7pp band with no system anywhere
   near covering half the criteria. This is exactly the dimension that carries
   the mass (2927/3880 = 75% of all criteria), so "no one asserts the fact the
   rubric asks for" is a property of the task family, not of an agent.
2. **`presentation` is where systems differ, and where ms-agent specifically
   underperforms.** The band there is 54.5%–85.3% (30pp), and our arms sit at
   63.5% while the leaders sit at 83–85%. Unlike reading 1, this is a *relative*
   deficit with identified exemplars: the benchmark ships four systems that do
   it ~20pp better on the same tasks.

**Practical rule.** When you have only your own arm, the largest gap and the
largest *recoverable* gap look identical. Adding other families' outputs
separates them: parse the gap by dimension, then compare each dimension against
the field's spread. The dimension where all systems cluster is a task property
(budget it, don't heroically attack it); the dimension where the spread is wide
and you are at the bottom is where a fix has demonstrated precedent.

### 7o-ter. The deficit has a demonstrated size: field-parity headroom is +0.047, and it is all task-stated structure

The cross-family corpus also answers "how much of our gap has anyone actually
closed on these same tasks?" — a *demonstrated* target, as opposed to the
counterfactual ceilings of §7h. For every criterion with at least one quoted
span, compare ms-agent baseline's any-span against the seven third-party sets:

| dimension | criteria | ours | field ≥5/7 hit, we miss | we hit, field ≤1/7 | ratio |
|---|---|---|---|---|---|
| info_recall | 2927 | 40.8% | 107 (3.7%) | 35 (1.2%) | 3.1 : 1 |
| analysis | 625 | 45.9% | 30 (4.8%) | 13 (2.1%) | 2.3 : 1 |
| presentation | 326 | 63.5% | **45 (13.8%)** | **2 (0.6%)** | **22.5 : 1** |
| total | 3878 | — | **182 (4.7%)** | 46 (1.2%) | 3.96 : 1 |

*Verified 2026-11-25 by `_analysis/external_gap.py`: the forward direction reproduces to the unit
(**182 = 4.69 % = +0.0469** at ≥5-of-7; dimensions 107 / 30 / 45) and the presentation asymmetry
reproduces exactly (**45 vs 2 = 22.5 : 1**). The reverse totals the original one-off run printed
(50 = 35/13/2) do not reproduce — the same "≤1 of 7" rule gives **46 = 33/11/2**, so quote
**182 : 46 = 3.96 : 1** as the total asymmetry. Per-dimension presentation and the entire forward
direction are unaffected; the 4-criterion residual traces to the original 3,878-criterion denominator.*

182 criteria = **+0.047 total score** (each criterion is 1/3880 ≈ +0.00026) if
our reports merely matched what the field already demonstrates on the same
tasks. That is smaller than the counterfactual ceilings but it is the only
headroom here with seven existence proofs attached.

Two readings:

1. **The deficit is systematic, not noise.** The asymmetry runs the same way in
   all three dimensions, and it is extreme exactly where the requirement is
   most explicit: presentation, 22.5 : 1.
2. **What the field does that we do not is literal task-stated structure.** The
   presentation items we miss while ≥5 third parties satisfy them read like
   specifications, not insights: *"The final output must be divided into three
   main sections with clear headings: 'Technical Survey', 'Performance
   Comparison' …"*, *"the table should include three columns: 'Policy Name',
   'Issuing Body', 'Level'"*, *"must contain exactly three tables, one for each
   technical category"*, *"'Health Outcome Category' must distinguish 生理指标 /
   心理指标 / 饮食指标"*. The info_recall misses are the same shape: specific
   named rows and citations (*"include Yang et al. 2012 in the Depth
   Information methods survey table"*, *"the market share table must include the
   row for 'Japan (2020)'"*).

**This reframes the r4 arm.** §36 said the arm's size could not be established
from the task statement (a null result from lexical targeting). The cross-family
join establishes it differently: **152 of the 182 criteria (45 presentation + 107
info_recall) are satisfied by most of the field and named almost verbatim in the
task statement.** So r4's honest pre-registration now has a demonstrated target:
the requirement ledger should move precisely the criteria that the task states
explicitly and that the field demonstrably meets.

**Rule.** A counterfactual ceiling answers "what if we were perfect"; a
cross-family comparison answers "what has someone already done on this exact
task". Only the second one prices a fix with evidence rather than with hope.

### 7o-quater. The field's advantage is the task's own labels -- and it is one-sided

§7o-ter priced the gap with the rubric. This prices the same gap with nothing
but the task statement: extract the quoted literals that the task demands in a
*structural* context (a sentence mentioning section / part / table / column /
row / heading), then check every system's report for them. No judge, no rubric,
no LLM.

`_analysis/structure_compliance.py` finds **334 required structural literals
across the 132 tasks** and delivers these rates:

| system | required literals delivered |
|---|---|
| Perplexity-Research | 293/334 = 87.7% |
| GPT-o3-DeepResearch | 278/334 = 83.2% |
| Gemini2.5-Pro-DeepResearch | 278/334 = 83.2% |
| **ms-agent baseline** | **266/334 = 79.6%** |
| Gemini3-Pro-DeepResearch | 251/334 = 78.2% |
| ms-agent p0_v2_20 | 263/334 = 78.7% |
| Doubao-DeepResearch | 249/334 = 75.7% |
| Grok-DeepSearch | 207/334 = 62.7% |
| Qwen-3-Max-DeepResearch | 205/334 = 61.4% |

The discriminating set is one-sided, exactly as in §7o-ter: **23 literals (6.9%)
are delivered by ≥5 of the 7 third-party systems and missed by us; 0 (0.0%) go
the other way.** They are the mandated headings and labels themselves -- *"AI
Transparency"*, *"AI Explainability (XAI)"*, *"Traditional Shared
Decision-Making (SDM)"*, *"体力活动与久坐行为水平汇总表"*, *"各国数字化发展历程回顾"*,
*"生理指标 / 心理指标 / 饮食指标"*, *"external review requirements"*, *"market
oligopoly risk"*. p0_v2_20 also misses 11 of the 23, so this is not one arm's
style.

**Why this matters more than its size.** A literal the task names is the one
requirement class whose fulfilment does not depend on what the search returned:
you can title a section "AI Explainability (XAI)" without retrieving anything.
Every other deficit in this project is gated by `absent` evidence (39.7% of
criteria). So this is the only headroom with both an existence proof *and* no
retrieval dependency -- and it is native to the writer.

**Rule.** When an external comparison is available, split your deficit into
(a) requirements the task states verbatim and (b) requirements it implies.
Category (a) is where the field beats you and where a fix is cheap; category (b)
is where retrieval binds and no prompt will save you. Getting this backwards is
how a team spends a quarter on search and ships the same score.


### 7o-quater-bis. Where the demonstrated headroom actually is (criterion-level split)

The 182 criteria that >=5/7 field systems deliver and ms-baseline misses split by fixability:

| dim | total | structural & wording missing (vocabulary present) | structural & content absent | non-structural & vocabulary present | non-structural & absent |
|---|---|---|---|---|---|
| presentation | 45 | 18 (40.0%) | 25 (55.6%) | 1 | 1 |
| info_recall | 107 | 43 (40.2%) | 18 (16.8%) | 35 (32.7%) | 11 (10.3%) |
| analysis | 30 | 9 (30.0%) | 5 (16.7%) | 6 (20.0%) | 10 (33.3%) |
| **all** | **182** | **70 (38.5%)** | **48 (26.4%)** | 42 (23.1%) | 22 (12.1%) |

- **70/182 = 38.5% is a writing rule**: the required section/label machinery is missing while the
  vocabulary is already in the report (e.g. `The report strictly organizes content into three sections:
  'GBER Types and Comparison', ...`). No retrieval is involved; the fix is to use the task's own labels
  as the section/table/column/row names.
- **48/182 = 26.4% is evidence-bound**: the task names a structure whose content we never retrieved.
  No prompt fixes these; they belong to the retrieval budget.
- The remaining 64 are content criteria whose vocabulary overlap can be satisfied by *framing* words
  ("in the ... section"), so read their split as indicative only. The literal-level instrument is the
  near-decisive form of the same test: 334 quoted structural literals -> 23 one-sided misses, 19 of them
  label-only (§7o-quater).

Artifact: `_analysis/results/miss_split.json`.

## 7p. Four prescriptions, four measured nulls — and what the nulls are worth

Every prescription in `TRANSFERABLE_OPTIMIZATIONS.md` §4 was implemented as its own arm (own checkout,
own round, own judge run), then compared paired against baseline rows restricted to the same task ids.
Resolution on subsets this small is **0.023** (§6), so anything below that is noise.

| arm | what was built | tasks | paired judge Δ | the layer it targeted | fingerprint that the patch ran |
|---|---|---|---|---|---|
| r1b | enumerate-before-search + evidence-card KEY FACTS + assertion checklist | 12 | +0.0000 | report-layer name coverage 31.8→33.9% | checklist emitted 12/12 |
| r2b | + extend-the-list / enumeration sweep | 12 | +0.0177 | 31.8→39.0% | sweep tool-call counts |
| r5 | deterministic assertion worklist + assertion-ledger protocol | 6 | +0.0078 | prose-but-unasserted cell 155/439→154/439 | worklist 6/6 tasks, guard fired 6× |
| r3 | name-complete querying | 6 | +0.0211 | `absent` 75.7→73.4% | `## NAMES MENTIONED` in 4/6 notes |

Lessons that outlive these four arms:

- **Report a mechanism null only with its fingerprint.** Otherwise "the mechanism did not help" and "the
  mechanism was never wired up" look identical. r5 is the clean case: the tool was called in 6/6 tasks,
  the guard fired, the bundle pipeline ran — and the target cell moved by one criterion.
- **Enrich the target before you believe the null.** The r5 subset's target cell runs 35.3% versus 8.9%
  across all 132 tasks; the r3 subset's `absent` runs 75.7% versus 39.7%. Measuring in a flat region
  produces nulls that mean nothing.
- **Watch the compensating loss.** Every arm that gained `info_recall` lost `presentation`; at this
  scale the dimensions trade against each other rather than adding up.
- **A verified bug fix is not a score win.** The bundle truncation was real (142 bundles, 118 truncated,
  0 carrying the checklist) and fixing it changed delivery shapes but not the score. Keep the fix,
  demote the claim.
- **Prompt-level budget is 0–2pp; structural change is the remaining route.** Phrasing the instruction
  more forcefully moved the target layer by ≤2.3pp in four independent tries. What has not been tried at
  equivalent scale is changing *what is delivered* (per-claim bundles) and *what is obligatory*
  (a deterministic list of claims that exist in the notes but not in the report).

Operational traps re-confirmed this round (host down overnight, four days lost):

- A WSL/host restart kills runners, chains and watchers silently; `uptime -s` distinguishes "the job died"
  from "the box rebooted". Re-launch watchers after every restart — nothing auto-resumes.
- **A chain stage must assert its artefact, not its exit code.** `chain_resume.sh` printed `pf finished`
  for a stage that produced 0 raw rows, because it waited on the process rather than the output. The fix
  is a row-count assertion after the runner exits (`raw >= limit`, else `STAGE-FAILED`).
- **Each arm's checkout needs its own `.env`.** `ms-agent-pf` was missing one; the launcher's `. .env`
  failed, the round ran on ambient env and then died twice with `openai.APIConnectionError`. Copy the
  `.env` from a sibling tree and re-verify by a live smoke call before blaming the patch.
- Distinguish a dead endpoint from a dead patch with a 10-second curl: `POST /v1/chat/completions` with
  the arm's model name (`gpt-5.6-terra`, not `gpt-5` — the wrong name returns `model_not_found`, which
  looks like a config error rather than a reachability one).

## 7r. Price a family's ceiling before you build it (2026-11-25 00:4x, zero credits)

Three arms in a row were built, run and judged before anyone computed whether their target family could
move the total by more than the resolution. Do the arithmetic first; it is free.

**The conversion.** With 3880 criteria, one criterion = `1/3880 = +0.00026` of the total. A family's ceiling
is *(criteria it can reach) / 3880*. Your resolution is the paired judge noise floor (here **0.023** at 12
tasks, 0.028 at 6-8 — see §7j). If ceiling < resolution, the family is **invalidatable at your budget**, not
"hard to measure".

**The instrument.** `_analysis/assertion_headroom.py --rows results/criterion_layer_baseline.json --runs
$RES/runs_baseline/ms_deepresearch_v2_baseline --tasks "$BT/tasks_and_rubrics.jsonl" [--examples N] --json
results/assertion_headroom_baseline.json`. It crosses three axes per score-0 report-layer criterion:

    cell = score x carriage(span in the report: prose/bullet/table/heading) x where else the span lives (notes/bodies)

`carriage = min(LAYER_RANK)` **over all spans** (using `spans[0]` shrinks the compliance cell from 346 to
267 — a silent 23% error). `support = notes` if any span is in the writer's own notes, else `bodies`.

**The numbers (baseline, 3880 criteria; every count is a lower bound, see the caveat below).**

| family | reachable criteria | ceiling | verdict |
|---|---|---|---|
| layout/format rule: containers x notes | 53 | **+0.0137** | **below 0.023 ⇒ do not build** |
| assertion obligation: prose x notes (the compliance cell) | 346 | **+0.0892** | the only safe family above the floor |
| assert-from-outside-your-notes: bodies-borne cells (102+106+71+54) | 333 | +0.0858 | unsafe — honesty-tax pump (§7k) |

**The detector test (this is what actually decided the round).** A gate must fire on the criteria you want
to fix *and not* on the ones the judge accepted. Detector = "one prose sentence containing the quoted span
and ≥50% of the criterion's remaining content tokens":

    unasserted zero cell (prose x notes, score 0)  n=346  report 57 16.5%  notes 18  5.2%  neither 284 82.1%
    accepted cell       (prose x notes, score 1)  n=360  report 67 18.6%  notes 20  5.6%  neither 285 79.2%

16.5% vs 18.6% ⇒ **no discrimination** (our fifth lexical null), and it misses four fifths of its own target.
The deeper reading is the useful one: in ~80% of *both* cells no single sentence in the report **or in the
writer's own notes** holds span + half the residual content, i.e. the judge scores paraphrase and semantics,
not terms. Consequences: (a) token-overlap instruments cannot price this cell at all; (b) a lexical gate
built on it fires on correct work ⇒ noise; (c) the remaining quality must be attacked where a deterministic
rule can still reach the *proposition* — evidence collection (make the note contain the claim) — not
formatting.

**Denominator caveat — reconcile against the layering instrument before quoting any cell size.**
`criterion_layer_score.py` marks a criterion `layer=report` using **normalised** matching; this instrument
matched with a raw substring, so 92 of the 824 score-0 report-layer criteria (all in `idx 2 = task1+`,
`final_report.md` present and 78,658 B; the baseline arm has 132/132 non-empty reports) had no carriage and
were silently dropped: `824 rows -> 824 with spans -> 732 with carriage`. Fix = keep a
`_cf(s) = re.sub(r'\s+','',s).casefold()` copy of each line for containment tests while classifying and
co-locating on the raw line. Of the 92: `'Zakat program'` raw False / casefold True (report says
`the Zakat Programme: …`), while `'Integrated Rural Development P'` and `'National Old Age Pension Schem'`
are false under both (the report contains different, related prose) ⇒ some are case/typography, some are
genuine paraphrase. **Habit: when an instrument's denominator disagrees with the instrument that produced
the labels, stop and reconcile before interpreting — the discrepancy is a口径 difference, not a discovery.**

## 7s. Keep a matched reference arm, or you are measuring your own patch history

**The failure.** A patch improved `report_tool.py` (bundle char budget + `SELF_MANAGED_OUTPUT`) and
`apply_bundle_fix.py` wrote it into *every* research tree at once. The `baseline` arm had already run the
day before; every arm since ran with the patch. So for six rounds, each arm's reported delta versus
baseline was really

    delta = intervention + truncation_fix

and the fix was never priced on its own (the single-variable `bf` arm existed in the launcher and was never
run). A null result then has two readings that the data cannot separate: "the intervention did nothing" and
"the intervention gave back exactly what the patch gained".

**The method.** `stat` the file each patch rewrites, and put that timestamp next to the round's own
`raw_data` timestamp — the pairing is the only thing that tells you whether an arm is clean:

| tree | patched file mtime | arm from that tree | that arm's round |
|---|---|---|---|
| `ms-agent/ms-agent` | 11-19 16:40 | `baseline` | **11-18 11:04 -> 11:37 (clean)** |
| `ms-agent-r5` | 11-19 20:45 | `r5` | 11-19 22:54 (carries the fix) |

Then run a **matched-reference arm**: the same code state baseline ran, plus exactly the patches the
later arms carry, on the same task subset, so `arm - reference` cancels the patch. Cost is one small
round per intervention family, not a full re-run. `base6c`/`base6a` do this for the compliance subset
(`r5`, `r6`) and the analysis subset (`pf`).

**The trap that costs you the reference (found the hard way).** The obvious choice — "re-run the
tree the baseline used" — is wrong, because *the tree named like the baseline is no longer the
baseline tree*: the next round's prompts had been written into it weeks earlier. `ms-agent/ms-agent`
was the baseline tree on 11-18 and was the R1 tree by 11-19 13:27; re-running it would have produced
the R1 arm a second time and quietly "confirmed" something unrelated. What saved it was one command:

    find <baseline-tree>/projects/deep_research/v2 -type f -newermt "<baseline round end>"

which listed the 8 files that had since landed (two callbacks, three prompts, `reporter.yaml`, the
guarded callback, the patched tool) — that list is the evidence, and the tree name is not. The
correct reference was a sibling tree (`ms-agent-bf`) that had baseline prompts *and* every non-prompt
patch: verified by marker grep (no R1 prompt strings), by byte size (`report_tool.py` identical to
the baseline tree's, so the same fix), and by `diff -rq` against the current baseline tree (only the
prompts and `reporter.yaml` differ). The same audit also caught a missing `.env` in that tree, whose
silent failure (`bash -c` without `-e`) had already killed two rounds — check the config file the
launcher sources, not just the weights of code.

**Transferable rules.**
1. Quote an arm-versus-baseline delta only together with the tree state the baseline ran in.
2. When a patch lands across several trees, record landing time per tree *and* round start/end time in one
   table; the two are only meaningful as a pair.
3. A single-variable control arm is a control **only for rounds that started before the patch**. If it was
   never run, the effect stays un-priced however many downstream arms you accumulate.
4. Prefer the reference-arm fix over re-running everything: it is one small round, and it keeps the
   original full-size baseline usable for the layer map (which the patch does not move).
5. **A directory name is not state.** Identify a reference tree by the mtimes and the marker strings of
   the files it will actually load; "the tree we called baseline" is a memory, not a measurement.
6. After editing any launcher/script, re-`read` it before the next structured edit — an out-of-band
   write (`sed`, `cp`, a python patch) invalidates the editor's view and the next edit is refused.

**Habit:** after every batch patch, ask "which arm is now the only pre-patch observation, and can I still
compare against it?" If the answer is "only the full baseline, and everything since is confounded", spend
the one small round.

## 7t. Read your budget through the key the round will spend (2026-11-25 00:3x, zero credits)

**The failure mode is arithmetic, not engineering.** With three arms running I read `remaining` from one
tree's `.tavily_key` and compared it to a reading taken fifteen minutes earlier from another tree's key
file. The difference said the pool would be empty before any arm finished, so I prepared to kill two arms.
Both numbers were real; only their *difference* was fiction. The usage endpoint reports the pool for the
key you present, arms run on different keys, and `creditsUsed` is cumulative per key rather than per round.

**Rule.** A balance is only meaningful together with **(key prefix, key file, interval)**. Print the prefix
in the same line as the number:

```bash
key=$(cat "$TREE/.tavily_key"); echo "$(echo "$key" | cut -c1-13) remaining=$(...usage...)"
```

and never difference two readings that came through different key files. When you quote a burn rate, read
the same key before and after the same interval.

**Corollary for guards.** Any "is there enough budget to start the next round?" check must read the key
that the next round will spend. Mine guarded on the source tree's key while the round was pointed at a
different tree, so the guard was inspecting a pool nobody would touch. Point the guard at
`<tree the round will run from>/.tavily_key`, and log the prefix so the next reader can audit it.

**What survives.** The per-task cost model: six tasks of this pipeline spent 871 credits on one key
(≈142 credits/task with advanced search), which matched the planning figure. The alarm was in the
instrument, not the budget.

**Habit:** before you kill a running experiment "because we are out of budget", re-read the balance through
the key that experiment is using. One `cut -c1-13` would have saved two arms.

---

## 7u. Quote the official aggregation, then quote your power

Two traps, one instrument: `_analysis/full_pair.py`.

**1. Macro vs pooled.** Benchmark aggregates are usually `mean over tasks of (task hits / task n)`. A
pooled ratio `Σhits / Σn` is a different number and will not reproduce the published total. On this
project's baseline the two differ by 0.6 points (macro 0.4223 = official; pooled 0.4166), which is larger
than several of the effects being chased. Know which one your script prints: `four_point.py`'s `ALL`
column is pooled while its paired line is macro.

**2. Judge noise is not sampling noise.** Re-judging one arm on its own tasks gives you reproducibility
(sd ≈ 0.028 here). That is *not* the uncertainty of a difference between two arms: the per-task sd of the
paired delta was 0.036–0.125, i.e. 3–4× larger. Report the MDD you are powered for at your n, not the
judge's self-agreement:

```
n=6   MDD 0.041–0.109      n=12  MDD 0.057–0.078
n=15  MDD 0.090            n=132 MDD 0.0236
```

**Habit:** when someone quotes "our improvement is +0.02", ask (a) macro or pooled, (b) how many tasks,
(c) what the paired CI is. All three questions have killed a claimed improvement in this project.



## 7v. Refusal counts measure tokens, not costs — join them to the rubric

An "honesty" intervention shows up in a census as *more* refusals per report. That number is not a tax unless the declined claim is one the rubric required. Two failure modes look identical to a counter and need opposite fixes:

| mode | what the arm did | what it costs | fix |
|---|---|---|---|
| required-value abstention | wrote `未核验` where the task demanded a table cell | one or more criteria (idx 9: 21 lost) | permission to state documented public values with provenance |
| off-rubric abstention | declined a bridging inference no criterion asks for, and logged the searches that failed | nothing measurable | none — leave it alone |

Procedure: (1) count refusals with a pattern you state in the output; (2) print the rubric structure before reading it (`tasks_and_rubrics.jsonl -> content.rubric -> {info_recall, analysis, presentation} -> list[str]`); (3) join each refusal's claim against the criteria for *that* task; (4) report the total and the rubric-joined subset together. A refusal census that skips step 3 will flag honesty moves that cost nothing and hide the ones that cost criteria.

Worked example (`pf` arm, `idx-116` = `task45+`): 10 refusals vs baseline's 0 — all English-phrased (`not found` ×7, `unverified` ×2, `insufficient` ×1; a Chinese-only pattern finds 0 in the same report). They sit on a table row *"Direct application of the Western doctrine to Qur'anic exegesis — Not found in the consulted sources"* and a section *"The verification status: NOT FOUND — Ten targeted searches … found no independent peer-reviewed or accessible scholarly …"*. The task's 56 criteria join to `Qur` 25, `Artaud` 6, `Western` 2, **`exeges` 0**: the abstention is off-rubric, and the arm documented the search effort behind it.

**Calibration — adjudicate by identifier (DOI), not by words.** The join above is *lexical*, and a lexical join has no defensible operating point: sweeping the context window moves the in-rubric share monotonically — 0% (w=0) → 75.3/80.0/94.1% (w=60) → 97.3/100.0/98.3% (w=200) → 99.3/100.0/100.0% (w=600) for baseline/pf/r1pre — so use the instrument only to triage which refusals a human reads (`idx9:70`, `idx4:19`, `idx2:11` carry the baseline mass) and adjudicate each case by identifier. For a refused claim ask: does a resolvable DOI (or a URL the task itself supplies) carry that value?

| DOI test | verdict | action |
|---|---|---|
| a resolvable source states the value | required-value abstention (the `未核验` table cell in `task4+`, 21 criteria) | the arm should have stated it *with* provenance — this is the mode that costs score |
| no source found, and none of the task's own citations carry it | free abstention (`task45+`/`idx-116`: ten logged searches, `exeges` joins 0 of 56 criteria) | leave it alone; the disclosure is information, not a defect |

Fix the regex before comparing any counts: the census alternation (CJK list + `to be verified` + `unverif` + `not found` + `insufficient`) gives 146 on baseline, while adding `could not …` + bare `not available|disclosed` + `no data` gives 279 — 120 of the extra matches are data-availability statements, not abstentions. Canonical command: `_analysis/refusal_rubric_join.py --arm baseline=… --arm pf=… --arm r1pre=… --tasks tasks_and_rubrics.jsonl --window 200 --json _analysis/results/refusal_rubric_join_baseline_pf_r1pre.json` (JSON carries `"regex": "census"`).

**Correction (measured 2026-11-25).** The claim "the note layer strips provenance" is wrong, and the measurement that produced it was a broken one-liner (`grep -lic` prints filenames only, so the sum read 0). Direct counts over the baseline arm: notes **3925** files — **1544 (39.3%) carry a DOI**, **3856 (98.2%) carry a URL**, but only **74 (1.9%) contain any markdown table**; fetched bodies — **28553** files, **7413 (26.0%) contain a table**. So citations survive note creation; what note creation drops is **tabular numeric evidence**, which is exactly where rubric "required values" live. The fix point is therefore *selection at note-writing time* (transcribe the numeric table rows the searcher already fetched, with value + DOI/URL + source row), not citation handling. Case that exposed it: baseline `task4+` notes hold `36.16` **0** times while `evidence/analyses/analysis_fb591b.md:15` records `Mean: VIX 18.023475; GVZ 17.355275; OVX 36.161609` (computed locally from FRED CSVs) and the report states it. See `_analysis/RUNBOOK_rounds.md` §58.

## 7w. Audit the judge before you trust the verdict (2026-11-25 01:4x, zero credits)

A judged-results file is not evidence of scoring. In this project 132-row and 6-row files existed
in which **125/132** and **6/6** rows were `{"error": "batch 1 failed after 10 retries"}`, while
the driver logged `[done] processing completed, results appended to …` for every slice. Every
obvious completeness check passes: the row count is right, the distinct-id count is right, and the
process exited 0.

Do this every time, before any comparison:

1. `(lines, ok, err)` — parse each row, `result["error"]` marks a bad row. Error rows are **not**
   zeros; they are missing data. A delta computed over them is a delta over a different task set.
2. Check the aggregation step's exit code. `rc=1` from `score_postfix.sh` was the *only* outward
   symptom of a fully empty arm.
3. Re-judge at `--max_workers 1`. The endpoint is healthy (`/models` 200, real completion OK) but
   drops the first batch of overlapping requests; the same idx judges cleanly at concurrency 1.
4. Filter the ok rows into a **new** output file before resuming: the scorer's output is
   append-only, and its resume logic counts an id as done if it appears at all — error rows included.
5. Slice the judging (`judge_resume.sh <src> <out> <slice> <workers>`). The scorer writes once at
   the end of an invocation, so without slices an interruption costs the whole arm; with slices it
   costs one slice.
6. One judge at a time.
7. Count the **scorable** set: the judge derives its todo list from `$SRC/idx-*.md`, so an arm with
   a missing report is judged on fewer items than it generated (here 5 of 6). Report that n next to
   the delta.

## 7x. Size the note-selection leak before you build writing-side arms (2026-11-25 01:55, zero credits)

`_analysis/notes_handoff.py` turns an existing abstention census into the one number that
decides where a deep-research fix should go: of the judged criteria your agent *missed* even
though the value was in the corpus it fetched, how many never became a note?

| arm | missed | value in corpus | in corpus but **not in notes** | <= pts of macro total | also missing from the report |
|---|---|---|---|---|---|
| baseline (all) | 2194 | 2064 (94.1%) | **475 (21.6%)** | **+0.1224** | 470 (99.0%) |
| baseline (strict) | 783 | 653 (83.4%) | **422 (53.9%)** | +0.1088 | 417 |
| r1pre (all) | 364 | 362 (99.5%) | 196 (53.8%) | +0.0505 | 193 |
| r1pre (strict) | 211 | 209 (99.1%) | 190 (90.0%) | +0.0490 | 190 |

Three rules fall out of the table, and all three generalize past this agent:

1. **Separate "never persisted" from "persisted but not written".** The first row of the table is
   a *handoff* loss: ~99% of it is absent from the final report too, so no amount of assertion
   protocol, length, or ledger prompting can recover it. Our writing-side arms (r5, r6) were
   therefore aimed at a population that mostly does not exist -- which is exactly why they read
   null.
2. **Check the shape mismatch, not the provenance.** Notes kept provenance (39.3% contain a DOI,
   98.2% a URL) but only 1.9% contain a markdown table, while 26.0% of the fetched bodies do.
   The rubric's required values are overwhelmingly table cells. The fix is a richer *note
   schema* -- value + unit + source row + DOI for every numeric table row the searcher already
   has -- not a citation-policy change.
3. **An upper bound is a pre-sizing device, not a forecast.** `count / 3880` says this cell is
   worth up to +0.12 while our best arm measured +0.02. Use it to choose the intervention and to
   declare in advance what "it worked" would look like; do not quote it as an expected gain.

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

## 7y. Make the endgame a single command, not a memory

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

## 7aa. Never add upper bounds that came from different instruments - record the coverage denominator first

**Rule.** For every "this is worth up to +X" number you publish, store the **denominator it was computed over** next to it, and compare that denominator with the population the scorer actually saw. In this project:

- scorer saw **9409** criteria (132 tasks, three dimensions);
- the span-layered instrument that produced the compliance cell and the layout family saw **3880** of them (**41.2 %**);
- the numeric census that produced the notes-handoff cell requires a distinctive number, so it sees a different (numeric-only) slice;
- of 598 handoff candidates, only **113 (18.9 %)** are even *visible* to the layered instrument.

Consequences to carry into any write-up:

1. **A bound from a partial instrument is a floor, not a ceiling** - unless you can argue the mechanism you are pricing cannot act outside the covered slice. Note-writing loses table rows regardless of whether the criterion was later classifiable by span, so 41 % coverage means the published +0.0892 and +0.0608..+0.1541 understate the whole-rubric effect.
2. **Do not sum bounds from different instruments.** Summing requires disjointness *within one population*; across instruments the intersection is undefined and, as measured here, the instruments barely see each other's rows.
3. **A "coverage" column belongs in every headroom table**, next to n and the points-per-criterion. Without it a reader will silently combine numbers whose universes differ by 2.4x.

**Anti-pattern observed here.** Building the intersection *after the fact* from stored artifacts failed twice (wrong join key; then a join that left 72 % of rows unresolved) and produced plausible-looking but void numbers (`+0.2193`, `+0.2374`). If a union/intersection matters, **rebuild both cells in one instrument over the full 9409-criterion population** rather than joining two artifacts that were each filtered differently.

## 7ab. Decompose the whole scored population in one instrument before quoting any cell

Rule: before publishing any "at most +X if we fix Y", build ONE instrument that walks the
ENTIRE population the judge scored, partitions it exhaustively, and asserts the partition
sums back (code-level assert, not a promise). Only then may two cells be added.

Why: three separate instruments had produced three mutually incomparable bounds
(41.2 % coverage span-layer, numeric-only census, span+prose compliance cell). Minutes of
work with each one produced plausible numbers that could not be combined; the attempts to
combine them post hoc failed twice (`overlap 11/38`, `42/139` from a join with 429 of 598
rows unresolved). A single instrument removes the whole class of error, and the assertion
turns "I forgot a branch" from a silent bias into a crash.

Default decomposition that has earned its place (report / notes-only / bodies-only /
nowhere): one cell per intervention site, ordered by the deepest artifact that contains a
distinctive token of the criterion. Each cell answers a different engineering question:

    report      -> assertion quality (the value is already in hand)
    notes_only  -> did the writer obey the required workflow / use its own evidence?
    bodies_only -> did the note-writing step keep the value it fetched?
    nowhere     -> does retrieval even reach the value?

Two disclosures that must travel with the numbers: (a) the pooling convention (pooled
per-criterion vs per-task macro); (b) the forced-cell count - criteria with no
distinctive token land in the "nowhere" cell by construction, so subtract them before
quoting a retrieval-loss figure (here 217 of 475).

## 7ac. Read the judge's own reason over the whole scored population, not your detector

Rule: to find out *why* criteria fail, bucket the judge's `reason` strings — never your own
lexical detector. Run it over the whole scored population, and report it per arm.

Three numbers to quote, in this order:
1. `value_wrong` — the factual-error share. It is the honesty anchor: if it is ~0.5 %, no
   amount of retrieval or verification work is aimed at the thing that costs points.
2. `not_stated` + `has_related_no_assertion` — the proposition-absence share. These are
   criteria whose value is present but whose proposition was never asserted.
3. `format` — the shape share (missing table, column, unit, granularity).

Why this works when lexical detectors do not: 82.1 % of criteria have no single sentence in
report or notes that contains both the span and >=50 % of the residual tokens (five lexical
detector families produced nulls in this project). The reason string is the only per-criterion
failure description the benchmark gives you, and it is free.

Operational notes: get the population from a single-instrument dump (`rubric_loss_ledger.py
--dump-rows`); the layer instrument covers only 41.2 % of criteria and over-represents
criteria with quotable spans. The `other` bucket is judge-wording dependent — do not compare
it across arms. Examples are the payload: `task7` reasons read "the article mentions the 1994
tax-sharing reform ... but does not state that it assigned land revenue to localities".

## 7ad. A resume key that counts failures as done turns a transient error into a permanent one

**Rule.** Any idempotent "skip what is already done" check must test a *success*
predicate, never mere presence. If your output file can contain
`{"error": ...}` rows, then "row exists" != "work completed" and the failing
units will never be retried.

**Why it matters here.** The pf arm had 6 rows in
`result_ms_deepresearch_v2_pf.jsonl` and 0 usable ones. The endgame driver
correctly reported `pf: judging 6 idx (usable so far: 0)`; the resume helper
answered `already holds: 1 2 34 42 94 116` and did nothing. Result: the six
tasks that most needed re-judging were the six the tool would always skip. Two
cheap diagnostics catch this class before it costs a night:

```bash
# count usable rows, not rows
"$PY" -c "import json,sys;ok=err=0
for l in open(sys.argv[1],encoding='utf-8'):
    l=l.strip()
    if not l: continue
    r=json.loads(l).get('result',{})
    (err:=err+1) if (isinstance(r,dict) and r.get('error')) else (ok:=ok+1)
print(f'ok={ok} err={err}')" result_ms_deepresearch_v2_pf.jsonl
# ok=0 err=6   -> the file is a graveyard, not a result set
```

**Fix recipe.** In the skip set and in every "how many are done" counter, drop
rows whose error field is set (see §65 for the exact diff). Then prove the fix
with a dry run that must report the arm as *untouched*.

**Second gate, same shape.** "No report dir yet" is the same bug one level up: a
complete `raw_data/<arm>.jsonl` does not imply judge input exists. Whenever a
pipeline stage is bundled in a script you invoke for only one of its steps
(`score_arm.sh` = convert + judge + aggregate), check each stage's artifact
separately before concluding an arm "has no data".

## 7af. Price the contamination before you read any arm

When an infrastructure fix ships mid-experiment it enters every arm that runs after it. Here a payload
truncation fix landed on all trees at 11-19 16:40 while the baseline arm had been produced on 11-18, so
every "arm vs baseline" delta silently contained (intervention + fix). The discipline that made this
survivable:

1. **Keep one tree per change-set and label it.** `ms-agent-bf` holds *only* the non-prompt changes;
   `base6c`/`base6a` are that tree on the same task subsets as the small arms. Without it, the fix is
   unpriced and every conclusion inherits an unknown constant.
2. **Run the reference arm on the same subset, with the same judge protocol.** A matched reference costs
   ~142 credits/task; an unmatched one costs the entire experiment's interpretability.
3. **Write the pair into the verdict tool, not into a spreadsheet.** `_analysis/arm_verdicts.py` knows
   the pairings (`pf vs base6a`, `r6 vs base6c`) and refuses to invent them; the numbers in §69 come out
   of it directly.
4. **Report the fix's own price explicitly** (`base6a -0.002 n=5`, `base6c -0.083 n=6`, both within
   noise), even when - especially when - it is boring: a neutral infrastructure fix is a *result* you can
   quote, whereas an unpriced one poisons every other number you quote.

## 7ag. Read the transition table, not the delta - it tells you which layer to buy

A paired score delta tells you *that* an intervention helped; it does not tell you *where* to spend
the next hour. Join the two arms' per-criterion ledgers and classify every criterion that moved by
the cell the losing arm had the material in (report / notes_only / bodies_only / nowhere).

Recipe: dump per-criterion rows for both arms (`rubric_loss_ledger.py --dump-rows`), then
`_analysis/arm_transition.py --a ref=ref_rows.tsv --b arm=arm_rows.tsv`. Output: the contingency
table, plus -- for everything arm b gained -- the reference arm's cell.

Worked example (this project, +0.0616 paired macro, 6 tasks): of 68 criteria the intervention arm
newly earned, **59 (86.8%) were `report` in the reference arm** -- the value was already in that
arm's own final report; only 2 were `notes_only` and 7 `nowhere`. So the win came from the
**assertion** layer, and the right next purchase was a better enumeration/assertion step, not more
retrieval.

Two rules:
1. Membership semantics must match the instrument. A per-criterion dump that contains only failures
   makes a naive join read "nothing moved"; treat presence as failure and absence as success.
2. Report the losses too. Here 34 criteria went the other way, 79.4% of them also report-cell:
   the intervention re-ordered which propositions get asserted rather than adding information.
   A delta alone would have hidden that it is a swap.

## 7ah. Ship the numbers with a script that re-derives them

A summary of 132-task results is unreadable without quoted numbers and
untrustworthy with them. Both problems are solved the same way: the document
quotes the numbers, and a checked-in script re-derives each one from the
artifacts and compares.

Recipe:
  * keep the expected values **hard-coded from the document** (that is the thing
    under test); read the artifacts as the source of truth;
  * print one line per claim with the artifact value, the documented value and
    an explicit `PASS`/`FAIL`, plus the artifact path, so a reader can re-check
    by hand;
  * exit non-zero on any mismatch so a later re-run gates the deliverable;
  * on mismatch fix the **document**, never the expectation.

Payoff measured here: `audit_summary_claims.py` re-derives 85 claims (loss map on
two independent full arms, reason buckets on both, eight verdict rows, the
transition/gain decomposition) and reports `85/85` -- which is what lets §1-§3 of
the summary be quoted at all.

Two lessons from writing it:
  * the audit script is an instrument: a mismatched key or a wrong argument
    convention shows up as an **all-zero table**, indistinguishable from a real
    null. Treat a zero from your auditor exactly as you would from any other
    instrument (RUNBOOK §4x / trap #4).
  * assert the *shape* of the things you compare (row counts, bucket totals,
    cells summing to zeros) inside the audit, not just the headline numbers --
    otherwise a join that silently drops half the rows still reports PASS.

---

## 7ai. Read the win's dimension breakdown before believing the effect — and never filter scores with `== 0`

**Recipe.** After any transition table, print the same table *by dimension*, and check
whether the effect survives in the dimension the intervention was aimed at.

1. `arm_transition.py` already emits it (`by dimension: n / gained / lost / gained_from`).
   Rerun it yourself from the two `ledger_*_rows.tsv` dumps rather than quoting an old log.
2. Report `net = gained - lost` per dimension next to the headline delta.
3. Check whether the gained criteria are *numeric* or *prose*: if almost none contain a
   digit, the intervention bought assertions, so do not advertise it as a retrieval or
   analysis improvement.

**Worked example (r6, the only signed arm).** +0.0616 overall, but `info_recall` +25 /
`analysis` **0** / `presentation` +9, and 3 of 68 gains contain a number. A latent claim
("prose-aware worklists make the agent reason better") is falsified by its own breakdown.

**Trap: the score column is not 0/1.** `ledger_*_rows.tsv` stores `sc ∈ {-1, 0}` (only
non-earned rows are dumped), and `-1` means *wrong/misleading*. `sc == 0` is therefore the
wrong filter: it loses exactly the criteria the judge actively rejected. Use `sc != 1`
(`sc <= 0`) and call the family **not-earned**, not **zero-scored**. Cost of not knowing
this: 68→67 gained and 59→58 in-report, i.e. the headline share moves from 86.8% to 86.6%
and the loss side silently reclassifies.

**Trap 2: two zeros-only dumps are not a shared population.** The dump holds only
non-earned rows, so a criterion missing from one arm's file means *that arm earned it*, not
"not compared". `ledger_base6c_rows.tsv` has 365 rows and `ledger_r6_rows.tsv` has 331; the
**union is 399**, the intersection 297 (zero in both), and the gains/losses are the two set
differences (68 / 34). `arm_transition`'s own line `shared criteria: 399 — only in a: 0 —
only in b: 0` is mislabelled (399 is the union; the two "only in" counts are taken from line
counts). Quote 399 only as "zero in at least one arm".

## 7aj. Check the reference arm's own level before you believe any delta

**Symptom.** A pair clears your pre-registered floor and looks like the one thing that worked;
the clean follow-up test then shows nothing, or shows a loss.

**Why it happens.** The matched reference you built to control the obvious confounds (tree
state, time, task subset) can itself be an outlier.  Here `base6c` — a re-run of baseline
prompts on a patched tree — scored 0.0829 *below* baseline on the same six tasks, so every arm
compared against it looked ~0.08 better than it was.  We published `r6 vs base6c = +0.0616`
as the single signed win, then found the single-variable control (`r6 vs r5`, one file apart)
was `−0.0383`.

**Recipe.**
1. Write down every pair you intend to quote, with its reference arm.
2. For each reference, compute the reference **against the common anchor** (`baseline`) —
   delta, CI, verdict — and put it in the same table as the pair.
3. Treat any pair whose reference is itself SIGNED away from the anchor as confounded.
   Build a single-variable reference (make the trees differ in one file and verify with
   `diff -rq`) or say so explicitly.
4. Only then decide whether the effect is real.  Low-reference pairs manufacture positives;
   they do not measure your intervention.

**Checks that make this cheap.** Compare judged `idx` sets to prove two arms ran the same
tasks; `diff -rq treeA treeB | wc -l` to prove a single-variable pair; keep the anchor row in
every verdict table you publish.


## 7ak. Price a structural difference before it becomes an arm

**Symptom.** A locating instrument says the gap and the control have different *shapes* (tables,
bullets, headings) and someone proposes a new arm: "make the agent assert every table entity in a
sentence".

**Why the shape is not yet a budget.** Structural separation tells you where the assertion was not
made; it says nothing about how many criteria would flip if you forced it. Two conversions stand
between the census and a decision, and both shrink the number.

**Recipe.**
1. Re-run the locator on the arm you intend to fix and keep its `--json`. Quote the separation
   (here `z = 3.4`, `p ~ 0.0007`), not the raw counts.
2. Compute the *excess share* of the offending container: gap `(75+135)/732 = 28.7%` minus control
   `(39+98)/808 = 17.0%` = **11.73 pp**.
3. Multiply by the gap population (`0.1173 * 732 ~ 86 criteria`) and by your own conversion rate
   (1 criterion = `+0.00026` here) => **+0.0224**.
4. Compare with the noise floor you actually judge against (here `0.023`, from n=132 paired
   bootstraps). If the ceiling is under the floor, **write the null and skip the arm**.
5. Sanity-check the dimension maths before you believe the aggregate: here `presentation`'s control
   is *more* container-heavy than its gap (heading 46.1% vs 22.9%), so the rule would fire exactly
   where the rubric rewards coarse formatting.

**Cost of skipping.** One offline command and one multiplication, versus ~850 Tavily credits and
several hours of a shared endpoint for an arm whose maximum possible effect is under the floor.

**Related.** §4q (the transferable form), RUNBOOK §75 (the run), §7aj (price the reference arm
before attributing a delta - the same discipline applied to a different number).


## 7al. Bracket the instrument's own reading error before you quote a bucket share

**Symptom.** You quote a loss share from a frozen ledger ("6.62% of scored criteria were held but not
delivered") and it turns out to be a *lower bound*, because the predicate that produced it is the most
permissive one available.

**Why it happens.** `rubric_loss_ledger.py`'s `present()` is an **ANY-token** test: a criterion counts
as delivered if *any* of its tokens appears in the report. That is a reasonable detector for "the
writer touched this at all", but as a *share* it understates the loss. Re-deriving the identical
attribution under a strict paired-context rule (all numeric tokens plus two first-occurrence positions
inside one `PAIR_WINDOW = 200`-char window; vacuous below two tokens) gives:

| arm | held-but-undelivered (lenient) | held-but-undelivered (strict) | report share (lenient -> strict) |
|---|---|---|---|
| baseline | 0.0662 | **0.1111** | 0.4668 -> 0.2270 |
| p0v2_20 | 0.0719 | **0.1208** | 0.4729 -> 0.2295 |

The delivery gap is roughly **twice** what the lenient ledger reported, and only **22.70%** of criteria
are properly delivered, not 46.68%. The paired strict delta between the two arms is `+0.0086`
(sd 0.0807, n = 132, MDD80 0.0197) - null, as it must be when both arms share the same writer.

**Recipe.**
1. Before quoting a share, ask what the predicate *accepts*. If it is an ANY-token / bag-of-tokens
   test, the number is a lenient reading and the share is a floor.
2. Write the strict variant and make it **self-verify**: here `ledger_strict_probe.py` hard-asserts
   that its lenient column reproduces the frozen `results/rubric_loss_ledger_<arm>.json` (reproduced
   exactly on both arms, 9,415 scored each) before it reports the strict column. Two ends of one
   instrument, not two instruments.
3. Publish the **bracket** (`0.0662 .. 0.1111`), never one end. A share that moves by ~2x under a
   defensible predicate is a range, not a number.
4. Re-derive the downstream map from the strict reading too: the bucket table here moved `nowhere`
   from 5.05% to 24.54%, which is a different story about where the loss lives.

**Cost.** One offline pass, no writer, no judge, no credits (`reach_common.py` +
`ledger_strict_probe.py`).

**Related.** RUNBOOK §90 (the run and the bracket table), §89/A12 (the ceiling that inherited the
leniency), §7ab (decompose the whole scored population in one instrument), §7am.


## 7am. Measure a lever's reach against what the writer already holds

**Symptom.** A proposed intervention is "give the writer a checklist of the task's own quoted terms
and make it assert them". The terms are in the rubric and the rubric rewards them, so the ceiling
looks large - and the reach is nearly zero.

**Why it happens.** The writer already receives the task text. A checklist derived from the task can
only re-name what is already in the prompt, so its incremental information is not "the terms the
grader wants" but "the terms the grader wants *that the task does not already name*". Measured over
p0v2_20's **724** testable held-but-undelivered criteria: only **123 (16.99%)** have their full span
in the task text, and after normalising by the **strict** loss share the reach is **0.0205**, under
the pre-registered **0.023** floor (the loose rule reaches 0.0851 only by counting the task
restating itself).

**Why the floor, not the power, is what binds.** The same n = 132 paired bootstrap puts MDD80 at
**0.0197**, so 0.0205 sits *above* the smallest effect this design can detect. The checklist would
have been **detectable**; it cannot reach the decision bar. Report which constraint binds -
"underpowered" and "below the bar" are different verdicts, and only one of them is fixed by more tasks.

**Recipe.**
1. Ask "what does the writer *already receive*?", not "what does the scorer reward?". A payload that
   duplicates the prompt has no incremental reach, however large the rubric mass it names.
2. Price the reach against the *strict* normalisation of the loss (the reading most generous to the
   lever) and compare with the floor; `_analysis/reach.py` does this in one command and states its
   conclusion on a `VERDICT` line (`--runs/--result/--base-runs/--base-result/--ceiling/--effect`).
3. Cross-check the mechanism, not only the arithmetic: here **70.8%** of pooled judged zeros are
   `value_absent` - a missing *fact*, which no checklist can supply, only re-ask for.
4. Ask whether the lever has two halves and one is already shipped; if so, only the unshipped half is
   left to falsify, and the shipped half's measurement may already settle the family (§7an).

**Cost of skipping.** The false positive here would have cost **18,744 Tavily credits** for a 132-task
replay. The pre-flight cost one offline script and interpreter time.

**Related.** A12 and RUNBOOK §90 (the run), §7ak (price a structural difference before it becomes an
arm), §7al (bracket the instrument first).


## 7an. The other half of a lever may already be shipped - and already null

**Symptom.** An arm is proposed for the half of a lever you have not tried, while the half you did
ship sits unmeasured because its cells were never judged.

**Why it is measurable anyway.** F1's 12 replay cells (r10 control vs r11 batched assertion ledger,
both sharing the same r7 workdirs, so the pair isolates the writer protocol) were never judged - which
makes a judge-free instrument the *only* one that can see them, not a reason to skip them.
`_analysis/note_delivery_recheck.py` measures the held-but-undelivered share without a judge call:

- lenient: control **2.88%** (8/278) -> treatment **3.24%** (9/278), paired delta **+0.65 pp**
  (sd 3.76, n 6), MDD80 **4.31 pp**, 1 task worse / 1 better
- strict: both arms **19.81%** (21/106), paired mean **+3.98 pp** (sd 14.19, n 6), MDD80 **16.23 pp**,
  2 worse / 2 better

Both deltas sit inside their own noise (per-task strict deltas cancel: -13.04, -2.17, 0, 0, +10.53,
+28.57), and §84's corrected lexical instrument on the same 12 cells moves **84.9% -> 78.8%**, i.e.
6.1 pp *worse*. MDD80 obeys `2.8016 * sd / sqrt(n)` on both rows, so the pinned Z80 is in use.

**Recipe.**
1. Before pricing an arm, list every half of the lever and ask which ones already shipped.
2. Use a judge-free instrument on never-judged cells; "never judged" is not "unknown".
3. Require two independent instruments to agree in *sign* before believing a small positive - here
   judge-free delivery and the lexical share of the same lever disagree with the hope and agree with
   each other.
4. Only then price the replay: 132 tasks at **18,744 credits** for a null-to-negative lever is not a
   purchase.

**Related.** §7x (size the note-selection leak before you build writing-side arms), §7am, RUNBOOK §90.
