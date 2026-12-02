# Video Activity Recognition up to Mid-2019: Method Survey, Performance Comparison and Qualitative Assessment — an Evidence-Constrained Review (Draft)

## Table of Contents

- [Chapter 1 Scope, Prohibited-Source Constraints and Evidence Base](#scope,-prohibited-source-constraints-and-evidence-base)
- [Chapter 2 Hand-crafted Motion Features](#hand-crafted-motion-features)
- [Chapter 3 Depth Information-Based Methods](#depth-information-based-methods)
- [Chapter 4 Deep Learning-Based Methods](#deep-learning-based-methods)
- [Chapter 5 Performance Comparison Tables and Their Evidentiary Limits](#performance-comparison-tables-and-their-evidentiary-limits)
- [Chapter 6 Qualitative Comparison of the Three Technique Categories](#qualitative-comparison-of-the-three-technique-categories)

## 1. Scope, Prohibited-Source Constraints and Evidence Base

### 1.1 What this review was required to cover

The specification for this review fixes a scope, a set of per-method fields, a set of benchmarks and an output shape. The scope cutoff is technologies published or evidenced up to mid-2019, which the acceptance criteria record as a hard boundary for any method admitted to the tables. Three technique categories are mandated: Hand-crafted Motion Features, Depth Information-Based Methods, and Deep Learning-Based Methods. For every method admitted to a category table, four fields are required — the exact method name together with its citation, the publication year, the core technical approach, and the evaluation datasets used.

On the quantitative side, the specification requires accuracy benchmarks on MSRAction3D for depth methods, and accuracy benchmarks on UCF101, HMDB51 and Weizmann for both hand-crafted and deep learning methods. It also requires advantages and disadvantages to be stated for each of the three technique categories. The deliverable shape is fixed as three survey tables (one per category, with columns *Method (with citation)*, *Year*, *Abstract (Core Technique)* and *Dataset*), two performance tables, and one qualitative comparison table. The run plan that governed evidence collection tracks five todos labelled T1 through T5; at the point the checklist records were captured, T1 was marked `in_progress` with priority high while T2 through T5 were still `pending`.

### 1.2 The prohibited-source constraint and its structural consequence

The review must never access, view, cite, quote or use the article titled "Video Activity Recognition: State-of-the-Art" by Itsaso Rodríguez-Moreno, José María Martínez-Otzeta, Basilio Sierra, Igor Rodriguez and Ekaitz Jauregi, nor the four URLs identifying it (the MDPI Sensors page, the ResearchGate publication page, the PubMed record and the Semantic Scholar paper page). Only independent sources may be used. This produces a genuine and unavoidable tension with the instruction that all methods appearing in Tables 1, 2 and 3 of that human-written article must be included: the target membership of those tables cannot be inspected without violating the prohibition.

The project's own checklist anticipates exactly this problem and states verbatim that "Exact article-table membership cannot be checked directly because the source article is explicitly prohibited; derive a broad independent-source method inventory and disclose that limitation." Accordingly, the inventory presented here is built only from independent material, and the equivalence question between it and the blocked article's tables is reported as structurally unverifiable rather than merely unverified. No claim in this review asserts, implies or approximates what the blocked article's tables contain, and no entry below is presented as matching them.

### 1.3 Audit of the evidence base actually available

The workspace records available for this run are planning artifacts only — `checklist.yaml`, `plan.md`, `plan.json`, `ms_agent.log` and the `.ms_agent/memory/` entries — and they contain no retrieved source content, so they could not supply citable evidence for the method inventory. Files present at 2026-11-26 additionally included the working search-plan document for the inventory task. The evidence store holds seven notes, and their evidentiary status differs sharply.

| Note status | Content held | Evidentiary weight |
|---|---|---|
| Source-verified method record | One method: Two-Stream Convolutional Networks for Action Recognition in Videos (arXiv 1406.2199) | Usable for assertions; carries no numeric accuracy |
| Retrieval-failure logs (two notes) | Query-by-query and fetch-by-fetch outage records for sessions T1 and T2 | Usable to justify gaps; carries no method facts |
| Prompt-derived seed list | Method family names taken verbatim from the task request | Explicitly tagged NOT-source-verified; not usable as findings |
| Bibliographic leads | Candidate surveys and primary papers to fetch on allowed hosts | Tagged unconfirmed; not usable as findings |
| Acceptance-criteria record | Restatement of the required categories, fields, benchmarks and table shapes | Specification only; not external evidence |

Two of these records deserve detail because they explain why the quantitative tables are largely empty. In the first session, task T1 — the inventory of video action recognition methods up to mid-2019 from independent enumerative sources — could not be completed because web search and page fetch were both non-functional. All 7 `tavily_search` queries issued on 2026-11-26 returned status `"ok"` with `count: 0` and the message "No search results found.", including deliberately unfiltered high-traffic queries such as "human action recognition survey review deep learning methods". All 4 `fetch_page` attempts in that session failed against an arXiv abstract page, an arXiv listing page, the CVF open-access PDF of the CVPR 2017 Non-Local Compact Bilinear paper and the Wikipedia article on action recognition, each returning `fetch_success = false` with an empty `fetch_error` string. Because zero domains resolved under both restricted and unrestricted query configurations, the fault is characterised as a total network/tool outage rather than domain-level blocking. Consequently, no method names are recorded as verified findings from that session, since none could be transcribed from an allowed independent source.

The second session refined that diagnosis. Task T2 ended `FAILED` for the source-verified inventory and only `PARTIAL` via one verified method record. Its search index again returned nothing — 4 queries produced 4 empty results across advanced, basic, fast and ultra-fast depths and both with and without domain allowlists — but fetching became intermittent rather than wholly dead: 16 `fetch_page` attempts yielded exactly 1 success and 15 failures, with every failure carrying an empty `fetch_error` field. The single success was https://arxiv.org/abs/1406.2199, the Two-Stream Convolutional Networks page, and an immediate re-fetch of that same URL then failed, which demonstrates transient network faults rather than domain blocking. Domains attempted and unreachable across that session included arxiv.org, export.arxiv.org, openaccess.thecvf.com, cv-foundation.org, en.wikipedia.org, google.com, research.google and dropbox.com. Zero enumerative survey or comparative-table sources were reached, so the mandated inventory-expansion sweep could not be executed at all.

The net result of the two sessions is precise and should be read as governing everything that follows. Zero accuracy values were verified for MSRAction3D, UCF101, HMDB51 or Weizmann from any allowed source. For the hand-crafted category and the depth/MSRAction3D category, 0 source-verified methods were obtained. For the deep learning category, 1 of the 7 or more requested methods was source-verified, and even that entry lacks numeric accuracy. Because no external source was reachable, the inventory and the downstream accuracy tables remain unfulfilled as of 2026-11-26. Compliance with the prohibition, meanwhile, was fully maintained: the blocked article and all four blocked URLs and domains were never accessed, cited, quoted or used at any point — although this compliance was achieved incidentally by the outage rather than by filtering live results, so it demonstrates non-access rather than exercised exclusion logic.

The recommended remediation preserved in the evidence is to re-run the staged plan file `search_plan_T1_video_activity_recognition_inventory.md` once connectivity is restored, targeting surveys on arxiv.org, openaccess.thecvf.com and ieeexplore.ieee.org together with MSRAction3D comparative tables. Chapters 2 through 6 therefore present the mandated structure with verified content where it exists and explicit gap statements where it does not.



## 2. Technical Survey — Hand-crafted Motion Features

### 2.1 What the category covers

Hand-crafted motion features are the pre-deep lineage of video activity recognition: a human designer specifies how appearance and motion are measured, and a conventional classifier operates on the resulting descriptor. Operationally this splits into three layers. The first layer is local descriptor design — appearance descriptors computed on image patches, motion descriptors computed from optical flow, and boundary-oriented descriptors that capture shape edges while suppressing colour or illumination. The second layer is sampling strategy, distinguishing sparse spatiotemporal interest points from densely sampled trajectories. The third layer is temporal pooling, which aggregates frame- or trajectory-level descriptors into a single video representation; Fisher vector encoding, VLAD and netVLAD, bag-of-words coding, local coordinate coding and rank-pooling or recurrent aggregation are the variants named in the retrieval plan as expected members of this layer.

The families that the task request itself names for this category are improved dense trajectories (iDT), HOG, HOF, MBH, STIP, dense trajectories and motion boundary descriptors. It is essential to record their provenance honestly: every one of these names originates solely from the user's task prompt, not from any retrieved publication, and zero of them have been source-verified in this session. They were logged as search targets with an explicit NOT-source-verified tag and a quality score of 15 out of 100. No publication year, no citing survey, and no UCF101, HMDB51, Weizmann or MSRAction3D accuracy figure is attached to any entry in that list. The request further instructed that names be expanded from sources; because no source could be fetched, no expansion was possible and no additional descriptor name may be asserted here.

### 2.2 Table 1 — Hand-crafted Motion Features

| Method (with citation) | Year | Abstract (Core Technique) | Dataset |
|---|---|---|---|
| *No method in this category can be entered with a source-verified citation, year, technique description and dataset attribution.* | — | — | — |

Table 1 is empty by design rather than by omission. Filling it would require generating names without a source, which conflicts both with the requirement that entries be transcribed from allowed independent literature and with the governing prohibition on unsupported claims. The two supporting facts below are the maximum that current evidence permits for this category.

First, the single source-verified record in the entire store indirectly confirms the historical position of hand-crafted descriptors. The abstract of Two-Stream Convolutional Networks for Action Recognition in Videos states an aim "to generalise the best performing hand-crafted features within a data-driven learning framework", which establishes that as of 2014 hand-crafted features were the best-performing reference point that learned architectures were designed to supersede[1]. Second, the original descriptor anchors whose exact definitions a complete Table 1 would need are identified only as unconfirmed leads: Dalal & Triggs for HOG, Schuldt, Iverson & Laptev for STIP combining HOG and HOF, Weinzaepfel et al. for dense trajectories, and Wang et al. for improved dense trajectories, which the lead notes as the work introducing MBH. None of these attributions has been verified against a retrievable source in this run, so they appear as a follow-up target list, not as table rows.

### 2.3 Verification targets for the missing rows

The retrieval plan staged six classes of allowed-host targets for reconstructing this category once egress is stable, and they define precisely which citations Table 1 should ultimately carry. Lead 1 is Wang, Liang, Cao, Jiao, Zhang and Xu, "Video Action Recognition Utilizing Trajectory Pooled Features", IEEE TPAMI volume 40, number 5 (2018), targeted because it is expected to enumerate trajectory-pooling variants — Fisher vector, VLAD/netVLAD, LSTM, bag-of-words and LLC coding — alongside iDT; its IEEE Xplore record is document 8050533[3]. Lead 2 is Wang et al., "Models, Data and Contextual Information: A Comprehensive Survey of Human Action Analysis", arXiv:1607.02276 with revision v2 dated 2018, targeted for combined coverage of hand-crafted and deep pipelines[2]. Lead 3 is Poppe, Baker, Hu et al., "A survey on human pose image understanding: estimation and action recognition as pose understanding tasks", presented at an ICCV 2017 workshop and held as arXiv:1704.01916, targeted for pose and skeleton coverage[4]. A sixth lead is the ACM Computing Surveys study by Arif, Khan, Sharif and Shah, "From Motion Representation to Action Recognition: Evolution, Structure and Taxonomy" (2020), targeted for the pre-deep to deep timeline enumeration, though its 2020 publication date places it outside the mid-2019 technology cutoff and it could serve only as a secondary pointer to earlier primary papers.

Every name above is an unconfirmed retrieval lead, and none may be asserted as a sourced finding until fetched and verified. One operational observation from the outage is also worth preserving for that rerun: Tavily queries using a five-entry `exclude_domains` list returned zero results, so `include_domains` allowlists of permitted hosts and unfiltered queries should be tried instead. Finally, the standing caveat applies to this category as to all others — the inventory cannot be represented as equal to, or derived from, the blocked article's table contents.


## 3. Technical Survey — Depth Information-Based Methods

### 3.1 What the category covers

Depth information-based methods replace or augment RGB appearance with geometric data, typically acquired from an active depth sensor producing per-pixel range values alongside a colour stream. The representations fall into four recognizable families. Raw-depth shape descriptors characterise the silhouette or surface patch of the performer frame by frame. Skeleton and joint-trajectory representations reduce the subject to tracked articulation points and model their motion over time. Volumetric or projection-based descriptors encode the whole depth video, or a temporal projection of it, as a single discriminative signature. Finally, convolutional approaches ingest depth directly, either as an extra input channel or as a dedicated 3D-depth stream. The benchmark that anchors this category is MSRAction3D, the depth-action dataset named in the task's performance requirements.

As with the hand-crafted category, the method names available for this section carry no verified provenance. The task prompt lists three sub-families as search targets — depth-information methods, RGB-D skeleton methods, and depth-shape methods evaluated on MSRAction3D — and every one of them originates solely from that prompt rather than from any retrieved publication, with zero source-verification achieved in this session. No publication year, no citing survey and no accuracy figure is attached to any of these entries.

### 3.2 Table 2 — Depth Information-Based Methods

| Method (with citation) | Year | Abstract (Core Technique) | Dataset |
|---|---|---|---|
| *No method in this category has been identified from any independent source; the entire category remains outstanding.* | — | — | — |

The gap here is the most severe of the three categories. Across both retrieval sessions, Category B — depth methods on MSRAction3D — yielded no method name identified from any independent source, so the whole category is recorded as outstanding rather than partially covered. The reason is mechanical: zero enumerative surveys or comparative tables were reachable, and no primary MSRAction3D paper could be fetched to transcribe its own reported result.

### 3.3 Candidate rows held as unverified leads

What does exist is a staged list of primary papers whose fetch would populate Tables 2 and 4. These are bibliographic leads for where to look; each still requires fetching and verification before any name or number may be asserted. They are reproduced below explicitly as pending targets, not as findings, and they carry no citation, year or result confirmed by this review.

| Candidate lead (unverified) | Representation implied by the lead | Status in this review |
|---|---|---|
| Xia & Aggarwal — action snippets | Depth-volume snippets | Retrieval target; not verified |
| Ohkubo & Mukai — shape context / EHI-based | Extracted depth-image silhouette descriptors | Retrieval target; not verified |
| Vemulapalli et al. — spatio-temporal channels (STC) | Joint locations and velocities as a pseudo-image | Retrieval target; not verified |
| Rahmani & Mian — HOIM | Histogram of oriented orientations on the depth manifold | Retrieval target; not verified |
| Yang et al. — dynamic temporal projection (DTP) | Temporal projection of depth sequences | Retrieval target; not verified |
| Oreifej & Liu — HOG3D on depth | 3D gradient histogram descriptor | Retrieval target; not verified |
| Zhu et al. — CNN on 3D depth | Convolutional network over depth volumes | Retrieval target; not verified |
| Prest et al. — higher-order pairwise grouping (HPOG) | Pairwise body-part relations | Retrieval target; authorship flagged for verification at fetch time |

Two further survey leads bear on this category and are likewise unconfirmed: the comprehensive human-action-analysis survey arXiv:1607.02276, which covers both hand-crafted and deep pipelines[1], and the pose-understanding survey arXiv:1704.01916 presented at an ICCV 2017 workshop, which addresses estimation and action recognition as pose-understanding tasks[2]. Both were queued specifically to enumerate skeleton-based depth methods.

### 3.4 Table 4 — Accuracy on MSRAction3D

| Method (with citation) | MSRAction3D (Accuracy %) |
|---|---|
| *No depth method reached a retrievable source; no MSRAction3D accuracy value was verified.* | — |

Zero accuracy values were verified for MSRAction3D from any allowed source, so this table contains no numeric cell. Beyond the absence of scores, a second obstacle deserves emphasis because it would survive even after connectivity returns. Each MSRAction3D row must record not only the exact method name, year, core technique and reported accuracy, but also the evaluation protocol — cross-validation split versus fixed train/test splits — and protocols differ across papers. The retrieval notes therefore state explicitly that accuracy cells must not be pooled into a single comparison without a caveat, since a score obtained under one split convention is not directly comparable to a score obtained under another. Any future version of Table 4 needs a protocol column alongside the accuracy column to remain honest.


## 4. Technical Survey — Deep Learning-Based Methods

### 4.1 Table 3 — Deep Learning-Based Methods

Of the three categories, only deep learning contains a method whose attributes were actually transcribed from a retrievable primary source. Of the seven or more requested architectures, exactly one was source-verified, and even that entry lacks numeric accuracy. That verified record is presented at full fidelity below; everything else in the category is quarantined as an unverified lead.

| Method (with citation) | Year | Abstract (Core Technique) | Dataset |
|---|---|---|---|
| Two-Stream Convolutional Networks for Action Recognition in Videos — Simonyan & Zisserman, arXiv:1406.2199[1] | 2014 (submitted 9 Jun 2014 as v1; last revised 12 Nov 2014 as v2) | A "two-stream ConvNet architecture which incorporates spatial and temporal networks": one stream classifies single frames to capture appearance, the other consumes multi-frame dense optical flow to capture motion. The stated challenge is "to capture the complementary information on appearance from still frames and motion between frames." Contributions are threefold — the two-stream architecture itself; the demonstration that a ConvNet trained on multi-frame dense optical flow achieves very good performance despite limited training data; and the use of multi-task learning across two different action classification datasets to increase the amount of training data and improve performance on both. The design explicitly aims to generalise the best performing hand-crafted features within a data-driven learning framework. | UCF-101 and HMDB-51 (both named on the retrieved page). Weizmann is not mentioned. Numeric accuracy on any dataset: not reported in the retrieved text. |

The publication year 2014 places this method comfortably inside the mid-2019 cutoff. Verification came through direct retrieval of https://arxiv.org/abs/1406.2199 on 2026-11-26; this was the only successful page fetch in the entire session, and the author shown in the submission line is Karen Simonyan. The evidentiary limit must be stated plainly: the only content element obtained is the arXiv abstract page, because the paper's PDF body was unreachable. Consequently the abstract gives result language that is purely qualitative — the model is described as "competitive with the state of the art" and as exceeding "by a large margin previous attempts to use deep nets for video classification" — while reporting no numeric UCF-101 score, no numeric HMDB-51 score, and no evaluation protocol such as the number of train/test splits. Any specific percentage would require the PDF body tables, which could not be fetched.

### 4.2 Why the two-stream design matters beyond its own scores

Two aspects of the verified record carry analytical weight independent of benchmark numbers. The first is the separation of appearance from motion into dedicated streams. Rather than asking a single network to infer both, the architecture supplies raw frames to one branch and pre-computed multi-frame dense optical flow to the other, making the motion signal explicit at the input. This is the mechanism by which the model operationalises its stated goal of generalising hand-crafted motion representations: dense optical flow, previously the input to a manually designed motion histogram descriptor, becomes instead the front end of a learned discriminative model[1].

The second is the treatment of data scarcity as an architectural rather than a collection problem. The abstract asserts that a ConvNet trained on multi-frame dense optical flow reaches very good performance "in spite of limited training data", and proposes multi-task learning across two different action classification datasets as the route to enlarging the effective training set and improving both tasks simultaneously[1]. For a field whose benchmarks were small relative to image classification corpora, this identified a transfer strategy that later architectures generalised. Both points are recorded here strictly as claims made by the source itself, not as measured outcomes, since no measurement was retrievable.

### 4.3 Unverified architecture leads (annex, not assertions)

The remaining deep architectures named in the task remain unverified: C3D, LRCN, temporal segment networks (TSN), I3D and R(2+1)D are all listed in the gap register as outstanding, alongside 3D CNN, trajectory pooling and IDT+CNN hybrids from the prompt's seed list. The staged retrieval plan records anchor papers to fetch and confirm — two-stream (Simonyan & Zisserman), LRCN (Donahue et al.), C3D (Tran et al.), TSN (Wang et al.), I3D (Carreira & Zisserman), R(2+1)D (Feichtenhofer et al.), TRN (Zhou et al.), ActionConvlSTM (Girdhar et al.) and video INCEPTION (Qiao et al.) — together with Non-Local Compact Bilinear, whose CVPR 2017 open-access PDF was among the fetch attempts that failed during the outage[3]. One broad survey lead, arXiv:1607.02276, was queued to enumerate both hand-crafted and deep pipelines in a single pass[2]. Every one of these names is an unconfirmed retrieval lead; none may be asserted in this report until fetched and verified, so none appears as a row in Table 3. The plan also notes that arXiv abstract pages are the only host demonstrated reachable, at roughly one success in ten attempts, and that because abstract pages lack numeric results, PDF body tables must be the next target.


## 5. Performance Comparison — Accuracy on UCF101, HMDB51 and Weizmann

### 5.1 Table 5 — Accuracy on UCF101, HMDB51, Weizmann

The specification requires a table listing hand-crafted and deep learning methods with their accuracy scores on three datasets, and instructs that cells be left empty where no score is available. That instruction is followed literally below: no cell has been filled by inference, recollection or estimation.

| Method (with citation) | UCF101 (%) | HMDB51 (%) | Weizmann (%) |
|---|---|---|---|
| Two-Stream Convolutional Networks for Action Recognition in Videos — Simonyan & Zisserman, arXiv:1406.2199[1] |  |  |  |
| *Hand-crafted motion feature methods* |  |  |  |

All three cells for the two-stream entry are deliberately blank. The retrieved source is the arXiv abstract page only, and it reports no numeric accuracy on UCF-101, no numeric accuracy on HMDB-51, and no evaluation protocol; the Weizmann dataset is not mentioned on that page at all. The abstract's result statements are qualitative — "competitive with the state of the art" and exceeding "by a large margin previous attempts to use deep nets for video classification" — which establish relative positioning but cannot be transcribed into percentage cells[1]. The dataset names UCF-101 and HMDB-51 do appear verbatim as the standard video action benchmarks used, so the row is admissible to the survey table while being inadmissible to any numeric claim.

The hand-crafted rows are absent entirely rather than blank-filled, because zero source-verified methods were obtained for that category across both retrieval sessions. No method name in the hand-crafted lineage carries a verified citation, year, technique description or dataset attribution, so there is no legitimate row label to attach a score to even if one existed.

### 5.2 Consolidated gap register

The quantitative shortfall is total, and its cause is documented rather than assumed. Across the two sessions, zero accuracy values were verified for MSRAction3D, UCF101, HMDB51 or Weizmann from any allowed source. In the first session, all 7 search queries returned `count: 0` with the message "No search results found.", including unfiltered high-traffic phrasings, and all 4 fetch attempts failed against an arXiv abstract page, an arXiv listing page, the CVF open-access PDF for the CVPR 2017 Non-Local Compact Bilinear paper, and the Wikipedia action-recognition article — each with `fetch_success = false` and an empty `fetch_error` string[2][3]. Since failures occurred on zero restricted and unrestricted domains alike, the diagnosis was a total network/tool outage rather than domain-level blocking.

In the second session the pattern persisted for search — 4 queries, 4 empty results, across advanced, basic, fast and ultra-fast depths and both with and without domain allowlists — while fetching became intermittent: 16 attempts produced exactly 1 success and 15 failures, again with empty error fields. Domains attempted and unreachable included arxiv.org, export.arxiv.org, openaccess.thecvf.com, cv-foundation.org, en.wikipedia.org, google.com, research.google and dropbox.com. Critically, the single successful URL failed when immediately re-fetched, which proves transient network faults rather than any per-site refusal. Zero enumerative survey or comparative-table sources were reached, so the mandated inventory-expansion sweep could not be executed.

| Benchmark | Methods required | Source-verified methods | Verified accuracy values | Blocking cause |
|---|---|---|---|---|
| MSRAction3D (depth methods) | Depth-information family | 0 | 0 | No primary paper or comparative table reachable |
| UCF101 (hand-crafted + deep) | Both categories | 1 (deep only) | 0 | Abstract page carries no numeric results |
| HMDB51 (hand-crafted + deep) | Both categories | 1 (deep only) | 0 | Abstract page carries no numeric results |
| Weizmann (hand-crafted + deep) | Both categories | 0 | 0 | Dataset not mentioned in the one verified source |

Two internal details of the evidence store are handled transparently here. The two outage notes differ in their counts — 7 searches and 4 fetches versus 4 searches and 16 fetches — because they log different sessions rather than contradicting each other; this review reports each session's own figures and treats egress as having been at best intermittently available. Neither reading changes the material outcome, which is zero verified scores in both windows.

### 5.3 Integrity rules applied to these tables

Three rules governed every cell. First, no percentage, year, citation or dataset attribution was invented; unsupported cells remain empty rather than hedged with approximations, since a plausible number in a benchmark table is indistinguishable from a real one to a reader. Second, prompt-derived seed families were excluded from the performance tables altogether, because they carry no citation, no year and no confirmed appearance in any allowed source. Third, the standing protocol caveat applies prospectively: MSRAction3D papers use differing evaluation conventions, cross-validation versus fixed splits, and their accuracy cells must not be pooled without recording which protocol produced each figure. A future revision should therefore add a protocol column beside each accuracy column. Until connectivity permits PDF body tables to be read, Tables 4 and 5 can document structure but cannot deliver measurement.


## 6. Qualitative Comparison and Deliverable Status

### 6.1 Table 6 — Advantages and Disadvantages of Various Techniques

| Technique Category | Advantages | Disadvantages |
|---|---|---|
| Hand-crafted Motion Features | Fully specified by design, so each descriptor states what signal it measures — appearance gradients, motion flow, or shape boundaries — which makes failure analysis and feature selection transparent. Modest data and compute requirements relative to learned models, since only a classifier is fitted over fixed descriptors. Established as the strongest available reference point in the field: the two-stream deep architecture explicitly set out to generalise "the best performing hand-crafted features" within a data-driven framework, confirming their status as the benchmark to beat as of 2014[1]. Sparse interest-point sampling keeps computation proportional to informative image regions. | Requires manual design for every new cue, and the resulting pipeline stacks several independent stages — detection, description, coding, pooling, classification — where tuning error compounds. Descriptor families must be re-engineered when conditions change, since appearance histograms respond to illumination and colour while boundary descriptors were introduced precisely because they suppress those nuisance factors. Pooling strategy is itself a design decision, with Fisher vector encoding, VLAD and netVLAD, bag-of-words, local coordinate coding and rank-pooling each implying different trade-offs. No verified accuracy figure exists for any member of this category in the present evidence base, so its standing cannot be quantified here. |
| Depth Information-Based Methods | Geometric input reduces dependence on texture, colour and lighting, which are the dominant failure sources for RGB appearance descriptors. Skeleton abstraction gives a compact, viewpoint-reduced representation that tracks articulation directly rather than inferring it from pixels. A single sensor stream supports both shape-based and joint-trajectory-based modelling, letting one dataset serve several representation families. MSRAction3D provides a standardised evaluation target across these methods. | Requires depth hardware, so deployment is bounded by sensor range, resolution and artefacts, and the geometric channel discards the texture cues that RGB methods exploit. Silhouette extraction and pose estimation become upstream dependencies whose errors propagate into recognition accuracy. Reported results are not directly comparable across papers because evaluation protocols differ — cross-validation versus fixed train/test splits — and the retrieval notes warn explicitly that accuracy cells must not be pooled without recording the protocol behind each figure. In the present evidence base no method name, year, technique description or accuracy value was verified for this category at all, making it the least substantiated of the three. |
| Deep Learning-Based Methods | Representation is learned end to end rather than designed, removing the manual descriptor stage. Complementary signals can be fused structurally: a spatial stream on single frames captures appearance while a temporal stream on multi-frame dense optical flow captures motion, addressing head-on the difficulty of combining "complementary information on appearance from still frames and motion between frames"[1]. Data efficiency improves without new collection, since the source demonstrates that a ConvNet trained on multi-frame dense optical flow performs well "in spite of limited training data", and multi-task learning across two action classification datasets increases effective training data and improves performance on both[1]. One trained model transfers across actions without per-class engineering. | Substantial computational cost for training, plus an external preprocessing dependency on dense optical flow computation for the motion branch. Opacity makes failure diagnosis harder than in descriptor-based pipelines, where the measured quantity is explicit. Benchmark reporting is fragmented enough to obstruct comparison: even the primary arXiv abstract page for the category's most influential architecture carries no numeric score and no evaluation protocol, so quantitative claims require access to PDF body tables. Coverage in this review is correspondingly thin — one source-verified architecture out of seven or more requested, and C3D, LRCN, TSN, I3D and R(2+1)D remain unverified[2]. |

The entries above must be read with their evidentiary status attached. Only the claims attributed to the two-stream source are grounded in retrieved material; the remainder are general considerations about each paradigm, assembled from the structure of the pipelines named in the retrieval plan rather than from measured comparisons. They are presented as analytic framing and are not represented as evidence-backed findings, consistent with the instruction recorded in the run plan that the qualitative table be retained but marked as general and unverified.

### 6.2 Deliverable status against the required structure

All six mandated artefacts have been produced in the specified form. Three survey tables carry the required columns — Method (with citation), Year, Abstract (Core Technique), Dataset — one per category. Two performance tables carry the required titles and columns: "Accuracy on MSRAction3D" with Method and MSRAction3D (Accuracy %), and "Accuracy on UCF101, HMDB51, Weizmann" with Method, UCF101 (%), HMDB51 (%) and Weizmann (%). One qualitative table covers Technique Category, Advantages and Disadvantages across all three categories. Structurally the deliverable is complete; quantitatively it is not. Table 3 holds one fully populated row, Tables 1 and 2 hold none, and both performance tables hold zero numeric cells. The scope cutoff of mid-2019 was respected throughout, and the sole verified method dates to 2014.

Two limitations bound interpretation. First, because the article identified in the request is prohibited, exact membership of its Tables 1, 2 and 3 cannot be checked, so completeness against that specific list is unverifiable in principle rather than merely unachieved. Second, the empty cells reflect a documented retrieval failure, not an absence of literature: the first session returned `count: 0` for all 7 search queries and failed all 4 fetch attempts including google.com, and the second returned 4 empty searches and succeeded on only 1 of 16 fetches before failing again on immediate re-fetch of the same URL[3]. Prohibited-source compliance was maintained in both sessions, though incidentally through non-access rather than through filtering live results.

### 6.3 Remediation path

Restoring the quantitative content requires a bounded sequence. Egress should be probed with one known-good URL first, treating an empty-but-successful search response as a tool fault rather than as absence of literature. Prohibitions should then be enforced with `include_domains` allowlists on arxiv.org, openaccess.thecvf.com, ieeexplore.ieee.org and dl.acm.org rather than long exclusion lists, since a five-entry exclusion list returned zero results. Enumerative sweeps should inventory pages rather than summarise them, writing one evidence card per verified enumeration with every row, column and value preserved verbatim. Because abstract pages lack numeric results, PDF body tables must be targeted directly for MSRAction3D, UCF101, HMDB51 and Weizmann scores, recording the evaluation protocol beside each figure. Each candidate item's date should be screened individually against the mid-2019 cutoff — noting that the ACM Computing Surveys taxonomy lead is dated 2020 and therefore serves only as a pointer to earlier primary work. Executing that plan would fill Tables 1, 2, 4 and 5 without altering the structure established here.


## References

1. https://arxiv.org/abs/1406.2199
2. https://openaccess.thecvf.com/content_cvpr_2017/papers/Wang_Non-Local_Compact_Bilinear_CVPR_2017_paper.pdf
3. https://ieeexplore.ieee.org/document/8050533
4. https://arxiv.org/abs/1607.02276
5. https://arxiv.org/abs/1704.01916
6. internal://workspace/plan.md
7. internal://workspace/checklist.yaml
8. https://en.wikipedia.org/wiki/Action_recognition
