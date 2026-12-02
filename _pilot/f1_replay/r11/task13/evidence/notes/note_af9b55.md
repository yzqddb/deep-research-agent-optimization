# CE-marked Pionus (PAIRE, nnU-Net) AI-assisted TMTV/Dmax: 41% faster (152 s vs 255 s), ICC 0.91-0.97, LBCL n=56

## Metadata
- **Note ID**: `af9b55`
- **Task ID**: `T5`
- **Tags**: `time_savings`, `TMTV`, `Dmax`, `lymphoma`, `Pionus_PAIRE`, `nnU-Net`, `commercial_deployment`, `CE_mark`, `reproducibility`, `quantification`
- **Quality Score**: 80/100
- **Created**: 2026-11-26T03:25:48

## Content
**Study:** Micheletti V, Marchal É, Gambiez M, et al. "AI-assisted [18F]FDG PET/CT quantification: a time-saving approach in large B-cell lymphoma?" EJNMMI Physics 2026;13:106. DOI 10.1186/s40658-026-00923-y. (Note: published after the early-2024 cutoff, but it evaluates a CE-marked commercial product trained on data collected Oct 2018–Oct 2021 and cites pre-2024 literature — retained as the clearest explicit time-savings evidence for automated quantitative PET analysis.) Authors declare no funding and no financial or proprietary interests.

**Objective:** Quantify whether a **commercialised, CE-marked** deep-learning segmentation tool reduces physician time for total metabolic tumour volume (TMTV) and Dmax (greatest distance between two lesions) measurement in large B-cell lymphoma (LBCL), and whether it preserves reproducibility.

**Method — exact named products/architectures:**
- AI tool: **Pionus® v1.1.0, PAIRE, Paris, France** — CE-marked; uses a **3D deep convolutional neural network based on the nnU-Net architecture** to detect lesions in [18F]FDG PET/CT.
- Training regimen: **4993 studies** for the training phase; during training **all lesions including inflammatory (infectious or granulomatosis) and tumoral uptakes were included without distinction**.
- Viewer/quantification software: **LIFEx v7.2** (Nioche et al., Cancer Res 2018;78:4786-9).
- Segmentation threshold: **41% of SUVmax per lesion**, in accordance with EANM procedure guidelines (Boellaard et al., EJNMMI 2015;42:328-54).
- Two methods compared by two nuclear medicine physicians (R1: VM, R2: EM), separated by at least three months: (a) expert-led fully manual lesion selection + 41% threshold (current state of the art); (b) AI-assisted: Pionus detects/delineates, then reader manually deletes non-LBCL volumes and adds lesions missed by the solution.
- Metrics: TMTV (mL) = sum of individual lesion metabolic volumes; Dmax (cm) = distance between the two most distant lesions. Time recorded for reader #1 from opening the viewer.

**Cohort / modality:** Retrospective, **two French institutions, October 2018 – October 2021**, **56 LBCL patients** undergoing [18F]FDG PET/CT as part of their **pre-CAR T-cell workup**. Ann Arbor staging: **14% no disease, 25% stage I-II, 61% stage III-IV**. Acquisition: 6 h fasting, blood glucose < 12 mmol/L, PET acquired 1 h post-injection.

**Quantitative results (explicitly reported):**
- AI-assisted delineation mean time **152 s ± 134** vs fully manual **255 s ± 270**, **p < 0.001** — i.e., **41% faster**, saving a mean **104 s per patient (1 min 44 s)**.
- Across the 56-patient sample, **1.61 hours of medical time** would have been saved.
- Time saved correlated with TMTV: **Pearson r = 0.67, p < 0.001** (largest benefit in high tumour burden).
- **No significant differences in TMTV or Dmax between the two methods.**
- Intraclass correlation coefficients between readers: **TMTV 0.91 and 0.95**; **Dmax 0.97 and 0.95** — strong inter-reader agreement.

**Contextual claims:** The number of PET scans performed worldwide each year is growing much faster than the population of nuclear medicine physicians; DL-based detection/segmentation solutions are commercialised and tending toward clinical implementation, but integration is hampered by low levels of evidence regarding accuracy, reliability and reproducibility. Prior DL applications in nuclear medicine proved valuable for optimising injected activity and/or acquisition time via denoising.

**Limitations stated:** Impact on the integrated clinical workflow has yet to be assessed; single task (TMTV/Dmax in LBCL), small n = 56, retrospective, two readers only; time measured only for reader #1; authors note that human supervision/correction remains necessary.

**Other relevant named works cited by this paper (useful leads for automated PET quantification):**
- Blanc-Durand P, Jégou S, Kanoun S, et al. "Fully automatic segmentation of diffuse large B cell lymphoma lesions on 3D FDG-PET/CT for total metabolic tumour volume prediction using a convolutional neural network." Eur J Nucl Med Mol Imaging 2021;48:1362-70 (DOI 10.1007/s00259-020-05080-7).
- Karimdjee M, Delaby G, Huglo D, et al. "Evaluation of a convolution neural network for baseline total tumor metabolic volume on [18F]FDG PET in diffuse large B cell lymphoma." Eur Radiol 2023;33:3386-95 (DOI 10.1007/s00330-022-09375-1).
- Boellaard R, Buvat I, Nioche C, et al. "International benchmark for total metabolic tumor volume measurement in baseline 18F-FDG PET/CT of lymphoma patients: a milestone toward clinical implementation." J Nucl Med 2024;65:1343-8 (DOI 10.2967/jnumed.124.267789).
- Girum KB, Rebaud L, Cottereau A-S, et al. "[18F]-FDG PET maximum-intensity projections and artificial intelligence: a win-win combination to easily measure prognostic biomarkers in DLBCL patients." J Nucl Med 2022;63:1925-32.
- Blanc-Durand P, Van Der Gucht A, Schaefer N, Itti E, Prior JO. "Automatic lesion detection and segmentation of 18F-FET PET in gliomas: a full 3D U-Net convolutional neural network study." PLoS ONE 2018;13:e0195798.
- Revailler W, Cottereau AS, Rossi C, et al. Diagnostics 2022;12:417 (VNET TMTV, see separate note).

## KEY FACTS
- Study: Micheletti et al., EJNMMI Phys 2026;13:106, DOI 10.1186/s40658-026-00923-y (post-cutoff publication, commercial product evaluated on 2018-2021 data).
- Commercial tool: Pionus v1.1.0 (PAIRE, Paris, France), CE-marked, 3D CNN built on nnU-Net, trained on 4993 studies (inflammatory + tumoral uptake included without distinction).
- Cohort: 56 LBCL patients, pre-CAR-T [18F]FDG PET/CT, two French centres, Oct 2018-Oct 2021; Ann Arbor 14% no disease / 25% stage I-II / 61% stage III-IV.
- Time: AI-assisted 152 ± 134 s vs manual 255 ± 270 s, p < 0.001 => 41% faster, 104 s (1 min 44 s) saved per patient; 1.61 h saved over 56 patients.
- Time saved correlates with TMTV, r = 0.67, p < 0.001 (greatest benefit in high tumour burden).
- No significant difference in TMTV or Dmax between AI-assisted and manual methods.
- Inter-reader ICC: TMTV 0.91 and 0.95; Dmax 0.97 and 0.95.
- Both arms used 41% SUVmax threshold per EANM guidelines; analysis in LIFEx v7.2; two readers, >= 3-month washout.
- Limitation: workflow impact not yet assessed; n=56, retrospective; human correction still required.

## Summary
Using the CE-marked nnU-Net-based Pionus v1.1.0 (PAIRE) in 56 LBCL patients, AI-assisted TMTV/Dmax quantification was 41% faster (152 s vs 255 s, 104 s saved per patient, p<0.001) with no loss of accuracy and ICCs 0.91-0.97.

## Sources
- [primary] https://link.springer.com/article/10.1186/s40658-026-00923-y (published: 2026)
- [primary] https://doi.org/10.1186/s40658-026-00923-y
- [secondary] https://welcome.ai/content/ai-segmentation-reduces-tumor-quantification-time-in-lymphoma-care (published: 2026)
