# Gong, Berg, Cherry & Qi — Machine Learning in PET: from Photon Detection to Quantitative Image Reconstruction (Proc. IEEE) — full enumerative taxonomy with effect figures

## Metadata
- **Note ID**: `6f70cf`
- **Task ID**: `T1`
- **Tags**: `PET`, `deep-learning`, `event-positioning`, `DOI`, `TOF`, `scatter-correction`, `attenuation-correction`, `denoising`, `enumerative-review`, `ProcIEEE`
- **Quality Score**: 95/100
- **Created**: 2026-11-26T03:23:25

## Content
## Bibliographic details (source-exact)
- Title: **"Machine Learning in PET: from Photon Detection to Quantitative Image Reconstruction"**
- Authors: **Kuang Gong, Eric Berg, Simon R. Cherry, Jinyi Qi**
- Journal: **Proceedings of the IEEE**, 2020; **108**(1): 51–68
- DOI: **10.1109/JPROC.2019.2936809**; PMID: **38045770**; PMCID: **PMC10691821**
- Publication date of the PMC deposited version listed as 2019-09-19; journal issue Jan 2020. Independent of the prohibited Artesani review.
- Keywords (verbatim list): *Positron emission tomography, machine learning, deep learning, image reconstruction, timing resolution, attenuation correction, scatter correction, denoising*

## Structure / taxonomy of the review (verbatim section scheme)
- **Section II** — An Introduction to PET Scanners
- **Section III** — MACHINE LEARNING IN PET DETECTORS ("with a focus on the estimation of position and arrival time of incident photons")
- **Section IV** — ML in quantitative image reconstruction: "including the estimation of attenuation map from MRI image, estimation of scatter events, image denoising, and image reconstruction"
- **Section V** — Summary and future outlook

## Enumerated application areas + named methods + effect figures

### 1. Event positioning / position-of-interaction (POI) in monolithic detectors
- Earliest ML application: **artificial neural networks (ANN)** to estimate **2D (without DOI) or 3D position-of-interaction** in **10–20 mm thick L(Y)SO or BGO monolithic crystals** read out by **SiPMs, APDs, or PMTs**.
- Architecture: feed-forward multilayer ANN, input layer = one node per photodetector signal, fully connected hidden layers, activation functions (**sigmoid, tanh, or rectified linear**); output = regression or classification POI.
- Training data acquired with **pencil-beam irradiation** at several angles; weights by **error back-propagation**, **Levenberg-Marquardt** or **algebraic training**. Levenberg-Marquardt preferred for FPGA suitability.
- Claimed benefit: "superior detector spatial resolution, mainly due to reduced positioning bias at the edges of the detector where linear estimation methods such as **Anger logic** fail."

### 2. Quasi-monolithic / multi-layer DOI detectors
- **Peng et al.** quasi-monolithic detector: stack of thin scintillator slabs read out on lateral sides with SiPMs; purpose = unambiguous **depth-of-interaction** determination plus identifying **inter-crystal scatter occurring in different crystal layers**. CNN maps photodetector charge matrix to 2D POI per layer.

### 3. Inter-crystal scatter (ICS) identification — pixelated detectors
- Note: with pixelated detectors, **Anger logic + look-up-table** is adequate, so little ML for crystal-of-interaction itself; ML role is **identification of inter-crystal scatter events**.
- **Michaud et al.** (LabPET scanner): neural network to identify and include characterized inter-crystal coincidences in reconstruction; coincidence sorter identifies **triplet coincidences**; ANN trained on Monte Carlo data to pick most probable LOR. Result: **54% increase in sensitivity** with measured LabPET research scanner data.
- **SVM** used to identify inter-crystal scatter in multi-layer DOI detector; **ANN** used to identify trues from triplet coincidences.

### 4. Timing / TOF estimation
- CNN applied to **digitized waveforms of two LYSO–PMT detectors** to estimate the **time-of-flight difference** directly. Motivation: translational invariance removes bias from waveform alignment/synchronization with the digital sampling period.
- Effect figures (coincidence timing resolution, test dataset): CNN vs conventional — **20% improvement for leading edge (231 ps vs. 185 ps)** and **23% for constant fraction discrimination/CFD (242 ps vs. 185 ps)**.
- Extension to **20 mm long BGO crystals coupled to SiPMs** exploiting **prompt Cerenkov emissions**: coincidence timing resolution of **371 ps FWHM and 1136 ps FWTM**.

### 5. Detector performance targets (baseline physics figures)
- Total absorption efficiency target **> 90%**.
- Detection time **σ ∼ 100–200 picoseconds**; energy deposited **σ ∼ 10–20 keV at 511 keV**; location **σ ∼ 3 mm clinical scanners, ~1 mm preclinical**.
- Latest PET scanners measure TOF difference with **~200 ps time resolution (corresponding to a location uncertainty of 3 cm)**.
- Early BGO commercial PET timing ≈ **2 ns (FWHM)**; latest LSO-based approaching **200 ps (FWHM)**.
- Modern PET energy resolution ≈ **10% at 511 keV**. Typical clinical scan ≈ **1:1:1 ratio between true coincidences, scattered events, and random events**.
- Coincidence timing window ≈ **2–6 ns**. L(Y)SO produces ≈ **30,000 visible scintillation photons** per 511 keV absorption, of which **10–30%** converted by photodetector.
- Scatter physics: angular distribution given by the **Klein–Nishina formula**; for 511 keV, E′/Eγ = 1/(2 − cosθ).

### 6. Attenuation correction (ML/DL)
- PET/CT: attenuation map from CT via **bilinear scaling transform** (μj piecewise formula with HU threshold; a, b, Threshold depend on x-ray energy).
- PET/MR: no simple MR→μ transform → major ML target. Named approaches in reference list: **ZeDD CT** ("Zero-echo-time and Dixon deep pseudo-CT (ZeDD CT): direct generation of pseudo-CT images for pelvic PET/MRI attenuation correction using deep convolutional neural networks with multiparametric MRI", Leynes et al., J Nucl Med 2018;59(5):852–858); **DIVIDE** ("Dixon-VIBE deep learning (DIVIDE) pseudo-CT synthesis for pelvis PET/MR attenuation correction", Torrado-Carvajal et al., J Nucl Med 2019;60(3):429–435); **Deep-DAC** ("Direct attenuation correction of brain PET images using only emission data via a deep convolutional encoder-decoder (Deep-DAC)", Shiri et al., Eur Radiol 2019); **Gong et al.** "Attenuation correction for brain PET imaging using deep neural network based on Dixon and ZTE MR images" (PMB 2018;63(12):125011); **Burgos et al.** "Attenuation correction synthesis for hybrid PET-MR scanners: application to brain studies" (IEEE TMI 2014;33(12):2332–2341); **Liu F et al.** "Deep Learning MR Imaging–based Attenuation Correction for PET/MR Imaging" (Radiology 2017); **Spuhler KD et al.** "Synthesis of Patient-Specific Transmission Data for PET Attenuation Correction for PET/MRI Neuroimaging Using a Convolutional Neural Network" (JNM 2019;60(4):555–560); **Arabi H et al.** "Novel adversarial semantic structure deep learning for MRI-guided attenuation correction in brain PET/MRI" (EJNMMI 2019); **Van Hemmen H et al.** "A deep learning-based approach for direct whole-body PET attenuation correction" (JNM 2019;60(suppl 1):569); **Ladefoged CN et al.** "Deep learning based attenuation correction of PET/MRI in pediatric brain tumor patients" (Front Neurosci 2018;12:1005). Conventional AC baselines named: **atlas-based attenuation correction**, **segmentation-based / fuzzy clustering-based segmented attenuation correction**, **Ultrashort-echo-time (UTE)**, **Dixon**, **ZTE (zero-echo-time)**, **4-class tissue segmentation technique**, **MLAA (maximum-likelihood attenuation and activity estimation)**, **MLACF (maximum-likelihood activity and attenuation correction factors estimation)**, **bias atlases**.
- Statement: "on average less than 10% annihilation photon pairs can escape from an adult human body without attenuation."

### 7. Scatter correction / estimation (DL)
- **U-net** structure with inputs = emission sinogram, AF and log(ACF); training label = scatter mean estimated by **SSS (single scatter simulation)**; loss built on Poisson distribution assumption.
- Effect figures: normalized mean absolute error rate (**NMAE**) vs SSS = **4.17% for the brain region**; up to **14.11% for the prostate region** (bladder high uptake + FOV limitations).
- Speed figure: **less than 30 s for the CNN prediction compared to 3.5 min for the SSS computation** for a whole-body PET scan with **5 bed positions**. Advantage greater vs Monte-Carlo multiple scatter estimation.
- Named references: **Berker Y, Joscha M, Kachelries M** "Deep scatter estimation in PET: fast scatter correction using a convolutional neural network" (IEEE NSS/MIC 2018); **Qian H, Rui X, Ahn S** "Deep Learning Models for PET Scatter Estimations" (IEEE NSS 2017); **Qian H, Manjeshwar R, Thielemans K** "A comparative study of multiple scatter estimations in 3D PET" (IEEE NSS 2010); **Maier J et al.** "Real-time scatter estimation for medical CT using the deep scatter estimation" (Med Phys 2019;46(1):238–249). Also: replacing a **1D Gaussian kernel** convolution (used to approximate multiple scatter from single scatter) with a **neural network predicting multiple scatter profiles from single scatter profiles**.
- Joint attenuation+scatter correction in image space: CNN input = **NASC (uncorrected image without attenuation and scatter corrections)**, label = AC+scatter-corrected image, L2 objective. Result: **mean SUV differences 4.0 ± 15.4%** vs CT-based AC/scatter correction; outlier subject **48.5 ± 10.4%**; another subject **–13.5%** for tumor uptake. Caveat stated: "TOF PET data only determines the attenuation factors up to a constant", so NASC-only perfect AC+scatter is not achievable; "domain specific knowledge is still helpful in the era of deep learning."

### 8. Denoising / low-dose (image domain)
- Most networks trained with **shorter-scan PET images as input and longer-scan PET images as label**. Anatomical priors from **MR/CT** used as additional input channels. **Multicontrast MR images** as network input (ref [135]). **3D convolutional operations** proposed; also **2D convolution with multiple neighboring axial slices** as extra channels to reduce trainable parameters/memory and artefacts. **GANs** also investigated (refs [133, 141, 143]).
- Evaluation metrics named verbatim: **structural similarity index (SSIM), peak signal-to-noise ratio (PSNR), contrast-to-noise ratio (CNR), contrast recovery coefficient (CRC) vs. standard deviation (STD)**, plus **clinical image quality scores and amyloid status rated by radiologists**.
- Sinogram-domain preprocessing named: **sinogram super-resolution** [144] and **gap filling** [145].

### 9. Hardware context figures
- **EXPLORER consortium** built a **2-m long PET scanner** that increases photon detection efficiency by **nearly 40-fold** for total-body imaging.
- MR images acquired simultaneously with PET "can also aid in motion correction and partial volume correction for PET imaging."

## NAMES MENTIONED
- Machine Learning in PET: from Photon Detection to Quantitative Image Reconstruction
- Proceedings of the IEEE
- position-of-interaction (POI)
- depth-of-interaction (DOI)
- Anger logic
- look-up-table
- artificial neural network (ANN)
- Levenberg-Marquardt
- error back-propagation
- algebraic training
- pencil-beam irradiation
- sigmoid / tanh / rectified linear activations
- SiPM, APD, PMT
- L(Y)SO, BGO, LSO
- quasi-monolithic detector (Peng et al.)
- inter-crystal scatter (ICS); intra-crystal scatter
- triplet coincidences
- Michaud et al.; LabPET scanner
- support vector machine (SVM)
- time-of-flight (TOF) difference estimation
- leading edge; constant fraction discrimination (CFD)
- prompt Cerenkov emissions
- bilinear scaling transform
- ZeDD CT (Zero-echo-time and Dixon deep pseudo-CT)
- DIVIDE (Dixon-VIBE deep learning)
- Deep-DAC
- MLAA; MLACF
- atlas-based attenuation correction; segmentation-based attenuation correction; fuzzy clustering-based segmented attenuation correction; bias atlases
- Ultrashort-echo-time (UTE); Dixon; zero-echo-time (ZTE); 4-class tissue segmentation
- U-net (scatter mean); single scatter simulation (SSS); deep scatter estimation
- NASC (no attenuation and scatter correction)
- GAN; SSIM; PSNR; CNR; CRC; STD; NMAE
- sinogram super-resolution; sinogram gap filling
- EXPLORER total-body PET
- Klein–Nishina formula

## KEY FACTS
- Gong K, Berg E, Cherry SR, Qi J. "Machine Learning in PET: from Photon Detection to Quantitative Image Reconstruction." Proceedings of the IEEE 2020;108(1):51-68, DOI 10.1109/JPROC.2019.2936809, PMID 38045770, PMCID PMC10691821.
- The review's Section III covers machine learning in PET detectors focused on estimating the position and arrival time of incident photons.
- The review's Section IV covers ML in quantitative image reconstruction: attenuation map estimation from MRI, scatter event estimation, image denoising, and image reconstruction.
- ANN-based 2D/3D position-of-interaction estimation was applied to 10-20 mm thick L(Y)SO or BGO monolithic crystals read out by SiPMs, APDs or PMTs.
- ANN POI estimators outperformed center-of-gravity and fitting methods because they reduce positioning bias at detector edges where Anger logic fails.
- Michaud et al. used an ANN to resolve triplet coincidences from inter-crystal scatter in the LabPET scanner, giving a 54% increase in sensitivity.
- CNN TOF-difference estimation from digitized LYSO-PMT waveforms achieved 185 ps versus 231 ps for leading edge (20% improvement) and 242 ps for constant fraction discrimination (23% improvement).
- CNN timing extended to 20 mm BGO crystals with SiPMs using prompt Cerenkov emission reached 371 ps FWHM and 1136 ps FWTM coincidence timing resolution.
- A U-net predicting scatter mean from emission sinogram, AF and log(ACF) had a normalized mean absolute error rate of 4.17% in brain and up to 14.11% in prostate relative to single scatter simulation.
- The same deep-learning scatter prediction took under 30 s versus 3.5 min for SSS computation on a whole-body PET scan of 5 bed positions.
- A CNN performing joint attenuation and scatter correction from NASC images gave mean SUV differences of 4.0 ± 15.4% versus CT-based correction, with one outlier at 48.5 ± 10.4% and another at -13.5% tumor uptake.
- Latest PET scanners reach approximately 200 ps TOF time resolution, corresponding to a 3 cm location uncertainty along the line of response.
- A typical clinical PET scan has roughly a 1:1:1 ratio between true coincidences, scattered events and random events.
- Modern PET scanners have an energy resolution of around 10% at 511 keV; early BGO systems had about 2 ns timing resolution.
- Detector targets quoted are >90% total absorption efficiency, sigma ~100-200 ps timing, sigma ~10-20 keV energy at 511 keV, and sigma ~3 mm (clinical) / ~1 mm (preclinical) positioning.
- Named deep-learning attenuation-correction methods enumerated include ZeDD CT, DIVIDE, Deep-DAC, and adversarial semantic structure MRI-guided attenuation correction.
- Denoising networks were typically trained from shorter-scan PET input to longer-scan PET label, optionally with MR/CT anatomical prior input channels.
- Image-quality metrics enumerated: SSIM, PSNR, CNR, CRC versus STD, clinical image quality scores, and amyloid status rated by radiologists.
- Sinogram-domain preprocessing tasks enumerated: sinogram super-resolution and gap filling.
- The EXPLORER 2-m total-body PET scanner increases photon detection efficiency nearly 40-fold.

## Summary
Proc. IEEE 108(1):51-68 review by Gong/Berg/Cherry/Qi enumerates ML applications across PET detectors (event positioning, DOI, TOF timing, inter-crystal scatter) and quantitative reconstruction (AC from MRI, scatter estimation, denoising, reconstruction), with concrete effect figures.

## Sources
- [primary] https://pmc.ncbi.nlm.nih.gov/articles/PMC10691821 (published: 2019-09-19)
- [primary] https://escholarship.org/content/qt5ss790gb/qt5ss790gb.pdf (published: 2020-01-01)
