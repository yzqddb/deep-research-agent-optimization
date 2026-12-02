# Unified DL framework for 90Y radioembolization dosimetry (DblurDoseNet): NMAE 8.6% lesions, ~20 s runtime

## Metadata
- **Note ID**: `8faf26`
- **Task ID**: `T5`
- **Tags**: `dosimetry`, `Y-90`, `radioembolization`, `DblurDoseNet`, `SPECT`, `scatter_correction`, `U-Net`
- **Quality Score**: 80/100
- **Created**: 2026-11-26T03:21:50

## Content
## Content
**Study**: "90Y SPECT scatter estimation and voxel dosimetry in radioembolization using a unified deep learning framework," *EJNMMI Physics* (Springer, link.springer.com/article/10.1186/s40658-023-00598-9; PMC10719178). Published 2024 (online late 2023).

**Objective**: Build a unified DL pipeline for post-radioembolisation (RE) 90Y dosimetry that (i) estimates bremsstrahlung SPECT scatter, (ii) reconstructs with scatter correction, and (iii) produces voxel absorbed dose-rate maps — avoiding both the poor quantitative accuracy of uncorrected 90Y SPECT and the cost of Monte Carlo.

**Architecture / method** — three stages:
- Stage I: **CNN-based bremsstrahlung scatter estimation**, ground truth from SIMIND Monte Carlo scatter projections.
- Stage II: OS-EM SPECT reconstruction with CNN-derived scatter correction.
- Stage III: **DblurDoseNet** — a residual-learning network (originally developed for 177Lu) comprising a 3D-convolutional feature extractor (kernels spatial size 7, depths 5/3/3) feeding a **2D U-Net**; the dose-voxel-kernel (DVK) dose-rate map is added to the U-Net output (residual learning). Input 512 × 512 × 11 slices (voxel 0.98 × 0.98 × 2 mm³); MSE loss; Adam lr 0.001; batch 32; 300 epochs; ~10 h training on a single NVIDIA V100 GPU. Output unit nGy/MBq·s.

**Cohort**: **12 virtual patient phantoms** derived from post-therapy images of 90Y-RE patients (6 training, 6 testing). Phantom torso: liver 1200 mL with three lesion inserts (29 mL ovoid, 16 mL sphere, 8 mL sphere), total Y-90 activity 2.0 GBq, liver insert concentrations 6.4–7.8 MBq/mL, background liver 1.3 MBq/mL, 30-min SPECT/CT (~9 million counts). Ground truth dose via in-house **DPM (dose planning method)** MC with ~1 billion histories → relative uncertainty <0.1% at organ/lesion level, <1% at voxel level. Clinical applicability tested on **4 additional patients** (injected activities 1.3–4.0 GBq) with **6 lesions segmented by a radiologist** (volumes 4–59 mL).

**Quantitative results**:
- CNN scatter projections: **NRMSE 4.0% ± 0.7%**.
- SPECT reconstruction NRMSE vs true-scatter GT: **CNN SC 9.2% ± 1.7% vs no SC 149.5% ± 31.2%** → **94% overall improvement** across virtual patients.
- Dose-rate NMAE: **SPECT w/CNN SC + DblurDoseNet = 8.6% ± 5.7% (lesions), 5.4% ± 4.8% (healthy liver)** versus **SPECT w/CNN SC + MC Dose = 24.0% ± 6.1% (lesions), 17.7% ± 2.1% (healthy liver)** — i.e., the DL framework was ~**66% more accurate on average (NMAE)** than the MC "gold standard" applied to SPECT-derived activity.
- In real patients (no GT available): sharper lesion boundaries and increased lesion-to-background ratios.
- **Speed**: trained networks took **~1 s for scatter estimate and ~20 s for the dose-rate map** (512 × 512 × 194 matrix) on one NVIDIA V100 GPU.

**Deployment status**: Research framework validated on virtual phantoms plus qualitative clinical patient testing; no regulatory clearance; no dose–response outcome validation.

**Limitations**: No ground truth for real patient dose; DVK density cutoff (<1.0 g/cm³ set to 0); networks trained sequentially without backpropagating through OS-EM; single-centre.

## NAMES MENTIONED
DblurDoseNet
SIMIND Monte Carlo
DPM (dose planning method)
OS-EM
DVK (dose voxel kernel)
2D U-Net
NVIDIA V100
90Y radioembolization
bremsstrahlung SPECT/CT
NRMSE / NMAE
177Lu (prior DblurDoseNet application)

## KEY FACTS
- A three-stage unified deep learning framework performs 90Y SPECT scatter estimation, scatter-corrected reconstruction and voxel dose-rate estimation for radioembolization.
- Stage III uses DblurDoseNet, a residual-learning network combining a 3D convolutional feature extractor with a 2D U-Net and an added DVK initial dose estimate.
- CNN-predicted scatter projections had NRMSE 4.0% ± 0.7% versus SIMIND Monte Carlo ground truth.
- Scatter-corrected SPECT reconstruction improved NRMSE from 149.5% ± 31.2% (no scatter correction) to 9.2% ± 1.7% (CNN scatter correction), a 94% improvement.
- DblurDoseNet dose-rate NMAE was 8.6% ± 5.7% in lesions and 5.4% ± 4.8% in healthy liver.
- The same framework outperformed Monte Carlo dosimetry on SPECT images, which gave NMAE 24.0% ± 6.1% in lesions and 17.7% ± 2.1% in healthy liver.
- On average the deep learning dosimetry was 66% more accurate in NMAE terms than the current gold-standard MC method.
- Trained networks produced the scatter estimate in about 1 second and the dose-rate map in about 20 seconds on a single NVIDIA V100 GPU.
- Testing used 12 virtual patient phantoms (6 training, 6 testing) with a 1200 mL liver containing 29 mL, 16 mL and 8 mL lesion inserts and 2.0 GBq total Y-90 activity.
- Clinical evaluation covered 4 additional patients with injected activities of 1.3–4.0 GBq and 6 radiologist-segmented lesions of 4–59 mL.
- Monte Carlo ground truth used approximately one billion DPM histories giving dose uncertainty below 0.1% at organ/lesion level and below 1% at voxel level.
- This is a research framework without regulatory clearance and without ground truth for real patient doses.

## Summary
A unified CNN framework (scatter estimation + DblurDoseNet) for 90Y radioembolization dosimetry cut dose-rate NMAE to 8.6% in lesions versus 24.0% for Monte Carlo on SPECT, generating maps in ~20 s.

## Sources
- [primary] https://link.springer.com/article/10.1186/s40658-023-00598-9
- [primary] https://pmc.ncbi.nlm.nih.gov/articles/PMC10719178
