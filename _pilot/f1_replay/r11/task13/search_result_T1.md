Task [Conversation Summary]
# Conversation Summary

## Goal
Find **independent enumerative/overview sources** mapping AI/deep learning applications across the full PET imaging workflow and clinical PET tasks, to extend a seed coverage list. Return source-exact names of methods/tasks, bibliographic details, dates, effect figures, and newly surfaced categories.

## Instructions / Constraints (critical)
- **STRICT CUTOFF: early 2024.** Prefer primary research and independent peer-reviewed reviews/systematic reviews/official technical papers.
- **ABSOLUTELY PROHIBITED review:** "Empowering PET: harnessing deep learning for improved clinical insight" by Alessia Artesani et al. Do NOT access/retrieve/quote/cite/use it or these URLs:
  - https://eurradiolexp.springeropen.com/articles/10.1186/s41747-023-00413-1
  - https://pubmed.ncbi.nlm.nih.gov/38321340/
  - https://pmc.ncbi.nlm.nih.gov/articles/PMC10847083/
  - https://www.researchgate.net/publication/378034389_...
  - NOTE: This prohibited content has repeatedly spilled into search results; must delete those files on disk and exclude domain `springeropen.com` from later calls.
- **Seed names to cover verbatim:** event positioning; signal/noise suppression incl. TOF; scatter correction; data-driven & model-driven reconstruction; supervised/unsupervised restoration; respiratory/cardiac motion correction; segmentation; lesion detection/classification; MTV/TMTV; radiotherapy GTV; dosimetry; radiomics/radiogenomics.
- Stopping condition: return enumerative coverage + newly discovered exact names + credible citations sufficient to guide targeted retrieval.
- Max 4 search rounds default (currently in Round 2). One round ≈ ≤3 conversation advances. Use concurrent tool calls. Must invoke ≥1 tool per iteration before final JSON. Reason extensively before each call.

## Discoveries (key independent sources found, with verbatim enumerations)
1. **BJR Reader & Pan** — clean three-approach taxonomy: direct data-driven / iterative unrolled / model-based w/o training data, with named methods.
2. **Hashimoto RRT review** — strongest candidate for supervised vs unsupervised restoration enumeration. Confirmed **Noise2Noise** (self-supervised) and **Noise2Void** (unsupervised, blind-spot). Covers TOF/event-positioning + direct-reconstruction taxonomy.
3. **Gong, Berg, Cherry & Qi**, *"Machine Learning in PET: from Photon Detection to Quantitative Image Reconstruction"*, Proceedings of the IEEE, 2020, 108(1):51–68, DOI 10.1109/JPROC.2019.2936809 — **BREAKTHROUGH table-based enumerative source**. Covers event positioning (CNN/ANN/LM/algebraic training vs center-of-gravity/fitting), DOI, inter-crystal scatter (SVM, ANN triplet rejection), TOF timing (CNNs on LYSO-PMT digitized waveforms; ~200 ps FWHM → 3 cm uncertainty), random coincidences, attenuation correction (**ZeDD CT, DIVIDE, Deep-DAC**), scatter estimation. Typical clinical ratio ~1:1:1 true:scatter:random. BGO ~2 ns vs LSO ~200 ps.
4. **Lamare et al., "PET Respiratory Motion Correction: Quo Vadis?"** — authoritative independent motion-correction enumeration: acquisition synchronization (external devices vs data-driven), motion estimation, motion correction; organ-specific rigid motion to 1-D surrogate (Livieratos 2005b, Liu 2011, Chan 2013); voxel-specific linear model (Chan 2018); phase-gated PET registration; image-space vs within-reconstruction correction; PET/CT and PET/MRI.
5. **JNM 65(4):623** — "Clinical Evaluation of Deep Learning for Tumor Delineation on 18F-FDG PET/CT of Head and Neck Cancer" — HNC PET GTV DL benchmark (ISRCTN16907234).
6. **Currie & Rohren, "The Role of Artificial Intelligence in Theranostics"** — JNM Technol 2025, 53:82S–91S, DOI 10.2967/jnmt.125.270251. ⚠️ POST-CUTOFF (Dec 2025) — flag as corroborative nomenclature only. Has Table 1 verbatim radiomics-feature enumeration (first-order geometry/shape/count-density; second-order intensity/GLCM/NGLCM/GLRLM/GLSZM/GLDZM/NGTDM/NGLDM; third-order texture/wavelet/Fourier/Haar; SUV, GTV, MTV, TLG). Also U-Net CNN PSMA GTV delineation refs (68Ga-PSMA ref 8; 18F-PSMA-1007 ref 11).
7. **RECOMIA tMTV lymphoma study** (EJNMMI Res 2026, PMC13048871) — post-cutoff; mentions **TMTV-Net** (Yousefirizi et al., multi-resolution 3D U-Nets).

## Accomplished
- Research plan created; evidence store initialized (was empty).
- Round 1 (broad discovery) done; Round 2 (clinical-side seeds) underway.
- Evidence cards written: note_6f70cf, note_343ad1, note_610181, note_29f56f (Proc. IEEE, radiomics/motion/GTV cards).
- Prohibited-content spill files deleted when encountered.

## In Progress / Remaining
- **Write remaining evidence cards**: GTV/dosimetry/radiomics card (last write_note call FAILED — see below), motion-correction Lamare card, Gong Proc.IEEE detail card.
- **Remaining gaps to search**: internal dosimetry (≤2024 equivalent of Currie&

Please continue based on this summary. was cutted off, because max round(30) exceeded.