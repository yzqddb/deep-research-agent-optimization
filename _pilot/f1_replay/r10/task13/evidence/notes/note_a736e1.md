# Gong et al. Proc IEEE 2020 — ML in PET from photon detection to reconstruction (event positioning, timing, denoising, unrolled recon)

## Metadata
- **Note ID**: `a736e1`
- **Task ID**: `task13`
- **Tags**: `PET`, `deep-learning`, `acquisition`, `event-positioning`, `TOF`, `scatter`, `attenuation`, `reconstruction`, `denoising`, `unsupervised`, `review`
- **Quality Score**: 92/100
- **Created**: 2026-11-26T03:27:14

## Content
## Content
Kuang Gong, Eric Berg, Simon R. Cherry, Jinyi Qi, "Machine Learning in PET: from Photon Detection to Quantitative Image Reconstruction," Proceedings of the IEEE, 2019-09-19 (online), 2020, 108(1):51-68, DOI 10.1109/JPROC.2019.2936809, PMCID PMC10691821. This is a peer-reviewed authoritative review covering the entire PET technical workflow with ML/DL. Key content by workflow stage:

**1. Acquisition / event positioning & signal processing (Section III).** With fast waveform digitizers allowing direct acquisition of digital waveforms from PET detectors, ML techniques have been applied to estimate the POSITION, ENERGY, and ARRIVAL TIME of annihilation photons from detector waveforms (SiPM/PMT + LSO/LYSO/BGO scintillators). Most detectors still use simple signal processing; DL offers improved spatio-temporal localization from raw pulses. Physics context given: latest TOF-PET scanners achieve ~200 ps FWHM timing resolution corresponding to ~3 cm annihilation-location uncertainty along the LOR; early BGO-based commercial PET had ~2 ns (FWHM); coincidence timing window ~2–6 ns; better timing tightens the coincidence window and reduces random coincidences (randoms rate ∝ event rates × window width); TOF reduces noise amplification/variance in reconstruction. Modern PET energy resolution ~10% at 511 keV allows rejection of large-angle scatter but significant scatter remains; typical clinical PET scan has roughly a 1:1:1 ratio of true:scatter:random coincidences. Compton physics: E′/Eγ = 1/(1+(Eγ/511 keV)(1−cosθ)), reducing to 1/(2−cosθ) for 511 keV; angular distribution per Klein–Nishina.

**2. Data-driven corrections (attenuation & scatter).** ML used to estimate correction factors: (a) attenuation map estimation from MRI for PET/MR (data-driven mapping of an implicitly defined function, e.g., U-Net/GAN-based pseudo-CT synthesis); (b) scatter estimation as a faster alternative to time-consuming Monte Carlo simulation (CNN/U-Net on emission+transmission sinograms); (c) CT-based attenuation via bilinear scaling is the standard reference. Deep-JASC (Shiri et al. EJNMMI 2020;47:2533-48) is cited as joint attenuation and scatter correction in whole-body 18F-FDG PET using a deep residual network.

**3. Image reconstruction (Section IV, data-driven vs model-driven).** Explicit taxonomy of ML-in-reconstruction approaches cited in the review:
- Direct reconstruction networks (data-driven): DeepPET — deep encoder-decoder network directly solving the PET reconstruction inverse problem (Häggström et al., Med Image Anal 2019, arXiv:1804.07851).
- Unrolled/model-driven iterative nets: MAPEM-Net — unrolled neural network for fully 3D PET image reconstruction (Gong et al., 3DMI 2019); OSEM with learned priors.
- Regularization/prior learning: penalized PET reconstruction using deep learning prior and local linear fitting (Kim et al. IEEE TMI 2018;37:1478-87); ANN-enhanced Bayesian PET reconstruction (Yang et al. IEEE TMI 2018;37:1297-1309); GAN-based regularized reconstruction (Xie et al. 3DMI 2019); variational neural network for low-count quantitative PET (Lim et al. IEEE TMI 2020); multi-layer convolutional sparse modeling / dictionary learning (Sulam et al.).
- Sinogram-domain enhancement: enhancing image quality via transferred deep residual learning of coarse PET sinograms (Hong et al. IEEE TMI 2018;37:2322-32); Deep-Fill sinogram gap filling (Shiri et al. 2019).
- Kernel methods: PET image reconstruction using kernel method (Wang & Qi IEEE TMI 2015;34:61-71).
The review notes ML approaches neither solve the inverse problem nor a maximum-likelihood minimization but provide results via functional mapping whose accuracy depends on model complexity, training-data representativeness, and training effectiveness — the central limitation statement for data-driven methods.

**4. Post-processing / denoising (supervised and unsupervised).** Supervised examples cited: Xu et al. "200x Low-dose PET reconstruction using deep learning" (arXiv:1712.04119, demonstrating up to 200× dose/count reduction feasibility); Wang et al. 3D conditional GAN for high-quality PET estimation at low dose (NeuroImage 2018;174:550-562); Chen et al. ultra-low-dose 18F-florbetaben amyloid PET with multi-contrast MRI inputs (Radiology 2018); Gong et al. PET denoising via DNN fine-tuning (IEEE TRPMS 2018;3:153-161); Liu & Qi higher-SNR PET prediction using DL + MRI (PMB 2019); Kaplan & Zhu full-dose estimation from low-dose (J Digit Imaging 2018); auto-context CNNs low-dose PET/MRI (Xiang et al. Neurocomputing 2017); super-resolution CNN PET (Song et al. 2019/IEEE TCI 2020); cross-tracer transfer learning for low-dose oncological PET (Liu et al. JNM 2019). Unsupervised/self-supervised examples cited: Cui et al. CT-guided PET image denoising DNN without prior training data (IEEE NSS/MIC 2018; also parametric version SPIE 2019); Hashimoto et al. dynamic PET denoising using DCNN without training datasets (JNM 2019); Deep Image Prior (Ulyanov et al. arXiv:1711.10925) as template for test-time optimization; 4D deep autoencoder denoising of dynamic PET (Klyuzhin et al. NSS/MIC 2018); unsupervised direct Patlak reconstruction from dynamic PET (Gong et al. 3DMI 2019); semi-supervised tripled dictionary learning low-dose→standard-dose (Wang et al. TBME 2017); sparse representation low-count restoration (Li et al. NIM-A 2018); classical non-NLM comparators: HYPR (Christian et al. JNM 2010;51:1147-54), NLM for dynamic PET (PLoS One 2013).

**5. Dynamic PET / kinetic modeling.** Deep reconstruction model for dynamic PET (Cui et al. PLoS One 2017); short-acquisition PET/MR pharmacokinetic modelling using CNNs (Scott et al. MICCAI 2018); direct estimation of kinetic parametric images (Wang & Qi Theranostics 2013).

**Evidence type:** Review article synthesizing simulated (XCAT phantom, BrainWeb, GATE MC), preclinical (animal/in-vivo mouse brain), and clinical human studies; most low-dose denoising works are retrospective on patient data or simulation-based; no prospective trials cited.

## KEY FACTS
- Gong, Berg, Cherry, Qi — "Machine Learning in PET: from Photon Detection to Quantitative Image Reconstruction", Proceedings of the IEEE 2020;108(1):51-68, DOI 10.1109/JPROC.2019.2936809, PMCID PMC10691821.
- ML applied to raw detector waveforms to estimate photon position, energy, and arrival time (event positioning / signal processing at acquisition stage).
- State-of-the-art TOF-PET timing resolution ~200 ps FWHM ≈ 3 cm localization uncertainty along LOR; early BGO PET ~2 ns FWHM.
- Coincidence timing window ~2–6 ns; tighter windows from better timing reduce random coincidences.
- Typical clinical PET scan true:scatter:random ratio roughly 1:1:1; modern energy resolution ~10% at 511 keV.
- Scatter estimation via CNN is a faster alternative to Monte Carlo simulation; attenuation maps for PET/MR estimated from MRI by DL (e.g., pseudo-CT).
- Deep-JASC: joint attenuation and scatter correction in whole-body 18F-FDG PET using a deep residual network (Shiri et al., EJNMMI Res/EJNMMI 2020;47:2533-48).
- Data-driven direct reconstruction: DeepPET encoder-decoder network solving the PET inverse problem directly (Häggström et al., Medical Image Analysis 2019).
- Model-driven/unrolled reconstruction: MAPEM-Net unrolled network for fully 3D PET reconstruction (Gong et al., 3DMI 2019); DL-prior penalized reconstruction (Kim et al. IEEE TMI 2018;37:1478-1487); ANN-enhanced Bayesian reconstruction (Yang et al. IEEE TMI 2018;37:1297-1309).
- Sinogram-domain DL: transferred deep residual learning of coarse PET sinograms (Hong et al. IEEE TMI 2018;37:2322-2332); Deep-Fill sinogram gap filling (Shiri et al. 2019).
- Supervised denoising/dose reduction: Xu et al. 200x low-dose PET reconstruction (arXiv:1712.04119); 3D cGAN low-dose PET (Wang et al. NeuroImage 2018;174:550-562); ultra-low-dose amyloid PET with multi-contrast MRI (Chen et al. Radiology 2018); DNN fine-tuning denoising (Gong et al. IEEE TRPMS 2018;3:153-161).
- Unsupervised/no-training-data denoising: CT-guided DNN without prior training data (Cui et al. NSS/MIC 2018); dynamic PET DCNN without training datasets (Hashimoto et al. JNM 2019); Deep Image Prior (Ulyanov et al.); 4D deep autoencoder (Klyuzhin et al. 2018); unsupervised direct Patlak (Gong et al. 2019).
- Central limitation: DL mapping accuracy depends on model complexity, training-data representativeness, and training procedure; DL does not solve the inverse/ML problem itself.
- Evidence bases in the reviewed literature: simulation (XCAT, BrainWeb, GATE), animal studies, and retrospective clinical human data; prospective clinical validation largely absent.

## Summary
Authoritative Proc. IEEE 2020 review (Gong/Cherry/Qi) documenting ML across the full PET chain: waveform-level event positioning/timing (~200 ps≈3 cm TOF), DL scatter & attenuation estimation, data-driven (DeepPET) vs unrolled model-driven (MAPEM-Net) reconstruction, and supervised (200x low-dose, cGAN) plus unsupervised (Deep Image Prior, CT-guided no-training DNN) denoising.

## Sources
- [primary] https://pmc.ncbi.nlm.nih.gov/articles/PMC10691821/ (published: 2019-09-19)
