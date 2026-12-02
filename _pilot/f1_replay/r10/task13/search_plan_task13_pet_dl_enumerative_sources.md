# Search Plan — Task 13 (continued): Independent enumerative/overview sources mapping AI/DL across the PET workflow

## Objective
Locate independent, pre-2024-cut-off enumerative/overview sources (peer-reviewed reviews, systematic
reviews, official technical papers, registry-style comparative tables) that map AI/DL applications across
the full PET imaging workflow and clinical PET tasks, in order to extend a seed coverage list with
source-exact method/task names, bibliographic details, dates and effect figures.

## Seed coverage names that must be mapped verbatim
event positioning; signal/noise suppression incl. TOF; scatter correction; data-driven & model-driven
reconstruction; supervised/unsupervised restoration; respiratory/cardiac motion correction; segmentation;
lesion detection/classification; MTV/TMTV; radiotherapy GTV; dosimetry; radiomics/radiogenomics.

## Hard constraints
- STRICT CUTOFF: early 2024. Post-cutoff items flagged as corroborative nomenclature only.
- ABSOLUTELY PROHIBITED: Artesani et al., "Empowering PET: harnessing deep learning for improved clinical
  insight" (Clin Cancer J / SpringerOpen). Excluded URLs: eurradiolexp.springeropen.com/articles/10.1186/
  s41747-023-00413-1; pubmed 38321340; PMC10847083; ResearchGate 378034389. Exclude domain springeropen.com.
- Prefer official docs/standards/papers > first-party announcements > secondary blogs.

## Sub-problems
1. Workflow-side taxonomy sources (detector/event positioning, DOI, TOF, randoms, scatter, attenuation,
   reconstruction, denoising/restoration, motion correction). → largely DONE (Proc. IEEE Gong 2020; BJR
   Reader&Pan; Hashimoto RRT; Lamare Quo Vadis).
2. Clinical-task sources: segmentation, lesion detection/classification, MTV/TMTV, radiotherapy GTV,
   internal dosimetry, radiomics/radiogenomics. → PARTIAL (JNM HNC DL GTV; Currie&Rohren theranostics
   [post-cutoff]; RECOMIA tMTV [post-cutoff]).
3. Gaps to close this round:
   - Pre-2024 internal/personalised **dosimetry** AI review or enumerative source.
   - Pre-2024 **radiomics / radiogenomics** PET enumerative review (feature classes + gene/predictions).
   - Pre-2024 **lesion detection / classification** enumerative review (AI in FDG PET interpretation).
   - Pre-2024 **whole-body / total-body PET** AI overview (newly surfaced categories).
   - Explicit **cardiac motion correction** enumeration (seeds mention cardiac; Lamare is mostly respiratory).
   - Newly surfaced categories beyond seeds (e.g. attenuation correction with DL, partial-volume
     correction, quantification harmonisation, traciomer/"virtual contrast", synthesis/PET-from-MR,
   low-dose/fast acquisition, quality control, scanner design, radionuclide identification).

## Acceptance criteria
- >=1 credible independent enumerative source per seed category with exact names + bibliographic detail + date.
- List of newly surfaced categories not in the seed set, each with citation.
- All post-cutoff items explicitly flagged.

## Status
Round 2 in progress → Round 3 (gap closing) → Round 4 (verification/synthesis).
