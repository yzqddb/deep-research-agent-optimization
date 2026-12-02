1. Image Acquisition Enhancement

1.1 Objective: ML replaces analytic methods (Anger-logic, fixed windows) in PET chain (detection, positioning, coincidence, timing, corrections). Context: TOF-PET ~200ps FWHM vs early BGO ~2ns; better timing reduces randoms R=2·τ·S1·S2. Visvikis et al. define this as "physics component" of AI.

1.2 Event Positioning/Crystal ID/DOI
Objective: Recover sub-crystal localization, identify crystals, estimate DOI to mitigate parallax.
Techniques/Effects:
- Labella 2020 (CNN): Edge/corner ID 99.0% vs 49.2%; spatial error 0.38mm vs 0.76mm; DOI 2.75mm FWHM.
- LaBella 2021 (CNN+prismatoid): Weighted DOI error 1.92mm vs 3.04mm FWHM.
- Enríquez-Mier-Y-Terán 2024 (DNN): Photoelectric ID 90%, Compton-photoelectric 82%. Reveals inter-crystal scatter direction mismatch with Klein-Nishina model.
- Clement (ResNet18): Monolithic LYSO MAE 1.48mm vs 6.16mm (centroiding).
Caveat: Evidence mostly Monte-Carlo/phantom; lack prospective clinical validation by 2024.

1.3 Learned Coincidence Sorting/Random Reduction
Objective: Reduce randoms (5-60% of prompts) without sacrificing efficiency.
Technique/Effects: Oliver/Rafecas MLP on singles list-mode data (features: Δt, E1+E2, Δz, angular sector). At 94% efficiency: Randoms fraction 69%→53%; CRC 0.72→0.79; Spill-over 65%→60%. Advantage vanishes at low activity (0.2 mCi). Simulation-only evidence.

1.4 DL TOF Timing & Non-TOF→TOF Synthesis
Objective: Improve CTR from waveforms or synthesize TOF for non-TOF scanners.
Waveform CTR Gains: Berg & Cherry 2018 (~20% gain); Onishi 2022 (~10%); Loignon-Houle 2025 (BGO 115±2 ps, 26% improvement over LED).
Non-TOF→TOF Synthesis:
- Deep-TOF-PET (CycleGAN): IS SSIM 0.99, SS SSIM 0.98. Lesion SNR +10% (IS), Noise -22% (IS), Contrast +15% (IS). SUV bias -0.02%.
- DeepTOFSino (ResNet): Better for low-dose up-sampling (SS domain).
Note: No NECR improvement figures reported for synthesis methods.

1.5 DL Scatter & Attenuation Estimation
Scatter:
- DSE (U-Net, Berker/Kachelriess): Inputs: prompts, log ACF, 1/ACF. 40x faster than SSS (5.3s vs 3.5min per bed). Scatter NMAE 7.1%. Inherits SSS errors.
- DLSE (Laurent 2023): Models all scatter coincidences via MC training. More accurate than SSS, faster than MC.
Attenuation:
- McMillan & Bradshaw: Generate attenuation maps from emission data (removes need for CT/transmission scan). Expands PET/MRI/PET-only capabilities. Limitations: Generalization/hallucination risks.
Related systems: ZeDD CT, DIVIDE, Deep-DAC.

1.6 Summary Table
| Stage | Method | Effect |
|---|---|---|
| Crystal ID | CNN | Edge ID 99% vs 49%; Error 0.38mm vs 0.76mm |
| DOI | CNN+Light Guide | Error 1.92mm vs 3.04mm FWHM |
| Coincidence | MLP ANN | Randoms 69%→53%; CRC 0.72→0.79 |
| Timing | CNN Waveforms | ~20% CTR gain |
| TOF Synth | CycleGAN | Noise -16%, Contrast +13%, SUV bias -0.02% |
| Scatter | U-Net DSE/DLSE | ~40x speedup vs SSS; NMAE 7.1% |

Overall: Order-of-magnitude speedups and double-digit % improvements in positioning/timing/randoms. Major caveat: Detector-side evidence largely simulation-based, lacking clinical validation.