# ANN coincidence sorter for random-coincidence reduction in PET list-mode data (Oliver et al., Rafecas group): RF 69%→53% at matched efficiency

## Metadata
- **Note ID**: `fd6098`
- **Task ID**: `T2-T4`
- **Tags**: `acquisition`, `randoms`, `coincidence_sorting`, `ANN`, `MLP`, `list_mode`, `delayed_window`, `quantitative`, `simulation_only`
- **Quality Score**: 90/100
- **Created**: 2026-11-26T03:36:06

## Content
## Content

**Study**: J. F. Oliver, E. Fuster-Garcia, J. Cabello, S. Tortajada, M. Rafecas. "Application of Artificial Neural Network for reducing random coincidences in PET." (IEEE Trans. Nucl. Sci. lineage; PDF hosted at digital.csic.es, bitstream 10261/412617). Task: replace the conventional coincidence-window sorter with a supervised ANN classifier operating directly on **singles list-mode data**, to reduce the random-coincidence fraction at acquisition stage.

### Method / architecture (explicit)
- **Network**: fully-connected MLP with **two hidden layers of four units each** and one output unit. Hidden units use hyperbolic-tangent activation; output unit uses logistic activation. Trained by **backpropagation with automatic regularisation based on Bayesian interpolation** (supervised; label 1 = true coincidence, 0 = random coincidence). Regularised error function E = αE_w + βE_S with optimisable α, β. Full connection-weight tables are published (Tables III–VI), e.g. input→layer-1 weights N{1,1} = (0.5608412, −0.4691223, −0.5127075, −3.0877335); layer-1→layer-2 row N{2,1} = (0.5874242, 0.9385289, 0.7494704, −0.4199640); layer-2→output N{3,1} = (2.2562022, −1.5716090, 0.9938196, −3.2575340).
- **Four inputs per candidate pair**: temporal difference between the two events (Δt), sum of their energies (E1+E2), distance between detection rings (Δz), and angular distance between sectors (angle). Inputs normalised using training-set statistics.
- **Sorting policy**: instead of a fixed coincidence time window (TCW), the ANN takes all singles within a **macro-window of 1 µs**, computes **all possible pairs** (for a multiple of n > 2 detections, up to n(n−1)/2 candidate coincidences), classifies each, and applies a tunable output threshold. A prior-knowledge rule rejects pairs separated by more than 1 µs as non-coincident. An alternative "multiples" policy keeps only the highest-rated coincidence per detection event, which removes the possibility of 100% efficiency but preserves the lower-RF property.
- Consequence: unlike the conventional sorter (which discards all multiples), the ANN can achieve arbitrarily high efficiency by lowering the threshold, at the cost of monotonically increasing random fraction; there is no TCW-optimum curve.

### Simulation setup
- Small-animal PET scanner modelled by Monte Carlo: **8 axial rings × 20 modules**, each module a **4×1 matrix of 2×2×8 mm³ LSO crystals** read out individually; inner diameter **80 mm**, axial length **19.5 mm**; energy resolution **15% at 511 keV**, time resolution **10 ns**; energy window **400–750 keV**; singles list-mode output (energy, timestamp, crystal ID). **Dead time was not simulated**; no scatter or attenuation was simulated (to isolate the randoms effect); no axial shielding.
- Phantoms: point-like, line-like, mouse-like, rat-like and an image-quality (IQ) phantom with two cavities (activity-concentration ratio 4:1:0). Activities **0.2, 1 and 5 mCi (7.4, 37, 185 MBq)**; IQ phantom at 1 mCi total. Training used the rat phantom at 1 mCi (random-rich, full FOV coverage). Acquisition times set so statistical error of figures of merit < 1%.
- Reference context cited: randoms fraction (RF) in real PET applications ranges **5%–60%** depending on scanner/study/dynamics.

### Quantitative results
- **Random-fraction reduction at matched efficiency (IQ phantom, 1 mCi, standard 20 ns TCW)**: coincidences — reals 12.3×10⁶ and trues 11.5×10⁶ identical for both sorters; randoms **25.6×10⁶ (conventional) → 13.0×10⁶ (ANN)**; prompts 37.1×10⁶ → 24.5×10⁶; efficiency E = 94% for both; **RF 69% → 53%** (≈16 percentage points absolute, ≈49% relative reduction of randoms).
- **Image quality at matched efficiency**: spill-over ratio (SOR) **65% (conventional) → 60% (ANN)**, ideal sorter 18%; contrast-recovery coefficient **CRC 0.72 (conventional) → 0.79 (ANN)**, with CRC error vs random-free reference **22.6% → 14.8%**, while noise error was 7.7% → 9.1% (ANN slightly worse on noise metric although its absolute noise was lower than conventional and higher than ideal). ANN gave higher CRC and lower noise than the conventional sorter across 300 iterations (measurements every 10 iterations).
- **Activity dependence**: at low activity (0.2 mCi) RF outputs of both methods were comparable; at moderate/high activity (1 and 5 mCi) the ANN outperformed the conventional sorter; at 5 mCi both still produced substantial randoms (~80% RF at 5 mCi, ~45% at 1 mCi). For the centred point-like phantom (good geometric coverage, trues dominant) both sorters performed similarly. When TCW was smaller than optimal, ANN improved efficiency by about 10% for all phantoms except the point-like one. Without extra TCW tuning at high activities, the ANN reduced RF by more than 10%.
- **Delayed-window (DW) randoms estimation combined with the ANN sorter**: DW estimate ratio R_DW/A_RF was 1.14, 1.11, 1.08, 1.07, 1.05, 1.04, 1.04, 1.03, 1.04, 1.00 for thresholds ε = 0.1…1.0 — i.e., DW overestimates by ≤14% and converges to 1.00 at ε=1, described by the authors as "very promising". DW is sorter-independent, unlike singles-rate (SR) estimation which is strongly coupled to sorter details.
- Better energy/time resolution (re-run with improved ΔE, Δt) left results qualitatively unchanged, with both sorters showing lower RF at given efficiency.
- The authors deliberately did not report NECR because it is scanner-specific and requires a validated randoms-estimation method.

### Limitations stated
- Monte-Carlo only; no measured data, no patient study.
- Dead time, scatter and attenuation were not simulated; absence of shielding exaggerates random-rich conditions.
- Supervised training needs ground-truth true/random labels, i.e., simulation-derived training data for each scanner geometry.
- Threshold must be preselected from simulations; at very high efficiencies the RF remains too high to be useful; multiples-handling policy needs further investigation.

## NAMES MENTIONED
- Learned Primal Dual (LPD)
- FastPET
- BP-Net
- LM-DIPRecon
- LM-DRAMA
- MoDL (model-based deep learning)
- MLEM / OS ML-EM
- Delayed-window (DW) randoms estimation
- Singles-rate (SR) randoms estimation
- Noise equivalent count rate (NECR)
- GeoPET-style Monte Carlo small-animal scanner model

## KEY FACTS
- Oliver/Fuster-Garcia/Rafecas (ICIA, UPV / CSIC): supervised MLP coincidence sorter replaces the fixed coincidence time window for random-coincidence rejection at PET acquisition stage.
- Architecture: 4 inputs → 2 hidden layers × 4 tanh units → 1 logistic output; trained by Bayesian-interpolation-regularised backpropagation; full weight matrices published.
- Four input features: Δt between events, E1+E2 summed energy, Δz ring distance, angular sector distance.
- Macro-window of 1 µs with all-pair enumeration; a multiple of n detections yields up to n(n−1)/2 candidate coincidences; threshold controls efficiency vs random fraction.
- Simulated scanner: 8 rings × 20 modules of 4×1 LSO crystals 2×2×8 mm³, 80 mm diameter, 19.5 mm axial FOV, 15% energy resolution at 511 keV, 10 ns timing, 400–750 keV window; dead time, scatter and attenuation NOT simulated.
- At matched efficiency 94% (IQ phantom, 1 mCi, 20 ns TCW): randoms 25.6×10⁶ → 13.0×10⁶, prompts 37.1×10⁶ → 24.5×10⁶, RF 69% → 53%.
- Image-quality gains at matched efficiency: SOR 65% → 60%, CRC 0.72 → 0.79, CRC error 22.6% → 14.8%; ideal-sorter SOR floor 18%.
- Activity dependence: ANN advantage vanishes at 0.2 mCi and for the point-like phantom; RF ~45% at 1 mCi and ~80% at 5 mCi for both sorters.
- Efficiency improvement ~10% when TCW suboptimal; without TCW retuning ANN reduces RF by more than 10%.
- Delayed-window randoms estimation compatible with the ANN sorter: R_DW/A_NN ratio 1.14 at ε=0.1 falling to 1.00 at ε=1.
- Typical clinical/preclinical randoms fraction range quoted: 5%–60%.
- Limitation: simulation-only evidence, requires labelled training data per scanner, threshold chosen from simulations, no NECR analysis.

## Summary
Supervised 4-2x4-1 ANN coincidence sorter on singles list-mode data cut the randoms fraction from 69% to 53% at matched 94% efficiency (simulated small-animal LSO scanner, 1 mCi IQ phantom), improving CRC 0.72→0.79 and spill-over ratio 65%→60%.

## Sources
- [primary] https://digital.csic.es/bitstream/10261/412617/1/XarNeu_FinalVersion.pdf
