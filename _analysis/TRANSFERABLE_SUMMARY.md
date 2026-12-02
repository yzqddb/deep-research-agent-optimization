# Transferable optimisations for a general deep-research agent

Consolidated, evidence-graded summary of everything this project learned while tuning the
ms-agent `deep_research` v2 agent against **DeepResearch Bench II** (132 tasks, 9,407–9,415
judged criteria).  Companion files: `TRANSFERABLE_OPTIMIZATIONS.md` (findings, 902 lines),
`TRANSFERABLE_PLAYBOOK.md` (procedures, 2,713 lines), `RUNBOOK_rounds.md` (raw log, 2,887
lines), `REPORT_TO_ADVISOR.md` (2-page plain-language brief).

Every number below is reproducible with the scripts in `_analysis/`; each section names the
instrument so a reader can re-run it rather than trust the prose.

---

## 0. Headline

Nine interventions were run end-to-end (five prompt-level, one architecture-level, plus
controls).  **No intervention we ran beat judging noise against the full-set baseline.**
One pairing did clear the floor (`r6 vs base6c`, +0.0616) — and it was an artefact of a
reference arm that itself ran 0.0829 *below* baseline; the clean single-variable contrast
(`r6 vs r5`) is **negative**.  That retraction is recorded in §2 and re-checked by the audit
script, so it cannot silently come back.  The useful output
of this project is therefore not "a better prompt" but a **loss map**: where the zeros
actually live, which layer to buy, and how to tell whether your own intervention moved
anything.

---

## 1. Where the zeros live (the loss map)

Full population, baseline arm, `_analysis/rubric_loss_ledger.py` (cells are disjoint and sum
to the zero total; the instrument asserts this internally):

| cell | meaning | criteria | share of 5,493 zeros |
|---|---|---|---|
| `report` | value already in the agent's own final report, judge still scored 0 | **4,395** | **80.0 %** |
| `notes_only` | persisted to notes, never reached the report | 341 | 6.2 % |
| `bodies_only` | fetched page contained it, never persisted to notes | 282 | 5.1 % |
| `nowhere` | no carrier found in the run's artefacts (net of 217 tokenless rows: 258) | 475 | 8.6 % |

Earned overall: 3,922 / 9,415 = **41.7 %**.  Pooled per-criterion value = **+0.00026** of the
macro total (the official metric is a per-task macro, so quote pooled figures only as sizes).

**Replicated on a second, fully independent 132-task arm** (p0_v2_20: different prompt route,
different run): `report` **79.9 %**, notes_only 340, bodies_only 337, nowhere net 205.  The
main family reproduces to 0.1 pp; the *allocation* between the two acquisition-side cells
drifts — so quote acquisition headroom per arm, never from one arm.

**What the 80 % actually is.**  Judge-reason buckets for the `report` cell
(`_analysis/report_cell_reasons.py --ledger-rows`, full population):

| reason | baseline (4,334) | p0_v2_20 (4,401) |
|---|---|---|
| `not_stated` | 46.7 % | 39.7 % |
| `other` (judge prose outside the template) | 18.2 % | 24.7 % — **not comparable across arms** |
| `has_related_no_assertion` | **16.3 %** | **16.2 %** |
| `format` (shape/unit/table) | 15.3 % | 15.1 % |
| `citation` | 2.8 % | 3.6 % |
| `value_wrong` | **0.6 %** | **0.5 %** |

Factual correctness is almost never the failure.  ~63 % of the biggest cell is "the material
is in the report but the required proposition is not asserted".

**Cross-checked against seven third-party systems on the same tasks** (`_analysis/external_gap.py`,
`$BT/DRB2-dataset/`, re-derived 2026-11-25 — not a string match): of the rubric criteria the judge
scored 0, **182 (4.7 % = +0.047) are stated by at least five of the seven** and missed by us; the
reverse (we state it, at most one of seven does) is 46, so the total asymmetry is **3.96 : 1** —
and **22.5 : 1** on the presentation dimension.  In other words a visible slice of our zeros is
material the rest of the field already writes down: same "not asserted" mechanism, bounded by
what others demonstrably can produce.

---

## 2. Which layer to buy (the causal test)

**Retraction (2026-11-25, same day as the first write-up).** An earlier version of this file
called the prose-aware worklist the one effect that cleared the noise floor (`r6 vs base6c`,
+0.0616).  That comparison is **not interpretable as the extractor's effect**, because it
carries the whole R1–R2 prompt stack *and* a reference arm that ran low.  `r5`, `r6` and
`base6c` all ran the **same six tasks** (idx 2, 22, 43, 47, 68, 78), and `r5 → r6` differs in
exactly one file (`projects/deep_research/v2/tools/report_tool.py`), so the single-variable
test exists:

| comparison | n | delta | CI95 | W/L/T | verdict |
|---|---|---|---|---|---|
| `r6 vs base6c` (what we first reported) | 6 | **+0.0616** | [+0.0068, +0.1502] | 4/0/2 | SIGNED |
| `r5 vs base6c` (prompt stack + tool, no extractor change) | 6 | **+0.0999** | [+0.0296, +0.2271] | 6/0/0 | SIGNED |
| **`r6 vs r5` (extractor alone)** | 6 | **−0.0383** | [−0.0785, −0.0024] | 2/4/0 | **SIGNED, negative** |
| **`base6c vs baseline` (is the reference normal?)** | 6 | **−0.0829** | [−0.2100, −0.0002] | 2/4/0 | **SIGNED, negative** |
| `r5 vs baseline` | 6 | +0.0171 | [−0.0096, +0.0408] | 4/2/0 | within noise |
| `r6 vs baseline` | 6 | −0.0213 | [−0.0673, +0.0201] | 3/3/0 | within noise |

Two consequences.  (1) **A low-scoring matched reference manufactures a positive result**:
base6c sits 0.083 *below* baseline on these tasks, so every arm compared against it inherits
roughly +0.08.  Against baseline, *no* arm crosses the floor.  (2) The only clean
single-variable test we have — adding prose sentences to the worklist extractor — is
**negative**.  The extractor stays in the tree only because it is a mechanism we can name,
not because it paid.  Rule for the next experiment: **validate the matched reference arm
against the baseline before attributing any delta to the intervention.**

`_analysis/arm_transition.py` pairs two arms' per-criterion ledgers and, for every criterion
one arm earned and the other did not, reports **which cell the failing arm had the material
in**.  Compliance6 subset, `r6` (prose-aware assertion worklist) vs `base6c` (matched
reference run of the same prompts):

| transition | criteria | where the failing arm had the material |
|---|---|---|
| base6c 0 → r6 1 (gained) | **68** | **report 59 (86.8 %)**, notes_only 2 (2.9 %), nowhere 7 (10.3 %) |
| base6c 1 → r6 0 (lost) | 34 | report 27 (79.4 %), nowhere 7 (20.6 %) |
| 0 → 0 | 297 | — |
| net | **+34** | = +6.6 pp of the subset = paired macro **+0.0616** |

So 86.8 % of the win was **assertion, not acquisition**: the reference arm had already
retrieved, persisted and written the material; it simply never stated the required
proposition.  The 34 losses were 79.4 % report-cell too — this is a **re-ordering of which
propositions get stated**, not an information gain.

**By dimension.**  The win is not spread evenly — it is an `info_recall` effect:

| dim | n | gained | lost | net |
|---|---|---|---|---|
| info_recall | 331 | 48 | 23 | **+25** |
| analysis | 54 | 10 | 10 | **0** |
| presentation | 14 | 10 | 1 | **+9** |

`analysis` nets zero, and only 3 of the 68 gained criteria contain a digit: what the
prose-aware worklist buys is *propositions stated*, not numbers and not deeper analysis.

**Trap (cost us one reconciliation).**  The ledger's `sc` column is `{-1, 0}` for
non-earned rows: `-1` means the judge called it *wrong/misleading*
(`('47','presentation','全文语言流畅，逻辑清晰，没有使用含糊不清的表述。')` =
`('report', -1)`; the reference ledger stores **3** such rows and r6's stores 2, but only
this one lies inside the gained set).  Filtering with `sc == 0` gives 67 gained / 58 in-report instead of
**68 / 59**; use `sc != 1`, and say *not-earned* rather than *zero-scored*.

**Replication status.**  What the table above (gained 68 / lost 34) actually describes is
`r6 vs base6c` — the *whole package* against a reference that ran low.  Read it as *the
layer in which the difference shows up* (assertion, 86.8 % in-report), not as the
extractor's effect; the extractor's own effect is the −0.0383 row.  `r6a` — judged
2026-11-25 — was built from the **same tree as `r6`** (`_analysis/launch_round.sh:37` maps
`r6a` to `ms-agent-r6`), re-run on the disjoint `analysis6` subset against its own matched
reference `base6a` (whose level against baseline is a normal −0.0085, within noise).  It
reports `r6a vs base6a` **+0.0422** [+0.0095, +0.0772] (4/0/2) SIGNED and `r6a vs baseline`
**+0.0338** [+0.0115, +0.0603] (5/0/1) SIGNED.  Because the matched reference is clean, this
is *not* the §73 low-reference artifact — it is a **replicating lead, not proof**: at n=6 the
MDD is 0.04–0.11, the same tree is −0.0213 vs baseline on `comply6`, and the single-variable
extractor test stays `r6 vs r5` = −0.0383.  The tooling recommendation therefore stays
**sized**, not proven.  The full-set test has since run: `r7` — the same tree with its
prose-claim extractor off, all 132 tasks, judged at chunk 8 — reads `r7 vs baseline_cs8`
n=130 **+0.0023** [−0.0191, +0.0228] (66/55/9, within noise) and `r7 vs baseline` n=130
**−0.0099** [−0.0310, +0.0101], so the lead did **not** replicate at full n
(`RUNBOOK_rounds.md` §78).

**Prescription.**  If your zeros cluster in `report` (and they do, in this benchmark: 80 %),
more retrieval is the wrong purchase.  Make the assertion step explicit and enumerate the
required propositions **from the evidence you already hold**.

---

## 3. Ranked recommendations

Grade legend — **proven**: measured with a pre-registered instrument and either signed or
mechanism-isolated; **sized**: upper bound measured, effect not yet run; **null**: we ran it
and it did not move.

| # | Recommendation | Mechanism / headroom | What we measured | Grade |
|---|---|---|---|---|
| 1 | **Enumerate the required propositions and assert them verbatim**, from existing evidence | report cell = 80 % of zeros; `not_stated`+`has_related` = 63 % of that cell; subset net +34 criteria → paired macro **+0.0616** CI [+0.0068, +0.1502] | `r6 vs base6c`: SIGNED — **but the reference arm itself ran `−0.0829` below baseline** (§2 retraction), and against baseline `r6` is `−0.0213` (within noise) | **sized** (mechanism plausible; no arm clears the floor against baseline) |
| 2 | **If your evidence is prose, make the enumerator read prose** — fix the extractor before touching prompts | bullet-only extractor silently produced 0 useful claims: all six tasks hit `max_facts=120` on bullet lines while the required facts lived in sentences; worklist median grew **758 → 2,329 lines**; offline pre-flight target coverage 71.0 % → 81.1 % | `r6 vs r5` isolates exactly this change (one file: `tools/report_tool.py`): **−0.0383** [−0.0785, −0.0024] (2/4/0) — **we ran it and it cost** | **null / negative** |
| 3 | **Persist numeric/table evidence at the note-writing step** | notes keep provenance (39.3 % carry a DOI, 98.2 % a URL) but lose **shape**: 26.0 % of fetched bodies contain a table vs **1.9 %** of notes; 21.6 % of zero-criteria values (53.9 % strict) are in bodies but never in notes; **99 % of those never reach the report** | sized only: upper bound **+0.0608 / +0.065 / +0.1541** depending on match strictness; pooled acquisition-side cells = **+0.0662** | **sized** |
| 4 | **Buy retrieval per dimension, not per volume** | paired step note→report **+0.2160** [0.1709, 0.2641]; corpus→note **+0.0777** [0.0434, 0.1161]; retrieval step is dimension-specific: `info_recall` **+0.0884** [0.0455, 0.1368] excludes zero, `analysis` +0.0093 and `presentation` +0.0217 include it | fan-out, fact-coverage, report-length and notes-volume interventions all **null** | `info_recall`: **proven**; others **sized** |
| 5 | **Scope honesty rules by claim type; never let a required value become an abstention** | refusals/task 1.11 → 7.87 under a blanket honesty rule; `r(Δrefusals, lost criteria) = **+0.7508**`; the refusal counter cannot separate "required value abstained" (costs points) from "off-rubric bridge declined" (free) | fix attempt (`pf`, documented-public-value fallback) vs matched reference: **−0.0186** [−0.0717, +0.0213] — **null** | mechanism **proven**, fix **null** |
| 6 | **Treat measurement as part of the experiment** | ten distinct instances in this project, each of which would have produced a confident wrong conclusion (see §4) | — | **proven** |
| 7 | **Fix the power target before spending** | 1 criterion = +0.00026 pooled; MDD ≈ 0.04–0.11 (n=6), 0.06–0.08 (n=12), 0.090 (n=15), 0.0236 (n=132) — those use each pair's *observed* sd; the judge's own reproducibility sd is **0.0457** pooled (n=39, §86) and **0.0654** under the official per-task-macro estimator | name the estimator with the sd: at the pooled floor **30** tasks resolve 0.023 and 132 resolve 0.011; at the official-macro floor even 132 tasks resolve only **0.016** | **proven** |

Two further priced facts a reader should carry:

* **The bundle-truncation fix never showed a gain.**  It is present in *every* tree built
  after 2025-11-19 16:40 including the baseline tree, so every "arm X vs baseline" is
  *intervention + fix*.  Its own price, measured on a tree with baseline prompts:
  `base6c vs baseline` **−0.0829** [−0.2100, −0.0002]; `base6a vs baseline` **−0.0085**
  [−0.0405, +0.0239].  Mechanism real, score effect neutral-to-negative.
* **The judging protocol is part of the number — larger than every arm, but (§86) not separable from judge noise.**
  Re-judging the *same* 132 baseline reports at the arm protocol (`--chunk_size 8` instead of
  25) moves the score by **−0.0123** ([−0.0202, −0.0047], 43/64/25, p=0.0527): signed at the
  nominal level but below the 0.023 pre-registered floor, and **downgraded from SIGNED in §86** —
  the judge's own run-to-run sd is **0.0457** (n=39, 23.1 % exact agreement), essentially equal to
  this pair's 0.0464, so −0.0123 is not separable from judge noise; with the judge noise added in
  quadrature (the §86 pre-registered action — deliberately conservative, since this pair's own sd
  already contains judge noise) the interval widens to **[−0.0234, −0.0012]** and the
  protocol MDD80 rises **0.0113 → 0.0159**.  With that matched reference, the chunk-8 arm is a pure
  null: `p0_v2_20_cs8b vs baseline_cs8` n=132 **+0.0004** ([−0.0175, +0.0177], 61/63/8, within
  noise).  So the whole `p0_v2_20_cs8b vs baseline` figure of **−0.0119** (n=132, [−0.0295,
  +0.0045], 53/70/9, within noise) is the protocol, not the intervention, and the chunk-25
  figure is −0.0054.  At n=31 the same re-judge read −0.0351; that extra gap was small-n noise
  on top of the protocol.  Two shipped totals measured under different chunk sizes must not be
  subtracted without saying which protocol produced each (§77).
* **The evidence-list family is closed, offline and unspent.**  r8 (recover the numbers and tables already sitting in a note's `## Content` into its `## KEY FACTS`) was designed, implemented and then killed by a free measurement: the reporter's assertion rate was read as a flat **27.1%** of the numeric claims it is handed (Pearson vs list length **+0.105**) - a reading later shown to be an instrument artifact: with the note-file name removed from every claim line the true rate is **84.1%** (12,765 of 15,178) and it is not flat (Pearson **-0.176**), and the best recover-more variant buys **+1.6 points (~55 of 3,427 criteria)** - worth ~+0.001-0.005 against a 0.023 floor. No arm was run and the remaining 14,986 credits were not spent.

* **The assertion arm also nulls under the matched protocol.**  `r7` is `ms-agent-r6` with its
  prose-claim extractor turned off (`projects/deep_research/v2/tools/report_tool.py:338`
  `sentence_fallback: bool = False`), run over all 132 tasks and judged at chunk 8:
  `r7 vs baseline_cs8` n=130 **+0.0023** ([−0.0191, +0.0228], 66/55/9, within noise) and
  `r7 vs baseline` n=130 **−0.0099** ([−0.0310, +0.0101]).  The n=6 SIGNED leads above do not
  replicate at full n, and removing the extension that itself tested −0.0383 did not make the
  arm positive (`RUNBOOK_rounds.md` §78).

* **A six-task arm's absolute score is not comparable to the 132-task total.**  The cheap
  arms run fixed six-task subsets, and those subsets are *harder than the benchmark on
  average*: the anchor scores **0.4223** over all 132 tasks but only **0.3704** on
  `comply6 [2,22,43,47,68,78]` (−5.2 pp) and **0.2624** on `analysis6
  [1,2,34,42,94,116]` (−16.0 pp).  Quote arm-level results as *paired* deltas on the shared
  tasks and always print the reference arm's own level on the same subset
  (`_analysis/subset_levels.py`).
* **A checklist of the task's own terms is null by the same arithmetic.**  A payload built from the
  task text can only name what the task already named: span-in-task reach **0.0205** under the
  strict (larger) family normalisation, **0.0122** under the lenient one, against the **0.023**
  floor — so the 132-task arm that would have cost **18,744 credits** was never opened, even though
  0.0205 exceeds that arm's MDD80 of 0.0197.  Falsified for free before any spend
  (`RUNBOOK_rounds.md` §90, `_analysis/results/task_term_preflight.json`).
* **A structural difference can be real and still be too small to buy.**  Spans that are
  delivered but scored 0 sit in a container (bullet / table / heading-only) **11.73 pp** more
  often than control spans (28.7 % of 732 vs 17.0 % of 808) - a real separation
  (z = 3.4, p ~ 0.0007, `_analysis/mention_context.py`).  Priced with the project's own
  conversion rate (1 criterion = +0.00026), a *perfect* formatting rule is capped at
  **~ +0.0224 < the 0.023 floor**, and the `presentation` dimension **inverts** (headings carry
  46.1 % of control vs 22.9 % of gaps), so a generic "assert every table/heading entity in
  prose" rule would spend budget where headings are a good sign.  Grade: **null by arithmetic** -
  priced before it was run (`RUNBOOK_rounds.md` §75, `TRANSFERABLE_PLAYBOOK.md` §7ak,
  `TRANSFERABLE_OPTIMIZATIONS.md` §4q).

---

## 4. Measurement rules (each bought with a wrong answer)

1. Quote a coverage number only with its **instrument + corpus + strict/relaxed definition** —
   the same quantity read 27.4 % / 36.0 % / 71.0 % across three instruments here.
2. **Never measure tool payloads from the agent's own log** — log lines are echoed truncated
   to 120–160 chars; an entire workstream was opened on that artefact.
3. When re-running an instrument on a different arm, **assert the support files match the
   rows** (a compliance cell silently kept reporting the old arm: 346 vs 353).
4. **A zero from your own accessor is a bug report**, not a finding (≥5 instances: `grep -lic`,
   rubric key path, census variants, `pgrep` without `-f`, a failure-only dump read as "nothing
   moved").
5. **An error row is not a judgement**; a resume key that counts failures as done turns a
   transient error into a permanent one.  Skip on "ok rows ≥ expected"; leave failed units in
   the to-do set.
6. **A completion predicate satisfied by history** (`grep -q 'done$' log`) fires immediately
   and will happily print a verdict table.
7. **Directory names are not tree state** — verify by mtime + marker grep + `diff -rq` +
   `/proc/<pid>/cmdline`.
8. `pkill -f` / `pgrep -f` **match your own shell**; use bracket forms (`'base6[c]'`).
9. Attribute truncation at the **delegation boundary** before blaming the tool layer.
10. **Denominator first**: the layer instrument covered 3,880 of 9,407 criteria (41.2 %), which
    understated its own headroom — add no upper bounds across instruments until the
    denominator is reconciled.
11. **An ANY-token presence test is a lower bound by construction.**  The same "is the value in
    the report" quantity reads **0.0662** when *any* fragment of a criterion counts and **0.1111**
    when *every* numeric token must sit in one 200-character window (report share
    **46.68 % → 22.70 %**, "nowhere" **5.05 % → 24.54 %**; both arms' lenient column reproduces the
    frozen ledger at 9415/9415).  Quote a layer share as a bracket and say which end you used —
    every figure in this project was quoted at the generous end.
12. **Measure reach against what the writer already holds, not against what the grader rewards.**
    A payload built from the task text can only name what the task already named: span-in-task
    reach **0.0205** (strict normalisation) against the **0.023** floor, even though it sits *above*
    that arm's n = 132 MDD80 of 0.0197 — the binding constraint is the decision line, not power.
    The notes-derived half of the same lever already ships and measures null-to-negative (§5).

---

## 5. Honest ledger

* Arms run end-to-end: `r1`, `r1_full`, `r1b`, `r2b`, `r3`, `r5`, `r6`, `base6c`, `base6a`,
  `pf`, `p0_v2_20` (11 arms, plus the 132-task `baseline`).
* Nothing scored above the pre-registered 0.023 floor against `baseline`.  The one pair that
  cleared it (`r6 vs base6c`, +0.0616) is an artifact of a low reference arm — `base6c` itself
  ran `−0.0829` below baseline — and the clean single-variable test (`r6 vs r5`, extractor
  only) is **−0.0383**.  See the retraction in §2.
* The two shipped full-population totals (`baseline` **0.4223** at chunk 25, `p0_v2_20` **0.4170**
  at chunk 25) differ by −0.0054 with a p of 0.53 — i.e. **the prompt rewrite did not move the
  benchmark**.  Both are per-task macro averages over the same **9,409** scored criteria; the
  pooled over-criteria totals for the same two runs are **0.4166** and **0.4080**, i.e. the
  pooling rule is worth ~0.6–0.9 pp and must be stated whenever either number is quoted
  (`_analysis/four_point.py "baseline=…" "p0_v2_20=…" --first baseline`).
* What is worth keeping: the loss map (§1), the layer test (§2), recommendation 1 (**sized**),
  2 (**null/negative** — we ran it), 3–4 (sized), 5 (mechanism only), and the measurement
  rules (§4).  A fresh agent team can reproduce the loss map
  on its own runs in hours, at zero model cost, and will know which layer to buy before
  spending a single credit.

**The writer side, tested cheaply, is also closed.** Because the notes persist on disk and the reporter is a standalone sub-agent (`reporter_tool` → `reporter.yaml`), the report-writing stage can be replayed alone with zero search calls, which makes writer-side tests free. Two fixes were tried and both are null. (a) `build_assertion_worklist` (`report_tool.py:388`) truncates its self-declared "mandatory" checklist by sorted-filename order: on task13 it reached 13 of 58 notes and silently omitted 533 facts. A round-robin rewrite reaches **299/301** notes at a 1.6% lower fact count and is byte-identical when nothing truncates, but the paired judged effect at n=4 is **−0.5** (median 0) against a 1-point noise floor — keep it as a correctness fix, not a score lever. (b) A coverage gate plus reflection re-write raises the falsified `fact_coverage` (0.2410 → 0.2543) while dropping the validated quoted-span recall (0.2866 → 0.2483; the whole loss is task16+, where the revision deleted the report's numbers). Two rules follow: a stable cheap metric is not automatically the right target, and a defect must be classified against a paired reference before its fix is priced — paired against `baseline_cs8`, the `commit_chapter` defect class actually scored **+2.00** (t=1.58), so the raw 4–6 point gap was task difficulty, not damage. See `RUNBOOK_rounds.md` §80 and `_analysis/r9_reporter_replay.md`.

**The measurement itself is now explicit, and it was the only full-set effect that read SIGNED at the nominal level — but §86 (P3.1) downgrades that label.** Every full-set arm since r7 was graded at `--chunk_size 8`, so the reference an arm delta must be differenced against is `baseline_cs8` (the same 132 baseline reports re-judged at chunk 8), never the shipped 0.4223 (chunk 25). That protocol pair moves the macro score by **−0.0123** [−0.0202, −0.0047] (n=132) and read SIGNED at the nominal level; no arm is. **§86 measured the judge's own run-to-run sd at 0.0457 (n=39, 23.1 % exact agreement) — essentially equal to this pair's 0.0464 — so −0.0123 is of the same order as the instrument's jitter and is downgraded from SIGNED: adding the judge noise in quadrature widens the interval to [−0.0234, −0.0012] and raises the protocol MDD80 from 0.0113 to 0.0159.** Quoting each delta with its own minimum detectable difference at 80% power (**MDD80** = (z₀.₉₇₅+z₀.₈₀)·sd(delta)/√n) shows why: the protocol pair's sd is 0.0464 → MDD80 **0.0113**, while the arm pairs are 0.1000 / 0.1242 → MDD80 **0.0244** / **0.0305**, bracketing the pre-registered 0.0236, so the arms were only ever powered to see roughly the 0.023 floor and anything smaller was undetectable by construction. The two n=6 "SIGNED" leads are below their own MDD80 (**0.0535** for +0.0422, **0.0625** for −0.0383): signed by bootstrap CI, not resolvable at 80% power — r6a's full-set test (+0.0023 at n=130) is what settled it. The judge-strictness share that used to be disclosed here - **18.1% / 19.6% / 29.3%** (baseline / p0_v2_20 / r7) of zero-scored criteria allegedly having the value and the subject in one sentence - is **retracted in §85**: hand-reading 120 zeros found 0 of 30 such `co_located` cells to be co-located propositions (the matcher was consuming citation years and section numbers), and the honest strictness share is 5.8%. Only **3.9% / 3.6% / 3.8%** are packaging that a generation-side change could fix. See `RUNBOOK_rounds.md` §81–§82, `_analysis/results/r11_measurement.json` and `_analysis/results/r10_zero_anatomy.json`.

**F1, the last mechanism-matched lever, tested for free and falsified at its own target.** Handing the writer the assertion worklist in batches of six - the live constraint set per call, per the multiplicative-compliance literature - and demanding a written ledger line per item was fully adopted (worklist calls 9 -> 53 across six cells; a ledger in 6/6 cells) and still moved the offline assertion rate only from 25.6% to 26.4% (+0.8 pp pooled; per-task deltas -9.5 to +14.8 pp, no direction). Worse for the mechanism's own premise, the ledger is not a compliance record: the writer numbers its lines from 1, restarting inside each batch, and never with the worklist item ids, so its numbering cannot be matched to the list at all (of its 268 STATED lines only 70 appear in the report even as a 50-character prefix, 34 exactly). And with the assertion instrument corrected - the old test demanded that the note-file name's digits appear in the report - the batching was not neutral but harmful: control **84.9%** versus treatment **78.8%** on the same six cells. Self-reported compliance is therefore not evidence of compliance, and no paid arm followed it. Artifact: `_analysis/results/f1_replay.json` (`RUNBOOK_rounds.md` §83).

**P1 - the proposition-level gap taxonomy - finds no large fixable class, so P2 was not entered.** The rule was pre-registered on 2026-12-01, before any labelling: enter P2 only if >=40.0% of the zeros in one population share a single mechanically fixable pattern. Method: 40 zeros sampled per population (baseline 824 zeros, p0_v2_20 877, r7 5,404; seed 20261201, n=120), each case hand-read as (rubric, judge reason, the two closest report sentences) and assigned to one of six classes. Shares (value_absent / attribute_mismatch / enumeration_partial / judge_strict / unit_period_mismatch / subject_entity_mismatch, fixable total % in brackets): baseline **72.5 / 10.0 / 7.5 / 5.0 / 5.0 / 0.0** (22.5); p0_v2_20 **60.0 / 27.5 / 5.0 / 5.0 / 2.5 / 2.5** (35.0); r7 **80.0 / 7.5 / 7.5 / 5.0 / 0.0 / 0.0** (12.5); pooled **70.8 / 15.0 / 5.8 / 5.8 / 1.7 / 0.8** (23.3). The largest single fixable class is attribute_mismatch at 27.5% (p0_v2_20), under the 40.0% bar, so `any_population_triggers_p2` is false. Reading: about 71% of zeros discuss the entity and the topic but never state the graded fact, label or number - that is coverage, already tested by r8 and F1 - while attribute_mismatch (15.0%) is a different value stated (49 vs 50 m2, 59.6% vs 68.7%, 16.1% vs 20.2%), which needs an authoritative external value, i.e. a new paid retrieval arm; judge_strict (5.8%) is only curable by showing the writer the rubric, which the protocol forbids, so it does not count as fixable. Two instruments died here too: the regex labeller agrees with the hand labels only 20.0% (24/120), so it may never trigger a spend, and the `co_located`-as-strictness reading has survival 0.0% (0 of 30). Several r7 zeros come from the writer refusing to assert unverified values ("no verified values were available", empty cells, "未能计算") - recorded as mechanism, with no rate. See `RUNBOOK_rounds.md` §85 and `_analysis/results/r12_proposition_gap.json`.

**The delivery figure every earlier loss-map claim rested on was itself instrument-bound, and the truth is a bracket.** The layer ledger's presence test is `rubric_loss_ledger.py`'s `present()`, an ANY-token test: a criterion counts as delivered if *any* fragment of its span appears. Recomputing the same ledger with a strict paired-context rule (all numeric tokens inside one 200-character window, `_analysis/ledger_strict_probe.py`) gives, instead of one number: baseline held-but-undelivered **0.0662 .. 0.1111** and report share **0.4668 .. 0.2270**; p0_v2_20 **0.0719 .. 0.1208** and **0.4729 .. 0.2295**. Each arm's lenient column reproduces the frozen artifact exactly (scored 9415, `lenient_tally_matches` true), so the probe is self-verifying, and the paired strict delta is **+0.0086** (sd 0.0807, n=132, MDD80 0.0197) — a placebo, since both arms are the same writer. Two consequences a reader must carry: **A12's 0.0662 is a floor, not a ceiling**, and at the strict end only about **22.7 %** of graded criteria are actually delivered, with "nowhere" rising from **5.05 %** to **24.54 %**. Neither rule is truth — the lenient end counts a fragment as delivery (biased high), the strict end fails legitimately scattered numbers (biased low) — so quote the interval. `_analysis/reach.py` generalises the pre-flight: it rebuilds an arm's ledger, prints each bucket's share as the lever's reach against the 0.023 floor, and with `--base-runs/--base-result` prints the paired delivery delta, MDD80 and the powered n for a target effect. Artifacts: `_analysis/results/ledger_strict_probe.json`, `_analysis/reach_common.py` (`RUNBOOK_rounds.md` §90).

**The note-side lever was re-measured with a judge-free instrument and reads null-to-negative on both.** On F1's twelve replay cells (r10 control vs r11 batched ledger, sharing the same r7 workdirs so the paired delta isolates the writer protocol) the held-but-undelivered share is **2.88 % (8/278) vs 3.24 % (9/278)**, paired **+0.65 pp** (sd 3.76, n=6, MDD80 4.31 pp; one task worse, one better) under the lenient rule, and **19.81 % (21/106) vs 19.81 % (21/106)**, paired **+3.98 pp** (sd 14.19, MDD80 16.23 pp; two worse, two better) under the strict rule — both inside their own noise. Combined with §84's corrected lexical instrument on the same cells (**84.9 % → 78.8 %**, i.e. 6.1 pp *worse*), the batched note-side lever is null-to-negative on two independent instruments, so the paid 132-task replay of it was not opened. Artifact: `_analysis/results/note_delivery_recheck.json` (`RUNBOOK_rounds.md` §90).

**A checklist of the task's own terms — the remaining half of recommendation 1 — is falsified for free.** The writer already holds the task text, so a checklist derived from it can only name what the task named. Over the 724 measurable criteria of task 7 (strict layer instrument), only **123 (16.99 %)** have their full span in the task; a deliberately generous rule (any ≥2-character CJK run or ≥4-character Latin token) reaches **510 (70.44 %)** and its hits are the task restating itself (`存量模式`, `差别税率`). Weighted by the strict family share the reach is **0.0205** (lenient normalisation **0.0122**) against the **0.023** floor, so candidate 1 is falsified and its **18,744-credit**, 132-task arm was never opened. Note which constraint binds: 0.0205 is *above* the n = 132 MDD80 of 0.0197, so a full-strength checklist would have been **detectable** — the decision line, not power, is what fails. The mechanism agrees with P1 (70.8 % of zeros are `value_absent`) and with the notes-derived half of the same lever being already shipped and null. Artifacts: `_analysis/results/task_term_preflight.json`, `_analysis/task_term_preflight.py` (`RUNBOOK_rounds.md` §90).

_All numbers quoted in this document are re-derived from the artifacts by `_analysis/audit_summary_claims.py` (it prints `N/N claims reproduce` and exits 1 on any mismatch, including deletion of the §2 retraction text). Run it before quoting or reusing anything here._
