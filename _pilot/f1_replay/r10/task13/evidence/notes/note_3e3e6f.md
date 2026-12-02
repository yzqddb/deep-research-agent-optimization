# nnU-Net lung tumour segmentation on PET/CT with and without respiratory motion compensation (Carles 2024)

## Metadata
- **Note ID**: `3e3e6f`
- **Task ID**: `T5`
- **Tags**: `segmentation`, `lung`, `NSCLC`, `nnU-Net`, `PET-CT`, `4D-PET`, `radiotherapy`, `multicentre`
- **Quality Score**: 88/100
- **Created**: 2026-11-26T03:20:39

## Content
## Content
**Study**: Carles M, Kuhn D, Fechter T, et al. "Development and evaluation of two open-source nnU-Net models for automatic segmentation of lung tumors on PET and CT images with and without respiratory motion compensation." *European Radiology* 34, 6701–6711 (2024). DOI 10.1007/s00330-024-10751-2. Published online 2024 (Springer link.springer.com/article/10.1007/s00330-024-10751-2).

**Objective**: Develop open-source AI models for automatic lung tumour segmentation on FDG-PET and CT, with and without respiratory motion compensation (4D vs 3D), to facilitate integration of FDG-PET into radiotherapy target definition.

**Architecture / method**: **nnU-Net** (Isensee et al. 2021, self-configuring 3D U-Net) used for BOTH the PET model and the CT model to allow simultaneous clinical deployment. 5-fold cross-validation. Ground truth = consensus contour of two experts; additionally compared against manual contours of three additional experts (inter-expert variability as benchmark).

**Cohorts / modalities**: Two prospective NSCLC cohorts + one retrospective cohort:
- **PET-Plan trial** (ARO 2009-09, NCT00697333, German Cancer Aid Nr 108237): inoperable stage II/III NSCLC, >18 y, ECOG <3, 24 centres in Germany, Austria, Switzerland.
- **STRIPE** cohort (EK 113/12, Nr 108472).
- **RC** retrospective cohort.
- Total 10 different centres; time-bin gated (4D) and non-gated (3D) PET/CT.
- Training: 560 4D images for PET, 100 3D images for CT. Test: 270 4D + 19 3D images for PET; 80 4D + 27 3D for CT.
- Internal test: 25 patients prospectively at same centre; external generalisability test: **19 patients prospectively recruited at 9 other centres**. Initial training cohort 56 patients (5-fold CV). PET cohort size 100 patients — stated as larger than typical PET segmentation studies.

**Quantitative performance (Dice Similarity Coefficient, DSC)**:
- PET model: **DSC(4D-PET) = 0.74 ± 0.06**, improving **19%** relative to inter-expert DSC; **DSC(3D-PET) = 0.82 ± 0.11**.
- CT model: **DSC(4D-CT) = 0.61 ± 0.28** (+4% vs experts); **DSC(3D-CT) = 0.63 ± 0.34** (+15% vs experts).
- Expert manual contours: DSC(4D-Expert) = 0.59 ± 0.24 vs DSC(3D-Expert) = 0.55 ± 0.11 (i.e., experts more accurate on motion-compensated images).
- Metrics also included PPV = TP/(TP+FP) and Hausdorff distance.
- DSC values comparable between internal and external cohorts → acceptable generalisability.

**Deployment status**: Research/open-source tool release (models made publicly available as open source), multicentre prospective validation, but NOT described as CE/FDA-cleared or PACS-deployed. Positioned as ready for clinical workflow integration.

**Limitations stated by authors**: Clinical data not open access; only 8 patients had both 3D and 4D protocols available (and only for CT), limiting direct motion-compensation comparison; the CT model trained on non-compensated images explains why DSC(3D-CT) > DSC(4D-CT); no public PET repositories comparable to LIDC-IDRI (1018 CT scans/1010 patients), ANODE09 (55 CT scans), TIME, ELCAP, LISS.

## KEY FACTS
- nnU-Net was used for both PET and CT lung tumour segmentation models in Carles et al., European Radiology 34:6701–6711 (2024).
- PET nnU-Net achieved DSC 0.74 ± 0.06 on 4D-PET and DSC 0.82 ± 0.11 on 3D-PET in multicentre test sets.
- The PET 4D-DSC represented a 19% improvement over the Dice similarity between expert manual contours.
- CT nnU-Net achieved DSC 0.61 ± 0.28 (4D-CT) and DSC 0.63 ± 0.34 (3D-CT), improvements of 4% and 15% over inter-expert DSC.
- Expert manual contours scored DSC 0.59 ± 0.24 (4D) and 0.55 ± 0.11 (3D), lower than the automated model.
- Training used 560 4D PET images and 100 3D CT images with 5-fold cross-validation from an initial 56-patient training cohort.
- Test sets comprised 270 4D and 19 3D PET images plus 80 4D and 27 3D CT images across 10 centres.
- External generalisability was tested in 19 patients prospectively recruited at 9 other centres.
- Cohorts were the prospective PET-Plan trial (NCT00697333, 24 centres in Germany/Austria/Switzerland), the STRIPE cohort, and one retrospective cohort of NSCLC patients.
- Ground truth was a consensus of two expert delineations, compared additionally against three further experts.
- Both models were released as open source; the study is a multicentre validated research tool, not a CE/FDA-cleared commercial product.
- Authors state the data are not open access and only 8 patients had paired 3D/4D CT protocols.

## Summary
Multicentre nnU-Net lung tumour segmentation on FDG-PET achieved DSC 0.74 (4D) and 0.82 (3D), exceeding inter-expert contour variability, with prospective external validation at 9 centres.

## Sources
- [primary] https://link.springer.com/article/10.1007/s00330-024-10751-2 (published: 2024)
- [primary] https://doi.org/10.1007/s00330-024-10751-2
