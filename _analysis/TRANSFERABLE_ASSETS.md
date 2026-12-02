# Transferable assets — skills, tools, structures

**What this file is.** The installable layer of this project. Everything here is stated
*independently of DeepResearch Bench II*: a technique, a check, a data shape, or a runner for the engine's rubric sets.
DRB-II appears only as the *evidence* that the asset was exercised and survived.

**What this file is not.** It is not a findings list (that is `TRANSFERABLE_OPTIMIZATIONS.md`),
not a procedure manual (that is `TRANSFERABLE_PLAYBOOK.md`), and not a log
(that is `RUNBOOK_rounds.md`). The lab's own agent is **not in this workspace**, so *how* to
install these is deliberately out of scope — this document stops at "here is the asset, here is
what it costs, here is the evidence, here is how to check it".

**Every number in this file is reproducible** from `_analysis/results/*.json` by
`_analysis/audit_summary_claims.py` (§22 pins this document's quoted figures; §23 pins
the A11 flip-screen figures).

## How to read an entry

| field | meaning |
|---|---|
| **asset** | the thing to install |
| **mechanism** | why it works — the causal path, not the correlation |
| **grade** | `proven` / `sized` / `mechanism` / `retracted` |
| **precondition** | what must be true before it is valid here |
| **verify** | the artifact + audit check that would catch a wrong implementation |
| **form** | `skill` (a repeatable human procedure), `tool` (code), `structure` (a pipeline/data shape) |

**Grades.** `proven` = reproduced from an artifact *and* survived a deliberate
falsification attempt (a counter-measurement, or an audit check that fails on the wrong number).
`sized` = measured with a known magnitude but not shown to transfer. `mechanism` = the causal
path is established, the effect size is not. `retracted` = tried and disproved — kept so it is
not re-tried.

---

## §A. Measurement assets (the strongest family — this is what the project actually bought)

### A1. Price the noise before you open an arm — with the estimator named

- **asset.** A gate in front of every paid experiment: compute the minimum detectable
  difference at 80% power, `MDD80 = 2.8016 · sd / √n`, *before* spending. Never start an arm
  whose target effect is below its own MDD80.
- **mechanism.** An arm's delta is an instrument reading. Without the instrument's noise, a
  signed delta is indistinguishable from drift; the gate converts "we think it helped" into a
  falsifiable statement *and* tells you the cheapest n that could show it.
- **grade.** `proven`. It is the one rule that repeatedly *voided* results here (see A4, C1).
- **precondition.** `sd` must come from a **paired** re-measurement under the identical
  protocol, and the estimator must be recorded (A3). Using an unpaired sd overstates power.
- **verify.** `_analysis/audit_summary_claims.py` §17 recomputes every published MDD80 from
  `arm_verdicts.json`; §21b recomputes the noise ladder from `r13_noise_estimators.json`.
  A wrong ladder fails the build.
- **form.** `tool` (calculator) + `structure` (a gate the run must pass).

### A2. Self-agreement harness: re-measure the instrument on yourself

- **asset.** Periodically re-run the *whole scoring instrument* on a frozen, pre-registered
  random sample of already-scored items, with the protocol held byte-identical, and publish
  three numbers: sd of the paired delta, exact-agreement rate, and the estimator used.
- **mechanism.** Every downstream conclusion is a difference between two instrument readings.
  If the instrument is not deterministic (here: the judge payload carried no temperature or
  seed), the run-to-run sd sets a floor under every claim. Measuring it converts "we assume the
  judge is stable" into a number that can downgrade earlier conclusions.
- **grade.** `proven` as an instrument. (Its project-specific output was unflattering: sd
  **0.0457** over 39 paired tasks, exact agreement only **9/39 = 23.1%** — and that sd is
  essentially equal to the 0.0464 protocol-pair sd it was meant to underwrite, which is exactly
  why the earlier "SIGNED" claim had to be downgraded.)
- **precondition.** The sampler must be seeded and frozen before the re-run; the re-run must be
  resumable and idempotent (A12); protocol parameters (chunk size, workers, model) pinned in a
  design file (§86 / `r13_design.json`).
- **verify.** `_analysis/r13_judge_stability.py` reproduces the design's sample from seed
  20261202 and rebuilds the statistic; `audit_summary_claims.py` §21 pins all ten published
  fields.
- **form.** `tool` + `skill` (how to pre-register a measurement study).

### A3. Label every sd with its estimator — they are not interchangeable

- **asset.** A one-line convention: no sd is quoted without naming the estimator it belongs to.
- **mechanism.** Two natural estimators of "the score" differ by ~43% in noise:
  pooled-over-criteria **0.0457** vs official per-task macro **0.0654** (n=39). They also
  differ in bias: on *identical* reports the official macro drifts **−0.0104** — about one
  whole protocol effect. A reader who assumes the quieter number is "the" noise will size arms
  too small and will read drift as signal.
- **grade.** `proven` (both figures reproduced from `r13_noise_estimators.json`; the
  mislabelling existed in four documents and was corrected).
- **precondition.** You must know which estimator your pipeline actually returns. Here the
  helper was *misnamed*: `arm_verdicts.macro_for()` returns a pooled rate, not a macro.
- **verify.** §21b pins both sds, both MDD ladders, and asserts that no document still presents
  the superseded figure as current.
- **form.** `structure` (a naming/quoting convention).

### A4. Check the reference arm's own level before believing any delta

- **asset.** Whenever a delta is signed, first compare the *reference* arm against the
  population it was drawn from.
- **mechanism.** A "win" is a difference, so a broken reference manufactures wins. Here
  `r6 vs base6c` = **+0.0616 SIGNED** — but `base6c` itself sat **−0.0829** below the 132-task
  baseline (SIGNED negative). Re-referencing the same runs against baseline gives **−0.0213**
  (within noise), and the one arm the win had been attributed to (`r6 vs r5`, extractor alone)
  is **−0.0383 SIGNED negative**. The headline was entirely a low reference arm.
- **grade.** `proven` (a retraction was issued and propagated to four documents).
- **precondition.** The reference must be a same-protocol, same-population arm — not a subset.
- **verify.** §3 pins all seven six-task ledger pairs and §3c asserts the retraction text is
  still present in every outward document.
- **form.** `skill` (a two-question pre-flight) + `structure` (a mandatory row in the results
  table).

### A5. A k-task arm's absolute score is not comparable to an N-task total

- **asset.** Never compare a subset arm's absolute level to the full-set total; compare deltas
  computed inside the matched subset.
- **mechanism.** Subsets are not random draws. The `comply6` subset sits at **0.3704** versus
  the 132-task **0.4223** (gap **−5.2 pp**) and the `analysis6` subset at **0.2624**
  (**−16.0 pp**). Any absolute comparison silently measures which tasks were picked.
- **grade.** `proven`.
- **precondition.** Subset selection must be recorded (which idx, and why).
- **verify.** §3d recomputes all three levels and their gaps from the ledger.
- **form.** `structure` (a rule about which quantities are comparable).

### A6. State the pooling rule — it is worth real points

- **asset.** Publish, next to every total, whether it is pooled over criteria or averaged over
  tasks.
- **mechanism.** The same reports score **0.4166 / 0.4080** pooled vs **0.4223 / 0.4170**
  averaged — a **0.6–0.9 pp** swing from the arithmetic convention alone, larger than most
  effects this project was chasing.
- **grade.** `proven`.
- **verify.** §17 and §21b both pin the estimator definitions and their ladders.
- **form.** `structure` (a reporting convention).

### A7. When a cheap offline metric disagrees with the judge, suspect the metric

- **asset.** Before concluding "the writer got worse", verify the offline instrument that says
  so — in particular, check whether it is counting *metadata* as *content*.
- **mechanism.** Here the "assertion rate" counted a sentence as a numeric claim if the **note
  filename** contained a number. Stripping the prefix moved the rate **27.1% → 84.1%**, removed
  a spurious flatness across quintiles, and **reversed a published conclusion**: the adopted
  treatment was **78.8%** against a control **84.9%** on the same six cells — harmful, not
  neutral.
- **grade.** `proven` (the instrument correction is itself pinned by §19).
- **precondition.** Any automated metric needs a small hand-checked sample with a reported
  agreement rate (see A9).
- **verify.** §19 pins raw vs stripped rates, claim counts, Pearson, and quintiles.
- **form.** `skill` (an instrument audit) + `structure` (a stage between "offline replay" and
  "believe the result").

### A8. Hand-label a seeded sample of failures into a declared taxonomy, then test the bar

- **asset.** Sample the failure cells (seeded, documented), hand-label them into a fixed
  taxonomy, and publish the largest *fixable* class against a pre-registered intervention
  threshold.
- **mechanism.** It converts "the score is low" into "the score is low *for these reasons, in
  these proportions*", and it can kill a whole planned phase cheaply. Here 120 labelled zeros
  gave the largest fixable class at **27.5%** against a **40.0%** bar, so the next phase was
  correctly not entered (pooled: value_absent 70.8%, attribute_mismatch 15.0%,
  judge_strict 5.8%, all fixable classes 23.3%).
- **grade.** `proven` as a method (the project's outcome was a *negative* — which is the point).
- **precondition.** Seeded sampling; a frozen taxonomy; the bar fixed *before* labelling;
  an agreement check if labelling is automated.
- **verify.** §20 pins all 40 fields, including `no population triggers P2 = False`.
- **form.** `tool` (sampler + labeler) + `skill` (labelling with a frozen codebook).

### A9. Measure the labeller against the hand labels before trusting it

- **asset.** Always report exact agreement between the automatic labeller and the hand labels,
  and treat low agreement as a fact about the labeller, not about the labels.
- **mechanism.** A regex labeller agreed with the hand labels on only **20.0%** (24/120) of
  cells. Publishing the agreement number is what prevented a 20%-accurate instrument from
  being used to "extend" the hand labels — and the same discipline killed a second reading
  (`co_located`-as-judge-strictness survived **0 of 30** checks).
- **grade.** `proven`.
- **verify.** §20 pins `regex labeler agreement percent = 20.0` and
  `co_located survival percent = 0.0`, and asserts the retraction is still marked in the log.
- **form.** `structure` (a mandatory reporting row).

### A10. Re-judging k times buys at most ~24% — do not reach for it first

- **asset.** Before paying for repeated scoring to shrink noise, compute the ceiling:
  `md_k = √(real² + noise²/k)`. Past k≈9 the curve is flat.
- **mechanism.** If measurement noise is σ_n and the true spread between arms is σ_r, repeats
  hit a floor at σ_r. Here noise was **42%** of a matched arm-pair's variance
  (√2·0.0457 = 0.0646 against real 0.0763), so MDD80 fell 0.0244 → 0.0202 (k=4) → **0.0193**
  (k=9) → 0.0186 (k=∞): **k=9 already captures 21 of the 24 available points**.
- **grade.** `sized` (a post-hoc model on n=39, marked `post_hoc` in the artifact).
- **verify.** §21b pins the pooled and official sds the ceiling is derived from.
- **form.** `tool` (a 5-line calculation) + `skill` (reach for the ceiling before the budget).

### A11. Judge flips are only partly explained by criterion phrasing — do not rewrite the rubric for stability

- **asset.** Before rewriting rubric criteria to buy judge stability, screen them by phrasing
  class. Criteria whose verdict is a *counting or naming* judgement flip about twice as often
  as the corpus; criteria anchored on a *number or date* flip about half as often — but phrasing
  explains only **~20%** of the flips, so a rewrite is not a lever.
- **mechanism.** The screen splits the 184 criterion-level flips (paired n=39, 2741 criteria)
  into regex phrasing classes. Structural criteria (必须/恰好/至少/列/行/表格/exactly) flip at
  **0.1165** vs **0.0569** outside (ratio 2.05, z=4.71); entity-name criteria at **0.2174** vs
  **0.0659** (ratio 3.30, z=2.89, but n=23 only); enumerations at 0.0987 vs 0.0632 (z=2.33).
  In the other direction numeric criteria flip at **0.0465** vs **0.0769** (ratio 0.60, z=−2.96)
  and temporal at **0.0268** vs **0.0714** (ratio 0.38, z=−2.74). The three unstable classes hold
  **36.36 excess flips = 0.1976** of the 184, so **~80% of the flips are task-idiosyncratic** —
  and the structural signal lives almost entirely inside the `info_recall` list (0.1254 vs
  0.0476) and vanishes in `presentation` (0.0656 vs 0.0663).
- **grade.** `mechanism`.
- **precondition.** POST-HOC and **hypothesis-generating only**. The classes are regex flags, and
  in P1/§85 the same style of regex labeller agreed with hand labels on only **20.0%** (24/120) of
  cells. Treat the split as a screening device, not a measurement: do not quote a class rate as a
  stable property of the rubric without a hand-labelled confirmation study. Also always name which
  flip definition is meant — the judge emits three verdicts (1 earned, 0 not earned, −1 the item is
  mentioned but its supporting sentence cites a BLOCKED reference), so any-verdict-change
  **184/2741 = 0.0671**, score-moving **168/2741 = 0.0613** and earned-only 0↔1
  **163/2741 = 0.0595** are not interchangeable.
- **verify.** `results/r13_flip_classes.json`; §21b pins the criterion-flip rate and §23
  (`audit_flip_classes`) pins the three flip definitions, the class rates/z, the within-dimension
  structural split and the ~20% explained share, and fails if this entry drops the 20.0% caveat.
- **form.** `skill` (screen before rewriting) + `structure` (a post-hoc artifact).

### A12. Measure a mechanism's reach before you price its arm — the delivery lever reaches at most a fifth of its own target

- **asset.** Before opening an arm for a "the agent holds the value but does not write it" fix,
  compute how much of that loss the proposed payload can even *mention*. For a writer-only
  evidence-delivery guarantee built from the fetched bodies' numeric markdown-table rows, the reach
  is **0.0017** of scored criteria at the shipped cap of 36 rows/task and **0.0198** with an
  unbounded appendix (237,285 rows) — both below the **0.023** floor that sizes a 132-task
  comparison, so no run was opened (0 Tavily credits spent). The discipline generalises and is now a
  tool: `_analysis/reach.py --runs <arm workdir root> --result <arm jsonl>` rebuilds any arm's
  delivery ledger, prints each bucket's share as the lever's reach against the 0.023 floor (with
  `--ceiling` for a measured carrier ceiling), and with `--base-runs/--base-result` prints the paired
  delivery delta, its MDD80 and the powered n for a target effect.
- **mechanism.** D1 ("evidence-delivery guarantee") is the two evidence families the agent holds
  but never delivers: `notes_only` 341 + `bodies_only` 282 = **623 of 9,415 scored criteria =
  0.06616** (`TRANSFERABLE_OPTIMIZATIONS.md` §9 item 2). The treatment differs from its control
  replay only by an appendix of numeric table rows carrying their source URL, so only the
  `bodies_only` family is incremental. Measured per cap, the appendix's rows mention
  **4**/**16**/**24**/**37** of the 337 `bodies_only` losses at caps 12/36/60/96 and **186/337
  (55.2%)** unbounded, giving incremental ceilings of 0.0004 / 0.0017 / 0.0025 / 0.0039 and
  **0.0198**. Only ~55% of the body-side loss is table-shaped at all, even though 25.6% of fetched
  bodies carry a markdown table vs 2.4% of notes — so the limit is the mechanism, not the cap. The
  arm's own MDD80 at n=132 is 0.0197 (paired ledger sd 0.0808): the best conceivable effect is the
  size of the noise.
- **grade.** `mechanism`.
- **precondition.** Measure the *incremental* content only: both arms already run the same
  notes-derived assertion worklist, so the `notes_only` column (79.1% mentionable) is not part of
  the treatment. The presence test is `rubric_loss_ledger.py`'s `present()`, an ANY-token test —
  the number is generous, not conservative: recomputing the same family with a strict paired-context
  rule (all numeric tokens in one 200-character window) puts baseline at **0.1111**, so **0.0662 is a
  floor, not a ceiling** (`_analysis/ledger_strict_probe.py`, `results/ledger_strict_probe.json`).
  A different payload (body prose rather than table rows)
  needs its own pre-flight. F1's note-side protocol was null on the offline assertion instrument,
  which §84 then showed was itself wrong; it has since been re-measured judge-free on the same twelve
  replay cells and reads null-to-negative on both rules — lenient 2.88% (8/278) vs 3.24% (9/278),
  paired +0.65 pp (sd 3.76, n=6, MDD80 4.31 pp), strict 19.81% (21/106) vs 19.81% (21/106), paired
  +3.98 pp (sd 14.19, MDD80 16.23 pp), next to §84's corrected instrument at 84.9% → 78.8%
  (`_analysis/note_delivery_recheck.py`). A checklist derived from the *task* text is the other half
  of the same lever and is also falsified: span-in-task reach **0.0205** against the 0.023 floor
  (`_analysis/results/task_term_preflight.json`) — so neither half was bought.
- **verify.** `results/s3_preflight.json` + `results/s3_design_v2.json`; §24 (`audit_s3_preflight`)
  pins the cap table, both ceilings and the `underpowered_by_construction` verdict, and fails if
  this entry drops the 0.0198 ceiling or the ANY-token caveat. §25 (`audit_reach_preflight`) pins the
  strict bracket (`results/ledger_strict_probe.json`), the judge-free note-side recheck and the
  task-term pre-flight, and fails if this entry drops the 0.0662-is-a-floor caveat.
- **form.** `tool` (`_analysis/s3_appendix_preflight.py`, offline, 0 spend) + `skill` (reach before
  spend).

---

## §B. Architecture and structure assets

### B1. Track *where* an earned criterion is lost, not just whether it was lost

- **asset.** A per-criterion ledger with a provenance axis: `report` / `notes_only` /
  `bodies_only` / `nowhere`.
- **mechanism.** The axis *chooses the intervention layer*. Here **80.0%** of zeros are report
  cells, 6.2% notes_only, 5.1% bodies_only, 8.6% nowhere — so the report (not retrieval, not
  the notes pipeline) is where the score is, and effort spent optimising retrieval is
  misdirected. Without the axis, all five thousand zeros look alike.
- **grade.** `proven`.
- **verify.** §1 pins every cell of the ledger for both populations.
- **form.** `structure` (the data shape) + `tool` (the ledger builder).

### B2. Close a hypothesis offline before validating it with the expensive judge

- **asset.** Order the pipeline `offline replay → instrument audit → paid validation`, and do
  not open a paid arm until the offline stage has been replayed.
- **mechanism.** The judge is the scarcest and noisiest instrument; two published conclusions
  here were killed by a free replay before any further spend (the r8 evidence-list recovery was
  a *regression*: 72.3% recovered vs 73.0% original, with **22.1%** of claims displaced and
  **0** non-verbatim lines; and the r9 writer gate traded validated span recall
  0.2866 → 0.2483 for a falsified-coverage gain 0.2410 → 0.2543).
- **grade.** `proven`.
- **precondition.** The offline metric must itself be audited (A7/A9) — the r8/r9 closures all
  rested on an instrument that was later found contaminated, which is *why* the ordering
  matters rather than being a formality.
- **verify.** §14 and §15 recompute both replays from their artifacts.
- **form.** `structure` (stage ordering) + `skill`.

### B3. Idempotent, sliced, resumable runner for expensive jobs

- **asset.** A runner that (a) computes the not-yet-done set from the output file, (b) treats
  *error* rows as not-done, (c) processes slices sequentially with an atomic append per slice,
  (d) logs the count appended, and (e) is safe to re-invoke verbatim after a crash.
- **mechanism.** Paid runs die. If "done" is computed correctly, the identical command resumes
  for free; if error rows are counted as done, a transient failure becomes permanent data loss.
- **grade.** `proven` in use (a 40-task re-judgement survived interruption and was re-run
  idempotently; a persistent per-batch validation failure stayed visible as an error row rather
  than silently scoring 0).
- **precondition.** Protocol constants pinned in the runner, not in the shell history.
- **verify.** A second invocation must print the same resume set; an error must appear as an
  explicit error row.
- **form.** `tool`.

### B4. Pre-register the design; keep the log append-only; make a machine re-derive every claim

- **asset.** Three linked structures: (1) a JSON design file frozen before the run; (2) an
  append-only runbook where superseded text is *marked*, never rewritten; (3) an audit script
  that re-computes every published number from artifacts and **fails the build** on a mismatch.
- **mechanism.** Pre-registration stops the analysis from being chosen after seeing the data;
  append-only keeps the history that a later correction needs; the audit makes prose and
  artifacts impossible to drift apart. In practice the gate is what caught the mislabelled
  estimator and the stale sd, and it is why this document can claim reproducibility at all.
- **grade.** `proven` (549/549 claims reproduced at the time of writing).
- **precondition.** The audit must *re-derive*, not string-match, wherever a value can be
  recomputed; substring checks are for prose, values are for artifacts.
- **verify.** `cd _analysis && ../ms-agent/venv/bin/python audit_summary_claims.py` → exit 0.
- **form.** `structure` (three files) + `tool` (the gate).

### B5. A post-hoc question gets a new artifact, never a mutation of the pre-registered one

- **asset.** When a follow-up analysis is not part of the frozen design, put it in a *new*
  script and a *new* JSON marked `post_hoc`, and have the gate assert both that marking and the
  untouched pre-registered instrument.
- **mechanism.** Otherwise the discipline of B4 is defeated from the inside: numbers get
  quietly re-derived with a better estimator and the pre-registered result becomes
  unfalsifiable. Here the estimator decomposition lives in `r13_noise_estimators.py` with
  `post_hoc: true`, while the pre-registered `r13_judge_stability.py` is byte-unchanged.
- **grade.** `proven` (the gate pins `pre_registered_instrument` and `post_hoc`).
- **verify.** §21b, `p3e: pre-registered instrument left untouched`.
- **form.** `structure` (a naming/layout convention).

### B6. Truncation by sorted filename is a silent data-loss bug class

- **asset.** When a builder must cap a list, iterate **round-robin across sources**, and assert
  that every source was reached.
- **mechanism.** Ordering a budget by filename means some sources are *never* reached, with no
  error. One task's writer received **13 of 58** notes and silently lost **533** facts; the
  round-robin reached **299 of 301** probed notes and is byte-identical when nothing truncates.
- **grade.** `sized` — a correctness fix, not a score lever (paired judged effect **−0.5**,
  median 0, at n=4 against a 1-point floor).
- **precondition.** Only worth a paid measurement if the budget actually binds; measure the
  reach counts first.
- **verify.** §15 pins the before/after reach counts and the paired mean.
- **form.** `skill` (a code-review question: *which* items does this cap drop?) + `tool`
  (round-robin builder).

---

## §C. Anti-patterns — measured, disproved, do not re-install

### C1. Do not read a subset arm's SIGNED delta as a full-set effect

Two six-task leads looked SIGNED (`+0.0422`, `−0.0383`) and both sit **below their own MDD80**
(0.0535, 0.0625) — they are not resolvable at 80% power. See A4/A5.
**retracted.**

### C2. Do not expect a prompt rewrite to move a rubric-scored benchmark

A full-set prompt rewrite produced **−0.0054** (p=0.53, n=132, CI [−0.0217, 0.0113]) — inside
noise, and inside the pre-registered floor. Prompt-level edits on this engine are not a lever
that the instrument can see.
**null.**

### C3. Do not install a "traceability ledger" without verifying it is read back

Asking the writer to emit a ledger line per batch did not create traceability: of **268** STATED
lines only **70** appear in the report as an exact-or-50-char prefix (**34** exactly), because
the writer renumbers its lines from 1 per batch and never uses the worklist's ids. With the
corrected instrument the treatment scored **78.8%** against a control **84.9%** on the same
cells — worse.
**retracted** (as a score lever; the mechanism was exercised, so this is a finding about the
metric, not about non-compliance).

### C4. Do not spend on more arms until the noise floor is below the effect

The judge's own run-to-run sd (**0.0457** pooled, **0.0654** official) is the same size as the
protocol effect that was being called SIGNED (**−0.0123**, with its own sd 0.0464). No arm-sized
effect on this engine is resolvable above that floor at n≈132. Shrink the instrument first
(A2/A3/A10).

---

## §D. Assets *not* claimed here

- The **loss map numbers** (80.0% report cells, fixable classes 23.3%, external gap 4.69%)
  are findings about *this* engine and *this* rubric set. The *method* is A8/B1; the numbers are
  not transferable and stay in `TRANSFERABLE_OPTIMIZATIONS.md`.
- The **per-arm verdicts** (`r7`, `p0_v2_20`, `r6a`, …) are project history, not assets.
- **`_analysis/external_gap.py`** is a tool, but its 7-system comparison is dataset-specific;
  the reusable part is "compare against third-party systems at criterion level", not the table.

## Verification

```bash
cd "$B/_analysis" && "$B/ms-agent/venv/bin/python" audit_summary_claims.py
# expect: "all quoted numbers reproduce exactly" and EXIT=0
```

Artifacts behind the numbers used above: `results/r13_noise_estimators.json` (§A1–A3, A10),
`results/r13_flip_classes.json` (§A11),
`results/r13_judge_stability.json` and `results/r13_design.json` (§A2),
`arm_verdicts.json` / `arm_verdicts_protocol.json` (§A1, A4, A5, A6, C1, C2),
`results/r8_offline_validation.json` (§B2), `results/r9_reporter_replay.json` (§B6, C3),
`results/f1_replay.json` and `results/assertion_rate_stripped.json` (§A7, C3),
`results/r10_zero_anatomy.json` + `results/r12_proposition_gap.json` (§A8, A9),
`rubric_loss_ledger_*.json` (§B1), `results/r11_measurement.json` (§C4),
`results/s3_preflight.json` + `results/s3_design_v2.json` (§A12, §24).
