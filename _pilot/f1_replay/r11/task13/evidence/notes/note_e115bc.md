# AAPM Task Group 211 (Hatt et al., Med Phys 2017) — canonical enumeration of PET auto-segmentation algorithms: FTS/ATS thresholding, watershed, FCM, FLAB, active contours, graph cut, random walk, decision tree, STAPLE

## Metadata
- **Note ID**: `e115bc`
- **Task ID**: `T1`
- **Tags**: `segmentation`, `PET-AS`, `AAPM`, `taxonomy`, `enumerative-source`, `pre-cutoff`, `MTV`, `TLG`, `thresholding`
- **Quality Score**: 95/100
- **Created**: 2026-11-26T03:33:24

## Content
## Bibliographic details (source-exact)
- Title: **"Classification and evaluation strategies of auto-segmentation approaches for PET: Report of AAPM task group No. 211"**
- Lead author: **Hatt M** (et al.); American Association of Physicists in Medicine **Task Group No. 211**
- Journal: **Medical Physics**, 2017; **44**(6): e1–e42
- DOI: **10.1002/mp.12124**; Wiley URL: https://aapm.onlinelibrary.wiley.com/doi/full/10.1002/mp.12124
- Purpose statement (verbatim): "to provide an overview of the present state-of-the-art **PET auto-segmentation (PET-AS)** algorithms and their respective validation".
- Independent of the prohibited Artesani review; pre-cutoff (2017). This is the canonical, standards-body enumeration of PET segmentation methods.

## Three classification axes proposed (Section 2.A, verbatim bullets)
1. "The **segmentation/image processing algorithm employed** and its assumptions and complexity";
2. "The use of **pre- and post-processing steps**";
3. "The **level of automation**".
Verbatim on axis 1: "relying on the type of image segmentation paradigm (e.g., **simple or adaptive thresholding, active contours, statistical image segmentation, clustering**, etc.)".
Udupa et al. framing: image segmentation divides into two processes — **recognition** and **delineation** — needing "incorporation of high-level expert knowledge into the computer algorithm, especially for the recognition step." Interaction modes named: **"standard user interaction" ("Std")** = manual VOI drawn first as algorithm input; **a posteriori interpretation** of resulting classes on the entire image; user-defined background regions; manual marker placement to initialise; manual parameter input on automatic-initialisation failure. Statement: "In practice, all algorithms require some level of user interaction."

## Algorithm-class taxonomy (Section 2.B headings, verbatim)
- **2.B.1 Fixed and adaptive threshold algorithms**
- **2.B.2 Advanced algorithms**, subdivided into three subcategories verbatim: "**advanced algorithms applied directly to PET images**", "**approaches combined with image processing or reconstruction**", and "**those dealing with multiple imaging modalities**".

### Fixed threshold segmentation (FTS) vs adaptive threshold segmentation (ATS) — verbatim definitions
- "threshold segmentation can be loosely categorized into two separate categories: **fixed threshold segmentation (FTS)** and **adaptive threshold segmentation (ATS)**."
- FTS: "a general test/model of the problem is developed and a set of parameters is estimated by minimizing the error of the model to deduce an 'optimal' threshold"; threshold may or may not depend on tumor-to-background ratio — named examples **"42% of peak lesion activity"** and **"SUV = 2.5"**.
- ATS: "an objective function is chosen that generates a threshold based upon the properties of each individual tumor/object and PET image"; depends on "an ensemble of lesion properties such as **volume** … or **SUV mean-value**, and thus makes the threshold segmentation process **iterative**."
- Five stated assumptions of thresholding: well-defined boundary with uniform uptake near it (bi-modal image); uniform background intensity; noise small compared to intensity change at tumour edge; constant resolution near object edges; and consistency between the threshold model and its application.
- Failure figures verbatim: "fixed and adaptive thresholding might lead to **over 100% errors** in cases of small and/or low-contrast objects and significant underestimation (**−20 to −100%**) in cases of larger volumes with more heterogeneous uptake distributions, whereas advanced methods were able to provide more satisfactory error rates (**around or below 10 to 20% errors**)." Caveat: "it is possible that simpler, e.g., adaptive threshold PET-AS-methods optimized for a specific body site, may perform comparably well or even better than some of the more advanced techniques."
- Lee DM review cited for phantom-wall-thickness / PSF dependence of thresholds; Biehl et al. showed optimal NSCLC threshold relates to volume; cold-wall effect on segmentation thresholds; thin-wall inserts as improvement.

## Table 1 — enumerated named PET-AS algorithms with their segmentation paradigm (verbatim column "Image segmentation paradigm(s) used")
| Authors-year | Named algorithm / paradigm |
|---|---|
| Tylski et al. 2006 | **Watershed** (Std + multiple markers placement) |
| Werner-Wasik et al. 2012 | **Gradient-based** (Std + initialization using drawn diameters) |
| Geets et al. 2007 | **Gradient-based** with **denoising and deconvolution** steps (watershed transform on gradient magnitude + basin hierarchy clustering) |
| El Naqa et al. 2008 | **AT + active contours** |
| El Naqa et al. 2007 | **Multimodal (PET/CT) active contours** |
| Dewalle-Vignion et al. 2011 | **Possibility theory applied to MIP projections** |
| Belhassen & Zaidi 2010 | **Improved Fuzzy C-Means (FCM)** (pre-processing: denoising, wavelet decompositions) |
| Aristophanous et al. 2007 | **Gaussian mixture modeling without spatial constraints** |
| Montgomery et al. 2007 | **Multi scale Markov field segmentation** (wavelet decompositions) |
| Hatt et al. 2007 | **Fuzzy Hidden Markov Chains** |
| Hatt et al. 2009/2010/2011 | **Fuzzy Locally Adaptive Bayesian (FLAB)** |
| Day et al. 2009 | **Region growing based on mean and SD of the region** |
| Yu et al. 2009 / Markel et al. 2013 | **Decision tree built based on learning of PET and CT textural features** |
| Sharif et al. 2010/2012 | **Neural network** |
| Sebastian et al. 2006 | **Spherical Mean shift** |
| Janssen et al. 2009 | **Voxels classification based on time-activity curve** (dynamic imaging) |
| De Bernardi et al. 2010 | **Combined with PVE (image reconstruction)** — PSF model of scanner + raw data required |
| Bagci et al. 2013 | **Multimodal random walk** (PET/CT or PET/MR) |
| Onoma et al. 2014 | **Improved random walk** |
| Song et al. 2013 | **Markov field + graph cut** |
| Hofheinz et al. 2013 | **Locally adaptive thresholding** (voxel-specific adaptive threshold; Tabs = T×(R−Bg)+Bg with T = 0.39 from phantom measurements) |
| Abdoli et al. 2013 | **Active contour** with filtering in the wavelet domain (**contourlet-based active contour model**) |
| Mu et al. 2015 | **Level set combined with PET/CT Fuzzy C-Means** (specific to cervix) |
| Cui et al. 2015 | **Graph cut improved with topology modeling** (lung tumours, PET/CT) |
| Lapuyade-Lahorgue et al. 2015 | **Generalized fuzzy C-means with automated norm estimation** |
| Devic et al. 2016 | **Differential uptake volume histograms** for identifying biological target sub-volumes (iterative decomposition into multiple Gaussian functions; NSCLC glucose phenotype) |
| Berthon et al. 2016 | **Decision tree based learning using nine different segmentation approaches (region growing, thresholds, FCM, etc.)** to select the most appropriate method given image characteristics |
| Schaefer et al. 2016 | **Consensus between contours from 3 segmentation methods (contrast-oriented, possibility theory, adaptive thresholding) based on majority vote or STAPLE** |
| Vees et al. 2009 | Manual segmentation, **SUV > 2.5 threshold, 40% and 50% of SUVmax threshold, adaptive thresholding, gradient-based method and region growing** (high-grade glioma) |
| Zaidi et al. 2012 | **Five thresholding methods, standard and improved fuzzy c-means, level set technique, stochastic EM** |
| Tylski et al. 2010 | **Four different threshold methods (% of max activity and three adaptive thresholding), and a model-based thresholding** |

## Gradient-based / watershed / clustering family descriptions (verbatim)
- Gradient approach: "computing the gradient vector for each voxel and then using it to form a new image composed of the gradient magnitude values"; contours located where "the second derivative, or Laplacian, is null"; two crest-tracking routes named: "**adaptive contours or 'snakes'** with various smoothness constraints" and "**the watershed transform**" which "considers the gradient image as a landscape … Then it 'floods' the landscape and keeps a record of the boundaries of all hydrographic basins"; basin hierarchy displayed as a tree in a **dendrogram**, with clustering tools identifying the target branch.
- Shepherd et al. largest comparison to date: **7 VOIs** segmented in PET using "variants of **threshold-, gradient-, hybrid image-, region growing-, and watershed-based algorithms**, as well as more complex **pipeline algorithms**"; **30 distinct segmentations per VOI** including manual delineations; the most promising were "a **deformable contour model using energy minimization techniques**, a **fuzzy c-means (FCM)** algorithm, and an algorithm that combines variants of **region growing and the watershed transform**." Key secondary finding: "user interaction proved in general to benefit segmentation accuracy", enhanced by visualization of PET gradients or CT.

## Validation-taxonomy abbreviations (Table 1 footnotes, verbatim — the report's evaluation framework)
- **PA(x)** = Phantom (spheres) Acquisitions on x different scanners; **PS(x)** = Phantom (spheres) Simulations on x different scanners; **AST** = Analytically Simulated Tumors; **MCST** = Monte Carlo Simulated Tumors; **NSTuP** = Non spherical tumors simulated in phantoms (thin-wall inserts, printed phantoms); **CiTu** = Clinical Tumors; **CiTuH** = Clinical Tumors with Histopathology; **Vol.** = only volume; **Vox.** = voxel-by-voxel; **Diam** = histopathology maximum diameter; **Complete** = 3D histopathology reconstruction; **MC(x)** = manual contouring by x experts; **FT** = fixed threshold; **AT** = adaptive threshold.
- Evaluation criteria columns: **Accuracy** evaluation on realistic tumors ("Highly heterogeneous, complex shapes, low contrasts, and rigorous ground truth"), **Robustness** ("Requires multiple acquisitions on different systems and a large number of parameters"), **Repeatability** ("With respect to repeated automated runs or delineation by multiple users").
- Definitions section: **ROI**, **VOI**, **SUV**, **TLG (Total Lesion Glycolysis)** = "the integral of the FDG-SUV over the volume, or the product of the mean FDG-SUV and the volume", extendable to other tracers as "**Total Proliferative Volume**" or "**Total Hypoxic Volume**" for FLT or FMISO.

## Comparative accuracy figures reported (shared datasets)
- Dataset of 7 patients with 3D histopathology reconstruction (from Daisne et al. 9-patient dataset): gradient-based **Geets et al. 19 ± 22%** volume mean error; improved **FCM (Belhassen & Zaidi) 9 ± 28%**; **possibility theory on MIP (Dewalle-Vignon) 17 ± 13%**; **contourlet-based active contour (Abdoli et al.) 0.29 ± 0.6%**.
- MAASTRO NSCLC dataset (maximum diameters): **FLAB ± 6%**, **improved FCM ± 15%**, **level sets (Markel et al.) ± 14.8%**.
- FLAB robustness: validated "without pre-optimization, on four different scanners from three vendors (**Philips GEMINI GXL and GEMINI TF, Siemens Biograph 16 and GE Discovery LS**)" across voxel size, acquisition duration and sphere-to-background contrast.
- Hofheinz et al.: voxel-specific adaptive threshold more accurate than lesion-specific adaptive threshold in heterogeneous cases (30 simulated images).
- Lapuyade-Lahorgue et al.: improved generalized FCM beat another FCM implementation and FLAB on complex/heterogeneous tumours (34 simulated + 9 clinical), with no loss of robustness across scanners.
- Schaefer et al. 2012: "The calibration of an adaptive threshold PET-AS algorithm is **scanner and image analysis software-dependent**."
- Reviews cited with similar classification schemes: **Foster et al. 2014** ("Most exhaustive review of the state-of-the-art in 2014"), **Lee** (PET segmentation review), **Zaidi & El Naqa** (book/review providing summary rationale of many ATS algorithms).

## KEY FACTS
- Hatt M et al., "Classification and evaluation strategies of auto-segmentation approaches for PET: Report of AAPM task group No. 211", Medical Physics 2017;44(6):e1-e42, DOI 10.1002/mp.12124.
- The AAPM TG-211 report proposes three classifications of PET auto-segmentation (PET-AS) algorithms: the segmentation/image-processing algorithm employed, the use of pre- and post-processing steps, and the level of automation.
- Its paradigm-based classification names simple or adaptive thresholding, active contours, statistical image segmentation and clustering as the primary PET segmentation paradigms.
- Threshold segmentation is divided into fixed threshold segmentation (FTS) and adaptive threshold segmentation (ATS), with FTS examples 42% of peak lesion activity and SUV = 2.5.
- ATS computes the threshold from an ensemble of lesion properties such as volume or SUV mean value, making the segmentation process iterative.
- Fixed and adaptive thresholding can produce over 100% volume errors for small or low-contrast objects and -20 to -100% underestimation for larger heterogeneous volumes, while advanced methods give errors around or below 10 to 20%.
- Table 1 enumerates 30+ named PET-AS algorithms including Watershed (Tylski 2006), Gradient-based (Werner-Wasik 2012; Geets 2007), AT plus active contours (El Naqa 2008), multimodal PET/CT active contours (El Naqa 2007), possibility theory on MIP projections (Dewalle-Vignion 2011), improved Fuzzy C-Means (Belhassen and Zaidi 2010), Gaussian mixture modelling (Aristophanous 2007), multiscale Markov field segmentation (Montgomery 2007), Fuzzy Hidden Markov Chains (Hatt 2007) and FLAB (Hatt 2009-2011).
- Additional named Table 1 algorithms are region growing based on mean and standard deviation (Day 2009), decision trees on PET and CT textural features (Yu 2009, Markel 2013), neural network (Sharif 2010/2012), spherical mean shift (Sebastian 2006), voxel classification by time-activity curve (Janssen 2009), partial-volume-effect combined segmentation (De Bernardi 2010), multimodal random walk (Bagci 2013), improved random walk (Onoma 2014), Markov field plus graph cut (Song 2013).
- Further Table 1 entries are locally adaptive voxel-specific thresholding (Hofheinz 2013), contourlet-based active contour (Abdoli 2013), level set combined with PET/CT FCM (Mu 2015), graph cut with topology modelling (Cui 2015), generalized fuzzy C-means with automated norm estimation (Lapuyade-Lahorgue 2015), differential uptake volume histograms (Devic 2016), decision-tree selection among nine segmentation approaches (Berthon 2016) and contour consensus by majority vote or STAPLE (Schaefer 2016).
- Hofheinz et al.'s voxel-specific adaptive threshold formula is Tabs = T x (R - Bg) + Bg with T = 0.39 determined from phantom measurements, R a tumour reference value and Bg the background.
- Advanced PET-AS algorithms are grouped into three subcategories: those applied directly to PET images, those combined with image processing or reconstruction, and those dealing with multiple imaging modalities.
- Gradient-based segmentation uses either adaptive contours or snakes attracted to gradient crests, or the watershed transform that floods the gradient-magnitude landscape and records hydrographic basin boundaries displayed as a dendrogram.
- Shepherd et al. performed the largest comparison to date with 7 VOIs and 30 distinct segmentations per VOI using threshold-, gradient-, hybrid image-, region-growing- and watershed-based plus pipeline algorithms.
- In the Shepherd comparison the most promising methods were a deformable contour model using energy minimisation, a fuzzy c-means algorithm, and an algorithm combining region growing with the watershed transform.
- User interaction was found in general to benefit PET segmentation accuracy, especially when supported by visualisation of PET gradients or CT from PET/CT.
- On a shared 7-patient 3D-histopathology dataset the volume mean errors were 19 +/- 22% for the Geets gradient method, 9 +/- 28% for improved FCM, 17 +/- 13% for possibility theory on MIP and 0.29 +/- 0.6% for the contourlet active contour.
- On the MAASTRO NSCLC dataset volume/diameter errors were +/- 6% for FLAB, +/- 15% for improved FCM and +/- 14.8% for the level-set approach.
- FLAB was validated without pre-optimisation on four scanners from three vendors: Philips GEMINI GXL, Philips GEMINI TF, Siemens Biograph 16 and GE Discovery LS.
- The report's validation-data taxonomy defines PA(x) phantom acquisitions, PS(x) phantom simulations, AST analytically simulated tumours, MCST Monte Carlo simulated tumours, NSTuP non-spherical phantom tumours, CiTu clinical tumours and CiTuH clinical tumours with histopathology.
- Evaluation is scored on three axes: accuracy on realistic tumours, robustness across systems and parameters, and repeatability across automated runs or multiple users.
- TLG (total lesion glycolysis) is defined as the integral of FDG-SUV over volume or the product of mean FDG-SUV and volume, generalisable to Total Proliferative Volume or Total Hypoxic Volume for FLT and FMISO.
- Calibration of adaptive-threshold PET-AS algorithms is scanner- and image-analysis-software-dependent, and all reviewed algorithms require some level of user interaction.

## NAMES MENTIONED
- AAPM Task Group No. 211; Classification and evaluation strategies of auto-segmentation approaches for PET; Medical Physics
- PET-AS (PET auto-segmentation); FTS fixed threshold segmentation; ATS adaptive threshold segmentation
- Watershed transform; dendrogram; hydrographic basins; gradient magnitude; Laplacian; adaptive contours; snakes; deformable contour model using energy minimization
- Region growing; region growing combined with watershed; pipeline algorithms; hybrid image-based algorithms
- Fuzzy C-Means (FCM); improved FCM; generalized fuzzy C-means with automated norm estimation; fuzzy local information C-means; fuzzy locally adaptive Bayesian (FLAB); Fuzzy Hidden Markov Chains
- Possibility theory applied to MIP projections; Gaussian mixture modeling; multi scale Markov field segmentation; Markov field + graph cut; graph cut improved with topology modeling; multimodal random walk; improved random walk; spherical mean shift
- Level set technique; level sets and Jensen-Rényi divergence algorithm (Markel et al.); level set combined with PET/CT Fuzzy C-Means; contourlet-based active contour model; active contour with wavelet-domain filtering
- Decision tree based learning on PET and CT textural features; decision tree selecting among nine segmentation approaches; neural network segmentation; voxels classification based on time-activity curve; stochastic EM
- Differential uptake volume histograms; consensus contours by majority vote or STAPLE; model-based thresholding; locally adaptive thresholding (voxel-specific threshold); deblurring and denoising prior to segmentation (Geets); partial volume effect (PVE) combined segmentation
- 42% of peak lesion activity / 40% and 50% of SUVmax; SUV = 2.5 threshold; Tylski 2006/2010; Werner-Wasik 2012; Geets 2007; El Naqa 2007/2008; Dewalle-Vignion 2011; Belhassen & Zaidi 2010; Aristophanous 2007; Montgomery 2007; Hatt 2007/2009/2010/2011; Day 2009; Yu 2009; Markel 2013; Sharif 2010/2012; Sebastian 2006; Janssen 2009; De Bernardi 2010; Bagci 2013; Onoma 2014; Song 2013; Hofheinz 2013; Abdoli 2013; Mu 2015; Cui 2015; Lapuyade-Lahorgue 2015; Devic 2016; Berthon 2016; Schaefer 2012/2016; Vees 2009; Zaidi 2012; Shepherd; Udupa; Daisne; Biehl; Lee; Foster 2014; Zaidi & El Naqa
- MAASTRO (Maastricht Radiation Oncology); Philips GEMINI GXL; Philips GEMINI TF; Siemens Biograph 16; GE Discovery LS
- ROI; VOI; SUV; SUVmax; TLG; Total Proliferative Volume; Total Hypoxic Volume; 18F-FLT; 18F-fluoromisonidazole (FMISO); PSF (point spread function); PVE

## Contradicting Evidence
The report cautions that simpler adaptive-threshold PET-AS methods optimised for a specific body site may perform comparably well or even better than some more advanced techniques, contradicting the general claim that advanced algorithms always outperform thresholding.

## Summary
AAPM Task Group 211 (Hatt et al., Medical Physics 2017) is the canonical pre-2024 enumeration of PET auto-segmentation methods, naming FTS/ATS thresholding plus ~30 advanced algorithms (FLAB, improved/generalized FCM, watershed, region growing, active contours/snakes, level sets, Markov field, graph cut, random walk, possibility theory, Gaussian mixture, decision tree, neural network, STAPLE consensus) with a validation and metric taxonomy.

## Sources
- [official] https://aapm.onlinelibrary.wiley.com/doi/full/10.1002/mp.12124 (published: 2017-06)
