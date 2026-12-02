# Cascaded 2D/3D CNN fully automated TMTV in GOYA DLBCL (n=1268): PFS HR 1.87 vs 1.38, 17.1% CNS-relapse subgroup

## Metadata
- **Note ID**: `6b42ae`
- **Task ID**: `T5`
- **Tags**: `TMTV`, `DLBCL`, `GOYA`, `quantification`, `cascaded_CNN`, `prognosis`, `CNS_relapse`, `Roche`
- **Quality Score**: 87/100
- **Created**: 2026-11-26T03:24:22

## Content
**Study:** Jemaa S, Paulson JN, Hutchings M, et al. "Full automation of total metabolic tumor volume from FDG-PET/CT in DLBCL for baseline risk assessments." Cancer Imaging 2022;22:39. DOI 10.1186/s40644-022-00476-0. Funded by F. Hoffmann-La Roche Ltd; authors employed by Genentech/Roche.

**Objective:** Replace time-consuming, labor-intensive manual/semi-automatic TMTV delineation with a fully automatic AI tool that extracts FDG-PET imaging metrics in real time upon scan availability and combines them with clinical variables for large-scale DLBCL baseline risk stratification.

**Method — exact named architecture:**
- **Cascaded 2D and 3D convolutional neural networks** for whole-body tumor segmentation and feature extraction (the group's own architecture, published as Jemaa S, Fredrickson J, Carano RAD, Nielsen T, de Crespigny A, Bengtsson T, "Tumor segmentation and feature extraction from whole-body FDG-PET/CT using cascaded 2D and 3D convolutional neural networks," J Digit Imaging 2020;33(4):888-94).
- Automated imaging metrics combined with clinical prognostic variables in Cox models regularized via the glmnet / coxnet regularization path for Cox's proportional hazards model (Simon N, Friedman J, Hastie T, Tibshirani R, J Stat Softw 2011;39(5):1-13); survival analysis in R "survival" package v3.2-7.
- Context: reference to the manually assessed **International Metabolic Prognostic Index (IMPI)** (Mikhaeel NG et al., J Clin Oncol 2022, DOI 10.1200/JCO.21.02063), which adds sensitivity to IPI for high-risk identification in DLBCL.

**Cohort / modality:** Previously untreated de novo DLBCL from the randomized phase III **GOYA trial (NCT01287741)**, baseline 18F-FDG PET/CT: overall **1268 patients** — training set **n = 846**, hold-out set **n = 422**. First-line R-CHOP vs obinutuzumab-containing arms (Vitolo U et al, JCO 2017;35:3529-37; Sehn LH et al, J Hematol Oncol 2020;13:71).

**Quantitative results (explicitly reported):**
- Progression-free survival: hazard ratio **1.87 (95% CI 1.31-2.67)** for the imaging+clinical model versus **1.38 (95% CI 0.98-1.96)** for the clinical-only model; concordance index **C-index 0.59 vs 0.55**.
- Overall survival: hazard ratio **2.16 (95% CI 1.37-3.40)** versus **1.40 (95% CI 0.90-2.17)**; C-index **0.59 vs 0.55**.
- The combined model defined a high-risk population with **35% and 42% increased odds of a 4-year PFS and OS event**, respectively, versus the International Prognostic Index components alone.
- Identified a subpopulation with a **2-year central nervous system (CNS) relapse probability of 17.1%**.

**Background figures cited by the paper:** DLBCL accounts for 30-40% of all non-Hodgkin lymphoma; R-CHOP induces durable responses in up to 70% of patients; 1-year OS only 41.6% in relapsed/refractory patients undergoing autologous stem cell transplantation; primary refractory disease ~20% surviving more than 2 years; CAR-T 2-year OS 61% (second line, transplant candidates) and 1-year OS 49% (transplant-ineligible/later relapse). IPI previously failed to identify patients with 3-year PFS or OS below 50%; NCCN-IPI showed limited improvement.

**Prior presentations:** ASH 61st Annual Meeting (Dec 7-10, 2019) poster "A fully automated measurement of total metabolic tumor burden (TMTV) in diffuse large B-cell lymphoma (DLBCL) and follicular lymphoma"; ASH 62nd Annual Meeting (Dec 5-8, 2020) poster "Automated baseline fluorodeoxyglucose-positron emission tomography imaging and high BCL2 expression provide orthogonal prognostic value in predicting high-risk de novo diffuse large B-cell lymphoma patients".

**Deployment status:** Industry-developed (Genentech/Roche) fully automated pipeline validated retrospectively on a phase III trial dataset; presented as supporting integration of AI-generated imaging metrics into clinical workflows, but no regulatory clearance described.

## KEY FACTS
- Study: Jemaa et al., Cancer Imaging 2022;22:39, DOI 10.1186/s40644-022-00476-0.
- Architecture: cascaded 2D and 3D convolutional neural networks for whole-body FDG-PET/CT tumor segmentation and feature extraction (Jemaa et al., J Digit Imaging 2020;33(4):888-94).
- Cohort: 1268 previously untreated de novo DLBCL patients from phase III GOYA trial (NCT01287741); training n=846, hold-out n=422.
- PFS HR 1.87 (95% CI 1.31-2.67) with imaging+clinical vs 1.38 (95% CI 0.98-1.96) clinical-only; C-index 0.59 vs 0.55.
- OS HR 2.16 (95% CI 1.37-3.40) vs 1.40 (95% CI 0.90-2.17); C-index 0.59 vs 0.55.
- Combined model defined high-risk population with 35% increased odds of a 4-year PFS event and 42% increased odds of a 4-year OS event versus IPI components alone.
- Identified subpopulation with 2-year CNS-relapse probability of 17.1%.
- Reference prognostic indices: IPI, NCCN-IPI, and manually assessed International Metabolic Prognostic Index (IMPI).
- Statistical method: penalized Cox regression (coxnet/glmnet, J Stat Softw 2011;39(5):1-13), R survival package 3.2-7.
- Funded by F. Hoffmann-La Roche Ltd; authored by Genentech/Roche employees; retrospective industry prototype, not regulatorily cleared.

## Summary
A cascaded 2D/3D CNN fully automated TMTV extraction in 1268 GOYA-trial DLBCL patients, adding prognostic value over clinical-only models (PFS HR 1.87 vs 1.38) and flagging a subgroup with 17.1% 2-year CNS relapse probability.

## Sources
- [primary] https://link.springer.com/article/10.1186/s40644-022-00476-0 (published: 2022)
- [primary] https://doi.org/10.1186/s40644-022-00476-0
- [primary] https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9102337
