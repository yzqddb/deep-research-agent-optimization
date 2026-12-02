## 7. Evidence Gaps and Remediation Plan

### 7.1 Gap register

The gaps in this review are enumerable, and each maps to a specific deliverable that remains structurally complete but substantively unfilled.

**Table 7 — Gap register.**

| Deliverable affected | Nature of the gap | Current state |
|---|---|---|
| Table 1 (hand-crafted) | No verified method name, year, technique attribution or dataset for STIP, HOG, HOF, MBH, dense trajectories, iDT or trajectory pooling | All Category A items remain UNVERIFIED prompt hints with zero retrieved sources |
| Table 2 (depth) | No depth method identified from any independent source; family labels only | Entire Category B outstanding |
| Table 3 (deep learning) | Only one of seven-plus requested architectures verified; six remain leads | Two-stream CNN verified without numeric results |
| Table 4 (MSRAction3D accuracy) | No score obtained; protocol per row also unknown | All cells empty |
| Table 5 (UCF101 / HMDB51 / Weizmann accuracy) | Verified source reports no numeric values and omits Weizmann entirely | Rows present, all score cells empty |
| Table 6 (qualitative) | Not attributable to any retrieved comparative study | Delivered as general considerations with status label |
| Article-equivalence check | Prohibited reference article cannot be inspected | Structurally unverifiable, disclosed |

Regarding equivalence to the human-written article named in the task: because that article and its four URLs were never accessed, it is impossible to confirm whether the method sets above coincide with its Tables 1, 2 and 3. This is a permanent limitation of the assignment rather than a temporary one, and the acceptance records require exactly this disclosure. The prohibited set that must keep being enforced on any rerun comprises the Rodríguez-Moreno et al. article plus mdpi.com/1424-5200-19-14/3160, researchgate.net/publication/334567805..., pubmed.ncbi.nlm.nih.gov/31323804 and semanticscholar.org/paper/....

### 7.2 Root cause established by controlled variation

The outage was isolated by varying every controllable parameter. Failures persisted across search_depth ∈ {advanced, basic, fast, ultra-fast}, with a five-entry exclude_domains list, with a seven-host include_domains allowlist, and with no filters at all, so over-restrictive filtering is ruled out and the fault is environmental. Fetch failures carried an empty error string even against google.com, which rules out domain-specific blocking of scholarly hosts. arXiv abstract pages are the only host class demonstrated reachable, on one of roughly ten attempts, and because those pages lack numeric results the PDF body tables must be targeted next. One operational lesson follows directly: a five-entry exclude_domains list yielded empty results, so prohibitions should be enforced with include_domains allowlists of permitted hosts rather than long exclusion lists.

### 7.3 Remediation procedure

1. **Verify egress before substantive querying.** Probe one known-good URL first, and treat an empty-but-"ok" search response as a tool fault rather than as absence of literature.
2. **Enforce the prohibition with allowlists.** Restrict to arxiv.org, openaccess.thecvf.com, ieeexplore.ieee.org and dl.acm.org, then post-filter manually for the four prohibited domains and for the Rodríguez-Moreno title, since exclusion-based filtering itself produced empty result sets.
3. **Sweep enumerative sources per category, inventorying rather than summarising.** For hand-crafted features, target Wang et al., "Video Action Recognition Utilizing Trajectory Pooled Features", IEEE TPAMI vol. 40 no. 5 (2018), expected to enumerate Fisher vector, VLAD/netVLAD, LSTM, bag-of-words and LLC coding alongside iDT[4]; Wang et al., arXiv:1607.02276, for combined hand-crafted and deep pipelines[2]; Poppe et al., arXiv:1704.01916, for pose and skeleton coverage[3]; and the original descriptor anchors Dalal & Triggs, Schuldt–Iverson–Laptev, Weinzaepfel et al. and Wang et al. for exact definitions.
4. **Fetch depth-method primaries individually.** Retrieve Xia & Aggarwal, Ohkubo & Mukai, Vemulapalli et al., Rahmani & Mian, Yang et al., Prest & Deloncle, Oreifej & Liu and Zhu et al., recording for each the exact method name, year, core technique, reported MSRAction3D accuracy and split protocol, because protocols differ across papers and cells must not be merged without a caveat.
5. **Fetch deep-architecture anchors and their body tables.** Confirm LRCN (Donahue et al.), C3D (Tran et al.), TSN (Wang et al.), I3D (Carreira & Zisserman), R(2+1)D (Feichtenhofer et al.), TRN (Zhou et al.), ActionConvlSTM (Girdhar et al.) and video INCEPTION (Qiao et al.), prioritising PDF bodies over abstracts since the two-stream case demonstrates that abstracts carry no numbers[1].
6. **Screen dates individually against the mid-2019 cutoff**, since several architectures commonly cited in this space fall near or after that boundary and eligibility cannot be assumed.
7. **Write one evidence card per verified enumeration**, preserving every row, column and value verbatim with units, and only then populate Tables 1 through 5.

### 7.4 Overall assessment

The report delivers the requested architecture in full: three category survey tables with the specified columns, both performance tables under their required titles, and the qualitative comparison table. It does not deliver a populated survey, because the sole source-verified method record supplies identification, year, technique and dataset membership but no numeric result, and because no other allowed source could be read at all. Every unverified entry is labelled as such in place, and every unavailable cell is left empty rather than estimated. Completing the review therefore requires no re-planning — the acceptance criteria, the lead list and the failure characterisation are all preserved here — only restored access to the independent literature listed in Section 7.3.