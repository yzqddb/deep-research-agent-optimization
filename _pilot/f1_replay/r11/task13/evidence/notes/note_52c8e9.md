# HNC PET/CT GTV auto-localisation+segmentation (Retina U-Net vs U-Net): CV DSC 0.74 → external 0.52-0.63 → 0.67-0.76 after site-specific transfer learning

## Metadata
- **Note ID**: `52c8e9`
- **Task ID**: `T5`
- **Tags**: `radiotherapy`, `GTV`, `head_and_neck`, `Retina_U-Net`, `U-Net`, `external_validation`, `transfer_learning`, `HECKTOR`, `domain_shift`, `Dice`
- **Quality Score**: 88/100
- **Created**: 2026-11-26T03:33:22

## Content
## Content
**Study:** "Comparison of deep learning networks for fully automated head and neck tumor delineation on multi-centric PET/CT images", Radiation Oncology 2023, DOI 10.1186/s13014-023-02388-0. Primary study; objective = auto-localisation + segmentation of HNC GTV (union of GTVp + involved nodes GTVn) directly from **entire whole-body FDG-PET/CT** without manual bounding-box selection, and testing cross-institution transferability (a radiotherapy GTV-planning application).

### Architectures / named methods
- **2D Retina U-Net** for tumour localisation cascaded with a **regular (2D) U-Net** for segmentation (two-stage).
- **2D Retina U-Net** and **3D Retina U-Net** as end-to-end joint localisation+segmentation models.
- Multi-task loss with weightings (L_c, L_b, L_s) = (0.1, 0.1, 1.0), which beat equally weighted losses (2D: 0.71 vs 0.69; 3D: 0.71 vs 0.70 CV DSC).
- Adaptive filtering thresholds tuned per model: 2D Retina U-Net best at 0.95 (CV DSC 0.71, HDavg/HD95 3.1/10.9 mm); 3D Retina U-Net best at 0.70 (CV DSC 0.71, HDavg/HD95 2.9/9.8 mm). Localisation confidence threshold 0.6 chosen for robustness.
- Metrics: DSC, HDavg, HD95 computed with Plastimatch; Wilcoxon signed-rank and Friedman + Nemenyi post-hoc tests.

### Cohorts & validation design
- Training: **HECKTOR challenge** delineated FDG-PET/CT, 5-fold cross-validation.
- External testing: **271 delineated PET/CTs from three independent institutions — MAASTRO (Netherlands), CRO (Centro di Riferimento Oncologico di Aviano, Italy), BERLIN (Germany)**; all patients had radiotherapy and/or chemotherapy, FDG-PET and non-contrast-enhanced CT, GTV (GTVp+GTVn) contoured. Label conventions differed across sites (GTVp/GTVn separate in HECKTOR & MAASTRO; combined in CRO; in BERLIN only 12.9% separate, 87.1% single label) — an explicit real-world delineation-style confound.
- Facility-specific transfer learning: 30% train / 20% validation / 50% held-out test per external cohort; baseline weights initialised then fine-tuned (learning rate 1e-3 to 1e-6). GPUs: NVIDIA Quadro RTX 8000 (48 GB) for 2D/3D Retina U-Net, RTX A6000 (48 GB) for regular U-Net.

### Quantified results
- **Localisation:** maximum omnidirectional tumour-centre difference < 6.8 cm on external testing. At threshold 0.6 the lateral / anterior-posterior / superior-inferior centre differences were (3.9, 3.0, 6.6) cm for MAASTRO, (3.8, 2.8, 6.2) cm for CRO, (3.6, 3.5, 6.8) cm for BERLIN; no outlier beyond 7 cm. Validation-set differences always < 4 cm at optimal threshold 0.6.
- **Cross-validation (in-domain):** averaged DSC range **0.71–0.75** across the three baselines; regular U-Net best averaged DSC **0.74**; averaged CV HD95 **8.6 mm (regular U-Net), 10.7 mm (2D Retina U-Net), 9.8 mm (3D Retina U-Net)**; regular U-Net best HDavg/HD95 **2.6/8.5 mm**.
- **Direct external transfer (no adaptation):** **more than a 10% drop in DSC and a 40% increase in HD95**. Regular U-Net DSC **0.60 (MAASTRO), 0.63 (CRO), 0.52 (BERLIN)**; 2D Retina U-Net 0.60 (MAASTRO) and 0.64 (CRO) vs 3D 0.57 and 0.56; BERLIN both Retina U-Nets median DSC < 0.50. Regular U-Net external HDavg/HD95: 3.9/13.4 mm (MAASTRO), 3.6/12.4 mm (CRO).
- **After facility-specific transfer learning:** regular U-Net best for MAASTRO — DSC **0.70**, HDavg/HD95 **2.8/7.8 mm**; for CRO regular U-Net best HDavg/HD95 **2.9/7.2 mm** while 2D Retina U-Net best DSC **0.76**; for BERLIN 2D Retina U-Net best — DSC **0.67**, HDavg/HD95 **3.8/12.4 mm**. Improvements significant (p<0.05) for DSC in all cohorts except regular U-Net in MAASTRO.
- Exemplary cases (regular U-Net baseline → facility-specific): DSC 0.87→0.79? (case A 0.87 best-case baseline; with facility-specific model 0.79/HD 2.5/5.5 mm), average case 0.63 → 0.71 (4.6/17.1 mm), poor case 0.40 → 0.58 (4.4/12.3 mm).
- Statistical ranking: regular U-Net significantly better DSC than both Retina U-Nets; 2D Retina U-Net significantly better than 3D counterpart; 3D Retina U-Net worst for HDavg and HD95.

### Contextual performance benchmark quoted by the paper
U-Net-based approaches achieve DSC **0.71–0.78 for GTVp** and **0.70–0.74 for combined GTVp+GTVn** in prior validated studies/challenges.

### Limitations
High-SUV regions outside the GTV cause false positives/over-sized GTV; low-SUV regions containing GTVn cause false negatives — i.e. predictions are strongly SUV-driven. Inter-institutional delineation-style and labelling heterogeneity degrade transfer. 3D end-to-end models underperform 2D while costing more compute. Baseline models applied directly to real-world external data remain well below in-domain accuracy, so site-specific adaptation is required before clinical use.

## KEY FACTS
- Radiat Oncol 2023 (DOI 10.1186/s13014-023-02388-0) compared three DL pipelines for fully automated HNC GTV (GTVp+GTVn) localisation and segmentation on whole-body FDG-PET/CT: two-stage 2D Retina U-Net + regular U-Net, plus end-to-end 2D and 3D Retina U-Net.
- Training used the HECKTOR challenge dataset with 5-fold cross-validation; external testing used 271 delineated PET/CTs from MAASTRO, CRO and BERLIN.
- In-domain cross-validation DSC was 0.71-0.75 (regular U-Net best at 0.74) with averaged CV HD95 of 8.6 mm (regular U-Net), 10.7 mm (2D Retina U-Net) and 9.8 mm (3D Retina U-Net).
- Direct deployment on external cohorts caused a drop of more than 10% in DSC and a 40% increase in HD95; regular U-Net DSC fell to 0.60 (MAASTRO), 0.63 (CRO) and 0.52 (BERLIN).
- Facility-specific transfer learning restored performance: regular U-Net DSC 0.70 with HDavg/HD95 2.8/7.8 mm at MAASTRO; 2D Retina U-Net DSC 0.76 at CRO (regular U-Net best HDavg/HD95 2.9/7.2 mm); 2D Retina U-Net DSC 0.67 with HDavg/HD95 3.8/12.4 mm at BERLIN.
- Automated tumour localisation from whole-body PET/CT achieved maximum omnidirectional tumour-centre errors below 6.8 cm, specifically (3.9, 3.0, 6.6) cm for MAASTRO, (3.8, 2.8, 6.2) cm for CRO and (3.6, 3.5, 6.8) cm for BERLIN at confidence threshold 0.6.
- Optimal adaptive-filtering thresholds were 0.95 for the 2D Retina U-Net and 0.70 for the 3D Retina U-Net; multi-task loss weighting (0.1, 0.1, 1.0) outperformed equal weighting.
- Prior U-Net literature achieves DSC 0.71-0.78 for GTVp and 0.70-0.74 for combined GTVp+GTVn.
- Failure modes: high-SUV regions outside GTV produce false positives, low-SUV GTVn regions produce false negatives; heterogeneous institutional GTV labelling (only 12.9% of BERLIN patients had GTVp and GTVn labelled separately) limits transferability.

## Summary
Multi-centre HNC PET/CT GTV study: Retina U-Net + U-Net pipelines reach in-domain DSC 0.71-0.74 but drop >10% (to 0.52-0.63) on three external centres, recovering to DSC 0.67-0.76 only after facility-specific transfer learning.

## Sources
- [primary] https://link.springer.com/article/10.1186/s13014-023-02388-0 (published: 2023)
