Task [Conversation Summary]
# Conversation Summary

## Goal
Conduct an in-depth, search-driven research task on **AI/deep learning across the PET technical workflow**, covering four subtopics:
1. Acquisition enhancement (event positioning, signal/noise suppression incl. TOF, scatter correction)
2. Image reconstruction (data-driven vs model-driven)
3. Post-processing/restoration (supervised and unsupervised denoising)
4. Motion correction (respiratory/cardiac)

For every subtopic: state objective, exact named AI techniques/architectures, mechanism, quantitative effects with units, distinguish simulated/phantom/retrospective/prospective evidence, and note limitations. Deliver a professional research report with primary-source citations and publication dates.

## Instructions / Constraints
- **Cutoff: early 2024.**
- **Explicitly EXCLUDE** the review *"Empowering PET: harnessing deep learning for improved clinical insight"* (Artesani, Bruno, Gelardi, Chiti) and ALL its URLs:
  - eurradiolexp.springeropen.com/articles/10.1186/s41747-023-00413-1
  - pubmed.ncbi.nlm.nih.gov/38321340/
  - pmc.ncbi.nlm.nih.gov/articles/PMC10847083/
  - researchgate.net/publication/378034389_Empowering_PET_harnessing_deep_learning_for_improved_clinical_insight
  - Do NOT open or use any indirect copy of it.
- **Stopping conditions:** Provide sourced evidence cards/conclusions for every named workflow point; explicitly label unknown or unsupported effects.
- Max search rounds default = 4; prefer concurrent tool calls. Every iteration MUST invoke at least one tool before final JSON output. Must reason extensively before each tool call.
- Use `evidence_store` tools to write structured evidence cards (completeness + accuracy, no subjective speculation).

## Discoveries (key findings so far, with quantitative data)
- **Deep-TOF-PET** (PMC9582376): DL-guided generation of TOF from non-TOF brain PET in image space (IS) and sinogram space (SS). SNR improved ~10% (ref TOF), 7% (IS), 3% (SS); noise reduced 22%/16%/7%; contrast enhanced 15%/13%/4%. 140 clinical 18F-FDG brain scans; TOF split into 7 time bins.
- **PET scatter estimation U-Net** (TUM, 5-layer CNN): input emission + CT-derived attenuation factor (AF) sinograms → estimated scatter sinogram; trained on MC-simulated anthropomorphic phantom datasets (lung/pelvis, 3 body sizes, varying statistics) + 2 patient datasets.
- **Respiratory motion correction uExcel OncoFocus** (MDPI 2227-9059/14/1/245): unified DL framework, no external gating device or extended acquisition. RMC reconstructions showed excellent test-retest consistency for SUVmax, SUVmean, MTV, TLG; reduced localization inaccuracy.
- **Data-driven gating**: frequency analysis increased lesion SUVmax by 28.6% vs ungated; multi-bin gating more effective than end-respiratory gating; adaptive binning reduces noise/better resolution-noise tradeoff.
- **Partial volume correction DL** (PMC10963814): U-Net predicts PVC full-dose images from standard or low-dose PET without anatomical data; joint PVC + denoising. Metrics include PSNR, RMSE, SSIM, MRB, MARB.
- **nnU-Net models** (Springer 10.1007/s00330-024-10751-2): open-source lung tumor segmentation on PET/CT with/without respiratory motion compensation.
- **Cardiac motion**: arxiv 2510.00723 (DL motion correction of stress perfusion CMR — NOTE: this is CMR not PET, may be off-target; Dice improved from 0.80 to 0.92/0.91).
- Frontiers 2024 paper has comparative table (note: verify it's not the excluded Artesani review).
- ML4PET/autoPET Challenge 2022 sources found but results not yet fully extracted.

## Accomplished
Evidence cards written to `evidence/notes/`:
- note_553134.md (reconstruction)
- note_44b74d.md (motion correction — uExcel OncoFocus)
- note_947e0b.md (motion correction strategies review)
- note_4eb5bb.md (TOF/acquisition noise)
- note_6e1218.md (scatter correction)

In progress: Round ~2-3 searches. Remaining: cardiac DL motion correction specifics, ML4PET challenge results, supervised/unsupervised denoising details, event positioning, comprehensive reconstruction comparison, then compile final research report.

## Relevant Files
- Evidence notes created: `evidence/notes/note_553134.md`, `note_44b74d.md`, `note_947e0b.md`, `note_4eb5bb.md`, `note_6e1218.md`
- Search spill bodies read: `.ms_agent/web_search/.../bodies/000.md` through `005.md` across multiple timestamped folders (20261125T192224Z, 20261125T192313Z, 20261125T192355Z, 20261125T192437Z, 20261125T192439Z)
- Key source URLs: PMC9582376, MDPI 2227-9059/14/1/245, Springer 10.1007/s00330-024-10751-2, PMC7446936, PMC11308502, TUM portal scatter U-Net, PMC10691821, PMC10963814, PMC9340671, eshi-society.org/autopet-2022, arxiv 2510.00723, arxiv 2108.12412

Please continue based on this summary. was cutted off, because max round(30) exceeded.