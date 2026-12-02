# Video Activity Recognition up to Mid-2019: Hand-crafted Motion Features, Depth Information, and Deep Learning — Structured Survey with Performance and Qualitative Comparison Tables

## Chapter 1: Scope, Method of the Review, and Evidence Base ✅

**Goals:**
- State the review scope (three technique categories, mid-2019 cutoff) and the required deliverable structure
- Declare the prohibited-source constraint and how compliance was maintained
- Characterise the evidence base honestly: one source-verified method card, unverified prompt-derived seed families, and a documented retrieval outage

**Chapter structure:**
### 1. Scope and Deliverables
- 1.1 Review scope and taxonomy: three categories (Hand-crafted Motion Features, Depth Information-Based Methods, Deep Learning-Based Methods); per-method fields (method + citation, year, core technique, datasets); two performance tables; one qualitative table.
- 1.2 Independent-sourcing constraint: the named article and its four URLs were never accessed, so table membership cannot be checked against it; disclosure required.
- 1.3 Evidence base and its limits: only Two-Stream Convolutional Networks is source-verified; all other names are leads or prompt hints; no accuracy figure was retrievable.
Expected output form: narrative framing plus a short table mapping each required deliverable to its evidence status.

**Related evidence:** a75c6f, 8fabc6, 747cd0, d7c690, 8956b5, 4dd213, 0996a6

## Chapter 2: Hand-crafted Motion Features ✅

**Goals:**
- Present the hand-crafted motion-feature family as an explicitly unverified candidate inventory with the four required fields left unfilled where evidence is absent
- Explain what verification would require

**Chapter structure:**
### 1. Family of techniques named in the task input
- 1.1 Spatio-temporal interest points (STIP), gradient/orientation descriptors (HOG, HOF), motion boundary descriptors (MBH), dense trajectories and improved dense trajectories (iDT).
- 1.2 Trajectory pooling / encoding stage variants listed as leads (Fisher vector, VLAD/netVLAD, bag-of-words, LLC coding, LSTM).
### 2. Table 1 - Hand-crafted methods survey table
- Columns Method (with citation), Year, Abstract (Core Technique), Dataset; every cell marked 'not verified' because no independent source could be read.
### 3. Verification targets
- Lead anchors: Dalal & Triggs (HOG), Schuldt/Iverson/Laptev (STIP), Weinzaepfel et al. (DenseTraj), Wang et al. iDT and trajectory-pooled features (IEEE TPAMI vol. 40 no. 5, 2018), survey arXiv:1607.02276.
Expected output form: narrative synthesis plus Table 1 with explicit not-verified cells.

**Related evidence:** 8fabc6, 747cd0, a75c6f, 0996a6

## Chapter 3: Depth Information-Based Methods on MSRAction3D ✅

**Goals:**
- Present the depth/RGB-D method families and the specific MSRAction3D primary-paper leads as unverified candidates
- Record why the MSRAction3D accuracy column cannot be populated, including protocol heterogeneity

**Chapter structure:**
### 1. Approach families named in the task input
- 1.1 Depth-shape descriptors and silhouette/EHI-based representations; RGB-D skeleton representations; 3D depth descriptor and CNN-on-depth approaches.
### 2. Table 2 - Depth methods survey table
- Columns Method (with citation), Year, Abstract (Core Technique), Dataset; cells marked 'not verified'.
### 3. Candidate MSRAction3D rows retained as leads
- Xia & Aggarwal (action snippets); Ohkubo & Mukai (shape context / EHI); Vemulapalli et al. (spatio-temporal channels, STC); Rahmani & Mian (HOIM); Yang et al. (dynamic temporal projection, DTP); Prest & Deloncle (HPOG); Oreifej & Liu (HOG3D on depth); Zhu et al. (CNN on 3D depth).
- 3.1 Protocol caveat: cross-validation versus fixed splits differ across papers, so accuracy cells must not be pooled without a caveat.
Expected output form: narrative synthesis plus Table 2 and a lead-only row list with a protocol caveat.

**Related evidence:** 747cd0, 8fabc6, a75c6f, 0996a6, d7c690

## Chapter 4: Deep Learning-Based Methods ✅

**Goals:**
- Report the single source-verified deep method (Two-Stream Convolutional Networks) with full verified detail
- List remaining deep architectures strictly as unverified leads inside Table 3

**Chapter structure:**
### 1. Source-verified entry: Two-Stream Convolutional Networks for Action Recognition in Videos
- 1.1 Identification: Simonyan & Zisserman, arXiv:1406.2199, submitted 9 Jun 2014, last revised 12 Nov 2014 (v2); year 2014, inside the mid-2019 cutoff.
- 1.2 Core technique verbatim: spatial stream on single frames, temporal stream on multi-frame dense optical flow, multi-task learning across two action classification datasets, aim to generalise best-performing hand-crafted features in a data-driven framework.
- 1.3 Datasets: UCF-101 and HMDB-51; result stated only qualitatively ('competitive with the state of the art', 'exceeds by a large margin previous attempts to use deep nets for video classification').
- 1.4 Explicit gaps: no numeric UCF-101/HMDB-51 accuracy, no evaluation protocol, Weizmann not mentioned; PDF body unreachable.
### 2. Table 3 - Deep learning methods survey table
- Verified row for two-stream; further rows (C3D, LRCN, TSN, I3D, R(2+1)D, 3D CNN residual, TRN, ActionConvlSTM, video INCEPTION, non-local/bilinear, stream fusion, IDT+CNN) marked 'not verified / lead only'.
### 3. Continuity between hand-crafted and deep pipelines
- Dense optical flow as input to the temporal stream shows deep models built on hand-crafted motion representation.
Expected output form: detailed verified subsection plus Table 3 with mixed verification status.

**Related evidence:** 8956b5, 747cd0, 8fabc6, 4dd213, a75c6f

## Chapter 5: Performance Comparison Tables ✅

**Goals:**
- Produce the two required accuracy tables in exact requested format while leaving unsupported cells empty rather than invented
- Document the evidence gap that prevents population

**Chapter structure:**
### 1. Table 4 - Accuracy on MSRAction3D
- Columns Method (with citation), MSRAction3D (Accuracy %); no depth method has a source-verified score, therefore no row can be asserted.
### 2. Table 5 - Accuracy on UCF101, HMDB51, Weizmann
- Columns Method (with citation), UCF101 (%), HMDB51 (%), Weizmann (%); two-stream row present with all three score cells empty; hand-crafted rows cannot be asserted.
### 3. Why the cells are empty
- Search index returned zero results for all queries; fetch_page succeeded once out of sixteen attempts; the only successful fetch was an abstract page containing no numbers.
Expected output form: both tables rendered exactly as specified with empty cells, plus explanatory narrative.

**Related evidence:** 8956b5, 4dd213, a75c6f, 0996a6, d7c690

## Chapter 6: Advantages and Disadvantages of the Three Categories ✅

**Goals:**
- Deliver the required qualitative comparison table, clearly labelled as general considerations rather than evidence-backed findings

**Chapter structure:**
### 1. Table 6 - Advantages and Disadvantages of Various Techniques
- Rows: Hand-crafted Motion Features; Depth Information; Deep Learning; columns Advantages and Disadvantages.
- 1.1 Grounding available from evidence: two-stream abstract states limited training data and the goal of generalising best-performing hand-crafted features; local records confirm the requirement for per-category advantages and disadvantages.
- 1.2 Status label: considerations are generic and not attributed to any retrieved comparative study.
### 2. Consequences for interpretation
- No quantitative basis exists for ranking the categories against one another.
Expected output form: qualitative table with an explicit status qualification plus supporting narrative.

**Related evidence:** 8956b5, d7c690, 8fabc6, 0996a6

## Chapter 7: Evidence Gaps and Remediation Plan ✅

**Goals:**
- Consolidate the outstanding gaps and the executable retrieval plan so the survey can be completed once sources are reachable
- Close with the overall status of the review

**Chapter structure:**
### 1. Gap register
- 1.1 Missing per-method year/citation/technique/dataset attributions for hand-crafted and depth categories; missing all benchmark scores; unverifiable equivalence to the blocked article's tables.
### 2. Remediation procedure
- 2.1 Probe egress first; enforce prohibitions with include_domains allowlists (arxiv.org, openaccess.thecvf.com, ieeexplore.ieee.org, dl.acm.org) rather than exclude_domains lists, which returned zero results.
- 2.2 Per-category enumerative sweeps; record year, technique, accuracy and split protocol per row; screen each item individually against the mid-2019 cutoff.
### 3. Overall assessment
- The report satisfies the requested structure but remains evidence-constrained; completion requires source access.
Expected output form: gap register table plus numbered remediation steps and closing narrative.

**Related evidence:** 747cd0, 0996a6, a75c6f, 4dd213, d7c690
