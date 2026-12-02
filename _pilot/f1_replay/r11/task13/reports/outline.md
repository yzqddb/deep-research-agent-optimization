# Deep Learning in PET Imaging: A Technical Application Report (through early 2024)

## Chapter 1: Scope, Evidence Base and Overview of AI in the PET Pipeline ✅

**Goals:**
- Frame the report: cutoff early 2024, two-part structure (technical workflow vs clinical tasks).
- Establish the cross-cutting taxonomy of DL method families used across PET.
- Introduce the systematic-review evidence base enumerating applications stage-by-stage from sinogram to image space.

**Chapter structure:**
1. Scope and evidence base
   - Cutoff early 2024; two parts mirroring the request.
   - Primary study notes plus enumerative reviews (Fallahpoor 99 studies 2017-2022; Gong/Berg/Cherry/Qi Proc IEEE; Hashimoto; Reader & Pan; AAPM TG-211; Veziroglu).
2. Method families recurring across PET
   - Named architectures: U-Net, V-Net, ResNet/ResNet34, DenseNet, VGG, GAN/Pix2Pix/CycleGAN, transformer/SwinIR/MedNeXt, GCN.
   - Expected output: narrative plus an architecture-to-task mapping table.

**Related evidence:** f7c901, c13bf3, 6f70cf, 343ad1, 610181, e115bc, 9a7759, b37001

## Chapter 2: Image Acquisition Enhancement: Event Positioning, TOF/Timing, Randoms and Scatter ✅

**Goals:**
- Explain how AI improves the rawest signals: detector event positioning, DOI, inter-crystal scatter, coincidence sorting/randoms, TOF timing and TOF synthesis, and scatter estimation.
- State objective, techniques and quantified effects for each.

**Chapter structure:**
1. Event positioning and crystal identification
   - CNN/DNN vs Anger-logic centroiding; crystal ID, sub-crystal localisation, DOI; Monte-Carlo-simulation caveat.
2. Coincidence sorting and randoms
   - Supervised 4-2x4-1 ANN sorter: randoms fraction 69% to 53% at matched 94% efficiency; CRC 0.72 to 0.79; spill-over ratio 65% to 60%.
3. TOF timing and TOF information generation
   - Berg & Cherry CNN waveform timing ~20% CTR gain; Onishi 2022 ~10%; Loignon-Houle BGO 115 ps FWHM vs LED; DL-ToF, Deep-TOF-PET CycleGAN, DeepTOFSino ResNet with SNR/noise/contrast/SUV-bias figures.
4. Scatter estimation and correction
   - DKFZ DSE U-Net ~40x faster than SSS (5.3 s vs 3.5 min per bed), 7.1% scatter / 3.6% reconstruction NMAE; Laurent 2023 DLSE modelling all scatter.
5. Attenuation/scatter correction context and limitations
   - McMillan & Bradshaw AI-based AC and scatter corrections review.
   Expected output: per-method objective/technique/effect narrative plus a summary table.

**Related evidence:** 46b515, fd6098, 4eb5bb, 6e1218, a720a9, f7b004, 6f70cf, a736e1, fdda1f, f7c901, d1d70c, b12dca

## Chapter 3: Image Reconstruction: Data-Driven, Model-Driven/Unrolled and Training-Free Paradigms ✅

**Goals:**
- Describe the main reconstruction paradigms, their core ideas and differences.
- Present TOF/list-mode unrolled networks and low-count/dose-reduction reconstruction benchmarks.

**Chapter structure:**
1. Taxonomy of paradigms
   - Direct data-driven supervised (AUTOMAP, DeepPET, DPIR-Net), iterative/unrolled model-driven (MoDL, LEARN, learned primal-dual, FastPET), training-data-free model-based; DL-FBP/DL-BPF/DL-FBP-F.
2. Unrolled primal-dual TOF list-mode reconstruction
   - LMPDnet vs LM-OSEM/LM-EMTV/LM-SPDHG(-TV)/FastPET-2D; PSNR 24.30 dB and SSIM 0.957 at 1e6 counts; mean CNR 5.983 vs 4.249-4.930 on 40 Siemens Quadra patient studies.
3. Low-count / dose-reduced reconstruction and enhancement
   - Wang et al. EJNMMI 2023 five-algorithm whole-body PET/MRI benchmark (U-Net, EDSR, EDSR-ViT, GAN, SwinIR) across 75% to 1% of 3 MBq/kg FDG; SwinIR SSIM 0.910 / PSNR 39.9 dB at 6.25% dose, delta-SSIM +0.106/+0.211 internal/external; hallucination and erroneous upstaging at 1%. Chaudhari fourfold reduced-count noninferiority.
4. Reduced-scan-time reconstruction
   - Short acquisitions with DL recovery and quantitative preservation.
   Expected output: paradigm comparison table plus quantitative benchmark table.

**Related evidence:** 553134, 9cdda8, 610181, 55628a, 443ac0, 343ad1, 6f70cf, f7c901, a736e1

## Chapter 4: Post-processing and Restoration: Denoising, Partial-Volume Correction and Quality Improvement ✅

**Goals:**
- Cover supervised, self-supervised and unsupervised denoising/restoration with worked examples and metrics.
- Include joint partial-volume correction and denoising, plus failure modes.

**Chapter structure:**
1. Supervised restoration
   - Kruzhilov 2024 benchmark of ResNet, U-Net, SwinIR, 3D MedNeXt, UX-Net at 30/60/90 s per bed; 3D MedNeXt best (+38.2% SSIM, +28.1% RMSE at 30 s).
2. Unsupervised / adversarial methods
   - CycleGAN and pix2pix in the same benchmark; GAN-based paired and unpaired translation.
3. Self-supervised methods
   - Noise2Noise / Noiser2Noise (Yie et al., U-Net, 14 FDG brain patients); Noise2Void family.
4. Partial-volume correction and quality improvement
   - Azimi et al. 2024 U-Net joint PVC + denoising for standard- and low-dose PET/CT.
5. Failure modes and safeguards
   - Hallucinated lesions, SUV bias, erroneous upstaging.
   Expected output: supervised vs self-supervised vs unsupervised comparison table.

**Related evidence:** 6fce36, 85fd00, 4b7cd9, 343ad1, 55628a, f7c901, 6f70cf, 106d17, d8ff17

## Chapter 5: Motion Artifact Correction: Respiratory and Cardiac Motion ✅

**Goals:**
- Explain AI/data-driven gating, motion models, and DL registration/reconstruction for motion-blurred PET.
- Quantify effects on image quality and quantitative metrics.

**Chapter structure:**
1. Hardware versus data-driven gating
   - External devices vs list-mode-derived surrogates; Lamare et al. enumeration of motion-compensated reconstruction vs post-reconstruction registration.
2. Quantified benefits of gating
   - +28.6% SUVmax from frequency-based gating; multi-bin vs end-expiration binning; adaptive binning noise/resolution trade-offs.
3. DL registration and DL motion correction
   - Li & Qi 2020 ground-truth-free DL registration for gated PET; uExcel OncoFocus prospective 31-patient test-retest improving SUVmax/SUVmean/MTV/TLG reproducibility without external gating or longer scans.
4. Interaction with segmentation
   - Carles 2024 nnU-Net lung tumour DSC 0.74 (4D) vs 0.82 (3D).
   Expected output: gating-strategy comparison table.

**Related evidence:** 947e0b, 29f56f, a59aa8, 44b74d, 3e3e6f, 6f70cf

## Chapter 6: Segmentation, Lesion Detection and Classification in Clinical PET ✅

**Goals:**
- Summarise DL auto-segmentation of tumours and organs, and DL detection and benign/malignant classification.
- Report datasets, challenges and domain-generalisation limits.

**Chapter structure:**
1. From classical to deep auto-segmentation
   - AAPM TG-211 canonical family (fixed/activity thresholding, watershed, fuzzy c-means, FLAB, active contours, graph cut, random walk, decision tree, STAPLE) vs DL (U-Net, V-Net, DeepMedic, DenseX-Net, nnU-Net).
2. Tumour segmentation results
   - nnU-Net lung DSC 0.74 (4D)/0.82 (3D); HNC Retina U-Net CV DSC 0.74, external 0.52-0.63, 0.67-0.76 after site-specific transfer learning; cervical cancer 13 OARs + 3 CTVs DSC 0.67-0.93.
3. Whole-body lesion segmentation challenges
   - autoPET Challenge 2022; AutoPET II MICCAI 2023 with 17 teams, best Dice 0.5038, pediatric 0.32, PSMA 0.18.
4. Lesion detection
   - LiDAR whole-body FDG CNN pipeline; U-Net + 3D CNN mediastinal nodes sens 0.87 at 0.41 FP/patient, 0.88 cross-scanner after transfer learning; nnU-Net F1 0.91/NPV 96%/PPV 74%; cascaded CNN 68Ga-Pentixafor myeloma bone lesions.
5. Benign/malignant and response classification
   - Stacked 3D CNN pulmonary nodule AUC 0.8385, sens 80%, spec 69%; LARS ResNet34 Deauville AUC 0.949-0.953, sens 87-91%, spec 83-95% over 16,583 scans.
   Expected output: task-model-performance table.

**Related evidence:** e115bc, 3e3e6f, 52c8e9, 571c0e, 25eae6, 73debb, d7a9c9, 382a04, daa206, b197b3, 9a7759, d75784

## Chapter 7: Quantitative Analysis (MTV/TMTV) and Radiotherapy Planning ✅

**Goals:**
- Describe automated MTV/TMTV quantification tools and their prognostic value.
- Describe DL auto-contouring for GTV/OAR delineation and radiotherapy workflow time savings.

**Chapter structure:**
1. TMTV automation platforms
   - LYSA VNET n=2030 mean Dice 0.76-0.84, Spearman r up to 0.98; PARS CNN uptake classification REMARC n=301 rho=0.76; RECOMIA 3D U-Net within inter-observer variability in 85% (100/117), median physician difference 26 cm3; CE-marked Pionus PAIRE nnU-Net 41% faster (152 s vs 255 s), ICC 0.91-0.97, LBCL n=56; LYSA 733-patient CNN DSC 0.73 with 2.8-20.8% TMTV underestimation.
2. Prognostic value of automated volumes
   - 3D U-Net external DSC 0.78 with pTMTV >=201.2 cm3 predicting PFS HR 3.10 and OS HR 6.60; GOYA cascaded 2D/3D CNN n=1268 PFS HR 1.87 vs 1.38 and 17.1% CNS-relapse subgroup.
3. GTV delineation for radiotherapy
   - nnU-Net HNC PET GTV DSC 0.80 statistically indistinguishable from expert interobserver variability (0.78 vs 0.82, P=0.12) in 1,220 FDG-PET/CT scans.
4. Auto-segmentation generations and commercial systems
   - NRG Oncology / Rong et al. assessment of DL auto-segmentation generations and named commercial contouring systems.
5. Workflow time savings
   - Cervical cancer contouring 82 to 51 min, inter-physician DSC 0.76 to 0.82; HNC RT workflow review contouring time savings up to 93%.
   Expected output: tool-by-tool quantification table and RT planning table.

**Related evidence:** 28e02c, 5103c0, d75784, af9b55, 796c29, 6b42ae, b7cfc8, 0c7fa6, 571c0e, afad67, 9a7759

## Chapter 8: Dosimetry, Radiomics and Radiogenomics, with Deployment Status ✅

**Goals:**
- Summarise DL internal dosimetry including voxel dosimetry and pre-therapeutic dose prediction.
- Summarise radiomics and radiogenomics pipelines supporting diagnosis and prognosis.
- Note regulatory and deployment status of PET AI products.

**Chapter structure:**
1. Voxel dosimetry acceleration
   - Deep-dose CNN 2.54% +/- 2.09% voxel error vs direct Monte Carlo, 235.2 h reduced to 3.6 min, beating VSV 9.97% and OLINDA/EXM 34.22% organ error; DblurDoseNet unified 90Y framework NMAE 8.6% in lesions vs 24.0% for Monte Carlo on SPECT, ~20 s runtime.
2. Pre-therapeutic personalised dose prediction
   - 68Ga-PSMA PET to 177Lu-PSMA I&T kidney MAPE 15.8% vs 29.6% population-based (n=23, 43 cycles); 68Ga-DOTATATE to 177Lu-DOTATATE PRRT random-forest tumour-dose R2=0.64, MAE 0.73 Gy/GBq; residual CNN voxel dosimetry 5.5% tumour error in ~2 s on GPU.
3. Radiomics pipelines
   - Feature classes and the Front Oncol 2023 review of 39 PET/CT NSCLC radiomics studies with per-study metrics.
4. Radiogenomics
   - Shiri 2020 FDG-PET/CT radiomics with SGD machine learning: EGFR AUC 0.82 and KRAS AUC 0.83 in 150 NSCLC patients, exceeding SUVpeak 0.69 and MTV 0.55.
5. Deployment and regulation
   - FDA AI/ML device counts (694 total; 1 nuclear medicine PET post-processing) and named cleared PET products; physics-AI versus clinical-AI framing.
   Expected output: dosimetry performance table, radiomics/radiogenomics table, and a deployment-status section.

**Related evidence:** 246e1e, 8faf26, 1e5c7a, 5ee71f, 6e4c3a, 6b2d64, 0b282c, 505157, b37001, c13bf3, 6618dd
