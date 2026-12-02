# PET motion correction: hardware vs data-driven gating quantified effects + Li/Qi 2020 DL registration recon

## Metadata
- **Note ID**: `947e0b`
- **Task ID**: `T2-T4`
- **Tags**: `motion_correction`, `respiratory_gating`, `cardiac_gating`, `data_driven_gating`, `registration`, `review`
- **Quality Score**: 88/100
- **Created**: 2026-11-26T03:23:07

## Content
## Content
**Objective:** Enumerate motion-correction/gating strategies for whole-body PET, distinguishing hardware-driven from data-driven approaches, and quantify their effects.

**Sources (both pre-/early-2024):**
1. Wang J, Bermudez D, Chen W, Durgavarjhula D, Randell C, Uyanik M, McMillan A. "Motion-correction strategies for enhancing whole-body PET imaging." Frontiers in Nuclear Medicine, 2024-02-07; 4:1257880. DOI 10.3389/fnume.2024.1257880 (PMID 39118964, PMCID PMC11308502).
2. Li T, Zhang M, Qi W, Asma E, Qi J. "Motion correction of respiratory-gated PET images using deep learning based image registration framework." Physics in Medicine and Biology, 2020; 65(15):155003. DOI 10.1088/1361-6560/ab8688 (PMID 32244230, PMCID PMC7446936). NIH R01EB000194.

### A. Problem framing / physical numbers (Wang et al. 2024)
- Motion sources: **respiration, cardiac motion, bulk patient motion**; voluntary vs involuntary.
- Two failure modes: **emission–emission misalignment** and **transmission–emission misalignment** (the latter corrupts attenuation-correction factors); motion-blurring errors ROI definition; motion corrupts kinetic-modeling parameters (distribution volume ratio, metabolic flux; Patlak analysis).
- Typical frequencies stated: **respiration 12–18 breaths per minute**; **cardiac 60–100 beats per minute**. Whole-body scanners achieve shorter per-bed scan times, which reduces bulk/respiratory blur but not cardiac (cardiac rate still exceeds acquisition rate). Multiple motion types can coexist in one FOV, requiring simultaneous gating schemes.
- Three fundamental PET resolution limits named: **detector geometry, annihilation photon acollinearity, positron range**.
- Retrospective gating dominates modern PET because of list-mode acquisition; prospective gating synchronizes acquisition with measured physiological signals.

### B. Data-driven gating quantitative effects (from Wang et al. 2024)
- **Frequency-analysis gating of raw PET counts** (exploiting periodicity of motion in raw data, before reconstruction) increased lesion **SUVmax by 28.6% compared to an ungated approach** (their ref. 57).
- **Multi-bin respiratory gating** was found **more effective for motion correction than end-respiratory gating** (ref. 58).
- **Adaptive binning** gates out components based on local motion amplitude while leaving static regions ungated; it **reduced noise versus conventional gating reconstructions and gave a better resolution–noise trade-off** (ref. 59).
- Inherent gating drawback: discarding events not in the selected bins (count loss).
- External tracking hardware advantages: sampling frequency **>30 Hz** and spatial sensitivity **<1 mm**, better for gradual drifts or rapid displacements. Long axial FOV (total-body) scanners' high sensitivity makes data-driven gating more viable.
- Named hardware systems reviewed: belts/spirometry (RIP belts — design affects signal reliability), laser optical displacement sensors, dual-Kinect torso surface tracking, thermal imaging, MEMS/inertial measurement units (IMUs), optical tracking, camera-based feature tracking.
- Key ML/DL-relevant citations captured in this review's reference list: Kyme & Fulton, Phys Med Biol 2021;66(18):18TR02 ("Motion estimation and correction in SPECT, PET and CT"); Tumpa et al., PLoS One 2022;17(8):e0272768 (data-driven head motion correction using **time-of-flight and positron emission particle tracking**); Spangler-Bickell et al., IEEE TRPMS 2019;3(4):498–503 (rigid brain PET/MR motion correction via optical tracking); Lau et al. arXiv:1902.05020 (unsupervised 3D **Volume Tweening Network** registration); Fayad et al., J Nucl Med 2015;56:884–9 (reconstruction-incorporated respiratory motion correction in simultaneous PET/MR); Lamare et al., Phys Med Biol 2007;52:5187 (list-mode respiratory motion correction with non-rigid body transformations); Chan et al., IEEE TMI 2018;37:504–515 (non-rigid **event-by-event continuous respiratory motion-compensated list-mode reconstruction**); Lu et al., J Nucl Med 2018;59:1480–1486 (respiratory motion compensation from matched AC-gated PET data); Kalantari et al., Phys Med Biol 2016;61:5639 (**SMEIR** — simultaneous motion estimation and image reconstruction); Heß et al., Med Phys 2015;42(5):2276–2286 (dual-Kinect torso surface motion); Büther et al., J Nucl Med 2009;50:674–681 (list-mode-driven cardiac AND respiratory gating); Slomka/Rubeaux/Le Meunier series on **motion-frozen** and **dual-gated** cardiac PET (flurpiridaz F-18, J Nucl Med 2015;56(12):1876–1881); Dawood et al., Med Phys 2013;40(1):012505 (mass-conservation optical flow cardiac motion correction in 3D-PET); Hong/Jones/Casey IEEE NSS/MIC 2013 (**elastic motion correction for cardiac PET**); Meier et al., J Nucl Med 2019;60(2):279–284 (novel **elastic respiratory motion correction** algorithm — quantification/image quality in abdominothoracic PET/CT); Nehmeh et al. Med Phys 2002;29:366–371 and J Nucl Med 2002;43:876–881 (effect of respiratory gating on lung-motion artifacts and quantification); Segars et al., Med Phys 2010;37:4902–4915 (**4D XCAT phantom**); Ilg et al. CVPR 2017 (**FlowNet 2.0**); Balakrishnan et al. CVPR 2018 (unsupervised deformable registration); Dalca et al. MICCAI 2018 (probabilistic diffeomorphic registration); Sokooti et al. MICCAI 2017 (supervised CNN registration from artificial deformations); Krebs et al. MICCAI 2017 (agent-based registration); Li & Fan ISBI 2018; Wang & Qi IEEE NSS/MIC 2015 (monotone joint PET reconstruction + motion estimation); Chun & Fessler (B-spline local-invertibility regularizer, IEEE JSTSP 2009;3:159–169); Zhang X et al., J Nucl Med 2014 (micro-dose total-body dynamic PET on EXPLORER).

### C. Li et al. 2020 — DL registration network for respiratory-gated PET (model-driven motion correction)
- **Objective:** reduce motion blur across respiratory gates while **using all gated PET counts** rather than selecting a single gate.
- **Technique:** an unsupervised/deep-learning deformable **image registration network** estimating deformation fields between respiratory-gated PET images; then **motion-compensated reconstruction** using those fields. Explicitly **"does not require ground truth for training the network,"** trained without paired deformation labels (self-supervised via image similarity), making it convenient to deploy. Registration architecture lineage referenced includes FlowNet 2.0-style CNNs, spatial transformer networks (Jaderberg 2015), batch normalization (Ioffe & Szegedy 2015), ReLU (Maas 2013), dropout (Srivastava 2014).
- **Evidence type:** simulation (using the 4D XCAT-type phantom/emission-tomography simulator of Harrison et al. 1993) plus **clinical data from one patient with 50% overlapped bed positions**, and a second patient with three respiratory gates.
- **Quantitative details reported:** second-patient gate count distribution = **11% in gate 1, 31% in gate 2, 58% in gate 3**; that patient's motion amplitude was relatively small at **1–2 voxels**, so iterative registration **failed to capture lesion motion near the liver boundary**, whereas the DL method produced **higher lesion contrast and a sharper liver boundary** and a **higher contrast-noise curve** than both iterative registration and ungated reconstruction. Because the reference gate contained over 50% of counts, the benefit of motion compensation was limited in that case.
- **Limitations explicitly stated:** (a) invertibility of deformations not enforced (suggests adopting Dalca et al. probabilistic diffeomorphic networks); (b) only one patient with overlapping bed positions validated due to lack of gated patient data → risk of overfitting to that patient's motion/tracer distribution; (c) deformation fields estimated from gated images *before* motion-compensated reconstruction rather than jointly — joint image+motion estimation is nonconvex and hard to guarantee monotonicity; (d) motion modeling of the attenuation map and scattered events deferred to future work; (e) systematic large-population validation needed.

## KEY FACTS
- Respiratory motion in PET occurs at 12-18 breaths/min and cardiac motion at 60-100 beats/min; whole-body scanner per-bed times mitigate respiratory/bulk motion but not cardiac motion.
- Motion causes both emission-emission and transmission-emission misalignment; the latter corrupts attenuation correction factors, and motion blur biases ROI definition and kinetic parameters (DVR, metabolic flux, Patlak).
- Frequency-analysis data-driven gating of raw PET counts increased lesion SUVmax by 28.6% versus ungated reconstruction (Wang et al., Front Nucl Med 2024-02-07;4:1257880, ref 57).
- Multi-bin respiratory gating outperformed end-respiratory gating for motion correction (Wang et al. 2024, ref 58).
- Adaptive binning (gating by local motion amplitude, no gating in static regions) reduced noise versus conventional gating and improved the resolution-noise trade-off (Wang et al. 2024, ref 59).
- External motion-tracking hardware provides sampling >30 Hz and spatial sensitivity <1 mm, favoring it for drifts/rapid displacements; total-body long-axial-FOV sensitivity makes data-driven gating more viable.
- Fundamental PET resolution limits: detector geometry, annihilation-photon acollinearity, positron range.
- Li T, Zhang M, Qi W, Asma E, Qi J, Phys Med Biol 2020;65(15):155003 (DOI 10.1088/1361-6560/ab8688): ground-truth-free deep learning deformable registration network + motion-compensated reconstruction uses all gated PET counts instead of discarding them.
- In Li et al. 2020 clinical test with three gates holding 11%/31%/58% of counts, DL registration gave higher lesion contrast, sharper liver boundary and a higher contrast-noise curve than iterative registration and ungated reconstruction; iterative registration failed at lesion motion near the liver boundary where amplitude was only 1-2 voxels.
- Li et al. 2020 limitations: deformation invertibility not enforced; validated on only one patient with 50% bed overlap plus one 3-gate patient (overfitting risk); motion fields estimated pre-reconstruction rather than jointly; attenuation-map and scatter motion modeling left to future work.
- Event-by-event continuous respiratory motion-compensated list-mode reconstruction predates DL: Chan et al., IEEE TMI 2018;37:504-515; Lamare et al., Phys Med Biol 2007;52:5187.
- Simultaneous motion estimation and image reconstruction (SMEIR): Kalantari et al., Phys Med Biol 2016;61:5639; monotone joint estimator: Wang & Qi, IEEE NSS/MIC 2015.
- Cardiac PET motion correction named techniques: elastic motion correction (Hong et al., IEEE NSS/MIC 2013), mass-conservation optical flow (Dawood et al., Med Phys 2013;40(1):012505), dual-gated motion-frozen flurpiridaz F-18 PET (Slomka et al., J Nucl Med 2015;56(12):1876-1881), motion-frozen FDG cardiac PET (Le Meunier et al., J Nucl Cardiol 2011;18(2):259-266).
- Elastic (non-gating) respiratory motion correction clinically evaluated for abdominothoracic PET/CT quantification: Meier et al., J Nucl Med 2019;60(2):279-284.
- 4D XCAT digital phantom (Segars et al., Med Phys 2010;37:4902-4915) is the standard motion substrate for simulated DL motion-correction studies.
- Data-driven head motion correction exploiting TOF and positron emission particle tracking: Tumpa et al., PLoS One 2022;17(8):e0272768.

## Summary
Whole-body PET motion-correction landscape (hardware vs data-driven gating) with quantified effects (+28.6% SUVmax from frequency-based gating, multi-bin > end-expiration binning, adaptive binning noise/resolution gains) plus Li et al. 2020 ground-truth-free DL registration for gated PET.

## Sources
- [primary] https://pmc.ncbi.nlm.nih.gov/articles/PMC11308502 (published: 2024-02-07)
- [primary] https://www.frontiersin.org/journals/nuclear-medicine/articles/10.3389/fnume.2024.1257880/full (published: 2024-02-07)
- [primary] https://pmc.ncbi.nlm.nih.gov/articles/PMC7446936 (published: 2020-07-28)
