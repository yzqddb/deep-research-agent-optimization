# Search Plan — T2: Independent-Source Method Inventory for Video Activity Recognition (≤ 2019-06-30)

## Constraints
- HARD EXCLUSION: never access/cite/quote "Video Activity Recognition: State-of-the-Art" (Itsaso Rodríguez-Moreno et al.).
- Blocked URLs/domains: mdpi.com/1424-5200-19-14/3160, researchgate.net/publication/334567805..., pubmed.ncbi.nlm.nih.gov/31323804, semanticscholar.org/paper/...
- Cutoff: methods published/evidenced up to 2019-06-30.
- No fabrication; unconfirmed cells marked "not reported".

## Target coverage
A. Hand-crafted: dense trajectories / iDT, STIP, HOG/HOF/MBH, trajectory-pooled descriptor.
B. Depth: methods evaluated on MSRAction3D with exact names from independent comparisons.
C. Deep learning: two-stream CNN, C3D, LRCN, TSN, I3D, R(2+1)D + others eligible.
Per method: exact source spelling, citation, year, approach, dataset.
Accuracies: MSRAction3D (depth); UCF101 / HMDB51 / Weizmann (hand-crafted + deep), only with explicit score + evaluation protocol.

## Planned retrieval targets (allowed hosts only)
1. arxiv.org abs pages: 1406.2199 (two-stream), 1506.03419? / 1604.04132 (IDT is CVPR'15, no arXiv), 1412.0968? (C3D CVPR'15), 1506.02785 (LRCN), 1608.00859 (TSN), 1705.07750 (I3D), 1711.11253 (R(2+1)D), 1607.06405? , 1612.03971? 
2. openaccess.thecvf.com PDFs for IDT (Wang, Qiao, Peng, Zhu, CVPR 2015), Trajectory-Pooled CNN (Wang et al. CVPR 2014).
3. Enumerative surveys: human action analysis survey (Moaviroglu & Murphy, "Human Action Analysis Using Computer Vision Techniques: A Survey", arXiv:1805.03682); depth-based action recognition surveys; TPAMI surveys.
4. MSRAction3D primary paper (Wang et al. ICPR 2012) + independent comparison tables.

## Execution log
- Round 1: `tavily_search` returned status ok / count 0 for all queries (advanced, basic, ultra-fast depths; filtered and unfiltered) → search index non-functional.
- `fetch_page`: 1 success (arxiv.org/abs/1406.2199, full abstract retrieved), then 12 consecutive failures across arxiv.org (incl. re-fetch of the same successful URL), openaccess.thecvf.com, cv-foundation.org, en.wikipedia.org, google.com, research.google → fetch path intermittent at best, effectively down.
- Conclusion: retrieval channel unreliable; cannot build a source-verified inventory beyond the single fetched page.
