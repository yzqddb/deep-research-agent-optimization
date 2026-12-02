# ## Content

## Metadata
- **Note ID**: `d8ff17`
- **Task ID**: `T2-T4`
- **Tags**: `post_processing`, `denoising`, `unsupervised`, `Noise2Void`, `blind_spot`, `U-Net`, `transfer_learning`, `MR_guided`, `brain_PET`, `quantitative`
- **Quality Score**: 94/100
- **Created**: 2026-11-26T03:34:21

## Content
## Content
**Primary source:** Song T-A, Yang F, Dutta J. "Noise2Void: Unsupervised Denoising of PET Images." **Physics in Medicine and Biology, 2021-11-01; 66(21):214001.** DOI 10.1088/1361-6560/ac30a0 (PMID 34663767, PMCID PMC8563445). University of Pennsylvania / NYU group.

**Objective / technical problem solved:** Supervised DL PET denoisers need paired noisy–clean training images, which do not exist clinically; and even when emulated, best-case performance requires training and deployment data with consistent noise/resolution characteristics — rarely true for clinical PET. Noise2Noise (N2N) removes the clean-target requirement but still needs ≥2 independent noise realizations of the same scene (Chan et al. 2019; Yie et al. 2020 in PET). This work adapts **Noise2Void (N2V)** (Krull et al., CVPR 2019) to PET so that training uses **only a single noisy image**, with no pairs and no multiple realizations.

**Mechanism (blind-spot network):** A conventional network given the same noisy image as input and target would learn the identity map. N2V applies a **mask on each input patch excluding the central pixel**, forcing the network to infer the center value from neighboring pixels only; since noise is spatially independent but signal is structured, the network learns to denoise. For efficiency, following the original N2V paper, **5% of pixels in each patch are randomly masked** rather than only the center.

**Architecture (exact details as published):** **U-Net** (Ronneberger et al. 2015) implemented as blind-spot network with **three resolution levels**; first conv layer **64 filters of 3×3**; filter count **doubles after each downsampling step** done by **2×2 max-pooling**; output layer **1 filter**; every conv followed by **ReLU** except the last; convolution **stride 1, padding 1 voxel**. Training loss = **L2**: Φ(x̂|x_input) = ‖x̂ − x_input‖² over N voxels.

**Four N2V variants tested (exact names):**
- **N2V** — trained from scratch per subject, noisy PET as sole input, no pretraining.
- **N2V-MR** — trained from scratch per subject, with an **anatomical (MR) image patch as an additional input channel**.
- **N2V-PT** — **group-level pretraining** on a population of noisy images then **per-subject fine-tuning**, PET-only input.
- **N2V-PT-MR** — pretrained + fine-tuned + anatomical MR second channel.
Comparators: Gaussian filtering, anatomically-guided non-local means (**NLM-MR**), **BM4D** (block-matching and 4D filtering), and **N2N** as the self-supervised upper benchmark.

**Data / evidence types:**
1. **Simulation:** **BrainWeb digital phantom** (no noise-free ground truth needed for training; used for PSNR/SSIM vs noiseless phantom). Simulated photon-count levels: **100M, 50M, 25M, 12.5M counts**.
2. **Clinical:** human brain PET/MR imaging datasets. Gold-standard reference for PSNR = **low-noise image formed by averaging 6 time-frames**; N2N's two noise realizations were the **3rd and 4th time-frames**.

**Quantitative results (exact, dB units):**
*Simulation, lowest noise (100M counts), mean PSNR:* **N2V-PT-MR 21.41 dB**, **N2V-PT 21.37 dB**, **N2V-MR 21.37 dB**, **BM4D 21.22 dB**, vanilla **N2V 20.92 dB**, **NLM-MR 20.32 dB**, **Gaussian 20.30 dB**.
*Simulation, highest noise (12.5M counts), mean PSNR:* **N2V-PT-MR 18.38 dB**, **N2V-PT 18.24 dB**, **N2V-MR 18.21 dB**, **N2V 17.94 dB**, versus **BM4D 17.72 dB**, **NLM-MR 17.64 dB**, **Gaussian 17.58 dB**. Margins of improvement over conventional filters **increase as noise increases**. N2N had the strongest PSNR at all noise levels (it uses two realizations).
*Clinical mean PSNR:* **N2V-PT-MR 32.42 dB > N2V-PT 32.25 dB > N2V-MR 32.11 dB > N2V 31.92 dB**, compared with **BM4D 32.06 dB**, **NLM-MR 31.75 dB**, **Gaussian 30.68 dB**; N2N highest overall.
*SSIM:* In simulation, **N2V-PT-MR and N2V-MR (anatomically guided) gave the strongest SSIM of ALL methods including N2N** — but the authors attribute this partly to the high consistency between BrainWeb phantom and the MR image. In clinical data, N2N had highest SSIM overall and all N2V variants beat the non-DL denoisers.
*Qualitative/bias observations:* Gaussian blurred at all noise levels; BM4D performance "sharply declined" at 12.5M counts with severe gray-matter degradation; N2V-PT/MR produced smoother, less pixellated textures; MR guidance reduced white-matter variability; **N2V-MR, N2V-PT and N2V-PT-MR showed smaller negative differences (less underestimation of activity) in gray matter ROIs** than N2V, NLM-MR, BM4D and Gaussian at both noise extremes. Sharper gray-matter features seen in BM4D/NLM-MR were judged more likely noise patterns than signal.

**Stated limitations:** study focused on **neuroimaging** only; the SSIM advantage of anatomically-guided variants is inflated by phantom–MR consistency; vanilla N2V underperforms pretrained variants; N2V still trails N2N in PSNR whenever two realizations are obtainable; unsupervised methods remain sensitive to mismatch between training and test image characteristics; no lesion-detectability or reader study.

## KEY FACTS
- Song T-A, Yang F, Dutta J, "Noise2Void: Unsupervised Denoising of PET Images," Phys Med Biol 2021-11-01;66(21):214001, DOI 10.1088/1361-6560/ac30a0, PMID 34663767, PMCID PMC8563445 — first adaptation of Noise2Void blind-spot self-supervision to PET denoising.
- Noise2Void trains using a single noisy PET image as BOTH input and target by masking the central pixel of each patch, so the network must predict from neighbors and cannot learn the identity map; 5% of patch pixels are randomly masked for training efficiency.
- Architecture: U-Net blind-spot network with three resolution levels, first conv layer 64 filters of 3x3, filter count doubling after each 2x2 max-pooling downsample, single-filter output layer, ReLU after each conv except the last, stride 1 and padding 1, L2 training loss.
- Four variants evaluated: N2V (per-subject, PET only), N2V-MR (per-subject plus MR anatomical second input channel), N2V-PT (group-level pretraining then per-subject fine-tuning), N2V-PT-MR (pretraining plus MR guidance).
- Validation used BrainWeb digital phantom simulations at 100M, 50M, 25M and 12.5M photon counts plus clinical human brain PET/MR data where the reference was the average of 6 time-frames and N2N used the 3rd and 4th frames as its two realizations.
- Simulation mean PSNR at 100M counts: N2V-PT-MR 21.41 dB, N2V-PT 21.37 dB, N2V-MR 21.37 dB, BM4D 21.22 dB, N2V 20.92 dB, NLM-MR 20.32 dB, Gaussian 20.30 dB.
- Simulation mean PSNR at 12.5M counts: N2V-PT-MR 18.38 dB, N2V-PT 18.24 dB, N2V-MR 18.21 dB, N2V 17.94 dB versus BM4D 17.72 dB, NLM-MR 17.64 dB, Gaussian 17.58 dB.
- Clinical mean PSNR ordering: N2V-PT-MR 32.42 dB > N2V-PT 32.25 dB > N2V-MR 32.11 dB > N2V 31.92 dB, above BM4D 32.06 dB, NLM-MR 31.75 dB and Gaussian 30.68 dB, with N2N highest overall.
- Anatomically guided N2V-PT-MR and N2V-MR achieved the highest SSIM of all methods including N2N in simulation, an advantage the authors attribute to phantom-MR consistency.
- Pretrained and MR-guided N2V variants underestimated gray-matter activity less than vanilla N2V, NLM-MR, BM4D and Gaussian at both low and high noise levels.
- Limitations stated: neuroimaging-only validation, inflated SSIM benefit from phantom-MR correspondence, PSNR still below Noise2Noise when two realizations exist, sensitivity to train/test image-characteristic mismatch, and no reader or lesion-detectability endpoint.

## Summary
Song/Yang/Dutta PMB 2021 adapted Noise2Void blind-spot U-Net to PET: single-noisy-image training with pretraining/MR guidance reached clinical mean PSNR 32.42 dB (N2V-PT-MR) beating BM4D 32.06/NLM-MR 31.75/Gaussian 30.68 dB, and highest SSIM in simulation.

## Sources
- [primary] https://pmc.ncbi.nlm.nih.gov/articles/PMC8563445 (published: 2021-11-01)
- [primary] https://openaccess.thecvf.com/content_CVPR_2019/papers/Krull_Noise2Void_-_Learning_Denoising_From_Single_Noisy_Images_CVPR_2019_paper.pdf (published: 2019-06)
