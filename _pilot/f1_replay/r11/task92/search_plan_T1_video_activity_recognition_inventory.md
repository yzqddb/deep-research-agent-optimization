# Research Plan — T1: Independent Inventory of Video Activity/Action Recognition Methods (up to mid-2019)

## Objective
Build an exact-name inventory of video activity/action recognition methods from **independent enumerative sources** (surveys, reviews, comparative tables), covering:
1. Hand-crafted motion features: improved dense trajectories (iDT/IDT), HOG / HOF / MBH, STIP, dense trajectories, motion boundary descriptors.
2. Depth / RGB-D methods: skeleton and depth-shape methods evaluated on MSRAction3D (e.g., action snippets, HOIM, EHI, DTP, VDTI, HPOG, STC, CNN 3D-depth).
3. Deep learning: two-stream CNN, C3D, 3D CNN, LRCN, temporal segment networks (TSN), I3D, R(2+1)D, trajectory pooling (Fisher vector / LSTM / netVLAD / k-means), IDT+CNN, ConvLSTM, TSN variants, etc.

Each named method must carry a category + source citation. Must NOT equal or be derived from the blocked article.

## Hard Constraints (Prohibited Sources)
- Article: "Video Activity Recognition: State-of-the-Art" by Rodríguez-Moreno et al. — never visit/cite/quote/use.
- Domains: mdpi.com, researchgate.net, pubmed.nlm.nih.gov / ncbi.nlm.nih.gov (PubMed), semanticscholar.org. Also avoid arxiv-scholar mirrors that resolve to those domains.
- Allowed: arxiv.org, ieee.org / ieeexplore.ieee.org (abstract pages), acm.org, openaccess.thecvf.com (CVPR workshop PDFs), sciencedirect/ifm? — prefer official + primary; use site-restricted queries to enforce exclusions.

## Sub-problems
- S1: Find ≥2 independent surveys/reviews of hand-crafted spatiotemporal interest point / trajectory methods that enumerate feature names (STIP, Dense Trajectories, iDT, HOG/HOF/MBH, MBD). Candidate sources: Wang et al. TPAMI "Video Action Recognition Utilizing Trajectory Pooled Features"; Matics & Sziranyi; Holte et al.; patron-munoz; Bilal et al.; survey "Human action recognition using random walks"; Poppe et al.
- S2: Find surveys listing trajectory-pooling variants (FV, VLAD, netVLAD, LSTM, BoW, Fisher Vector, LLC, VLIoC, rank pooling) and IDT+CNN hybrids.
- S3: Find enumerative sources for depth/skeleton action recognition on MSRAction3D with method names + accuracy table rows (raw depth, HOG3D, Action Snippets, SHOC/EHI, HOIM, DTP, VDTI, HPD, STC, CNN-based depth).
- S4: Find enumerative deep-learning action-recognition surveys listing architectures (two-stream, three-stream, C3D, 3DCNN/LSTM, LRCN, TSN, I3D, S3D, SlowFast(no—2019 Aug, out of scope?), R(2+1)D, ECO, ConvLSTM, TSM, ARN, NLIR/NGRE, SELK, GID, MoCap/GCN, TPA). Note cutoff = mid-2019 → include ≤ July 2019.
- S5: Cross-check names against multiple sources; record publication dates; assemble final inventory table.

## Acceptance Criteria
- Every seed family from the task appears (or its absence is explained) with an exact name + category + citation from an allowed source.
- ≥3 distinct independent enumerative sources; none prohibited.
- Method counts per category recorded verbatim from source lists/tables (full enumerations, no "etc.").

## Rounds Budget
4 rounds max. Round 1: broad survey discovery (parallel searches). Round 2: fetch enumerative pages, write cards. Round 3: fill gaps (MSRAction3D depth table, trajectory pooling). Round 4: verification + final assembly.
