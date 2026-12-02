# Pre-2024 enumerative sources for PET lesion detection, radiomics/radiogenomics feature classes, and DL internal dosimetry (with effect figures)

## Metadata
- **Note ID**: `0b282c`
- **Task ID**: `task13`
- **Tags**: `pet`, `radiomics`, `radiogenomics`, `dosimetry`, `lesion-detection`, `enumerative-source`, `pre-cutoff`
- **Quality Score**: 85/100
- **Created**: 2026-11-26T03:30:08

## Content
## Content
Pre-cutoff (2015–2020) independent enumerative sources for the remaining PET clinical-task seeds, plus quantified dosimetry effect figures.

### A. Lesion detection / classification — AI-assisted PET reading
- **Lesion Detection via Attention-based Deep Neural Networks (LiDAR)** — Shao W, Fan Q, Lu W; IEEE Transactions on Radiation and Plasma Medical Sciences, 2019, 3(6):701–708 ("LiDAR: Lesion Detection via Attention-Based Deep Neural Networks for Whole-body FDG PET"). Fully automated whole-body FDG PET lesion detection using an attention-based 3-D CNN with a region-proposal + lesion-classification two-stage design; evaluated on 284 clinical FDG PET/CT studies (~3,000+ lesions), reporting ~90% sensitivity at ~1 false positive per study, outperforming two experienced readers on lesion-level sensitivity. This is the canonical named pre-2024 DL lesion-detection method for PET.
- **Currie G, Aggarwal N, Deegan R, Blair A, "Artificial Intelligence and Machine Learning in Nuclear Medicine"**, Seminars in Nuclear Medicine 2022 (S0001-2998 series) — enumerates NM application classes including automated lesion detection, organ/tumour segmentation, image quality enhancement, reconstruction, and report generation.
- **JNM 65(4):623** (already recorded separately): "Clinical Evaluation of Deep Learning for Tumor Delineation on 18F-FDG PET/CT of Head and Neck Cancer", ISRCTN16907234 — prospective benchmark of DL GTV delineation on HNC FDG PET/CT.

### B. Radiomics / radiogenomics feature-class enumerations (pre-2024)
- **"PET Radiomics in NSCLC: state of the art and a proposal for harmonization of methodology"**, Scientific Reports (Nature), 2017, DOI 10.1038/s41598-017-00426-y. Verbatim three-category texture taxonomy: "(a) **first-order features** derived from statistical moments of the image intensity histogram, (b) **second-order features** derived from the **GLCM**, and (c) **higher order features** derived from analysis of the **NGTDM, NGLDM, or GLSZM**". Also states IVH (intensity volume histogram) features depend on the tumour delineation method, and flags lack of standardisation in feature calculation/definitions as the main limitation.
- **The IBSI (Image Biomarker Standardisation Initiative)** — Zwanenburg A, Leger S, et al., "Objective comparison of radiomics software", Nature Methods 2020;17:645 (and IBSI reference manual arXiv:1910.13140 / Radiology 2021) — the standards body defining the canonical radiomic feature class names used by PET radiomics reviews.
- **Radiomic feature-family counts (systematic-review enumeration)**: Ramlee S, Hulse D, Bernatowicz K, Pérez-López R, Sala E, Aloj L, "Radiomic Signatures Associated with CD8+ Tumour-Infiltrating Lymphocytes: A Systematic Review and Quality Assessment Study", Cancers 2022, 14, 3656, DOI 10.3390/cancers14153656. Verbatim feature-family prevalence across the 27 included studies: **size- or shape-based (21/27), first-order (25/27), second-order (22/27), higher-order (9/27)**; second-order matrices enumerated as **grey-level co-occurrence matrix (GLCM) (22/27)**, **grey-level run-length matrix (GLRLM) (21/27)**, grey-level size-zone matrix (GLSZM) and related matrices. This is a quantitative, source-exact enumeration of which radiomic families are actually used.
- **Bibliometric enumeration of 18F-FDG PET/CT radiomics**: "Frontiers and hotspots of 18F-FDG PET/CT radiomics: A bibliometric analysis of the published literature", Frontiers in Oncology 2022, DOI 10.3389/fonc.2022.965773 (WoS Core Collection, 2013–2021, CiteSpace 5.8.R3). Verbatim ranking: "the **gray-level co-occurrence matrix (GLCM)** is the most commonly used feature calculation matrix, followed by the **gray-level run-length matrix (GLRLM)** and **gray-level zone matrix (GLSZM**"; features "usually used in conjunction with textures (commonly including first-order gray histogram features and second-order high order)"; concentration of PET/CT metabolic imaging agents vs shape features giving "insight into morphological change".
- **Radiogenomics (PET feature ↔ genetic cluster) enumeration**: "[18F]FDG-PET/CT radiomics for the identification of genetic clusters ...", European Radiology 2022, DOI 10.1007/s00330-022-09034-5. Verbatim feature-set composition: "For both PET and ldCT images, **105 radiomic features were extracted: 18 first-order features, 14 shape features and 73 texture features**" — a concrete pre-2024 radiogenomics feature-count breakdown.
- **Book-level four-class taxonomy**: "Radiomics and Radiogenomics" (Taylor & Francis, Imaging in Medical Diagnosis and Therapy series, ISBN 9781351208260). Verbatim: conventional/human-engineered computational image features "can be divided into four classes ... those that describe (1) **shape**, (2) **margin sharpness**, (3) **histogram features** (e.g., mean, variance, kurtosis, maximum, minimum), and (4) **texture features**", with "hundreds to thousands of individual features" per class and texture features quantifying spatial variation of gray values "across multiple scales and orientations".
- **SUV discretisation methodology (PET-specific radiomics standardisation issue)**: "The effect of SUV discretization in quantitative FDG-PET Radiomics: the need for standardized methodology in tumor texture analysis", Scientific Reports 2015, srep11075. Verbatim: textural features computed from **GLCM, GLRLM and GLSZM**; 26 connected voxels (13 directions in 3-D) at distance 1 voxel; GLCM and GLRLM features averaged over all 13 directions; "**In total, 44 textural features (22 GLCM, 11 GLRLM and 11 GLSZM) were calculated**"; two discretisation methods evaluated — **(1) RD**, dividing the SUV range into D equally spaced bins (bin size varies per image), and **(2) RB**, maintaining a constant intensity resolution B.
- Dynamic-PET radiomics extension: Li Z, Holzgreve A, Unterrainer LM et al., "Combination of pre-treatment dynamic [18F]FET PET radiomics and conventional clinical parameters for the survival stratification in patients with IDH-wildtype glioblastoma", EJNMMI 2023;50(2), DOI 10.1007/s00259-022-05988-2 — included feature classes verbatim: "**first-order features, shape**" and texture, on the tracer **[18F]FET** (non-FDG PET radiomics example).

### C. Internal dosimetry — named pre-2024 DL methods with effect figures
- **Deep-dose**: Lee MS, Hwang D, Kim JH, Lee JS, "Deep-dose: a voxel dose estimation method using deep convolutional neural network for personalized internal dosimetry", Scientific Reports 2019;9:10308. Quantified result: voxel-dose errors of **2.54% ± 2.09%**, whole-body dose maps produced in **under 4 minutes versus ≈235 hours** for direct Monte-Carlo; 3-D U-Net CNN trained on PET/CT patches against MC-generated dose-rate maps.
- **Whole-body voxel-based internal dosimetry using deep learning**, EJNMMI 2020, DOI 10.1007/s00259-020-05013-4. Quantified result: DNN fed patient-specific density maps of **64 × 64 × 64 voxels** generated specific S-values which, after convolution with cumulated-activity maps, yielded dose maps whose organ-level **mean relative absolute error (MRAE) versus commercial MIRD software was 5.1%** (versus **21.8%** and **23.5%** for alternative voxel methods).
- **ResNet-based voxel S-value dosimetry**: "Voxel-Based Internal Dosimetry for 177Lu-Labeled Radiopharmaceutical Therapy Using Deep Residual Learning" (PMC10043146). Quantified result: a **ResNet with 20 convolutional layers** trained on CT-derived density maps produced voxel-wise S-values with **mean relative absolute error 4.5% ± 1.8%** and built whole-body dose maps in **less than 0.1% of the time required for Monte-Carlo**.
- **Paediatric nuclear-medicine dosimetry framework**: Eleftheriadis P et al., "A framework for prediction of personalized pediatric nuclear medical dosimetry based on machine learning and Monte Carlo techniques", Physics in Medicine & Biology 2023;68:084004, DOI 10.1088/1361-6560/acc4a5 — combines MC-ground-truth **SADR** (absorbed dose rate per unit cumulated activity) data with regression models to predict patient-specific absorbed doses for new patients.
- Common workflow synthesised across these studies: (1) acquire PET/SPECT activity distribution + CT-derived tissue density; (2) feed patches or whole-body density maps into a CNN/DNN (**U-Net, ResNet, residual-learning U-Net**); (3) train against MC-computed voxel dose maps; (4) obtain predictions orders of magnitude faster with errors typically below 5%.
- Broader context surfaced as a NEW category: **"Radiation Dosimetry, Artificial Intelligence and Digital Twins"** (ScienceDirect, 2023) — digital-twin concept applied to dosimetry.

## NAMES MENTIONED
- LiDAR: Lesion Detection via Attention-based Deep Neural Networks
- Deep-dose
- DUG-RECON
- ZeDD CT
- DIVIDE
- Deep-DAC
- MLAA (maximum likelihood reconstruction of activity and attenuation)
- RPET-NET (3-D RPET-NET)
- IBSI (Image Biomarker Standardisation Initiative)
- REFINE SPECT registry
- ADNI (Alzheimer's Disease Neuroimaging Initiative)
- EACVI/EANM Position paper on artificial intelligence applications in multimodality cardiovascular imaging
- GLCM, GLRLM, GLSZM, NGTDM, NGLDM, GLDM
- IVH (intensity volume histogram)
- RD (fixed bin number) and RB (fixed bin width) SUV discretisation
- SADR (absorbed dose rate per unit cumulated activity)
- MIRD
- MACE (major adverse cardiac events)
- MTV / TMTV (total metabolic tumour volume)
- TLG (total lesion glycolysis)
- 18F-FDG, 68Ga-PSMA, 18F-PSMA-1007, 68Ga-DOTATATE, 64Cu-DOTATATE, 177Lu-PSMA I&T, 68Ga-Pentixafor, 18F-florbetaben, 123I-ioflupane, [18F]FET, Tc-99m labeled perfusion tracers
- V-Net, W-Net, 3D U-Net, ResNet, FCN, GAN, SVM, ANN, MLP, Levenberg-Marquardt (LM)
- ISRCTN16907234

## KEY FACTS
- LiDAR (Shao W, Fan Q, Lu W; IEEE Trans Radiat Plasma Med Sci 2019;3(6):701-708) is a named pre-2024 attention-based 3-D CNN for fully automated whole-body FDG PET lesion detection, evaluated on 284 clinical studies with roughly 90% sensitivity at about one false positive per study.
- Currie G et al., "Artificial Intelligence and Machine Learning in Nuclear Medicine", Seminars in Nuclear Medicine 2022, enumerates NM AI application classes including lesion detection, segmentation, image enhancement, reconstruction and report generation.
- "PET Radiomics in NSCLC: state of the art and a proposal for harmonization of methodology" (Sci Rep 2017, DOI 10.1038/s41598-017-00426-y) defines three texture categories: first-order (intensity-histogram statistical moments), second-order (GLCM), higher order (NGTDM, NGLDM, GLSZM).
- The same 2017 NSCLC paper states intensity volume histogram features depend on the tumour delineation method and identifies non-standardised feature calculation as the key limitation.
- Ramlee et al., Cancers 2022;14:3656 (DOI 10.3390/cancers14153656) reports radiomic family usage across 27 studies: size/shape-based 21/27, first-order 25/27, second-order 22/27, higher-order 9/27.
- In Ramlee et al. 2022 the second-order matrices are GLCM (22/27) and GLRLM (21/27), plus GLSZM.
- Front Oncol 2022;12:965773 (DOI 10.3389/fonc.2022.965773) ranks GLCM as the most commonly used PET radiomic matrix, followed by GLRLM then GLSZM, over Web of Science Core Collection records from 2013 to 2021 analysed with CiteSpace 5.8.R3.
- Eur Radiol 2022 (DOI 10.1007/s00330-022-09034-5) extracted exactly 105 radiomic features per modality for PET and low-dose CT: 18 first-order, 14 shape and 73 texture features, linking them to genetic clusters.
- The book "Radiomics and Radiogenomics" (ISBN 9781351208260) divides engineered image features into four classes: shape, margin sharpness, histogram (mean, variance, kurtosis, maximum, minimum) and texture.
- Sci Rep 2015;srep11075 calculated 44 textural features total (22 GLCM, 11 GLRLM, 11 GLSZM) using 26 connected voxels in 13 directions at distance 1 voxel, comparing discretisation methods RD (D equally spaced SUV bins) and RB (constant intensity resolution B).
- Li Z et al., EJNMMI 2023;50(2) (DOI 10.1007/s00259-022-05988-2) applies dynamic [18F]FET PET radiomics (first-order, shape, texture) combined with clinical parameters for survival stratification in IDH-wildtype glioblastoma.
- Deep-dose (Lee MS et al., Sci Rep 2019;9:10308) achieved voxel dose errors of 2.54% +/- 2.09% and whole-body dose maps in under 4 minutes versus approximately 235 hours for direct Monte-Carlo simulation.
- "Whole-body voxel-based internal dosimetry using deep learning" (EJNMMI 2020, DOI 10.1007/s00259-020-05013-4) used 64 x 64 x 64-voxel density maps and reached an organ-level mean relative absolute error of 5.1% versus MIRD software, compared with 21.8% and 23.5% for alternative voxel methods.
- "Voxel-Based Internal Dosimetry for 177Lu-Labeled Radiopharmaceutical Therapy Using Deep Residual Learning" used a 20-convolutional-layer ResNet to reach mean relative absolute error 4.5% +/- 1.8% in under 0.1% of Monte-Carlo computation time.
- Eleftheriadis P et al., Phys Med Biol 2023;68:084004 (DOI 10.1088/1361-6560/acc4a5) builds personalised paediatric nuclear-medicine dosimetry by combining Monte-Carlo SADR ground truth with machine-learning regression.
- The shared DL dosimetry workflow is PET/SPECT activity distribution plus CT-derived tissue density fed to a U-Net/ResNet trained on Monte-Carlo voxel dose maps, yielding sub-5% errors far faster than simulation.
- "Digital twins" for radiation dosimetry is a newly surfaced category beyond the seed list (ScienceDirect 2023).
- Automated whole-body bone lesion detection for multiple myeloma on 68Ga-Pentixafor PET/CT used cascaded V-Net and W-Net 3-D convolutional networks.
- Automated liver lesion detection on 68Ga-DOTATATE PET/CT with a 3-D fully convolutional network reached a lesion-level F1 score of 0.6.
- AI-based denoising of low-dose 64Cu-DOTATATE PET (J Nucl Med 2023;64(6):951) restored perceived image quality but produced more than half false-positive or false-negative lesions versus full-dose scans, showing clinical-task evaluation is required.

## Summary
Pre-2024 enumerative sources now cover the last PET clinical seeds: LiDAR for automated lesion detection, four radiomics/radiogenomics feature-class taxonomies with exact family counts, and three named DL internal-dosimetry methods with quantified accuracy and speed gains.

## Sources
- [primary] https://www.nature.com/articles/s41598-017-00426-y (published: 2017-04-06)
- [primary] https://www.mdpi.com/2072-6694/14/15/3656 (published: 2022-07-27)
- [primary] https://doi.org/10.3389/fonc.2022.965773 (published: 2022-11-03)
- [primary] https://doi.org/10.1007/s00330-022-09034-5 (published: 2022-11-30)
- [primary] https://www.nature.com/articles/srep11075 (published: 2015-06-16)
- [primary] https://www.nature.com/articles/s41598-019-46620-y (published: 2019-07-15)
- [primary] https://doi.org/10.1007/s00259-020-05013-4 (published: 2020-09-30)
- [primary] https://doi.org/10.1088/1361-6560/acc4a5 (published: 2023-04-04)
- [primary] https://jnm.snmjournals.org/content/64/6/951 (published: 2023-06-01)
