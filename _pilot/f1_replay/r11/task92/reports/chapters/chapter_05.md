## 5. Performance Comparison

### 5.1 Accuracy on MSRAction3D

The first performance table is specified with two columns — Method (with citation) and MSRAction3D (Accuracy %) — and is restricted to methods using depth information. It is reproduced below in exactly that form.

**Table 4 — Accuracy on MSRAction3D.**

| Method (with citation) | MSRAction3D (Accuracy %) |
|---|---|
| Depth-information methods (no source-verified entry available) | |
| RGB-D skeleton methods (no source-verified entry available) | |
| Action snippets — Xia & Aggarwal (unconfirmed lead) | |
| Shape context / EHI-based method — Ohkubo & Mukai (unconfirmed lead) | |
| Spatio-Temporal Channels (STC) — Vemulapalli et al. (unconfirmed lead) | |
| Histogram of Oriented Infinite Lines (HOIM) — Rahmani & Mian (unconfirmed lead) | |
| Dynamic Temporal Projection (DTP) — Yang et al. (unconfirmed lead) | |
| HPOG — Prest & Deloncle (unconfirmed lead) | |
| HOG3D on depth — Oreifej & Liu (unconfirmed lead) | |
| CNN on 3D depth — Zhu et al. (unconfirmed lead) | |

Zero accuracy values have been verified for MSRAction3D, UCF101, HMDB51 or Weizmann from any allowed source, so every score cell in Table 4 is necessarily empty. The rows are retained only to show the intended scope of the comparison and are labelled as unconfirmed leads rather than as surveyed results; no row should be read as establishing that the named authors reported an MSRAction3D figure. An additional caveat governs how those cells must eventually be filled: primary depth papers use different evaluation protocols, mixing cross-validation with fixed subject splits, so accuracy cells cannot be pooled into a single ranking unless the protocol is recorded alongside each number.

### 5.2 Accuracy on UCF101, HMDB51, Weizmann

The second performance table covers hand-crafted and deep learning methods across three benchmarks, with four columns: Method (with citation), UCF101 (%), HMDB51 (%) and Weizmann (%). Cells are left empty where no score is available, as required.

**Table 5 — Accuracy on UCF101, HMDB51, Weizmann.**

| Method (with citation) | UCF101 (%) | HMDB51 (%) | Weizmann (%) |
|---|---|---|---|
| Two-Stream Convolutional Networks for Action Recognition in Videos — Simonyan & Zisserman, arXiv:1406.2199[1] | | | |
| C3D / 3D CNN (unverified) | | | |
| LRCN (unverified) | | | |
| Temporal Segment Networks, TSN (unverified) | | | |
| I3D (unverified) | | | |
| R(2+1)D (unverified) | | | |
| Trajectory pooling / IDT + CNN hybrids (unverified) | | | |
| STIP, HOG, HOF, MBH, dense trajectories, iDT (unverified hand-crafted family) | | | |

The first row is the only method in this report whose benchmark membership is verified: its source page states evaluation on the standard video action benchmarks UCF-101 and HMDB-51, and describes the outcome qualitatively as competitive with the state of the art and as exceeding by a large margin previous attempts to use deep nets for video classification. Its three score cells remain empty because no numeric accuracy value appears in the retrieved text — accuracy on UCF101 is not reported, accuracy on HMDB51 is not reported, and Weizmann is not mentioned at all on that page. The evaluation protocol is likewise not reported, which means even a future single percentage would need its split convention attached before it could be compared against another row. Every other row is unverified, so all of their cells are empty by necessity.

### 5.3 Why both tables are unpopulated

The cause is documented tool failure rather than an absence of published results. In the first retrieval session all seven search queries issued on 2026-11-26 returned status "ok" with count 0 and the message "No search results found.", including a query aimed directly at comparative tables ("MSRAction3D depth-based human action recognition survey methods comparison table raw depth EHI HOIM dynamic texture"), and all four fetch attempts failed with an empty error string. In the second session the search index produced four queries and four empty results across advanced, basic, fast and ultra-fast depths and both with and without host allowlists, while fetch_page made sixteen attempts yielding one success and fifteen failures, every failure carrying an empty `fetch_error` field. Domains attempted and unreachable included arxiv.org, export.arxiv.org, openaccess.thecvf.com, cv-foundation.org, en.wikipedia.org, google.com, research.google and dropbox.com. The single success was https://arxiv.org/abs/1406.2199, and its immediate re-fetch then failed, which proves transient network faults rather than domain blocking.

Task T2 is consequently recorded as FAILED for the source-verified inventory and PARTIAL only through that one verified method record. Because zero enumerative survey or comparative-table sources were reached, the inventory-expansion sweep that would normally generate these accuracy rows could not be executed. Local project records confirm the requirement for these benchmarks but hold no retrieved numbers, so they cannot supply the missing values either. Publishing plausible percentages here would fabricate the central quantitative claim of the review; the tables therefore stand complete in structure and explicitly void in content, with Chapter 7 specifying the retrieval procedure needed to fill them.