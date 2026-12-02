# Research Plan — T5: AI / Deep Learning in Clinical PET Tasks

## Objective
For each of six clinical PET task areas, identify **validated or studied AI methods** with:
- exact named architectures / methods (network names, e.g. U-Net variants, nnU-Net, ResNet, DenseNet, Transformer/ViT, SAM-based)
- cohorts (size, cancer type, tracer), modalities (PET/CT, PET/MR, TOF, low-dose)
- quantitative performance: sensitivity, specificity, Dice/DC, AUC, IoU, HD95, time savings (s/min/%), reproducibility/ICC, dosimetry error (Gy, %), prognostic HR/C-index
- distinguish **clinical deployment** (CE/FDA-cleared, PACS-integrated, multi-centre prospective) vs **research prototype** (single-centre retrospective)

## Six task areas (checklist)
1. **Segmentation** (organs, tumours, MTV/TMTV volume) on PET
2. **Lesion detection & benign/malignant classification** (pulmonary nodules, lymph nodes, whole-body)
3. **Automated quantitative analysis incl. MTV / TMTV** (total metabolic tumour volume)
4. **Radiotherapy planning & GTV delineation** (OARs, dose response, auto-planning)
5. **Personalized internal dosimetry** (voxel dosimetry, PRRT, Y-90, Lu-177, I-131)
6. **Radiomics / radiogenomics** (imaging + genetics for diagnosis/prognosis; IDH, MGMT, EGFR, KRAS, Ki-67, PD-L1)

## Constraints
- Cutoff: early 2024 (publications ≤ 2024-03).
- EXCLUDE review "Empowering PET: harnessing deep learning for improved clinical insight" (Artesani, Bruno, Gelardi, Chiti) and these URLs:
  - https://eurradiolexp.springeropen.com/articles/10.1186/s41747-023-00413-1
  - https://pubmed.ncbi.nlm.nih.gov/38321340/
  - https://pmc.ncbi.nlm.nih.gov/articles/PMC10847083/
  - https://www.researchgate.net/publication/378034389_...
  - Also exclude its citation list / indirect copies.
- No fabrication; record publication dates.

## Search rounds (plan)
- R1: Broad per-area queries (segmentation/Dice, lesion detection/AUC, MTV/TMTV automation, GTV RT, dosimetry error, radiogenomics).
- R2: Fill gaps — named architectures, deployment status, exact numbers.
- R3: Enumerative sources (comparative tables, registries, trials), counter-evidence/limitations.
- R4: Verification of key numbers via primary sources / PubMed abstracts.

## Acceptance criteria
All six areas covered with ≥2 named methods each, quantitative metrics where sources report them, deployment-vs-prototype labelled, limitations + citations.
