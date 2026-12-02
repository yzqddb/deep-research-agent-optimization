# Supervised vs unsupervised whole-body PET denoising benchmark (Kruzhilov 2024): architectures + SUV/SSIM numbers

## Metadata
- **Note ID**: `6fce36`
- **Task ID**: `T2-T4`
- **Tags**: `post_processing`, `denoising`, `supervised`, `unsupervised`, `CycleGAN`, `MedNeXt`, `quantitative`
- **Quality Score**: 90/100
- **Created**: 2026-11-26T03:21:52

## Content
## Content
**Source:** Kruzhilov I, Kudin S, Vetoshkin L, Sokolova E, Kokh V. "Whole-body PET image denoising for reduced acquisition time." Frontiers in Medicine, 2024-09-30; 11:1415058. DOI 10.3389/fmed.2024.1415058 (received 2024-04-09, accepted 2024-08-30). Head-to-head benchmark of supervised vs unsupervised PET denoisers.

### Objective / task framing
Task = "PET/CT acceleration": take a low-time (LT)/low-dose (LD) reconstructed whole-body FDG-PET image and predict the full-time (FT) standard-exposure image. Reducing acquisition time is stated to be *equivalent* to reducing administered activity — both are noise-reduction tasks. Indicated for whole-body PET-CT in primary staging and dynamics assessment of adenocarcinoma (ki67 > 20%) and melanoma.

### Data & protocol
- **212 studies / 56,908 images**, injected activity **7 MBq/kg**, scanner **GE Discovery 710**; split 212 = 160 train + 26 + 26.
- FT reference = **90 s per bed position**; LT inputs = **30 s and 60 s per bed position**.
- Metrics: 2D **RMSE, SSIM**; 3D **SUVpeak/SUVmax error** over ROIs (median bias, IQR), plus (1 − R²).

### Architectures compared (exact names)
Supervised: **2D and 2.5D ResNet, Unet, SwinIR; 3D MedNeXt; 3D UX-Net**. Unsupervised/unpaired: **CycleGAN** (with identity loss and image-prior losses) and **pix2pix**.

### Headline quantitative result
Best model = **3D MedNeXt**: for **30-s** denoising it improved **SSIM by 38.2%** and **RMSE by 28.1%** versus the original degraded 90-s-equivalent reduced-time PET; for **60-s** denoising **SSIM +16.9%, RMSE +11.4%**, while also reducing SUVmax discrepancy dispersion.

### SUV tables (verbatim, units as printed)
**60 s vs 90 s** — SUVpeak [(1−R²)×10⁻³ | median bias×10⁻³ | IQR×10⁻²] then SUVmax [(1−R²)×10⁻³ | median bias×10⁻² | IQR×10⁻¹]:
- 60 vs 90 raw: 2.19 | −0.2 | 5.92 || 5.93 | −5.95 | 2.489
- Gaussian convolution: 2.2 | 1.3 | 6.46 || 16.4 | 3.01 | 2.545
- SwinIR 1 ch: 2.4±0.11 | 6.6±2.5 | 5.6±0.27 || 3.8±0.47 | 6.6±1.3 | 2.47±0.48
- UNet 1 ch: 2.0±0.15 | 3.0±9.0 | 5.4±0.7 || 5.4±0.4 | 2.9±1.5 | 2.41±0.32
- ResNet 1 ch: 2.1±0.021 | 5.36±4.9 | 5.6±0.6 || 5.3±0.25 | 2.9±2.7 | 2.16±0.29
- SwinIR 5 ch: 2.28 | 10.1 | 5.65 || 4.36 | 8.62 | 2.317
- CycleGAN supervised: 2.1±0.05 | −0.06±3.4 | 5.6±0.4 || 5.5±0.3 | −1.3±0.9 | 2.41±0.08
- CycleGAN unsupervised: 2.07±0.04 | 0.3±2.3 | 5.4±0.4 || 5.7±0.4 | −1.0±1.2 | 2.49±0.21

**30 s vs 90 s** — SUVpeak [(1−R²)×10⁻² | median bias×10⁻² | IQR×10⁻²] then SUVmax [(1−R²)×10⁻² | median bias×10⁻² | IQR×10⁻¹]:
- 30 vs 90 raw: 8.48 | 1.52 | 12.62 || 3.061 | −21.78 | 5.031
- Gaussian convolution: 9.53 | 0.85 | 11.12 || 8.282 | 9.71 | 4.667
- SwinIR 1 ch: 7.8 | 2.6 | 9.07 || 1.8 | 16.2 | 3.5
- ResNet 1 ch: 8.8±1.9 | 1.7±1.1 | 10.7±0.6 || 2.1±0.5 | 11.0±12.0 | 3.5±0.9
- Unet 1 ch: 9.0±1.6 | 2.0±2.4 | 10.3±0.9 || 19.6±4.4 | 13.1±1.9 | 3.8±0.7
- SwinIR 5 ch: 10.93 | 2.65 | 10.37 || 2.933 | 19.92 | 3.845
- CycleGAN supervised: 8.0±0.5 | 1.8±0.5 | 10.6±0.3 || 2.1±0.21 | 6.2±4.0 | 3.4±0.28
- CycleGAN unsupervised: 7.6±0.25 | 1.3±1.2 | 10.9±0.6 || 2.1±0.37 | 2.4±1.6 | 3.8±0.5

Observation: raw 30-s shows large SUVmax median bias (−21.78×10⁻²) which denoisers reduce; unsupervised CycleGAN matched/beat several supervised CNNs on (1−R²) but not on SSIM/RMSE versus MedNeXt.

### Comparative literature table (Table 1) — enumerates prior low-count PET denoising work
| Reference | Input data, N | Architecture | Low/full count | Scanner | Metrics |
|---|---|---|---|---|---|
| Sanaat et al. | Brain sinograms, 140 | 3D Unet | –, 20 min | Siemens biograph mCT | RMSE, SSIM, PSNR, SUV* bias STD |
| Sanaat et al. | Whole body, 100 | Cycle GAN, ResNet | 3 min, 27 min | Siemens biograph mCT | RMSE, SSIM, PSNR, visual eval, SUV* bias STD, R2 |
| Sanaei et al. | Brain, head, neck, 140 | Nifty Net, High ResNet | 2–4%, 6%, 100% | Siemens biograph 6 | SSIM, PSNR, RMSE, SUVmean bias |
| Weyts et al. | Whole body, 195 | Subtle PET 2.5D Unet | 45 s, 90 s | Philips VEREOS | SULmax, SULpeak, median IQR, visual eval |
| Bonardel et al. | Whole body, 100 | Subtle PET 2.5D Unet | 33%, 50%, 100% | GE Discovery MI 4/710, IQ4 | CRS, BV, CNR, SUVmax, visual eval |
| Yang et al. | Brain, 15000 images | Cycle GAN supervised, quasi-supervised | — | — | RMSE, SSIM, PSNR |
| Jang et al. | Whole body, 112 | Unet, Swin, Restormer | 25%, 100% | GE DMI | SSIM, PSNR, CNR |
| Yu et al. | Whole body, 377=302+15+50 | 2D, 3D DDPM, 3D UNet | 5%, 100% | Siemens Biograph Vision Quadra | SSIM, PSNR |
| This study | Whole body, 212=160+26+26 | SwinIR, ResNet, Unet, 3D MedNeXt, 3D UX-Net, CycleGAN image prior | 30 s, 60 s, 90 s | GE Discovery 710 | RMSE, SSIM, IQR, SUVmax, SUVpeak median bias |

### Additional named methods recorded from this source's related-work
- Zhou et al., Med Image Anal 2020;65:101770 — first CycleGAN application to whole-body low-dose FDG PET denoising; CycleGAN outperformed Unet and Unet-GAN on PSNR for all body parts.
- Sanaat et al., J Nucl Med 2020;61:1388–1396 — **projection-space** (sinogram) DL low-dose brain PET improves performance over image-space implementation.
- Onishi et al., IEEE TRPMS 2023;8:348–356 — self-supervised pre-training for **Deep Image Prior**-based robust PET denoising.
- Diffusion models: Shen et al. MICCAI 2023:270–278 (score-based diffusion probabilistic models); Yu et al. 2024 (3D DDPM whole-body, 5% counts); Pan et al. 2024 (**PET consistency model**, high-efficiency DDPM, Proc SPIE Medical Imaging 2024).
- Spuhler et al., Med Phys 2020;47:4928–4938 — dilated CNN full-count recovery from low-count images.
- Sano et al., Biomed Phys Eng Express 2021;7:025014 — residual U-Net denoising of PET for proton therapy.
- Zeng et al. MICCAI 2022:516–526 — **3D CVT-GAN** (convolutional vision transformer GAN) for PET reconstruction.
- Zhang Q et al., EJNMMI Physics 2024;11:1 — multimodal AI reducing pediatric total-body PET/CT scan time.
- Maus J et al., EJNMMI Physics 2024;11:58 — **deep learning based bilateral filtering for edge-preserving denoising of respiratory-gated PET**.
- Schaefferkoetter et al., Med Phys 2019;46:2638–2645 — low-dose PET emulation by decimating high-statistics scans (the standard retrospective simulation paradigm).
- Schaefferkoetter et al., EJNMMI Res 2020;10:1–11 — CNNs for improving image quality with noisy PET data.
- Liu J et al., PET Clin 2021;16:553–76 — AI-based image enhancement in PET (noise reduction and resolution enhancement) review.
- Non-contrast CT alone can differentiate regions with different FDG uptake and simulate PET images; random-forest models on radiomic features of simulated PET predicted three clinical outcomes.
- Context statistic: average PET scans per 1,000 people = **3.3 in EU25**, max **10.2 in Denmark** (OECD/EU Health at a Glance: Europe 2020).

### Limitations stated
Prior studies lack level-playing-field comparisons (especially supervised vs unsupervised), use different datasets/time frames/metrics; some report only RMSE-type similarity without SUV quantification. Undisclosed CycleGAN backbones in earlier literature confound attribution of gains to the unsupervised scheme vs architecture. The authors' own study is retrospective/decimation-based with no prospective reader or lesion-detectability endpoint.

## KEY FACTS
- Kruzhilov et al., Front Med 2024-09-30;11:1415058 (DOI 10.3389/fmed.2024.1415058): benchmark on 212 studies / 56,908 images, 7 MBq/kg, GE Discovery 710, 90 s/bed reference vs 30 s and 60 s/bed inputs.
- Best model = 3D MedNeXt: +38.2% SSIM and +28.1% RMSE at 30-s denoising; +16.9% SSIM and +11.4% RMSE at 60-s denoising.
- Supervised architectures tested: 2D/2.5D ResNet, Unet, SwinIR, 3D MedNeXt, 3D UX-Net; unsupervised: CycleGAN (identity + image-prior losses), pix2pix.
- Raw 30 s vs 90 s SUVmax median bias = -21.78 x10^-2; unsupervised CycleGAN reduced it to 2.4 +/- 1.6 x10^-2; supervised CycleGAN to 6.2 +/- 4.0 x10^-2.
- At 60 s, supervised CycleGAN gave lowest SUVpeak median bias (-0.06 +/- 3.4 x10^-3).
- Gaussian convolution post-filter was worst for SUVmax agreement at 60 s ((1-R^2)=16.4 x10^-3) despite lowering bias.
- ResNet outperformed Unet (consistent with Sanaat et al.); Unet 1-channel at 30 s had poor SUVmax agreement ((1-R^2)=19.6 x10^-2).
- First CycleGAN whole-body PET denoising: Zhou et al., Med Image Anal 2020;65:101770, beat Unet and Unet-GAN on PSNR across all body parts.
- Projection-space (sinogram) DL denoising outperforms image-space: Sanaat et al., J Nucl Med 2020;61:1388-1396.
- Self-supervised option: Onishi et al., IEEE TRPMS 2023;8:348-356 (self-supervised pre-training + Deep Image Prior PET denoising).
- Diffusion-model PET denoisers named: score-based diffusion (Shen et al. MICCAI 2023:270-278), 3D DDPM whole-body at 5% counts (Yu et al. 2024, Siemens Biograph Vision Quadra, N=377), PET consistency model (Pan et al. 2024).
- SubtlePET (Philips) 2.5D Unet evaluated by Weyts et al. (45 s vs 90 s, N=195, SULmax/SULpeak) and Bonardel et al. (33%/50%/100%, N=100).
- Deep learning bilateral filtering used for edge-preserving denoising of respiratory-gated PET: Maus et al., EJNMMI Physics 2024;11:58.
- Standard evidence paradigm is retrospective count decimation of one full scan (Schaefferkoetter et al., Med Phys 2019;46:2638-2645), not prospective ultra-low-count acquisition.
- Limitation: no prospective clinical reader or lesion-detectability endpoint; metrics limited to RMSE/SSIM/SUV bias/IQR.

## Summary
Benchmark of supervised (ResNet/Unet/SwinIR/3D MedNeXt/UX-Net) vs unsupervised (CycleGAN/pix2pix) whole-body PET denoisers at 30/60/90 s per bed, with 3D MedNeXt best (+38.2% SSIM, +28.1% RMSE at 30 s).

## Sources
- [primary] https://www.frontiersin.org/journals/medicine/articles/10.3389/fmed.2024.1415058/full (published: 2024-09-30)
