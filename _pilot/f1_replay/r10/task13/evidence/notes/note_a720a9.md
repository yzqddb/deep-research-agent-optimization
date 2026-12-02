# TOF/noise DL enumeration: DL-ToF (Mehranian EJNMMI 2022), Deep-TOF-PET (Sanaat HBM 2022), Berg & Cherry CNN TOF timing — non-TOF→TOF synthesis and CTR gain figures

## Metadata
- **Note ID**: `a720a9`
- **Task ID**: `T1`
- **Tags**: `TOF`, `noise`, `denoising`, `BSREM`, `U-Net`, `DL-ToF`, `Deep-TOF-PET`, `enumerative-source`, `pre-cutoff`
- **Quality Score**: 88/100
- **Created**: 2026-11-26T03:32:13

## Content
## Category: TOF / noise-suppression deep-learning applications in PET (independent, pre-cutoff sources)

### A. Mehranian et al. — "Deep learning–based time-of-flight (ToF) image enhancement of non-ToF PET scans"
- Journal: **European Journal of Nuclear Medicine and Molecular Imaging**, 2022-05-04; **49**(11): 3740–3749; DOI **10.1007/s00259-022-05824-7**; PMID **35507059**; PMCID **PMC9399038**.
- Authors: Abolfazl Mehranian, Scott D. Wollenweber, Matthew D. Walker, Kevin M. Bradley, Patrick A. Fielding, Martin Huellner, Fotis Kotasidis, Kuan-Hao Su, Robert Johnsen, Floris P. Jansen, Daniel R. McGowan.
- Named method: **DL-ToF** — "the first-ever attempt to transform non-ToF PET images to ToF-like images"; three strength levels named verbatim **DL-ToF(L)**, **DL-ToF(M)**, **DL-ToF(H)**. Architecture: "This study utilised a **U-Net model**, as an encoder-decoder CNN".
- Data/reconstruction names: **273 [18F]-FDG PET scans** from **6 centres**, GE **Discovery MI (DMI)** and **D710** ToF PET/CT; reconstruction **block-sequential-regularised-expectation–maximisation (BSREM)** with and without ToF; split training n=208 / validation n=15 / testing n=50; 139 identified lesions evaluated.
- Hardware/physics figures verbatim: first-generation ToF scanners with caesium or barium fluoride scintillators + PMTs gave **CTR 400–600 ps**; Lu-based commercial ToF scanners ~2006 gave **CTR 450–600 ps**; SiPM-based next generation **CTR 214–380 ps**; **DMI ToF resolution 385 ps** (axial FOV 15/20/25 cm for 3/4/5 rings); **D710 ToF resolution 550 ps**, axial FOV 15.7 cm. Injected FDG activity mean ± SD **348 ± 118 MBq**; scan duration **161 ± 46 s/bed**; BMI **27.3 ± 6.0 kg/m2**; uptake time **82 ± 26 min**; CT AC at 100–120 kVp.
- Quantified effect (SUVmax difference vs ToF-BSREM): non-ToF **−28 ± 18%**, DL-ToF low **−28 ± 19%**, medium **−8 ± 22%**, high **1.7 ± 24%**. Background lung SUVmean differences: **7 ± 15, 0.6 ± 12, 1 ± 13, 1 ± 11%**. Normal liver SUVmean differences: **4 ± 5, 0.7 ± 4, 0.8 ± 4, 0.1 ± 4%**.
- Blinded reader scores (scale 0–5) for diagnostic confidence: non-ToF **3.0**, DL-ToF(L) **3.0**, DL-ToF(M) **4.1**, DL-ToF(H) **3.8**, ToF **3.5**. DL-ToF(H) mean scores: diagnostic confidence 3.83, lesion detectability 4.18, image noise/quality 3.39 vs reference ToF 3.53, 4.08, 3.08.
- Generalisation claim: models applied to ten patients on a **BGO non-ToF scanner (GE Healthcare Discovery IQ)** not in training data.
- Stated limitations: test set not randomly selected (biased toward ToF/non-ToF gap); readers scored all 5 image sets simultaneously; **not compared to any other ToF enhancement technique**; **not tested for non-FDG tracers**.
- Also cites that BSREM was chosen over **OSEM** because it "provides a higher convergence and lower noise, therefore giving more accurate quantification"; and that ToF reduces cross-dependencies between voxels → reduced noise propagation, faster space-invariant convergence, improved lesion detectability, and reduced sensitivity to errors in normalization, attenuation correction and scatter correction.

### B. Sanaat et al. — "Deep-TOF-PET: Deep learning-guided generation of time-of-flight from non-TOF brain PET images in the image and projection domains"
- Journal: **Human Brain Mapping**, 2022-09-10; **43**(16): 5032–5043; DOI **10.1002/hbm.26068**; PMID **36087092**; PMCID **PMC9582376**.
- Authors: Amirhossein Sanaat, Azadeh Akhavanalaf, Isaac Shiri, Yazdan Salimi, Hossein Arabi, Habib Zaidi.
- Named method: **Deep-TOF-PET**, synthesising brain TOF PET images/sinograms from non-TOF information in two domains named verbatim: **image space (IS)** and **sinogram space (SS)**. TOF sinograms split into **seven time bins (0, ±1, ±2, ±3)**. Aim: increase signal-to-noise ratio (SNR) and contrast of abnormalities and decrease bias in tracer uptake quantification.

### C. Berg & Cherry — CNN waveform TOF estimation (the primary-physics DL-ToF route)
- **Berg E, Cherry SR. "Using convolutional neural networks to estimate time-of-flight from PET detector waveforms."** Physics in Medicine & Biology 2018;63(2):02LT01, DOI 10.1088/1361-6560/aa9dc5, PMCID PMC5784837, PMID 29182151.
- As summarised by Mehranian et al.: "For ToF technology, DL has been used for **data-driven time-of-flight estimation** which can lead to about **20% improvement in CTR**."

### D. Loignon-Houle et al. — "Improving timing resolution of BGO for TOF-PET: a comparative analysis with and without deep learning"
- Named conventional timing estimators enumerated verbatim: **LED** (leading edge discrimination), **TWC** (triple wireless coincidence / time-walk correction baseline), versus **CNN**.
- Table 2 equivalent CTR (unlabeled → labeled events, with % gain): BGO 2×2×3 mm³ — LED **184±2 → 171±2 ps (7±1%)**, TWC **155±1 → 142±2 ps (8±2%)**, CNN **138±1 → 127±1 ps (8±1%)**; BGO 2×2×20 mm³ — LED **436±6 → 357±6 ps (18±2%)**, TWC **399±6 → 319±6 ps (20±2%)**, CNN **389±7 → 313±6 ps (20±2%)**.
- Framing quote: "Rapid advances in positron emission tomography (PET) are currently made possible by deep learning methods, whether in detectors, data acquisition or image reconstruction. Combined with ultrafast time-of-flight (TOF)…"

### E. Related noise-suppression DL items named in the same literature cluster (for the "noise" seed)
- **Lu W et al.**, "An investigation of quantitative accuracy for deep learning based denoising in oncological PET", Phys Med Biol 2019;64(16):165019, DOI 10.1088/1361-6560/ab3242.
- **Mehranian A et al.**, "Image enhancement of whole-body oncology [18F]-FDG PET scans using deep neural networks to reduce noise", EJNMMI 2022;49(2):539-549, DOI 10.1007/s00259-021-05478-x.
- **Tsuchiya JA-O et al.**, "Deep learning-based image quality improvement of (18)F-fluorodeoxyglucose positron emission tomography: a retrospective observational study", EJNMMI Phys 2021;8(31), DOI 10.1186/s40658-021-00377-4.
- **Cheng L et al.**, "Accelerated iterative image reconstruction using a deep learning based leapfrogging strategy", Fully 3D Meeting 2017, pp. 715–720 — named DL acceleration of iterative reconstruction.
- **Arabi H et al.**, "The promise of artificial intelligence and deep learning in PET and SPECT imaging", Phys Med 2021;83:122-137, DOI 10.1016/j.ejmp.2021.03.008 — independent AI-in-PET/SPECT review.
- **Schaart DR**, "Physics and technology of time-of-flight PET detectors", Phys Med Biol 2021;66(9):09TR01, DOI 10.1088/1361-6560/abee56; **Surti S, Karp JS**, "Update on latest advances in time-of-flight PET", Phys Med 2020;80:251-258; **Karp JS et al.**, "Benefit of time-of-flight in PET", JNM 2008;49(3):462-470; **Conti M**, "Why is TOF PET reconstruction a more robust method in the presence of inconsistent data?", Phys Med Biol 2011;56(1):155-168; **Conti M**, "Focus on time-of-flight PET: the benefits of improved time resolution", EJNMMI 2011;38(6):1147-1157.

## KEY FACTS
- DL-ToF (Mehranian A et al., EJNMMI 2022;49(11):3740-3749, DOI 10.1007/s00259-022-05824-7) is a U-Net encoder-decoder CNN that transforms non-ToF BSREM PET images into ToF-like images, described as the first attempt at this task.
- DL-ToF was trained on 273 [18F]-FDG PET exams from 6 centres using GE Discovery MI and D710 ToF scanners, reconstructed with block-sequential-regularised expectation-maximisation (BSREM) with and without ToF, split 208 training / 15 validation / 50 testing.
- Three DL-ToF strength variants are named: DL-ToF(L) low, DL-ToF(M) medium and DL-ToF(H) high.
- Lesion SUVmax differences versus ToF-BSREM were -28 +/- 18% for non-ToF, -28 +/- 19% for DL-ToF(L), -8 +/- 22% for DL-ToF(M) and 1.7 +/- 24% for DL-ToF(H).
- Normal-liver SUVmean differences versus ToF-BSREM were 4 +/- 5%, 0.7 +/- 4%, 0.8 +/- 4% and 0.1 +/- 4% for non-ToF, DL-ToF(L), DL-ToF(M) and DL-ToF(H) respectively.
- Blinded radiologist diagnostic-confidence scores (0-5) were 3.0 non-ToF, 3.0 DL-ToF(L), 4.1 DL-ToF(M), 3.8 DL-ToF(H) and 3.5 for true ToF images, so DL-ToF(M) scored highest.
- Coincidence timing resolution benchmarks quoted: first-generation CsF/BaF2 PMT ToF scanners 400-600 ps, Lu-based commercial ToF from ~2006 450-600 ps, SiPM-based next generation 214-380 ps, GE Discovery MI 385 ps, GE D710 550 ps.
- DL-ToF models generalised to ten patients scanned on the BGO-based non-ToF GE Healthcare Discovery IQ scanner.
- DL-ToF limitations stated include a non-random lesion-enriched test set, simultaneous blinded reading of all five image sets, no comparison against other ToF-enhancement techniques, and no testing on non-FDG tracers.
- Deep-TOF-PET (Sanaat A et al., Hum Brain Mapp 2022;43(16):5032-5043, DOI 10.1002/hbm.26068) synthesises brain TOF PET from non-TOF data in both image space (IS) and sinogram space (SS), splitting TOF sinograms into seven time bins (0, plus/minus 1, plus/minus 2, plus/minus 3).
- Berg E and Cherry SR showed CNNs estimating time-of-flight directly from PET detector waveforms (Phys Med Biol 2018;63(2):02LT01), yielding about a 20% improvement in coincidence timing resolution.
- Loignon-Houle F et al. compared leading-edge discrimination (LED), time-walk-corrected (TWC) and CNN timing on BGO crystals: for 2x2x3 mm3 BGO CTR was 184+/-2 ps (LED), 155+/-1 ps (TWC) and 138+/-1 ps (CNN) unlabeled, improving to 171+/-2, 142+/-2 and 127+/-1 ps labeled.
- For 2x2x20 mm3 BGO, CTR was 436+/-6 ps (LED), 399+/-6 ps (TWC) and 389+/-7 ps unlabeled, and 357+/-6, 319+/-6 and 313+/-6 ps labeled, with gains of 18-20%.
- BSREM (Bayesian penalised likelihood) was selected over OSEM in the DL-ToF work because it gives higher convergence and lower noise and therefore more accurate quantification.
- TOF reduces cross-dependency between image voxels, which lowers noise propagation, speeds convergence, improves lesion detectability and reduces sensitivity to normalisation, attenuation-correction and scatter-correction errors.
- Additional named pre-2024 DL noise/denoising PET works: Lu W et al. Phys Med Biol 2019;64:165019, Mehranian A et al. EJNMMI 2022;49(2):539-549, Tsuchiya JA-O et al. EJNMMI Phys 2021;8:31.

## NAMES MENTIONED
- DL-ToF; DL-ToF(L); DL-ToF(M); DL-ToF(H); U-Net; encoder-decoder CNN
- Deep-TOF-PET; image space (IS); sinogram space (SS); seven time bins (0, ±1, ±2, ±3)
- BSREM (block-sequential-regularised expectation-maximisation); OSEM; Bayesian penalised likelihood; Q.Clear
- GE Discovery MI (DMI); GE D710; GE Healthcare Discovery IQ; BGO non-ToF scanner; LYSO
- coincidence timing resolution (CTR); time-of-flight (TOF); line of response (LOR); SiPM; photomultiplier tube (PMT); caesium fluoride; barium fluoride; lutetium-based scintillators
- Berg E & Cherry SR CNN time-of-flight from PET detector waveforms; data-driven time-of-flight estimation
- LED (leading edge discrimination); TWC (time-walk correction); CNN timing
- Improving timing resolution of BGO for TOF-PET (Loignon-Houle F et al.)
- Lu W et al. quantitative accuracy of DL denoising; Mehranian A et al. DNN noise reduction whole-body FDG PET; Tsuchiya JA-O et al. DL FDG image-quality improvement
- Cheng L et al. deep learning based leapfrogging strategy
- Arabi H et al. "The promise of artificial intelligence and deep learning in PET and SPECT imaging"
- Schaart DR "Physics and technology of time-of-flight PET detectors"; Surti S & Karp JS "Update on latest advances in time-of-flight PET"; Conti M TOF robustness papers; Karp JS et al. "Benefit of time-of-flight in PET"
- SNR; CNR; SUVmax; SUVmean; BMI; CTAC; [18F]-FDG

## Summary
Pre-2024 independent sources enumerate DL TOF/noise methods with exact names and figures: DL-ToF U-Net non-ToF→To

## Sources
- [primary] https://pmc.ncbi.nlm.nih.gov/articles/PMC9399038 (published: 2022-05-04)
- [official] https://doi.org/10.1007/s00259-022-05824-7 (published: 2022-05-04)
- [primary] https://pmc.ncbi.nlm.nih.gov/articles/PMC9582376 (published: 2022-09-10)
- [primary] https://digital.csic.es/bitstream/10261/394566/1/timing_resolution_BGO.pdf (published: 2023-01-01)
- [primary] https://jnm.snmjournals.org/content/56/1/98 (published: 2015-01-01)
