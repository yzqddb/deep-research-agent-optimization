# VNET CNN for methodology-independent TMTV automation in FDG-avid lymphoma (LYSA, 2030 PET/CT)

## Metadata
- **Note ID**: `28e02c`
- **Task ID**: `T5`
- **Tags**: `TMTV`, `lymphoma`, `DLBCL`, `Hodgkin`, `follicular`, `VNET`, `segmentation`, `quantification`
- **Quality Score**: 85/100
- **Created**: 2026-11-26T03:20:39

## Content
## Content
**Study**: "Deep Learning Approach to Automatize TMTV Calculations Regardless of Segmentation Methodology for Major FDG-Avid Lymphomas" (Eur J Nucl Med Mol Imaging / PMC8870809; also HAL lilloa.hal.science/hal-04609336; PubMed 35204515). Published 2022.

**Objective**: Train a generic CNN segmentation model that reproduces physician manual FDG-uptake delineation in FDG-avid lymphoma independent of the final thresholding rule, so total metabolic tumour volume (TMTV) can be automated for HL, DLBCL and FL regardless of segmentation methodology.

**Architecture / method**: **VNET** fully convolutional network ("A 3D V-NET model"), 4 levels, 8 channels in first level, trained with **soft Dice loss**, TensorFlow 2.4.1 on dual NVIDIA 1080 Ti GPUs. Ground truth = "TMTVprob" probability map: voxel-wise average of masks from four thresholds applied to manual ROIs — **41% SUVmax relative threshold, SUV 2.5 cutoff, SUV 4.0 cutoff, and Otsu** histogram method (probability steps of 0.25). Post-processing applies any chosen threshold to produce final TMTV.

**Cohort**: **2030 baseline FDG-PET/CT** from multicentre LYSA (Lymphoma Study Association) imaging trials: HL n=777, DLBCL n=851, FL n=402. Trial sources: AHL2011 (703), GAINED (573), RELEVANCE (277), REMARC (217), FLIP (125), LNH2007-3B (61), PVAB (74). Manual delineations by **13 expert physicians** trained in TMTV, using open-source Fiji PET/CT viewer. Training set 1218 PET/CT; validation 405; test 407.

**Quantitative results**:
- Training completed in **93 hours** on 1218 patients.
- Mean Dice vs TMTVprob: **0.836 training, 0.835 validation, 0.76 test** (median 0.81 in test).
- Median Dice for raw predicted segmentation per methodology (n=407 test): **0.71 for 41%, 0.70 for SUV2.5, 0.81 for SUV4** (abstract quotes median Dice 0.77, 0.70, 0.90 for 41%, 2.5 and 4 cutoff respectively).
- Differences in median TMTV between manual and predicted: **32 mL, 147 mL and 5 mL**.
- **Spearman correlation** between manual and predicted TMTV: **0.92, 0.95 and 0.98**.
- Also assessed with Jaccard coefficients and Bland–Altman.

**Stated limitations of prior literature**: published TMTV CNN papers usually rely on a single lymphoma subtype and a single gold-truth threshold methodology; TMTV methodology harmonisation still pending; reported performance depends on training-set representativity and labelling quality, limiting generalisability.

**Deployment status**: Research prototype trained on retrospectively-curated multicentre LYSA trial data; motivated by making TMTV feasible in routine practice (reduce calculation time, enhance interobserver reproducibility). No regulatory clearance reported.

## KEY FACTS
- A 3D VNET fully convolutional network with soft Dice loss automated TMTV measurement in FDG-avid lymphoma, independent of thresholding methodology.
- The VNET had 4 levels and 8 channels in the first level and was trained in TensorFlow 2.4.1 on two NVIDIA 1080 Ti GPUs.
- Training corpus was 2030 baseline FDG-PET/CT from LYSA trials: HL n=777, DLBCL n=851, FL n=402.
- LYSA trial sources were AHL2011 (703), GAINED (573), RELEVANCE (277), REMARC (217), FLIP (125), LNH2007-3B (61), PVAB (74).
- Ground truth ROIs were drawn manually by 13 expert physicians using the open-source Fiji PET/CT viewer.
- The TMTVprob label combined four thresholds: 41% SUVmax, SUV 2.5, SUV 4.0 and Otsu.
- Dataset splits were 1218 training, 405 validation and 407 test PET/CT studies.
- Mean Dice versus TMTVprob was 0.836 (training), 0.835 (validation) and 0.76 (test, median 0.81).
- Median Dice on the test set was 0.71 for 41% SUVmax, 0.70 for SUV2.5 and 0.81 for SUV4.
- Median TMTV differences between manual and predicted were 32 mL, 147 mL and 5 mL.
- Spearman correlations between manual and predicted TMTV were 0.92, 0.95 and 0.98.
- Model training took 93 hours.
- The work is a research prototype derived from multicentre LYSA imaging-trial data, with no regulatory clearance reported.

## Summary
A 3D VNET trained on 2030 LYSA lymphoma FDG-PET/CT automates TMTV with mean Dice 0.76–0.84 and Spearman r up to 0.98 versus manual delineation, irrespective of thresholding rule.

## Sources
- [primary] https://pmc.ncbi.nlm.nih.gov/articles/PMC8870809
- [primary] https://pubmed.ncbi.nlm.nih.gov/35204515
- [secondary] https://lilloa.hal.science/hal-04609336
