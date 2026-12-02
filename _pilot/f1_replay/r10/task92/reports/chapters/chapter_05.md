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
