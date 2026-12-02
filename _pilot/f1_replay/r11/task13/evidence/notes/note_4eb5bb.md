# DL TOF synthesis/generation: Deep-TOF-PET (CycleGAN, HBM 2022) and DeepTOFSino (ResNet, NeuroImage 2021) with SNR/noise/bias numbers

## Metadata
- **Note ID**: `4eb5bb`
- **Task ID**: `T2-T4`
- **Tags**: `acquisition`, `TOF`, `noise_suppression`, `CycleGAN`, `ResNet`, `sinogram_space`, `quantitative`
- **Quality Score**: 92/100
- **Created**: 2026-11-26T03:23:41

## Content
## Content
**Objective at this stage:** exploit or synthesize time-of-flight (TOF) information to suppress noise / boost SNR and contrast without hardware upgrades; and quantify how DL operates on raw coincidence data.

### Source 1 — Sanaat A, Akhavanalaf A, Shiri I, Salimi Y, Arabi H, Zaidi H. "Deep-TOF-PET: Deep learning-guided generation of time-of-flight from non-TOF brain PET images in the image and projection domains." Human Brain Mapping, 2022-09-10; 43(16):5032–5043. DOI 10.1002/hbm.26068 (PMID 36087092, PMCID PMC9582376).
- **Technique:** **CycleGAN** used to synthesize TOF information from non-TOF PET, implemented two ways: **image space (IS)** — one model mapping non-TOF image → TOF image; and **sinogram/projection space (SS)** — seven separate models generating the seven TOF time bins from a non-TOF sinogram. Predicted TOF sinograms are then reconstructed.
- **Physics rationale recorded:** ideal TOF would localize the annihilation position along the line of response without reconstruction; in commercial TOF scanners measuring arrival-time differences enables **reduction of noise propagation**; TOF's main advantage is a **sensitivity gain defined as the total count ratio of TOF vs non-TOF PET at equal random noise (Budinger 1983)**. Benefits depend on coincidence timing resolution and patient size. Enables BGO-based (slow decay, non-TOF) scanners to approach LSO/LYSO TOF image quality.
- **Data/evidence type:** **retrospective** clinical — **140 brain [18F]FDG PET/CT** scans acquired June 2017–May 2019 at Geneva University Hospital; **67 males (73 ± 9 yrs), 73 females (72 ± 11 yrs)** with cognitive symptoms/possible neurodegenerative disease. Scanner **Siemens Biograph mCT**, coincidence time resolution **~530 ps**, native TOF sinogram with **13 time bins (0, ±1, ±2, ±3, ±4, ±5, ±6)**; here histogrammed into **7 bins (0, ±1, ±2, ±3)** via e7-tools. Clinical protocol: **20 min PET acquisition 35 min post-injection of 205 ± 10 MBq**; ultra-low-dose CT **120 kVp, 20 mAs** for attenuation correction; list-mode acquisition.
- **Metrics:** SSIM, RMSE, plus **28 radiomic features across 83 brain regions**; Bland & Altman SUV bias; malignant-lesion SNR/contrast/noise.
- **Quantitative results:**
  - Image similarity: IS **SSIM 0.99 ± 0.03, RMSE 0.12 ± 0.09**; SS **SSIM 0.98 ± 0.02, RMSE 0.16 ± 0.04**; non-TOF baseline **SSIM 0.97 ± 0.03, RMSE 0.22 ± 0.12**.
  - Quantification bias: lowest tracer-uptake-value bias **−0.02%** with 95% CI **−0.17% to +0.21%** for IS-generated TOF.
  - Malignant lesions (test set): **SNR improved ~10% (reference TOF), ~7% (IS), ~3% (SS)**; **noise reduced 22%, 16%, 7%** respectively; **contrast enhanced 15%, 13%, 4%** respectively.
  - Table 4 values: SNR Non-TOF **32.34 ± 29.21**, TOF **35.67 ± 37.18**, IS **34.76 ± 31.74**, SS **33.55 ± 25.11**; Contrast Non-TOF **3.22 ± 2.51**, TOF **3.71 ± 3.26**, IS **3.65 ± 3.10**, SS **3.34 ± 0.41**; Noise Non-TOF **0.31 ± 0.12**, TOF **0.24 ± 0.27**, IS **0.26 ± 0.1**, SS **0.29 ± 0.33**.
- **Counter-intuitive finding + explanation:** the authors hypothesized SS (seven per-bin models) would beat IS, but **image-space training outperformed projection space**, because non-TOF→TOF is an easier one-to-one image-to-image mapping than a projection-domain task.
- **Limitations:** brain-only; retrospective decimation/rebinning rather than true paired hardware acquisition; large SDs (e.g., noise 0.24 ± 0.27) indicate variability; radiomic-feature stability not fully established.

### Source 2 — Sanaat A, Shooli H, Ferdowsi S, Shiri I, Arabi H, Zaidi H. "DeepTOFSino: A deep learning model for synthesizing full-dose time-of-flight bin sinograms from their corresponding low-dose sinograms." NeuroImage, 2021; 245:118697. DOI 10.1016/j.neuroimage.2021.118697.
- **Technique:** **Residual network (ResNet)** DNNs trained separately to generate full-dose (FD) TOF bin sinograms from low-dose (LD) TOF bin sinograms; an extra ResNet synthesized FD images from LD images for **sinogram-space (SS) vs image-space (IS)** comparison. Reconstruction baseline algorithm named: **OP-OSEM (Poisson ordered subsets expectation maximization)**.
- **Data:** **140 clinical brain PET/CT** raw studies (normal and abnormal); LD TOF sinograms created by **5% undersampling of FD list-mode data**; TOF split into **7 bins (0, ±1, ±2, ±3)**. Evidence type: retrospective simulation by list-mode undersampling.
- **Quantitative results:**
  - **SSIM: IS 0.97 ± 0.01, SS 0.98 ± 0.01** vs reference LD images **0.86 ± 0.02**.
  - **PSNR: IS 33.70 ± 0.32 dB, SS 39.36 ± 0.21 dB** vs LD **31.12 ± 0.22 dB**.
  - Absolute average SUV bias: **SS 0.96 ± 0.95%**, **IS 1.40 ± 0.72%**.
  - Joint histogram: SS achieved **R² = 0.99, MSE = 0.019**; IS **R² = 0.97, MSE = 0.028**.
  - Bland & Altman: lowest SUV bias **−0.4%** with 95% CI **−2.6% to +1.9%** for SS.
  - Voxel-wise t-test found voxels with statistically significantly lower values in LD, IS and SS images compared to FD.
- **Conclusion:** sinogram-space (projection-domain) implementation gives higher image quality and lower bias than image-space — i.e., the domain choice matters and can reverse depending on task (contrast with Deep-TOF-PET above).

### Related TOF-DL work named (Mehranian et al.)
A. Mehranian, S.D. Wollenweber, M.D. Walker, K.M. Bradley, P.A. Fielding, M. Huellner, F. Kotasidis, K.-H. Su, R. Johnsen, F.P. Jansen et al., "Deep learning–based time-of-flight (TOF) image enhancement of non-TOF PET scans," European Journal of Nuclear Medicine and Molecular Imaging, 2022; 49(11):3740–3749 — vendor-side DL that enhances non-TOF scans toward TOF-like quality.

### Physical background on randoms / NECR relevant to acquisition-level noise suppression
Random-coincidence rate for a coincidence window τ from singles rates S₁, S₂: **R = 2τ·S₁·S₂**. The **delayed-window** method estimates randoms accurately but **adds statistical variance** to the corrected data, whereas **singles-based estimation** uses measured singles rates and injects less noise, thereby improving effective noise-equivalent count rate (NECR). Dead time and pile-up further limit high-activity acquisitions. No direct NECR improvement figure was reported for the DL TOF methods above — labeled as **unsupported/not quantified** in these sources.

## KEY FACTS
- Deep-TOF-PET (Sanaat et al., Hum Brain Mapp 2022;43(16):5032-5043, DOI 10.1002/hbm.26068) used CycleGAN to synthesize TOF from non-TOF brain PET in image space (IS) and sinogram space (SS).
- Deep-TOF-PET cohort: 140 retrospective brain [18F]FDG PET/CT (June 2017-May 2019, Geneva), 67 males aged 73 +/- 9 yrs and 73 females aged 72 +/- 11 yrs; Siemens Biograph mCT with ~530 ps coincidence timing resolution; 20 min acquisition 35 min after 205 +/- 10 MBq; ultra-low-dose CT 120 kVp / 20 mAs.
- Native Biograph mCT TOF sinogram has 13 time bins (0 to +/-6); the study rebinned to 7 TOF bins (0, +/-1, +/-2, +/-3).
- Deep-TOF-PET results: IS SSIM 0.99 +/- 0.03 / RMSE 0.12 +/- 0.09; SS SSIM 0.98 +/- 0.02 / RMSE 0.16 +/- 0.04; non-TOF SSIM 0.97 +/- 0.03 / RMSE 0.22 +/- 0.12.
- Reference TOF, IS-predicted and SS-predicted TOF improved lesion SNR by about 10%, 7% and 3%; reduced noise by 22%, 16% and 7%; and enhanced contrast by 15%, 13% and 4% respectively.
- Lesion SNR values: non-TOF 32.34 +/- 29.21, TOF 35.67 +/- 37.18, IS 34.76 +/- 31.74, SS 33.55 +/- 25.11; noise 0.31/0.24/0.26/0.29; contrast 3.22/3.71/3.65/3.34.
- Lowest tracer uptake bias in Deep-TOF-PET was -0.02% (95% CI -0.17% to +0.21%) for image-space generated TOF; image space outperformed projection space for this task.
- DeepTOFSino (Sanaat et al., NeuroImage 2021;245:118697, DOI 10.1016/j.neuroimage.2021.118697) used ResNet to synthesize full-dose TOF bin sinograms from low-dose ones created by 5% undersampling of list-mode data over 140 brain PET/CT studies.
- DeepTOFSino results: SSIM 0.98 +/- 0.01 (SS) and 0.97 +/- 0.01 (IS) vs 0.86 +/- 0.02 for LD; PSNR 39.36 +/- 0.21 dB (SS) and 33.70 +/- 0.32 dB (IS) vs 31.12 +/- 0.22 dB (LD).
- DeepTOFSino absolute average SUV bias 0.96 +/- 0.95% (SS) vs 1.40 +/- 0.72% (IS); Bland-Altman lowest SUV bias -0.4% (95% CI -2.6% to +1.9%) for SS; R^2 = 0.99 / MSE 0.019 (SS) vs R^2 = 0.97 / MSE 0.028 (IS).
- Domain superiority is task-dependent: sinogram space won for low-dose TOF up-sampling (DeepTOFSino) while image space won for non-TOF to TOF synthesis (Deep-TOF-PET).
- TOF sensitivity gain is defined as the total count ratio of TOF versus non-TOF PET at matched random noise (Budinger 1983); TOF primarily reduces noise propagation.
- Random coincidences scale as R = 2*tau*S1*S2; delayed-window randoms subtraction adds variance while singles-based estimation injects less noise and improves effective NECR.
- No NECR improvement figures were reported for either DL TOF method - quantitative NECR benefit remains unsupported/unmeasured in these primary sources.
- Mehranian et al., EJNMMI 2022;49(11):3740-3749 independently demonstrated deep learning-based TOF enhancement of non-TOF PET scans.

## Summary
CycleGAN/ResNet synthesis of TOF information from non-TOF or low-dose PET yields measured SNR (+3-10%), noise (-7-22%), contrast (+4-15%) and sub-1.5% SUV-bias gains in 140-study retrospective brain PET cohorts.

## Sources
- [primary] https://pmc.ncbi.nlm.nih.gov/articles/PMC9582376 (published: 2022-09-10)
- [primary] https://www.sciencedirect.com/science/article/pii/S105381192100811X (published: 2021-12)
- [secondary] https://www.diagnosticradphys.com/physicspulse/nuclear-medical-physics/pet-randoms-dead-time-necr (published: 2022-11)
