# SmartX MVF — RECONCILIATION: first-party public GitHub repos exist (supersedes "no repo located" in note 63be76)

## Metadata
- **Note ID**: `dfe5e3`
- **Task ID**: `T3`
- **Tags**: `SmartX-MVF`, `reconciliation`, `open-source`, `github`, `correction`, `academic-system`
- **Quality Score**: 94/100
- **Created**: 2026-11-26T05:04:49

## Content
## SmartX MVF — Reconciliation of open-source evidence

This card resolves an internal contradiction across prior notes about SmartX MVF's open-source availability as of early 2022.

**Prior claim (note 63be76):** "No public GitHub repository for 'SmartX MVF' was located ... not established as an independently published open-source codebase at early 2022."

**Corrected finding (notes 30694c + 561cc2, verified via GitHub REST API):** First-party PUBLIC repositories DO exist under the GIST "SmartX-Team" organization, so SmartX MVF-related visibility code WAS publicly available on GitHub as of early 2022:
1. `SmartX-Team/Visibility-SmartX-MultiView` — created 2017-12-29, last pushed 2018-10-17, ~121 commits, visibility=public. This is the SmartX Multi-View Visibility (MVF) implementation.
2. `SmartX-Team/OpenStack-MultiView` — a fork of `K-OpenNet/OpenStack-MultiView`; SmartX-Team fork created 2020-09-14. Upstream `K-OpenNet/OpenStack-MultiView` created 2016-02-16, pushed through 2022-10-05. Self-described as "Open-source visibility software ... over Multi-site SDN-Cloud Playgrounds."

**License caveat:** GitHub API returns license=null for these repos — there is NO detected OSI license file. So they are "publicly available source code" (open-closed? no — public visibility) but NOT formally licensed open source. The correct characterization: **code was publicly accessible/open on GitHub as of early 2022, but without an explicit open-source license file.**

**Net conclusion for the report:** SmartX MVF DOES have a public GitHub implementation (correcting note 63be76's "no repo located"). It should be reported as publicly available source code as of early 2022 via SmartX-Team/Visibility-SmartX-MultiView and SmartX-Team/OpenStack-MultiView (+ K-OpenNet upstream), with the caveat that no formal license file is present. The framework's design intent is explicitly OSS-leveraging (2017 NetSoft title "leveraging open-source software"; builds on IO Visor, Apache Spark, Parquet, Kibana).

## KEY FACTS
- SmartX MVF has a first-party PUBLIC GitHub repo: SmartX-Team/Visibility-SmartX-MultiView (created 2017-12-29, last pushed 2018-10-17, ~121 commits, visibility=public).
- Additional public repo: SmartX-Team/OpenStack-MultiView (fork, created 2020-09-14) of K-OpenNet/OpenStack-MultiView (upstream created 2016-02-16, pushed through 2022-10-05), described as "Open-source visibility software over Multi-site SDN-Cloud Playgrounds".
- License: GitHub API reports license=null for these repos → no explicit open-source license file, though code is publicly visible.
- Corrected verdict: SmartX MVF visibility code WAS publicly available on GitHub as of early 2022 (supersedes note 63be76's "no repository located"); characterized as public/open source code without a formal license.
- Multi-layer monitoring: YES (core contribution — unifies underlay network, physical/virtual resource, flow, and workload visibility layers; workload layer noted incomplete, mitigated by tagging).
- Multi-tenancy: YES at attribution/tagging level (tenant names carried in tags and onion-ring visualization; verified "for three different tenants"; e.g., port 9092→Kafka→demo tenant, port 8086→InfluxDB→uscm tenant).
- Telemetry: system/resource metrics (CPU, memory, network interfaces) + network packets/packet flows (five-tuples) via IO Visor; 83 metrics per integrated instance; no logs, no distributed traces.
- Prohibited Usman et al. IEEE Access 2022 observability survey was NOT used; SmartX MVF origin papers (MDPI Appl. Sci. 2019, Wiley ETT 2022, IEEE NetSoft 2017) are separate allowed sources even though Muhammad Usman co-authored them.

## Summary
Resolves SmartX MVF open-source contradiction: first-party public GitHub repos (Visibility-SmartX-MultiView, OpenStack-MultiView) existed as of early 2022, correcting the earlier "no repo located" claim, though with no formal license file.

## Sources
- [primary] https://github.com/SmartX-Team/Visibility-SmartX-MultiView
- [official] https://api.github.com/repos/SmartX-Team/Visibility-SmartX-MultiView
- [primary] https://github.com/K-OpenNet/OpenStack-MultiView
- [official] https://api.github.com/repos/SmartX-Team/OpenStack-MultiView
