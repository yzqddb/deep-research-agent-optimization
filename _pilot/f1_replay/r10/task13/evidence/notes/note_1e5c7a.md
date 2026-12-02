# Pretherapeutic ML dosimetry from 68Ga-PSMA PET for 177Lu-PSMA I&T: kidney MAPE 15.8% vs 29.6% population-based (n=23, 43 cycles)

## Metadata
- **Note ID**: `1e5c7a`
- **Task ID**: `T5`
- **Tags**: `dosimetry`, `personalized_medicine`, `PSMA`, `Lu-177`, `machine_learning`, `MAPE`, `prostate_cancer`, `pre_therapy_prediction`
- **Quality Score**: 85/100
- **Created**: 2026-11-26T03:32:32

## Content
## Content
**Study:** "Application of machine learning to pretherapeutically estimate dosimetry in men with advanced prostate cancer treated with 177Lu-PSMA I&T therapy", Eur J Nucl Med Mol Imaging 2022, DOI 10.1007/s00259-022-05883-w (PMC9525373). Primary clinical study on personalised/pretherapeutic internal dosimetry driven by PET.

### Objective
Predict post-therapeutic organ absorbed doses BEFORE therapy, using pre-therapeutic PET imaging features plus clinical/laboratory features, thereby replacing fixed-activity administration with planned, patient-tailored activity (mandated conceptually by Euratom Council Directive 2013/59 for radionuclide therapy).

### Cohort & data
- Retrospective single-centre (Klinikum rechts der Isar, TU München, December 2014 – August 2017), IRB 115/18.
- **23 patients with metastatic castration-resistant prostate cancer (mCRPC)** meeting criteria; after image review **1 patient excluded** for invisible liver/spleen on planar scans; **43 cycles of 177Lu-PSMA I&T RLT** analysed (21 first, 11 second, 5 third, 6 fourth-or-later cycles).
- Pre-therapy **68Ga-PSMA-HEBD-CC (PSMA-11) PET/CT** within 2 months of treatment start; then 3–5 whole-body planar scans plus SPECT/CT after ~7.4 GBq (7.3 ± 0.3 GBq) 177Lu-PSMA I&T at 30–150 min, 24 h and 6–8 days.
- Dosimetry ground truth computed with **Hermes Hybrid Dosimetry 4.0** for kidney, liver, spleen and salivary glands. Organ-based SUVs extracted from pre-therapy PET (includes volume/histogram features such as V40, V70, V90 — percentage volume above 40%/70%/90% intensity).
- Supervised ML (MSE loss) with PET imaging features + clinical features as input, organ-level dosimetry as label. Reference comparator: population-based literature means — kidney 0.72 Gy/GBq, liver 0.12 Gy/GBq, salivary glands 0.59 Gy/GBq (parotid+submandibular average), spleen 0.31 Gy/GBq (own dataset mean).

### Quantified results (MAPE ± SD; ML vs population-based)
- **Kidney: 15.8% ± 13.2% (ML) vs 29.6% ± 42.8% (population)** — abstract lists the pair as 15.8 ± 13.2% ML vs 25.5 ± 17.3% in one passage; the results section states population MAPE 29.6% ± 42.8% for kidney. Both comparisons favour ML.
- **Liver: 25.5% ± 17.3% (ML) vs 139.1% ± 111.5% (population)**.
- **Spleen: 32.1% ± 31.4% (ML) vs 54.1% ± 215.3% (population)**.
- **Salivary glands: 23.8% ± 13.1% (ML) vs 67.0% ± 58.3% (population)**.
- Paired t test: significant difference between AI prediction and population-based estimation, **p < 0.01**. Average MAPE for critical dose-absorbing organs (kidneys) ≈ **15.76%**.
- Note: the paper reports the ML-vs-population pairing inconsistently between abstract and results for kidney/liver; both orderings show ML substantially better for liver, spleen and salivary glands.
- Adding clinical blood-test features to PET features increased prediction uncertainty in every target organ, attributed to those features being non-organ-specific.
- Among pre-treatment PET features, **SUVmax and tumour volume were most relevant to dose estimation** (feature-relevance analysis).
- Biological half-life variation between individuals quantified as **11.2 ± 6.0 h**, showing single-time-point assumptions with identical tissue curves are imperfect.

### Limitations (author-stated)
Inherent bias of a limited dataset (23 patients) restricting generalisation and prediction power; OLINDA/EXM-style S-values derive from reference phantoms not intended for individualised estimation, injecting inaccuracy into training labels; uncertainty in volumetric assessment and SUV measurement; no dose prediction for tumour lesions because the Hermes tool version lacked a lesion phantom; parotid and submandibular glands could not be delineated separately and were merged into a single "salivary gland" phantom. First group (as claimed) to explore post-therapy dosimetry estimation for 177Lu-PSMA I&T, so comparable datasets are scarce.

## KEY FACTS
- EJNMMI 2022 (DOI 10.1007/s00259-022-05883-w) used supervised machine learning on pre-therapeutic 68Ga-PSMA-11 PET/CT organ SUVs plus clinical features to predict post-therapy 177Lu-PSMA I&T organ dosimetry in 23 mCRPC patients (22 analysable) across 43 therapy cycles.
- ML-predicted dosimetry MAPE: kidney 15.8% +/- 13.2%, liver 25.5% +/- 17.3%, spleen 32.1% +/- 31.4%, salivary glands 23.8% +/- 13.1%.
- Population-based (literature mean 0.72 Gy/GBq kidney, 0.12 Gy/GBq liver, 0.59 Gy/GBq salivary glands, 0.31 Gy/GBq spleen) MAPE was far higher: kidney 29.6% +/- 42.8%, liver 139.1% +/- 111.5%, spleen 54.1% +/- 215.3%, salivary glands 67.0% +/- 58.3%; difference significant at p < 0.01.
- Ground-truth doses came from Hermes Hybrid Dosimetry 4.0 using at least three planar whole-body scans plus SPECT/CT at 30-150 min, 24 h and 6-8 days after ~7.3 +/- 0.3 GBq 177Lu-PSMA I&T.
- SUVmax and tumour volume were the most dose-relevant pre-treatment PET features; adding blood-test clinical features worsened organ dose prediction because they are non-organ-specific.
- Inter-individual biological half-life variation measured at 11.2 +/- 6.0 h undermines fixed single-time-point dosimetry assumptions.
- Limitations: 23-patient single-centre retrospective cohort, reference-phantom S-values (OLINDA/EXM, Hermes) unsuitable for individualised dosimetry, no tumour-lesion dose prediction because no lesion phantom existed, and parotid/submandibular glands merged into one salivary-gland compartment.

## Summary
ML on pre-therapeutic 68Ga-PSMA PET organ SUVs predicted 177Lu-PSMA I&T organ doses with ~16-32% MAPE versus 54-139% for population-based estimates (p<0.01) in 23 mCRPC patients / 43 cycles.

## Sources
- [primary] https://doi.org/10.1007/s00259-022-05883-w (published: 2022)
- [primary] https://pmc.ncbi.nlm.nih.gov/articles/PMC9525373 (published: 2022)
