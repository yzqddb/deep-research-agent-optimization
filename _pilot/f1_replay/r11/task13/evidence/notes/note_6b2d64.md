# FDG-PET/CT radiogenomics for EGFR/KRAS genotyping in NSCLC: AUC 0.82 / 0.83 (Shiri 2020)

## Metadata
- **Note ID**: `6b2d64`
- **Task ID**: `T5`
- **Tags**: `radiogenomics`, `EGFR`, `KRAS`, `NSCLC`, `radiomics`, `machine_learning`, `AUC`
- **Quality Score**: 84/100
- **Created**: 2026-11-26T03:23:06

## Content
## Content
**Study**: Shiri I, Maleki H, Hajianfar G, Abdollahi H, Ashrafinia S, Hatt M, Zaidi H, Oveisi M, Rahmim A. "Next-Generation Radiogenomics Sequencing for Prediction of EGFR and KRAS Mutation Status in NSCLC Patients Using Multimodal Imaging and Machine Learning Algorithms." *Molecular Imaging and Biology* 22:1132–1148 (2020). DOI 10.1007/s11307-020-01487-8. Published online 17 March 2020.

**Objective**: Non-invasive prediction of **EGFR** and **KRAS** mutation status in NSCLC from PET/CT radiomics + machine learning, compared against conventional image-derived metrics (SUVmax, SUVpeak, SULmax, SULpeak, MTV).

**Data / cohort**: From TCIA, **211 NSCLC patients** with PET/CT, CTD and genomic data; 186 had PET images; 175 had CT and contrast-enhanced diagnostic CT (CTD). Final analysis: **150 patients** for EGFR/KRAS prediction from PET; training set **82 patients** (with PET, low-dose CT and CTD); independent validation set **68 patients** common to all three modalities. Exclusions: 36 for available genomic data, 25 from PET and 36 from CT/CTD for image quality, 25 from CT/CTD for missing genomic data. Mutation status by **polymerase chain reaction (PCR)**.

**Method**: Radiomic features from original and preprocessed images (**64-bin discretisation, Laplacian-of-Gaussian (LOG) sigma values, Wavelet**). Feature families enumerated: First-order statistics (19: Energy, Total energy, Entropy, Minimum, 10th percentile, 90th percentile, Maximum, Mean, Median, Interquartile range, Range, MAD, rMAD, RMS, Standard deviation, Skewness, Kurtosis, Uniformity, Variance); GLCM (23 incl. Autocorrelation, Joint average/energy/entropy, Cluster prominence/shade/tendency, Contrast, Correlation, Difference average/entropy/variance, IMC1/IMC2, IDM, IDMN, ID, IDN, Inverse variance, Maximum probability, Sum average/entropy/of squares); GLRLM (16: SRE, LRE, GLN, GLNN, RLN, RLNN, RP, GLV, RV, RE, LGLRE, HGLRE, SRLGLE, SRHGLE, LRLGLE, LRHGLE); GLSZM (16); GLDM (14); Shape/morphological (16: Volume, Surface area, Surface-to-volume ratio, Sphericity, Compactness 1/2, Spherical disproportion, Max 3D diameter, Max 2D diameter slice/column/row, Major/Minor/Least axis, Elongation, Flatness); NGTDM (5: Coarseness, Contrast, Busyness, Complexity, Strength). **Six feature-selection methods** and **12 classifiers**: logistic regression, stochastic gradient descent (SGD), naive Bayes, Gaussian naive Bayes, k-nearest neighbours, C5.0 decision tree, quadratic discriminant analysis (QDA), support vector classifier (SVC), multilayer perceptron, adaptive boost, bagging, random forest. Scikit-learn; R 3.5.1 (pROC, stats). **10-fold cross-validation repeated 20 times**; FDR q-values.

**Quantitative results**:
- Conventional PET metrics: **SUVpeak AUC 0.69 (p = 0.0002)** best for EGFR; for KRAS all poor — **MTV AUC 0.55 (p = 0.0011)**, SUVmax 0.52, SULmax 0.53, SUVpeak 0.52, SULpeak 0.51.
- Univariate radiomics: best EGFR **Short-Run Emphasis (GLRLM) from LOG sigma 1.5 PET, AUC 0.75 (q = 0.003)**; Run Variance (GLRLM) LOG sigma 1 AUC 0.75 (q = 0.016); ~90 significant features, mean AUC 0.67 ± 0.05 (0.52–0.75). CTD: Small Area Emphasis (GLSZM) wavelet LLL AUC 0.75 (q = 0.001); Size Zone Non-Uniformity Normalized LOG sigma 2 AUC 0.75.
- KRAS univariate: 14 significant features, mean AUC 0.67 ± 0.02 (0.53–0.71); best **Large Dependence Low Gray-Level Emphasis (GLDM) LOG sigma 5 CTD, AUC 0.71 (q = 0.00005)**; Minimum (first order) LOG sigma 4/4.5/5 AUC 0.71/0.71/0.70.
- Shape features: PET Surface Volume Ratio AUC 0.60 (q 0.28) for EGFR; CT Flatness AUC 0.67 (q 0.11) for KRAS — not significant.
- **Multivariate ML: EGFR AUC 0.82** (LOG-preprocessed PET sigma 3 + variance threshold (VT) selector + SGD classifier, q = 4.86E-05); **KRAS AUC 0.83** (CT sigma 3.5 + select-model (SM) selector + SGD classifier, q = 2.81E-09).
- Conclusion: radiomics + ML outperformed conventional image-derived metrics for both mutations.

**Deployment status**: Retrospective research prototype using public TCIA data; cross-validation + one independent validation cohort; no prospective trial, no regulatory clearance, not integrated into clinical molecular testing workflow.

**Limitations noted by authors**: mutation profiling captures only limited tumour heterogeneity, has low repeatability, is invasive; radiomics pipeline complexity; many exclusions for image quality.

## NAMES MENTIONED
EGFR
KRAS
NSCLC
Shiri et al. 2020, Molecular Imaging and Biology
TCIA (The Cancer Imaging Archive)
PCR (polymerase chain reaction)
Laplacian-of-Gaussian (LOG)
Wavelet
GLCM, GLRLM, GLSZM, GLDM, NGTDM
Stochastic gradient descent (SGD)
Variance threshold (VT) feature selector
Select model (SM) feature selector
Random forest, adaptive boost, bagging, SVC, QDA, C5.0, MLP, k-nearest neighbours, naive Bayes, Gaussian naive Bayes, logistic regression
Scikit-learn, R pROC
SUVmax, SUVpeak, SULmax, SULpeak, MTV

## KEY FACTS
- Shiri et al. (Mol Imaging Biol 22:1132-1148, 2020) predicted EGFR and KRAS mutation status in NSCLC from PET/CT radiomics with machine learning.
- The cohort began with 211 NSCLC patients from TCIA and ended with 150 patients analysed, 82 for training and 68 in an independent validation set.
- Mutation status ground truth was determined by polymerase chain reaction.
- Twelve classifiers and six feature-selection methods were evaluated with 10-fold cross-validation repeated 20 times.
- Conventional PET metrics peaked at SUVpeak AUC 0.69 (p = 0.0002) for EGFR prediction.
- For KRAS, conventional metrics were weak: MTV AUC 0.55, SUVmax 0.52, SULmax 0.53, SUVpeak 0.52 and SULpeak 0.51.
- The best univariate EGFR radiomic feature was Short-Run Emphasis of GLRLM from LOG sigma 1.5 PET with AUC 0.75 (q = 0.003).
- The best univariate KRAS feature was Large Dependence Low Gray-Level Emphasis of GLDM from LOG sigma 5 CTD with AUC 0.71 (q = 0.00005).
- Multivariate machine learning raised EGFR prediction to AUC 0.82 using LOG sigma 3 PET with a variance-threshold selector and an SGD classifier (q = 4.86E-05).
- Multivariate machine learning raised KRAS prediction to AUC 0.83 using CT sigma 3.5 with a select-model feature selector and an SGD classifier (q = 2.81E-09).
- Roughly 90 features correlated significantly with EGFR status (mean AUC 0.67 ± 0.05) and 14 with KRAS status (mean AUC 0.67 ± 0.02).
- Shape features alone were non-significant, with PET Surface Volume Ratio AUC 0.60 for EGFR and CT Flatness AUC 0.67 for KRAS.
- This is a retrospective research prototype on public data, not a clinically deployed genotyping tool.

## Summary
PET/CT radiomics plus SGD machine learning reached AUC 0.82 for EGFR and 0.83 for KRAS mutation status in 150 NSCLC patients, clearly exceeding conventional SUVpeak (0.69) and MTV (0.55).

## Sources
- [primary] https://www.hug.ch/sites/interhug/files/structures/pinlab/documents/mib2020.pdf
- [primary] https://doi.org/10.1007/s11307-020-01487-8
