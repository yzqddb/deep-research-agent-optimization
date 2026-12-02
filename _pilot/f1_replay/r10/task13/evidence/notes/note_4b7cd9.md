# Azimi et al. 2024 — U-Net joint partial-volume correction + denoising for standard/low-dose PET/CT (quantitative results)

## Metadata
- **Note ID**: `4b7cd9`
- **Task ID**: `task13`
- **Tags**: `PET`, `deep-learning`, `partial-volume-correction`, `denoising`, `U-Net`, `low-dose`
- **Quality Score**: 85/100
- **Created**: 2026-11-26T03:27:14

## Content
## Content
Mohammad-Saber Azimi, Alireza Kamali-Asl, Mohammad-Reza Ay, Navid Zeraatkar, Mahboubeh-Sadat Hosseini, Amirhossein Sanaat, Habibollah Dadgar, Hossein Arabi, "Deep learning-based partial volume correction in standard and low-dose positron emission tomography-computed tomography imaging," Quantitative Imaging in Medicine and Surgery 2024-01-04;14(3):2146-2164, DOI 10.21037/qims-23-871, PMID 38545051, PMCID PMC10963814.

**Objective**: Build a DL framework predicting partial-volume-corrected full-dose (FD+PVC) images from either standard-of-care or low-dose (LD) PET WITHOUT any anatomical (MRI) input, jointly performing PVC + denoising. Limited intrinsic PET resolution causes bias for structures comparable to system PSF FWHM and blurred edges/spill-in/spill-out.

**Method**: Modified encoder-decoder U-Net trained with LD or FD PET as input and FD+PVC as target. Six post-reconstruction PVC methods generated targets: geometric transfer matrix (GTM), multi-target correction (MTC), region-based voxel-wise (RBV), iterative Yang (IY), reblurred Van-Cittert (RVC), Richardson-Lucy (RL). First four region-based (need anatomy/ROIs); last two deconvolution-based voxel-level. Evaluation: PSNR, RMSE, SSIM, relative bias (RB), absolute relative bias (ARB). Only CT used for attenuation/scatter correction in setup.

**Quantitative results (error of DL prediction vs each FD+PVC benchmark, SSIM/RMSE)**:
- GTM: SSIM 0.63 (LD input), 0.29 (FD input).
- IY: SSIM 0.63 (LD), 0.67 (FD).
- RBV: SSIM 0.57 (LD), 0.65 (FD).
- RVC: SSIM 0.89 (LD), 0.94 (FD) — best agreement.
- MTC: large quantitative errors, RMSE 2.71 (LD), 2.45 (FD).
- RL: RMSE 5.0 (LD), 3.27 (FD) — largest errors.
Conclusion: framework effectively performs joint denoising + PVC for both LD and FD inputs; useful when MRI unavailable (PET/CT routine).

**Contextual citations preserved**: Xu et al. fully convolutional encoder-decoder residual net estimating standard-dose from ultra-low-dose outperforming NLM and BM3D on PSNR/SSIM/RMSE (arXiv:1712.04119); Cui et al. unsupervised DL PET denoising using noisy input + prior image as instructional labels, outperforming Gaussian, NLM, and block-matching 4D filters (Eur J Nucl Med Mol Imaging 2019;46:2780-89, PMID 31468181); Boussion et al. RL/RVC deconvolution + wavelet denoising improving tissue delineation without sacrificing functional info; Matsubara et al. deepPVC (MR + 11C-PiB PET → PVC maps, EJNMMI Phys 2022;9:50); Shiri et al. Deep-JASC joint attenuation-scatter DL residual network (EJNMMI 2020;47:2533-48); Laurent et al. PET scatter estimation with DL U-Net architecture (Phys Med Biol 2023, DOI 10.1088/1361-6560/ac9a97); attention-based CNN joint denoising+PVC (Azimi et al. NSS/MIC 2021); Xu et al. joint segmentation/denoising/PVC analytical framework (Med Image Anal 2018;46:229-43); PETPVC toolbox (Thomas et al. PMB 2016;61:7975-93); systematic review/meta-analysis of PVC impact in oncological PET (Cysouw et al. EJNMMI 2017;44:2105-16).

**Limitations noted**: PVC method-dependent errors (region-based MTC and RL hardest to reproduce); training targets inherit biases of conventional PVC; study retrospective/simulation-augmented; no prospective clinical outcome data.

## KEY FACTS
- Azimi et al., QIMS 2024-01-04;14(3):2146-2164, DOI 10.21037/qims-23-871, PMC10963814 — modified encoder-decoder U-Net predicts FD+PVC images from standard-dose or low-dose PET without anatomical/MRI input.
- Six PVC benchmarks: GTM, MTC, RBV, iterative Yang (IY), reblurred Van-Cittert (RVC), Richardson-Lucy (RL).
- DL-vs-benchmark SSIM: RVC 0.89 (LD)/0.94 (FD); IY 0.63/0.67; RBV 0.57/0.65; GTM 0.63/0.29.
- Largest quantitative errors: MTC RMSE 2.71 (LD)/2.45 (FD); RL RMSE 5.0 (LD)/3.27 (FD).
- Metrics used: PSNR, RMSE, SSIM, relative bias, absolute relative bias.
- Joint denoising + PVC claimed effective for LD→FD; applicable to PET/CT where MRI is absent.
- Cited comparator: Cui et al. unsupervised DL denoising beat Gaussian, NLM, block-matching 4D filters (EJNMMI 2019;46:2780-89).
- Evidence type: retrospective/simulated benchmarks; no prospective clinical validation.

## Summary
U-Net framework for joint DL partial volume correction + low-dose denoising of PET/CT without anatomical data, with per-method SSIM/RMSE results (RVC best: SSIM 0.89-0.94; RL worst: RMSE 5.0).

## Sources
- [primary] https://pmc.ncbi.nlm.nih.gov/articles/PMC10963814/ (published: 2024-01-04)
