# ## Content

## Metadata
- **Note ID**: `6618dd`
- **Task ID**: `T2-T4`
- **Tags**: `acquisition`, `scatter_correction`, `attenuation_correction`, `residual_network`, `whole_body`, `FDG`, `quantitative`, `Deep-JASC`
- **Quality Score**: 93/100
- **Created**: 2026-11-26T03:33:20

## Content
## Content
**Primary source:** Shiri I, Arabi H, Geramifar P, Hajianfar G, Ghafarian P, Rahmim A, Ay MR, Zaidi H. "Deep-JASC: joint attenuation and scatter correction in whole-body 18F-FDG PET using a deep residual network." **European Journal of Nuclear Medicine and Molecular Imaging**, received 2019-11-07, accepted 2020-05-01; EJNMMI 2020;47:2533–2548. DOI 10.1007/s00259-020-04852-5 (PMID 32415552). Full text retrieved at pardis-ghafarian.net/Files/File/Publications/325.pdf.

**Objective / technical problem solved:** Standard whole-body PET requires attenuation correction (AC) and scatter correction (SC), normally derived from CT (PET/CT) or MRI pseudo-CT (PET/MR). CT adds radiation dose; pseudo-CT synthesis needs co-registered CT–MRI training pairs and suffers from mismatch, organ displacement, and no direct link between proton and electron density. Joint ML reconstruction of activity+attenuation (MLAA) is limited by insufficient coincidence time resolution → positional uncertainty, ill-posedness, high noise, slow convergence. **Deep-JASC directly generates fully AC- and SC-corrected images (PET-CTAC equivalent) from uncorrected emission-only images (PET-nonASC), with NO anatomical input at all** — applicable to standalone PET and PET/MRI.

**Architectures (exact names as published):** Three **deep residual convolutional networks** differing only in input representation:
- **DL-2DS** — 2D successive slices input.
- **DL-3DS** — 3D slices input.
- **DL-3DP** — 3D patches input.
All perform joint AC+SC end-to-end mapping PET-nonASC → PET-CTAC-like images.

**Data / cohort / evidence type:** **Retrospective clinical, very large.** **1150 clinical whole-body 18F-FDG PET/CT studies**, randomly partitioned **900 training / 100 validation / 150 independent external validation** patients. Reference standard = conventional CT-based AC+SC (PET-CTAC). Metrics: RMSE, absolute relative error (ARE %), voxel-wise SUV bias by body region (head, neck, chest, liver-lung, abdomen, pelvis), SSIM, PSNR, joint histograms, plus radiomics reproducibility over **171 volumes of interest (VOIs) in the 150 external-validation patients**.

**Quantitative results (exact, with units):**
- Voxel-wise relative errors (RE %) over the 150-patient external validation set: **DL-2DS −1.72 ± 4.22%**, **DL-3DS 3.75 ± 6.91%**, **DL-3DP −3.08 ± 5.64%**. DL-2DS significantly lower than DL-3DS (p < 0.02) and DL-3DP (p < 0.05).
- **DL-2DS overall best metrics: RMSE = 0.22 ± 0.08, RE = −1.72 ± 4.22%, SSIM = 0.96 ± 0.03.**
- Worst region = **chest**: **ARE = 15.16 ± 3.96%, lowest PSNR = 31.7 ± 2.52 dB, SSIM = 0.93 ± 0.03**. In the chest the trend reversed — 3D approaches gave significantly smaller ARE% and MAE than 2DS (insufficient structural information in single 2D slices for this complex, irregularly attenuating region).
- Regional REs for DL-2DS: lowest **neck 0.5 ± 5.04%**, highest **lung −4.7 ± 4.02%**; lung REs across methods: **−4.7 ± 4.02% (2DS), 2.54 ± 5.61% (3DS), −1.01 ± 3.03% (3DP)**; DL-3DS lowest was lung-liver 0.41 ± 6.86, highest pelvis 5.81 ± 4.85.
- Lesion-level: both 2DS and 3DS kept **SUVmean and SUVmax errors below 4%**, while 3DP exceeded 5% RE. Malignant lesions quantified better than mixed-tissue regions owing to high uptake/SNR/contrast.
- Radiomics REs (%) vs PET-CTAC (171 VOIs, Table 3): SUVmean −2.54±2.36 (2DS) / −1.75±4.02 (3DS) / −5.03±3.05 (3DP); SUVmax −1.25±4.28 / −1.21±5.84 / −3.83±4.90; HISTO_Q1 −2.74±2.71 / −1.73±4.06 / −5.27±3.22; HISTO_Q2 −2.69±2.47 / −1.86±4.08 / −5.24±2.98; HISTO_Q3 −2.48±2.58 / −1.73±4.33 / −4.91±3.21; HISTO_kurtosis 0.66±4.53 / 0.11±3.97 / 0.67±4.63; HISTO_entropy 0.20±1.37 / 0.24±1.31 / 0.18±1.31; HISTO_energy −1.08±5.51 / −1.27±5.16 / −0.93±5.52; GLCM_homogeneity 0.03±2.98 / 0.08±2.62 / 0.15±2.75; GLCM_energy −2.03±8.78 / −2.0±7.92 / −1.64±8.68; GLCM_correlation 0.67±1.96 / 0.66±1.71 / 0.39±1.57; GLCM_entropy 0.29±1.64 / 0.27±1.54 / 0.24±1.53; GLRLM_SRE 0.08±0.36 / 0.07±0.33 / 0.05±0.32; GLRLM_LRE −0.92±3.26 / −0.87±3.18 / −0.83±3.2; GLRLM_RP 0.34±1.66 / 0.32±1.58 / 0.3±1.53; GLZLM_SZE −0.56±1.46 / −0.34±1.36 / −0.53±1.29; GLZLM_ZP −0.42±2.44 / −0.55±2.0 / −0.76±2.08.

**Comparison context cited (other AC methods' errors, same paper's discussion):**
- Van Hemmen et al.: U-Net CED whole-body PET AC, ARE ~30% for 10 subjects.
- Yang et al.: 3D GAN AC+SC, ME 2.49 ± 7.98%, MAE 16.55 ± 4.43%, n = 30 patients.
- Dong et al.: whole-body PET AC without structural info — ME lung 13.84±10.11 (U-Net) / 13.42±10.13 (GAN) / −17.02±11.98 (cycle-GAN); whole-body 2.05±2.21 / 2.25±1.93 / 0.62±1.26.
- Chang et al.: PET-nonASC active-contour AC, SUV bias 6% ± 7% whole-body.
- Rezaei et al.: joint activity+attenuation TOF recon, RE −7.5 ± 4.6% whole-body.
- Salomon et al.: joint AC, RE bone −10.3, soft tissue −2.9, fat −2.0, lung −5.7%.
- Shi et al.: LIP-loss physics-informed AC, MAE whole-body 11.26% (MLAA) vs 4.1% (Deep-LIP) vs 9.2% (DL).
- Brain: MLAA-based AC 12.82±2.45%, four-segment AC 5.61±0.68%, DL-based AC 2.05±1.51%.
- Arabi et al. MRI-guided AC: lung RE 15.8±10.1 (segmentation) / −1.0±6.8 (atlas) / 3.9±11.7 (pseudo-CT).
- Mehranian et al. TOF PET/MR: SUV RE% (RMSE) lung −5.4±12.0 (13.1) MRAC vs −3.5±6.6 (7.5) MLAA-GMM; liver −7.4±1.8 (7.6) vs −5.4±3.2 (6.3); myocardium −9.2±6.0 (11.0) vs −3.1±6.8 (7.5).
- Hofmann et al. whole-body PET/MR: segmentation 14.1±10.2%, AT&PR 7.7±8.4%.

**Stated limitations (explicit in the paper's conclusion):** despite promising quantitative accuracy, **Deep-JASC is vulnerable to noise, leading to pseudo hot/cold spots and/or poor organ boundary definition** in resulting PET images — i.e., hallucination-type artifacts. The authors also note prior image-space direct AC work succeeded mostly in brain because of head rigidity and low inter-patient variability, whereas whole-body has large anatomical/posture variability and physiological motion requiring outlier analysis. Interestingly, one reported case showed PET-nonASC/DL correction **partially compensated a PET–CT misalignment caused by respiratory motion** (visible as a pseudo-hot-spot profile through the diaphragm region).

## KEY FACTS
- Deep-JASC (Shiri et al., Eur J Nucl Med Mol Imaging 2020;47:2533-2548, DOI 10.1007/s00259-020-04852-5, PMID 32415552) uses three deep residual CNN variants — DL-2DS (2D successive slices), DL-3DS (3D slices), DL-3DP (3D patches) — to convert uncorrected emission-only PET (PET-nonASC) directly into attenuation- and scatter-corrected images without any CT or MRI input.
- Cohort: 1150 clinical whole-body 18F-FDG PET/CT studies split 900 training / 100 validation / 150 independent external validation; reference = PET-CTAC.
- External-validation voxel-wise relative errors: -1.72 +/- 4.22% (DL-2DS), 3.75 +/- 6.91% (DL-3DS), -3.08 +/- 5.64% (DL-3DP); DL-2DS superior with p<0.02 vs 3DS and p<0.05 vs 3DP.
- Best DL-2DS metrics: RMSE 0.22 +/- 0.08, RE -1.72 +/- 4.22%, SSIM 0.96 +/- 0.03.
- Chest was the worst region for DL-2DS: ARE 15.16 +/- 3.96%, PSNR 31.7 +/- 2.52 dB, SSIM 0.93 +/- 0.03; there the 3D variants beat 2DS.
- Regional DL-2DS errors ranged from neck 0.5 +/- 5.04% (lowest) to lung -4.7 +/- 4.02% (highest); lung REs were -4.7%/2.54%/-1.01% for 2DS/3DS/3DP.
- Both 2DS and 3DS kept SUVmean and SUVmax errors under 4% in malignant lesions; 3DP exceeded 5% relative error.
- Radiomics reproducibility over 171 VOIs in 150 patients: SUVmax RE -1.25 +/- 4.28% (2DS), -1.21 +/- 5.84% (3DS), -3.83 +/- 4.90% (3DP); texture features such as GLRLM_SRE were stable within 0.08 +/- 0.36%.
- Explicit limitation: Deep-JASC is vulnerable to noise, producing pseudo hot/cold spots and poor organ boundary definition (hallucination risk), and whole-body application is challenged by large inter-patient anatomical/posture variability and physiological motion.
- Deep-JASC outperformed prior AC literature benchmarks quoted in the same paper: U-Net CED ~30% ARE (Van Hemmen), 3D GAN MAE 16.55 +/- 4.43% (Yang, n=30), cycle-GAN whole-body ME 0.62 +/- 1.26% (Dong), active-contour PET-nonASC AC 6 +/- 7% (Chang), joint TOF recon -7.5 +/- 4.6% (Rezaei).
- Motivation against alternatives: MLAA joint activity/attenuation reconstruction is limited by insufficient coincidence time resolution causing positional uncertainty, ill-posedness and slow convergence; MRI pseudo-CT needs co-registered CT-MRI pairs and lacks a proton-to-electron density relationship.
- Case report: DL-based joint AC/SC partially compensated a PET-CT transmission/emission misalignment caused by respiratory motion.

## Summary
Deep-JASC (Shiri 2020, EJNMMI): deep residual networks (DL-2DS/3DS/3DP) jointly estimate attenuation+scatter from emission-only whole-body FDG PET on 1150 studies, achieving -1.72±4.22% voxel SUV error vs CTAC but generating pseudo hot/cold spots from noise vulnerability.

## Sources
- [primary] http://pardis-ghafarian.net/Files/File/Publications/325.pdf (published: 2020-05-01)
- [primary] https://pubmed.ncbi.nlm.nih.gov/32415552 (published: 2020-05-01)
