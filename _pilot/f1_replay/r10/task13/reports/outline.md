# Artificial Intelligence and Deep Learning in PET Imaging: A Technical Application Report (through early 2024)

## Chapter 1: Image Acquisition Enhancement ✅

**Goals:**
- Explain how AI improves the rawest signal stage of PET: detector event positioning, crystal identification, depth-of-interaction
- Describe learned coincidence sorting for random-coincidence reduction
- Describe deep-learning TOF timing estimation and non-TOF to TOF synthesis
- Describe DL scatter estimation and attenuation/scatter correction at acquisition

**Chapter structure:**
1. Event positioning and crystal identification
 - Anger-logic centroiding vs CNN/DNN readout; sub-crystal localization, DOI resolution, inter-crystal scatter
 - Named works: Labella et al. 2020 crystal identification CNN, prismatoid light-guide CNN 2021
2. Coincidence sorting and randoms suppression
 - ANN/MLP coincidence sorter on singles list-mode data; randoms fraction reduction, efficiency, CRC, spill-over ratio
3. Timing / Time-of-Flight enhancement
 - CNN waveform-based CTR estimation; DL-ToF, Deep-TOF-PET, DeepTOFSino non-TOF to TOF synthesis
4. Scatter and attenuation correction
 - DSE U-Net scatter estimation vs SSS; DLSE; AI attenuation/scatter correction review
5. Limitations: predominance of Monte-Carlo simulation evidence

**Related evidence:** 46b515, fd6098, 4eb5bb, 6e1218, fdda1f, a736e1, 6f70cf, b12dca, a720a9, f7b004, b37001

## Chapter 2: Image Reconstruction Paradigms ✅

**Goals:**
- Contrast data-driven, model-driven/unrolled, and training-data-free AI reconstruction paradigms with core ideas and differences
- Detail unrolled learned-primal-dual methods and TOF list-mode reconstruction (LMPDnet)
- Cover low-count/dose-reduced reconstruction benchmarks and clinical deployment products

**Chapter structure:**
1. Paradigm taxonomy
 - Data-driven vs model-driven vs training-data-free three-family taxonomy; LPD, MoDL, LEARN, learned primal-dual lineages
2. Unrolled/model-driven reconstruction in detail
 - LMPDnet TOF list-mode unrolled primal-dual vs LM-OSEM, LM-EMTV, LM-SPDHG(-TV), FastPET-2D across count levels, PSNR/SSIM/CNR
3. Low-count / dose-reduced reconstruction
 - Wang et al. EJNMMI 2023 five-algorithm benchmark across 75% to 1% dose; Chaudhari fourfold reduced-count whole-body PET
4. Commercial/deployed reconstruction AI
5. Hallucination and upstaging risks at extreme count reduction

**Related evidence:** 553134, 9cdda8, 610181, 343ad1, 55628a, 443ac0, 505157, fdda1f, a736e1, 6f70cf

## Chapter 3: Image Post-processing and Restoration ✅

**Goals:**
- Describe supervised denoising/restoration methods and quantitative gains
- Describe self-supervised and unsupervised methods such as Noise2Noise, CycleGAN, pix2pix
- Cover partial-volume correction combined with denoising
- Provide benchmark comparisons across architectures

**Chapter structure:**
1. Supervised restoration
 - ResNet, U-Net, SwinIR, 3D MedNeXt, UX-Net benchmark with SSIM/RMSE/SUV numbers at 30/60/90 s per bed
2. Self-supervised / noise2noise approaches
 - Noise2Noise U-Net on FDG brain PET
3. Unsupervised / GAN-based
 - CycleGAN, pix2pix paired/unpaired translation
4. Joint partial-volume correction + denoising
5. Taxonomy summary from Hashimoto review (supervised/self-supervised/unsupervised restoration)

**Related evidence:** 6fce36, 85fd00, 343ad1, 4b7cd9, 55628a, 443ac0, fdda1f

## Chapter 4: Motion Artifact Correction ✅

**Goals:**
- Explain hardware-assisted vs data-driven gating and DL motion correction
- Describe motion-compensated reconstruction/registration
- Quantify effects on SUV/MTV/TLG reproducibility and image quality

**Chapter structure:**
1. The problem: respiratory and cardiac blurring, mislocalization, quantification bias
2. External-device vs data-driven gating enumeration
3. DL registration-based motion correction and motion-compensated reconstruction
4. Prospective clinical test-retest evidence: uExcel OncoFocus DL respiratory motion correction from list-mode; SUVmax/SUVmean/MTV/TLG reproducibility
5. Interaction with segmentation (nnU-Net 4D vs 3D)

**Related evidence:** 44b74d, 947e0b, 29f56f, a59aa8, 3e3e6f, d1d70c, 6f70cf

## Chapter 5: Clinical Tasks I: Segmentation and Lesion Detection/Classification ✅

**Goals:**
- Describe AI auto-segmentation of tumors/organs including thresholding lineage and DL architectures
- Describe lesion detection and benign/malignant classification with performance metrics
- Address domain generalization limits via AutoPET challenges

**Chapter structure:**
1. Segmentation paradigms
 - AAPM TG-211 classical automation: FTS/ATS, watershed, FCM, FLAB, active contours, graph cut, random walk, decision tree, STAPLE
 - DL architectures: U-Net, V-Net, nnU-Net, DeepMedic, DenseX-Net; tools PARS, RECOMIA
2. Whole-body lesion segmentation challenges
 - AutoPET 2022 and AutoPET II: best Dice 0.5038, collapse pediatric 0.32 PSMA 0.18; nnU-Net F1 0.91 NPV 96 PPV 74
3. Organ/tumor specific segmentation
 - nnU-Net lung tumour DSC 0.74 (4D)/0.82 (3D)
4. Lesion detection
 - LiDAR whole-body FDG pipeline; U-Net+3D CNN mediastinal node sens 0.87; cascaded CNN Pentixafor myeloma
5. Benign/malignant classification
 - Stacked 3D CNN pulmonary nodule AUC 0.8385; LARS ResNet34 lymphoma AUC 0.949-0.953

**Related evidence:** e115bc, 9a7759, 73debb, 25eae6, 3e3e6f, d7a9c9, daa206, b197b3, 382a04, f7c901, c13bf3, 0c7fa6

## Chapter 6: Clinical Tasks II: Quantitative Analysis and Radiotherapy Planning ✅

**Goals:**
- Describe automated MTV/TMTV quantification and prognostic value
- Describe GTV auto-delineation for radiotherapy and workflow time savings
- Cover clinical deployment and regulatory status

**Chapter structure:**
1. TMTV/MTV automation
 - VNET LYSA n=2030 Dice 0.76-0.84 r up to 0.98; PARS REMARC n=301; RECOMIA within inter-observer 85%; cascaded 2D/3D CNN GOYA n=1268 PFS HR 1.87; 3D U-Net pTMTV>=201.2 cm3 PFS HR 3.10 OS HR 6.60
2. Prognostic/predictive value of automated quantification
3. Radiotherapy GTV delineation
 - nnU-Net HNC DSC 0.80 vs expert interobserver; Retina U-Net HNC; cervical cancer 13 OAR+3 CTV DSC 0.67-0.93 contouring 82 to 51 min; NRG Oncology Rong 2023; HNC workflow review up to 93% time savings
4. Clinical deployment / CE-marked & FDA-cleared products (Pionus PAIRE 41% faster ICC 0.91-0.97)

**Related evidence:** 28e02c, 796c29, 5103c0, 6b42ae, af9b55, d75784, b7cfc8, 52c8e9, 571c0e, 0c7fa6, afad67, 505157, d7a9c9

## Chapter 7: Clinical Tasks III: Dosimetry, Radiomics and Radiogenomics ✅

**Goals:**
- Describe DL internal radiation dosimetry prediction and voxel dosimetry acceleration
- Describe radiomics feature extraction and clinical models
- Describe radiogenotype prediction linking imaging to genetics

**Chapter structure:**
1. Personalized internal dosimetry
 - Deep-dose CNN voxel dosimetry 2.54% error vs MC, 235h to 3.6min; DblurDoseNet 90Y NMAE 8.6%; 68Ga-DOTATATE to 177Lu PRRT RF tumor dose R2=0.64; pretherapeutic ML dosimetry kidney MAPE 15.8% vs 29.6%
2. Radiomics
 - Feature classes, NSCLC PET/CT radiomics review of 39 studies, RaCat/LIFEx/PETSTAT tools
3. Radiogenomics
 - Shiri 2020 FDG-PET/CT radiogenomics EGFR AUC 0.82 KRAS AUC 0.83; DL radiomics nomogram multiple myeloma
4. Linking imaging phenotype to genotype for diagnosis/prognosis

**Related evidence:** 246e1e, 8faf26, 5ee71f, 1e5c7a, 6e4c3a, 6b2d64, 0b282c, 9a7759, f7c901, 106d17, 6618dd, d8ff17
