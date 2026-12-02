2. Image Reconstruction: Technical Paradigms

2.1 Objective
Convert Poisson photon-counting to quantitative images, handling corrections (attenuation/scatter/randoms/normalization) that amplify noise in FBP. Goals: low-dose recovery, direct TOF/list-mode usage, acceleration. Taxonomy [Reader & Pan 2023]: (1) Data-driven supervised, (2) Iterative/unrolled physics-learned hybrid, (3) Model-exploiting (training-free).

2.2 Data-driven (Direct)
Mapping projection/histogram -> image via NN; fast inference but risks hallucination/lack of physical consistency.
Systems: AUTOMAP (FC+CNN, 800M params), DeepPET (CED, 60M+, sinogram->image), DPIR-Net (CED+GAN), FastPET (U-Net, histo-image input, MAE+MS-SSIM), Ma et al. (CED for SSRB, handles scatter/norm internally), DirectPET/TriDo-Former.
Traits: Mostly 2D, needs huge datasets, slow training/fast recon. Clinical maturity insufficient; outputs often overly smooth.

2.3 Model-driven / Unrolled
Unroll iterative algos into trainable phases; keep hard-wired forward/adjoint operators, replace regularization/update steps with NNs. Preserves interpretability/data consistency.
Lineages: Learned Primal Dual (LPD), MoDL (data-consistency block), FBSE-MoDL, Lim et al., MAPEM-Net, TransEM, BCD-Net.
Frontier: LMPDnet (Huang 2024). First deep unrolled primal-dual for TOF list-mode. Solves storage/sampling issues of prior methods. 8 phases (dual: linear+PReLU; primal: conv+BatchNorm). CUDA-accelerated Joseph projection.
Performance: Outperforms LM-SPDHG-TV/LM-OSEM in PSNR/SSIM at low counts (1e5-1e6) and various TOF resolutions/bins. Patient data (FDG TB): Highest Contrast-to-Noise Ratio (CNR 5.98 vs ~4.7 others). Generalizes across tracers/anatomy. Limits: 2D only, batch size 1, long training (~4-5 days), inference speed similar to OSEM.

2.4 Training-data-free
Exploit imaging model; no paired training needed. Self-supervised from dataset. Methods: DL-FBP, DL-BPF, DL-FBP-F, Deep Image Prior (DIP) variants (Ote, Gong, Xie, Kim), FBSEM-Net, MAPEM-Net, TransEM. Network acts as equality constraint or penalty term.

2.5 Low-count Benchmarks & Clinical Evidence
Wang et al. (EJNMMI 2023): Compared U-Net, EDSR, GAN, SwinIR, EDSR-ViT on WB PET/MRI (1%-75% dose). SwinIR best (SSIM 0.910, PSNR 39.9dB @6.25%). Hallucination observed at extreme 1% dose.
Chaudhari et al. (npj Digital Med 2021): Stanford DL enhancement (SubtlePET patent) on 4x reduced-count WB FDG-PET. Noninferior to standard. Sensitivity 0.94, Specificity 0.98, SUV CCC >=0.94. Reduces scan time (<30min context).

2.6 Deployment Status
FDA AI/ML devices (2023): 694 total, 530 radiology. Only 1 NM app for dose/time reduction post-processing; 3 vendor scanner software. Cleared: SubtlePET/SubtleHD, GE Precision DL, aPROMISE. CE-marked: Pionus, Pixilib.
Status: DL denoising/restoration is commercialized; direct end-to-end reconstruction remains largely research-grade.