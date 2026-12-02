# Deep-dose CNN voxel dosimetry: 2.54% voxel error vs Monte Carlo, 235 h reduced to 3.6 min

## Metadata
- **Note ID**: `246e1e`
- **Task ID**: `T5`
- **Tags**: `dosimetry`, `voxel_dosimetry`, `CNN`, `U-Net`, `Monte_Carlo`, `Ga-68`, `personalized_medicine`
- **Quality Score**: 82/100
- **Created**: 2026-11-26T03:21:50

## Content
## Content
**Study**: "Deep-dose: a voxel dose estimation method using deep convolutional neural network for personalized internal dosimetry," *Scientific Reports* (Springer Nature), PMC6635490. Published 2019.

**Objective**: Replace computationally prohibitive direct Monte Carlo (MC) voxel dosimetry with a CNN that predicts voxel dose-rate maps from PET/CT, enabling personalized internal dosimetry in nuclear medicine therapy.

**Architecture / method**: **Deep-dose** — a **U-Net-style 3D patch-based CNN** (contracting path with feature maps doubling; first layer 14 feature maps; expanding path halving). Inputs: PET activity patches + CT density patches of matrix 48 × 48 × 24, generated with 7-pixel transverse and 5-pixel axial overlap (5,000 patches per static image). Ground truth: **GATE v7.0 / Geant4 v9.6.3 direct Monte Carlo** ("Dose Actor"), simulated for 5% of real scan duration. Loss: L1-norm; ADAM optimiser; batch size 150; 7 epochs; TensorFlow on Intel Core i5-2500 CPU + GTX 1080 Ti GPU. Five-fold cross-validation (8 patients train / 2 test per fold).

**Cohort / tracer**: Retrospective **10 subjects** (4 female, 6 male; 53.7 ± 13.5 years; 61.5 ± 7.4 kg) from Seoul National University Hospital, dynamic **68Ga-NOTA-RGD** PET/CT (angiogenesis agent) at 8 time points (1, 4, 7, 10, 15, 30, 46, 62 min post-injection); reconstructed PET 256 × 256 × 165, voxel 2.67 × 2.67 × 5 mm³. IRB-approved, consent waived. Total training set 8 × 8 × 5,000 = 320,000 patches each for PET and CT. Static patient images n = 80. Eight organs ROI'd manually by one nuclear medicine physicist and confirmed by others: gallbladder wall, heart, kidneys, liver, lungs, pancreas, spleen, stomach wall.

**Quantitative results (vs direct MC ground truth)**:
- **CNN voxel dose-rate error: 2.54% ± 2.09%** (whole-body level).
- **VSV (voxel S-value) kernel convolution: 9.97% ± 1.79%** whole-body voxel error (large errors in lung, bone, air cavity from density mismatch).
- **Whole-body organ absorbed dose errors: CNN 1.07%, VSV 9.43%, OLINDA/EXM 34.22%.**
- Most organs except lung showed non-significant difference vs direct MC for the CNN (paired t-test, Bonferroni corrected); half of organs differed significantly for VSV.
- **Computation time**: CNN training ≈18 h per epoch, 126 h total for 7 epochs; **single dose-rate map generated in 3.6 min** by the trained CNN versus **235.2 h for direct Monte Carlo** (4-core CPU, 16 GB RAM) — ~65× speed-up (different compute environments noted as caveat).

**Deployment status**: Research prototype, single-centre retrospective, small n=10, validated against MC not against clinical outcomes. Not clinically deployed. Authors note GPU-based MC could narrow the speed gap.

## KEY FACTS
- Deep-dose is a U-Net-style 3D patch-based CNN that predicts voxel dose-rate maps from PET and CT inputs for personalized internal dosimetry.
- Against GATE/Geant4 direct Monte Carlo ground truth, the CNN achieved whole-body voxel dose-rate errors of 2.54% ± 2.09%.
- The voxel S-value (VSV) kernel convolution comparator had whole-body voxel errors of 9.97% ± 1.79%.
- Average whole-body organ absorbed dose errors were 1.07% for CNN, 9.43% for VSV and 34.22% for OLINDA/EXM.
- The dataset was 10 patients injected with 68Ga-NOTA-RGD imaged dynamically at eight time points up to 62 minutes post-injection.
- Patients were 4 females and 6 males, aged 53.7 ± 13.5 years and weighing 61.5 ± 7.4 kg, at Seoul National University Hospital.
- Training used 320,000 image patches (48 × 48 × 24) per modality with five-fold cross-validation over 8 patients.
- A single CNN dose-rate map took 3.6 minutes to generate versus 235.2 hours for direct Monte Carlo simulation.
- CNN training required about 18 hours per epoch and 126 hours for 7 epochs.
- Only the lung showed a statistically significant CNN deviation from Monte Carlo after Bonferroni correction.
- This is a single-centre research prototype evaluated against physics simulation rather than clinical outcomes.

## Summary
Deep-dose CNN voxel dosimetry matched direct Monte Carlo within 2.54%±2.09% voxel error and cut computation from 235.2 h to 3.6 min, beating VSV (9.97%) and OLINDA/EXM (34.22% organ error).

## Sources
- [primary] https://pmc.ncbi.nlm.nih.gov/articles/PMC6635490
