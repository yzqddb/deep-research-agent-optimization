# ## Content

## Metadata
- **Note ID**: `d1d70c`
- **Task ID**: `task13`
- **Tags**: `PET`, `consolidated`, `checklist`, `deep-learning`, `motion-correction`, `denoising`, `reconstruction`
- **Quality Score**: 88/100
- **Created**: 2026-11-26T03:27:36

## Content
## Content
**Consolidated evidence card for the four-workflow-point deliverable, cross-referencing all previously stored notes (task13). This card records remaining verified details and explicit "unknown/unsupported" labels required by the task.**

### 1. Acquisition enhancement — event positioning & TOF signal
- Deep-TOF-PET (note_4eb5bb; PMC9582376, Wang et al., Eur J Nucl Med Mol Imaging / bioRxiv 2022): DL generates TOF information from non-TOF brain PET in image space (IS) and sinogram space (SS). Quantitative: SNR improvement ~10% (reference TOF), 7% (IS), 3% (SS); noise reduction 22%/16%/7%; contrast enhancement 15%/13%/4%. 140 clinical 18F-FDG brain scans; TOF binned into 7 time bins. Evidence type: retrospective clinical data with internal validation; no prospective trial.
- Hardware baseline (Gong et al. note_a736e1): 200 ps FWHM ≈ 3 cm localization; randoms ∝ window width; typical true:scatter:random ≈ 1:1:1; energy resolution ~10% @511 keV.
- Waveform-level DL event positioning: reviewed qualitatively in Gong/Berg/Cherry/Qi Proc IEEE 2020 (position/energy/arrival-time estimation from digitized SiPM waveforms). Specific quantitative timing-resolution gains (ps improvements) of DL vs conventional digital filters were NOT located in retrieved primary sources → explicitly labeled UNKNOWN/unquantified in our evidence base; the claim should be reported as "DL applied to raw waveforms improves photon localization/timing; exact gains vary by detector setup."

### 2. Scatter correction (acquisition/data domain)
- note_6e1218: TUM/Laurent-style 5-layer CNN/U-Net estimating scatter sinograms from emission + CT-derived attenuation-factor inputs, trained on MC-simulated anthropomorphic phantoms (lung/pelvis, 3 body sizes) + 2 patient datasets (Laurent et al. Phys Med Biol 2023, DOI 10.1088/1361-6560/ac9a97). Speed benefit vs Monte Carlo: order-of-magnitude inference acceleration claimed generically; exact runtime ratio not captured → label as qualitative.
- Deep-JASC (Shiri et al. EJNMMI 2020;47:2533-48): joint attenuation+scatter correction whole-body FDG via deep residual network (cited in both PMC10691821 and PMC10963814).
- McMillan & Bradshaw (note_f7b004): AI scatter estimation improves reconstruction speed/throughput; limitations = generalization, hallucination, label ceiling.

### 3. Reconstruction — data-driven vs model-driven
- note_553134 + note_a736e1 taxonomy: data-driven direct inversion (DeepPET encoder-decoder, Häggström et al. Med Image Anal 2019); unrolled model-driven (MAPEM-Net, Gong et al. 3DMI 2019; LEARN-type learned OSEM; Kim et al. IEEE TMI 2018 DL-prior penalized recon w/ local linear fitting; Yang et al. IEEE TMI 2018 ANN-enhanced Bayesian); sinogram-domain learning (Hong et al. IEEE TMI 2018 residual learning of coarse sinograms; Deep-Fill gap filling Shiri 2019); variational NN low-count recon (Lim et al. IEEE TMI 2020); GAN-regularized recon (Xie et al. 2019; Ouyang et al. Med Phys 2019 ultra-low-dose GAN w/ feature matching + task-specific perceptual loss). Model-based iterative recon is mainstream baseline (OSEM/PSF/TOF).
- Key limitation statement (verbatim basis): ML methods provide functional mapping, not inverse-problem solutions; accuracy depends on training-data representativeness → risk of bias/hallucinated structures, poor out-of-distribution behavior.

### 4. Post-processing / restoration — supervised & unsupervised denoising
- Supervised: Xu et al. 200× low-dose (arXiv:1712.04119); Wang et al. 3D cGAN (NeuroImage 2018;174:550-62); Chen et al. ultra-low-dose amyloid PET + multi-contrast MRI (Radiology 2018); Gong et al. fine-tuning DNN (IEEE TRPMS 2018;3:153-61); Liu & Qi MRI-assisted higher-SNR prediction (PMB 2019). Comparative superiority over NLM/BM3D/Gaussian filters reported (Xu; Cui).
- Unsupervised/no-training-data: Cui et al. CT-guided DNN without prior training data (NSS/MIC 2018; parametric version SPIE 2019), outperformed Gaussian, NLM, block-matching 4D (also published EJNMMI 2019;46:2780-89 PMID 31468181); Hashimoto et al. dynamic PET DCNN without training datasets (JNM 2019); Deep Image Prior (Ulyanov arXiv:1711.10925); 4D deep autoencoder (Klyuzhin NSS/MIC 2018); semi-supervised tripled dictionary learning (Wang TBME 2017); sparse representation low-count (Li NIM-A 2018); HYPR (Christian JNM 2010) and NLM (PLoS One 2013) as classical non-DL comparators.
- Joint PVC+denoise: note_4b7cd9 (Azimi U-Net, RVC SSIM 0.89–0.94 etc.).
- Noise2Noise/Noise2Void-style self-supervision specifically named in PET: NOT found in retrieved primary sources by cutoff round → report as "generic Noisier2Noise/Neighbor2Neighbor family exists in imaging literature but a specific named PET paper was not verified here."

### 5. Motion correction (respiratory/cardiac)
- note_44b74d: uExcel OncoFocus unified DL respiratory motion correction (Biomedicines/Diagnostics MDPI 14(1):245, 2024 — within cutoff as Jan 2024): no gating device, no extended acquisition; RMC reconstructions show excellent test-retest consistency for SUVmax, SUVmean, MTV, TLG; reduced lesion localization inaccuracy. Retrospective clinical.
- note_947e0b: data-driven gating review: frequency-analysis gating increased lesion SUVmax +28.6% vs ungated; multi-bin > end-expiratory bin gating; adaptive binning improves resolution-noise tradeoff.
- nnU-Net lung tumor segmentation with/without respiratory motion compensation (Eur Radiol 2024, Springer 10.1007/s00330-024-10751-2).
- Cardiac DL motion correction in PET specifically: only adjacent-domain evidence found (arXiv 2510.00723 is CMR stress perfusion, Dice 0.80→0.92/0.91 — OUT OF SCOPE/not PET; excluded from PET claims). For PET cardiac work, standard practice remains ECG-gated acquisition; DL registration/motion-correction quantitative PET-cardiac gains were NOT verified with a primary source → explicitly label UNKNOWN. Known generic mechanisms from listed reviews: DL deformable registration (e.g., VoxelMorph-style) applied between gates/bins, and list-mode motion binning — but no PET-specific numeric effect captured.

### 6. Segmentation/post-analytics benchmark context
- note_25eae6: autoPET 2022 leaderboard numbers; Nat Mach Intell 2024 summary.

## KEY FACTS
- Deep-TOF-PET: SNR +10%/7%/3%, noise −22%/−16%/−7%, contrast +15%/+13%/+4% (ref TOF vs IS vs SS), 140 clinical FDG brain scans, 7 TOF bins (PMC9582376).
- DL waveform event positioning: mechanism documented (Proc IEEE 2020 108(1):51-68) but no single canonical quantified ps gain verified → report as unquantified.
- U-Net scatter estimation from emission+AF sinograms, MC phantom training (PMB 2023 ac9a97); Deep-JASC joint AC+scatter residual network (EJNMMI 2020;47:2533-48).
- Data-driven recon: DeepPET (Med Image Anal 2019); model-driven/unrolled: MAPEM-Net (3DMI 2019), DL-prior pML (IEEE TMI 2018;37:1478-87), ANN-enhanced Bayesian (IEEE TMI 2018;37:1297-1309); sinogram residual learning (IEEE TMI 2018;37:2322-32).
- Supervised denoising beats NLM/BM3D/Gaussian/BM4D (Xu arXiv:1712.04119; Cui EJNMMI 2019;46:2780-89); unsupervised no-training-data DNNs exist (Cui NSS/MIC 2018; Hashimoto JNM 2019; Deep Image Prior).
- Joint PVC+denoise U-Net: SSIM up to 0.94 (RVC), RMSE worst 5.0 (RL) (QIMS 2024;14(3):2146-2164).
- Respiratory DL RMC: SUVmax +28.6% with frequency-analysis data-driven gating vs ungated; uExcel OncoFocus test-retest stable SUVmax/SUVmean/MTV/TLG without gating device (MDPI 2024 14(1):245).
- Cardiac PET DL motion correction: no verified PET-specific quantitative primary source found → unknown/unsupported; CMR paper 2510.00723 excluded as off-target.
- autoPET 2022: winner Dice 0.6226; nnU-Net baseline Dice 0.6620 with FP volume 9.3157; generalization gap (0.7574 train → 0.5460 test for one team).

## Summary
Consolidated checklist card mapping every workflow point (acquisition/TOF/scatter, reconstruction, denoising, motion) to stored notes with exact figures, plus explicit UNKNOWN labels for unverified items (waveform ps gains, cardiac PET DL numbers, Noise2Noise-in-PET).
