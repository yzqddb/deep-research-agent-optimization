# CNN waveform TOF timing estimation: BGO 115 ps FWHM vs LED (Loignon-Houle 2025), Berg & Cherry 2018 ~20% CTR gain, Onishi 2022 ~10%

## Metadata
- **Note ID**: `b12dca`
- **Task ID**: `T2-T4`
- **Tags**: `acquisition`, `TOF`, `timing_resolution`, `CNN`, `SiPM`, `waveform`, `event_positioning`, `quantitative`
- **Quality Score**: 92/100
- **Created**: 2026-11-26T03:32:32

## Content
## Content
**Fills the previously-flagged UNKNOWN: "quantitative ps gains of DL waveform event timing" (note d1d70c).**

### Primary source A — Loignon-Houle F, Kratochwil N, Toussaint M, Lowis C, Ariño-Estrada G, Gonzalez AJ, Auffray E, Lecomte R.
"Improving timing resolution of BGO for TOF-PET: a comparative analysis with and without deep learning." **EJNMMI Physics, 2025-01-17; 12:2.** DOI 10.1186/s40658-024-00711-6 (PMID 39821728, PMCID PMC11739447). Received/accepted late 2024 (s40658-024-00711-6 → 2024 submission line).

**Objective / problem:** Coincidence Time Resolution (CTR) limits TOF localization along the line of response. BGO scintillation is slow, causing large **time walk** with leading-edge discrimination (LED), degrading CTR. Two remedies are compared: (a) **two-threshold time-walk correction (TWC)** using rise-time; (b) a **CNN trained on digitized waveforms** (uses many waveform points rather than 1 or 2 thresholds).

**Architectures / estimators compared explicitly:**
- **LED** — one data point: crossing time at a threshold on the rising edge (standard estimator, baseline).
- **TWC** — two data points: second, higher threshold measures rise time for time-walk correction.
- **CNN** — multiple waveform data points: convolutional neural network trained on the digitized rising edges of the waveforms.

**Experimental setup / evidence type:** **Physical bench measurement (not simulation, not patient data).** 22Na radioactive source (511 keV) placed between two detectors of teflon-wrapped BGO crystals coupled with Meltmount glue to **FBK NUV-HD-MT SiPMs** (metal-trench technology reducing SiPM crosstalk) read out by **high-frequency (HF) electronics**. Two crystal geometries: **2×2×3 mm³** and **2×2×20 mm³**.

**Quantitative results (exact, with units):**
- **2×2×3 mm³ BGO:** CNN CTR = **115 ± 2 ps FWHM**; TWC = **129 ± 2 ps FWHM**; both quoted as gains of **26% (CNN)** and **18% (TWC)** relative to the standard LED estimator (implying LED ≈ 155 ps FWHM).
- **2×2×20 mm³ BGO:** CNN and TWC give **similar CTR, both ≈ 240 ps FWHM**, a **~15% gain over LED**; the CNN shows **better tail suppression in the coincidence time histogram**.
- Context values cited: state-of-the-art CTRs under 511 keV with FBK NUV-HD SiPMs + HF readout; sub-100 ps TOF-PET demonstrated with divalent-ion co-doped LYSO:Ce (Nadig et al. Phys Med Biol 2023;68(7):075002); digital SiPM channel in 65 nm CMOS achieving **17.5 ps FWHM single-photon timing** (Nolet et al. NIM-A 2018;912:29-32).

**Stated limitations / conclusion (important caveat):** full-waveform digitization required for the CNN is high implementation complexity, and for **longer BGO crystals the simpler two-threshold TWC captures most of the essential information**, matching CNN performance — i.e., the DL advantage vanishes with crystal length. Future work: novel architectures and determining necessary digitization granularity to optimize the CTR / complexity / power trade-off for full multi-channel TOF-PET systems.

### Related DL waveform-timing works named by this source (pre-cutoff, with their numbers)
- **Berg E, Cherry SR.** "Using convolutional neural networks to estimate time-of-flight from PET detector waveforms." Phys Med Biol 2018;63(2):02LT01. DOI 10.1088/1361-6560/aa9dc5 (PMID 29182151, PMC5784837). **First CNN-on-waveform TOF estimator**: CTR of lutetium fine silicate (LFS) crystals + PMTs improved by **~20%** vs classical LED, CNN trained on coincident waveforms measured at different radioactive-source positions.
- **Onishi Y, Hashimoto F, Ote K, Ota R.** "Unbiased TOF estimation using leading-edge discriminator and convolutional neural network trained by single-source-position waveforms." Phys Med Biol 2022;67(4):04NT01. DOI 10.1088/1361-6560/ac508f (PMID 35100575). CNN combined with LED, trained on waveforms at a **single source position** → **~10% CTR improvement** for LYSO coupled to multi-pixel photon counters (MPPCs).
- **Direct reconstruction-free positron imaging:** CNN used for TOF estimation reaching **CTR close to 30 ps FWHM**, but only for thin Cherenkov radiators coupled to microchannel-plate PMTs, requiring long acquisition times due to low 511 keV sensitivity.
- **Maebe J, Vandenberghe S.** "Simulation study on 3D convolutional neural networks for time-of-flight prediction in monolithic PET detectors using digitized waveforms." Phys Med Biol 2022;67(12):125016. DOI 10.1088/1361-6560/ac73d3 (PMID 35617948).
- **Label-free timing analysis of SiPM-based modularized detectors with physics-constrained deep learning**, Machine Learning: Science and Technology (IOPscience), DOI 10.1088/2632-2153/acfd09 — physics-constrained NN timing; reported sub-10 ps intrinsic resolution in a dual-channel toy experiment and 384 ps std-dev timing spread in a realistic ECAL setup (CNN beating fully-connected and LSTM models).
- Hardware/neural front-end precedents: Geoffroy et al., IEEE Trans Nucl Sci 2015;62(3):824-31 (**real-time ANN on FPGA for triple-coincidence recovery**); Leroux et al., IEEE TNS 2009;56(3):588-95 (**ANN-based time discrimination for PET**); Ai et al., IEEE TNS 2023;70(6):971-8 (**PulseDL-II** system-on-chip NN accelerator for timing and energy extraction); Muntean et al., IEEE JSTQE 2024;30(1):1-13 (on-chip reconfigurable ANN in 16 nm FinFET for PET).

### Event positioning (companion named methods, pre-cutoff)
Same reference list confirms the DL event-positioning lineage: LaBella et al. IEEE TRPMS 2020;4(4):461-469 (CNN crystal identification + gamma-ray localization); Iborra et al. Phys Med Biol 2019;64(19):195010 (**ensemble of neural networks for 3D position estimation in monolithic PET detectors**); Freire et al. Phys Med Biol 2022;67(24):245011 (position estimation with neural networks in semi-monolithic PET detectors).

## KEY FACTS
- Deep learning on digitized SiPM waveforms measurably improves PET coincidence time resolution; the canonical quantified example is a CNN reaching 115 +/- 2 ps FWHM CTR for 2x2x3 mm3 BGO crystals versus 129 +/- 2 ps FWHM for two-threshold time-walk correction and roughly 155 ps for leading-edge discrimination (LED).
- Reported CTR gains versus LED: +26% with CNN and +18% with TWC for 2x2x3 mm3 BGO; approximately +15% for both methods on 2x2x20 mm3 BGO where CNN and TWC converge to about 240 ps FWHM (Loignon-Houle et al., EJNMMI Physics 2025-01-17;12:2, DOI 10.1186/s40658-024-00711-6, PMID 39821728).
- The CNN additionally showed better tail suppression of the coincidence time histogram than two-threshold TWC.
- Evidence type for the BGO comparison is a physical bench measurement with a 22Na 511 keV source, FBK NUV-HD-MT SiPMs and high-frequency readout — not patient data and not Monte Carlo simulation.
- Stated limitation: full waveform digitization needed for CNNs adds implementation complexity, and for longer BGO crystals the simpler two-threshold TWC recovers most of the benefit, so the DL advantage diminishes with crystal length.
- Berg E & Cherry SR, Phys Med Biol 2018;63(2):02LT01 (DOI 10.1088/1361-6560/aa9dc5) was the first CNN waveform TOF estimator, improving CTR of lutetium fine silicate crystals with PMTs by about 20% versus classical LED.
- Onishi et al., Phys Med Biol 2022;67(4):04NT01 (DOI 10.1088/1361-6560/ac508f) combined LED with a CNN trained on single-source-position waveforms, giving about 10% CTR improvement for LYSO coupled to MPPCs.
- A CNN-based TOF estimator in direct, reconstruction-free positron imaging reached CTR close to 30 ps FWHM, but only with thin Cherenkov radiators and microchannel-plate PMTs requiring long acquisitions owing to low 511 keV sensitivity.
- Maebe J & Vandenberghe S, Phys Med Biol 2022;67(12):125016 used 3D CNNs for TOF prediction in monolithic PET detectors from digitized waveforms (simulation study).
- Physics-constrained deep learning for label-free SiPM timing (Machine Learning: Science & Technology, DOI 10.1088/2632-2153/acfd09) reported sub-10 ps intrinsic timing in a dual-channel toy experiment and 384 ps timing spread in a realistic ECAL, outperforming fully-connected and LSTM models.
- Non-DL hardware context: 17.5 ps FWHM single-photon timing from a 65 nm CMOS digital SiPM channel (Nolet et al., NIM-A 2018;912:29-32); sub-100 ps TOF-PET with co-doped LYSO:Ce (Nadig et al., Phys Med Biol 2023;68(7):075002).
- Neural front-end precedents: ANN FPGA triple-coincidence recovery (Geoffroy et al., IEEE TNS 2015;62(3):824-831); ANN time discrimination for PET (Leroux et al., IEEE TNS 2009;56(3):588-595); PulseDL-II SoC NN accelerator for timing+energy (Ai et al., IEEE TNS 2023;70(6):971-978).
- DL event positioning lineage confirmed pre-cutoff: LaBella et al. IEEE TRPMS 2020;4(4):461-469 (CNN crystal ID/localization), Iborra et al. PMB 2019;64(19):195010 (NN ensemble 3D positioning, monolithic), Freire et al. PMB 2022;67(24):245011 (NN positioning, semi-monolithic).

## Summary
CNNs on digitized SiPM waveforms improve PET coincidence time resolution: 115±2 ps FWHM for 2×2×3 mm³ BGO (+26% vs leading-edge discrimination), ~20% gain in Berg & Cherry 2018 LFS/PMT, ~10% in Onishi 2022 LYSO/MPPC — though the DL edge disappears for longer crystals where simple two-threshold TWC matches it.

## Sources
- [primary] https://pmc.ncbi.nlm.nih.gov/articles/PMC11739447 (published: 2025-01-17)
- [primary] https://doi.org/10.1088/1361-6560/aa9dc5 (published: 2018-01)
- [primary] https://doi.org/10.1088/1361-6560/ac508f (published: 2022-02)
- [primary] https://iopscience.iop.org/article/10.1088/2632-2153/acfd09
