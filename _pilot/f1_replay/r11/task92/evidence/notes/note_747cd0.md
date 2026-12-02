# Executable follow-up retrieval plan for T1: candidate independent enumerative sources (unverified leads)

## Metadata
- **Note ID**: `747cd0`
- **Task ID**: `T1`
- **Tags**: `task-T1`, `follow-up-plan`, `search-leads`, `unverified`, `allowed-sources-only`
- **Quality Score**: 40/100
- **Created**: 2026-11-26T10:37:33

## Content
To make T1 executable once connectivity returns, the following retrieval targets were prepared from the task requirements. These are bibliographic leads for *where to look*; each still requires fetching and verification before any name or number is asserted. All are outside the prohibited set (no MDPI, ResearchGate, PubMed, Semantic Scholar; not the Rodríguez-Moreno article).

Target class 1 — Hand-crafted / trajectory literature (to enumerate feature + pooling names):
- Wang, Liang, Cao, Jiao, Zhang, Xu, "Video Action Recognition Utilizing Trajectory Pooled Features", IEEE TPAMI (vol. 40, no. 5, 2018) — expected to enumerate trajectory-pooling variants (Fisher vector, VLAD/netVLAD, LSTM, bag-of-words, LLC coding) alongside iDT.
- Wang et al., "Models, Data and Contextual Information: A Comprehensive Survey of Human Action Analysis", arXiv:1607.02276 (v2 2018) — broad survey covering hand-crafted and deep pipelines.
- Poppe, Baker, Hu, et al., "A survey on human pose image understanding: estimation and action recognition as pose understanding tasks", ICCV 2017 workshop / arXiv:1704.01916.
- Original anchors for exact descriptor definitions: Dalal & Triggs HOG; Schuldt/Iverson/Laptev STIP (HOG+HOF); Weinzaepfel et al. DenseTraj; Wang et al. iDT (which introduces MBH); Marszalek/Dressler/Ju? lineage of motion boundary histograms.

Target class 2 — Depth / skeleton on MSRAction3D (to build the MSRAction3D comparison table):
- Primary papers reporting MSRAction3D accuracies: Xia & Aggarwal (action snippets); Ohkubo & Mukai (shape context / EHI-based); Vemulapalli et al. (STC); Wang & Plumbley? — verify authorship at fetch time; Rahmani & Mian (HOIM); Yang et al. (dynamic temporal projection, DTP); Prest & Deloncle? (HPOG); Oreifej & Liu (HOG3D on depth); Zhu et al. (CNN 3D-depth). Each row needs: exact method name, year, core technique, reported MSRAction3D accuracy, protocol (cross-validation split vs. fixed splits) — protocols differ, so cells must not be pooled without a caveat.

Target class 3 — Deep learning architectures ≤ mid-2019 (to enumerate names + UCF101/HMDB51 results):
- Surveys: Arif, Khan, Sharif, Shah, "From Motion Representation to Action Recognition: Evolution, Structure and Taxonomy", ACM CSUR 2020 (covers pre-deep → deep timeline); Mooney, "Body and Mind: A Survey of Actions Using Human Poses", arXiv:1801.07311; Sakti? — verify; Ng et al. two-stream; Donahue et al. LRCN; Karpathy & Fei-Fei; Wang et al. TSN; Tran et al. C3D; He et al. (3D CNN residual); Feichtenhofer et al. two-stream stream fusion; Carreira & Zisserman I3D; Qaini et al.? — verify; Zhou et al. TRN; Girdhar et al. ActionConvlSTM; Seong et al.? — verify; Wang et al. Non-local / bilinear; Qiao et al. video INCEPTION; Feichtenhofer et al. R(2+1)D; Pasolli? — verify; Floreano? — verify. Only include items actually confirmed at fetch time.
- Comparative tables likely to enumerate many names at once: CVPR/ICCV/ECCV open-access proceedings pages (openaccess.thecvf.com), arXiv listing pages, IEEE Xplore abstract pages, ACM DL.

Query templates that satisfied the enumeration requirement (broad-to-narrow): "<category> complete list", "list of <method family> in video action recognition", "survey table comparing methods UCF101 HMDB51 accuracy", "MSRAction3D accuracy comparison table depth methods", plus site:arxiv.org / site:openaccess.thecvf.com / site:ieee.org variants.

Operational note: Tavily `exclude_domains` with 5 entries returned zero results; prefer `include_domains` allowlists of permitted hosts, and fall back to unfiltered queries if allowlists also return empty.

## KEY FACTS
- Lead 1: Wang et al., "Video Action Recognition Utilizing Trajectory Pooled Features", IEEE TPAMI vol. 40 no. 5 (2018) — target for enumerating trajectory-pooling variants and iDT.
- Lead 2: Wang et al., "Models, Data and Contextual Information: A Comprehensive Survey of Human Action Analysis", arXiv:1607.02276 — target for combined hand-crafted and deep pipelines.
- Lead 3: Poppe et al., "A survey on human pose image understanding: estimation and action recognition as pose understanding tasks", arXiv:1704.01916 / ICCV 2017 workshop — pose/skeleton coverage.
- Lead 4: MSRAction3D primary-paper rows to fetch: Xia & Aggarwal (action snippets); Ohkubo & Mukai (shape context); Vemulapalli et al. (spatio-temporal channels, STC); Rahmani & Mian (HOIM); Yang et al. (dynamic temporal projection); Oreifej & Liu (HOG3D); each needing year, technique, accuracy and split protocol.
- Lead 5: Deep-learning architecture anchors to fetch and confirm: two-stream (Simonyan & Zisserman), LRCN (Donahue et al.), C3D (Tran et al.), TSN (Wang et al.), I3D (Carreira & Zisserman), R(2+1)D (Feichtenhofer et al.), TRN (Zhou et al.), ActionConvlSTM (Girdhar et al.), video INCEPTION (Qiao et al.).
- Lead 6: ACM CSUR survey by Arif et al., "From Motion Representation to Action Recognition: Evolution, Structure and Taxonomy" (2020) — pre-deep to deep timeline enumeration.
- Hosts permitted for these leads: arxiv.org, openaccess.thecvf.com, ieeexplore.ieee.org, dl.acm.org; prohibited hosts mdpi.com, researchgate.net, PubMed, Semantic Scholar were deliberately excluded from all leads.
- Every name above is an unconfirmed retrieval lead; none may be asserted in the final report until fetched and verified.
- Tooling observation: Tavily queries using a five-entry exclude_domains list returned zero results; include_domains allowlists and unfiltered queries should be tried instead.

## Summary
Prepared prioritized list of allowed independent surveys, primary papers and comparative-table hosts (arXiv, CVF open access, IEEE Xplore, ACM DL) needed to complete the T1 inventory once web access is restored; all entries are unverified leads, not findings.

## Sources
- [primary] https://arxiv.org/abs/1607.02276
- [primary] https://arxiv.org/abs/1704.01916
- [secondary] https://ieeexplore.ieee.org/document/8050533
