# Lamare et al. — PET Respiratory Motion Correction: Quo Vadis? (Phys Med Biol) — full enumeration of external-device vs data-driven gating, motion models, MCBR/MCIR correction

## Metadata
- **Note ID**: `29f56f`
- **Task ID**: `T1`
- **Tags**: `PET`, `motion-correction`, `respiratory`, `cardiac`, `data-driven-gating`, `COD`, `PCA`, `MCIR`, `enumerative-review`
- **Quality Score**: 92/100
- **Created**: 2026-11-26T03:27:13

## Content
## Bibliographic details (source-exact)
- Title: **"PET Respiratory Motion Correction: Quo Vadis?"**
- Authors/affiliations (verbatim): **F. Lamare** (Nuclear Medicine Department, University Hospital of Bordeaux; University of Bordeaux, CNRS, EPHE, INCIA, UMR 5287), **A. Bousse** (LaTIM, INSERM UMR 1101, Université de Bretagne Occidentale, Brest), **K. Thielemans** (Institute of Nuclear Medicine, University College London), **C. Liu** (Dept. Radiology and Biomedical Imaging, Yale University), **T. Merlin** (LaTIM), **H. Fayad** (Weill Cornell Medicine-Qatar, Doha), **D. Visvikis** (LaTIM).
- Journal: **Physics in Medicine & Biology** (IOP Publishing). Copy in source: "Phys. Med. Biol. 64 (2019) 015007" cited for included work; this is the accepted manuscript hosted at UCL Discovery (discovery.ucl.ac.uk id/eprint/10141008). Independent of the prohibited Artesani review.
- Scope statement (verbatim): "PET respiratory motion correction has been a subject of great interest for the last twenty years, prompted mainly by the development of multimodality imaging devices such as PET/computed tomography (CT) and PET/magnetic resonance imaging (MRI). PET respiratory motion correction involves a number of steps including **acquisition synchronization, motion estimation and finally motion correction**. The synchronization steps include the use of different **external device systems or data driven approaches** … Patient specific or generic **motion models** using the respiratory synchronized datasets can be subsequently derived and used for correction either in the **image space** or within the **image reconstruction process**."

## Abbreviation list (verbatim — enumerates the taxonomy's building blocks)
3-D three-dimensional; 4-D four-dimensional; [18F]FDG [18F]fluorodeoxyglucose; AC attenuation-corrected; ACF attenuation correction factor; APD avalanche photo diode; CFR coronary flow reserve; CMRA coronary magnetic resonance angiography; CNN convolutional neural network; **COD centroid of distribution**; COM center of mass; CT computed tomography; **DD data-driven**; **DR dimensionality reduction**; ECG electrocardiogram; EM expectation-maximization; FBP filtered backprojection; FT Fourier transform; HM histogram-mode; IDIF image derived input function; JRM joint reconstruction and motion estimation; LE Laplacian eigenmaps; LM list-mode; LOR line of response; MBIR model-based image reconstruction; **MCBR motion correction before reconstruction**; **MCIR motion-corrected image reconstruction**; MIP maximum intensity projection; MLAA maximum-likelihood attenuation and activity estimation; MLACF maximum-likelihood activity and attenuation correction factors estimation; MR magnetic resonance; MRI magnetic resonance imaging; NAC non-attenuation-corrected; PC principal component; PCA principal component analysis; PET positron emission tomography.

## §3.1 External-device respiratory surrogates (named, verbatim enumeration)
- **Impedance belt** placed around the rib cage measuring impedance varying with elongation (Livieratos et al. 2005a; van Elmpt et al. 2011)
- **Respiratory bellows** (Lang et al. 2006)
- **Thermistor** measuring temperature of air circulating during breathing (Boucher et al. 2004; Wolthaus et al. 2005)
- **Spirometer** measuring inhaled/exhaled air flows; measurements of air flux, e.g. **endotracheally** (Chun, Reese, Ouyang, Guérin, Catana, Zhu, Alpert & El Fakhri 2012) — often used in animal studies, rarely human due to invasive nature
- **Optical motion tracking**: attaching **fiducials** to patient's chest to measure 1-D chest movement (Abdelnour et al. 2007; Büther et al. 2009; Dawood et al. 2007; Huang et al. 2014; Nehmeh et al. 2002, 2003, 2004 ×2)
- Advanced: **stereoscopic cameras** or **time-of-flight (TOF) cameras** (Alnowami et al. 2012; Gilles et al. 2016; Kyme et al. 2014; Heß et al. 2015); **laser scanners** deriving surface models without fiducials (Brahme et al. 2008)
- Stated limitations: external devices are "reliable, relatively cheap, and easy to use, but they often measure a process indirectly related with respiration, such as air flow rate, causing a **time shift** between the respiration related organs motion, and the device"; extra cost/patient management; **hysteresis** between internal movement and external device (Ozhasoglu & Murphy 2002; Gierga et al. 2005). Synchronisation to PET LM acquisition via "a simple trigger method".

## §3.2 Data-driven gating (named methods, verbatim)
Image-based:
- **Center of mass (COM)** in a ROI as motion indicator (Klein et al. 2001; Bundschuh et al. 2007); also used in cardiac SPECT (Bruyant et al. 2002). Filtering separates respiratory and cardiac signal in cardiac PET (Büther et al. 2009).
- **Visvikis et al. (2003)**: ROI over edges/boundaries from NAC images, study the **time-activity curve (TAC)**, derive characteristic frequency via **Fourier transform (FT)** to obtain amplitude and phase images.
- **Blume et al. (2012)**: cross-correlation between low-resolution images reconstructed from **1 s time frames**, optimising a cost-function maximising cross-correlation between time frames in each gate.
- Limitation: image-based methods are computationally expensive and need a high-contrast region (e.g. myocardium in cardiac studies).
Sinogram/projection-data based:
- **Schleyer et al. (2009, 2011)**: frequency-space analysis finding dominant respiratory frequencies with automatically found masks; novel element = converting the mask to a **signed template** so edges moving in/out of the mask do not cancel. Named **spectral analysis method (SAM)**; later extended for dynamic PET using a **sliding-window technique**; tested for cardiac studies (Schleyer et al. 2014); further extension for **continuous bed movement**.
- **PCA (principal component analysis)** and **Laplacian eigenmaps (LE)** — grouped under **dimensionality reduction (DR)**; both identify dominant patterns of variability associated with motion in a dynamic 4D PET dataset; decompose PET into principal components, classify into motion bins, reconstruct motion-corrected images.
- **Centroid of distribution (COD)** — 3-D signal from list-mode events; components named **CODx (lateral), CODy (anterior-posterior), CODz (superior-inferior)**.
- Model-parameter estimation from gated NAC images: relating organ-specific rigid motion to a 1-D surrogate (Livieratos et al. 2005b; Liu et al. 2011; Chan et al. 2013), later extended by fitting a **voxel-specific linear model** to motion fields of each voxel obtained from registering phase-gated PET images (**Chan et al. 2018**).
- **Bertolli et al. (2017)**: Detection of Lung Density Variations With Principal Component Analysis in PET (IEEE NSS/MIC).
- **Blume, Navab & Rafecas (2012)**: Joint image and motion reconstruction for PET using a **B-spline motion model** (PMB 57(24):8249).
- **List mode-driven cardiac and respiratory gating in PET** (JNM 2009;50(5):674–681).
- Caveats stated: for PCA, tracer-dynamics principal components can dominate respiratory motion early in acquisition making it unreliable for modeling studies requiring early data (Ren et al. 2019); for COD, mean tracer distribution change can be removed but in low activity/quick kinetics the COD-derived respiratory information can be unreliable (Ren et al. 2017).

## §3.3 Gating
- "List-mode PET acquisition assigned with corresponding respiratory states and rebinned into **5 respiratory-gated sinograms**"; gating = division of the respiratory signal into different respiratory states and labelling each detected PET event with the corresponding state. Example given of 5 respiratory gates in phase. Optimal number of respiratory gates studied ("Optimal number of respiratory gates in positron emission tomography: A cardiac patient study", Med Phys 36(5):1775–1784). Amplitude binning vs phase binning distinguished.

## Motion-correction placement / frameworks
- **MCBR (motion correction before reconstruction)** vs **MCIR (motion-corrected image reconstruction)**; **MBIR**; **JRM (joint reconstruction and motion estimation)**; correction in image space vs within reconstruction.
- **PRR approach** (Robson et al. 2018): register respiratory- and cardiac-gated MRI data to a reference gate and average; motion vector fields derived from free-breathing gated MRI; showed robustly improved myocardium [18F]FDG contrast. Motion info from free-breathing MRI can also be incorporated into MCIR (**Kolbitsch et al. 2017**).
- **Munoz et al. (2019)**: dual-phase **coronary magnetic resonance angiography (CMRA)** data to derive motion vectors to deform attenuation maps and facilitate final motion correction.
- **Kolbitsch et al. (2018)**: joint PET-MRI motion estimation; Fig. 8 compares long-axis slices without motion correction (Uncorr) vs with cardiac+respiratory motion correction using PET-only, MRI-only, and joint PET-MR motion estimation — artefacts and residual motion blurring visible for PET-only and MRI-only (PMB 64 (2019) 015007).
- **Baumgartner, Kolbitsch, McClelland, Rueckert & King (2017)**: Autoadaptive motion modelling for MR-based respiratory motion estimation, Med Image Anal 35:83–100.
- Multi-scale optical flow: "Motion correction in respiratory gated cardiac PET/CT using multi-scale optical flow" (MICCAI 2008, pp.155–162).
- Cardiac specifics: much progress in simultaneous respiratory-cardiac correction for **[18F]FDG, Flurpiridaz, and NaF**; **82Rb** myocardial blood flow quantification constrained by **short half life of 75 seconds**, on-site generator, noisy images, and incompatibility of 82Rb generators with PET/MRI rooms → dual-gated 82Rb motion vector estimation very challenging; "further studies are urgently needed to develop dual motion correction methods for cardiac PET with short half-life perfusion tracers like 82Rb." Dynamic cardiac acquisitions: respiratory motion "generally increases apparent wall thickness and decrease contrast to noise ratio and net influx rate estimation."

## Body/head motion (separate categories named)
- Head/body motion correction investigated primarily in SPECT (head and cardiac). **Lee & Barber (1999)** iterative algorithm estimating tangential/axial translations by registering forward projections of initial estimated images to measured data; expanded (Kyme et al. 2003; Röhl et al. 2007; Schumacher et al. 2009; Bai et al. 2009). Rigid discrete motion detection via **cross-correlation or similar metrics between sinogram data acquired at different time points** for SPECT (Pellot-Barakat et al. 2001) and CT (Ens et al. 2010). Fully automatic motion detection and correction in cardiac SPECT (J Nucl Cardiol 16(4):580–589).
- Body motion mostly elastic → rigid-motion methods inadequate; detectable via external devices, high temporal resolution MR for PET/MRI (Gillman et al. 2017), or data-driven means. **Lu et al. (2019)** used **COD** to correct body motion in multiple human and monkey analyses; the **lateral trace (CODx)** proved more efficient than CODy/CODz for body-motion detection, with lower frequency (**1 s by frame**) COD computation. PCA may also detect body motion though magnitude assessment less straightforward (Ren et al. 2019).

## Prior reviews cited (useful for extending the corpus — all independent)
- **Bettinardi et al. (2010) and (2012)** — motion management for PET/CT for **radiotherapy planning**
- **McClelland et al. (2013)** — review on **respiratory motion models**, incl. PET/MR motion correction applications
- **Gillman et al. (2017)** — review on PET motion correction dedicated to **PET/MR**
- Book chapter: **van den Hoff et al. (2020)** — general overview of any type of motion compensation strategy for single photon or positron emission tomography
- **Kyme & Fulton (2021)** — review of **motion estimation and correction methods in PET, SPECT and CT**

## Future directions stated
- Increasing axial FOV PET → renewed interest in **dynamic whole body quantitative parametric imaging** (Slart et al. 2021); integration of multiple physiological motion sources (**respiratory, cardiac, radiotracer**) during reconstruction will receive extra attention; higher sensitivity improves temporal sampling and image quality for short time frames.

## NAMES MENTIONED
- PET Respiratory Motion Correction: Quo Vadis?; Physics in Medicine & Biology
- acquisition synchronization; motion estimation; motion correction
- external device gating; data-driven gating (DD); dimensionality reduction (DR)
- impedance belt; respiratory bellows; thermistor; spirometer; endotracheal air flux measurement; fiducials; optical motion tracking; stereoscopic camera; TOF camera; laser scanner
- center of mass (COM); centroid of distribution (COD); CODx; CODy; CODz
- time-activity curve (TAC); Fourier transform (FT); spectral analysis method (SAM); sliding-window technique; signed template; principal component analysis (PCA); Laplacian eigenmaps (LE)
- amplitude binning; phase binning; respiratory gates; list-mode (LM); histogram-mode (HM); NAC images
- MCBR; MCIR; MBIR; JRM; IDIF; MLAA; MLACF; CFR; CMRA
- PRR approach; joint PET-MRI motion estimation; B-spline motion model; voxel-specific linear model; organ-specific rigid motion model; autoadaptive motion modelling; multi-scale optical flow
- 82Rb; [18F]FDG; Flurpiridaz; NaF; ECG; hysteresis; partial volume
- Bettinardi 2010/2012; McClelland 2013; Gillman 2017; van den Hoff 2020; Kyme & Fulton 2021; Slart 2021 dynamic whole body quantitative parametric imaging

## KEY FACTS
- Lamare F, Bousse A, Thielemans K, Liu C, Merlin T, Fayad H, Visvikis D authored the independent review "PET Respiratory Motion Correction: Quo Vadis?" published in Physics in Medicine & Biology (accepted manuscript, UCL Discovery eprint 10141008).
- The review decomposes PET respiratory motion correction into three steps: acquisition synchronization, motion estimation, and motion correction.
- Synchronization is split into two families: external device systems and data-driven approaches.
- External respiratory surrogates enumerated: impedance belt around the rib cage, respiratory bellows, thermistor measuring inspired air temperature, spirometer measuring inhaled/exhaled air flows, endotracheal air flux measurement, optical tracking with chest fiducials, stereoscopic cameras, TOF cameras, and laser scanners.
- External-device limitations stated include indirect measurement causing a time shift relative to organ motion, added cost and patient management, and hysteresis between internal movement and the external device.
- Data-driven gating methods enumerated: center of mass (COM), time-activity curve with Fourier transform (Visvikis et al. 2003), cross-correlation of 1-second-frame images (Blume et al. 2012), spectral analysis method SAM (Schleyer et al. 2009/2011/2014) with sliding-window extension, principal component analysis (PCA), Laplacian eigenmaps (LE), and centroid of distribution (COD).
- Dimensionality reduction for gating uses PCA and Laplacian eigenmaps to identify dominant motion-related variability patterns in dynamic 4D PET data and classify them into motion bins.
- COD signal components are designated CODx (lateral), CODy (anterior-posterior) and CODz (superior-inferior); CODy and CODz serve respiratory motion while CODx is more efficient for detecting body motion (Lu et al. 2019, computed at 1 s per frame).
- Gating divides the respiratory signal into respiratory states and labels each detected PET event accordingly, illustrated as list-mode data rebinned into 5 respiratory-gated sinograms in phase.
- Motion models evolved from relating organ-specific rigid motion to a 1-D surrogate (Livieratos 2005b, Liu 2011, Chan 2013) to voxel-specific linear models fitted to registered phase-gated PET motion fields (Chan et al. 2018).
- Correction placement is categorized as motion correction before reconstruction (MCBR) versus motion-corrected image reconstruction (MCIR), with joint reconstruction and motion estimation (JRM) also named.
- For PET/MRI, motion vector fields derived from respiratory- and cardiac-gated free-breathing MRI were registered to a reference gate and averaged using the PRR approach (Robson et al. 2018), robustly improving myocardium [18F]FDG contrast.
- Kolbitsch et al. (2018) showed that joint PET-MRI motion estimation outperformed PET-only and MRI-only motion fields, which left artefacts and residual motion blurring (PMB 64 (2019) 015007).
- Simultaneous respiratory-cardiac motion correction has been advanced mainly for 18F-labeled tracers such as [18F]FDG, Flurpiridaz and NaF.
- 82Rb cardiac PET poses unique motion-correction challenges because of its 75-second half life, requirement for an on-site generator incompatible with PET/MRI suites, and high image noise.
- In dynamic cardiac acquisitions, respiratory motion generally increases apparent wall thickness and decreases contrast-to-noise ratio and net influx rate estimation.
- Head motion correction was pioneered for SPECT by Lee & Barber (1999) through iterative registration of forward projections to measured data, and body motion is mostly elastic so rigid head-motion methods do not apply.
- PCA-based gating is unreliable early in dynamic acquisitions because tracer-dynamics principal components can dominate respiratory motion (Ren et al. 2019), and COD can be unreliable in low-activity or fast-kinetics studies (Ren et al. 2017).
- Earlier independent motion reviews cited include Bettinardi et al. 2010 and 2012 on PET/CT motion management for radiotherapy planning, McClelland et al. 2013 on respiratory motion models, Gillman et al. 2017 on PET/MR motion correction, van den Hoff et al. 2020 on motion compensation for SPECT/PET, and Kyme & Fulton 2021 on motion estimation and correction in PET, SPECT and CT.
- The review anticipates integrating respiratory, cardiac and radiotracer motion sources within reconstruction for long-axial-FOV dynamic whole-body quantitative parametric imaging (Slart et al. 2021).

## Summary
Lamare et al.'s PMB review (UCL Discovery copy) enumerates respiratory/cardiac/body motion correction for PET across external-device surrogates, data-driven gating (COM, SAM, PCA, Laplacian eigenmaps, COD), gating schemes, and MCBR vs MCIR/JRM correction frameworks.

## Sources
- [primary] https://discovery.ucl.ac.uk/id/eprint/10141008/7/Thielemans_INCIA_PMB_2022_Lamare_extracted.pdf (published: 2019-01-01)
