# Cervical cancer DL auto-segmentation (13 OARs + 3 CTVs): DSC 0.67-0.93, contouring 82→51 min, inter-physician DSC 0.76→0.82

## Metadata
- **Note ID**: `571c0e`
- **Task ID**: `T5`
- **Tags**: `radiotherapy`, `GTV`, `CTV`, `OAR`, `auto-segmentation`, `cervical_cancer`, `time_savings`, `interobserver_variability`, `Dice`
- **Quality Score**: 82/100
- **Created**: 2026-11-26T03:32:32

## Content
## Content
**Study:** "Comprehensive clinical evaluation of deep learning-based auto-segmentation for radiotherapy in patients with cervical cancer", Frontiers in Oncology 2023, DOI 10.3389/fonc.2023.1119008 (primary; radiotherapy planning application, RT planning CT rather than PET but directly relevant to AI target-volume delineation workflow and efficiency claims).

### Objective
Train a DL auto-segmentation model for organs-at-risk (OAR) and clinical target volumes (CTV) in cervical cancer radiotherapy and evaluate it not only geometrically but with comprehensive clinical endpoints (Turing test, inter-physician heterogeneity, contouring time, physician satisfaction).

### Method / architecture
Deep learning auto-segmentation model covering **13 OARs and 3 CTVs** (CTV1, CTV2, CTV3), trained on abdominopelvic CT. **180 CT images total: 165 training / 15 validation.** Metrics: Dice similarity coefficient (DSC) and 95% Hausdorff distance (HD95). Additional arms: a Turing test, and radiation oncologists from **six different institutions** re-contouring an anonymised CT with vs without auto-segmentation.

### Results — geometry (auto vs manual ground truth)
- DSC > 0.80 for anorectum, bladder, spinal cord, cauda equina, right and left femoral heads, bowel bag, uterocervix, liver, left kidney, right kidney.
- Anorectum, bladder, spinal cord, cauda equina, right/left femoral heads: DSC between 0.80 and 0.90. Bowel bag, uterocervix, liver, left kidney, right kidney: DSC over 0.90.
- **Stomach DSC 0.67; duodenum DSC 0.73** (worst performers).
- **CTV1, CTV2, CTV3: DSC between 0.75 and 0.80.**
- HD95 < 10 mm for anorectum, bladder, uterocervix, spinal cord, cauda equina, liver, both kidneys, both femoral heads; HD95 > 10 mm for bowel bag, stomach, duodenum, CTV1, CTV2, CTV3.

### Results — clinical/efficiency endpoints
- When external physicians contoured WITHOUT auto-segmentation: overall mean DSC **0.76 (SD 0.07)**, mean HD95 **25.11 mm (SD 16.51)**. WITH auto-segmentation: mean DSC **0.82 (SD 0.03)**, mean HD95 **24.40 mm (SD 7.34)** — higher DSC, smaller HD and markedly reduced SD, i.e. reduced inter-physician heterogeneity.
- Cauda equina, stomach and spinal cord showed DSC < 0.60 without auto-segmentation; with auto-segmentation only the stomach remained < 0.60; stomach and spinal cord still had HD > 40 mm.
- Right/left kidney, liver and bladder DSC > 0.90 without auto-segmentation; with auto-segmentation right/left kidney, bowel bag, uterocervix, right/left femoral head, liver and bladder exceeded 0.90.
- **Median contouring time for all OAR/CTVs: 82 min (range 66–101) manually vs 51 min (range 31–78) with auto-segmentation — a reduction of ~30 min (≈38%).**
- Median overall physician satisfaction score **7/10**; no auto-segmented contour had large obvious errors; most participants favoured the auto-contouring system. All but one participant judged CTVs different from their own institution's convention while OARs were similar.

### Limitations (author-stated)
- Ground truth is disputable in RT auto-segmentation because contours vary between physicians and institutions; DSC/HD are poorly correlated with clinically meaningful endpoints, motivating multi-domain evaluation.
- Inter-physician heterogeneity analysis could not be statistically tested due to small sample (15 validation cases; single anonymised CT for the multi-institution reading task).
- Only traditional geometric indices (DSC, HD) were used; surface DSC and Added Path Length — better correlates of clinical acceptability/time savings — were not computable in commercial software.
- Stomach/duodenum underperform because of the CT superior limit and the difficulty of manually contouring small organs; kidney/liver DSC paradoxically fell with auto-segmentation, plausibly because physicians accepted already-accurate auto-contours without editing.
- Related cited works for context: Rhee et al. (2254 CT scans in model), Li et al. postoperative CTV/bladder/rectum/bowel bag/femoral head DSC 0.84–0.93.

## KEY FACTS
- Front Oncol 2023 (DOI 10.3389/fonc.2023.1119008) trained a DL auto-segmentation model for 13 OARs and 3 CTVs in cervical cancer radiotherapy using 180 abdominopelvic CT images (165 training, 15 validation).
- Auto-contours achieved DSC > 0.80 for anorectum, bladder, spinal cord, cauda equina, both femoral heads, bowel bag, uterocervix, liver and both kidneys; DSC 0.67 for stomach and 0.73 for duodenum; CTV1-3 DSC between 0.75 and 0.80.
- HD95 was below 10 mm for anorectum, bladder, uterocervix, spinal cord, cauda equina, liver, both kidneys and both femoral heads, and above 10 mm for bowel bag, stomach, duodenum and all three CTVs.
- Contouring by physicians from six institutions improved from mean DSC 0.76 (SD 0.07) without auto-segmentation to 0.82 (SD 0.03) with it, and mean HD95 from 25.11 mm (SD 16.51) to 24.40 mm (SD 7.34), demonstrating reduced inter-observer heterogeneity.
- Median contouring time for all OAR/CTVs dropped from 82 min (range 66-101) to 51 min (range 31-78) with auto-segmentation, about 30 minutes saved per case.
- Median physician satisfaction was 7 out of 10 in a Turing-test-style evaluation, with no large obvious errors in any auto-segmented contour.
- Author-declared limitations: disputable ground truth for target contours, poor correlation of DSC/HD with clinical endpoints, small validation sample preventing statistical testing of heterogeneity, and absence of surface-based metrics such as surface DSC and Added Path Length.

## Summary
DL auto-segmentation of 13 OARs + 3 CTVs in cervical cancer (180 CT, 165/15 split) reached DSC 0.75-0.93, raised inter-physician mean DSC from 0.76 to 0.82 with tighter SD, and cut median contouring time from 82 to 51 minutes.

## Sources
- [primary] https://www.frontiersin.org/journals/oncology/articles/10.3389/fonc.2023.1119008/full (published: 2023)
