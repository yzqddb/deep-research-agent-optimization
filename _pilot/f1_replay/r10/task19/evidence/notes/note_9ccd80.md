# EMMCS — FULL-TEXT verification (IJACSA 2019): no tenancy language, cross-layer cited only as related work, no code release

## Metadata
- **Note ID**: `9ccd80`
- **Task ID**: `T3`
- **Tags**: `EMMCS`, `full-text-verification`, `multi-cloud`, `SNMP`, `edge`, `negative-result`, `academic-system`
- **Quality Score**: 93/100
- **Created**: 2026-11-26T05:04:49

## Content
## EMMCS — Full-text verification from the original paper PDF

Source read in full: "EMMCS: An Edge Monitoring Framework for Multi-Cloud Environments using SNMP", Saad Khoudali, Karim Benzidane, Abderrahim Sekkaki — Computer Science Department, Laboratory of Research and Innovation in Computer, Hassan II University, Faculty of Sciences Ain Chock, Casablanca, Morocco. IJACSA Vol. 10, No. 1, 2019, pp. 619–629. SerialNo 78. DOI 10.14569/IJACSA.2019.0100178. PDF: https://thesai.org/Downloads/Volume10No1/Paper_78-EMMCS_An_Edge_Monitoring_Framework.pdf (open access at thesai.org). This is the FIRST-PARTY source; the prohibited Usman et al. IEEE Access survey was NOT used.

**Exact name/expansion:** "EMMCS" — the paper's own title expands it functionally as "An Edge Monitoring Framework for Multi-Cloud Environments using SNMP". The acronym itself is never letter-by-letter expanded in the text; it is used as the framework name ("the monitoring framework 'EMMCS'"). Keywords listed: "Simple network management protocol; multi-cloud monitoring; edge computing; edge monitoring; microservices; cloud computing".

**Scope:** Monitoring of MULTI-CLOUD environments (multiple Cloud Service Providers simultaneously), with all heavy processing placed at the EDGE of each cloud rather than a central server. Native support stated for Amazon AWS and Microsoft Azure CSPs plus the OpenStack orchestrator. Implementation tested on AWS and Azure.

**Architecture (verified components/services):** Microservices-oriented; each module lightweight with its own RESTful API. Two top-level roles: (1) MP = Management Proxy, resides at the boundary of each cloud, collects data from SNMP agents, processes raw monitoring data into metrics locally, manages deployed agents, executes tasks on behalf of the MMS; (2) MMS = Monitoring Management Service (central), can run on-premise or hosted on a cloud, receives PROCESSED data back from MPs. Internal services named in the PoC logs: SUM service (receives requests), AIM service (action/instance management, executes actions on target VMs, return_code=0), DP service (dispatch/routing path between SUM and AIM). Metrics and events stored in the MMS's metrics and events database. Management console script "mms-mgmt-cli.py" with parameters: set-request, get-request, mms-hostname (FQDN/IP), mms-port, request-type (0 monitoring, 1 action, 2 configuration update, 3 component update), mp (FQDN), target (VM IP/hostname), action-method (SSH for Linux VMs, SMB/RPC for Windows VMs), oid (SNMP Object ID). Supports daemon mode for near-real-time display of newly stored metrics/events. Second script "test-mass-schedule.py" schedules bulk monitoring tasks. Implemented with PyPy (Python JIT) and Falcon web framework.

**Telemetry / data sources:** SNMP agents installed on each monitored VM; collects resource STATE metrics AND QoS statistics via SNMP Object IDs (OIDs). Example metric requested: available memory on the SWAP partition of a VM. Actions executed on VMs over SSH (Linux) or SMB/RPC (Windows). Data types = METRICS/QoS values only. NO application logs and NO distributed traces are collected anywhere in the paper. Heuristic data analytics for performance and QoS trends, plus behaviors analysis to detect and notify anomalies, are described as features; machine-learning early detection is listed as FUTURE work.

**Multi-tenancy support: NOT ADDRESSED.** Full-text scan: zero occurrences of "tenant"/"tenancy". EMMCS addresses multi-CSP/multi-cloud heterogeneity, not tenant isolation or per-tenant attribution. Verdict: not applicable / not found.

**Multi-layer monitoring support: NOT CLAIMED as a feature of EMMCS.** Full-text scan: the word "layer"/"cross-layer"/"multi-layer" appears ONLY when describing OTHER works in Related Work — specifically reference [9] Zeginis et al. 2013 "Towards Cross-Layer Monitoring of Multi-Cloud Service-Based Applications" (monitors infrastructure, platform and application layers using a TSDB) and reference [10] CLAMS (Alhamazani et al. 2014), whose manager stores QoS statistics organized by service level (IaaS/PaaS/SaaS). EMMCS itself monitors VM-level resources/QoS via SNMP at the edge; it does NOT present a multi-layer (IaaS/PaaS/SaaS or infra/platform/app) monitoring model as its contribution. Note the paper critiques PCMONS [8] for lacking "cross service levels (IaaS, PaaS and SaaS) monitoring and multiple clouds support unlike the proposed framework in this paper" — this implies EMMCS spans multiple clouds and is positioned against single-level tools, but EMMCS's own telemetry remains VM/resource/QoS SNMP metrics, not an explicit layered model. Verdict: no explicit multi-layer monitoring claim → treat as not established / not found.

**Open-source status as of early 2022: NOT OPEN SOURCE / no public code release found.** The paper describes a prototype/PoC implementation but publishes NO repository URL, license, or artifact link. Targeted searches for a GitHub/GitLab project tied to these authors or the title returned no relevant result. Conclusion: EMMCS was not available as open source as of early 2022 (research prototype, code not released).

**Performance results (PoC Stage 3):** Number of monitored VMs increased from 10 to 70 per cloud provider while measuring MP CPU and RAM using sysstat. Result: MP CPU usage stayed minimal despite increasing VM count; MP memory usage also minimal with no important increase from 10→70 VMs. Attributed to optimized MP source code and the PyPy JIT compiler. Paper states EMMCS is "in early stages of development" needing improvement in optimization and features; roadmap includes ML-based analysis/early detection and a graphical UI to replace the limited management console.

## KEY FACTS
- Exact name: "EMMCS"; paper title expansion "An Edge Monitoring Framework for Multi-Cloud Environments using SNMP" (Khoudali, Benzidane, Sekkaki; Hassan II University, Casablanca).
- Venue/date: IJACSA Vol. 10 No. 1, 2019, pp. 619–629; DOI 10.14569/IJACSA.2019.0100178; open-access PDF at thesai.org.
- Scope: multi-cloud (AWS + Azure CSPs, native OpenStack orchestrator support); edge-placed monitoring to cut latency/bandwidth vs central server.
- Architecture: MP (Management Proxy) at each cloud boundary does edge processing; MMS (Monitoring Management Service) central/on-prem/cloud; internal services SUM, AIM, DP; RESTful APIs per microservice; scripts mms-mgmt-cli.py and test-mass-schedule.py; built with PyPy + Falcon.
- Telemetry: SNMP agents on each VM; resource-state metrics + QoS statistics via OIDs; metrics/QoS only — NO logs, NO traces.
- Multi-tenancy: NOT addressed — zero "tenant/tenancy" mentions in full text; verdict not applicable/not found.
- Multi-layer monitoring: NOT claimed for EMMCS — "layer/cross-layer" appears only re: related works [9] Zeginis 2013 and [10] CLAMS; EMMCS contributes edge SNMP VM/QoS monitoring, not an explicit IaaS/PaaS/SaaS layer model; verdict not established/not found.
- Open-source at early 2022: NO public code release/repo/license found; research prototype only.
- Performance: MP CPU and memory stayed minimal scaling 10→70 VMs per CSP (sysstat-measured); EMMCS self-described as early-stage.
- Prohibited Usman et al. IEEE Access 2022 observability survey was NOT used for any statement here.

## Summary
Full-text verification of the EMMCS IJACSA 2019 paper: edge/multi-cloud SNMP metrics-only framework (MP+MMS microservices); zero tenant/tenancy mentions; multi-layer language appears only re: related works (Zeginis 2013, CLAMS), not EMMCS itself; no public code release found as of early 2022.

## Sources
- [primary] https://thesai.org/Downloads/Volume10No1/Paper_78-EMMCS_An_Edge_Monitoring_Framework.pdf (published: 2019-01-31)
- [official] https://doi.org/10.14569/IJACSA.2019.0100178 (published: 2019-01-31)
