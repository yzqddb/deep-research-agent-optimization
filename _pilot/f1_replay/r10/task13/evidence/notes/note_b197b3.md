# LARS ResNet34 FDG-PET/CT lymphoma classification (n=16,583 scans): AUC 0.949-0.953, sens 87-91%, spec 83-95%

## Metadata
- **Note ID**: `b197b3`
- **Task ID**: `T5`
- **Tags**: `lesion_detection`, `classification`, `lymphoma`, `Deauville`, `ResNet34`, `LARS`, `Lancet_Digital_Health`, `external_validation`
- **Quality Score**: 92/100
- **Created**: 2026-11-26T03:24:45

## Content
**Study:** Häggström I, Leithner D, Alvén J, Campanella G, Abusamra M, Zhang H, Chhabra S, Beer L, Haug A, Salles G, Raderer M, Staber PB, Becker A, Hricak H, Fuchs TJ, Schöder H, Mayerhoefer ME. "Deep learning for [18F]fluorodeoxyglucose-PET-CT classification in patients with lymphoma: a dual-centre retrospective analysis." The Lancet Digital Health 2024;6(2):e114-e125. DOI 10.1016/S2589-7500(23)00203-0. PMID 38135556. (Published online 21 Dec 2023.)

**Objective:** Train a deep learning algorithm to classify whole-body 18F-FDG-PET/CT scans of lymphoma patients as having hypermetabolic tumour sites or not, to aid imaging specialists facing high scan volumes. Rationale figures cited: OECD data show a **33.5% increase in PET scans between 2015 and 2020** across 21 countries reporting data for both years, while the number of nuclear medicine specialists remains low (Lancet Oncology Commission / IAEA IMAGINE database).

**Method — exact named architecture:**
- Model name: **LARS — Lymphoma Artificial Reader System**.
- Backbone: **ResNet34-based** deep learning model (He K et al., Deep residual learning for image recognition, CVPR 2016), operating on **maximum intensity projection (MIP)** images plus three-dimensional (3D) PET and 3D CT data.
- Task: binary classification **Deauville 1-3 vs Deauville 4-5** (five-point Lugano/Deauville score as reference standard).
- Seven model variants evaluated; key named variants:
  - **LARS-avg** — MIP-based, optimised for accuracy (average probability over sagittal and coronal MIP views).
  - **LARS-max** — MIP-based, modified aggregation using the **maximum** probability for FDG-avid tumour sites of the two MIP views; designed to increase sensitivity at the cost of lower specificity, yielding sensitivity 90-91% (vs 87% LARS-avg) while retaining specificity 83-90% (vs 91-95% LARS-avg).
  - **LARS-ptct** — 3D PET-CT-based variant.
- Training split: 80% of dataset training, 20% held-out internal test. Youden index used for threshold selection; Grad-CAM visualisation; UMAP for representation analysis.

**Cohort / modality:** Retrospective dual-centre study. **Memorial Sloan Kettering Cancer Center (MSK)**, New York: **16,583 18F-FDG-PET/CTs of 5072 patients** with biopsy-proven 18F-FDG-avid lymphomas (the four most common subtypes: Hodgkin lymphoma, diffuse large B-cell lymphoma, follicular lymphoma, mantle cell lymphoma), scans Jan 1, 2010 – Jan 31, 2021, staging and response assessment. External test: **Medical University of Vienna (MUV)**, **1000 18F-FDG-PET/CTs of 503 patients**. Exclusions: other cancers besides lymphoma, non-/variably FDG-avid lymphomas, CNS lymphoma, blood glucose >200 mg/dL, non-standard PET-CT, major artifacts/cropped FOV. Pre- and post-therapeutic scans treated as independent cases.

**Quantitative results (explicitly reported):**
Internal test cohort (**3325 PET-CTs, 1012 patients**):
- LARS-avg: AUC **0.949** (95% CI 0.942-0.956), accuracy **0.890** (0.879-0.901), sensitivity **0.868** (0.851-0.885), specificity **0.913** (0.899-0.925).
- LARS-max: AUC **0.949** (0.942-0.956), accuracy **0.868** (0.858-0.879), sensitivity **0.909** (0.896-0.924), specificity **0.826** (0.808-0.843).
- LARS-ptct: AUC **0.939** (0.930-0.948), accuracy **0.875** (0.864-0.887), sensitivity **0.836** (0.817-0.855), specificity **0.915** (0.901-0.927).
External test cohort (**1000 PET-CTs, 503 patients**):
- LARS-avg: AUC **0.953** (0.938-0.966), accuracy **0.907** (0.888-0.925), sensitivity **0.874** (0.843-0.904), specificity **0.949** (0.921-0.960).
- LARS-max: AUC **0.952** (0.937-0.965), accuracy **0.898** (0.878-0.916), sensitivity **0.899** (0.871-0.926), specificity **0.897** (0.871-0.922).
- LARS-ptct: AUC **0.932** (0.915-0.948), accuracy **0.870** (0.850-0.891), sensitivity **0.827** (0.793-0.863), specificity **0.913** (0.889-0.937).

**Interpretation / intended use:** Deep learning accurately distinguishes FDG-PET/CT scans with vs without hypermetabolic tumour sites; potentially useful to **rule out** metabolically active disease (e.g., post-treatment), as basis for automatically generated preliminary reports, or as second reader/decision support. Authors note MIP-based models were not inferior to 3D PET/CT models and are preferable regarding speed, hardware requirements and energy consumption. LARS-avg (87% sensitivity, up to 95% specificity) is proposed as the reasonable second-reader choice that "might assist in shortening reading times".

**Limitations stated by authors:** Weak patient-level labels (no lesion annotations), so no pixel-level tumour localisations or direct tumour volume quantification — could be combined with published lymphoma segmentation models (e.g., Jemaa et al. cascaded 2D/3D CNN); designed for binary classification rather than the four-category Lugano response classification, so granular physician assessment still needed when hypermetabolic sites exist; physiologic uptake (urinary tract, myocardium, bowel — sometimes visible on both sagittal and coronal MIP) drives false positives; transfer to other cancers would increase complexity; **prospective evaluation clearly required**, including impact on reading times, accuracy, diagnostic confidence and incurred risk. Funding: NIH/NCI Cancer Center Support Grant P30 CA008748; Swedish national compute infrastructure (grants 2022-06725, 2018-05973).

## KEY FACTS
- Study: Häggström et al., Lancet Digit Health 2024;6(2):e114-e125, DOI 10.1016/S2589-7500(23)00203-0, PMID 38135556 (online 2023-12-21).
- Model name: LARS (Lymphoma Artificial Reader System); backbone ResNet34; inputs MIP + 3D PET + 3D CT.
- Task: binary classification Deauville 1-3 vs 4-5 in FDG-avid lymphoma; seven model variants.
- Cohort: MSK 16,583 PET/CTs from 5072 patients (2010-01-01 to 2021-01-31); external MUV 1000 PET/CTs from 503 patients.
- Subtypes: Hodgkin lymphoma, DLBCL, follicular lymphoma, mantle cell lymphoma.
- Internal test (3325 PET-CTs / 1012 patients): LARS-avg AUC 0.949, acc 0.890, sens 0.868, spec 0.913; LARS-max AUC 0.949, acc 0.868, sens 0.909, spec 0.826; LARS-ptct AUC 0.939, acc 0.875, sens 0.836, spec 0.915.
- External test (1000 PET-CTs / 503 patients): LARS-avg AUC 0.953, acc 0.907, sens 0.874, spec 0.949; LARS-max AUC 0.952, acc 0.898, sens 0.899, spec 0.897; LARS-ptct AUC 0.932, acc 0.870, sens 0.827, spec 0.913.
- LARS-max sensitivity 90-91% vs 87% for LARS-avg; specificity 83-90% vs 91-95%.
- Context statistic: 33.5% increase in PET scans 2015-2020 (OECD, 21 countries).
- Limitation: weak labels, no lesion localisation or volumetry, binary not 4-category Lugano output; prospective validation required; research prototype, no regulatory clearance described.

## Summary
ResNet34-based LARS classified FDG-PET/CT of 5072 lymphoma patients as Deauville 1-3 vs 4-5 with AUC 0.949-0.953 and 87-91% sensitivity, externally validated on 1000 scans at a second centre.

## Sources
- [primary] https://pmc.ncbi.nlm.nih.gov/articles/PMC10972536 (published: 2023-12-21)
- [primary] https://doi.org/10.1016/S2589-7500(23)00203-0
- [primary] https://pubmed.ncbi.nlm.nih.gov/38135556/ (published: 2023-12-21)
