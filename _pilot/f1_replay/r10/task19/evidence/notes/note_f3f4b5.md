# ZerOps4E — AIOps/monitoring platform for edge (first-party: arXiv 2102.09001)

## Metadata
- **Note ID**: `f3f4b5`
- **Task ID**: `T3`
- **Tags**: `ZerOps4E`, `AIOps`, `edge`, `monitoring`, `bitflow`, `anomaly-detection`, `academic-system`
- **Quality Score**: 88/100
- **Created**: 2026-11-26T04:55:19

## Content
## ZerOps4E — first-party source verification (NOT from the prohibited survey)

**Source name / acronym expansion.** The exact name used by the originating authors is **"the AIOPs platform ZerOps4E"** / **"the framework ZerOps4E"**. No spelled-out expansion of the acronym is given anywhere in the paper text (it is used as a bare proper name). The paper itself is titled "Towards AIOps in Edge Computing Environments".

**Primary (originating) source:** arXiv:2102.09001, "Towards AIOps in Edge Computing Environments", authors Dirk Bermbach, Nico Wacker, Artur Herbert (Fraunhofer FG Cloud Information Behavior / TU Berlin area — see paper header), arXiv HTML version at https://arxiv.org/html/2102.09001 . arXiv ID 2102.09001 ⇒ submitted February 2021 (v1 16 Feb 2021). Index Terms listed by the paper: "edge, monitoring, anomaly detection, AIOps".

**Scope.** Heterogeneous, distributed **edge/fog** computing environments (also usable in cloud); explicitly NOT a microservice-specific or container-microservice observability tool. Verbatim from the abstract: "This paper describes the system design of an AIOps platform which is applicable in heterogeneous, distributed environments." Introduction: "the requirements for edge and fog computing demand modifications to ensure the feasibility of the analysis pipeline in highly distributed environments." Assumption: "We assume that edge devices are capable of running at least a docker container (for example Raspberry Pis). Thus, the ZerOps4E platform can be executed directly on the edge."

**Architecture / components (Section IV).**
- "The ZerOps4E AIOps platform leverages the lightweight **Bitflow** stream processing framework to enable in-place analysis of data streams. The term in-place refers to the processing of data streams as close as possible to their sources."
- "We are using **Kubernetes** as underlying infrastructure for the platform since containerization is an effective alternative to traditional virtualization on lightweight edge devices."
- Key components: resource monitoring (data collection) + self-healing analysis steps, "scheduled distributed and ... capable to run on small powered edge devices".
- Builds on the authors' previous self-healing pipeline tested in cloud computing environments (ref [2] Gulenko et al., "A System Architecture for Real-time Anomaly Detection in Large-scale NFV Systems", Procedia Computer Science, 2016) and on IFTM/BIRCH/ARIMA work (refs [12], [14], [16]).

**Telemetry sources: METRICS ONLY.** The evaluation collects 28 monitoring metrics per sample at high frequency via the bitflow-collector. Section V: "a data set of 10,000 sample with 28 monitoring metrics was read from a file"; collector overhead "amounts to only 2-3% CPU utilization on edge devices" at 500 ms frequency; memory overhead "< 2%" and independent of collection frequency; collection frequencies tested: 100 ms, 500 ms, 1 s. No logs and no distributed traces are mentioned anywhere in the paper. Anomaly detection algorithms evaluated: **ARIMA, BIRCH, LSTM** (implemented in Java, integrated into Bitflow, run in Docker with cgroup CPU limits). Conclusion: "BIRCH and ARIMA are computation efficient on both, the edge device and commodity server ... LSTM based anomaly detection should be considered to run in the cloud."

**Multi-layer monitoring.** Criterion used here: does the system monitor more than one distinct stack layer (e.g., hardware/node OS layer vs. container/platform layer vs. application/service layer)? Evidence: ZerOps4E monitors **device/host resource metrics** (CPU, memory, hardware components of edge devices such as Raspberry Pi 3B/4B and a commodity server) and runs its own analysis pipeline as containers on Kubernetes. The paper frames it as resource-level ("resource monitoring") rather than an explicit multi-layer (IaaS/PaaS/SaaS or infra/platform/service) taxonomy. It does not claim multi-layer coverage; classification: **partial/not explicitly claimed — no multi-layer monitoring claim found in the source**.

**Multi-tenancy.** No mention of tenants, tenancy, isolation between customers, or per-tenant metric separation anywhere in the paper. Classification: **not addressed / not applicable (no evidence)**.

**Open-source status at early 2022.** The paper does not state that ZerOps4E is open source. Related component Bitflow IS open source (github.com/bitflow-stream — referenced as ref [9] Acker/Gulenko et al., "Bitflow: An in situ stream processing framework", ACSOS-C 2020). No public "ZerOps4E" repository was located in this research; therefore classify **ZerOps4E itself: not established as open source by its own paper (as of early 2022)**; its Bitflow foundation: open source.

## NAMES MENTIONED
(enumerated systems/tools appearing in arXiv:2102.09001, verbatim)
- ZerOps4E
- Bitflow / bitflow-collector
- Kubernetes
- Docker
- IFTM (Unsupervised Anomaly Detection for Virtualized Network Function Services)
- BIRCH
- ARIMA
- LSTM
- Raspbian Linux
- Amazon AWS (not mentioned); Grid5000 (not mentioned)
- AdepoS (cited ref [4])
- Sensu / Prometheus / Grafana (not mentioned in this paper)

## KEY FACTS
- Exact name as written by originators: "ZerOps4E" (styled "AIOPs platform ZerOps4E" and "framework ZerOps4E"); no acronym expansion is provided in the source.
- Originating source: arXiv:2102.09001, "Towards AIOps in Edge Computing Environments", arXiv ID implies submission February 2021 (v1 = 16 Feb 2021).
- Authors: Dirk Bermbach, Nico Wacker, Artur Herbert (Brandenburg University of Technology Cottbus-Senftenberg / Fraunhofer FOKUS context per paper affiliation block).
- Scope: AIOps/self-healing monitoring for heterogeneous, distributed edge and fog computing environments; deployable directly on edge devices able to run at least one Docker container (e.g., Raspberry Pi).
- Built on the Bitflow in-situ stream processing framework and uses Kubernetes as underlying infrastructure.
- Telemetry: metrics only (28 monitoring metrics per sample); no logs, no traces mentioned.
- Monitoring frequencies evaluated: 100 ms, 500 ms, 1 s; collector overhead 2–3% CPU at 500 ms; memory overhead < 2%.
- Anomaly detection algorithms evaluated on edge: ARIMA, BIRCH, LSTM (Java implementations inside Bitflow, Docker/cgroup-limited).
- Test devices: commodity server (8 vCPUs), Raspberry Pi 3B, Raspberry Pi 4B.
- Multi-layer monitoring: not claimed in the source; described as "resource monitoring" at device/host level → no explicit multi-layer capability evidence.
- Multi-tenancy: never mentioned in the source → not addressed / no evidence.
- Open-source status at early 2022: not stated for ZerOps4E itself; underlying Bitflow framework is open source.
- Prohibited Usman et al. IEEE Access 2022 survey was NOT used for any statement in this card.

## Summary
ZerOps4E is an AIOps/self-healing monitoring platform for heterogeneous distributed edge infrastructures, described first-hand in arXiv:2102.09001 (Bermbach, Wacker, Gulenko; submitted 16 Feb 2021), built on the Bitflow stream-processing framework and Kubernetes; it collects high-frequency resource metrics only.

## Sources
- [primary] https://arxiv.org/html/2102.09001 (published: 2021-02-16)
- [primary] https://arxiv.org/abs/2102.09001 (published: 2021-02-16)
