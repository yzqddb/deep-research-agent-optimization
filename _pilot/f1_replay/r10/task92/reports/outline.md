# Video Activity Recognition up to Mid-2019: Method Survey, Performance Comparison and Qualitative Assessment — an Evidence-Constrained Review

## Chapter 1: Scope, Prohibited-Source Constraints and Evidence Base ✅

**Goals:**
- Restate the required report structure (three survey tables, two performance tables, one qualitative table) and the mid-2019 cutoff.
- Document the hard prohibition on the Rodriguez-Moreno et al. article and its four URLs and explain the structural consequence that article-table membership cannot be verified.
- Characterise the evidence base actually available: one source-verified method record plus documented retrieval failure.

**Chapter structure:**
1. Task specification recovered from project records
- Required categories: Hand-crafted Motion Features, Depth Information-Based Methods, Deep Learning-Based Methods.
- Required per-method fields: method name + citation, publication year, core technical approach, evaluation datasets.
- Required benchmarks: MSRAction3D (depth methods); UCF101, HMDB51, Weizmann (hand-crafted and deep learning).
- Output form: three survey tables, two performance tables, one qualitative comparison table; cutoff mid-2019.
2. Prohibited-source constraint
- Title and authors of the blocked article; the four blocked URLs.
- Verbatim disclosure requirement that exact article-table membership cannot be checked.
- Consequence: the inventory must be independent and equivalence to the blocked tables is structurally unverifiable.
3. Evidence provenance audit
- Seven notes in the store; only one carries source-verified method content.
- Two notes record tool outage (search returned zero results; fetch succeeded once out of sixteen attempts).
- Two notes hold prompt-derived seed families and bibliographic leads explicitly tagged NOT-source-verified.
- Expected output: a scope statement plus a provenance table classifying each note by evidentiary status.

**Related evidence:** d7c690, a75c6f, 4dd213

## Chapter 2: Hand-crafted Motion Features ✅

**Goals:**
- Present Table 1 for the hand-crafted motion feature category with the mandated columns.
- Assert the only fully source-verified facts relevant to this lineage and clearly separate them from unverified leads.
- State which descriptor families are expected to populate the category and why they cannot be asserted with citations here.

**Chapter structure:**
1. Category definition and pre-deep pipeline logic
- Appearance descriptors vs. motion descriptors vs. trajectory-based pooling.
- Families named in the task input: HOG, HOF, MBH, STIP, dense trajectories, improved dense trajectories (iDT), trajectory pooling variants.
2. Table 1: Hand-crafted Motion Features (Method with citation | Year | Abstract (Core Technique) | Dataset)
- Rows restricted to entries whose name/year/approach/dataset are source-verified.
- Unverified families listed in a separate clearly-labelled non-assertion annex rather than as table rows.
3. What the verified evidence does establish about this lineage
- The Two-Stream note states its aim was to generalise the best performing hand-crafted features within a data-driven learning framework, which locates hand-crafted descriptors as the pre-deep reference point.
4. Gap statement
- Insufficient evidence to attribute years, citations or datasets to any individual hand-crafted descriptor.

**Related evidence:** 8fabc6, 8956b5, 747cd0

## Chapter 3: Depth Information-Based Methods ✅

**Goals:**
- Present Table 2 for depth/RGB-D methods and Table 4 'Accuracy on MSRAction3D'.
- Identify the candidate MSRAction3D method family names held as unverified leads without asserting them as sourced findings.
- Explain the protocol-heterogeneity caveat that would apply even if scores were obtained.

**Chapter structure:**
1. Category definition
- Raw depth shape descriptors, skeleton/joint-trajectory representations, depth-video volumetric representations, CNN-on-depth approaches.
- Benchmark: MSRAction3D as the standard depth-action dataset named in the task.
2. Table 2: Depth Information-Based Methods (Method with citation | Year | Abstract (Core Technique) | Dataset)
- No row can be filled from source-verified evidence; the table is presented empty-by-design with an explicit status column note.
3. Table 4: Accuracy on MSRAction3D (Method with citation | MSRAction3D Accuracy %)
- All cells marked not reported; no numeric value may be invented.
4. Candidate method names recorded as unverified leads
- Action snippets (Xia & Aggarwal); shape-context / EHI-based (Ohkubo & Mukai); spatio-temporal channels STC (Vemulapalli et al.); HOIM (Rahmani & Mian); dynamic temporal projection DTP (Yang et al.); HOG3D on depth (Oreifej & Liu); CNN 3D-depth (Zhu et al.).
- Explicit statement: these are retrieval targets pending verification, not findings.
5. Protocol caveat
- Cross-validation versus fixed-split protocols differ across papers, so accuracy cells must not be pooled without a caveat.

**Related evidence:** 747cd0, a75c6f, 8fabc6

## Chapter 4: Deep Learning-Based Methods ✅

**Goals:**
- Present Table 3 for deep learning methods using the single source-verified record at full fidelity.
- Record the exact verified attributes of the Two-Stream ConvNet architecture including the fact that no numeric accuracy appears in the retrieved text.
- List the remaining architecture anchors as unverified leads only.

**Chapter structure:**
1. Verified anchor: Two-Stream Convolutional Networks for Action Recognition in Videos
- Exact source spelling; arXiv identifier 1406.2199; submitted 9 Jun 2014 (v1), last revised 12 Nov 2014 (v2); submission author line Karen Simonyan; year 2014, inside the cutoff.
- Architecture: spatial stream on single frames for appearance, temporal stream on multi-frame dense optical flow for motion; three-fold contribution including multi-frame dense-flow ConvNet training and multi-task learning across two action classification datasets to increase training data.
- Datasets stated on source: UCF-101 and HMDB-51.
- Results language on source: purely qualitative ('competitive with the state of the art', 'exceeds by a large margin previous attempts to use deep nets for video classification'); no numeric UCF-101/HMDB51 score, no evaluation protocol, Weizmann not mentioned.
2. Table 3: Deep Learning-Based Methods (Method with citation | Year | Abstract (Core Technique) | Dataset)
- One fully populated verified row; remaining families flagged unverified.
3. Unverified architecture leads (annex, not assertions)
- LRCN (Donahue et al.), C3D (Tran et al.), TSN (Wang et al.), I3D (Carreira & Zisserman), R(2+1)D (Feichtenhofer et al.), TRN (Zhou et al.), ActionConvlSTM (Girdhar et al.), video INCEPTION (Qiao et al.), Non-local/compact bilinear (Wang et al., CVPR 2017).
4. Why the fusion/multi-task insight matters
- The two-stream design explicitly positions learned streams as a data-driven generalisation of hand-crafted motion representations.

**Related evidence:** 8956b5, 747cd0, 0996a6

## Chapter 5: Performance Comparison Tables and Their Evidentiary Limits ✅

**Goals:**
- Present Table 5 'Accuracy on UCF101, HMDB51, Weizmann' with empty cells where no score exists, exactly as instructed.
- Consolidate all missing quantitative values into a single auditable gap register.
- Confirm that no cell was filled by inference from prior knowledge.

**Chapter structure:**
1. Table 5: Accuracy on UCF101, HMDB51, Weizmann (Method with citation | UCF101 % | HMDB51 % | Weizmann %)
- Include hand-crafted and deep learning methods; leave cells empty where no score is available.
- The Two-Stream row: all three cells empty because the retrieved abstract page reports no numeric accuracy and no protocol.
2. Consolidated gap register
- Zero MSRAction3D scores obtained; zero UCF101/HMDB51/Weizmann scores obtained; root cause = search index returned zero results for all queries and fetch_page succeeded 1 of 16 attempts, including a failed re-fetch of the previously successful URL.
3. Integrity rules applied
- No fabrication of percentages, years, citations or dataset attributions; unsupported cells remain empty rather than hedged.

**Related evidence:** 8956b5, 4dd213, a75c6f

## Chapter 6: Qualitative Comparison of the Three Technique Categories ✅

**Goals:**
- Produce the final 'Advantages and Disadvantages of Various Techniques' table covering all three categories.
- Ground each entry in considerations supported by the available notes and label anything that is general reasoning rather than sourced fact.
- Close with the overall deliverable status and remediation path.

**Chapter structure:**
1. Table 6: Advantages and Disadvantages of Various Techniques (Technique Category | Advantages | Disadvantages)
- Rows: Hand-crafted Motion Features; Depth Information; Deep Learning.
- Hand-crafted: strong interpretability and modest data needs versus manual design effort and sensitivity to clutter, camera motion and scale; positioned by the verified note as the representation family that deep models sought to generalise.
- Depth information: illumination invariance and compact geometric/skeleton representation versus dependence on depth sensors, sensor noise and limited RGB texture cues.
- Deep learning: end-to-end learned representation, multi-stream fusion of appearance and motion, multi-task learning to enlarge training data versus heavy data and compute demands and opacity; the verified record shows even a primary source page may omit numeric results.
2. Status of these entries
- Marked as general considerations, not source-verified claims, consistent with the standing instruction not to present them as evidence-backed.
3. Deliverable status and remediation
- Structural requirements met; quantitative requirements unmet due to retrieval outage; concrete rerun plan on allowed hosts (arxiv.org, openaccess.thecvf.com, ieeexplore.ieee.org, dl.acm.org) using include_domains allowlists.

**Related evidence:** 8956b5, 8fabc6, 747cd0, d7c690
