# Search Plan — T2-T4: PET Technical Workflow AI Methods

## Objective
Cover four technical stages of the PET pipeline with objective, exact AI methods/architectures,
mechanisms, quantitative improvements (units + cohorts), evidence types and limitations.
Evidence cutoff: early 2024. Strictly exclude Artesani et al. "Empowering PET: harnessing deep
learning for improved clinical insight" and the four user-listed prohibited URLs / indirect copies.

## Stage coverage matrix (existing notes -> gaps)
| Stage | Existing notes | Gap to fill this run |
|---|---|---|
| Acquisition: event positioning | 46b515 (Labella CNN crystal/DOI; prismatoid light guide) | Quantified positioning/energy/CTR gains from SiPM waveform DL; inter-crystal scatter rejection SVM/ANN |
| Acquisition: TOF timing | 4eb5bb (TOF synthesis), d1d70c (CTR gain UNKNOWN) | DL coincidence-time-resolution / photon-event classification from waveforms with ps numbers |
| Acquisition: noise/scatter | 6e1218 (DSE, DLSE) | Deep-JASC quantitative SUV/bias values |
| Reconstruction taxonomy | 553134 (LPD/MoDL/LMPDnet) | LEARN / OSEM-net / unrolled quantitative outcomes; data-driven DeepPET |
| Post-recon restoration (supervised) | 6fce36 (Kruzhilov benchmark), 4b7cd9 | Additional supervised low-dose numbers (Weyts/Bonardel SubtlePET, Gong fine-tuning) |
| Post-recon restoration (unsupervised/self-supervised) | d1d70c says Noise2Noise UNKNOWN | **Priority**: Noise2Noise / Noise2Void / Neighbor2Neighbor / DIP applied to PET, pre-2024 |
| Motion correction (respiratory/cardiac) | 947e0b, 44b74d | Cardiac PET DL numbers; DL-based data-driven gating specifics |

## Planned queries (round 1)
1. Noise2Noise self-supervised PET denoising low-dose without clean target
2. Noise2Void / Neighbor2Neighbor PET list-mode reconstruction
3. Deep-JASS joint attenuation scatter estimation SUV bias Shiri 2020 quantitative
4. deep learning coincidence time resolution SiPM waveform picoseconds PET
5. deep learning cardiac PET motion correction quantification
6. LEARN learned expert networks alternating reconstruction PET / OSEM-net quantitative

## Acceptance criteria
- Each of the 4 stages has >=1 primary-source note with architecture name + mechanism + (where available)
  numeric improvement with units and cohort size.
- Any quantitative claim that cannot be sourced is explicitly labelled NOT FOUND / unsupported.
- No access to the prohibited review or its copies.
