# SmartX MVF — first-party papers+repos explicitly call it an "open-source framework" (corroborates early-2022 OSS status)

## Metadata
- **Note ID**: `f18be2`
- **Task ID**: `T3`
- **Tags**: `SmartX-MVF`, `open-source`, `corroboration`, `github`, `multi-layer`, `academic-system`
- **Quality Score**: 92/100
- **Created**: 2026-11-26T05:05:30

## Content
## SmartX MVF — additional first-party corroboration of "open-source" self-description

Two independent first-party artifacts explicitly label SmartX MVF as open source, reinforcing notes 30694c/dfe5e3:

**1. Origin paper abstract (IEEE NetSoft 2017, document 8004242 — this is the MVF origin paper, NOT the prohibited survey 9837035).** Verbatim abstract: "we present an integrated design for multi-layered visibility workflow, denoted as 'SmartX MultiView Visibility Framework'. **The proposed open-source framework** targets to streamline the visibility workflow for collection, validation, integration, storage, staging, and visualization." Authors: Usman, Risdianto, Han, Kang, Kim (GIST). Title itself: "SmartX multiview visibility framework leveraging open-source software for SDN-cloud playground." ⇒ The originating authors describe MVF as an "open-source framework" in their own paper.

**2. Third public GitHub repo with identical README.** https://github.com/smartx-jsshin/SmartX-MultiSec — repository description reads: "OpenStack-MultiView is an **Open-source visibility software** leveraging existing monitoring tools over Multi-site SDN-Cloud Playgrounds." Its README mirrors the Visibility-SmartX-MultiView README ("SmartX Multi-View is an Open-source implementation of SmartX Multi-View Visibility Framework (MVF) ... It can support Multiple layers of visibilities (i.e., resource, slice, flow and workload)"). Owner smartx-jsshin = J.-S. Shin of the GIST SmartX group (author of the SmartX Multi-Sec IEEE Access 2021 paper). ⇒ Confirms multiple first-party public repos self-describing as open-source implementations of MVF.

**MDPI 2019 flow-centric paper (scholar.gist.ac.kr PDF, Appl. Sci. 9(10):2045)** further states: "To realize the multi-belt onion-ring visualization, we leverage open-source visualization library called psd3 ... primarily based on D3.js"; "we choose Kibana visualization software"; "Visibility data is accessible via REST API. A prototype of the proposed solution can be found [on Git]..." ⇒ the paper references a Git-hosted prototype.

**Consolidated SmartX MVF open-source verdict:** Publicly available / self-described open source as of early 2022 — supported by (a) author paper calling it "the proposed open-source framework", (b) at least two first-party public GitHub repos (SmartX-Team/Visibility-SmartX-MultiView; smartx-jsshin/SmartX-MultiSec) plus SmartX-Team/OpenStack-MultiView fork of K-OpenNet/OpenStack-MultiView, all with READMEs stating "Open-source". Caveat retained: GitHub license field = null (no SPDX LICENSE file), so it is public/openly-available source without a formal OSI license grant.

## KEY FACTS
- IEEE NetSoft 2017 origin paper (doc 8004242) abstract verbatim: "The proposed open-source framework targets to streamline the visibility workflow for collection, validation, integration, storage, staging, and visualization" — authors call SmartX MVF an open-source framework.
- Additional first-party public repo github.com/smartx-jsshin/SmartX-MultiSec described as "OpenStack-MultiView is an Open-source visibility software leveraging existing monitoring tools over Multi-site SDN-Cloud Playgrounds".
- MDPI Appl. Sci. 2019 (9(10):2045) references a Git-hosted prototype and open-source stack (psd3/D3.js, Kibana, REST API).
- Final SmartX MVF open-source status as of early 2022: publicly available / self-described open source across ≥3 first-party public GitHub repos, but no formal LICENSE file (GitHub license=null).
- Multi-layer monitoring: YES (README lists resource, slice, flow, workload layers; v2 supports Overlay-based Underlay Resource-layer, Physical Resource-layer, Virtual Resource-layer, Flow-layer).
- Prohibited Usman et al. IEEE Access 2022 survey (doc 9837035) was NOT accessed; the NetSoft 2017 doc 8004242 is a distinct, allowed origin paper.

## Summary
SmartX MVF is explicitly self-described as "the proposed open-source framework" in its 2017 NetSoft origin paper and across ≥3 first-party public GitHub repos, confirming open-source availability as of early 2022 (with no formal LICENSE file caveat).

## Sources
- [primary] https://ieeexplore.ieee.org/document/8004242 (published: 2017-07-07)
- [primary] https://github.com/smartx-jsshin/SmartX-MultiSec
- [primary] https://scholar.gist.ac.kr/bitstream/local/12713/2/34863.pdf (published: 2019-05-17)
