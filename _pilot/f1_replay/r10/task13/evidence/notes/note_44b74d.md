# DL respiratory motion correction (uExcel OncoFocus) prospective test-retest study in lung cancer PET/CT

## Metadata
- **Note ID**: `44b74d`
- **Task ID**: `T2-T4`
- **Tags**: `motion_correction`, `respiratory`, `prospective`, `uExcel_OncoFocus`, `list_mode`, `SUV`, `test_retest`
- **Quality Score**: 85/100
- **Created**: 2026-11-26T03:22:40

## Content
## Content
**Objective:** Determine whether a deep-learning respiratory motion correction (RMC) integrated into reconstruction improves test–retest (TRT) reliability and image quality of [18F]FDG PET/CT tumor quantification in lung cancer versus non-motion-corrected (NMC) reconstruction.

**Source:** "Impact of Deep-Learning-Based Respiratory Motion Correction on [18F]FDG PET/CT Test–Retest Reliability and Consistency of Tumor Quantification in Patients with Lung Cancer," Biomedicines (MDPI) 14(1):245, published online Jan 2026 (https://www.mdpi.com/2227-9059/14/1/245). Note: enrollment window is 2025 — this is post-cutoff evidence retained for mechanism/quantification; pre-2024 equivalents are covered in other cards.

### Named system: uExcel OncoFocus (United Imaging Healthcare, Shanghai, China)
Mechanism pipeline (all steps as described by the source):
1. **Deep-learning cavity segmentation network** segments an anatomically defined thoracoabdominal region.
2. **Centroid-of-distribution (COD)** approach constrained to that segmented region extracts the respiratory signal **directly from PET list-mode data** — no external gating device, no extended acquisition time.
3. PET list-mode events are sorted into respiratory gates.
4. A **second deep-learning network predicts gated attenuation maps from non-attenuation-corrected PET images**, enabling **phase-matched attenuation correction for each respiratory gate**.
5. Gated PET images are **non-rigidly registered to a reference respiratory phase** and combined, correcting inter-frame motion blur **while preserving the full set of acquired PET counts** (i.e., no count loss as in conventional gating).
6. For PET–CT misalignment: non-rigid registration between the DL-generated attenuation map of the reference gate and the CT-derived attenuation map; the resulting deformation field is applied to the motion-corrected PET — reformulating PET–CT alignment as a **single-modality registration task**.

### Study design / evidence type: PROSPECTIVE
- **31 patients** with primary lung cancer enrolled prospectively at one center between **1 January 2025 and 31 January 2025**. Histology: **12 adenocarcinomas, 11 squamous cell carcinomas, 8 small cell variants**; clinical stage cI–cII, maximal diameter <5 cm. **12 females, 19 males; mean age 57.8 ± 12.1 years (range 31–75)**. Tumor location: **17 middle-upper lobe (MU-Lobe), 14 lower lobe (L-Lobe)**.
- Fasting ≥6 h; blood glucose <11.1 mmol/L. Injected **[18F]FDG 4.07–4.44 MBq/kg**, uptake period ~50 min.
- Scanner: **United Imaging uMI Panorama 35S**; 3D acquisition, **2.5 min per bed position**; CT at **120 kVp** with automatic tube current modulation.
- **Three PET acquisitions per patient**: Scan1 = whole-body free breathing; Scan2 = thoracic free breathing; ScanCB = thoracic controlled breathing. Each dataset reconstructed with and without RMC.
- Endpoints: visual scores of liver motion artifacts, lesion clarity, PET-CT co-registration; SUVmax, SUVmean, metabolic tumor volume (MTV), PET-derived lesion length (PLL), total lesion glycolysis (TLG). Statistics: Kruskal–Wallis one-way ANOVA and intraclass correlation coefficients (ICCs).

### Results (as reported)
- RMC achieved **higher visual scores for lesion clarity and PET-CT co-registration across all lung lobes** and **significantly reduced liver motion artifacts** vs NMC.
- Differences in **SUVmax, SUVmean, PLL, MTV and TLG between Scan2 and ScanCB were significantly smaller with RMC than with NMC**.
- **ICCs for SUVmax, SUVmean, MTV and TLG were higher with RMC than NMC**, i.e., improved TRT reliability. All RMC quantitative parameters showed "excellent TRT consistency across all lesions and subgroups."
- Prior work cited by the source: RMC reconstructions "enhance lesion conspicuity, improve PET/CT co-registration, and recover previously occult lesions without additional hardware or prolonged acquisition."

### Stated context/limitations
Respiratory motion causes lesion blurring, inaccurate attenuation correction, PET/CT misregistration and localization errors; small isolated lung lesions are most vulnerable. Conventional alternatives each have practical limits: gated acquisitions increase scan duration and require external equipment or slower reconstructions; breath-hold/prone positioning limited by patient compliance and variable respiratory capacity. The source notes persistent (not eliminated) reduction in early lung cancer lesion localization inaccuracy. This study is single-center, n=31, short enrollment window.

## KEY FACTS
- uExcel OncoFocus (United Imaging Healthcare) performs DL respiratory motion correction entirely from PET list-mode data: DL cavity segmentation -> centroid-of-distribution (COD) respiratory signal -> list-mode gating -> DL-predicted gated attenuation maps for phase-matched AC -> non-rigid registration to reference phase -> combine while preserving all acquired counts.
- OncoFocus requires no external gating device and no extended acquisition time.
- PET/CT misalignment is handled by non-rigid registration between the DL-generated reference-gate attenuation map and the CT-derived attenuation map, converting PET-CT alignment into a single-modality registration problem.
- Prospective study: 31 lung cancer patients (12 female, 19 male; mean age 57.8 +/- 12.1 years, range 31-75), enrolled 1 Jan 2025 - 31 Jan 2025; histology 12 adenocarcinoma, 11 squamous cell, 8 small cell; stage cI-cII, max diameter <5 cm; 17 middle-upper lobe and 14 lower lobe tumors.
- Acquisition: United Imaging uMI Panorama 35S, 3D mode, 2.5 min per bed position; CT 120 kVp with automatic tube current modulation; [18F]FDG 4.07-4.44 MBq/kg after >=6 h fast and glucose <11.1 mmol/L, ~50 min uptake.
- Three scans per patient: whole-body free breathing (Scan1), thoracic free breathing (Scan2), thoracic controlled breathing (ScanCB); each reconstructed with and without RMC.
- RMC gave higher visual lesion-clarity and PET-CT co-registration scores in all lung lobes and significantly reduced liver motion artifacts vs NMC.
- RMC significantly reduced SUVmax, SUVmean, PLL, MTV and TLG differences between Scan2 and ScanCB compared with NMC, and raised ICCs for SUVmax, SUVmean, MTV and TLG (improved test-retest reliability).
- Statistics used: Kruskal-Wallis one-way ANOVA and intraclass correlation coefficients.
- Limitations: single centre, n=31, one-month enrollment window; residual motion-related localization inaccuracy remains.

## Summary
Prospective 31-patient lung-cancer test-retest study: uExcel OncoFocus DL respiratory motion correction derived from PET list-mode data improves SUVmax/SUVmean/MTV/TLG reproducibility and image quality without external gating or longer scans.

## Sources
- [primary] https://www.mdpi.com/2227-9059/14/1/245 (published: 2026-01)
