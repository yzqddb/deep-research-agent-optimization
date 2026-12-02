# Hashimoto et al. — Deep learning-based PET image denoising and reconstruction: a review (Radiol Phys Technol 2024) — supervised/self-supervised/unsupervised restoration + direct/iterative reconstruction enumerations

## Metadata
- **Note ID**: `343ad1`
- **Task ID**: `T1`
- **Tags**: `PET`, `denoising`, `supervised`, `unsupervised`, `self-supervised`, `Noise2Noise`, `Noise2Void`, `reconstruction`, `transformer`, `diffusion`, `enumerative-review`
- **Quality Score**: 94/100
- **Created**: 2026-11-26T03:25:29

## Content
## Bibliographic details (source-exact)
- Title: **"Deep learning-based PET image denoising and reconstruction: a review"**
- Authors: **Fumio Hashimoto, Yuya Onishi, Kibo Ote, Hideaki Tashima, Andrew J. Reader, Taiga Yamaya**
- Journal: **Radiological Physics and Technology**, 2024-02-06; **17**(1):24–46
- DOI: **10.1007/s12194-024-00780-3**; PMID: **38319563**; PMCID: **PMC10902118**
- Keywords (verbatim): *Convolutional neural networks, Deep learning, Image reconstruction, Positron emission tomography*
- Independent of the prohibited Artesani review (different journal, different author set). Published Feb 2024 = at the edge of the early-2024 cutoff.

## Top-level taxonomy of DL methods for PET data (stated as "three distinct classes", Fig. 2)
1. **Post-processing methods for PET image denoising** ("these methods do not strictly perform image reconstruction processes")
2. **Direct image reconstruction methods** that "learn mappings from sinograms to the reconstructed images in an end-to-end manner"
3. **Iterative reconstruction methods** that "combine conventional iterative image reconstruction with neural-network enhancement"
Plus a fourth section: **Deep learning for dynamic PET image reconstruction**.

Section map: §2 Basic principles of PET imaging; §3 DL for PET image denoising; §4 DL for direct PET image reconstruction; §5 DL for iterative PET image reconstruction; §6 DL for dynamic PET image reconstruction.

## §3 Denoising/restoration — split into THREE ways (verbatim)
"…in three ways to be covered below: **supervised learning, self-supervised and unsupervised learning, and emerging approaches**."
Framing: "The restoration of PET images is sometimes included as a 'reconstruction' process; however, this section focuses on restoration methods by **post-processing after reconstruction**, distinguishing it from reconstruction that generates images from measurement data."

### Supervised learning approach — named items
- **U-Net** (Ronneberger et al.); **3D U-Net** (Çiçek) — "widely used for PET image denoising"
- **Residual learning** — output the noise component rather than retain visual features
- **Perceptual loss** based on high-level features from a pre-trained **VGG16 on ImageNet** — improves visual quality vs MSE
- **Multimodal/anatomical-prior denoising**: combining **CT** or **MR** images with PET ("achieving superior denoising performance compared with PET alone")
- **GAN** (generator + discriminator); generator can be a U-Net doing image-to-image translation
- Common GAN denoising models named: **Conditional GAN**, **Pix2Pix**
- Additional losses reported to improve denoising: **least squares**, **task-specific perceptual loss**, **pixelwise loss**, **Wasserstein distance with a gradient penalty**
- **CycleGAN** — "two generator and discriminator pairs with cycle consistency loss … can train denoising tasks **without a corresponding direct pairing** between the degraded and original PET images" (unpaired → bridges supervised/unsupervised)
- Fig. 4 shows whole-body **18F-FDG PET** denoised by **U-Net, GAN, CycleGAN** (reprinted from Lei et al., 2019 IOP Publishing)

### Self-supervised and unsupervised learning approaches — named items
- Motivation: collecting many high-quality PET images is difficult clinically; poor generalization across tracers; inherent biases for unseen disease/scanner/noise levels.
- Definition given: "Self-supervised learning generally refers to training algorithms that use **self-labels automatically generated from unannotated data**."
- **Noise2Noise** (Lehtinen et al., arXiv:1803.04189, 2018) — "restores clean images from multiple independent corrupt images"; effective for PET denoising [refs 133,134]. Variant: **Kang SK, Yie SY, Lee JS. "Noise2Noise Improved by Trainable Wavelet Coefficients for PET Denoising"**, Electronics 2021;10(13):1529, DOI 10.3390/electronics10131529.
- **Noise2Void** (Krull, Buchholz, Jug; CVPR 2019 pp. 2129–2137, doi 10.1109/CVPR.2019.00223) — "**unsupervised approach using a blind-spot network design**", avoids Noise2Noise's need for more than one noise realization. PET application: **Song TA, Yang F, Dutta J. "Noise2Void: unsupervised denoising of PET images"**, Phys Med Biol 2021;66:214002, DOI 10.1088/1361-6560/ac30a0, PMID 34663767, PMCID PMC8563445.

### Emerging approaches — named items
- Commercial reality: "deep learning-based PET image restoration technology has already been implemented in commercial PET scanners … with **Food and Drug Administration-cleared commercially available software**".
- **Vision Transformer (ViT)** (Dosovitskiy et al., arXiv:2010.11929, 2020) and **Swin Transformer** (Liu et al., arXiv:2103.14030, 2021) — "effectively handle both local and global features, more so than CNNs"; adapted for PET denoising, "in some cases have reported to outperform CNN-based denoising performance".
- Named transformer PET works: **3D Transformer-GAN for High-Quality PET Reconstruction** (Luo et al., MICCAI 2021, Part VI pp.276–285, doi 10.1007/978-3-030-87231-1_27); **STFNet** — "Spatial adaptive and transformer fusion network (STFNet) for low-count PET blind denoising with MRI" (Zhang L et al., Med Phys 2022;49(1):343–356, doi 10.1002/mp.15368); **Spach Transformer** — "Spatial and Channel-wise Transformer Based on Local and Global Self-attentions for PET Image Denoising" (Jang SI et al., IEEE TMI 2023, doi 10.1109/TMI.2023.3336237, PMID 37995174); **AI Transformers for Radiation Dose Reduction in Serial Whole-Body PET Scans** (Wang YR et al., Radiol Artif Intell 2023;5(3):e220246, doi 10.1148/ryai.220246).
- **EDSR** (enhanced deep super-resolution network), **EDSR-ViT**, **SwinIR** (Swin Transformer image restoration network) — shown side-by-side with GAN/U-Net in Fig. 6 for standard-count vs low-count 18F-FDG PET (reprinted from Wang et al. 2023 SNCSC).
- **Denoising diffusion probabilistic models** — effectiveness for PET image denoising investigated; also **Contrastive Diffusion Model with Auxiliary Guidance for Coarse-to-Fine PET Reconstruction** (Han Z et al., arXiv:2308.10157, 2023).
- **Federated learning** — "from the viewpoint of personal information protection … enables decentralized learning without the need to export clinical data", beginning to be applied to PET image denoising.
- **Uncertainty estimation** and **noise-aware networks** — "can provide additional value to conventional denoising methods".
- **Total-body PET scanners** framed as paving the way for further DL applications.

## §4 Direct (data-driven, end-to-end) PET reconstruction — named items
- Definition: reconstruction learned entirely from training dataset "without involving physical models, such as forward or backprojection"; objective θ* = argminθ E(f(θ|y); x).
- **Floyd 1991** — earliest direct emission-tomographic reconstruction: SPECT algorithm using a **four-layer perceptron** (input layer treating sinogram as 1D data, one trainable hidden layer, a second hidden layer with fixed weights performing backprojection, output layer). Demonstrated a "data-driven FBP method" where hidden layer 1 = trainable kernel in projection space (learns a ramp-filter-like kernel).
- **AUTOMAP** ("automated transform by manifold approximation"), Zhou et al. 2018 — dense (fully connected) connections in first and second layers acting as inverse transformation/global operation; ~**800 million trainable parameters**.
- **DeepPET**, Häggström et al. 2019 — FCN encoder–decoder mimicking modified **VGG16**; bottleneck feature size **18 × 17 × 1024**; ~**60 million parameters** (vs ~800M AUTOMAP), trains with smaller dataset.
- **DPIR-Net** — similar to DeepPET but adds **perceptual and adversarial losses**.
- Direct reconstruction for **long-axial field-of-view PET scanners**.
- **DirectPET** — incorporates a **Radon inversion layer** connecting a masked sinogram region to a local image patch as a PET physical model.
- **TriDo-Former: A Triple-Domain Transformer for Direct PET Reconstruction from Low-Dose Sinograms** (Cui J et al., arXiv:2308.05365) — transformer/physics-informed direct reconstruction.
- Limitations stated: detailed structures may differ from OSEM; may **generate artifacts or false structures**; limited to **2D** reconstruction owing to GPU memory; needs very large training datasets.
- **TOF-based direct reconstruction / histo-images**: histo-image = directly histogramming acquired PET data into image space. **FastPET** (Whiteley et al. 2021) reconstructs accurately and faster from the histo-image blurred by TOF resolution along the LOR; uses image-space input so U-Net-type CNNs apply and extends easily to 3D. Extensions divide the histo-image into several projection angles to exploit **direction information** (**Ote and Hashimoto**), improving reconstruction performance vs plain FastPET (Fig. 12 tagged with mean and SD of **contrast recovery coefficients (CRCs)** of three tumor regions; compared against list-mode **DRAMA**).

## §5 Iterative (model-driven / hybrid) DL reconstruction — two named sub-approaches
- Stated dichotomy: "There are two main approaches: one involves incorporating a neural network as an **equality constraint**, and the other involves integrating a neural network into the objective function as a **penalty**."
- Synthesis/model-based-prior branch: **Gong et al.** iterative reconstruction using a **synthesis-based prior**, recast via **augmented Lagrangian** and solved with **ADMM (alternating direction method of multipliers)**; superior lesion contrast vs white-matter noise tradeoff. Compared baselines in Fig. 13: high count ground truth, EM reconstruction with Gaussian filtering, fair penalty-based penalized reconstruction, **dictionary learning-based reconstruction**, CNN denoising, and the proposed iterative CNN reconstruction.
- **Xie et al.** replaced the denoiser with a **GAN generator incorporating a self-attention mechanism**, giving better lesion contrast recovery/background noise tradeoff without introducing blurring.
- **Deep image prior (DIP)** — "high-quality PET images can be obtained **without any prior training dataset** by introducing a DIP as a constraint, which uses the intrinsic prior of the CNN structure". **Ote et al.** implemented **3D list-mode PET image reconstruction using DIP** by replacing the negative log-likelihood with a **list-mode log-likelihood**. Also iterative reconstruction proposed **using only backpropagation without any backprojection process** (Hashimoto et al. 2022, Figs 15–16; compared MR image, ground truth, FBP, MLEM with Gaussian filtering, DIP reconstruction by Gong et al., proposed methods with random noise and MRI input).
- Analysis-based-penalty branch: **FBSEM-Net** (Mehranian and Reader) using a **forward–backward splitting algorithm**; regularization parameter controllable as a trainable weight in the fusion block; inputs denoted **-p** (PET) and **-pm** (PET+MRI). **Kim et al.** deep-learning iterative reconstruction introducing **local linear fitting inspired by guided filtering** into the energy function for bias reduction in **blind denoising**, split into substeps via ADMM. **MAPEM-Net** (Gong et al.) — incorporates a potential function into neural-network optimization (MAPEM = De Pierro's method). Also **TransEM: Residual swin-transformer based regularized PET image reconstruction** (Hu R, Liu H, MICCAI 2022, pp.184–193) and few-angle **cardiac SPECT** transformer reconstruction (Xie H et al., IEEE TRPMS 2022;7(1):33–40).

## §6 Dynamic PET reconstruction — named items
- Kinetic parameters such as **Ki** estimated by fitting **compartment models** to dynamic PET frames; **direct parametric reconstruction** algorithms enable accurate noise modeling.
- **Li et al.** expanded **DeepPET** to **direct parametric image reconstruction from small-frame sinograms without using an input function**.
- **Gong et al.** introduced **direct linear parametric PET image reconstruction using a nonlocal DIP architecture** with a **linear kinetic model layer**.
- **Dual-tracer PET imaging** (two tracers in a single scan) identified as an application where deep learning is useful.

## Future perspectives / hardware figures (Conclusion)
- **Total-body PET geometry** provides high-sensitivity data and "extremely less noisy training datasets" for DL reconstruction.
- "Along with advancements in PET detectors, **ultrafast TOF detectors of 30 ps** have been developed, enabling **reconstruction-free positron emission imaging**." Synergy of state-of-the-art TOF and DL "has pushed the limits of TOF performance"; DL expected pivotal for PET imaging and **signal processing**.
- Cited scanner context: **EXPLORER total-body PET** first human imaging studies (Badawi et al., JNM 2019;60(3):299–303); Total-body PET (Cherry et al., JNM 2018;59(1):3–12).

## NAMES MENTIONED
- Deep learning-based PET image denoising and reconstruction: a review; Radiological Physics and Technology
- post-processing denoising; direct image reconstruction; iterative reconstruction with neural-network enhancement; dynamic PET reconstruction
- U-Net; 3D U-Net; residual learning; VGG16; ImageNet; perceptual loss; MSE; mean absolute error
- Conditional GAN; Pix2Pix; least squares loss; task-specific perceptual loss; pixelwise loss; Wasserstein distance with a gradient penalty; CycleGAN; cycle consistency loss
- Noise2Noise; Noise2Void; blind-spot network design; Noise2Noise Improved by Trainable Wavelet Coefficients for PET Denoising; self-supervised; unsupervised
- Vision Transformer (ViT); Swin Transformer; SwinIR; EDSR; EDSR-ViT; 3D Transformer-GAN; STFNet; Spach Transformer; TriDo-Former
- denoising diffusion probabilistic models; Contrastive Diffusion Model with Auxiliary Guidance; federated learning; uncertainty estimation; noise-aware networks
- FDA-cleared commercially available software
- Floyd four-layer perceptron (1991); AUTOMAP; DeepPET; DPIR-Net; DirectPET; Radon inversion layer; FastPET; histo-image; DRAMA; SSRB; long-axial FOV; total-body PET; EXPLORER
- synthesis-based prior; augmented Lagrangian; ADMM; dictionary learning-based reconstruction; fair penalty-based penalized reconstruction; EM; MLEM; FBP; OSEM
- deep image prior (DIP); nonlocal DIP; list-mode log-likelihood; backpropagation without backprojection
- FBSEM-Net; forward-backward splitting; MAPEM-Net; MAPEM; local linear fitting; guided filtering; blind denoising; TransEM; BCD-Net
- Ki; compartment models; direct parametric reconstruction; dual-tracer PET imaging; contrast recovery coefficient (CRC); contrast-to-noise; ultrafast TOF detectors of 30 ps; reconstruction-free positron emission imaging

## KEY FACTS
- Hashimoto F, Onishi Y, Ote K, Tashima H, Reader AJ, Yamaya T. "Deep learning-based PET image denoising and reconstruction: a review." Radiological Physics and Technology 2024-02-06;17(1):24-46, DOI 10.1007/s12194-024-00780-3, PMID 38319563, PMCID PMC10902118.
- The review classifies DL methods for PET data into three categories: post-processing denoising, direct end-to-end sinogram-to-image reconstruction, and iterative reconstruction combined with neural-network enhancement, plus a separate dynamic-PET section.
- Its denoising section is explicitly divided into supervised learning, self-supervised and unsupervised learning, and emerging approaches.
- Supervised PET denoising architectures enumerated: U-Net, 3D U-Net, residual learning, multimodal CT- or MR-guided networks, GAN, Conditional GAN, Pix2Pix and CycleGAN.
- GAN-related loss functions enumerated for PET denoising: least squares, task-specific perceptual loss, pixelwise loss, and Wasserstein distance with gradient penalty.
- CycleGAN enables PET denoising training without paired degraded/original PET images via cycle consistency loss.
- Noise2Noise is cited as the representative self-supervised denoising approach restoring clean images from multiple independent corrupt images, and was applied to PET denoising.
- Noise2Void is cited as the unsupervised approach using a blind-spot network design requiring only single noisy images; Song TA, Yang F, Dutta J applied it as "Noise2Void: unsupervised denoising of PET images", Phys Med Biol 2021;66:214002.
- Emerging denoising approaches enumerated: Vision Transformer, Swin Transformer, SwinIR, EDSR, EDSR-ViT, 3D Transformer-GAN, STFNet, Spach Transformer, denoising diffusion probabilistic models, federated learning, uncertainty estimation, and noise-aware networks.
- Deep learning-based PET image restoration is already implemented in commercial PET scanners with FDA-cleared commercially available software.
- Direct reconstruction lineage enumerated: Floyd 1991 four-layer perceptron for SPECT, AUTOMAP (Zhou et al. 2018, ~800 million parameters), DeepPET (Häggström et al. 2019, ~60 million parameters, bottleneck 18x17x1024), DPIR-Net, long-axial FOV CED, DirectPET with Radon inversion layer, and TriDo-Former.
- FastPET (Whiteley et al. 2021) performs TOF-based direct reconstruction from histo-images in image space, enabling U-Net architectures and easy extension to 3D; adding direction information via projection-angle-split histo-images improved CRC-based performance over list-mode DRAMA.
- Iterative DL reconstruction splits into neural network as equality constraint (synthesis-based prior) versus as penalty term in the objective function.
- Named iterative DL methods: Gong et al. synthesis-based prior with ADMM, Xie et al. self-attention GAN generator, deep image prior (DIP) including Ote et al. 3D list-mode DIP, FBSEM-Net with forward-backward splitting, Kim et al. local linear fitting guided-filtering method, MAPEM-Net, and TransEM.
- DIP-based and backpropagation-only reconstruction can produce high-quality PET images without any prior training dataset.
- Dynamic PET DL methods enumerated: Li et al. extending DeepPET to direct parametric reconstruction from small-frame sinograms without an input function, and Gong et al. direct linear parametric reconstruction using nonlocal DIP with a linear kinetic model layer; dual-tracer PET imaging is also listed.
- Ultrafast TOF detectors of 30 ps have been developed, enabling reconstruction-free positron emission imaging, per the review's conclusion.
- Total-body PET geometry (including the EXPLORER scanner) is identified as supplying low-noise training datasets that accelerate DL reconstruction.

## Sources
- [primary] https://pmc.ncbi.nlm.nih.gov/articles/PMC10902118 (published: 2024-02-06)
- [official] https://doi.org/10.1007/s12194-024-00780-3 (published: 2024-02-06)
