# nnU-Net HNC PET GTV delineation: DSC 0.80, equivalent to expert interobserver variability (JNM 2024)

## Metadata
- **Note ID**: `b7cfc8`
- **Task ID**: `T5`
- **Tags**: `GTV`, `radiotherapy`, `head_and_neck`, `nnU-Net`, `segmentation`, `interobserver_variability`, `biomarker`
- **Quality Score**: 90/100
- **Created**: 2026-11-26T03:21:17

## Content
## Content
**Study**: "Clinical Evaluation of Deep Learning for Tumor Delineation on 18F-FDG PET/CT of Head and Neck Cancer," *Journal of Nuclear Medicine* 65(4):623 (2024). jnm.snmjournals.org/content/65/4/623. Registered trial ISRCTN16907234.

**Objective**: Identify and evaluate state-of-the-art deep learning methods for head-and-neck cancer (HNC) PET GTV delineation for radiotherapy, compare AI-to-expert variability against expert interobserver variability (IOV), and validate automated extraction of PET GTV–derived imaging biomarkers.

**Methods / architectures**: **5 deep learning methods** trained with 5-fold cross-validation (n = 805 patients / 835 scans). The best-performing method was **nnU-Net**. Multimodal PET/CT input; the paper notes prior evidence that multimodal PET/CT input is superior to either modality alone. Benchmark comparison drawn against the **HECKTOR** challenge results (DSC ≈ 0.8); the 2022 HECKTOR winner was excluded because it did not meet their reproducibility/selection criteria.

**Cohort**: **1,220 18F-FDG PET/CT scans of 1,190 patients** (mean age 63 ± 10 y; 858 men), HNC patients referred for PET/CT-guided radiotherapy, internal institution January 2014–December 2019, external institution 2018–2019. Three test sets: (1) internal method comparison n=196; (2) internal AI-vs-IOV comparison n=64; (3) external validation n=125. Reference standard = clinical PET GTVs used for radiotherapy, independently delineated by **7 nuclear medicine specialists** (6 internal, 1 external; board-certified, 3.5 to >15 years experience) using visually adapted isocontours without fixed threshold. IOV benchmark from 6 experts, 2 randomly selected per scan, scans uploaded twice under anonymous identities.

**Quantitative results**:
- Primary outcome Dice similarity coefficient (DSC).
- **nnU-Net achieved highest similarity: DSC 0.80 (95% CI 0.77–0.86), n = 196.**
- **AI-to-expert variability DSC 0.78 vs expert IOV DSC 0.82**; mean difference 0.04 (95% CI −0.01 to 0.09), **P = 0.12** → no evidence of difference (n = 64).
- Internal vs external AI-to-expert variability: **DSC 0.80 internal vs 0.81 external**; mean difference 0.004 (95% CI −0.05 to 0.04), **P = 0.87** (n = 125) → generalisable.
- PET GTV–derived biomarkers of AI were in **good agreement with experts** (Bland–Altman post hoc analysis).
- Expert IOV DSC of 0.82 exceeds other published groups (DSC 0.61–0.69).

**Deployment status**: Uses real clinical PET GTVs generated in routine workflow (nuclear-medicine PET GTV passed to radiation oncologist/radiologist to guide final GTV). Validated retrospectively including an external centre; described as having "potential to assist clinical tumor volume delineation in radiation oncology" — i.e., a clinically-evaluated research model, not a cleared commercial product.

**Limitations stated**: Method inclusion confined to those reproducible in their context (excluded leading methods incl. 2022 HECKTOR winner); internal experts masked from contextual journal information to avoid bias; scans performed mostly on one scanner model (**Siemens Biograph 64**), which could limit generalisation.

## NAMES MENTIONED
nnU-Net
HECKTOR challenge
ISRCTN16907234
Siemens Biograph 64
18F-FDG PET/CT
Dice similarity coefficient (DSC)
Bland–Altman
ANOVA
RadDeploy (cited)
DeepTarget (cited)

## KEY FACTS
- Five deep learning methods were trained on 805 patients (835 scans) using 5-fold cross-validation for HNC PET GTV delineation.
- nnU-Net achieved the highest Dice similarity coefficient of 0.80 (95% CI 0.77–0.86) on n=196 scans.
- AI-to-expert variability DSC was 0.78 versus expert interobserver variability DSC of 0.82, mean difference 0.04 (95% CI −0.01 to 0.09), P = 0.12.
- Internal versus external AI-to-expert DSC was 0.80 versus 0.81, mean difference 0.004 (95% CI −0.05 to 0.04), P = 0.87.
- The dataset comprised 1,220 18F-FDG PET/CT scans from 1,190 head and neck cancer patients (mean age 63 ± 10 years; 858 men).
- Scans were from patients referred for PET/CT-guided radiotherapy between January 2014 and December 2019 (internal) and 2018–2019 (external).
- Reference standard PET GTVs were delineated independently by 7 board-certified nuclear medicine specialists with 3.5 to more than 15 years of experience.
- Expert interobserver DSC of 0.82 was higher than previously reported expert agreement values of 0.61–0.69.
- PET GTV-derived biomarkers extracted by AI showed good agreement with expert measurements in Bland–Altman analysis.
- The nnU-Net result of DSC 0.80 matches the latest HECKTOR challenge performance level.
- Most scans were acquired on a single Siemens Biograph 64 scanner, a stated limitation for generalisation.
- Study registered as ISRCTN16907234; published in Journal of Nuclear Medicine 65(4):623, 2024.

## Summary
In 1,220 HNC FDG-PET/CT scans, nnU-Net PET GTV delineation reached DSC 0.80 and was statistically indistinguishable from expert interobserver variability (0.78 vs 0.82, P=0.12), including external validation.

## Sources
- [primary] https://jnm.snmjournals.org/content/65/4/623
