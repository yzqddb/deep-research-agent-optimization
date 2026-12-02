# autoPET Challenge 2022 (MICCAI/ESHI): whole-body FDG-PET/CT lesion segmentation — dataset, metrics, leaderboard results

## Metadata
- **Note ID**: `25eae6`
- **Task ID**: `task13`
- **Tags**: `PET`, `deep-learning`, `segmentation`, `challenge`, `autoPET`, `nnU-Net`, `FDG`
- **Quality Score**: 90/100
- **Created**: 2026-11-26T03:27:14

## Content
## Content
**Challenge setup** (ESHI announcement + official leaderboard autopet.org/autopeti.html, retrieved 2026-11-25; challenge ran 1 April – 31 Aug 2022, MICCAI 2022 Sept 18–22): First autoPET challenge on automated tumor lesion segmentation on whole-body FDG-PET/CT, organized by MIDAS.lab (Sergios Gatidis, Thomas Küstner, Marcel Früh — University Hospital Tübingen) with LMU Munich (Clemens Cyran, Michael Ingrisch, Matthias Fabritius). Dataset: 1,014 studies of 900 patients (melanoma, lymphoma, lung cancer + negative controls), single site (Tübingen), released on TCIA under CC BY (DOI 10.7937/gkr0-xv29). Scanners: Siemens Biograph mCT, mCT Flow, Biograph 64, GE Discovery 690. Tübingen protocol: ~350 MBq 18F-FDG, ~60 min uptake, iterative PET reconstruction (3 iterations, 21 subsets) with 2 mm FWHM Gaussian post-smoothing; LMU: ~250 MBq FDG, same reconstruction. Final test: 150 studies (100 same hospital, 50 from LMU Munich to assess generalizability). Evaluation metrics: (1) foreground Dice score (50% weight), (2) false-positive volume of non-overlapping connected components (25%), (3) false-negative volume of missed positive components (25%). Submissions as docker containers; algorithms required to be open-sourced.

**Final leaderboard (held-out test set)**:
1. Blackbean — mean rank 1.75; Dice 0.6226 (rank 1), FN volume 0.5445, FP volume 2.8372 (arXiv 2210.07490).
2. BDAV — Dice 0.6208, FN 0.7518, FP 3.6111 (arXiv 2209.07705; false-positive reduction strategy).
3. FightTumor — Dice 0.6064, FN 0.4681 (best sensitivity), FP 5.1026 (JunMa11/PETCTSeg).
4. UIH-FL — Dice 0.6096, FN 0.8316, FP 4.8533 (arXiv 2209.07851).
5. heiligerl — Dice 0.6052, FN 0.6287, FP 5.8741 (arXiv 2209.01112).
nnU-Net baseline — Dice 0.6620 (highest raw Dice of all entries!), FN volume 1.2423, FP volume 9.3157 (worst FP control → ranked 6th by composite metric; github lab-midas/autoPET nnUNet_baseline).
6. Subtle Medical — Dice 0.5998, FN 1.5490, FP 2.1199 (arXiv 2210.08068).
7. FlemingsTeam (PriorNet) — Dice 0.5900, FN 1.2067, FP 10.2217 (arXiv 2210.02203).
8. Zzw_in_US (nnUNet+SwinTransformer+Restormer+CGFN) — Dice 0.5764, FN 1.2100, FP 11.7992.
9. PET_TEAM — Dice 0.5460, FN 1.0402, FP 6.6386; their technical report (arXiv 2209.01212) reported 0.7574 Dice, 0.0299 FP volume, 0.2538 FN volume on the TRAINING/preliminary set — illustrating train-vs-held-out generalization gap.
10. BAMF 5-fold UNet — Dice 0.5541; 11. nki-radiology 0.5655; 12. SKJP 0.4178 (best FP volume 1.3992); 13. FMISL 0.5342; 14. Dolphins 0.3734 (FP volume 99.6526, catastrophic false positives).

**Challenge summary publication**: Gatidis S., Früh M., Fabritius M.P., et al., "Results from the autoPET challenge on fully automated lesion segmentation in oncologic PET/CT imaging", Nature Machine Intelligence 6:1396–1405 (2024), DOI 10.1038/s42256-024-00912-9.

**Key observations**: U-Net/nnU-Net family dominated all submissions; physiologic FDG uptake (brain, bladder, myocardia, kidneys, brown fat/hila) is the main false-positive driver; the composite ranking deliberately penalizes large false-positive volumes over pure Dice; cross-site (Tübingen→Munich) testing assessed robustness; top teams reached only ~0.62 Dice, showing whole-body lesion segmentation remains hard. Follow-up AutoPET-II/part-2 domain-generalization challenge (J Nucl Med 2026;67(3):481-488, PMC12955503): best team average Dice 0.5038, mean FP volume 87.8388 mL, mean FN volume 8.4154 mL; nnU-Net most-used framework (mostly 3D U-Net); out-of-domain performance deteriorated substantially especially on pediatric and PSMA data — evidence of limited generalization of DL segmentation.

**Evidence type**: Retrospective clinical data, expert manual annotations (radiologist with 10 y experience at Tübingen, 5 y at LMU), held-out blinded docker-based testing.

## NAMES MENTIONED
- autoPET Challenge 2022 (ESHI / MICCAI 2022)
- nnU-Net baseline
- Blackbean (team)
- BDAV (team)
- FightTumor (team)
- UIH-FL (team)
- heiligerl (team)
- Subtle Medical (team)
- FlemingsTeam / PriorNet
- Zzw_in_US (Swin Transformer, Restormer, CGFN)
- PET_TEAM, BAMF Health, nki-radiology, SKJP, FMISL, Dolphins
- AutoPET II / AutoPET Challenge Part 2: Domain Generalization
- FDG-PET-CT-Lesions dataset (TCIA, DOI 10.7937/gkr0-xv29)
- Nature Machine Intelligence challenge summary (Gatidis et al. 2024, 6:1396–1405)

## KEY FACTS
- autoPET 2022: first MICCAI/ESHI challenge for automated whole-body FDG-PET/CT lesion segmentation; training set 1,014 studies / 900 patients (Tübingen), test set 150 studies (100 in-domain + 50 LMU Munich).
- Metrics: foreground Dice (50% weight), false-positive volume (25%), false-negative volume (25%).
- Winner Blackbean: Dice 0.6226, FN vol 0.5445, FP vol 2.8372.
- nnU-Net baseline achieved highest raw Dice 0.6620 but FP volume 9.3157 → composite rank 6.
- PET_TEAM: Dice 0.7574 on training/preliminary set vs 0.5460 on final test — quantifies generalization gap.
- Worst entry (Dolphins): Dice 0.3734 with FP volume 99.6526 — uncontrolled false positives from physiologic uptake.
- All top methods were U-Net/nnU-Net-family 3D convolutional encoder-decoder networks trained on paired PET(SUV)+resampled CT.
- Challenge summary paper: Gatidis et al., Nature Machine Intelligence 2024;6:1396-1405, DOI 10.1038/s42256-024-00912-9.
- AutoPET domain-generalization follow-up (J Nucl Med 2026;67(3):481-488): best mean Dice 0.5038, mean FP volume 87.8388 mL, mean FN volume 8.4154 mL; out-of-domain drop largest on pediatric and PSMA data.
- Acquisition protocols: ~350 MBq (Tübingen) / ~250 MBq (LMU) 18F-FDG; iterative recon 3 iterations/21 subsets, 2 mm FWHM Gaussian smoothing.

## Summary
autoPET 2022 challenge benchmark: 1014-study FDG-PET/CT lesion segmentation dataset; winner Dice 0.6226, nnU-Net baseline Dice 0.6620 but poor false-positive control; Nat Mach Intell 2024 summary; follow-up shows out-of-domain Dice drops to 0.5038.

## Sources
- [primary] https://www.eshi-society.org/autopet-2022
- [primary] https://www.autopet.org/autopeti.html
- [primary] https://arxiv.org/abs/2209.01212 (published: 2022-08-31)
- [secondary] https://pmc.ncbi.nlm.nih.gov/articles/PMC12955503 (published: 2026-03-01)
