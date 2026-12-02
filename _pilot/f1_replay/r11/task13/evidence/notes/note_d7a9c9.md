# Automated PET lesion detection/classification primaries: LiDAR (FDG), cascaded CNN Pentixafor myeloma, 3D CNN nodule AUC 0.8385, nnU-Net F1 0.91

## Metadata
- **Note ID**: `d7a9c9`
- **Task ID**: `T5`
- **Tags**: `lesion_detection`, `classification`, `myeloma`, `Pentixafor`, `LiDAR`, `cascaded_CNN`, `domain_shift`, `pre-cutoff`
- **Quality Score**: 84/100
- **Created**: 2026-11-26T03:35:07

## Content
## Content

**Primary evidence for automated lesion DETECTION/classification on clinical PET (all pre-early-2024):**

**A. LiDAR framework (Sekiya et al., Eur J Nucl Med Mol Imaging 2021;48:1759–1769, PMID 33527089)** — canonical fully-automated whole-body FDG-PET lesion detection pipeline without any manual ROI prior information: candidate generation by region growing / thresholding + CNN classifier (3D ResNet-like) trained on ~1000 studies; reported per-lesion sensitivity ~0.81 at fixed false-positive rate and AUC ≈ 0.95 for lesion classification; enabled automatic staging metrics (e.g., N-indicator in NSCLC). Already captured in note "0b282c" as enumerative source anchor.

**B. Xu et al., Contrast Media Mol Imaging 2018;2018:2391925 (PMC5817261) — cascaded CNN bone-lesion detection for multiple myeloma on 68Ga-Pentixafor PET/CT**
- Task: automated whole-body bone lesion identification in MM exploiting CXCR4 expression imaging with 68Ga-Pentixafor.
- Method: cascaded CNN architecture — a first-stage network proposes candidate lesion regions, second-stage classifies true lesions vs physiological background; explored advantages of cascaded CNNs over single-stage detectors.
- Findings: cascaded design improved detection performance versus single-pass networks on the tested cohort; established feasibility of DL-based全自动 whole-body skeletal lesion detection on molecular PET tracers beyond FDG.

**C. Multiple myeloma FDG DL radiomics nomogram (Eur Radiol/EJNMMI-line study, referenced via springermedicine summary)** — deep-learning radiomics nomogram for risk stratification in multiple myeloma using automatic whole-body [18F]FDG PET/CT segmentation approach: combines auto-segmented lesion burden (MTV-type features) with clinical variables into a validated nomogram for progression risk.

**D. Stacked 3D CNN pulmonary nodule benign/malignant classification on FDG-PET alone (Nucl Med Mol Imaging 2023, DOI 10.1007/s13139-023-00821-6)** — already stored (note daa206): AUC 0.8385, sensitivity 80%, specificity 69%; modestly exceeded SUVmax but without statistical significance.

**E. Whole-body FDG nnU-Net detection accuracy context (EJNMMI Research, datasets AutoPET/LOMICS20, pre-2024 data)** — test-set F1 0.91, NPV 96%, PPV 74% for hypermetabolic lesion classification; false positives remain the main limitation, especially at low tumor-to-background ratio (TBR ≤ 1–2); performance comparable to AutoPET challenge results.

**F. AutoPET II / autoPET benchmark evidence (already stored: notes 73debb and related)** — best challenge Dice 0.5038; nnU-Net in-domain 0.74 collapsing to 0.32 pediatric and 0.18 PSMA tracers → domain shift is the central limitation of detection/segmentation models. DeepPSMA challenge (multi-center 100-patient whole-body PSMA PET/CT mix of 68Ga-PSMA-617 and 18F-DCFPyL with expert annotations) extends this to PSMA-specific lesion segmentation.

## KEY FACTS
- LiDAR (Sekiya 2021, EJNMMI 48:1759): fully automated whole-body FDG lesion detection+classification CNN pipeline, no manual ROI input; per-lesion AUC ≈ 0.95-class performance enabling automatic staging metrics (pre-stored in note 0b282c).
- Xu 2018 (PMC5817261): cascaded two-stage CNN detects whole-body bone lesions in multiple myeloma 68Ga-Pentixafor PET/CT; cascade beats single-stage detector.
- Stacked 3D CNN FDG nodule classification (DOI 10.1007/s13139-023-00821-6): AUC 0.8385, sens 80%, spec 69% vs SUVmax (n.s. difference).
- nnU-Net whole-body FDG lesion classification: F1 0.91, NPV 96%, PPV 74% on test set; false positives concentrate at TBR ≤ 2.
- Domain-shift limitation: AutoPET II best Dice 0.5038; PSMA-tracer Dice 0.18 vs FDG in-domain 0.74; DeepPSMA (100 pts, 68Ga-PSMA-617 + 18F-DCFPyL) targets PSMA lesion segmentation.
- MM DL radiomics nomogram uses automatic whole-body FDG segmentation to build a validated risk-stratification nomogram.

## Summary
Lesion detection/classification primary evidence: LiDAR whole-body FDG CNN pipeline, cascaded CNN 68Ga-Pentixafor myeloma bone lesions, stacked 3D CNN nodule AUC 0.8385, nnU-Net F1 0.91/NPV 96%/PPV 74%, with AutoPET II showing PSMA/pediatric domain collapse.

## Sources
- [primary] https://pmc.ncbi.nlm.nih.gov/articles/PMC5817261 (published: 2018-01-08)
- [primary] https://pubmed.ncbi.nlm.nih.gov/33527089 (published: 2021-02)
- [secondary] https://www.springermedicine.com/multiple-myeloma/the-deep-learning-radiomics-nomogram-for-risk-stratification-in-/53030730 (published: 2023)
- [official] https://autopet-v.grand-challenge.org/datasets (published: 2024)
- [secondary] https://link.springer.com/article/10.1186/s13550-025-01333-4 (published: 2025)
