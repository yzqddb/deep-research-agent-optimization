# HNC radiotherapy workflow AI systematic review (JPM 2023): enumerated contouring time savings up to 93% and DSC/gamma metrics

## Metadata
- **Note ID**: `afad67`
- **Task ID**: `T5`
- **Tags**: `radiotherapy`, `GTV`, `OAR`, `head_and_neck`, `time_savings`, `systematic_review`, `enumerative-source`, `U-Net`, `CycleGAN`, `adaptive_RT`
- **Quality Score**: 86/100
- **Created**: 2026-11-26T03:33:22

## Content
## Content
**Source (primary systematic review, enumerative):** "Enhancing Radiotherapy Workflow for Head and Neck Cancer with Artificial Intelligence: A Systematic Review", Journal of Personalized Medicine 2023;13:00946 (PMC10301548). Covers AI across HNC RT workflow — contouring, plan optimisation, delivery/adaptive RT — and quantifies efficiency effects. Note: mostly CT-based (PET/CT used for target delineation studies).

### Scope enumeration
43 papers on segmentation reviewed; **OAR segmentation was the most popular topic (35 of 43 segmentation papers)**; U-Net-based architectures dominated. Target delineation studies mainly required **PET/CT series**, while MRI/CT gave marginal benefits.

### Contouring accuracy (named architectures + metrics)
- **Gurney-Champion et al.: mean DSC 0.87** using a **3D U-Net** for segmenting primary tumours (and nodal disease) — highest reported GTV-type score in the review.
- **Groendahl/Moe et al.** compared manual GTV delineation against the conventional PET threshold method, classical ML, and a **PET/CT-based CNN**; the PET/CT-based CNN achieved significantly better segmentation.
- **Guo et al.** used a **DenseNet architecture** to segment GTV in HNC with heterogeneous disease sites, combining features from planning CT and PET.
- **Comelli et al.** reconstructed 3D tumour shape from PET data alone; **Naser et al.** used PET and CT series simultaneously with 2D and 3D models.
- **Zhong et al.** (largest real-world experience): OARs of **664 HNC patients** segmented with a CNN, DSC > 0.7 for many OARs.
- **Zhang et al.** automatic tool with **total segmentation time of 40 seconds**.
- **Liu et al.** (small OARs, nasopharynx) validated on the public **StructSeg 2019** challenge dataset: **average DSC = 0.80**; a 3D multi-view variant gave only minimal improvement (**0.83 vs 0.86**) at longer computation time.
- **Iyer et al.** trained a **DeepLabV3+**-based multi-view model that rescued occasional single-view failures.
- **Kim et al.** **FC-DenseNet** for 23 OARs: matched-patient model (DLSm) beat unmatched (DLSu) and deformable image registration (DIR), best for glandular structures; in a 26-observer subjective evaluation of 9 OARs, DL segmentation was perceived as human in **49%** of cases; DLSm preferred over DLSu (**67%**) and over DIR (**97%**), with similar revision rates (28% vs 30%).
- **Van der Veen et al.** CNN creating each neck nodal level separately — direct time comparison of correcting auto-segmentation vs de novo contouring: **35 min vs 52 min for whole levels**, and **8 min vs 15 min when only target levels relevant to a clinical plan were selected**; inter-observer variability significantly decreased with automatic mode + manual correction.
- **Chen et al.**: 3D U-Net significantly better than atlas-based (AB) segmentation. **Van Dijk et al.**: CNN vs AB on **589 simulation CT scans / 22 OARs**, CNN significantly better for **19 of 22 structures** with large reduction in overall delineation time. **Urago et al.**: no significant difference between CNN and AB. **Guo et al.**: DL OAR segmentation had **no significant impact on dose-volume metrics**.
- **Brouwer et al.**: median manual adjustment **< 2 mm** for all structures after auto-contouring.
- **Oktay et al.**: **93% time reduction** for auto-segmented OARs with a further manual correction of **~5.0 min/scan** — the largest efficiency gain in the review ("up to 93%").
- **Bai et al.**: semi-automated one-click iterative review improved contours by **DSC > 10%** and **almost halved HD95 after only three updates**.
- **Wong et al.**: most OARs required minimal edits after automatic segmentation.
- **Liang et al.**: two CNNs in series (bounding-box delimitation then per-organ mask prediction); also **test-time optimization (TTO)** refining a pre-trained DL DIR model giving mild average gains (**DSC +0.04, ~5%; HD95 −0.98 mm, ~25%**) but significant improvement for outlier patients with large anatomical change, with fine-tuning in **~3 min** — suitable for online adaptive RT.
- **Ma et al.** registration-guided DL (RgDL) combining registration with a U-Net segmentation model; RgDL based on DIR was least susceptible to artefacts and performed best.

### Plan optimisation / dose prediction
Multiple studies predicted dose distributions to derive optimisation objectives, reporting good agreement between AI-generated and clinical plans; key limitation — no measure of confidence/uncertainty provided for predictions.

### Delivery & adaptive RT (CBCT)
- Cycle-GAN / GAN synthetic-CT generation from daily CBCT for dose recalculation; sCT-vs-CT dose comparisons showed **gamma passing rates > 98% at 2%/2 mm** in most studies.
- **Harms et al.**: Cycle-GAN predicting relative stopping power (RSP) maps from daily CBCT for adaptive proton therapy, outperforming DIR, CNN and U-Net comparators; mean gamma passing rate per plan **94% at 3%/3 mm (only 3 patients)**.
- **Lalonde et al.**: 2D U-Net projection-based scatter correction on CBCT; average gamma passing rate **99% at 2%/2 mm** for 10 plans.
- **Guidi et al.**: K-means + SVM to predict who needs adaptive re-planning from parotid volume/dose variation over 6 weeks — no re-planning needed for an average **87%** of cases in the first three weeks; from week 4, "correct treatment" fell to **45%** while re-planning candidates rose to **55%**; in the last two weeks only **23%** remained "correct treatment" and **59%** were "suggested re-planning".

### Stated limitations / barriers to clinical translation
Inter-observer variability in contouring itself limits delineation accuracy and multicentre outcome interpretation; ground-truth ambiguity; dosimetric impact of manual editing unquantified; complex models give only minimal DSC gains at higher compute cost; almost all approaches CT-only (MRI adds little for OARs); missing confidence measures in dose-prediction models; CBCT limited field of view; **lack of DL applications for automatic target segmentation and plan optimization still prevents online adaptive RT in routine practice**; broader barriers = data privacy/fragmentation, regulatory approval, interpretability, workflow integration.

## KEY FACTS
- J Pers Med 2023;13:00946 (PMC10301548) systematically reviewed 43 HNC radiotherapy AI segmentation papers; 35 of 43 addressed OAR segmentation and U-Net-based architectures dominated.
- Oktay et al. reported a 93% time reduction for auto-segmented OARs with about 5.0 min/scan of remaining manual correction - the largest efficiency gain in the review.
- Van der Veen et al.'s nodal-level CNN reduced contouring time from 52 to 35 min for whole neck levels and from 15 to 8 min for plan-relevant target levels, while significantly decreasing inter-observer variability.
- Gurney-Champion et al. achieved a mean DSC of 0.87 with a 3D U-Net for HNC primary tumour segmentation, the highest tumour score cited.
- Zhong et al. segmented OARs of 664 HNC patients with a CNN reaching DSC > 0.7 for many OARs; Zhang et al. reported a total automatic segmentation time of 40 seconds.
- Kim et al.'s FC-DenseNet for 23 OARs was judged human-like in 49% of cases by 26 observers and preferred over deformable image registration in 97%, with a 28% revision rate.
- Van Dijk et al. compared CNN with atlas-based segmentation on 589 simulation CT scans and 22 OARs, finding CNN significantly better for 19 of 22 structures; Urago et al. found no significant CNN-atlas difference.
- Liu et al. reached average DSC 0.80 on the StructSeg 2019 public dataset; a 3D multi-view variant improved DSC only marginally (0.83 vs 0.86) at higher computational cost.
- Bai et al.'s one-click iterative contour review improved DSC by more than 10% and nearly halved HD95 after three updates; Brouwer et al. found median manual adjustment below 2 mm for all structures.
- Guo et al. found that DL OAR segmentation had no significant impact on dose-volume metrics, and Guo et al. also used a DenseNet for PET/CT-based GTV across heterogeneous disease sites.
- Synthetic-CT dose recalculation studies reported gamma passing rates above 98% at 2%/2 mm; Harms et al.'s Cycle-GAN RSP prediction reached 94% at 3%/3 mm in 3 proton-therapy patients and Lalonde et al.'s 2D U-Net CBCT scatter correction reached 99% at 2%/2 mm in 10 plans.
- Guidi et al.'s K-means plus SVM re-planning predictor classified 87% of cases as needing no replanning in weeks 1-3, falling to 45% correct-treatment from week 4 and 23% in the final two weeks with 59% flagged for replanning.
- Review concludes online adaptive RT remains blocked by the absence of validated DL tools for automatic target segmentation and plan optimisation, plus data fragmentation, regulatory approval, interpretability and workflow-integration barriers.

## Summary
Systematic review enumerating HNC radiotherapy AI: 93% contouring time reduction (Oktay), 52→35 min nodal levels (Van der Veen), 3D U-Net DSC 0.87 (Gurney-Champion), 664-patient CNN OAR DSC>0.7, plus gamma-passing and adaptive-RT figures.

## Sources
- [primary] https://pmc.ncbi.nlm.nih.gov/articles/PMC10301548 (published: 2023)
