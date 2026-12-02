# T2 tool-state record: search index dead (4/4 empty), fetch 1/16 success — same outage as T1, now intermittent

## Metadata
- **Note ID**: `4dd213`
- **Task ID**: `T2`
- **Tags**: `task-T2`, `tool-failure`, `network-instability`, `blocked-no-sources`, `prohibited-source-compliance`, `video-action-recognition`
- **Quality Score**: 92/100
- **Created**: 2026-11-26T10:40:31

## Content
**Task:** T2 — independent-source method inventory for video activity recognition (≤ 2019-06-30), spanning hand-crafted (iDT/dense trajectories, STIP, HOG/HOF/MBH, trajectory-pooled descriptor), depth methods on MSRAction3D, and deep learning (two-stream, C3D, LRCN, TSN, I3D, R(2+1)D).

**Result: retrieval channel non-functional. Only ONE page could be read in the whole session.** This is a repeat/continuation of the T1 outage (notes a75c6f, d7c690), now characterized more precisely as *intermittent* rather than total.

## Search tool (`web_search---tavily_search`) — DEAD
All queries returned `{"status":"ok","count":0,"results":[],"message":"No search results found."}` — an HTTP-success-shaped empty payload, never an error. Configurations tried (all empty):
1. "Improved Dense Trajectories video action recognition Wang Sivic UCF101 HMDB51 accuracy" — advanced
2. "action recognition survey" — basic
3. "MSRAction3D depth action recognition accuracy survey" — ultra-fast, include_raw_content=false
4. "two-stream convolutional networks action recognition" — fast, include_domains=["arxiv.org"]
→ Filters ruled out as cause: failures persisted with no filters, with `advanced`/`basic`/`fast`/`ultra-fast` depths, and with a 1-host allowlist. The `status:"ok"` + `count:0` shape means the fault is upstream of query parsing; it must NOT be read as "no literature exists".

## Fetch tool (`web_search---fetch_page`) — 1 success / 15 failures
SUCCESS (exactly one):
- https://arxiv.org/abs/1406.2199 → full abstract page retrieved (see note 8956b5). Content included title, submission dates, abstract, and reference/citation widget scaffolding.

FAILURES — all returned `fetch_success:false` with an **empty** `fetch_error` string and empty content:
- https://arxiv.org/abs/1406.2199 **(re-fetch of the SAME URL that had just succeeded → proves transience, not domain blocking)**
- https://arxiv.org/abs/1406.2199v2
- https://arxiv.org/abs/1506.02785 (LRCN target)
- https://arxiv.org/abs/1302.6677
- https://arxiv.org/abs/1705.07750 (I3D target)
- https://arxiv.org/abs/1607.06405 (attempted 3 separate times, all failed)
- https://arxiv.org/abs/1506.03419
- https://arxiv.org/abs/1608.00859 (TSN target)
- https://arxiv.org/abs/1805.03682 (survey target)
- https://export.arxiv.org/abs/1406.2199 (mirror host, also failed)
- https://openaccess.thecvf.com/content_cvpr_2014/papers/Wang_Action_Recognition_with_Trajectory-Pooled_Deep_Convolutional_Networks_CVPR_2014_paper.pdf
- https://www.cv-foundation.org/openaccess/content_cvpr_2016/papers/Tran_C3D_Convolutional_Networks_CVPR_2016_paper.pdf
- https://en.wikipedia.org/wiki/Action_recognition
- https://www.google.com/search?q="improved+dense+trajectories"+action+recognition
- https://research.google/blog/ ; https://www.dropbox.com/s/xxx (connectivity controls, both failed)

## Diagnosis
Failures span ≥6 distinct domains plus two deliberate connectivity controls, and include a failed re-fetch of an already-successful URL. Cause is environmental/network-level flakiness, not per-site refusal, not rate-limiting of one host, and not over-restrictive search filtering. Because successes are rare and unpredictable, no enumerative comparative table (the source type required to extract exact method names + accuracy values + protocols) could be reached.

## Consequence for deliverable
Coverage categories A (hand-crafted), B (depth/MSRAction3D) and the remaining six named deep-learning methods (C3D, LRCN, TSN, I3D, R(2+1)D, trajectory-pooled descriptor) plus STIP/HOG/HOF/MBH/iDT received **ZERO source-verified entries**. No MSRAction3D, UCF101, HMDB51 or Weizmann accuracy figure could be verified from any allowed source. All such cells are reported as **not obtained**, and no plausible-sounding name, year or percentage was invented to fill them.

## Prohibited-source compliance
100% maintained. Never accessed, quoted, cited or used: "Video Activity Recognition: State-of-the-Art" (Itsaso Rodríguez-Moreno et al.); mdpi.com/1424-5200-19-14/3160; researchgate.net/publication/334567805...; pubmed.ncbi.nlm.nih.gov/31323804; semanticscholar.org/paper/.... Caveat: because virtually nothing loaded, this demonstrates non-access but does not stress-test exclusion logic against live results. The single successful fetch (arxiv.org/abs/1406.2199) is an allowed primary source unrelated to the prohibited article.

## KEY FACTS
- Task T2 status: FAILED for the source-verified inventory; PARTIAL only via one verified method record.
- tavily_search: 4 queries, 4 empty results (`status:"ok"`, `count:0`), across advanced/basic/fast/ultra-fast depths and with/without include_domains.
- fetch_page: 16 attempts total → 1 success, 15 failures; every failure had an empty `fetch_error` field.
- The single success was https://arxiv.org/abs/1406.2199 (Two-Stream Convolutional Networks); its immediate re-fetch then failed, proving transient network faults rather than domain blocking.
- Domains attempted and unreachable: arxiv.org, export.arxiv.org, openaccess.thecvf.com, cv-foundation.org, en.wikipedia.org, google.com, research.google, dropbox.com.
- Zero accuracy values verified for MSRAction3D, UCF101, HMDB51 or Weizmann from any allowed source.
- Zero enumerative survey/comparative-table sources reached, so the mandated inventory-expansion sweep could not be executed.
- Hand-crafted category (A) and depth/MSRAction3D category (B): 0 source-verified methods obtained.
- Deep-learning category (C): 1 of 7+ requested methods source-verified (two-stream CNN), and even that entry lacks numeric accuracy.
- Prohibited article and all four prohibited URLs/domains were never accessed at any point.

## Summary
In T2 the Tavily search index returned zero results for every query configuration, and fetch_page succeeded exactly once (arXiv 1406.2199) out of 16 attempts — including a failed re-fetch of that same successful URL — so no enumerative source and no accuracy figures could be obtained.

## Sources
- [primary] https://arxiv.org/abs/1406.2199
- [unknown] internal://tool-log-T2
