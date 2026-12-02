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