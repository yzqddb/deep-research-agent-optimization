# Stacked 3D CNN for benign/malignant pulmonary nodule classification on FDG-PET (AUC 0.8385)

## Metadata
- **Note ID**: `daa206`
- **Task ID**: `T5`
- **Tags**: `lesion_classification`, `pulmonary_nodule`, `benign_malignant`, `3D_CNN`, `ResNet-50`, `AUC`, `FDG-PET`
- **Quality Score**: 80/100
- **Created**: 2026-11-26T03:20:52

## Content
## Content
**Study**: "Classification of Pulmonary Nodules in 2-[18F]FDG PET/CT Images with a 3D Convolutional Neural Network," *Nuclear Medicine and Molecular Imaging* (Springer, link.springer.com/article/10.1007/s13139-023-00821-6), published online 2023 (issue 2024).

**Objective**: Differentiate benign from malignant indeterminate solid pulmonary nodules using PET images alone as deep-learning input — described by authors as the **first study building a DL model for classification of indeterminate solid pulmonary nodules using PET images as inputs**.

**Architectures compared** (trained from random initialisation on original and augmented datasets):
- **Stacked 3D CNN** (Alexnet-inspired; final chosen model): 4 × 3D convolutional layers + 3 × 3D max-pooling layers alternately stacked, then 3 fully connected layers (32, 16, 1 units); first conv layer 8 filters doubling per layer; kernel 3×3×3, stride 1, no padding; pooling 2×2×2 stride 2; Leaky ReLU α=0.3; L2 regularisation.
- **VGG-like** 3D network: 10 layers, factorised 3×3×3 convolutions replacing 5×5×5/7×7×7, overlapping max-pooling 3×3×3 stride 2.
- **Inception-v2-like** 3D network: 4 standard inception modules + 2 reduction modules, 1×1×1 convolutions, global average pooling.
- **Transfer learning**: ImageNet pre-trained **ResNet-50** as feature extractor (only up to conv3_block1_out used, few top layers fine-tuned at very low LR); 2D input = 3 central slices (19, 20, 21) of the PET volume as channels; dropout on FC layers.

**Cohort / imaging**: 113 participants retrospectively selected, one nodule each. PET/CT skull base–mid-thigh ~60 min post-injection on three scanners (GE Discovery IQ 4R, GE Discovery LS/4, Siemens Biograph 6); OSEM reconstruction, low-dose CT attenuation correction. Reference standard: histopathology/cytopathology (62.8% of cases) or CT follow-up (≥2 years in 85% of patients); differential verification to avoid incorporation bias. Split: 5 random sets, held-out test set (23 images), 4-fold cross-validation for model selection.

**Quantitative results (test set)**:
- Final Stacked 3D CNN: **AUC 0.8385 (95% CI 0.6455–1.0000)**.
- At threshold 0.3149 (min sensitivity 95% on CV, maximise specificity): **sensitivity 80.00%, specificity 69.23% (also reported 73.91%), accuracy 73.91%**.
- At Youden-optimal threshold 0.5039: **sensitivity 40.0%, specificity 100.0%, accuracy 73.9%**.
- vs **SUVmax**: AUC 0.8385 vs 0.8038 — higher but difference NOT statistically significant (underpowered test set).
- Transfer learning (ResNet-50) and data augmentation both gave LOWER cross-validation AUC than random-init models trained on original data.
- Interpretability via Grad-CAM heatmaps; false negatives corresponded to slight/absent FDG uptake.

**Related benchmark cited within paper**: Yong Han et al. — VGG-16 pre-trained 2D CNN + classical ML on **1419 PET/CT fusion images** for histological subtype of pulmonary lesions in diagnosed lung cancer: **AUC 0.903** (malignant-only cohort, CT also used).

**Deployment status**: Single-centre retrospective research prototype; small test set (23 images) explicitly acknowledged as limiting statistical power. Not deployed.

## NAMES MENTIONED
Stacked 3D CNN
Alexnet
VGG-like (VGG-16)
Inception-v2
ResNet-50
Grad-CAM
ImageNet
LIDC-IDRI / LIDC
ANODE09
TIME
ELCAP
LISS
2-[18F]FDG PET/CT
GE Discovery IQ 4R
GE Discovery LS/4
Siemens Biograph 6
OSEM
Yong Han et al. (VGG-16 histological subtype)

## KEY FACTS
- A Stacked 3D CNN classified benign versus malignant pulmonary nodules from 2-[18F]FDG PET images alone, reaching test-set AUC 0.8385 (95% CI 0.6455–1.0000).
- At a sensitivity-optimised threshold of 0.3149 the model achieved sensitivity 80.00%, specificity 69.23% and accuracy 73.91%.
- At the Youden-optimal threshold of 0.5039 the model achieved sensitivity 40.0%, specificity 100.0% and accuracy 73.9%.
- The CNN AUC of 0.8385 exceeded SUVmax AUC of 0.8038 but the difference was not statistically significant because the test set had only 23 images.
- The retrospective cohort comprised 113 participants with one nodule each, imaged on GE Discovery IQ 4R, GE Discovery LS/4 and Siemens Biograph 6 scanners.
- Reference standard was histopathology or cytopathology in 62.8% of cases, with CT follow-up of at least 2 years in 85% of the remaining patients.
- Architectures compared were a Stacked 3D CNN (Alexnet-inspired), a VGG-like 3D network, an Inception-v2-like 3D network, and ImageNet-pre-trained ResNet-50 transfer learning.
- Transfer learning with ResNet-50 and data augmentation both reduced cross-validation performance relative to randomly initialised 3D CNNs.
- Grad-CAM was used for visual explanation; false negatives showed slight or absent FDG uptake.
- A cited comparator (Yong Han et al.) reached AUC 0.903 with a pre-trained VGG-16 on 1419 PET/CT images for histological subtype classification of already-malignant lesions.
- This is a single-centre retrospective research prototype, not a clinically deployed system.

## Summary
A Stacked 3D CNN on FDG-PET alone differentiated benign from malignant pulmonary nodules with AUC 0.8385, sensitivity 80%, specificity 69%, modestly exceeding SUVmax without statistical significance.

## Sources
- [primary] https://link.springer.com/article/10.1007/s13139-023-00821-6
