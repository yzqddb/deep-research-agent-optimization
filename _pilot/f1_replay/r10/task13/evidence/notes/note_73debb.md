# AutoPET II domain-generalization challenge: best Dice 0.5038, collapse on pediatric (0.32) and PSMA (0.18)

## Metadata
- **Note ID**: `73debb`
- **Task ID**: `T5`
- **Tags**: `segmentation`, `AutoPET`, `challenge`, `nnU-Net`, `domain_generalization`, `whole_body`, `PSMA`, `pediatric`
- **Quality Score**: 92/100
- **Created**: 2026-11-26T03:23:06

## Content
## Content
**Study**: Dexl J, Gatidis S, Früh M, Jeblick K, Mittermeier A, Stüber AT, et al. "AutoPET Challenge on Fully Automated Lesion Segmentation in Oncologic PET/CT Imaging, Part 2: Domain Generalization." *Journal of Nuclear Medicine* 67(3):481–488 (2026); DOI 10.2967/jnumed.125.270260; PMC12955503. Reports the **autoPET II** challenge held with **MICCAI 2023**.

**Objective**: Test whether DL segmentation models trained on single-source FDG-PET/CT generalise across clinically relevant domain shifts (institutions, pathologies, populations, different tracer) — the key question for real-world deployment.

**Data**: Training = **1,014 anonymised whole-body 18F-FDG PET/CT scans from 900 cancer patients**, manually annotated lesion labels, all from a single institution (Universitätsklinikum Tübingen, UKT) on a **Siemens Biograph 128 mCT**. Publicly released via The Cancer Imaging Archive as autoPET1. Test = **200 PET/CT scans, 5 domains × n=50 each**: UKT (same institution/tracer, lymphoma, NSCLC, melanoma + negatives), UKT-Patho (different pathologies), LMU (different centre, 4 scanners), UKE-**Pediatric** (lymphoma, lung cancer, sarcoma, hepatoblastoma, melanoma), LMU-**PSMA** (18F-PSMA-1007 or 68Ga-PSMA-11, prostate carcinoma).

**Methods**: **17 international teams**. **nnU-Net was the most commonly used framework**; most participants used a 3D U-Net. Dice + cross-entropy loss most common (11/17). Test-time augmentation, connected-component removal, and ensembling (often 5-fold CV) widely used. Out-of-the-box **nnU-Net baseline** (MIC/DKFZ) used as reference. Named teams: BAMF Health (winner overall), Blackbean, Isensee, agaldran, anissa218, Zhack.

**Quantitative results**:
- Overall winner **BAMF Health**: DSC **0.5038** (rank 5), FNV **8.4154 mL** (rank 3), FPV **87.8388 mL** (rank 3); combined rank 1.75.
- **Blackbean** highest DSC **0.5198** but ranked 2nd overall due to FPV 161.3918 mL (rank 14).
- **Baseline nnU-Net**: DSC **0.5024** (rank 6) but FNV 18.9489 mL (rank 19) and FPV 176.43 mL (rank 18); **7 teams outperformed it**.
- Median of all average DSCs **0.4622** (range **0.2515–0.5297**); average FNV range 7.3769–95.2065 mL (median 13.8600 mL); average FPV range 50.6383–378.1262 mL (median 165.2457 mL).
- **Domain-wise DSC**: in-domain UKT median **0.7355** (max 0.8509, IQR 0.0456); **UKE-Pediatric median 0.3239** (max 0.4547, IQR 0.1410); **LMU-PSMA lowest median 0.1840** (max 0.2779, IQR 0.0661) with FPV median **630.1645 mL** (min 200.0330). LMU median DSC max 0.7584.
- **Ensembles**: majority-vote ensemble DSC 0.5170, FPV 138.7576 mL, FNV 18.4111 mL — did NOT beat best single submission. **Oracle ensemble** DSC 0.6466, FNV 4.2586 mL, FPV 50.8864 mL (if only segmenting lesion-containing volumes). Potential gains per domain: UKT 0.8509→0.8770; LMU-PSMA 0.2779→0.3243; LMU 0.7584→0.8049; UKE-Pediatric 0.4465→0.5466; UKT-Patho 0.5329→0.6731.
- **Per-lesion sensitivity** (detected if ≥1 pixel identified) decreased with smaller lesion volume and lower SUVmean/SUVmax across all domains.
- **Failure cases**: of 200 test patients, **20 had maximum DSC < 0.1000** across ALL algorithms — small singular lesions, low uptake, or rare locations (brain, bladder).
- Error patterns: false positives from muscle activity, extracorporeal radiotracer contamination, urinary tract (pediatric), paravenous extravasation, and physiologic uptake in salivary/lacrimal glands, bowel, bladder, liver, spleen, gallbladder. Pediatric: thymus, pharyngeal lymphoid tissue, vocal cords, heart, brown adipose tissue, bone marrow.
- Bootstrap ranking (1,000 iterations): no single team consistently dominant; BAMF Health median rank 4.96 overlapping Blackbean/anissa218/Zhack.
- Stability metrics (award category 2): Blackbean highest DSC stability 1.5032; BAMF Health FNV stability 182.5391 mL; Isensee most stable FPV 9,848.7539 mL; baseline 8th with FPV stability 76,533.4919 mL. Best engineering award: team Isensee; best scientific award: team agaldran.

**Conclusion / significance**: Single-source domain generalisation remains unsolved; public diverse datasets needed; aligns with EARL/EANM "Recommendations for Evaluation of Artificial Intelligence for Nuclear Medicine" calling for rigorous external validation.

## KEY FACTS
- AutoPET II was the second autoPET challenge on automated whole-body lesion segmentation, held with MICCAI 2023 and reported in Journal of Nuclear Medicine 67(3):481-488.
- Training data were 1,014 whole-body 18F-FDG PET/CT scans from 900 cancer patients acquired at a single institution (UKT) on a Siemens Biograph 128 mCT.
- The private test set contained 200 scans across five domains of 50 each: UKT, UKT-Patho, LMU, UKE-Pediatric and LMU-PSMA.
- Seventeen international teams participated and nnU-Net was the most commonly used framework, mostly with a 3-dimensional U-Net.
- Winning team BAMF Health achieved average Dice 0.5038, false-negative volume 8.4154 mL and false-positive volume 87.8388 mL.
- Team Blackbean reached the highest Dice of 0.5198 but ranked second overall because of a false-positive volume of 161.3918 mL.
- The out-of-the-box nnU-Net baseline scored Dice 0.5024 with false-negative volume 18.9489 mL and false-positive volume 176.43 mL, and was outperformed by 7 teams.
- Median Dice across all submissions was 0.4622 with a range of 0.2515 to 0.5297.
- In-domain UKT median Dice was 0.7355 (maximum 0.8509), whereas UKE-Pediatric dropped to median 0.3239 (maximum 0.4547).
- The LMU-PSMA domain had the lowest median Dice of 0.1840 (maximum 0.2779) and a median false-positive volume of 630.1645 mL.
- A majority-vote ensemble reached Dice 0.5170 and failed to beat the best single algorithm, while an oracle ensemble reached Dice 0.6466.
- Per-lesion sensitivity fell for smaller lesions and lower SUVmean and SUVmax across all domains.
- Twenty of the 200 test patients had a maximum Dice below 0.1000 across every submitted algorithm.
- Common false positives arose from physiologic uptake in salivary and lacrimal glands, bowel, bladder, liver, spleen, gallbladder, brown fat and bone marrow.
- The LMU-PSMA subset used a different tracer, 18F-PSMA-1007 or 68Ga-PSMA-11, causing the largest domain shift.
- These are benchmark challenge prototypes, not clinically deployed or cleared systems.

## Summary
AutoPET II (MICCAI 2023, 17 teams) showed nnU-Net-based whole-body PET/CT lesion segmentation drops from in-domain Dice 0.74 to 0.32 in pediatrics and 0.18 with PSMA tracer, exposing domain-generalisation failure.

## Sources
- [primary] https://pmc.ncbi.nlm.nih.gov/articles/PMC12955503
- [official] https://autopet-ii.grand-challenge.org/eval
