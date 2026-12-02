# Research Plan — T1: Enumerative/Overview Sources for AI/Deep Learning Across the PET Imaging Workflow

## Task ID
T1

## Objective
Find **independent** enumerative / overview sources (peer-reviewed reviews, systematic reviews, society & technical papers) that map applications of AI / deep learning across the **full PET imaging workflow** and clinical PET tasks. For each source, capture:
- exact-name enumerations of methods/tasks (verbatim),
- bibliographic details + dates,
- quantitative effect figures where reported.

Target coverage = the seed list:
1. event positioning (detector/LDOF/crystal interaction positioning)
2. signal/noise suppression incl. TOF
3. scatter correction
4. data-driven reconstruction
5. model-driven reconstruction
6. supervised restoration
7. unsupervised restoration
8. respiratory / cardiac motion correction
9. segmentation
10. lesion detection / classification
11. MTV (metabolic tumor volume)
12. TMTV (total metabolic tumor volume)
13. radiotherapy GTV delineation
14. dosimetry
15. radiomics / radiogenomics

## HARD CONSTRAINTS (must obey throughout)
- **Prohibited review**: "Empowering PET: harnessing deep learning for improved clinical insight" by Alessia Artesani et al. — do NOT access, retrieve, quote, cite or use it in any form.
- **Prohibited URLs** (absolute exclusion):
  - https://eurradiolexp.springeropen.com/articles/10.1186/s41747-023-00413-1
  - https://pubmed.ncbi.nlm.nih.gov/38321340/
  - https://pmc.ncbi.nlm.nih.gov/articles/PMC10847083/
  - https://www.researchgate.net/publication/378034389_Empowering_PET_harnessing_deep_learning_for_improved_clinical_insight
  Also exclude any Springer EURadiolexp article 10.1186/s41747-023-00413-1 mirror/preprint of the same content.
- **Temporal cutoff**: early 2024. Prefer sources published **≤ 2023-12 / very early 2024**. Later material only as clearly-labelled corroboration, not as primary enumeration.
- Prefer primary research, independent peer-reviewed reviews, systematic reviews, official technical papers (JNM, EJNMMI, IEEE TMI, PMB, Med Phys, JMRI/NMR biomed, SNMMI/EANM/IAEA/WHO technical docs).
- Exclude non-independent / promotional blog content unless corroborated.

## Phases
### Phase 1 — Broad discovery (round 1)
Parallel queries covering: (a) DL in PET reconstruction, (b) AI in whole PET workflow/image quality, (c) DL PET denoising low-count, (d) motion correction PET DL, (e) PET segmentation/TMTV DL, (f) AI PET dosimetry & radiomics/radiogenomics, (g) detector-level AI (event positioning/TOF).
Use `list`/`overview`/`taxonomy`/`review` phrasings to hit enumerative pages.

### Phase 2 — Narrow + enumerate (rounds 2–3)
Fetch the most enumerative candidates; inventory every named item verbatim into `## NAMES MENTIONED`; record effect figures with units/dates/scope.

### Phase 3 — Gap fill (round 3–4)
Explicitly target seed items least likely covered by found sources: event positioning / LSO crystal interaction depth, TOF noise suppression, scatter correction DL, data-driven vs model-driven reconstruction taxonomy, unsupervised/self-supervised restoration, radiogenomics, TMTV, GTV for RT.

### Phase 4 — Synthesis
Write report mapping each seed name → sources that enumerate it + newly surfaced categories.

## Acceptance criteria
- ≥ 5–8 independent enumerative sources with full bibliographic details and dates ≤ early 2024.
- Every seed item either matched to a named item in at least one independent source, or explicitly flagged as not found.
- Newly discovered categories named verbatim.
- Zero use of prohibited review/URLs.

## Stopping condition
Enumerative coverage + new exact names + credible citations sufficient to guide targeted retrieval; or marginal benefit exhausted; or round limit reached.
