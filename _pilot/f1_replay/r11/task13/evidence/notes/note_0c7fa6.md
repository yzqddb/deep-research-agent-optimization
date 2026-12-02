# NRG Oncology assessment on AI deep-learning auto-segmentation for radiotherapy (Rong et al., IJROBP 2023) — method generations + named commercial contouring systems

## Metadata
- **Note ID**: `0c7fa6`
- **Task ID**: `T1`
- **Tags**: `radiotherapy`, `auto-segmentation`, `GTV`, `CTV`, `OAR`, `enumerative-review`, `pre-cutoff`, `commercial-AI`, `consensus`
- **Quality Score**: 90/100
- **Created**: 2026-11-26T03:32:13

## Content
## Bibliographic details (source-exact)
- Title: **"NRG Oncology assessment on AI deep-learning based auto-segmentation for radiotherapy: current development, clinical consideration, and future direction"**
- Authors: **Yi Rong, Quan Chen, Yabo Fu, Xiaofeng Yang, Hania A Al-Hallaq, Q Jackie Wu, Lulin Yuan, Ying Xiao, Bin Cai, Kujtim Latifi, Stanley H Benedict, Jeffrey C Buchsbaum, X Sharon Qi**
- Journal: **International Journal of Radiation Oncology, Biology, Physics**, 2023-11-14; **119**(1): 261–280
- DOI: **10.1016/j.ijrobp.2023.10.033**; PMID: **37972715**; PMCID: **PMC11023777**
- Independent of the prohibited Artesani review; multi-institutional NRG Oncology physics working group consensus paper. Within early-2024 cutoff.

## Segmentation-method generations (verbatim enumeration, Section 2 / Introduction)
"Computer algorithms for automatic contour segmentation have undergone several generations of development in the RT field."
1. **Low-level segmentation approaches**: "simple **intensity thresholding**, **edge detection**, and **region-growing algorithms**".
2. **Model-based methods**: "**region-based** and **probability-based** methods … to minimize energy function via optimization".
3. **Atlas-based methods**: "incorporate prior knowledge through **deformable image registration** and propagate well-defined contours from an atlas to the target image"; popular due to high accuracy/robustness and lower data requirements. Named atlas example elsewhere: Elekta ABAS-style atlas-based auto-segmentation (ABAS); multi-subject atlas-based auto-segmentation (Tao et al., Radiother Oncol 2015;115(3):407-411) for nasopharyngeal carcinoma OARs.
4. **Deep learning / CNN data-driven methods**: "deep learning (DL) convolutional neural networks (CNN) were built to process and learn representative features from a large amount of human contoured clinical datasets, and to predict contours"; "In contrast to traditional model-based methods, data-driven AI-based models for auto-segmentation have shown higher accuracy".
5. **Hybrid model-driven + data-driven**: "A hybrid approach which combines the advantages of model-driven method and data-driven method is expected to improve segmentation performance further." Named instances: **Ding et al.** automatic contour refinement using a **level-set based active contour model** to correct DL MRI abdominal segmentations; **Yang et al.** "model-data-driven hybrid-fusion network" adding a traditional **curvature regularization loss** to improve edge smoothness.

## Commercial AI auto-segmentation systems (verbatim non-exhaustive list, lettered A–G in the paper)
"At the time of writing this paper, a non-exhaustive list of commercial AI based segmentation systems includes
(A) **Mirada Deep Learning Contouring (DLC)** (Mirada Medical Ltd., UK),
(B) **Radformation AutoContour** (RADformation, New York, US),
(C) **Contour ProtegeAI** (MIM Software Inc., Cleveland, OH, US),
(D) **INTContour** (CarinaAI Medical, Lexington, KY),
(E) **Limbus AI** (Limbus AI Inc., Canada),
(F) **RayStation** (RaySearch Laboratories AB, Stockholm, Sweden), and
(G) **Syngo.via** (Siemens Medical Solutions, Inc., Germany)."
Statement: "Most of these auto-segmentation platforms utilize the **U-Net architecture**." Delivery modes named: "part of the integrated **treatment planning system (TPS)** or as a **stand-alone tool**".

## Clinical applications enumerated (targets & structures)
- OAR segmentation tested across sites: **brain, head-neck, lung, cardiac, abdomen, pelvis, extremities, bony structures, whole body**.
- Target segmentation: "AI models have also been applied for segmenting targets, such as **clinical treatment volumes (CTVs)** and **involved lymph nodes**".
- Pediatric population utility also demonstrated.
- Uses beyond contouring: educational tool for residents/trainees; QA tool to verify contours; reducing **interobserver variations**, **nomenclature non-compliance**, and **contouring guideline deviations**; trial reviewers verifying submitted datasets.
- Standardization context: "Contouring nomenclature and guideline standardization has been the main task undertaken by the NRG Oncology"; ASTRO consensus paper on standardizing normal tissue contouring (Wright JL et al., Pract Radiat Oncol 2019;9(2):65-72).

## Advanced directions named (Sections 5.5–5.7)
- **Reinforcement-learning contour refinement**: **Liao et al.** "multi-agent RL model to iteratively refine 3D MRI segmentation in a dynamic and interactive manner", each voxel an agent with state = voxel value, previous class probability, object hint map, background hint map; **Ma et al.** "boundary aware reward function" plus a **super-voxel click** interaction strategy. Challenges listed: designing interaction patterns, designing reward functions, exploring large action space.
- **Incremental / continual learning model customization** strategies verbatim: "**architecture-based method**" (growing sub-network structures, network-integration, network-pruning), "**rehearsal-based method**" (replaying subset of prior training data), "**regularization-based method**" (knowledge-distilling loss terms); **Michieli et al.** knowledge distillation for incremental semantic segmentation without prior datasets; **partial or sparse annotations** to adapt to new guidelines.
- **Beyond auto-segmentation**: AI for **deformable image registration (DIR)** using **CNN and GAN**; integration/fusion of multimodal data combining **MRI, PET, or PET/MRI** for **online adaptive radiotherapy (oART)**.

## KEY FACTS
- Rong Y, Chen Q, Fu Y, et al. "NRG Oncology assessment on AI deep-learning based auto-segmentation for radiotherapy: current development, clinical consideration, and future direction." Int J Radiat Oncol Biol Phys 2023-11-14;119(1):261-280, DOI 10.1016/j.ijrobp.2023.10.033, PMID 37972715, PMCID PMC11023777.
- The paper enumerates four successive generations of radiotherapy auto-segmentation algorithms: low-level methods, model-based methods, atlas-based methods, and deep-learning data-driven methods, plus a proposed hybrid model-driven/data-driven class.
- Low-level segmentation approaches are named verbatim as simple intensity thresholding, edge detection and region-growing algorithms.
- Model-based methods are named as region-based and probability-based methods that minimise an energy function via optimisation.
- Atlas-based methods incorporate prior knowledge through deformable image registration and propagate contours from an atlas to the target image.
- Most commercial auto-segmentation platforms use the U-Net architecture according to the NRG Oncology assessment.
- The non-exhaustive commercial AI segmentation system list is: Mirada Deep Learning Contouring (DLC), Radformation AutoContour, Contour ProtegeAI (MIM Software), INTContour (CarinaAI Medical), Limbus AI, RayStation (RaySearch Laboratories), and Syngo.via (Siemens Medical Solutions).
- Commercial AI segmentation tools are delivered either inside the integrated treatment planning system or as stand-alone tools interacting with the TPS.
- AI OAR segmentation performance has been tested for brain, head-neck, lung, cardiac, abdomen, pelvis, extremities, bony structures and whole body.
- AI models have also been applied to segment clinical target volumes (CTVs) and involved lymph nodes, and in the pediatric population.
- Hybrid examples named are Ding et al.'s level-set based active contour refinement of DL abdominal MRI segmentations and Yang et al.'s model-data-driven hybrid-fusion network with curvature regularisation loss.
- Reinforcement-learning contour refinement is instantiated by Liao et al.'s multi-agent RL iterative 3D MRI segmentation refinement and Ma et al.'s boundary-aware reward function with super-voxel-click interaction.
- Incremental-learning strategies for model customisation are enumerated as architecture-based, rehearsal-based and regularisation-based methods, with Michieli et al. cited for dataset-free knowledge distillation.
- Stated benefits of AI auto-segmentation include reduced contouring time, reduced interobserver variation, improved nomenclature compliance, and use as an educational and contour-QA tool.
- AI is also proposed for deformable image registration using CNNs and GANs and for multimodal MRI/PET/PET-MRI fusion in online adaptive radiotherapy.

## NAMES MENTIONED
- NRG Oncology; International Journal of Radiation Oncology Biology Physics
- intensity thresholding; edge detection; region-growing algorithms
- region-based methods; probability-based methods; energy function minimisation
- atlas-based auto-segmentation (ABAS); deformable image registration (DIR); multi-subject atlas-based auto-segmentation
- deep learning convolutional neural networks (CNN); U-Net architecture; data-driven vs model-based methods
- Mirada Deep Learning Contouring (DLC); Radformation AutoContour; Contour ProtegeAI; INTContour (CarinaAI); Limbus AI; RayStation (RaySearch); Syngo.via (Siemens)
- treatment planning system (TPS); stand-alone contouring tool
- organs at risk (OAR); clinical target volume (CTV); involved lymph nodes; adaptive radiotherapy; online adaptive radiotherapy (oART)
- level-set based active contour model (Ding et al.); model-data-driven hybrid-fusion network (Yang et al.)
- multi-agent reinforcement learning contour refinement (Liao et al.); boundary aware reward function; super-voxel click (Ma et al.)
- incremental learning; architecture-based method; rehearsal-based method; regularization-based method; knowledge distillation (Michieli et al.); partial/sparse annotations
- ASTRO consensus paper on standardizing normal tissue contouring; Cardenas C et al. "Advances in Auto-Segmentation" Seminars in Radiation Oncology 2019;29(3):185-197
- Vrtovec T et al. "Auto-segmentation of organs at risk for head and neck radiotherapy planning: From atlas-based to deep learning methods", Medical Physics 2020;47(9):E929-E950

## Contradicting Evidence
The commercial-vendor list is explicitly stated by the authors to be "non-exhaustive", so absence of a product (e.g. no mention of Deekit or Rapidis) does not mean it does not exist.

## Summary
NRG Oncology consensus (IJROBP 2023) enumerates four generations of radiotherapy auto-segmentation (low-level, model-based, atlas-based, DL/CNN) plus seven named commercial AI contouring systems (Mirada DLC, Radformation AutoContour, Contour ProtegeAI, INTContour, Limbus AI, RayStation, Syngo.via).

## Sources
- [primary] https://pmc.ncbi.nlm.nih.gov/articles/PMC11023777 (published: 2023-11-14)
- [official] https://doi.org/10.1016/j.ijrobp.2023.10.033 (published: 2023-11-14)
