# 68Ga-DOTATATE → 177Lu-DOTATATE PRRT AI dosimetry: RF tumor-dose prediction R2=0.64/MAE 0.73 Gy/GBq; residual CNN voxel dosimetry 5.5% tumor error in ~2 s GPU

## Metadata
- **Note ID**: `5ee71f`
- **Task ID**: `T5`
- **Tags**: `dosimetry`, `DOTATATE`, `NET`, `random_forest`, `residual_CNN`, `voxel_dosimetry`, `personalized_medicine`, `pre-cutoff`
- **Quality Score**: 88/100
- **Created**: 2026-11-26T03:34:34

## Content
## Content

**A. Pretherapeutic ML prediction of 177Lu-DOTATATE tumor dose from baseline 68Ga-DOTATATE PET (Akhavanallaf et al., Eur J Nucl Med Mol Imaging 2023;50(10):2984-2996; DOI 10.1007/s00259-023-06252-x; PMID 37171633; PMC10981963)**
- Theranostic pair 68Ga/177Lu-DOTATATE for metastatic neuroendocrine tumors (NETs) overexpressing somatostatin receptor type 2.
- Cohort: 90 segmented metastatic NET lesions from 25 patients (M14/F11, age 63.7 ± 9.5 y, range 38–76) treated with 177Lu-DOTATATE PRRT; pretherapy 68Ga-DOTA-TATE PET/CT plus 4-timepoint post-therapy SPECT/CT at ~4, 24, 96 and 168 h.
- Normal organs segmented by a deep-learning-based method on CT of the PET and SPECT; tumors segmented by radiologist on baseline CT/MRI transferred to co-registered PET/CT and SPECT/CT. Post-therapy dosimetry via time-integrated activity + in-house Monte Carlo absorbed dose estimation.
- Results: SUVmean correlated significantly with delivered tumor absorbed dose (Spearman ρ = 0.64, q<0.05), followed by TLSUVmean (total lesion burden SUVmean) ρ = 0.45 and SUVpeak ρ = 0.41. Univariate predictive value: PET-SUVmean R² = 0.28 vs SUVpeak/SUV_TNRs R² ≤ 0.12. Tumor effective half-life (Teff) correlated with prior systemic treatments (ρ = −0.35) and bilirubin (ρ = 0.33).
- Best model: trivariate random forest (features: SUVmean, TLSUVmean, total liver SUVmean) reached R² = 0.64, MAE = 0.73 Gy/GBq, MRAE = 0.2 under nested 10-fold cross-validation — outperforming any single SUV or clinicopathological biomarker (creatinine, chromogranin A, prior therapies).
- Conclusion: baseline 68Ga-PET can predict absorbed dose prior to 177Lu-PRRT, enabling personalized treatment planning and patient stratification.

**B. Residual CNN voxel dosimetry for 177Lu-DOTATATE therapy (Li et al., IEEE NSS/MIC 2020, DOI 10.1109/NSS/MIC42677.2020.9507764)**
- Deep residual CNN trained to learn the difference between Monte Carlo (MC) ground truth and voxel dose kernel (VDK) dose-rate maps; inputs = patient SPECT activity map + CT-derived density map; training phantoms generated from 13 patient 68Ga-DOTATATE PET/CT scans (9 train / rest test), SIMIND-simulated 177Lu SPECT projections (~2 billion decays), DPM MC ground truth.
- Mean dose error vs ground truth (Table I): healthy liver VDK 3.2% / MC 1.0% / CNN 1.6%; liver 4.0/2.1/1.9; tumor 13.7/13.2/**5.5**; spleen 4.5/4.8/**2.7**; left kidney 2.9/1.7/**1.3**; right kidney 5.6/4.8/**2.1**. Average improvement over VDK-density: 50% (healthy liver), 60% (tumor), 40% (spleen), 55%/63% (left/right kidney).
- NRMSE vs GT (Table II): tumor VDK 22.4% / MC 22.3% / **CNN 17.3%**; spleen 17.7/18.0/**12.9**; left kidney 21.5/21.7/**18.3**; right kidney 21.6/21.7/**19.3**; liver 21.6/21.8/**19.4**; healthy liver 22.3/22.7/**20.8**. CNN improved NRMSE by 7–27% vs VDK and 11–28% vs MC across regions.
- Speed: CNN ~2 s on Tesla V100 GPU (~12 s including VDK pre-computation) vs ~40 min CPU MC (DPM, 1e9 histories); ~20 min CNN on CPU. Demonstrates partial compensation of poor SPECT resolution because labels derived from PET-based true activity maps.
- Limitation stated by authors: only phantom tests + one patient; needs larger cohorts, joint histograms/DVH evaluation before clinical use.

## KEY FACTS
- Akhavanallaf 2023 (EJNMMI, DOI 10.1007/s00259-023-06252-x): 25 NET patients / 90 lesions; pretherapy 68Ga-DOTATATE PET + 4-timepoint 177Lu SPECT/CT (~4/24/96/168 h); normal organs auto-segmented by DL.
- Spearman ρ of 68Ga SUVmean with 177Lu tumor absorbed dose = 0.64; TLSUVmean ρ = 0.45; SUVpeak ρ = 0.41.
- Univariate R²: SUVmean 0.28 vs SUVpeak/SUV_TNR ≤ 0.12; Teff vs prior therapies ρ = −0.35, vs bilirubin ρ = 0.33.
- Optimal trivariate random forest (SUVmean + TLSUVmean + total liver SUVmean): R² = 0.64, MAE = 0.73 Gy/GBq, MRAE = 0.2 (nested 10-fold CV).
- Li 2020 (IEEE NSS/MIC 10.1109/NSS/MIC42677.2020.9507764): residual CNN 177Lu-DOTATATE voxel dosimetry trained on 13 68Ga-PET-derived phantoms; tumor mean dose error 5.5% (CNN) vs 13.7% (VDK) and 13.2% (MC).
- CNN NRMSE tumor 17.3%, spleen 12.9%, kidneys 18.3%/19.3% — better than both VDK and MC.
- Runtime: CNN ~2 s GPU (~12 s incl. VDK) vs ~40 min CPU Monte Carlo (DPM).

## Summary
DOTATATE theranostics AI dosimetry: trivariate random forest on pretherapy 68Ga-DOTATATE PET predicts 177Lu tumor dose (R2=0.64, MAE 0.73 Gy/GBq, n=25/90 lesions), and a residual CNN cuts 177Lu-DOTATATE voxel dose-rate error to 5.5% mean in tumors vs 13.7% VDK at ~2 s GPU vs 40 min MC.

## Sources
- [primary] https://pubmed.ncbi.nlm.nih.gov/37171633 (published: 2023-05-12)
- [primary] https://pmc.ncbi.nlm.nih.gov/articles/PMC10981963 (published: 2023)
- [primary] https://web.eecs.umich.edu/~fessler/papers/files/proc/20/web/li-20-adr.pdf (published: 2020-12)
