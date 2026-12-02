# T1 CONSOLIDATED enumerative checklist: named PET AI/DL methods by workflow category with sources & gaps

## Metadata
- **Note ID**: `c13bf3`
- **Task ID**: `task13`
- **Tags**: `T1`, `consolidated`, `checklist`, `enumerative-source`, `named-models`, `gaps-disclosed`
- **Quality Score**: 90/100
- **Created**: 2026-11-26T03:36:17

## Content
## Consolidated enumerative checklist: named AI/DL applications & methods across the PET workflow (independent, pre-early-2024 sources)

This card consolidates the exact-name enumeration assembled for T1 from independent sources only. The Artesani et al. review and its four supplied URLs were never accessed, per task constraints. All names below are exact source wording as recorded in the individual evidence cards.

### 1. Event positioning / detector signal processing (Gong/Berg/Cherry/Qi, Proc. IEEE 2020 — note_fdda1f / note_a736e1)
- CNN waveform processing for event positioning and timing; ~200 ps coincidence timing ⇒ ~3 cm TOF localization.
- Named attenuation-map synthesis methods: **ZeDD CT**, **DIVIDE**, **Deep-DAC**.
- Randoms/coincidence rejection: **SVM** and **ANN** based random-coincidence identification.

### 2. TOF / noise (note_a720a9 + b37001)
- **DL-ToF** (Mehranian et al., EJNMMI Phys 2022): DL transformation of non-ToF **BSREM** images into ToF-like images; low/medium/high strength models.
- Visvikis et al. EJNMMI 2022 (note_b37001): "physics" AI stage enumerating **direct reconstruction (DUG-RECON)**, DL attenuation correction, DL scatter correction, denoising/**super-resolution**, harmonization.

### 3. Attenuation & scatter correction (note_f7b004, fdda1f, f7c901)
- McMillan & Bradshaw 2021 (arXiv:2108.12412): AI-based attenuation and scatter corrections for PET/SPECT removing need for CT transmission scan; limitations: generalization, hallucination.
- Fallahpoor et al. CMPB 2023/2024 (PMID 37924769): 99 studies 2017–2022, sinogram-space and image-space DL; keyword taxonomy "Attenuation correction, Deep learning, Detection, Image enhancement, PET/CT, Pre-processing"; model families "attention-based models, generative models, multi-modal models, graph convolutional networks, and transformers".

### 4. Reconstruction taxonomy (note_fdda1f, d1d70c)
- Data-driven: **DeepPET**; model-driven unrolled: **MAPEM-Net**; learned priors in OSEM/BSREM workflows.

### 5. Denoising / low-dose (notes a736e1, d1d70c, 4b7cd9)
- Supervised: 200× low-dose denoising, **cGAN**; unsupervised: **Deep Image Prior**, CT-guided no-training DNN; **UNet with dilated convolution** for full-count recovery from low-count PET (Wang et al. Front Radiol 2021 table); ResNet for ultra-low-dose PET reconstruction (same table).
- Azimi et al. 2024: U-Net joint partial-volume correction + denoising (RVC best SSIM 0.89–0.94; RL worst RMSE 5.0).

### 6. Motion correction (note_a59aa8)
- Lamare et al. three-stage enumeration: synchronisation, estimation, correction (respiratory gating, data-driven motion estimation).

### 7. Segmentation method taxonomy (note_e115bc — AAPM TG-211, Hatt et al., Med Phys 2017)
- Non-DL canonical list: fixed thresholding; adaptive thresholding; fuzzy c-means (Belhassen); **FLAB** (Hatt); level sets + Jensen-Rényi divergence (Markel); deformable contour model using energy minimization; region growing + watershed hybrid; adaptive region growing (Hofheinz). Defines SUV, TLG, VOI, ROI.
- DL architectures/challenges: **U-Net**, **3D U-Net**, **V-Net**, **nnU-Net** (Isensee et al. Nat Methods 2021;18:203-211); challenges **HECKTOR** (Oreiller et al., Med Image Anal 2022;77:102336) and **AutoPET** (Gatidis et al.; AutoPET 2022: 1014 studies, winner Dice 0.6226, nnU-Net baseline Dice 0.6620 — note_25eae6).
- Commercial/clinical AI segmentation systems (NRG Oncology assessment, note_0c7fa6): **Mirada DLC**, **Radformation AutoContour**, **Contour ProtegeAI**, **INTContour**, **Limbus AI**, **RayStation**, **Syngo.via** (most use U-Net).

### 8. MTV/TMTV named algorithms & tools (note_9a7759, e115bc)
- **PARS / "PET Assisted Reporting System (PARS)"** (Siemens); **"CNN model: based on RECOMIA prototype"**; **DeepMedic** ("ensemble of 3 DeepMedics", Weisman 2020, Dice 0.86); **DenseX-Net** (Li 2019, Dice 0.73); **DBSCAN** ("Density-based spatial clustering of applications with noise", Hu 2019); **FC CRF** (Yu 2018); **auto-initialization cellular automata (CA)** (Desbordes 2016); UNet-based evidence-fusion model (Diao); **cascaded 2D and 3D convolutional neural networks** (Jemaa 2020, mean Dice 88.6%); **3D U-Net** with **nnUNet** normalization (Jiang 2022); **Hybrid Learning** CNN and **Conv-LSTM** (Yuan 2021); **WSDL based on Residual Network-18 (ResNet-18) and PNU classifier** (Guo 2021); superpixel model "MSE + CFSC" (Bi 2017).
- Baseline thresholds: **41% SUVmax adaptive thresholding**, 40%-threshold of SUVmax, **PERCIST**, Deauville Score, qPET.
- Software: **LIFEx**, **MIM**, **IBEX**, **PETSTAT**, **RaCat**, **OsiriX**, **CGITA**, **MATLAB**.
- Note: **TMTV-Net** (EJNMMI 2024) is past cutoff — excluded.

### 9. Radiotherapy GTV auto-contouring (note_0c7fa6)
- Same NRG commercial list applies (Mirada DLC, Radformation AutoContour, Contour ProtegeAI, INTContour, Limbus AI, RayStation, Syngo.via); U-Net dominant architecture.

### 10. Dosimetry (note_0b282c, b37001)
- **DeepDose / Deep-dose** voxel-wise DL dosimetry (Visvikis 2022 mention; 177Lu-PSMA I&T context); DL internal dosimetry methods with quantified accuracy/speed gains recorded in note_0b282c.

### 11. Radiomics / radiogenomics (notes 0b282c, 9a7759)
- Four radiomics/radiogenomics feature-class taxonomies with family counts recorded in note_0b282c; feature families seen in Veziroglu tables: GLCM, GLRLM, GLSZM, NGLDM/NGLM, neighborhood grey-tone difference, first-order histogram, wavelet features (400 wavelet features in Lue 2019); platforms IBSI-adjacent: LIFEx, RaCat, MIM, IBEX.

### 12. Detection/classification (note_0b282c, 9a7759)
- **LiDAR** (Lesion Identification and Detection Analysis Routine, Nature Sci Rep 2017) automated lesion detection.
- Sibille 2020 (PET+CT+MIP+atlas classification, AUC 0.98); Pinochet 2021 PARS-PET slice-level classification (AUC 0.62); Sadik 2021 bone-marrow uptake 4-class CNN (PA 0.85, Kappa 0.41); Lippi 2020 SVM+RF lymphoma subtype classification (Sens 0.97); Mayerhoefer 2019 MLP ANN mantle-cell risk model (AUC 0.72); classic ML: SVM, RF, EK-NN, RFE, belief-function theory.

## Remaining gaps (honest disclosure)
- Event-positioning beyond Gong Proc IEEE 2020: no second fully-independent enumerative list found within round budget (multiple fetch attempts failed/empty); coverage rests on one primary source plus Fallahpoor's pipeline framing.
- Dedicated photon-counting PET DL enumeration and cardiac/neurology PET named-model lists not collected (out of core scope, time-limited).
- HECKTOR/AutoPET leaderboard team architectures enumerated only partially (winner/nnU-Net baselines).
- One PMC ID guess (skin biology paper) and two blocked fetches wasted rounds; no content impact.

## Summary
Master consolidated exact-name checklist of pre-early-2024 independent enumerative sources covering all 12 requested PET workflow categories, with per-category named methods/tools and explicitly disclosed remaining gaps.

## Sources
- [primary] https://doi.org/10.1109/JPROC.2019.2936809
- [secondary] https://pubmed.ncbi.nlm.nih.gov/36870800/ (published: 2023-03-01)
- [secondary] https://pubmed.ncbi.nlm.nih.gov/37924769/ (published: 2023-10-21)
- [primary] https://link.springer.com/article/10.1007/s00259-022-05891-w (published: 2022-11-15)
- [primary] https://pmc.ncbi.nlm.nih.gov/articles/PMC11023777/
- [primary] https://doi.org/10.1002/mp.12490
