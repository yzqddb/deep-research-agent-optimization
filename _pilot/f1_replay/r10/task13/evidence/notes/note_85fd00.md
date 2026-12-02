# Noise2Noise / Noiser2Noise self-supervised PET denoising (Yie et al., NMMI 2020) — U-Net, 14 FDG brain patients

## Metadata
- **Note ID**: `85fd00`
- **Task ID**: `T2-T4`
- **Tags**: `post_processing`, `denoising`, `self_supervised`, `Noise2Noise`, `Noiser2Noise`, `U-Net`, `brain_PET`
- **Quality Score**: 90/100
- **Created**: 2026-11-26T03:32:32

## Content
## Content
**Fills the previously-flagged gap "Noise2Noise/Noise2Void in PET: NOT FOUND" (see note d1d70c).**

**Primary source:** Yie SY, Kang SK, Hwang D, Lee JS. "Self-supervised PET Denoising." Nuclear Medicine and Molecular Imaging, 2020-10-20; 54(6):299–304. DOI 10.1007/s13139-020-00667-2 (PMID 33282001, PMCID PMC7704825). Authors affiliated with Seoul National University (Dept. of Nuclear Medicine / BNRI).

**Objective / technical problem solved:** Conventional DL PET denoisers are fully supervised "noise2clean" (N2C) models that require paired noisy–clean training images. In clinical PET a true noise-free reference does not exist without prohibitively long acquisitions or injected dose, so clean targets must be emulated. The study tests whether Noise2Noise (N2N) and its variant Noiser2Noise (Nr2N) can train PET denoisers using **only noisy data**, removing the need for clean targets and enabling scan-time / dose reduction.

**Mechanisms (as stated by the source):**
- **N2C (baseline, supervised):** network maps a noisy image to a clean/reference image.
- **N2N (Noise2Noise, self-supervised):** trained on two *independent noisy realizations of the same underlying distribution* — here generated from the **same list-mode acquisition split into non-overlapping time bins**, so input and target are different noisy frames of statistically identical data. Because PET counting noise is zero-mean (Poisson), the expectation of a noisy target equals the clean signal, so N2N converges to the same optimum as supervised training.
- **Nr2N (Noiser2Noise):** trains on a *noisier* input while the target is another noisy image, allowing inference on data noisier than anything used at training (i.e., generalizes across noise levels without needing matched pairs).

**Architecture:** **U-Net** (the standard biomedical encoder–decoder with skip connections) used identically for all three training schemes (N2C, N2N, Nr2N) so differences are attributable to supervision scheme only.

**Data / cohort / evidence type:** **Retrospective measured clinical data** — 18F-FDG brain PET/CT scans of **14 patients** (10 for training, 4 for testing). From **60-minute list-mode data**, the authors generated **100 data bins of 10 s duration**; **40 s-long noisy data** made by adding four non-overlapping 10-s bins; a **300 s reference** made by adding all list-mode data. Multiple noise levels were therefore synthesized from a single scan rather than by external simulation. Evidence type = retrospective patient list-mode rebinning (not phantom, not prospective).

**Quantitative / qualitative results reported (abstract level):**
- All three schemes (N2C, N2N, Nr2N) improved over noisy inputs.
- **N2N achieved PSNR equivalent to the supervised N2C model at all tested noise levels** — i.e., no clean target was needed to match supervised PSNR performance.
- **Nr2N yielded higher SSIM than N2N.**
- N2N output resembled the Gaussian-filtered reference image regardless of the input noise level; **image contrast was better in the N2N results**.
- Conclusion stated: self-supervised denoising "will be useful for reducing the PET scan time or radiation dose."
- NOTE: exact numeric PSNR/SSIM values per noise level were not exposed in the retrieved abstract/full-text summary; they are labeled here as **not captured numerically** rather than invented.

**Limitations (stated + evident):** small cohort (14 patients, 4 test); brain-only (rigid, low anatomical variability); noise levels derived by rebinning one scan so temporal tracer uptake changes are confounded with noise; evaluation limited to PSNR/SSIM/contrast with **no lesion-detectability or reader endpoint**; no SUV-bias quantification reported in the abstract.

## KEY FACTS
- Yie SY, Kang SK, Hwang D, Lee JS, "Self-supervised PET Denoising," Nucl Med Mol Imaging 2020-10-20;54(6):299-304, DOI 10.1007/s13139-020-00667-2, PMID 33282001, PMCID PMC7704825 — first explicit Noise2Noise application to measured PET data.
- The study compared three supervision schemes on the SAME U-Net architecture: noise2clean (N2C, fully supervised), noise2noise (N2N, self-supervised) and noiser2noise (Nr2N).
- Noise2Noise works for PET because coincidence-counting noise is zero-mean Poisson, so an independent noisy frame is an unbiased regression target for the clean image.
- Cohort: 18F-FDG brain PET/CT of 14 patients retrospectively (10 training, 4 testing).
- Data construction: 60-min list-mode data split into 100 bins of 10 s each; 40-s noisy inputs formed by summing four non-overlapping 10-s bins; 300-s reference formed by summing all list-mode data.
- Result: N2N reached PSNR equivalent to supervised N2C at all noise levels tested.
- Result: Nr2N produced higher SSIM than N2N.
- Result: N2N gave better image contrast than N2C and behaved like a Gaussian-filtered reference irrespective of input noise level.
- Stated implication: self-supervised PET denoising can reduce scan time or administered radiation dose without acquiring clean targets.
- Limitations: only 14 patients (4 test), brain-only, single scanner/retrospective list-mode rebinning, metrics limited to PSNR/SSIM/contrast, no SUV bias or lesion-detectability endpoint, exact PSNR/SSIM numerals not available in the retrieved text.

## Contradicting Evidence
Neighboring Slice Noise2Noise (NS-N2N, arXiv:2411.10831) argues that pixel-wise blind-spot self-supervised methods (Noise2Void, NB2NB, ZS-N2N) perform poorly on real low-dose PET because the reconstruction step introduces spatially CORRELATED noise, violating the pixel-independence assumption; Noise2Noise-style noisy-noisy pairing avoids this but requires aligned noisy pairs.

## Summary
Noise2Noise/Noiser2Noise self-supervised PET denoising validated on measured data: same U-Net trained with noisy-noisy pairs matched supervised noise2clean PSNR at all noise levels (14 FDG brain PET patients, 2020).

## Sources
- [primary] https://pmc.ncbi.nlm.nih.gov/articles/PMC7704825 (published: 2020-10-20)
- [secondary] https://www.snu.elsevierpure.com/en/publications/self-supervised-pet-denoising (published: 2020-10-20)
