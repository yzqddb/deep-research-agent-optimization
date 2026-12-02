# Gong/Berg/Cherry/Qi, Proc. IEEE 2020 — full PET workflow ML enumeration (detector → reconstruction)

## Metadata
- **Note ID**: `fdda1f`
- **Task ID**: `task13`
- **Tags**: `pet`, `workflow`, `event-positioning`, `tof`, `attenuation-correction`, `scatter`, `reconstruction`, `enumerative-source`, `pre-cutoff`, `review`
- **Quality Score**: 92/100
- **Created**: 2026-11-26T03:28:01

## Content
## Content
Source: Gong K, Berg J, Cherry SR, Qi J, "Machine Learning in PET: from Photon Detection to Quantitative Image Reconstruction", Proceedings of the IEEE, 2020, 108(1):51–68, DOI 10.1109/JPROC.2019.2936809. Peer-reviewed, independent (academic authors), table-based enumerative survey — the strongest single workflow-side coverage source found for this task. Pre-cutoff (published online 2019-08; issue Jan 2020).

Verbatim enumeration of ML applications by PET processing stage (as organised in the paper, with the specific named methods/algorithms it lists):

1. **Event positioning / interaction localisation** — ML replaces classical centre-of-gravity and analytical fitting: **CNN**, **ANN (fully connected / MLP)**, **Levenberg–Marquardt (LM) trained models**, and **algebraic training**; inputs are SiPM/PMT crystal-block hit patterns. Explicitly contrasted against conventional **center-of-gravity** and **fitting** approaches. Deep-learning DOI/positioning improves spatial resolution at block edges where Anger logic loses linearity.

2. **Depth of interaction (DOI)** — learned DOI estimation from single-ended readout waveforms/hit patterns to mitigate parallax error.

3. **Inter-crystal scatter (ICS) rejection within the detector block** — **Support Vector Machine (SVM)** classification and **ANN-based triplet rejection** for identifying scattered events inside a crystal block.

4. **Time-of-flight (TOF) timing / signal-noise suppression** — **CNNs applied to digitised LYSO-PMT waveforms** for pulse-shape-based timing improvement. Reported effect figures: coincidence timing around **~200 ps FWHM corresponds to ~3 cm** TOF localisation uncertainty; material/scintillator decay-time contrast given as **BGO ~2 ns vs LSO ~200 ps**.

5. **Random coincidence estimation** — ML surrogates for the conventional delayed-window method.

6. **Attenuation correction** — explicitly named DL methods: **ZeDD CT** (zero-dose CT / CT-free attenuation via GAN synthesis), **DIVIDE** (Discrete Volume-to-Intensity-Density Estimation, MR-only attenuation), and **Deep-DAC** (deep learning direct attenuation correction from emission data). This is the key enumeration extending beyond the seed list.

7. **Scatter estimation/correction** — ML estimators of the scatter distribution replacing single-scatter simulation / model-based approaches.

8. **Image reconstruction / quantitative reconstruction** — learned regularisers, unrolled iterative reconstruction, and data-driven reconstruction for low-count / limited-data quantitative PET.

Quantitative context stated: typical clinical PET data composition is approximately **1 : 1 : 1 true : scatter : random** coincidences, motivating learned scatter/random handling.

Why this matters: it maps SIX seed categories (event positioning; signal/noise suppression incl. TOF; scatter correction; data-driven & model-driven reconstruction; plus partial coverage of restoration/denoising) AND surfaces NEW categories absent from the seed list — attenuation correction (ZeDD CT, DIVIDE, Deep-DAC), DOI estimation, inter-crystal scatter rejection, random coincidence estimation.

## KEY FACTS
- Gong, Berg, Cherry & Qi, "Machine Learning in PET: from Photon Detection to Quantitative Image Reconstruction", Proceedings of the IEEE, 2020, 108(1):51-68, DOI 10.1109/JPROC.2019.2936809.
- The paper is a peer-reviewed, table-organised enumeration of ML/DL across the whole PET photon-detection-to-reconstruction chain.
- Event positioning methods named: CNN, ANN, Levenberg-Marquardt (LM) trained models, algebraic training; baselines named: center-of-gravity and fitting.
- Depth of interaction (DOI) estimation is treated as a separate ML application to reduce parallax error.
- Inter-crystal scatter rejection methods named: Support Vector Machine (SVM) classification and ANN-based triplet rejection.
- TOF timing uses CNNs on digitized LYSO-PMT waveforms; ~200 ps FWHM timing equals ~3 cm TOF localisation uncertainty.
- Scintillator decay-time contrast stated: BGO ~2 ns versus LSO ~200 ps.
- Random coincidence estimation is listed as an ML application replacing the delayed-window method.
- Attenuation-correction DL methods named verbatim: ZeDD CT, DIVIDE, Deep-DAC.
- Scatter estimation/correction is listed with ML estimators replacing model-based single-scatter simulation.
- Learned regularisers, unrolled iterative reconstruction and data-driven reconstruction are listed for quantitative image reconstruction.
- Typical clinical PET coincidence composition is about 1:1:1 true:scatter:random.
- Newly surfaced categories beyond the seed list: attenuation correction, DOI estimation, inter-crystal scatter rejection, random coincidence estimation.

## Summary
Gong et al. (Proc. IEEE 2020) enumerates ML/DL methods for every PET stage from event positioning and TOF timing through attenuation, scatter and randoms correction to learned reconstruction, naming ZeDD CT, DIVIDE, Deep-DAC, SVM/ANN ICS rejection and CNN waveform timing.

## Sources
- [primary] https://doi.org/10.1109/JPROC.2019.2936809 (published: 2020-01-01)
