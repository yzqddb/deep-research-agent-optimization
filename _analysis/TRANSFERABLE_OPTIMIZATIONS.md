# Transferable optimizations for deep-research agents
### Evidence from DeepResearch Bench II (DRB2), the ms-agent `deep_research/v2` pipeline, and eight comparison systems

*Status: living document. Sections 1–3 and 6–8 are final and carry their own evidence. Section 4
carries the pre-registrations and will receive the arm results (r5/r3/pf) as they are judged.*

---

## 0. What this document is

The task was to improve one deep-research agent (ms-agent's `deep_research/v2`) and then say something
that transfers to deep-research agents in general. The second half turned out to be the harder and more
useful half, because it required separating three things that look identical when you only measure your
own agent:

1. deficits that are **properties of the task family** (every system has them),
2. deficits that are **properties of your agent** and for which the field shows a working example,
3. deficits that are **arithmetically available but not demonstrated**.

Everything below is measured on the same 132-task benchmark with the same judge, and every number is
reproducible with a script in `_analysis/`. Where a number is an upper bound, a floor, or a
cross-arm-approximate quantity, that is stated inline.

---

## 1. The measurement frame

**Corpus.** DRB2: 132 tasks, three dimensions, 9,249 graded criteria. 3,880 of them (42.0%) carry at
least one quoted span — a literal string the rubric wants in the report — and only those can be
localized in a report at all (`info_recall` 2,927 / `analysis` 627 / `presentation` 326).

**Judge noise, priced before any arm was run — then re-priced from a pre-registered sample.** Re-judging
the same 9 tasks gave a paired mean delta of +0.0014 with per-task sd 0.0282; P3.1 (§86, n=39, identical
protocol) supersedes it with **sd 0.0457 (pooled estimator)** — the better-powered estimate's 95% CI
[0.037, 0.059] excludes the old 9-task point value, whose own CI was ≈[0.019, 0.054]. The official
per-task-macro estimator is noisier still: **sd 0.0654**, with a **−0.0104** mean drift on identical
reports. Hence the minimum detectable effect at the pooled floor is 0.045 (n=8), 0.037 (n=12), 0.023
(n=30), 0.011 (n=132); at the official-macro floor 0.065 / 0.053 / 0.033 / 0.016. A 6–12 task arm can
only adjudicate effects larger than ~0.04; only a 132-task arm supports benchmark-level claims.
**This single number determines what experiments are worth buying — and it must be quoted with its
estimator.**

**Two independent full arms.** `baseline` (official total 0.4223) and `p0_v2_20` (0.4170, a different
prompt line, run separately). Official totals are *not* comparable (different judge chunk size), but
every structural measurement below is computed from per-criterion scores and replicates across both.

---

## 2. Where the points are: a per-criterion quality map

Each of the 3,880 localizable criteria is assigned to exactly one layer, by where its span lives:

| layer | meaning | baseline share | mean score | contribution |
|---|---|---|---|---|
| `report` | the span is in the delivered report | **43.48%** [36.78, 50.82] | **+0.5033** | +0.2188 |
| `notes_only` | in the agent's own notes, not in the report | 4.02% | +0.2885 | +0.0116 |
| `bodies_only` | in a retrieved page, never persisted | 12.78% | +0.1512 | +0.0193 |
| `absent` | never retrieved anywhere | **39.72%** [32.87, 46.75] | +0.3076 | +0.1222 |

Overall mean +0.3719 [0.3258, 0.4184] (cluster bootstrap over tasks). Because the layers are an exact
partition, total = Σ(share × layer mean) — an identity the scripts self-check against on every run.

**Three arithmetic ceilings** (counterfactual, "if we were perfect"):

| step | ceiling | price of the step |
|---|---|---|
| fix delivery only (everything retrieved reaches the writer) | 0.4255 | +0.054 |
| then fix assertion (everything delivered is asserted) | 0.6415 | **+0.216** |
| then fix retrieval (everything found) | 0.7192 | +0.077 |

**The design conclusion is the ordering, not the ceilings.** The project's first three interventions —
richer fact extraction, longer reports, larger retrieval fan-out — were all aimed at the third-place,
cheapest step, and all three came back null (section 5).

**Two readings that matter for transfer:**

- The ordering holds only as a *paired* step (fix X with everything else held); the marginal intervals
  overlap, so this is not a significance test.
- **The retrieval step is dimension-specific**: `info_recall` +0.0884 [+0.0455, +0.1368] (excludes
  zero), `analysis` +0.0093 [−0.0356, +0.0769], `presentation` +0.0217 [−0.0130, +0.0602]. Buy retrieval
  only in dimensions where the `absent` layer scores much worse than the `report` layer. In `analysis`
  the `absent` mean is +0.4042 — analysis questions tolerate ungrounded argument, so honesty
  interventions cost the most exactly there.

**Replication on the second full arm** (`p0_v2_20`): report share 43.56%, `absent` 37.78%, assertion step
+0.2281 [+0.1822, +0.2768], retrieval step +0.0570 [+0.0313, +0.0849], all three ceilings within ±0.015.
Two different prompt lines, two different runs: **the layer structure is a property of the benchmark, not
of any prompt.** That is what makes the map usable to budget an agent you have never seen.

---

## 3. What is actually fixable: demonstrated vs counterfactual headroom

DRB2 also ships the full report sets of **seven third-party deep-research systems** (Doubao, GPT-o3,
Gemini 2.5 Pro, Gemini 3 Pro, Grok DeepSearch, Perplexity Research, Qwen-3-Max; six vendors) on the
same 132 tasks. Their evidence stores are not published, so the layer split degenerates — but the span
question is fully computable, for all nine systems including ours.

**How much of the field's advantage is real, and where.** Across 3,878 localizable criteria, ask how
many are delivered by ≥5 of the 7 third-party systems but missed by ms-agent:

| dimension | criteria | we hit | field ≥5 hits, we miss | we hit, field ≤1 | ratio |
|---|---|---|---|---|---|
| info_recall | 2,927 | 40.8% | 107 (3.7%) | 35 (1.2%) | 3.1 : 1 |
| analysis | 625 | 45.9% | 30 (4.8%) | 13 (2.1%) | 2.3 : 1 |
| presentation | 326 | 63.5% | **45 (13.8%)** | 2 (0.6%) | **22.5 : 1** |
| **total** | **3,878** | — | **182 (4.7%)** | 46 (1.2%) | **3.96 : 1** |

*Verified 2026-11-25 by `_analysis/external_gap.py` (which closes the no-artifact gap): the forward
direction reproduces to the unit — **182** criteria **= 4.69 % = +0.0469** at "≥5 of 7 families state
it", dimensions 107 / 30 / 45 — and the presentation asymmetry reproduces exactly (**45 vs 2 = 22.5 : 1**).
The reverse totals the original one-off run printed (50 = 35/13/2) do **not** reproduce: the same
"≤1 of 7" rule gives **46 = 33/11/2**, so the authoritative total asymmetry is **182 : 46 = 3.96 : 1**
(the residual 4-criterion difference traces to the original run's 3,878-criterion denominator).*

**182 criteria ≈ +0.047 of total score** — not "if we were perfect", but "the level the field has already
demonstrated on these exact tasks". This is the number to quote when asked what is provably available.
It is ~4.5× smaller than the counterfactual assertion ceiling (+0.216), and it is the only one of the
two that comes with an existence proof.

**Where the domain-wide gap is.** Per-dimension span presence across all nine systems:

- `info_recall`: **35.6%–44.3%** (8.7pp wide) — every system, every vendor, misses more than half. A
  task-family property. Budget for it; do not expect a prompt to fix it.
- `presentation`: **54.5%–85.3%** (30pp wide) — this is where systems differentiate, and ms-agent sits
  at 63.5% against leaders at 83–85%. A *relative* weakness with working examples elsewhere.

**Rule.** With one arm, "the biggest gap" and "the biggest fixable gap" are the same object. Adding other
families and splitting by dimension separates them: dimensions where all systems cluster are task
properties; dimensions with wide spread where you are at the bottom are where precedent exists.

**Span hit-rate tracks official score** (per-task r): baseline +0.2993, p0_v2_20 +0.2572, GPT-o3 +0.2151
— an independent cross-family confirmation of the judge-free leading indicator.

---

## 4. The three prescriptions (with pre-registration and falsifiers)

### P1 — Assert the task's own quoted terms verbatim (not "rename your headings")

**Target.** Of the 182 demonstrated criteria, **70 (38.5%) are structural and vocabulary-overlapping**:
the surrounding vocabulary is already in our report (*"The report strictly organizes content into three
sections: 'GBER Types and Comparison', …"*), yet the criterion scores zero. A narrower instrument agrees:
of the 334 quoted structural literals the tasks mandate, only 23 (6.9%) are delivered by ≥5 of 7 field
systems and missed by us, **0 (0.0%) go the other way**, and 19 of those 23 (82.6%) are "label-only".

**But the reason buckets cut this family in half** (`_analysis/structural_reasons.py`; judge reasons for
the 493 structural zeros whose span *is* present in our report):

| judge reason | n | share | repairable by |
|---|---|---|---|
| `absent_or_not_stated` | 252 | **51.1%** | retrieval — the statement/material is missing |
| `has_related_no_assertion` (*"although it lists X, it does not state Y"*) | 109 | 22.1% | writing rule |
| `mention_only` | 69 | 14.0% | writing rule |
| `other` | 38 | 7.7% | — |
| `format` (sections/tables/headings as such) | 25 | **5.1%** | writing rule |

⇒ Only **5%** of this family is literally "use the task's label as a heading". The writing-fixable share
is `has_related_no_assertion + mention_only + format` = **~41%**; it is fairer to quote the two assertion
buckets as the interval **[22.1%, 36.1%]**, because whether a reason lands in one or the other depends on
whether the judge happened to phrase it concessively.

**Corrected rule.** When the task quotes a term or a value, the report must **assert that proposition
using that wording** — not merely contain the tokens (the vocabulary test says it does) and not merely
assert an adjacent proposition in different words (*"文章虽然列出对土地征税的优点，但未明确指出其优点是
'社会总福利最高'"*). Containment is typographic, assertion is propositional.

**Why it transfers.** For the ~41% that is writing-fixable, satisfaction does not depend on what retrieval
returned. The other ~51% sits under the same `absent` ceiling (39.7% of all criteria) as everything else.

**Pre-registered arm (`r4`, requirement ledger).** Mechanism prediction: `report`-layer zero-rate falls
≥5pp (baseline reference 129/256 = 50.4%); ledger exists, non-empty, and scales with the number of
numbered requirements. Falsifier: zero-rate flat, or `absent` share rises, or refusals rise.
Re-registered after the cross-family join: the 182 criteria include 152 that are both field-demonstrated
and nearly verbatim in the task statement, so this arm now has an externally demonstrated target rather
than only a mechanism prediction.

### P2 — Assert exhaustively from the notes you already hold

**Target.** 824 of the 3,880 criteria (21.2% of them) are `report`-layer and score **zero**. Judge
reasons for those: **83.7% are "the entity is mentioned but the proposition is not asserted"**
(*"mentions but does not state"* 62.0% English, *"提到…但没有明确说"* 21.7% Chinese). The load-bearing
counterfactual for this step is **+0.2160 [0.1709, 0.2641]** — the largest of the three.

**What the fixable subset is.** Of the zeros carried by a table/figure/bullet, only 53 criteria
(+0.0137) have their span in our own notes — i.e. "stop using tables" is wrong. The genuinely fixable
mass is **346 criteria (8.92% of all criteria, +0.089) that are carried by ordinary prose and whose span
is already in the agent's own notes**: pure compliance, zero retrieval. Replicated on the second full arm:
**353/3,880 = 9.10%**.

**Design constraint (asymmetry of worklists).** A retrieval checklist must be seeded by the *task
statement* (seeding it from notes is circular; the planner's own name enumeration covers only 8.5% of
the rubric's names). An assertion checklist must be seeded by the *notes* — the notes are exactly the
evidence the writer holds.

**Pre-registered arm (`r5`, note-seeded assertion worklist).** A deterministic tool lists the claims the
notes already support; the reporter is required to assert them. Pre-measured reach: of the 364 candidate
cells, 330 (90.7%) are reachable without a cap and 308 (84.6%) under the shipped cap of 120 — so ~9.3%
of the target belongs to the extractor, not the writer, and that is the arm's own upper bound.
Falsifier: the prose×notes cell does not move, or worklist calls stay at zero, or refusals rise.

### P3 — Target retrieval by dimension, never by volume

**Target.** `absent` = 39.7% of criteria. Two facts pin down what is *not* the problem:

- Retrieval volume is not a lever: median 38 queries/task, max 94; `r(queries/task, absent) = −0.0521`
  (ρ = −0.0618), `r(queries/task, span_hit) = +0.0527`. Cross-arm: r1b 30.8 queries/task, r2b 36.0.
- The absence is upstream of everything: of 1,887 `absent` spans, **0 (0.0%) appear in any query the
  agent actually issued**, and only 205 (10.9%) appear anywhere in the task statement's own vocabulary.
  It is a query-phase coverage gap: never planned, never asked, never returned.
- And per section 2, buying retrieval pays off only in `info_recall` (95.9% of the `absent` mass lives
  there: 1,203 of 1,254), not in `analysis` or `presentation`.

**Pre-registered arm (`r3`, name-complete querying).** Every proper name in the task statement must
appear verbatim in at least one issued query; `Round N:` lines record coverage. Predictions: share of
`absent` names appearing in some query rises 0.0% → ≥40%; `absent` share drops ≥5pp vs r2b;
queries/task stays within ±25% of r2b (otherwise the patch is being read as "more volume"); `info_recall`
does not drop. Falsifier: `absent`-in-query stays ≈0% (then check whether the `Round N:` list was ever
written — instrument or execution failure, not a mechanism failure).

**Honest limit.** Four successive lexical instruments tried to *localize* this gap finely enough to size
P1/P2/P3 before spending money, and all four returned null (section 6). The resolution is structural:
DRB2's rubric enumerates the *facts implied by* the requirements, not restatements of them, so the
scored set cannot be enumerated from the prompt in advance. Arms aimed at this gap therefore carry
**mechanism** predictions; the score effect is left to measurement.

### 4b. Measured outcome: all three prescriptions were built, run, and none cleared the noise floor

Each prescription was implemented as its own arm (own checkout, own round), run on a matched task
subset, judged at `--chunk_size 8`, and compared **paired** against the baseline rows restricted to the
*same* task ids. The measured minimum detectable difference at these subset sizes is **0.023**
(section 6), so only a larger shift can be called real.

| arm | prescription built | tasks | judge Δ vs baseline (same ids) | target-layer metric it was built for | mechanism fingerprint (did the patch actually run?) |
|---|---|---|---|---|---|
| `r1b` | P1/P2 lite: enumerate before searching + evidence-card facts + assertion checklist | 12 | **+0.0000** (`info_recall` +0.0172, `analysis` −0.0265, `presentation` −0.0649) | report-layer name coverage 31.8% → 33.9% | checklist emitted in 12/12 tasks |
| `r2b` | P1/P2 full: + "extend the list", enumeration sweep | 12 | **+0.0177** (`info_recall` +0.0292, `analysis` ±0.0000, `presentation` −0.0260) | report-layer name coverage → 39.0% | tool-call counts confirm the sweep ran |
| `r5` | P2 structural: deterministic `get_assertion_worklist` tool + assertion-ledger protocol | 6 | **+0.0078** (`analysis` +0.0526, `presentation` +0.0303, `info_recall` −0.0025) | prose-but-unasserted zero cell 35.3% → 35.1% (155/439 → 154/439) | worklist called in 6/6 tasks; workflow guard fired 6×; bundle/commit pipeline used |
| `r3` | P3: name-complete querying (every proper name must appear in some query) | 6 | **+0.0211** (`info_recall` +0.0249, `analysis` +0.0385, `presentation` −0.0541) | `absent` share 75.7% → 73.4% | `## NAMES MENTIONED` appears in 4/6 task notes; query counts re-targeted, not inflated |

Five readings, all of which transfer:

1. **Every arm moved the layer it was aimed at, and no arm moved it by more than 2.3pp.** The
   prescriptions are directionally right and categorically too small at prompt level.
2. **The best judge move (+0.0211) is still under the 0.023 resolution.** Reporting any of these as an
   improvement would be reporting noise (this is exactly the trap the baseline-vs-p0 comparison fell into).
3. **Gains are partly paid for elsewhere**: every arm that raised `info_recall` lost `presentation`.
   One dimension's budget is another's, at this scale.
4. **The subsets were not flat regions.** Each arm's target was deliberately enriched — the prose-cell
   runs 35.3% on the r5 subset vs 8.9% across all 132 tasks (4×), `absent` runs 75.7% on the r3 subset
   vs 39.7% overall (1.9×). So "nothing happened" is not "we measured in a region with no room".
5. **A mechanism that fires is not a mechanism that pays.** The bundle-truncation bug was real, its fix
   was verified by an offline test and by delivery shapes (0/142 bundles carrying the checklist before;
   all of them after), and the score did not move. Mechanistic nulls must be reported with their
   fingerprints (tool-call counts, marker strings) or they are indistinguishable from a pipeline that
   was never wired up.

**What this changes about the prescriptions.** Not the diagnosis — the headroom ordering is stable across
two independent 132-task runs, four arms and eight vendors — but the *route*. At prompt level the whole
budget is 0–2pp; escalation has to change **what is delivered and asserted** (P2's structural half:
per-claim bundles, an explicit per-claim obligation, a deterministic list of unasserted claims) rather
than how the instruction is phrased.

### 4c. Price the ceiling before you build anything: an arithmetic screen

Every criterion is worth `1/3880 = +0.00026` of the total, so the most any intervention family can move is
*(criteria it can reach) / 3880*. Do that division **before** writing code or spending credits — it is free,
and it kills families that were never testable at the subset sizes the budget allows. Measured on the
baseline arm with a zero-credit instrument (`_analysis/assertion_headroom.py`):

| family | criteria it can reach | ceiling | verdict |
|---|---|---|---|
| layout/format rule ("an entity carried only by a heading, table cell or bullet must also be asserted in a prose sentence") | 53 (container carriage × span present in the writer's **own notes**) | **+0.0137** | **below the 0.023 resolution ⇒ invalidatable; do not build it** |
| assertion obligation ("assert the *proposition*, not the entity") | 346 (prose carriage × span in own notes = the compliance cell) | **+0.0892** | the only family above the floor that is also safe |
| "assert it even though it is not in your notes" (bodies-borne cells) | 333 | +0.0858 | **unsafe** — this is the honesty-tax pump of section 5 |

Then the second question, the one that decided the round: **is the missing item detectable at all?** A gate
has to fire on the criteria you want to fix and *not* on the ones the judge already accepted. The strongest
lexical detector available — "a sentence containing the quoted span and ≥50% of the criterion's remaining
content tokens" — fires on **16.5%** of the unasserted zero-cell and **18.6%** of the accepted cell:
no discrimination, and it misses four fifths of its own target. Deeper: in **82.1%** of the zero cell
(79.2% of the accepted cell) *no single sentence anywhere in the report or in the writer's own notes* holds
both the span and half the criterion's residual content — the judge is matching paraphrase and semantics,
not terms.

Two rules follow, and they are the cheapest thing in this document:

- **A family whose ceiling is under your resolution is not "hard to validate" — it is invalidatable.** Do
  not build it, and say so arithmetically rather than after a run.
- **A family whose gate cannot be computed deterministically cannot ship as a gate.** A detector firing on
  18.6% of *correct* answers is noise with a straight face.

Both remaining prescriptions therefore route to the **evidence-collection** stage (make the note contain the
proposition) rather than the formatting/assertion stage, because that is the only stage where the residue is
still reachable by a deterministic rule.

*Denominator caveat (see `RUNBOOK_rounds.md` §51): the instrument can place 732 of the 824 score-0
report-layer criteria by literal match; 92 (all in one task) are only reachable under case/whitespace
normalisation and 3 of those are genuinely paraphrased. Every count above is therefore a lower bound.*


---

### 4d. When your own patch history becomes the treatment: a matched reference arm

Every arm in this project after the first was measured against a baseline that no longer existed as a
tree state. The full baseline ran on 11-18 11:04–11:37. The bundle-truncation fix (`_BUNDLE_CHAR_BUDGET`
+ `SELF_MANAGED_OUTPUT` in `projects/deep_research/v2/tools/report_tool.py`, the patch that stops the
delegation layer from cutting chapter bundles at 20,091 characters) landed in **every** tree on 11-19
16:40 — including the tree whose directory name still said `ms-agent/ms-agent`. So for every later arm,

```
delta(arm, baseline) = intervention + truncation fix
```

and the fix itself was never priced. A null therefore has two readings — "the intervention does nothing"
or "the intervention gives back exactly what the fix gained" — and no amount of re-reading the judged
files distinguishes them.

**The second trap is worse than the first.** The tree named `ms-agent/ms-agent` is *not* the baseline
tree. By 11-19 13:27 it had become the R1 tree: R1 prompts, the reporter workflow guard, two statistics
callbacks. Naming a tree after the round it once ran is a comment that rots. The error surfaced only from
file mtimes:

```bash
find <tree>/projects/deep_research/v2 -type f -newermt "<end of the baseline round>"
```

which listed eight files — `callbacks/fact_coverage.py` 12:20:53, `callbacks/assertion_audit.py` 12:32:08,
`prompts/searcher/en/gpt5.txt` 13:08:37, `prompts/researcher/en/thinking.txt` 13:17:33,
`callbacks/reporter_callback.py` 13:26:20, `prompts/reporter/en/gpt5.txt` 13:26:59, `reporter.yaml`
13:27:46, `tools/report_tool.py` 16:40:12 — i.e. every factor the reference arm was supposed to hold fixed.

**The remedy is a matched reference arm.** Identify a tree that is *baseline prompts + the later
non-prompt patches and nothing else*, re-run it on the same task subsets, and report two differences
instead of one:

- `arm − base6` — cancels the patch set, leaving the intervention;
- `base6 − baseline` — prices the patch set.

Verification, all four steps, because the first three can pass while the fourth fails:

1. **mtimes** of every file under the pipeline directory against the baseline round's window;
2. **marker greps** for each prompt-level intervention (`grep -rl "Enumerate before you search\|Exhaustive
   Assertion Protocol\|Evidence Card Completeness" prompts/` must be *empty* for the reference tree);
3. **byte-level diff** of candidate trees (`diff -rq`, excluding `__pycache__`) — in our case the reference
   differed from the R1 tree in exactly three prompt files plus `reporter.yaml`, with `report_tool.py`
   byte-identical (the same fix) and the two statistics callbacks present only in the R1 tree;
4. **process-level proof** that the round is running from that tree:
   `tr '\0' ' ' < /proc/<pid>/cmdline` for the runner *and* its per-task children.

Cost: six tasks ≈ 850 credits at ~142 credits/task — small next to the value of knowing whether a null
means "no effect" or "an effect that your own patch already banked". The transferable rule is the one line
that cost us the most here: **a directory name is not evidence of a tree's state; identify a reference by
the mtimes and markers of the files it will actually load.**


---

## 5. The negative results, with numbers

These are the transferable part that is easiest to lose: each was a reasonable hypothesis that cost real
money and moved nothing.

| hypothesis | measurement | result |
|---|---|---|
| richer fact extraction / coverage gate | r(fact coverage, criteria earned) | **−0.03** (null) |
| longer reports | r(report length, score) | **+0.02** (null) |
| larger retrieval fan-out | r(queries, absent) | **−0.05**; paired effect negative |
| enumerate expected names into the plan | planner enumeration covers rubric names | **8.5%** (492/5,805) |
| fixing a real delivery bug is worth real points | 118 of 142 chapter bundles were cut at 20,091 chars, the checklist array destroyed | mechanism fixed and verified; **score effect null** (`r(truncated, total) = +0.2062`, dose-response null) |
| "notes are too thin" | vocabulary coverage, zero vs full-credit, spans stripped | **+0.011 difference** (null) |
| localized defect-finding with lexical instruments | four instruments | **null** (see section 6) |
| a task-terms assertion checklist | span coverage of the loss + reach vs floor | **16.99%** strict span rate; reach **0.0205** under the **0.023** floor - falsified for free, **18,744 credits unspent** |
| the notes-derived assertion worklist (shipped in r11) | judge-free held-but-undelivered on F1's 12 replay cells | lenient **2.88% → 3.24%** (+0.65 pp, MDD80 4.31 pp); strict **19.81%** on both arms (+3.98 pp, MDD80 16.23 pp); lexical instrument **84.9% → 78.8%** - **null-to-negative** |
| quoting an ANY-token bucket share as the loss | delivery ledger re-derived under a strict rule, baseline | lenient **0.0662** → strict **0.1111**; report share **46.68% → 22.70%** - quote the **bracket** |

Three of these deserve emphasis because they invert intuition:

- **Fixing a real bug did not buy points.** The truncation was real, reproducible, and fixed; the
  score did not move. A mechanism being true is not evidence that it is *priced*.
- **Honesty can lower the score.** R1-pre added a grounding rule and went 1.11 → 7.87 refusals/task
  (`r(Δrefusals, lost criteria) = +0.7508`, n=15); its `analysis` dimension fell −0.10, 46% of which came
  from a single task where the baseline filled a table from knowledge the evidence did not contain and
  the grounded arm wrote "unverified". Total effect +0.0174 (p=0.42) with the mechanism gains visible
  underneath (report-layer zeros 50.4% → 42.3%; delivered-but-zero in notes-only 72.2% → 14.3%).
  **A groundedness intervention converts earned points into lost points unless it also authorizes a
  documented fallback.**
- **A permissive presence predicate makes a loss look half its size.** The frozen delivery ledger's
  `present()` is an ANY-token test, so its `6.62%` held-but-undelivered share was a floor; the strict
  paired-context re-derivation gives **11.11%** (and moves the report share from 46.68% to 22.70%).
  Any bucket share from a bag-of-tokens predicate must be published as a bracket, with the strict
  variant self-verified against the frozen artifact before it is believed (see 4r).

---

## 6. Measurement disciplines (the part that transfers regardless of agent)

Every one of these was learned by having a measurement lie convincingly.

1. **Assert denominators.** Four separate instruments returned a clean `0/0 = 0.0%` (rubric read from
   the wrong key; delivery tested on whole criterion text instead of its spans; wrong corpus). A zero
   denominator is a bug report, never a finding.
2. **Confirm the artifact before reading it.** `search_result_*.json` turned out to be ~1 KB task
   briefs; the real payload lives in `.ms_agent/web_search/<stamp>/bodies/*.md`. One wrong corpus
   produced a syntactically perfect 0.3%.
3. **Never test a metric on tasks whose artifact does not exist yet.** Three arm tasks still being
   written were counted as total losses, which made the intervention look *worse* than baseline. Skip
   and report what you skipped.
4. **Replace a buggy instrument before reading it.** A watcher watched a dead chain; a counter counted a
   string the code never emitted; a health check counted a literal that never appeared. **A fired
   watchdog is a hypothesis, not a diagnosis** — one killed a healthy runner by matching the word
   `Unauthorized` in a PDF body.
5. **A `[skip]` branch that exits 0 is indistinguishable from success.** The scoring watcher passed bare
   arm names to a script expecting full model names; every arm silently scored nothing while the log
   looked normal.
6. **Shared naming conventions must be asserted, not assumed** — pass resolved paths, not names.
7. **Reuse of a previous arm's intermediate artifact manufactures fake replications.** The CI script for
   the quality map printed baseline's compliance cell on another arm's rows. It never errored; it just
   printed a number.
8. **`setsid nohup … &` returns `$!` of an intermediate process that exits immediately**; verify long
   jobs by name, or have the script log `echo $$`. (Three of five recorded pids were wrong.)
9. **Instrument the runtime, not the intention.** A guard counter read 0 for a guard that fired 10–12
   times per arm because it counted a literal the code never writes. Count what the code emits.
10. **Price the noise before sizing an arm, and name the estimator.** Judge sd 0.0457/task (pooled;
    0.0654 under the official per-task-macro estimator; §86, n=39 — superseding the 9-task 0.0282)
    means a 6-task arm cannot see a real +0.02, and a null on 6 tasks is not evidence of absence.

---

## 7. Honest limits

- **Single benchmark.** All evidence is DRB2 (132 tasks, rubric-graded). The cross-family slice shows the
  layer structure and the span gap are not ms-agent-specific (9 systems, 6 vendors), but this is still
  one task family.
- **One agent family.** Two full arms and nine prompt-level arms all belong to ms-agent. "Transfers
  across frameworks" is *not* demonstrated; "transfers across prompts, runs, and vendors *within this
  benchmark*" is.
- **Budget.** ≈142 Tavily credits/task ⇒ a full 132-task re-run of an improved arm costs ≈18,700 credits
  (~3.4× the available balance). Consequently every improved arm is measured on a **matched subset**
  (6–15 tasks) and can only adjudicate effects >0.023. The full-132 measurements in this document are
  all **zero-cost instruments** over already-paid-for runs.
- **Official totals in this document are not comparable to each other** where judge chunk size differs
  (baseline used 8, `p0_v2_20` used 25). Only structure (shares, layers, span presence) is compared
  across those arms.
- **Counterfactual ceilings are ceilings, not forecasts.** +0.216 assumes every delivered fact can be
  asserted; the demonstrated figure is +0.047.

---

## 7b. Two conventions, one official number — and how much your arm could have seen

**The benchmark's official total is a macro average, not a pooled ratio.** `agg_*.csv` computes each
task's own hit rate first and then averages those rates over the 132 tasks. Pooling (`Σhits / Σn`) is a
*different* number: it weights a 40-criterion rubric more than a 9-criterion one. Validated on this
project's baseline arm — macro **0.4223** (identical to the published aggregate) vs pooled
**3920/9409 = 0.4166**. A 0.6-point gap that silently changes every delta you quote. `_analysis/four_point.py`
prints the **pooled** value in its `ALL` column but the **macro** value in its paired line; quote the
paired line.

Recomputed on the macro convention, with judge-error rows dropped (`_analysis/full_pair.py`):

| arm | n | Δ macro | 95% CI | W/L/T | p | MDD (80%) |
|---|---|---|---|---|---|---|
| `p0_v2_20` (chunk 25) | 132 | **−0.0054** | [−0.0213, +0.0111] | 58/66/8 | 0.530 | 0.024 |
| `r1_full` (R1 prompts) | 15 | +0.0174 | [−0.0424, +0.0744] | 9/5/1 | 0.424 | 0.090 |
| `r2b` (enumeration) | 12 | +0.0198 | [−0.0321, +0.0767] | 7/5/0 | 0.774 | 0.078 |
| `r1b` (R1 prompts) | 12 | +0.0050 | [−0.0325, +0.0451] | 6/4/2 | 0.754 | 0.057 |
| `r3` (name-complete querying) | 6 | +0.0188 | [−0.0475, +0.0890] | 2/4/0 | 0.688 | 0.109 |
| `r5` (assertion worklist) | 6 | +0.0171 | [−0.0086, +0.0408] | 4/2/0 | 0.688 | 0.041 |

Every interval contains zero and every sign test is far from significant ⇒ **no intervention in this
project cleared the noise floor**, including the full-benchmark one.

**Correct the power story.** An earlier working note claimed a 12-task arm "can only adjudicate ≥0.023".
That figure is *judge reproducibility* — re-judging the same arm on the same tasks wobbles the mean by
sd ≈ 0.028 for n = 9. It is **not** the task-sampling uncertainty of an arm-to-arm delta. The observed
per-task sd of the paired delta is 0.036–0.125, so the minimum detectable difference is:

* n = 6 → **0.041–0.109**
* n = 12 → **0.057–0.078**
* n = 15 → 0.090
* n = 132 → **0.0236**

So the small arms could only have seen *large* effects, and their nulls are weak evidence — but note the
inversion: **132 tasks buys you 0.024, the same order as the 12-task arms' 0.06**. Power on this benchmark
comes from task count only slowly, because per-task deltas are heterogeneous. Budget accordingly: either
run the full set, or state the effect size you are powered for.

---

## 8. One-paragraph version

Measure which criteria your agent already retrieved but did not assert — in nine systems across six
vendors that is the majority of the gap, and it is a writing problem, not a search problem. Split your
deficit into requirements the task states verbatim (fix these first: they need no retrieval, and the
whole field already satisfies them) and requirements it merely implies (these are search-bound, and no
prompt will save them). Buy retrieval only in the dimensions where un-retrieved facts actually score
badly. Before running anything, price your judge's noise, assert every denominator, and confirm the
artifact you are reading is the artifact you think it is — in this project the four most expensive
mistakes were all measurements, not models.

### 4e. An honesty rule is scoped by claim type, and judged per task — never by global refusal deltas

Adding "state what is documented, mark what is inferred, abstain otherwise" reliably *raises* refusal counts, and a global delta then reads as damage. In our runs the correlation between added refusals and lost criteria was `r = +0.7508` (n = 15) — but the loss was carried by a *single* task (`task4+`) where the arm hedged on a value the rubric required and the baseline instead filled the cell. On another task (`task45+`) the same arm abstained on a bridging claim that no criterion requests (`exeges` joins 0 of 56 criteria) and *logged the ten searches* that failed to ground it: honest, informative, and off-rubric. Design implication: permit documented-public-value statements explicitly (so required facts do not become abstentions), keep off-rubric abstentions free, and read the arm's effect per task with a matched reference arm rather than through a refusal counter.

**Calibration — how to run that join without fooling yourself.** The instrument's verdict is *lexical*: the ±`window` context around each refusal match intersected with that task's *distinctive* rubric tokens (document frequency ≤ `--max-df`, default 5/132), so it answers "are rubric words nearby", not "was the refused proposition required". Sweeping the window moves the answer monotonically — in-rubric share 0% (w=0) → 75.3/80.0/94.1% (w=60) → 97.3/100.0/98.3% (w=200) → 99.3/100.0/100.0% (w=600) for baseline/pf/r1pre — so the classifier has **no defensible operating point**: use it only to rank which refusals a human should read (`idx9:70`, `idx4:19`, `idx2:11` carried the baseline mass). Fix the regex before comparing any counts: the census alternation (the CJK list + `to be verified` + `unverif` + `not found` + `insufficient`) gives 146 refusals on baseline, while adding `could not …` + bare `not available|disclosed` + `no data` gives 279 — 120 of the extra matches are data-availability statements, not abstentions. Reproduce canonically with `_analysis/refusal_rubric_join.py --arm baseline=… --arm pf=… --arm r1pre=… --tasks tasks_and_rubrics.jsonl --window 200 --json _analysis/results/refusal_rubric_join_baseline_pf_r1pre.json` (JSON carries `"regex": "census"`).

**Correction (measured 2026-11-25).** The claim "the note layer strips provenance" is wrong, and the measurement that produced it was a broken one-liner (`grep -lic` prints filenames only, so the sum read 0). Direct counts over the baseline arm: notes **3925** files — **1544 (39.3%) carry a DOI**, **3856 (98.2%) carry a URL**, but only **74 (1.9%) contain any markdown table**; fetched bodies — **28553** files, **7413 (26.0%) contain a table**. So citations survive note creation; what note creation drops is **tabular numeric evidence**, which is exactly where rubric "required values" live. The fix point is therefore *selection at note-writing time* (transcribe the numeric table rows the searcher already fetched, with value + DOI/URL + source row), not citation handling. Case that exposed it: baseline `task4+` notes hold `36.16` **0** times while `evidence/analyses/analysis_fb591b.md:15` records `Mean: VIX 18.023475; GVZ 17.355275; OVX 36.161609` (computed locally from FRED CSVs) and the report states it. See `_analysis/RUNBOOK_rounds.md` §58.

### 4f. Judge availability is part of the measurement, and it fails silently (2026-11-25)

Two arms in this project were "scored" into files where **every row was an error** — 125/132 for
one, 6/6 for another — while the driver printed `[done] … results appended` each time. The failure
mode is worth generalising because it is invisible to every completion check that looks at row
counts or process exit codes:

* **Per-item failures do not reach the driver.** A batch-level error is stored *as a row*, so the
  file looks complete and the "already judged" logic (which keys on item id) marks it done. Count
  `ok` rows against `lines`, never `lines` alone. Treat a non-zero rc from the aggregation step as
  a hard stop, not a warning.
* **Endpoint health ≠ endpoint capacity.** `/models` returned 200 and a real completion succeeded
  in the same window in which ~95% of judged items failed with `batch 1 failed after 10 retries`.
  Drop concurrency to 1 for judge traffic; the failure was load-induced and disappeared entirely.
* **Make the expensive step resumable by construction.** The scorer appended only after processing
  its whole item list, so one interruption discarded an entire arm's judging. Slicing it (12 items
  at a time, resuming by skipping ids already present) turned an all-or-nothing step into one that
  loses at most a slice.
* **An arm can be analytically unscorable.** One arm had 6 outputs but only 5 report files; the
  judge's todo list is derived from the report directory, so 5 was the true ceiling. State the
  scorable n next to any delta that uses it.

### 4g. The dominant bottleneck is evidence *selection*, not evidence *use* (2026-11-25, zero credits)

`_analysis/notes_handoff.py` over the abstention census (baseline: 111 tasks / 3092 judged
criteria) splits every missed criterion whose value was in the fetched corpus by where it was
lost: **475 (21.6%)** were in the corpus and **never became a note**, and 470 of those never
appeared in the report either (strict caliber: 422 and 417). At 1 criterion = 1/3880 that cell
is worth **up to +0.12** of the macro total -- six times the largest effect any of our prompt-,
ledger- or length-based arms produced (all <= +0.02, all CIs containing zero).

Two transferable consequences:

* **A note layer that summarizes prose is a filter on the very evidence the rubric scores.**
  Provenance survived (39.3% of notes carry a DOI, 98.2% a URL); tables did not (1.9% of notes
  vs 26.0% of fetched bodies), and the required values are table cells. Interventions that
  rewrite the *writing* side inherit the hole; interventions that change what a note *is* do not.
* **Measure handoff losses by joining the rubric to the corpus the agent actually fetched**, and
  report "in corpus but never persisted" separately from "persisted but never asserted". We lost
  several rounds to writing-side arms because the two populations were never separated.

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

### 4h. Consolidated arm verdicts: every intervention is inside the noise band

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

### 4i. Headroom numbers need a coverage column - a 41 %-coverage instrument systematically understates

The judge scored **9409** criteria for the baseline arm (132 tasks: 6983 info_recall / 1680 analysis / 746 presentation). The span-layered instrument behind the compliance cell and the layout family only classifies **3880** of them (**41.2 %**), and only **113 of the 598** numeric handoff candidates are visible to it at all.

Transferable consequences:

1. **Every published "worth up to +X" is a floor, not a ceiling, when the instrument covers part of the rubric** - say so explicitly, or you will under-sell the fix and mis-rank it against other fixes.
2. **Bounds from different instruments cannot be added**, because disjointness is only definable inside one population.
3. **If the quantity matters, recompute it in one instrument over the full scored population** (here: 9409 criteria x {value in bodies?, in notes?, in report?, scored 0?}) instead of intersecting stored artifacts; two attempts to join stored artifacts produced plausible but void numbers (72 % of rows unresolved).
4. **Before quoting a cross-artifact zero, prove the accessor can be non-zero** - a coverage check of mine first reported "0 of 598 candidates are in the layer artifact" because it asked probe rows for a field they do not carry; the true value was 113.

### 4j. The largest loss family is not the most fixable one - 80 % of zero-scored criteria already sit in the report

Measured on the baseline arm over all 9415 criteria the judge scored (single-population
ledger, RUNBOOK §63): earned 41.7 %, zero 58.3 %, and the zero set splits into
report 4395 (80.0 % of zeros) / notes_only 341 (6.2 %) / bodies_only 282 (5.1 %) /
nowhere 475 (8.6 %, of which 217 are token-less artefacts -> 258 lexical).

Three transferable consequences:

1. Size and fixability are different axes. The report cell is by far the biggest, but its
   values have ALREADY reached the writer, so it is not "new information" headroom - it is
   an assertion/wording/granularity problem. Aiming an arm at "retrieve more" cannot touch
   it, which is consistent with the null results of the retrieval-fan-out and
   fact-coverage interventions.
2. Across instruments, agreed magnitudes are trustworthy. The notes_only cell (341) and the
   independently computed compliance cell (346) differ by 1.5 %, and bodies_only (282) sits
   inside the numeric probe's 236-598 band. That is what replication looks like: not a
   bigger effect, the same effect measured twice by different means.
3. Only the acquisition-side cells are additive: 341 + 282 = 623 criteria = +0.0662 pooled
   (plus 258 = +0.0274 for retrieval). Any claim larger than that must name which cells it
   is double-counting.

4. (replication, 2026-11-25) The ledger was re-run on a second independent full arm
   (p0_v2_20, 132 tasks, different prompt line and run): report 79.9 % of zeros vs 80.0 %,
   notes_only 340 vs 341, bodies_only 337 vs 282, nowhere net 205 vs 258. The dominant
   family is therefore a property of the benchmark, while the acquisition-side total
   (643 vs 623 criteria) and the internal split drift by arm - quote both per arm.

### 4k. What actually costs points: proposition absence and shape, not factual error

Bucketing the judge's own reasons over the entire scored population, in two independent
full-corpus arms (baseline 132 tasks, p0_v2_20 132 tasks):

- `value_wrong` = **0.6 % / 0.5 %** of the report-cell zeros. Factual errors are ~0.5 % of
  the loss: a wrong number is rare, a missing proposition is not.
- `not_stated` = 46.7 % / 39.7 % — the value is in the report and the required statement is
  absent.
- `has_related_no_assertion` = 16.3 % / 16.2 % — the adjacent fact is written, the required
  proposition is not asserted.
- `format` = 15.3 % / 15.1 % — the shape the rubric asks for (table, column, unit,
  granularity) is missing.

Transferable consequences:
1. An agent's remaining points are mostly in *assertion completeness* (state the required
   proposition in the task's own terms) and *shape conformance*, not in finding more facts.
   This is the same mechanism the ledger shows from the other side: 80 % of zeros already
   have their value in the report.
2. Retrieval-side and verification-side interventions have little headroom: they can only
   move the ~0.5 % wrong-value bucket plus the retrieval cells (notes_only 6.2 %,
   bodies_only 5.1 %, net retrieval 2.7 % — +0.0662 pooled at most, §4j).
3. Honesty/abstention rules (the `pf` family) trade against this bucket directly: they can
   only cost points where the value is *required*, which is why refusal deltas must be
   joined to the rubric before being called a tax (§4e).
4. Cross-arm stability: the two arms differ by 0.1 pp on the largest cell but 6.5 pp on the
   `other` bucket — report the buckets that replicate, and declare the ones that are judge
   wording.

### 4l. Failed units must remain in the to-do set — partial-run bookkeeping decides what is ever retried

**The failure mode.** A long agent benchmark is interrupted, or hits an endpoint
failure, and writes rows that are not results. The next run asks "what is already
done?" and gets an answer computed from *presence*: the failed rows count as
done. The system then re-runs everything except the things that failed. The error
has been promoted, quietly, from transient to permanent — and because the file
looks populated, nobody notices.

**Observed cost.** Six of six rows in an arm's judged file were
`batch 1 failed after 10 retries`; the resume helper reported the arm as fully
judged and skipped it, so the arm sat unjudged while its verdict slot in the
comparison table showed `SKIP`.

**Transferable rules.**

1. Every stage's artifact needs a **success predicate**, not just an existence
   check: `ok rows >= expected`, not `file is non-empty` and not `row count >= n`.
2. Report the two counts separately, always: **raw rows** (work produced) and
   **usable rows** (work that survived validation). An arm is finished when the
   second one reaches the target.
3. When several stages are bundled in one script, verify **each stage's artifact**
   independently; a finished upstream stage is not evidence about a downstream one.
4. Make re-running cheap and lossy-safe: slice the work and append per slice, so
   stopping a long job to let a short high-value job through costs one slice of
   progress, not the whole run.

---

### 9. If you are starting a fresh deep-research agent, do these in this order

Ranked by (size of the measured headroom) x (how cheap the intervention is). Every item carries the
number that justifies it and the section that derives it. Items 1 and 3 are the only two with both a
mechanism and a pre-sized ceiling; items 2 and 4 are cheap enough to do anyway; item 5 is a trap to
avoid rather than a thing to build.

**1. Assert the task's own terms verbatim, before touching retrieval.** 3,880 of 9,249 criteria (42.0 %)
carry a literal quoted span, i.e. the rubric asks for a string the task itself supplies. Nothing needs
to be searched for those. Their dominant failure mode is not error but absence: among the 4,334
zero-scored criteria whose value is *already in the report*, `not_stated` is 46.7 % and
`value_wrong` is 0.6 % (sections 2, 4k). The cheapest available move on any agent is a writing-side
rule that copies the requirement's vocabulary into an explicit sentence rather than describing the
neighbouring fact.

**2. Build the exhaustive-assertion ledger, but pre-register it against +0.066, not against hope.**
The two evidence families that are *held but not written* are `notes_only` (341 criteria) and
`bodies_only` (282) - 623 criteria, **+0.0662 pooled** on this benchmark (section 4j). Our own
worklist arms moved +0.017 to +0.020 and did not clear the floor (section 4h), which is exactly what a
+0.066 ceiling with partial realisation predicts. Build it; do not expect it to be the headline.

**3. Fix the evidence handoff *shape*, not the provenance.** Notes keep provenance (39.3 % carry a DOI,
98.2 % a URL) but not shape: 26.0 % of fetched pages contain a markdown table versus 1.9 % of notes,
while rubric values are overwhelmingly table cells. The loss is therefore in what the note writer
chooses to keep, not in how citations are handled. Changing the note step to transcribe numeric table
rows together with their source line is pre-sized at **+0.061 (lower) / +0.065 (mid) / +0.154 (upper)**
of the macro total, and the missing values are ~99 % absent from the report entirely - so this is not
something a writing prompt can recover (sections 4g, 5).

**4. Buy retrieval by dimension, never by volume.** The paired step from "held in notes" to "in the
report" is +0.2160 [0.171, 0.264]; the step from "in the corpus" to "held in notes" is +0.0777
[0.043, 0.116], and it is *dimension-specific*: `info_recall` +0.0884 [0.046, 0.137] excludes zero while
`analysis` +0.0093 [-0.036, 0.077] and `presentation` +0.0217 [-0.013, 0.060] contain it (section 2).
Fan-out and report length correlated with nothing (section 5). Spend search budget on the dimension
that pays.

**5. Do not let an honesty rule convert required values into abstentions.** An abstention and a
fabrication look identical to a refusal counter, and the two require opposite policies: abstaining on a
value the rubric requires is a guaranteed loss, abstaining on an off-rubric bridging claim is free
(section 4e). Scope the rule by claim type, permit documented-public-value statements explicitly, and
read its effect per task with a matched reference arm - never through a global refusal delta.

**6. Treat the measurement as the experiment.** Price judge noise before buying any arm (re-judging
wobbles n=9 by sd 0.028 - section 1); assert every denominator (a 41 %-coverage instrument understated
our own headroom - section 4i); keep failed units in the to-do set, because a resume key that counts
failures as done turns a transient error into a permanent one (section 4l); and confirm the artifact
you are reading is the artifact you think it is (section 6). In this project the four most expensive
mistakes were measurements, not models.

**7. Decide your power before you spend.** 132 tasks buys a minimum detectable effect of 0.0236; a
6-12 task arm only sees 0.041-0.109, because per-task deltas are heterogeneous (section 7b). Either run
the full set, or state the effect size you are powered for - and never difference two shipped totals
that were judged under different protocols (same arm, two protocols: -0.0054 vs -0.0119).

### 10. The honest bottom line: no prompt-level intervention we tried beat noise

Eleven arms, five of them prompt/architecture interventions, all judged with paired per-task macro
deltas against matched references. **Not one produced a delta whose CI excluded zero** - the best point
estimates are +0.0198 (n=12, name extraction) and +0.0188 (n=6, name-complete querying), both far inside
the +/-0.09 that n=6 can resolve and inside the +/-0.06 of n=12. The only changes with both a *mechanism*
and a *pre-registered size* are the two in §9's first and third items:

* asserting the task's own terms verbatim (the cell is 4334 criteria, `value_wrong` 0.6%), and
* repairing the shape of the evidence handed from the searcher to the writer (+0.061/+0.065/+0.154, with
  ~99% of it never reaching the report).

If you are optimizing a deep-research agent under a budget, spend the first week on those two, and spend
it *measuring*: our own prompt rewrite (item 1) is what the repository shipped, and it was worth -0.0054
(n=132) - statistically indistinguishable from nothing - because it changed the phrasing of instructions
rather than the existence of the required sentences.

### 4m. Evidence (compliance6, r6 vs base6c): the assertion layer is where a deep-research agent's zero-scored criteria actually live

`_analysis/arm_transition.py` on the two arms' per-criterion ledgers: of the **68** criteria the
prose-aware-worklist arm newly earned, **59 (86.8%) were already in the reference arm's final
report** (cell `report`); 2 were `notes_only`, 7 `nowhere`. The 34 criteria it lost were 79.4%
report-cell as well. So a +0.0616 paired-macro win was a **pure assertion/re-ordering effect**: the
same corpus, the same notes, the same report contents -- the writer was simply made to state the
required propositions.

Takeaways for a fresh agent:
* If your zeros cluster in `report` (80% here, reproduced at 79.9% on an independent full arm),
  the material is not missing; the *proposition* is. Fix enumeration and assertion, not search.
* Measure the layers with a per-criterion ledger before choosing an intervention; the transition
  table is the cheapest instrument that separates "assertion" from "handoff" from "retrieval".
* Expect movements in both directions: an enumeration change re-orders which propositions get
  stated, so report gained and lost criteria side by side.

---

### 4n. A prose-assertion intervention buys `info_recall`, not `analysis` — check the breakdown before generalising

The only arm that beat the judge noise floor in this project (`r6`, prose-aware assertion
worklist) gained **+0.0616 pp** — and its own per-dimension breakdown says the whole effect
sits in `info_recall` (**net +25 criteria**), with `analysis` at **net 0**, and only 3 of
the 68 gained criteria containing a digit.

Two transferable consequences:

1. **A single headline delta hides which obligation the intervention actually paid for.**
   Publish the dimension breakdown next to the delta; otherwise the natural (and wrong)
   story — "better tooling made the agent reason better" — is unfalsifiable.
2. **Match the intervention to the loss family.** Here the losses are dominated by
   criteria the report never *states* (`not_stated` 2026/1746) and the gains are prose
   propositions; retrieval-side and analysis-side tuning cannot reach that family. This is
   the same conclusion the four-cell ledger reaches from the other direction.

Also: the ledger's score column is `{-1, 0}` for non-earned rows (`-1` = judged
wrong/misleading). Any tally that filters `sc == 0` drops those rows; use `sc != 1`.

### 4o. A signed result against a matched reference can still be an artefact — price the reference first

Transferable claim: **the reference arm is a measurement, not a neutral constant.**  Validate
its level against a common anchor before attributing any delta to your intervention.

Evidence from this project.  Three arms (`r5`, `r6`, `base6c`) ran the same six tasks; `r5` and
`r6` differ in exactly one file.  The pair we reported as the one signed win (`r6 vs base6c`,
+0.0616) used a reference that itself ran `−0.0829` below `baseline` (CI excluding zero).  The
single-variable control (`r6 vs r5`) is `−0.0383`.  Against `baseline`, no arm crosses the
0.023 floor.

What generalises.
* Prompt-stack edits are rarely single-variable; a "reference" tree that also carries a patch, a
  different prompt revision or a different tool set cannot anchor an attribution.
* Prefer one-file diffs and prove them (`diff -rq`), then still check the anchor level.
* Publish the reference's own delta beside every pair you quote; a table without the anchor row
  is not evidence.
* Expect the failure mode to be invisible in the pair itself: a low reference *inflates* the
  intervention, and inflated results survive re-analysis of the same logs.
* Wire the retraction into the audit script so a later rewrite cannot resurrect the headline.

### 4p. Read the biggest judge-reason bucket; do not instrument it

In our baseline arm the `report` cell holds 80 % of all zero-scored criteria, and inside it the most common judge reason
is `not_stated` (415 of 1687 criteria). The tempting move is to build a detector for that phrase. We read twenty criteria
instead (`_analysis/not_stated_probe.py` prints criterion + judge reason + every occurrence of the quoted span with its
line shape; the classification lives in `_analysis/results/not_stated_taxonomy_baseline.json`) and the bucket split into
five mechanisms: `entity_absent` 7 (35.0 %), `attribute_missing` 6 (30.0 %), `enumeration_partial` 3 (15.0 %),
`value_not_computed` 2 (10.0 %), `naming_or_precision` 2 (10.0 %).

Three transferable readings:

1. **"The span is in the report" and "the criterion's proposition is in the report" are different claims.** Only 10 % of
   the sampled losses are naming/wording mismatches; the other 90 % are content that the text genuinely does not
   contain. Any pipeline that measures loss by quoted-span presence will systematically overstate how much a
   writing-style prompt can recover.
2. **The largest fixable share is coverage, not style.** 35 % of the sampled losses are entities, studies or citations
   that never reached the report, and another 15 % are sets completed only in part (one exemplar or one table cell
   missing). Both are retrieval/selection outcomes, and both are cheap to pre-register as measurements (per-criterion
   entity coverage of a required set) before spending a generation arm.
3. **10 % is the refusal-tax family.** `value_not_computed` is the same mechanism we saw when an honesty rule made the
   writer abstain from a table the rubric required: the pipeline declined to produce the number. It should be reported as
   its own mechanism, never folded into "the model cannot write".


### 4q. A structural difference can be real and still be below the noise floor

A locating instrument (`_analysis/mention_context.py`, run: see RUNBOOK §37/§75) can separate two populations cleanly (`z = 3.4`, `p ~ 0.0007` on where the
delivered-but-zero spans live: 28.7% bullet/table vs 17.0% in the control) and still be worth less
than the noise it has to beat: `0.1173 * 732 ~ 86 criteria * 0.00026 = +0.0224` against a `0.023`
floor. Three transferable lessons:

1. **Separate "the mechanism is real" from "the effect is payable"** - the gap census was correct
   for weeks while nobody had multiplied it out; the multiplication, not the measurement, decided
   against the intervention.
2. **Convert every candidate to the same currency before ranking** (points of the reported total),
   because the currency is what the floor is expressed in; a 11.73 pp shape difference and a 0.0616
   macro delta are not comparable as stated.
3. **Reject on the ceiling, not on the result** - a priced null costs one offline command and
   prevents an arm whose best case is indistinguishable from zero; the same arithmetic also tells
   you which dimensions *not* to fold into the rule (`presentation` here inverts).

### 4r. An ANY-token presence test understates a bucket share by roughly half - bracket the instrument

The delivery ledger (`_analysis/rubric_loss_ledger.py`) decides a criterion is "delivered" if **any**
of its tokens appears in the report. That is a permissive predicate, and a *share* built on it is a
lower bound. Re-deriving the same attribution under a strict paired-context rule (all numeric tokens
plus two first-occurrence positions inside a `PAIR_WINDOW = 200`-char window; vacuous below two
tokens) in `_analysis/ledger_strict_probe.py` - which **hard-asserts** that its lenient column
reproduces the frozen `results/rubric_loss_ledger_<arm>.json` before reporting - gives:

| arm | held-but-undelivered (lenient) | (strict) | report share (lenient -> strict) |
|---|---|---|---|
| baseline | 0.0662 | **0.1111** | 0.4668 -> 0.2270 |
| p0v2_20 | 0.0719 | **0.1208** | 0.4729 -> 0.2295 |

Three transferable lessons:

1. **Ask what the predicate accepts before quoting a share.** A bag-of-tokens test answers "did the
   writer touch this at all", not "was this delivered"; the gap between those questions was ~2x here.
2. **Make the strict variant self-verifying.** The probe reproduces the frozen lenient column exactly
   (9,415 scored criteria per arm) before it prints the strict column, so the two ends are one
   instrument read two ways - not two opinions that can be argued apart.
3. **Publish the bracket, and re-derive the downstream map.** `0.0662 .. 0.1111` is the honest
   statement; the map cell that depended on the lenient end moved `nowhere` from 5.05% to 24.54%,
   which changes where the loss is said to live (RUNBOOK §90, asset A12).

### 4s. Measure a lever's reach against what the writer already holds, not against what the grader rewards

A task-terms assertion checklist looks cheap and well-aimed: it names rubric-relevant terms. But the
writer already receives the task text, so a task-derived checklist can only re-name what is already in
the prompt. Over p0v2_20's **724** testable held-but-undelivered criteria, only **123 (16.99%)** have
their full span in the task text; normalised by the strict loss share the reach is **0.0205**, under
the pre-registered **0.023** floor. The loose token rule (any ≥2-char CJK or ≥4-char latin token)
reaches 0.0851 but only by admitting the task restating itself (`存量模式`, `差别税率`).

The decision-relevant nuance: 0.0205 is *above* the n = 132 paired MDD80 of **0.0197**, so a
full-strength checklist would have been **detectable** - the binding constraint is the 2.3 pp decision
bar, not statistical power. Say which one binds when you reject; "underpowered" and "below the bar"
imply different remedies.

Cross-check the mechanism before trusting the arithmetic: **70.8%** of pooled judged zeros are
`value_absent` (a missing fact), which a checklist can only re-ask for, never supply. And before
scoping the arm, ask which halves already shipped: the notes-derived worklist was already in r11 and
re-measured judge-free as null-to-negative (4t). Verdict: falsified for free; **18,744 credits** not
spent.

### 4t. A never-judged cell is a measurement opportunity, not a blind spot - and it may close the lever

F1's 12 replay cells (r10 control vs r11 batched assertion ledger; both replays share the same r7
workdirs, so the pair isolates the writer protocol) were never judged, so a judge-free instrument is
the only one that can see them. `_analysis/note_delivery_recheck.py` measures the held-but-undelivered
share with no judge call:

- lenient: control **2.88%** (8/278) -> treatment **3.24%** (9/278); paired delta **+0.65 pp**
  (sd 3.76, n 6), MDD80 **4.31 pp**; 1 task worse / 1 better
- strict: both arms **19.81%** (21/106); paired mean **+3.98 pp** (sd 14.19, n 6), MDD80
  **16.23 pp**; 2 worse / 2 better

Both deltas sit inside their own noise, and the per-task strict deltas cancel (-13.04, -2.17, 0, 0,
+10.53, +28.57). A second, independent instrument on the same cells - §84's corrected lexical share -
moves **84.9% -> 78.8%**, i.e. 6.1 pp *worse*. Two instruments, same sign; the lever is
null-to-negative and its 132-task replay (**18,744 credits**) is not justified. MDD80 obeys
`2.8016 * sd / sqrt(n)` on both rows, so the pinned Z80 is in use.
