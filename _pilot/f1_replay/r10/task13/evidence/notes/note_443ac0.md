# Fourfold reduced-count whole-body PET + DL enhancement: lesion sens 0.94/spec 0.98, noninferior DIQ (Chaudhari npj Digit Med 2021)

## Metadata
- **Note ID**: `443ac0`
- **Task ID**: `T5`
- **Tags**: `lesion_detection`, `low_count_PET`, `deep_learning_reconstruction`, `Subtle_Medical`, `multicentre`, `external_validation`, `SUV_quantification`, `dose_reduction`
- **Quality Score**: 86/100
- **Created**: 2026-11-26T03:25:11

## Content
**Study:** Chaudhari AS, Mittra E, Davidzon GA, et al. "Low-count whole-body PET with deep learning in a multicenter and externally validated study." npj Digital Medicine 2021;4:127. DOI 10.1038/s41746-021-00497-2.

**Objective:** Determine whether a deep-learning image-quality enhancement algorithm applied to **fourfold reduced-count whole-body FDG-PET** preserves diagnostic image quality (DIQ), SUV quantification and lesion detection in a realistic multicentre, multivendor, multi-reader oncology setting — i.e., enable dose or exam-duration reduction. Context: whole-body PET/CT can require upward of **30 min of table time**.

**Method — exact named architecture / product:**
- Deep-learning low-count enhancement developed at Stanford (coinventors' patent "Dose Reduction For Medical Imaging Using Deep Convolutional Neural Networks", PCT/US2018/029103, WO/2018/200493; inventors Greg Zaharchuk, John M. Pauly, Enhao Gong).
- Underlying CNN lineage referenced includes U-Net (Ronneberger et al., MICCAI 2015) and residual encoder-decoder CNNs (Chen H et al., IEEE TMI 2017;36:2524-35); 3D conditional GANs (Wang Y et al., Neuroimage 2018;174:550-62).
- Commercially associated entity: **Subtle Medical** (multiple authors are employees/shareholders/cofounders; Stanford-Subtle consulting relationship).
- Design: standard-count scans retrospectively thinned to one-quarter counts, enhanced by the DL algorithm, then compared with standard scans by blinded readers across multiple institutions and scanner vendors; repeated reads for repeatability; Cohen's kappa for interscan vs intra-/inter-reader agreement.

**Quantitative results (explicitly reported):**
- Noninferiority achieved: low-count-enhanced scans noninferior to standard scans in **DIQ (p < 0.05)** and **overall diagnostic confidence (p < 0.001)**, independent of underlying PET scanner.
- Patient-level lesion detection: **sensitivity 0.94 (0.83-0.99)**, **specificity 0.98 (0.95-0.99)** versus lesions depicted on standard scans.
- Agreement: **interscan kappa 0.85**, comparable to **intrareader kappa 0.88** and pairwise **inter-reader agreement maximum 0.72** — i.e., interscan variation in lesion depiction was lower than intra- and interreader variation.
- Repeatability: no significant differences in total and organwise number of hypermetabolic lesions detected between repeated reads pooled across all readers (**lowest p-value = 0.48**).
- SUV quantification comparable in reference regions and lesions (**lowest p-value = 0.59**), high correlation (**lowest concordance correlation coefficient CCC = 0.94**).
- Error analysis: **eight instances of false positives or false negatives across 50 patients and six tissue types** as assessed by the readers.

**Interpretation:** Deep learning can restore diagnostic image quality and maintain SUV accuracy for fourfold reduced-count whole-body PET, generalising to an external validation set of clinical patients from multiple institutions and scanner types; may enable dose or exam-duration reduction, increasing safety and lowering cost.

**Limitations stated:** Retrospective count-thinning rather than truly acquired low-dose scans; competing financial interests (Subtle Medical shareholders/employees) create potential bias; the authors note prior CNN studies were not deployed in realistic clinical settings and lacked robust cross-vendor SUV validation; lesion detection assessed at clinically relevant threshold of one lesion per patient (0 vs 1+).

## KEY FACTS
- Study: Chaudhari et al., npj Digital Medicine 2021;4:127, DOI 10.1038/s41746-021-00497-2.
- Intervention: deep-learning image-quality enhancement of fourfold reduced-count whole-body 18F-FDG PET (multicentre, multivendor, blinded multiple readers).
- Patient-level lesion detection sensitivity 0.94 (95% CI 0.83-0.99); specificity 0.98 (0.95-0.99).
- Noninferior to standard scans for diagnostic image quality (p < 0.05) and overall diagnostic confidence (p < 0.001).
- Interscan kappa 0.85 vs intrareader 0.88 and inter-reader maximum 0.72.
- Repeatability: no significant difference in total/organwise hypermetabolic lesion counts between repeated reads (lowest p = 0.48).
- SUV quantification: lowest p-value 0.59; lowest CCC 0.94.
- Eight false-positive/false-negative instances across 50 patients and six tissue types.
- Patent: "Dose Reduction For Medical Imaging Using Deep Convolutional Neural Networks" PCT/US2018/029103 (WO/2018/200493), Stanford (Zaharchuk, Pauly, Gong).
- Industry link: Subtle Medical; retrospective count-thinning design limitation; whole-body PET/CT table time can exceed 30 min.

## Summary
Deep-learning enhancement of fourfold reduced-count whole-body FDG-PET was noninferior to standard scans with patient-level lesion detection sensitivity 0.94 / specificity 0.98 and CCC >= 0.94 for SUV, across multiple centres and scanners.

## Sources
- [primary] https://www.nature.com/articles/s41746-021-00497-2 (published: 2021)
- [primary] https://doi.org/10.1038/s41746-021-00497-2
