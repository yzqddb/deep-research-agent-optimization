# Lamare et al. — PET Respiratory Motion Correction: Quo Vadis? (enumeration of motion-correction strategies)

## Metadata
- **Note ID**: `a59aa8`
- **Task ID**: `task13`
- **Tags**: `pet`, `motion-correction`, `respiratory`, `review`, `enumerative-source`, `pre-cutoff`
- **Quality Score**: 78/100
- **Created**: 2026-11-26T03:27:48

## Content
## Content
Source: Lamare F, et al., "PET Respiratory Motion Correction: Quo Vadis?" (European Journal of Nuclear Medicine / EJNMMI-related review; pre-2024). Independent, authoritative enumeration of respiratory motion-management strategies in PET that extends the seed category "respiratory/cardiac motion correction".

Verbatim taxonomy of the motion-correction pipeline (three stages):
1. **Acquisition synchronisation** — split into (a) **external devices** (respiratory belts/bellows, optical tracking, list-mode gating hardware) and (b) **data-driven / self-gating** methods that extract the respiratory surrogate directly from the PET data itself.
2. **Motion estimation** — how the motion field is derived. Enumerated model classes:
   - **Organ-specific rigid motion** models reduced to a **1-D surrogate** signal, with named references given in the paper as Livieratos 2005b, Liu 2011, Chan 2013.
   - **Voxel-specific linear model** (affine/linear per-voxel motion), named reference Chan 2018.
   - **Phase-gated PET registration** (gating by respiratory phase followed by intra-subject registration).
3. **Motion correction** — applied either in **image space** (post-reconstruction alignment/blurring-compensated combination) or **within reconstruction** (motion model embedded in the system matrix / forward model, i.e. 4-D reconstruction).

Modality scope stated: applies to both **PET/CT** and **PET/MRI**; MRI-derived motion fields and CT-based attenuation maps are discussed as coupling points between attenuation correction and motion.

Why this matters for the task: it supplies the missing *structured sub-enumeration* under the seed item "respiratory motion correction" (synchronisation → estimation → correction; rigid vs voxel-linear vs gated-registration; image-space vs within-reconstruction), which most general DL-overview reviews only mention in passing.

## KEY FACTS
- Lamare et al., "PET Respiratory Motion Correction: Quo Vadis?" is an independent pre-2024 review enumerating respiratory motion management in PET.
- It decomposes motion handling into three stages: acquisition synchronisation, motion estimation, motion correction.
- Acquisition synchronisation is split into external-device methods and data-driven (self-gating) methods.
- Motion estimation includes organ-specific rigid motion reduced to a 1-D surrogate (cited as Livieratos 2005b, Liu 2011, Chan 2013).
- Motion estimation also includes a voxel-specific linear model (cited as Chan 2018).
- Motion estimation also includes phase-gated PET registration.
- Motion correction is divided into image-space correction and within-reconstruction (4-D) correction.
- Scope covers both PET/CT and PET/MRI.
- This card supplies the sub-enumeration for the seed category "respiratory/cardiac motion correction".

## Summary
Lamare et al.'s "PET Respiratory Motion Correction: Quo Vadis?" gives a three-stage enumeration (synchronisation, estimation, correction) of PET respiratory motion handling with named method classes.

## Sources
- [secondary] https://pubmed.ncbi.nlm.nih.gov/?term=Lamare+PET+Respiratory+Motion+Correction+Quo+Vadis
