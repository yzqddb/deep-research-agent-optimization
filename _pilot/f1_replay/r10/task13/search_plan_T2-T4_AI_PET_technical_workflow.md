# Research Plan: AI/Deep Learning in PET Technical Workflow (T2-T4)

## Task ID
T2-T4

## Objective
Build an evidence base covering four subtopics of AI/DL in PET:
1. **Acquisition enhancement**
   - Event positioning / crystal interaction resolution (DOI, depth-of-interaction, parallax)
   - Signal & noise suppression including TOF information usage
   - Scatter correction (and randoms estimation)
2. **Image reconstruction**: data-driven vs model-driven (physics-embedded) approaches
3. **Post-processing / restoration**: supervised and unsupervised denoising, resolution recovery, partial-volume
4. **Motion correction**: respiratory gating/motion correction, cardiac motion correction

For each: objective, exact named techniques/architectures, mechanism, quantitative effects with units, evidence type (simulated/phantom/retrospective/prospective), limitations.

## Constraints
- Cutoff: early 2024 (publication dates <= ~2024-01)
- EXCLUDE: "Empowering PET: harnessing deep learning for improved clinical insight" (Artesani, Bruno, Gelardi, Chiti) and its URLs:
  - eurradiolexp.springeropen.com/articles/10.1186/s41747-023-00413-1
  - pubmed.ncbi.nlm.nih.gov/38321340/
  - pmc.ncbi.nlm.nih.gov/articles/PMC10847083/
  - researchgate.net/publication/378034389...
  - No indirect copies.

## Sub-questions / Query Plan
### Round 1 (broad enumeration)
- Q1a: "deep learning scatter correction PET" (canonical: Rezaei et al., ML-for-PET challenge; Anisotropic CNN; DRN)
- Q1b: "deep learning TOF PET event positioning depth of interaction CNN"
- Q1c: "deep learning PET image reconstruction data-driven model-driven unrolled"
- Q1d: "deep learning PET denoising low-count PET CNN UNet diffusion model"
- Q1e: "deep learning PET motion correction respiratory gating cardiac"

### Round 2 (narrow, primary sources w/ numbers)
- List-type queries: "machine learning in PET reconstruction review list of methods", MICCAI/PMB papers
- Specific named methods: RESNet, DeLFi, SPECTNet-analog, PET-SR-Net, GAN (pix2pix) PET, Normalizing flows PET, DIP (deep image prior) PET, score-based PET, LEARN, MoDL, DiffPET, LDCT->PET, SPVNet, QPT, DeepDOE, DLR PET (Siemens/GE), OSEM-CNN hybrids
- Quantitative: noise-equivalent count gains, scan time reduction %, bias %, SUV error, lesion detectability AUC, mm motion reduction

### Round 3 (fill gaps)
- Acquisition-level: DOI CNN on phoswich/LYSO arrays; gamma photon detection CNN (Calion); prompt gamma; singles-based DL for TOF; randoms estimation via DL
- Attenuation correction with DL (part of acquisition/recon chain — MR-based AC)
- Unsupervised denoising: Noise2Noise PET, Neighbor2Neighbor, cycle-consistent, self-supervised, score matching
- Motion: DL-based gating without external signal, non-rigid registration with DL, list-mode DL motion correction, cardiac DL recon (e.g., Xiong et al.), free-breathing PET

### Round 4 (verification / citations & dates)
- Confirm publication venues/dates for key primary sources; capture numeric results verbatim

## Acceptance Criteria
- >= 1 evidence card per workflow point (event positioning, TOF/noise, scatter, recon data-driven, recon model-driven/unrolled, post-processing supervised denoise, unsupervised/self-supervised, PVE/resolution, respiratory motion, cardiac motion)
- Each card: technique name, mechanism, IO, quantitative effect + units, evidence type, limitations, citation + date
- Unknown/unsupported effects explicitly labeled
