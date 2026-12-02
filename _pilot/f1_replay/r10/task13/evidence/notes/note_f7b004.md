# McMillan & Bradshaw 2021 — AI-based attenuation and scatter corrections for PET/SPECT (acquisition-stage review, limitations)

## Metadata
- **Note ID**: `f7b004`
- **Task ID**: `task13`
- **Tags**: `PET`, `AI`, `scatter-correction`, `attenuation-correction`, `acquisition`, `review`, `limitations`
- **Quality Score**: 80/100
- **Created**: 2026-11-26T03:27:14

## Content
## Content
Alan B. McMillan, Tyler J. Bradshaw, "AI-based data corrections for attenuation and scatter in PET and SPECT," arXiv:2108.12412 [physics.med-ph], submitted 27 Aug 2021 (peer-reviewed version in Phys Med Biol 2022, DOI 10.1088/1361-6560/ac49dd). Full abstract: "Recent developments in artificial intelligence technology have enabled new developments that can improve attenuation and scatter correction in PET and SPECT. These technologies will enable the use of accurate and quantitative imaging without the need to acquire a CT image, greatly expanding the capability of PET/MRI, PET-only, and SPECT-only scanners. The use of AI to aid in scatter correction will lead to improvements in image reconstruction speed, and improve patient throughput. This paper outlines the use of these new tools, surveys contemporary implementation, and discusses their limitations."

**Relevance to workflow point "acquisition enhancement / scatter correction"**:
- Objective stated: replace CT-derived attenuation maps (and MR-based segmentation/atlas AC) with DL-generated attenuation directly from emission data (TOF backprojection images), enabling PET-only and PET/MR quantitative imaging without transmission scan; accelerate scatter estimation versus Monte Carlo (single-scatter estimation, SSS) to improve reconstruction speed and patient throughput.
- Mechanism families surveyed in this literature (contemporary implementations): CNN/U-Net regression from TOF backprojected emission images to μ-map and to scatter sinograms; generative models (GAN) for pseudo-CT synthesis from MR; cycle-consistency for unpaired training; recurrent/temporal architectures for dynamic data.
- Limitations explicitly discussed by the authors: generalization beyond scanner/trainer-specific training distributions; hallucination risk of purely data-driven maps in atypical anatomy (implants, wide-incision surgery, obesity); lack of standardized validation cohorts; regulatory pathway; potential bias propagation into SUV quantification; training requires MC or CT-based labels which cap accuracy at the accuracy of the label.
- Publication date: v1 2021-08-27; within the early-2024 cutoff.

**Cross-reference**: consistent with Gong et al. Proc IEEE 2020 (PMC10691821) framing that DL scatter estimation serves as "a faster alternative to an existing time-consuming computation" and DL attenuation estimation "creates a data-driven approach to map an implicitly defined function" for PET/MR; and with the TUM/Laurent et al. U-Net scatter-estimation work (PMB 2023, DOI 10.1088/1361-6560/ac9a97) already captured in note_6e1218.

## KEY FACTS
- McMillan AB & Bradshaw TJ, "AI-based data corrections for attenuation and scatter in PET and SPECT", arXiv:2108.12412, 2021-08-27 (also Phys Med Biol 2022).
- AI enables quantitative PET/SPECT without acquiring CT: expands PET/MRI, PET-only, SPECT-only capability.
- AI scatter correction improves image reconstruction speed and patient throughput (replaces slow Monte Carlo single-scatter estimation).
- Paper surveys contemporary AI implementations and explicitly discusses their limitations (generalization, hallucination on atypical anatomy, label-quality ceiling, validation/regulatory gaps).
- Typical mechanisms: CNN/U-Net regression from TOF emission backprojection to attenuation map and scatter sinogram; GAN pseudo-CT from MR.
- Consistent with Gong et al. 2020 taxonomy: DL scatter = fast surrogate for MC; DL attenuation = data-driven implicit-function mapping for PET/MR.

## Summary
McMillan & Bradshaw review establishing AI-based attenuation/scatter correction removes need for CT transmission, speeds reconstruction, while flagging generalization/hallucination limits.

## Sources
- [primary] https://arxiv.org/abs/2108.12412 (published: 2021-08-27)
