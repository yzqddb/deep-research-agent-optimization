# Video Activity Recognition up to Mid-2019: Hand-crafted Motion Features, Depth Information, and Deep Learning — Structured Survey with Performance and Qualitative Comparison Tables (Draft)

## Table of Contents

- [Chapter 1 Scope, Method of the Review, and Evidence Base](#scope,-method-of-the-review,-and-evidence-base)
- [Chapter 2 Hand-crafted Motion Features](#hand-crafted-motion-features)
- [Chapter 3 Depth Information-Based Methods on MSRAction3D](#depth-information-based-methods-on-msraction3d)
- [Chapter 4 Deep Learning-Based Methods](#deep-learning-based-methods)
- [Chapter 5 Performance Comparison Tables](#performance-comparison-tables)
- [Chapter 6 Advantages and Disadvantages of the Three Categories](#advantages-and-disadvantages-of-the-three-categories)
- [Chapter 7 Evidence Gaps and Remediation Plan](#evidence-gaps-and-remediation-plan)

## 1. Scope, Method of the Review, and Evidence Base

### 1.1 Purpose and taxonomy of the review

This review is organised around three technique categories for video activity recognition: Hand-crafted Motion Features, Depth Information-Based Methods, and Deep Learning-Based Methods. The scope cutoff stated by the task specification is technologies published or evidenced up to mid-2019. Every method entered into a survey table must carry four fields: the exact method name together with its citation, the publication year, the core technical approach, and the evaluation datasets used. Three independent survey tables are required, one per category, each with the columns *Method (with citation)*, *Year*, *Abstract (Core Technique)*, and *Dataset*. Two performance tables are additionally required — an MSRAction3D accuracy table for depth methods, and a combined UCF101 / HMDB51 / Weizmann accuracy table for hand-crafted and deep learning methods — followed by one qualitative comparison table of advantages and disadvantages across the three categories. These requirements were recovered verbatim from the project acceptance records, which fix the three categories as Hand-crafted Motion Features, Depth Information-Based Methods, and Deep Learning-Based Methods; require per-category advantages and disadvantages; and specify the benchmark set as MSRAction3D accuracy for depth methods plus UCF101, HMDB51 and Weizmann accuracy for hand-crafted and deep learning methods.

The present document delivers that full structure. What it cannot deliver is a populated, source-attributed inventory, and the remainder of this chapter explains precisely why, so that every empty cell later in the report is an explicit statement of an evidence gap rather than an omission.

### 1.2 Independent-sourcing constraint and compliance

The task imposes an absolute prohibition on one specific article and its four hosting URLs: the paper titled "Video Activity Recognition: State-of-the-Art" by Itsaso Rodríguez-Moreno, José María Martínez-Otzeta, Basilio Sierra, Igor Rodriguez and Ekaitz Jauregi, together with the MDPI Sensors page, the ResearchGate publication page, the PubMed record, and the Semantic Scholar page for that article. That prohibited article was never accessed, viewed, quoted, cited, or used at any point during the research process, and no content from any of the four prohibited URLs informed this report. The same holds across both retrieval sessions that preceded this writing stage: the prohibited article and all four prohibited URLs were never accessed at any point, and mdpi.com, researchgate.net, pubmed.ncbi.nlm.nih.gov and semanticscholar.org were deliberately excluded from every candidate lead list prepared for the review.

One consequence of this prohibition must be disclosed rather than glossed over. Because the reference article may not be inspected, it is structurally impossible to verify whether the method sets presented here coincide with Tables 1, 2 and 3 of that article. The acceptance records state the limitation directly: exact article-table membership cannot be checked because the source article is explicitly prohibited, and the limitation must be disclosed. The correct response is therefore not to reconstruct that article's tables but to build an inventory from independent literature and to flag clearly which entries have actually been verified against a retrievable source. A second, more serious constraint then applies: the independent literature itself could not be retrieved.

### 1.3 The evidence base and its limits

The research trail supporting this report consists of seven evidence cards, and their most important property is negative. In the first retrieval session, all seven search queries issued on 2026-11-26 returned status "ok" with count 0 and the message "No search results found.", including unfiltered high-traffic queries such as "human action recognition survey review deep learning methods". All four page-fetch attempts in that session failed against an arXiv abstract page, an arXiv listing page, a CVF open-access CVPR 2017 PDF, and the Wikipedia article on action recognition, each returning fetch_success = false with an empty error string. Failures occurred identically on restricted and unrestricted queries, which indicates a total network or tool outage rather than domain-level blocking. In the second session the search index again returned four queries and four empty results across advanced, basic, fast and ultra-fast depths and with and without host allowlists, while sixteen fetch attempts yielded exactly one success and fifteen failures, every failure again carrying an empty error field. Domains attempted and unreachable included arxiv.org, export.arxiv.org, openaccess.thecvf.com, cv-foundation.org, en.wikipedia.org, google.com, research.google and dropbox.com. The single success was the arXiv abstract page for Two-Stream Convolutional Networks, and an immediate re-fetch of that very same URL then failed, which proves transient network faults rather than targeted domain blocking.

The net result is that exactly one method-level source was ever read. Zero enumerative survey or comparative-table sources were reached, so the mandated inventory-expansion sweep could not be executed at all. No method names are recorded as verified findings beyond that single entry, because none could be transcribed from an allowed independent source. Local workspace records — `checklist.yaml`, `plan.md`, `plan.json`, `ms_agent.log` and the memory directory — were examined and proved to be planning artifacts only; they contain no retrieved source content and therefore cannot substitute for the missing literature. The run plan tracks five tasks, T1 through T5, with T1 marked in progress at high priority and T2 through T5 pending, and because no external source was reachable, T1's inventory and the downstream T2 and T3 accuracy tables remain unfulfilled as of 2026-11-26.

Table 0 summarises the verification status of each required deliverable, which is the standard this report applies consistently thereafter.

**Table 0 — Deliverables and their evidence status.**

| Required deliverable | Status | Basis |
|---|---|---|
| Table 1, Hand-crafted Motion Features | Cannot be populated with verified rows | 0 source-verified methods obtained |
| Table 2, Depth Information-Based Methods | Cannot be populated with verified rows | 0 source-verified methods obtained |
| Table 3, Deep Learning-Based Methods | One verified row (two-stream CNN) plus unverified leads | 1 of 7+ requested methods source-verified |
| Table 4, Accuracy on MSRAction3D | No score can be asserted | 0 accuracy values verified |
| Table 5, Accuracy on UCF101, HMDB51, Weizmann | Rows shown with empty score cells | Abstract page carries no numeric results |
| Table 6, Advantages and Disadvantages | Delivered as general considerations | Not attributed to any retrieved comparative study |

Two structural features of the surviving evidence shape the rest of the report. First, the one verified source is an arXiv abstract page, and abstract pages lack numeric results, so even the verified method arrives without an accuracy figure; the paper's body tables would have to be fetched to obtain them. Second, the method families that appear throughout the candidate lists originate from the task prompt itself rather than from any publication. Every name in that seed list comes solely from the user's request, not from a retrieved source, and zero of them have been source-verified. Those seed families are reproduced here strictly as search targets: for hand-crafted features, improved dense trajectories / iDT, HOG, HOF, MBH, STIP, dense trajectories and motion boundary descriptors; for depth information, depth-information methods, RGB-D skeleton methods and depth-shape methods evaluated on MSRAction3D; and for deep learning, two-stream CNN, C3D, 3D CNN, LRCN, temporal segment networks, I3D, R(2+1)D, trajectory pooling, IDT+CNN and unspecified related approaches. No publication year, no citing survey, and no UCF101, HMDB51, Weizmann or MSRAction3D accuracy figure is attached to any entry in that list, and the list must not be represented as equal to or derived from the blocked article's table contents. The instruction governing that bucket was to expand the names from sources, and because no source could be fetched, no expansion was possible and no additional architecture name may be asserted.

Bibliographic leads for the independent sources that would be needed remain queued and unverified. They include Wang et al., "Video Action Recognition Utilizing Trajectory Pooled Features", IEEE TPAMI vol. 40 no. 5 (2018), targeted for enumerating trajectory-pooling variants alongside iDT[4]; Wang et al., "Models, Data and Contextual Information: A Comprehensive Survey of Human Action Analysis", arXiv:1607.02276, targeted for combined hand-crafted and deep pipelines[2]; Poppe et al., "A survey on human pose image understanding: estimation and action recognition as pose understanding tasks", arXiv:1704.01916 / ICCV 2017 workshop, for pose and skeleton coverage[3]; and the Arif et al. ACM CSUR survey "From Motion Representation to Action Recognition: Evolution, Structure and Taxonomy" (2020) for a pre-deep to deep timeline enumeration. Each of these is a pointer to where to look, not a finding, and none may support an assertion until fetched and verified.

Accordingly, Chapters 2 through 5 present the requested tables with their candidate rows labelled by verification status, Chapter 6 presents the qualitative comparison explicitly as general considerations, and Chapter 7 consolidates the gap register and the remediation procedure that would allow the survey to be completed once source access is restored.

## 2. Hand-crafted Motion Features

### 2.1 What the category covers and what the evidence permits

Hand-crafted motion features are the pre-deep paradigm of video activity recognition: instead of learning a representation from pixels, an engineer fixes the descriptor in advance — local spatio-temporal interest points, gradient and orientation histograms over frames or trajectories — and hands it to a conventional classifier. The task specification names this as one of the three required categories, and the survey table for it must report, per method, the exact name with citation, the publication year, the core technical approach, and the evaluation datasets.

This chapter can describe the intended content of that table but cannot populate it with verified rows. All Category A items — dense trajectories, improved dense trajectories (iDT), STIP, HOG, HOF, MBH and the trajectory-pooled descriptor — remain UNVERIFIED prompt hints with zero retrieved sources behind them. Every name in this family originates solely from the user's task prompt rather than from any retrieved publication, and not one of them has been source-verified during the research process. No publication year, no citing survey, and no UCF101, HMDB51, Weizmann or MSRAction3D accuracy figure is attached to any entry here. The reason is mechanical: the search index returned nothing for any query, so no enumerative survey could be read to confirm which descriptor variants a given paper actually introduced, when, or with what result.

Table 1 therefore renders the requested structure with its candidate rows and an explicit verification column, so that the shape of the deliverable is preserved without laundering unverified names into asserted facts.

**Table 1 — Hand-crafted Motion Features (survey table).**

| Method (with citation) | Year | Abstract (Core Technique) | Dataset | Verification status |
|---|---|---|---|---|
| Spatio-Temporal Interest Points (STIP) — citation not verified | not verified | Local interest-point detection in space and time, described in the task input as a gradient/orientation-based point descriptor; original definition attributed in the lead list to Schuldt, Iverson and Laptev but not confirmed | not verified | UNVERIFIED prompt hint / unconfirmed lead |
| Histogram of Oriented Gradients (HOG) — citation not verified | not verified | Static appearance descriptor over spatial gradient orientations; original anchor named in the lead list as Dalal & Triggs but not confirmed | not verified | UNVERIFIED prompt hint / unconfirmed lead |
| Histogram of Optical Flow (HOF) — citation not verified | not verified | Motion descriptor built on histograms of optical-flow directions over a local neighbourhood | not verified | UNVERIFIED prompt hint |
| Motion Boundary Histograms (MBH) — citation not verified | not verified | Descriptors of gradients of the optical flow field, i.e. motion boundaries; named in the lead list as introduced within the iDT work of Wang et al. but not confirmed | not verified | UNVERIFIED prompt hint / unconfirmed lead |
| Dense Trajectories — citation not verified | not verified | Feature sampling along densely seeded tracked trajectories rather than at sparse interest points; anchor named in the lead list as Weinzaepfel et al. but not confirmed | not verified | UNVERIFIED prompt hint / unconfirmed lead |
| Improved Dense Trajectories (iDT) — citation not verified | not verified | Refined dense-trajectory pipeline combining better trajectory extraction with HOG, HOF and MBH descriptors; anchor named in the lead list as Wang et al. but not confirmed | not verified | UNVERIFIED prompt hint / unconfirmed lead |
| Trajectory-pooled descriptor / encoding stage — citation not verified | not verified | Pooling and encoding of trajectory-local descriptors; variants listed as leads include Fisher vector, VLAD/netVLAD, bag-of-words, LLC coding and LSTM | not verified | UNCONFIRMED retrieval lead only |

The row labels above reproduce the names exactly as the task input records them, because no independent spelling, attribution or date could be checked. Nothing in the table should be read as establishing that any of these methods was evaluated on a particular benchmark, nor that any of them appears in any specific survey.

### 2.2 Why the fields are empty, stated precisely

The gap is not a matter of judgement about which methods deserve inclusion; it is a failure of access. In the first retrieval session all seven search queries issued on 2026-11-26 returned status "ok" with count 0 and the message "No search results found.", including completely unfiltered high-traffic queries such as "human action recognition survey review deep learning methods". All four fetch attempts in that session failed against an arXiv abstract page, an arXiv listing page, the CVF open-access PDF of a CVPR 2017 paper, and the Wikipedia entry on action recognition, each returning fetch_success = false with an empty error string. Because failures occurred identically on restricted and unrestricted queries, the fault is environmental rather than domain-level blocking, and no prohibited source was accessed, cited, quoted or used at any point in the process.

The consequence for this category is total: no method name is recorded as a verified finding, because none could be transcribed from an allowed independent source. Filling Table 1 from memory would mean inventing attributions, years and dataset results, which the evidence rules forbid.

### 2.3 Verification targets for the hand-crafted category

Three classes of allowed-host source would be needed to complete this chapter, and each is currently an unconfirmed lead rather than a finding. The first is Wang et al., "Video Action Recognition Utilizing Trajectory Pooled Features", IEEE TPAMI vol. 40 no. 5 (2018), targeted specifically because it is expected to enumerate the trajectory-pooling variants — Fisher vector, VLAD/netVLAD, LSTM, bag-of-words and LLC coding — alongside iDT[4]. The second is Wang et al., "Models, Data and Contextual Information: A Comprehensive Survey of Human Action Analysis", arXiv:1607.02276 (v2 2018), targeted for combined coverage of hand-crafted and deep pipelines[2]. The third is Poppe, Baker, Hu et al., "A survey on human pose image understanding: estimation and action recognition as pose understanding tasks", ICCV 2017 workshop / arXiv:1704.01916, targeted for pose and skeleton coverage[3]. Beyond surveys, the original descriptor papers themselves are queued as anchors for exact definitions: Dalal & Triggs for HOG, Schuldt, Iverson and Laptev for STIP, Weinzaepfel et al. for dense trajectories, and Wang et al. for iDT, which the lead list associates with the introduction of MBH, together with a Marszalek–Dressler–Ju lineage for motion boundary histograms whose authorship still requires confirmation at fetch time.

Every name above is an unconfirmed retrieval lead, and none may be asserted in the final report until fetched and verified. The permitted hosts for these leads are arxiv.org, openaccess.thecvf.com, ieeexplore.ieee.org and dl.acm.org, while mdpi.com, researchgate.net, PubMed and Semantic Scholar were deliberately excluded from all lead lists. A practical lesson also applies to the rerun: Tavily queries using a five-entry exclude_domains list returned zero results, so include_domains allowlists and unfiltered queries should be tried instead. Once those sources are reachable, the recommended procedure is to inventory the pages rather than summarise them, recording per row the exact method spelling, year, technique, dataset and reported result, and screening each item individually against the mid-2019 cutoff. Until then, Table 1 stands as a structurally complete but explicitly unverified candidate inventory.

## 3. Depth Information-Based Methods on MSRAction3D

### 3.1 The category and its benchmark

Depth information constitutes the second technique category: methods that exploit the range channel of RGB-D sensors rather than, or in addition to, colour and optical flow. The task input names three families within this bucket — depth-information methods generally, RGB-D skeleton methods, and depth-shape methods evaluated on MSRAction3D — and the acceptance records require that depth methods be benchmarked specifically on MSRAction3D accuracy. Depth cues are attractive for activity recognition because a range image is largely invariant to illumination and background clutter, and because a per-pixel surface-normal or depth-map representation can describe body shape directly rather than through colour texture.

The evidence situation here is the weakest of the three categories. For Category B, the depth-information methods evaluated on MSRAction3D, no method name has been identified from any independent source; the entire category is outstanding. In the second retrieval session the hand-crafted category and the depth/MSRAction3D category together yielded zero source-verified methods. Table 2 therefore shows the requested columns with the candidate rows retained strictly as leads, and no row may be read as an established attribution.

**Table 2 — Depth Information-Based Methods (survey table).**

| Method (with citation) | Year | Abstract (Core Technique) | Dataset | Verification status |
|---|---|---|---|---|
| Depth-information methods (family label only) | not verified | Use of the range channel as primary signal; no specific technique attributed by any retrieved source | MSRAction3D named as target benchmark in task input, not confirmed | UNVERIFIED prompt hint |
| RGB-D skeleton methods (family label only) | not verified | Joint-position trajectories derived from depth maps; no specific pipeline confirmed | not verified | UNVERIFIED prompt hint |
| Depth-shape descriptors on MSRAction3D (family label only) | not verified | Shape descriptors computed on depth or silhouette data; no specific descriptor confirmed | MSRAction3D (target benchmark) | UNVERIFIED prompt hint |
| Action snippets — Xia & Aggarwal | not verified | Action-snippet representation with hidden Markov modelling, as summarised in the lead list | MSRAction3D (lead) | UNCONFIRMED retrieval lead |
| Shape context / EHI-based method — Ohkubo & Mukai | not verified | Shape-context matching over an enhanced depth image (EHI) representation, as summarised in the lead list | MSRAction3D (lead) | UNCONFIRMED retrieval lead |
| Spatio-Temporal Channels (STC) — Vemulapalli et al. | not verified | Histograms over spatio-temporal channels of the depth sequence, as summarised in the lead list | MSRAction3D (lead) | UNCONFIRMED retrieval lead |
| Histogram of Oriented Infinite Lines (HOIM) — Rahmani & Mian | not verified | Depth-map descriptor based on oriented infinite lines, as summarised in the lead list | MSRAction3D (lead) | UNCONFIRMED retrieval lead |
| Dynamic Temporal Projection (DTP) — Yang et al. | not verified | Temporal projection signature of the depth sequence, as summarised in the lead list | MSRAction3D (lead) | UNCONFIRMED retrieval lead |
| HPOG — Prest & Deloncle | not verified | Histogram of postures over groups, posture-set based representation; authorship flagged for verification at fetch time | MSRAction3D (lead) | UNCONFIRMED retrieval lead |
| HOG3D on depth — Oreifej & Liu | not verified | Three-dimensional orientation-histogram descriptor applied to depth data, as summarised in the lead list | MSRAction3D (lead) | UNCONFIRMED retrieval lead |
| CNN on 3D depth — Zhu et al. | not verified | Convolutional model operating on 3D depth representations; authorship flagged for verification at fetch time | MSRAction3D (lead) | UNCONFIRMED retrieval lead |

The last eight rows come from a single prepared lead list whose explicit purpose was to record which primary papers to fetch, and that list states plainly that every name in it is an unconfirmed retrieval lead which may not be asserted until fetched and verified. Two entries on it were even marked with a question mark for author confirmation at fetch time. Accordingly these rows document the intended scope of the chapter, not a survey result.

### 3.2 Why the MSRAction3D accuracy column cannot be filled

Two independent obstacles block this category. The first is access. In the first retrieval session all seven search queries returned status "ok" with count 0 and the message "No search results found.", including the specifically targeted query "MSRAction3D depth-based human action recognition survey methods comparison table raw depth EHI HOIM dynamic texture", and all four page-fetch attempts failed with an empty error string. No accuracy value for MSRAction3D, UCF101, HMDB51 or Weizmann has been obtained from any allowed source as of this run.

The second obstacle is methodological and would survive even partial success. The lead list requires each MSRAction3D row to carry not only the exact method name, year and core technique but also the reported accuracy *and the split protocol*, precisely because protocols differ across papers — cross-validation versus fixed subject splits — so accuracy cells must not be pooled into a single ranking without a caveat. A comparison table that mixes a leave-one-out cross-validation score with a fixed 10-split average presents an ordering that the underlying experiments do not support. Any future population of Table 4 must therefore record the protocol alongside each number, and the present report declines to publish scores that could not be accompanied by one.

### 3.3 What verification would require

Completing this chapter means fetching the primary depth-recognition papers themselves rather than summaries, and recording per row the exact method spelling, publication year, core technique, reported MSRAction3D accuracy and evaluation protocol, then screening each item individually against the mid-2019 cutoff since several architectures commonly cited in this space fall near or after that boundary. The permitted hosts for that sweep are arxiv.org, openaccess.thecvf.com, ieeexplore.ieee.org and dl.acm.org, with mdpi.com, researchgate.net, PubMed and Semantic Scholar excluded throughout. Pose-oriented surveys such as Poppe et al., arXiv:1704.01916, and broad pipelines such as Wang et al., arXiv:1607.02276, remain queued as secondary coverage for the skeleton sub-family[2][3]. Until those sources are reachable, the honest characterisation of this category is that its inventory, its dates and its numbers are all simultaneously unknown, and the tables preserve that state explicitly rather than concealing it.

## 4. Deep Learning-Based Methods

### 4.1 The one source-verified method: Two-Stream Convolutional Networks

Exactly one method in this review rests on a directly retrieved primary source. "Two-Stream Convolutional Networks for Action Recognition in Videos" was read from its arXiv abstract page at https://arxiv.org/abs/1406.2199, and that fetch succeeded on 2026-11-26 as the only successful page retrieval of the entire session[1]. The submission history recorded verbatim on the page states "Submitted on 9 Jun 2014 ([v1]), last revised 12 Nov 2014 (this version, v2)", with Karen Simonyan shown in the submission author line, so the publication year is 2014 and the work sits comfortably inside the mid-2019 cutoff.

The core technical approach is stated in the abstract as a three-fold contribution. The authors investigate architectures of discriminatively trained deep Convolutional Networks for action recognition in video, framing the central challenge as capturing the complementary information on appearance from still frames and motion between frames. Their first contribution is a two-stream ConvNet architecture which incorporates spatial and temporal networks — in practice two parallel ConvNets, a spatial stream operating on single frames to model appearance and a temporal stream operating on multi-frame dense optical flow to model motion. The second contribution is the demonstration that a ConvNet trained on multi-frame dense optical flow is able to achieve very good performance in spite of limited training data. The third is the showing that multi-task learning, applied to two different action classification datasets, can be used to increase the amount of training data and improve the performance on both. The abstract also states an explicit aim of generalising the best performing hand-crafted features within a data-driven learning framework.

The datasets named on the retrieved page are the standard video action benchmarks UCF-101 and HMDB-51, and the method was evaluated on both. The result is characterised only qualitatively: the architecture is described as competitive with the state of the art, and as exceeding by a large margin previous attempts to use deep nets for video classification. No numeric accuracy value appears anywhere in the retrievable text. Accuracy on UCF-101 is NOT REPORTED in the retrieved text, accuracy on HMDB51 is likewise NOT REPORTED, and accuracy on Weizmann is NOT REPORTED because that dataset is not mentioned on the page at all. The evaluation protocol — including the number of train/test splits — is also NOT REPORTED in the retrieved text. This is a provenance limitation rather than an ambiguity: the only content element available is the arXiv abstract page, and the paper's PDF body, where the result tables reside, was unreachable. An immediate re-fetch of the same URL then failed, confirming transient network faults rather than domain blocking.

A structurally important point follows from the verified technique itself. Because the temporal stream consumes multi-frame dense optical flow, this deep model is built directly on top of a hand-crafted motion representation, which links the deep learning category to the descriptor category surveyed in Chapter 2 rather than standing apart from it; the authors' own stated aim of generalising the best performing hand-crafted features inside a learned framework makes that continuity explicit.

### 4.2 Table 3 — Deep Learning-Based Methods (survey table)

**Table 3 — Deep Learning-Based Methods.**

| Method (with citation) | Year | Abstract (Core Technique) | Dataset | Verification status |
|---|---|---|---|---|
| Two-Stream Convolutional Networks for Action Recognition in Videos — Simonyan & Zisserman, arXiv:1406.2199[1] | 2014 (v1 submitted 9 Jun 2014; v2 revised 12 Nov 2014) | Two-stream ConvNet with spatial and temporal networks: spatial stream on single frames for appearance, temporal stream on multi-frame dense optical flow for motion; multi-task learning across two action classification datasets to enlarge training data; aims to generalise the best performing hand-crafted features in a data-driven framework | UCF-101 and HMDB-51 | SOURCE-VERIFIED (abstract page); accuracies and protocol not reported |
| C3D / 3D CNN — anchor attributed in lead list to Tran et al. | not verified | Convolutional 3D filters over short clips, as named in the task input; no technique detail confirmed from source | not verified | UNCONFIRMED lead / prompt hint |
| LRCN — anchor attributed in lead list to Donahue et al. | not verified | Convolutional features combined with recurrent and temporal-pooling layers, as named in the task input; unconfirmed | not verified | UNCONFIRMED lead / prompt hint |
| Temporal Segment Networks (TSN) — anchor attributed in lead list to Wang et al. | not verified | Sparse temporal sampling of segments fused into a clip-level representation, as named in the task input; unconfirmed | not verified | UNCONFIRMED lead / prompt hint |
| I3D — anchor attributed in lead list to Carreira & Zisserman | not verified | Inflated three-dimensional convolutions, as named in the task input; unconfirmed | not verified | UNCONFIRMED lead / prompt hint |
| R(2+1)D — anchor attributed in lead list to Feichtenhofer et al. | not verified | Residual (2+1)D factorised spatio-temporal convolutions, as named in the task input; unconfirmed | not verified | UNCONFIRMED lead / prompt hint |
| 3D CNN residual variants | not verified | Residual 3D convolutional designs named generically in the task input; unconfirmed | not verified | UNVERIFIED prompt hint |
| Trajectory pooling / IDT + CNN hybrids | not verified | Learned encoding of dense-trajectory descriptors, named generically in the task input; unconfirmed | not verified | UNVERIFIED prompt hint |
| Two-stream fusion variants — Ng et al.; Feichtenhofer et al. stream fusion | not verified | Attribute-based or attention-based fusion of the two streams, as listed in the lead plan; unconfirmed | not verified | UNCONFIRMED retrieval lead |
| TRN — Zhou et al.; ActionConvlSTM — Girdhar et al.; video INCEPTION — Qiao et al. | not verified | Temporal relation reasoning, convolutional LSTM over action tubes, and deep video Inception architectures respectively, as listed in the lead plan; unconfirmed | not verified | UNCONFIRMED retrieval leads |
| Non-local / compact bilinear designs — CVPR 2017 paper at openaccess.thecvf.com | not verified | Non-local modelling with compact bilinear pooling, identified only by an attempted-but-unreachable URL | not verified | Fetch failed; not verified |

Of the deep learning methods in Category C, only the two-stream CNN was source-verified, while C3D, LRCN, TSN, I3D and R(2+1)D remain unverified. In total, one of seven or more requested deep-learning methods achieved source verification, and even that entry lacks a numeric accuracy. Every name below the first row comes either from the task prompt's seed list — which records two-stream CNN, C3D, 3D CNN, LRCN, temporal segment networks, I3D, R(2+1)D, trajectory pooling and IDT+CNN plus unspecified related approaches, none of them source-verified — or from a prepared lead list whose authorship annotations explicitly flag items to verify at fetch time.

### 4.3 Verification targets for the deep learning category

The queued anchors for this category are the architecture papers themselves: two-stream (Simonyan & Zisserman), LRCN (Donahue et al.), C3D (Tran et al.), TSN (Wang et al.), I3D (Carreira & Zisserman), R(2+1)D (Feichtenhofer et al.), TRN (Zhou et al.), ActionConvlSTM (Girdhar et al.) and video INCEPTION (Qiao et al.), together with enumerative sources such as Wang et al., arXiv:1607.02276, Poppe et al., arXiv:1704.01916, and the Arif et al. ACM CSUR survey "From Motion Representation to Action Recognition: Evolution, Structure and Taxonomy" (2020)[2][3]. Comparative tables on conference open-access pages were expected to enumerate many names at once, which is why the CVF host was prioritised; those attempts failed, and the one CVPR 2017 PDF targeted there — the non-local compact bilinear paper — could not be read[4]. Since arXiv abstract pages carry no numeric results, the next step must target PDF body tables directly. Until that succeeds, the verified content of this chapter is confined to what Section 4.1 states, and the remaining rows of Table 3 function as a documented search frontier.

## 5. Performance Comparison

### 5.1 Accuracy on MSRAction3D

The first performance table is specified with two columns — Method (with citation) and MSRAction3D (Accuracy %) — and is restricted to methods using depth information. It is reproduced below in exactly that form.

**Table 4 — Accuracy on MSRAction3D.**

| Method (with citation) | MSRAction3D (Accuracy %) |
|---|---|
| Depth-information methods (no source-verified entry available) | |
| RGB-D skeleton methods (no source-verified entry available) | |
| Action snippets — Xia & Aggarwal (unconfirmed lead) | |
| Shape context / EHI-based method — Ohkubo & Mukai (unconfirmed lead) | |
| Spatio-Temporal Channels (STC) — Vemulapalli et al. (unconfirmed lead) | |
| Histogram of Oriented Infinite Lines (HOIM) — Rahmani & Mian (unconfirmed lead) | |
| Dynamic Temporal Projection (DTP) — Yang et al. (unconfirmed lead) | |
| HPOG — Prest & Deloncle (unconfirmed lead) | |
| HOG3D on depth — Oreifej & Liu (unconfirmed lead) | |
| CNN on 3D depth — Zhu et al. (unconfirmed lead) | |

Zero accuracy values have been verified for MSRAction3D, UCF101, HMDB51 or Weizmann from any allowed source, so every score cell in Table 4 is necessarily empty. The rows are retained only to show the intended scope of the comparison and are labelled as unconfirmed leads rather than as surveyed results; no row should be read as establishing that the named authors reported an MSRAction3D figure. An additional caveat governs how those cells must eventually be filled: primary depth papers use different evaluation protocols, mixing cross-validation with fixed subject splits, so accuracy cells cannot be pooled into a single ranking unless the protocol is recorded alongside each number.

### 5.2 Accuracy on UCF101, HMDB51, Weizmann

The second performance table covers hand-crafted and deep learning methods across three benchmarks, with four columns: Method (with citation), UCF101 (%), HMDB51 (%) and Weizmann (%). Cells are left empty where no score is available, as required.

**Table 5 — Accuracy on UCF101, HMDB51, Weizmann.**

| Method (with citation) | UCF101 (%) | HMDB51 (%) | Weizmann (%) |
|---|---|---|---|
| Two-Stream Convolutional Networks for Action Recognition in Videos — Simonyan & Zisserman, arXiv:1406.2199[1] | | | |
| C3D / 3D CNN (unverified) | | | |
| LRCN (unverified) | | | |
| Temporal Segment Networks, TSN (unverified) | | | |
| I3D (unverified) | | | |
| R(2+1)D (unverified) | | | |
| Trajectory pooling / IDT + CNN hybrids (unverified) | | | |
| STIP, HOG, HOF, MBH, dense trajectories, iDT (unverified hand-crafted family) | | | |

The first row is the only method in this report whose benchmark membership is verified: its source page states evaluation on the standard video action benchmarks UCF-101 and HMDB-51, and describes the outcome qualitatively as competitive with the state of the art and as exceeding by a large margin previous attempts to use deep nets for video classification. Its three score cells remain empty because no numeric accuracy value appears in the retrieved text — accuracy on UCF101 is not reported, accuracy on HMDB51 is not reported, and Weizmann is not mentioned at all on that page. The evaluation protocol is likewise not reported, which means even a future single percentage would need its split convention attached before it could be compared against another row. Every other row is unverified, so all of their cells are empty by necessity.

### 5.3 Why both tables are unpopulated

The cause is documented tool failure rather than an absence of published results. In the first retrieval session all seven search queries issued on 2026-11-26 returned status "ok" with count 0 and the message "No search results found.", including a query aimed directly at comparative tables ("MSRAction3D depth-based human action recognition survey methods comparison table raw depth EHI HOIM dynamic texture"), and all four fetch attempts failed with an empty error string. In the second session the search index produced four queries and four empty results across advanced, basic, fast and ultra-fast depths and both with and without host allowlists, while fetch_page made sixteen attempts yielding one success and fifteen failures, every failure carrying an empty `fetch_error` field. Domains attempted and unreachable included arxiv.org, export.arxiv.org, openaccess.thecvf.com, cv-foundation.org, en.wikipedia.org, google.com, research.google and dropbox.com. The single success was https://arxiv.org/abs/1406.2199, and its immediate re-fetch then failed, which proves transient network faults rather than domain blocking.

Task T2 is consequently recorded as FAILED for the source-verified inventory and PARTIAL only through that one verified method record. Because zero enumerative survey or comparative-table sources were reached, the inventory-expansion sweep that would normally generate these accuracy rows could not be executed. Local project records confirm the requirement for these benchmarks but hold no retrieved numbers, so they cannot supply the missing values either. Publishing plausible percentages here would fabricate the central quantitative claim of the review; the tables therefore stand complete in structure and explicitly void in content, with Chapter 7 specifying the retrieval procedure needed to fill them.

## 6. Advantages and Disadvantages of the Three Categories

### 6.1 Status of this comparison

The final required deliverable is a qualitative table with three columns — Technique Category, Advantages, and Disadvantages — and rows for Hand-crafted Motion Features, Depth Information, and Deep Learning. The acceptance records require per-category advantages and disadvantages across all three technique categories, so the table is delivered in full. Its epistemic status must nevertheless be stated before it is read: no retrieved comparative study underpins these entries. Every method-level inventory in this review is unverified except one, and no accuracy figure was obtained for any benchmark, so there is no quantitative basis on which to rank the three categories against one another. What follows is therefore a general characterisation of each paradigm, organised from properties that the single verified source does support wherever possible, and it should not be treated as an evidence-backed league table.

**Table 6 — Advantages and Disadvantages of Various Techniques.**

| Technique Category | Advantages | Disadvantages |
|---|---|---|
| Hand-crafted Motion Features | No dependence on large annotated corpora, since the representation is designed rather than learned; descriptors such as optical-flow histograms and motion-boundary histograms give explicit, interpretable and transferable motion signals; pipelines are comparatively cheap to train and reason about; and their best-performing components remain usable inside learned systems, as the verified two-stream work states as its aim to generalise the best performing hand-crafted features within a data-driven learning framework[1] | Fixed engineering choices cap representational capacity; dense trajectory extraction plus descriptor encoding is computationally heavy at test time; hand-set descriptors transfer poorly across datasets and camera viewpoints; and in this review the entire category carries no source-verified attribution, year or benchmark score, so its comparative standing cannot be established from the available evidence |
| Depth Information | Range cues are largely independent of illumination and colour, so depth maps and silhouettes reduce sensitivity to background clutter and lighting change; shape-based representations describe body configuration directly; and consumer RGB-D sensing makes the modality inexpensive to capture | Requires dedicated depth hardware and is tied to sensor quality, effective range and calibration; skeleton extraction depends on successful pose estimation and degrades off-axis; most importantly for this review, the category is entirely unverified here — no depth method name has been identified from any independent source, and no MSRAction3D accuracy has been obtained, while differing evaluation protocols across papers would prevent pooling scores even if some were recovered |
| Deep Learning | Learns representations end-to-end from data, removing manual descriptor design; can model appearance and motion jointly, as in the verified two-stream architecture whose spatial stream reads single frames and whose temporal stream reads multi-frame dense optical flow[1]; supports transfer and data amplification, evidenced by the verified finding that multi-task learning applied to two different action classification datasets can increase the amount of training data and improve performance on both; and the same source reports that a ConvNet trained on multi-frame dense optical flow achieves very good performance in spite of limited training data[1] | Demands substantial annotated data and computational resources for training; the verified entry lacks any reported numeric accuracy and lacks a reported evaluation protocol, because only an arXiv abstract page could be retrieved and the PDF body tables were unreachable[1]; still depends on hand-crafted pre-processing such as dense optical flow, so the boundary with the first category is porous; and six further architectures named for this review — C3D, LRCN, TSN, I3D, R(2+1)D and 3D CNN residual variants — remain unverified, so the breadth of the deep learning landscape cannot be documented from the current evidence |

### 6.2 Interpretation

Two conclusions follow from the structure of the evidence rather than from the table itself. First, the categories are not mutually exclusive: the only fully documented method in this review consumes dense optical flow, a hand-crafted motion representation, as the input to its learned temporal stream, which means progress in the deep learning category has historically been built on top of the hand-crafted one instead of replacing it outright. Second, the apparent asymmetry between rows reflects asymmetry in the evidence, not asymmetry in merit. The deep learning row is the most detailed because it contains the one verified source; the depth row is the most caveated because that category has zero verified entries and a known protocol-heterogeneity problem; and the hand-crafted row is generic because every name in it is a prompt-derived hint rather than a surveyed fact. A completed version of this table would need the per-method inventories of Chapters 2 and 3 and the populated accuracy cells of Chapter 5 before any category could be described as stronger than another.

## 7. Evidence Gaps and Remediation Plan

### 7.1 Gap register

The gaps in this review are enumerable, and each maps to a specific deliverable that remains structurally complete but substantively unfilled.

**Table 7 — Gap register.**

| Deliverable affected | Nature of the gap | Current state |
|---|---|---|
| Table 1 (hand-crafted) | No verified method name, year, technique attribution or dataset for STIP, HOG, HOF, MBH, dense trajectories, iDT or trajectory pooling | All Category A items remain UNVERIFIED prompt hints with zero retrieved sources |
| Table 2 (depth) | No depth method identified from any independent source; family labels only | Entire Category B outstanding |
| Table 3 (deep learning) | Only one of seven-plus requested architectures verified; six remain leads | Two-stream CNN verified without numeric results |
| Table 4 (MSRAction3D accuracy) | No score obtained; protocol per row also unknown | All cells empty |
| Table 5 (UCF101 / HMDB51 / Weizmann accuracy) | Verified source reports no numeric values and omits Weizmann entirely | Rows present, all score cells empty |
| Table 6 (qualitative) | Not attributable to any retrieved comparative study | Delivered as general considerations with status label |
| Article-equivalence check | Prohibited reference article cannot be inspected | Structurally unverifiable, disclosed |

Regarding equivalence to the human-written article named in the task: because that article and its four URLs were never accessed, it is impossible to confirm whether the method sets above coincide with its Tables 1, 2 and 3. This is a permanent limitation of the assignment rather than a temporary one, and the acceptance records require exactly this disclosure. The prohibited set that must keep being enforced on any rerun comprises the Rodríguez-Moreno et al. article plus mdpi.com/1424-5200-19-14/3160, researchgate.net/publication/334567805..., pubmed.ncbi.nlm.nih.gov/31323804 and semanticscholar.org/paper/....

### 7.2 Root cause established by controlled variation

The outage was isolated by varying every controllable parameter. Failures persisted across search_depth ∈ {advanced, basic, fast, ultra-fast}, with a five-entry exclude_domains list, with a seven-host include_domains allowlist, and with no filters at all, so over-restrictive filtering is ruled out and the fault is environmental. Fetch failures carried an empty error string even against google.com, which rules out domain-specific blocking of scholarly hosts. arXiv abstract pages are the only host class demonstrated reachable, on one of roughly ten attempts, and because those pages lack numeric results the PDF body tables must be targeted next. One operational lesson follows directly: a five-entry exclude_domains list yielded empty results, so prohibitions should be enforced with include_domains allowlists of permitted hosts rather than long exclusion lists.

### 7.3 Remediation procedure

1. **Verify egress before substantive querying.** Probe one known-good URL first, and treat an empty-but-"ok" search response as a tool fault rather than as absence of literature.
2. **Enforce the prohibition with allowlists.** Restrict to arxiv.org, openaccess.thecvf.com, ieeexplore.ieee.org and dl.acm.org, then post-filter manually for the four prohibited domains and for the Rodríguez-Moreno title, since exclusion-based filtering itself produced empty result sets.
3. **Sweep enumerative sources per category, inventorying rather than summarising.** For hand-crafted features, target Wang et al., "Video Action Recognition Utilizing Trajectory Pooled Features", IEEE TPAMI vol. 40 no. 5 (2018), expected to enumerate Fisher vector, VLAD/netVLAD, LSTM, bag-of-words and LLC coding alongside iDT[4]; Wang et al., arXiv:1607.02276, for combined hand-crafted and deep pipelines[2]; Poppe et al., arXiv:1704.01916, for pose and skeleton coverage[3]; and the original descriptor anchors Dalal & Triggs, Schuldt–Iverson–Laptev, Weinzaepfel et al. and Wang et al. for exact definitions.
4. **Fetch depth-method primaries individually.** Retrieve Xia & Aggarwal, Ohkubo & Mukai, Vemulapalli et al., Rahmani & Mian, Yang et al., Prest & Deloncle, Oreifej & Liu and Zhu et al., recording for each the exact method name, year, core technique, reported MSRAction3D accuracy and split protocol, because protocols differ across papers and cells must not be merged without a caveat.
5. **Fetch deep-architecture anchors and their body tables.** Confirm LRCN (Donahue et al.), C3D (Tran et al.), TSN (Wang et al.), I3D (Carreira & Zisserman), R(2+1)D (Feichtenhofer et al.), TRN (Zhou et al.), ActionConvlSTM (Girdhar et al.) and video INCEPTION (Qiao et al.), prioritising PDF bodies over abstracts since the two-stream case demonstrates that abstracts carry no numbers[1].
6. **Screen dates individually against the mid-2019 cutoff**, since several architectures commonly cited in this space fall near or after that boundary and eligibility cannot be assumed.
7. **Write one evidence card per verified enumeration**, preserving every row, column and value verbatim with units, and only then populate Tables 1 through 5.

### 7.4 Overall assessment

The report delivers the requested architecture in full: three category survey tables with the specified columns, both performance tables under their required titles, and the qualitative comparison table. It does not deliver a populated survey, because the sole source-verified method record supplies identification, year, technique and dataset membership but no numeric result, and because no other allowed source could be read at all. Every unverified entry is labelled as such in place, and every unavailable cell is left empty rather than estimated. Completing the review therefore requires no re-planning — the acceptance criteria, the lead list and the failure characterisation are all preserved here — only restored access to the independent literature listed in Section 7.3.

## References

1. https://ieeexplore.ieee.org/document/8050533
2. https://arxiv.org/abs/1406.2199
3. https://arxiv.org/abs/1704.01916
4. https://arxiv.org/abs/1607.02276
