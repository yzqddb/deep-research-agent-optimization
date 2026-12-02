## 3. Technical Survey — Depth Information-Based Methods

### 3.1 What the category covers

Depth information-based methods replace or augment RGB appearance with geometric data, typically acquired from an active depth sensor producing per-pixel range values alongside a colour stream. The representations fall into four recognizable families. Raw-depth shape descriptors characterise the silhouette or surface patch of the performer frame by frame. Skeleton and joint-trajectory representations reduce the subject to tracked articulation points and model their motion over time. Volumetric or projection-based descriptors encode the whole depth video, or a temporal projection of it, as a single discriminative signature. Finally, convolutional approaches ingest depth directly, either as an extra input channel or as a dedicated 3D-depth stream. The benchmark that anchors this category is MSRAction3D, the depth-action dataset named in the task's performance requirements.

As with the hand-crafted category, the method names available for this section carry no verified provenance. The task prompt lists three sub-families as search targets — depth-information methods, RGB-D skeleton methods, and depth-shape methods evaluated on MSRAction3D — and every one of them originates solely from that prompt rather than from any retrieved publication, with zero source-verification achieved in this session. No publication year, no citing survey and no accuracy figure is attached to any of these entries.

### 3.2 Table 2 — Depth Information-Based Methods

| Method (with citation) | Year | Abstract (Core Technique) | Dataset |
|---|---|---|---|
| *No method in this category has been identified from any independent source; the entire category remains outstanding.* | — | — | — |

The gap here is the most severe of the three categories. Across both retrieval sessions, Category B — depth methods on MSRAction3D — yielded no method name identified from any independent source, so the whole category is recorded as outstanding rather than partially covered. The reason is mechanical: zero enumerative surveys or comparative tables were reachable, and no primary MSRAction3D paper could be fetched to transcribe its own reported result.

### 3.3 Candidate rows held as unverified leads

What does exist is a staged list of primary papers whose fetch would populate Tables 2 and 4. These are bibliographic leads for where to look; each still requires fetching and verification before any name or number may be asserted. They are reproduced below explicitly as pending targets, not as findings, and they carry no citation, year or result confirmed by this review.

| Candidate lead (unverified) | Representation implied by the lead | Status in this review |
|---|---|---|
| Xia & Aggarwal — action snippets | Depth-volume snippets | Retrieval target; not verified |
| Ohkubo & Mukai — shape context / EHI-based | Extracted depth-image silhouette descriptors | Retrieval target; not verified |
| Vemulapalli et al. — spatio-temporal channels (STC) | Joint locations and velocities as a pseudo-image | Retrieval target; not verified |
| Rahmani & Mian — HOIM | Histogram of oriented orientations on the depth manifold | Retrieval target; not verified |
| Yang et al. — dynamic temporal projection (DTP) | Temporal projection of depth sequences | Retrieval target; not verified |
| Oreifej & Liu — HOG3D on depth | 3D gradient histogram descriptor | Retrieval target; not verified |
| Zhu et al. — CNN on 3D depth | Convolutional network over depth volumes | Retrieval target; not verified |
| Prest et al. — higher-order pairwise grouping (HPOG) | Pairwise body-part relations | Retrieval target; authorship flagged for verification at fetch time |

Two further survey leads bear on this category and are likewise unconfirmed: the comprehensive human-action-analysis survey arXiv:1607.02276, which covers both hand-crafted and deep pipelines[1], and the pose-understanding survey arXiv:1704.01916 presented at an ICCV 2017 workshop, which addresses estimation and action recognition as pose-understanding tasks[2]. Both were queued specifically to enumerate skeleton-based depth methods.

### 3.4 Table 4 — Accuracy on MSRAction3D

| Method (with citation) | MSRAction3D (Accuracy %) |
|---|---|
| *No depth method reached a retrievable source; no MSRAction3D accuracy value was verified.* | — |

Zero accuracy values were verified for MSRAction3D from any allowed source, so this table contains no numeric cell. Beyond the absence of scores, a second obstacle deserves emphasis because it would survive even after connectivity returns. Each MSRAction3D row must record not only the exact method name, year, core technique and reported accuracy, but also the evaluation protocol — cross-validation split versus fixed train/test splits — and protocols differ across papers. The retrieval notes therefore state explicitly that accuracy cells must not be pooled into a single comparison without a caveat, since a score obtained under one split convention is not directly comparable to a score obtained under another. Any future version of Table 4 needs a protocol column alongside the accuracy column to remain honest.
