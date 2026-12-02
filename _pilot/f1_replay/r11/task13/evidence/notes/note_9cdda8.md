# LMPDnet deep unrolled primal-dual TOF list-mode PET reconstruction: full comparison tables vs LM-OSEM/LM-EMTV/LM-SPDHG(-TV)/FastPET-2D

## Metadata
- **Note ID**: `9cdda8`
- **Task ID**: `T2-T4`
- **Tags**: `reconstruction`, `unrolled`, `learned_primal_dual`, `TOF`, `list_mode`, `LMPDnet`, `FastPET`, `quantitative`, `CNRS`, `Siemens_Quadra`
- **Quality Score**: 93/100
- **Created**: 2026-11-26T03:36:39

## Content
## Content

**Study**: "Deep unrolled primal dual network for TOF-PET list-mode image reconstruction" (LMPDnet), arXiv:2410.11148v1 (posted 2024-10-15), code at https://github.com/RickHH/LMPDnet. Directly addresses the data-driven / model-driven / unrolled reconstruction paradigm question with head-to-head quantitative tables on both simulation and patient-derived list-mode data.

### Taxonomy of deep-learning PET reconstruction as stated by the authors
- **Data-driven / end-to-end**: direct image-to-image or histogram-to-image networks; the authors note deep unrolled methods generalise better than "end-to-end direct learning techniques".
- **Model-based deep learning (MoDL)**: good interpretability, but limited for TOF because TOF sinograms impose a substantial storage burden, and mainstream CNNs cannot process binary list-mode data.
- **Deep unrolled (algorithm-unrolling)**: Learned Primal Dual (LPD) replaced the proximal operators of the primal-dual hybrid gradient (PDHG) algorithm with CNNs, embedding the forward/backward projectors in an end-to-end unrolled network; validated previously on CT, CS-MRI and PET. LPD is hard to apply to TOF list-mode because (1) list-mode system-matrix dimensions depend on count rate so the matrix cannot be precomputed/stored, and (2) CNN operators cannot directly consume a binary event list.
- **Prior TOF list-mode DL work named**: FastPET (Whiteley et al. — converts list-mode to a histogram before the network; extended by Kibo & Fumio with directional information), BP-Net (Li et al. — list-mode back-projection into image domain, at the cost of reduced spatial/temporal sampling), LM-DIPRecon (LM-DRAMA + deep image prior, direct list-mode reconstruction but WITHOUT TOF).
- **Classical iterative list-mode baselines compared**: LM-OSEM, TV-regularised LM-EM (LM-EMTV), LM-SPDHG, TV-regularised LM-SPDHG (LM-SPDHG-TV), FastPET-2D.

### LMPDnet architecture (explicit)
- Unrolled into **8 phases**; each phase = a **dual module** updating the list-mode-domain variable and a **primal module** updating the image-domain variable. Phase inputs: list-mode variable, image variable, and the measurement list-mode data.
- Dual module: image variable forward-projected with the CUDA-accelerated **TOF list-mode projection operator**, concatenated with measurement and list-mode variable, processed by a fully-connected net of **three linear layers with PReLU** (two hidden linear layers with **64 and 16** features).
- Primal module: back-projected output concatenated with the image variable and fed to a **CNN of five convolutional layers, kernel size 3×3, Batch Normalisation and PReLU**, encoder–decoder channel sequence **2, 64, 128, 256, 64, 1**.
- TOF weights modelled with a Gaussian distribution; Joseph projection method; system matrix computed **on-the-fly** with dynamic-access strategy to limit memory.
- Training: PyTorch 1.6, NVIDIA GTX TITAN X (24 GB), Adam, MSE loss, batch size 1 (memory-limited), 500 epochs, best-validation-loss model retained. Baselines: subsets 4 for LM-OSEM/LM-EM-TV, 224 for LM-PDHG variants; 15 iterations for LM-OSEM/LM-EM-TV (converged), 5 iterations for LM-SPDHG variants; TV parameter 2.0 (LM-EM-TV) and 0.20 (LM-SPDHG-TV); step-size ratio 0.999; FastPET-2D learning rate with batch size 32 and 2000 epochs.

### Simulation dataset and results
- **20 BrainWeb 3D brain phantoms** → 2D ¹⁸F-FDG PET: tissue-segmented GM/WM/CSF/skull/skin with random uptake values; 15 spherical hot lesions radius 2–8 mm at 1.5×GM uptake (value 144) and cold lesions at 0.5×WM (48.0); image matrix 334×334×127, voxel 2.086×2.086×2.031 mm; 20 non-contiguous slices per phantom from three orthogonal views; images resized to 128×128; limited spatial resolution and attenuation incorporated plus flat contamination mimicking randoms+scatter at a **contamination fraction of 20%**; cylindrical scanner of 28 modules × 16 crystals, radial crystal width 4 mm; sinogram dimension 3572×24×17.
- Sweeps: counts **1e5 / 3e5 / 1e6**; TOF resolution **200 / 300 / 400 ps**; TOF bins **5 (bin size 51 mm) / 11 (23.2 mm) / 17 (15 mm)**. Total 1200 list-mode image pairs per count level and TOF resolution; split 17 brain samples (1020 pairs) train / 2 samples (120 pairs) test / 1 sample (60 pairs) validation.
- **Table I — PSNR (dB ± SD) / SSIM by count level**:
  - Count 1e6: LM-OSEM 20.55±2.01 / 0.877±0.037; LM-EMTV 20.93±1.88 / 0.900±0.027; LM-SPDHG 21.80±1.92 / 0.922±0.024; LM-SPDHG-TV 21.86±2.01 / 0.928±0.021; FastPET-2D 21.36±3.17 / 0.890±0.085; **LMPDnet 24.30±2.45 / 0.957±0.023**.
  - Count 3e5: LM-OSEM 20.08±2.25 / 0.855±0.050; LM-EMTV 20.56±2.06 / 0.886±0.035; LM-SPDHG 21.21±2.08 / 0.902±0.028; LM-SPDHG-TV 21.24±2.06 / 0.911±0.027; FastPET-2D 20.72±2.96 / 0.876±0.086; **LMPDnet 22.22±2.15 / 0.933±0.025**.
  - Count 1e5: LM-OSEM 19.17±2.48 / 0.8070±0.073; LM-EMTV 19.91±2.39 / 0.857±0.056; LM-SPDHG 19.39±1.67 / 0.881±0.027; LM-SPDHG-TV 19.89±1.60 / 0.897±0.039; FastPET-2D 19.94±2.71 / 0.856±0.082; **LMPDnet 20.66±1.90 / 0.907±0.029**.
- **By TOF resolution (count 3e5)**: 200 ps → LMPDnet 22.22±2.15 / 0.933±0.025; 300 ps → 21.62±2.07 / 0.923±0.027; 400 ps → 21.29±1.88 / 0.906±0.031 (best in every column; next-best LM-SPDHG-TV 21.24/0.911, 21.13/0.911, 21.06/0.903).
- **By number of TOF bins (count 3e5)**: 17 bins → 22.22±2.15 / 0.933±0.025; 11 bins → 21.90±2.07 / 0.928±0.025; 5 bins → 21.35±1.98 / 0.918±0.027 (again best; LM-SPDHG-TV 21.24/0.911, 21.19/0.917, 21.09/0.911).
- Bias–variance: CRC–STD and bias–STD curves over increasing phases/iterations showed LMPDnet attaining the **highest tumour CRC and lowest image bias while STD stayed nearly constant**, whereas traditional methods raised CRC (or lowered bias) only together with rising STD; EM-TV was the best traditional method for CRC and SPDHG-TV the best for bias-variance. Realisations = 5; two tumour ROIs as targets, eight four-pixel-diameter background spheres in white matter.

### Clinical-data experiment
- **Forty patients' ¹⁸F-FDG total-body datasets from a Siemens Biograph Vision Quadra**; 30 brain samples train / 5 test / 5 validation, plus **5 thorax samples held out purely for generalisation testing**; 40 slices per brain sample, 128×128 images, global min–max normalisation; low-count generated by forward projection and down-sampling to **3e5 counts, 200 ps TOF, 17 TOF bins**.
- **Mean CNR (contrast-to-noise ratio)**: LM-OSEM **4.474**, LM-EMTV **4.249**, LM-SPDHG **4.930**, LM-SPDHG-TV **4.651**, FastPET-2D **4.732**, **LMPDnet 5.983** — significantly higher than all comparators, **P < 0.05**.
- LMPDnet gave better structural recovery and clearer detail in high-uptake regions versus high-count EM reference; best PSNR/SSIM on clinical low-count data too.
- Generalisation: trained ONLY on brain data, LMPDnet still reconstructed thorax data well, and generalised markedly better than FastPET-2D on a different tracer (**C-11 DASB**, listed in the paper as C11-DASBSB) with the same small training set.
- Per-phase outputs: first phase shows pronounced radial streak artifacts that progressively vanish with more phases while structural detail improves.
- Inference speed competitive with LM-OSEM (GPU-accelerated for all methods; Table VI).

### Limitations stated by the authors
- On-the-fly list-mode system matrix still consumes large memory because it scales with count number → **batch size forced to 1** for 1e6-count experiments and **4–5 days of training on an NVIDIA TITAN X** for thousands of data points.
- Experiments are **2D** (FastPET had to be re-implemented as FastPET-2D); no 3D whole-body validation yet.
- Trained/tested on simulated contamination rather than fully corrected measured data; single-centre patient data.

## NAMES MENTIONED
- LMPDnet (proposed deep unrolled primal dual network)
- Learned Primal Dual (LPD)
- PDHG / SPDHG (stochastic primal dual hybrid gradient)
- MoDL (model-based deep learning)
- FastPET / FastPET-2D (Whiteley et al.)
- BP-Net (Li et al.)
- LM-DIPRecon
- LM-DRAMA (list-mode dynamic row action maximum likelihood)
- Deep image prior (DIP)
- LM-OSEM, LM-EM-TV / LM-EMTV, LM-SPDHG, LM-SPDHG-TV
- BrainWeb phantom library
- Siemens Biograph Vision Quadra total-body PET
- C-11 DASB tracer dataset
- Total-state-updating permutation-free stochastic optimization (related PET unrolled lineage cited elsewhere)

## KEY FACTS
- LMPDnet (arXiv:2410.11148, 2024-10-15) is a deep unrolled primal-dual network that reconstructs TOF-PET directly from list-mode events; code public at github.com/RickHH/LMPDnet.
- Unrolled into 8 phases; dual module = 3 linear layers with PReLU (hidden widths 64 and 16), primal module = 5 conv layers, 3×3 kernels, BatchNorm + PReLU, channels 2-64-128-256-64-1.
- TOF list-mode forward/back projectors embedded in the network and computed on-the-fly via CUDA/Joseph method with dynamic access, because list-mode system-matrix size depends on count rate.
- Simulation: 20 BrainWeb phantoms, 15 hot lesions radius 2–8 mm, contamination fraction 20%, counts 1e5/3e5/1e6, TOF 200/300/400 ps, TOF bins 5(51 mm)/11(23.2 mm)/17(15 mm), 1200 pairs per condition, split 1020/120/60.
- Best-count result (1e6 counts): LMPDnet PSNR 24.30±2.45 dB, SSIM 0.957±0.023 vs LM-SPDHG-TV 21.86±2.01 / 0.928±0.021 and LM-OSEM 20.55±2.01 / 0.877±0.037.
- Low-count result (1e5 counts): LMPDnet 20.66±1.90 dB / 0.907±0.029 vs LM-OSEM 19.17±2.48 / 0.8070±0.073.
- At 3e5 counts LMPDnet was best for every TOF resolution (200 ps 22.22/0.933; 300 ps 21.62/0.923; 400 ps 21.29/0.906) and every TOF-bin count (17: 22.22/0.933; 11: 21.90/0.928; 5: 21.35/0.918).
- Clinical: 40 patient 18F-FDG total-body studies on Siemens Biograph Vision Quadra, down-sampled to 3e5 counts / 200 ps / 17 TOF bins; 30 brain train, 5 test, 5 validation, 5 thorax for generalisation.
- Mean CNR on clinical data: LMPDnet 5.983 vs LM-SPDHG 4.930, FastPET-2D 4.732, LM-SPDHG-TV 4.651, LM-OSEM 4.474, LM-EMTV 4.249 (P<0.05).
- LMPDnet reached highest CRC and lowest bias with essentially constant standard deviation as phases increased; conventional methods traded CRC/bias against noise.
- Generalised to thorax and to a different tracer (C-11 DASB) despite brain-only training, outperforming FastPET-2D.
- Limitations: 2D only; batch size 1 at 1e6 counts; 4–5 days training on a TITAN X; inference speed comparable to LM-OSEM.

## Summary
LMPDnet deep unrolled primal-dual network for TOF list-mode PET beats LM-OSEM/LM-EMTV/LM-SPDHG(-TV)/FastPET-2D across count levels (PSNR 24.30 dB/SSIM 0.957 at 1e6 counts), TOF resolutions and bin numbers, with mean CNR 5.983 vs 4.249-4.930 on 40 Siemens Quadra patient studies.

## Sources
- [primary] https://arxiv.org/html/2410.11148v1 (published: 2024-10-15)
- [primary] https://github.com/RickHH/LMPDnet
