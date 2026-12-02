# PET/CT radiomics AI in NSCLC — enumerated per-study metrics (Front Oncol 2023 review of 39 studies)

## Metadata
- **Note ID**: `6e4c3a`
- **Task ID**: `T5`
- **Tags**: `radiomics`, `radiogenomics`, `NSCLC`, `review`, `enumerative-source`, `AUC`, `prognosis`, `pre-cutoff`
- **Quality Score**: 90/100
- **Created**: 2026-11-26T03:32:32

## Content
## Content
**Source (primary, enumerative review):** "The role of artificial intelligence based on PET/CT radiomics in NSCLC: Disease management, opportunities, and challenges", Frontiers in Oncology 2023, DOI 10.3389/fonc.2023.1133164. Search of PubMed 2012–2022; 127 articles screened, **39 included**. Taxonomy by purpose: cancer detection (n=8), histology and stage (n=11), metastases (n=6), genotype (n=6), treatment outcome and survival (n=8).

### Objective of the application class
Non-invasive, whole-tumour phenotyping from pre-treatment 18F-FDG PET/CT to support diagnosis, staging, subtype/genotype assignment, therapy-response prediction and prognosis — i.e. decision support across the NSCLC disease-management pathway. Radiomics pipeline as defined verbatim: (i) identify clinical question/target cohort, (ii) determine imaging mode, (iii) standardise acquisition/reconstruction, (iv) segment tumour/define ROI, (v) extract and select features, (vi) build ML models, (vii) train and validate. IBSI standardised **169 radiomics features**.

### Quantified effects — Table 1 (detection / benign-vs-malignant / uptake classification)
- Zhao et al. 2015, single-centre retrospective, dataset 219, 6 features, **SVM**, ten-fold CV, no external test → **sensitivity 0.956**.
- Scott et al. 2019, single-centre retrospective, 125, 6 features, **ANNs**, split sample (40), no external → **AUC 0.98**.
- Chen et al. 2017, single-centre retrospective, 85, 5 features, **SVM**, five-fold CV, no external → **AUC 0.91**.
- Lovinfosse et al. 2022 (distinction of lymphoma from sarcoidosis), single-centre retrospective, 42, 08 features, **ML (RF, SVM, naive Bayes, logistic regression)**, five-fold CV, no external → **RF model AUC 0.94** (cancer vs sarcoidosis); text also reports Hodgkin vs DLBCL **AUC 0.95**.
- Sibille et al. 2020 (localisation and uptake classification of lung cancer and lymphoma), single-centre retrospective, 629, 5 features, **CNN**, split sample, no external → **AUC 0.988**; addition of atlas information gave the best combination at **AUC 0.99**, superior to PET/CT maximum-intensity-projection combination (P<0.001).
- Zhang et al. 2019 (benign vs malignant lung lesions), single-centre retrospective, 135, 17 features, **SVM**, five-fold CV, no external → **AUC 0.887**; SurfaceVolumeRatio (CT) plus SUVpeak (PET) significant; SurfaceVolumeRatio uniquely separated granulomatous lesions from inflammatory pseudotumour.

### Quantified effects — Table 2 (histology and staging)
- Han et al. 2021, 141 patients, 688 features extracted per ROI with top 50 selected per feature-selection method, 10 ML classifiers + 1 DL classifier (**VGG16** transfer learning), ten-fold CV, no external → **VGG16 AUC 0.903, accuracy 0.841**; LDA and SVM each **AUC 0.863** when combined with L2,1NR feature selection; DL outperformed all traditional ML.
- Zhou et al. 2021, 769 (dataset entry), unknown feature count, 9 ML classifiers + five feature-selection methods, ten-fold CV → **GBDT-GBDT AUC 0.897**, **GBDT-RF AUC 0.839**; GBDT optimal for PET dataset, RF for CT dataset.
- Zhao et al. 2022, 120, 13 features (Boruta algorithm: 2 clinical = sex, smoking history; 2 laboratory = CEA, SCCA; 9 PET/CT radiomic), 10 ML algorithms, split sample → **SVM AUC 0.876**, **RF AUC 0.863**.
- Hyun et al. 2019, 396, 44 features, 5 ML algorithms, random sampling → **logistic regression AUC 0.859**.
- Kirienko et al. 2018 (staging), 472, unknown features, **CNN**, five-fold CV → **AUC 0.68, accuracy 0.69**.
- Kasinathan et al. 2022, 94, **Cloud-LTDSC (Cloud-based Lung Tumor Detector and Stage Classifier)**, ten-fold CV → **accuracy 0.97** (text: average classification accuracy 99.1% and average accuracy 98.6%).
- Separate CNN work distinguishing T1–T2 from T3–T4 on PET/CT: **69% accuracy, 70% recall, 67% specificity** in test set.

### Quantified effects — Table 3 (genotype / radiogenomics)
- Liu et al. (EGFR), 148, 10 features, **XgBoost**, three-fold CV, no external → general EGFR mutation **AUC 0.87**; **E19 del AUC 0.77**; **E21 mis AUC 0.92**.
- EGFR study, 50, 14 features, **LASSO/logistic regression (LR)**, leave-one-out CV (LOOCV), no external → **AUC 0.87**.
- Multi-centre EGFR **small-residual-convolutional-network (SResNet)** deep learning score (DLS), 256 deeply learned features, split sample, WITH external test → **AUC 0.81** in external test cohort.
- PD-L1 DLS (same SResNet family), 69, 256 deeply learned features, split sample, external test → **AUC ≥ 0.82** across training, validation and two external test cohorts.
- ALK status (Chang et al.), 221 + 399 (training + external), multivariate regression, split sample, external test → **AUC 0.932**; age and pleural effusion were independent predictors; PET/CT–clinical combined model best.
- Immune-microenvironment phenotype prediction, 52, 62 features, 25 features selected, **LASSO**, 100-folds LGOCV → **AUC 0.88**.
- Mu et al.: PD-L1 expression surrogate from PET/CT radiomics; identified hypoxia as the biological driver behind the deep-learning signal.

### Quantified effects — Table 4 (treatment outcome and survival)
- Yoo/You et al. 2022 (pathological response to neoadjuvant concurrent chemoradiotherapy, stage III NSCLC), 43, 30 features, **random forest (RF)**, ten-fold CV, no external → **accuracy 0.934 (93.4%)**, significantly higher than PET parameters and physician reporting (p<0.05).
- Dissaux et al. 2020 (local control after SBRT), multi-centre retrospective, 87, 2 features (one PET + one CT), multivariate regression, split sample, WITH external testing → **sensitivity 1.0 (100%), specificity 0.96 (96%)**; used **ComBat harmonisation** to coordinate features across different acquisition/reconstruction parameters.
- Park et al. 2020 (response to immunotherapy), multi-centre retrospective, 152, deeply learned features, **3D CNN**, ten-fold CV, external test → **Spearman rho −0.54**.
- Hindocha et al. 2022, multi-centre retrospective, 657, 34 features, **10 ML algorithms**, ten-fold CV, external test → **RFS AUC 0.681, recurrence AUC 0.722, OS AUC 0.717**.
- Ahh et al. 2019 (recurrence risk), single-centre, 93, 35 features, 5 ML algorithms, split sample, no external → **RF AUC 0.956, accuracy 0.901**.
- Huang et al. 2022 (progression and OS), multi-centre, 116, 81 features, **CNN + RF**, split sample, no external → **progression AUC 0.876, accuracy 0.790; OS C-index 0.737**.
- Metastasis / second primary vs metastasis: Wallis et al. used a **U-Net** to auto-identify candidate regions on PET/CT plus a **3D CNN** to classify regional lymph nodes, with transfer-learning fine-tuning preserving performance across different scanners. D'Arnese et al. **LuCIFEx** — fully automated three-stage pipeline that segments lesions on PET/CT without manual annotation and classifies with RF → accuracy **92.3 ± 1.9%** distinguishing primary NSCLC from lung metastases. Yin et al. developed an SVM LNM classifier converting the optimal feature SURblood into scoring rules.

### Limitations stated by the review
- Wide heterogeneity across studies in patient sources, evaluation criteria and radiomics workflow; most datasets single-centre, retrospective, small; frequent lack of independent testing and clinically relevant comparators (assessed against **TRIPOD**); reporting guidelines **DECIDE-AI** recommended for early small-scale clinical evaluation.
- Feature repeatability threatened by scanner type, scan time, respiratory motion, reconstruction algorithm, voxel size. BSREM vs OSEM: AI performed significantly better on BSREM-reconstructed images (Schwyzer et al.). Image noise/blur reduced discrimination performance of all texture features (Veenland et al.).
- Many features depend on the segmentation method; manual segmentation is time-consuming with inter-/intra-observer variability; Bi et al. proposed a recurrent fusion network (RFN) for automatic PET/CT tumour segmentation to stabilise feature learning.
- Deep learning outperforms classical ML for segmentation/big data but is a "black box" with no universally accepted trust/interpretability test. Very few PET/CT radiomics AI models have entered clinical use.

## KEY FACTS
- Front Oncol 2023 (DOI 10.3389/fonc.2023.1133164) reviewed 39 PET/CT radiomics AI studies in NSCLC published 2012–2022 (from 127 screened): detection n=8, histology/stage n=11, metastases n=6, genotype n=6, treatment outcome/survival n=8.
- IBSI standardised 169 radiomics features for cross-software verification and calibration.
- Detection accuracies reported: Zhao 2015 SVM sensitivity 0.956 (219 pts, 6 features); Scott 2019 ANNs AUC 0.98 (125 pts); Chen 2017 SVM AUC 0.91 (85 pts); Zhang 2019 SVM AUC 0.887 (135 pts, 17 features).
- Lovinfosse 2022 RF model AUC 0.94 for cancer vs sarcoidosis and AUC 0.95 for Hodgkin vs DLBCL on FDG PET/CT radiomics (42 patients).
- Sibille 2020 CNN AUC 0.988 for uptake classification (629 patients); atlas information gave the best feature combination at AUC 0.99 versus PET/CT MIP (P<0.001).
- Histology subtype: VGG16 transfer-learning AUC 0.903 / accuracy 0.841 (Han 2021, 141 patients, 688 features, top 50 selected); LDA AUC 0.863 and SVM AUC 0.863 with L2,1NR selection; GBDT-GBDT AUC 0.897 (Zhou 2021); SVM AUC 0.876 (Zhao 2022, 120 patients, 13 Boruta features); logistic regression AUC 0.859 (Hyun 2019, 396 patients, 44 features).
- Staging: Kirienko 2018 CNN AUC 0.68 / accuracy 0.69 (472 patients); Kasinathan 2022 Cloud-LTDSCT accuracy 0.97 (94 patients); separate CNN T1-T2 vs T3-T4 69% accuracy, 70% recall, 67% specificity.
- Radiogenomics: XgBoost EGFR AUC 0.87 with E19 del AUC 0.77 and E21 mis AUC 0.92 (Liu, 148 patients, 10 features); SResNet deep learning score EGFR AUC 0.81 in external test cohort (256 deeply learned features); PD-L1 DLS AUC >= 0.82 in training, validation and two external test cohorts; ALK PET/CT-clinical model AUC 0.932 (Chang, 221 training + 399 external); immune-phenotype LASSO model AUC 0.88.
- Treatment outcome: RF model accuracy 93.4% for pathological complete response after neoadjuvant CCRT (Yoo/You 2022, 43 patients, 30 features), significantly above PET parameters and physician reporting (p<0.05).
- Dissaux 2020 multicentre post-SBRT local-control model using ComBat harmonisation reached sensitivity 100% and specificity 96% with only two features (one PET, one CT) and external testing.
- Park 2020 3D CNN deeply learned features for immunotherapy response: Spearman rho -0.54 (152 patients, multicentre).
- Survival: Hindocha 2022 RFS AUC 0.681, recurrence AUC 0.722, OS AUC 0.717 (657 patients, 34 features, 10 ML algorithms, external tested); Ahh 2019 RF recurrence AUC 0.956 accuracy 0.901 (93 patients); Huang 2022 progression AUC 0.876 accuracy 0.790 and OS C-index 0.737 (116 patients, 81 features, CNN+RF).
- LuCIFEx (D'Arnese) fully automated segmentation + RF distinguished primary NSCLC from lung metastases with accuracy 92.3 +/- 1.9%; Wallis used U-Net region proposal plus 3D CNN for nodal staging with transfer learning across scanners.
- Review limitations: single-centre small retrospective datasets, missing independent test sets, TRIPOD/DECIDE-AI underused, feature instability to scanner/reconstruction (BSREM better than OSEM)/noise/voxel size/segmentation method, DL black-box interpretability, almost no clinical deployment.

## Summary
Enumerative 2023 review of 39 PET/CT radiomics AI studies in NSCLC tabulating named models (SVM, RF, VGG16, SResNet DLS, CNN, LASSO, XgBoost) with exact AUC/accuracy/sensitivity values for detection, histology, staging, genotyping and survival.

## Sources
- [primary] https://www.frontiersin.org/journals/oncology/articles/10.3389/fonc.2023.1133164/full (published: 2023)
