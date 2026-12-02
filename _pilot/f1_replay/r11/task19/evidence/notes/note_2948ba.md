# ## Independent ENUMERATIVE SOURCE for academic monitoring/observability systems (verified, non-prohibited)

## Metadata
- **Note ID**: `2948ba`
- **Task ID**: `T3`
- **Tags**: `enumerative-source`, `survey`, `fog-monitoring`, `taxonomy`, `open-source-table`, `corroboration`
- **Quality Score**: 95/100
- **Created**: 2026-11-26T05:00:21

## Content
## Independent ENUMERATIVE SOURCE for academic monitoring/observability systems (verified, non-prohibited)

**Source:** arXiv:2206.07091v2 — "Monitoring Fog Computing: a Review, Taxonomy and Open Challenges" (Dirk Bermbach and co-authors; TU Berlin / Offenburg area fog-research group). URL https://arxiv.org/html/2206.07091v2 . Year of the review: **2022** (its Table 3 row reads "This Work | 2022"). This is an *independent* survey — it does NOT cite or rely on the prohibited Usman et al. IEEE Access survey, and it was used here only as an allowed enumerative cross-check.

**Methodology (verbatim).** Databases: "Scopus, Web of Science, ACM Digital Library and IEEE Xplore Library". Search string: "(Fog OR Edge) AND (Monitor* OR Observability)". Inclusion criteria: peer-reviewed primary works; English; publication date starting in 2012 (year of first fog computing publication, Bonomi et al. 2012); works presenting solutions, architectural models, techniques or methods applied to monitoring in fog computing. Funnel: "the duplicates were removed and the **791** remaining studies were filtered based on keywords, titles and abstracts. The resultant set was composed of **75** works. Finally, after reading and analyzing the full text of the remaining studies, we selected the **10** works that are detailed in this paper."

**Taxonomy dimensions used to classify each system** (this defines the criterion for "multi-layer monitoring"): purposes; control topology (centralized / hierarchical / P2P); communication model (push/pull/hybrid); frequency (periodic/event); **layers monitored (Infra / Platform / Service)**; data processing (filtering / aggregation / none); intrusiveness (active/passive); scalability; adaptivity; standardization; license/open-source; readiness to compose a fog service orchestrator. Note: **tenancy/multi-tenancy is NOT one of the taxonomy dimensions** — which is why "multi-tenancy" verdicts must come from each system's own paper, not from this review.

**Table 2 of the review — complete verbatim enumeration (Paper | Year | Open-source | Strengths | Weaknesses):**
| FMonE | 2018 | Yes | Modularity, flexible architecture, real testbed | Not adaptive, specific for Marathon |
| Pymon | 2017 | Yes | Simple, focused on monitoring, lightwheighted | Low feature set |
| Prometheus | 2018 | Yes | Multiple evaluations, full featured, modularity, standardized | (none listed) |
| Osmotic | 2018 | No | (none listed) | Limited feature set, osmotic only, may not scale |
| SCB | 2019 | No | Simple, focused on monitoring, lightwheighted | Infrastructure only, no data processing |
| Mobile | 2018 | No | Derived from Sensu, | Require resource-rich nodes, may not scale |
| Fogmon | 2022 | Yes | Adaptivity, close to be ready for orchestration | Infrastructure only |
| Switch | 2018 | Yes | Close to be ready for orchestration | Low feature set, may not scale |
| TEEMon | 2020 | Yes | Same as Prometheus | May not scale |
| Rule Based | 2019 | No | Adaptivity, flexible configuration | Low feature set, may not scale |

**Section-by-section named systems (all with their originating citations, verbatim reference strings):**
- §5.1 **FMonE** — Brandón, Á., Pérez, M. S., Montes, J., & Sanchez, A. (2018). "Fmone: A flexible monitoring solution at the edge." *Wireless Communications and Mobile Computing*, 2018. GitHub: https://github.com/Brandonage/execo-utilities-g5k (accessed June 2022). Layers: infrastructure+platform+service; pull+push; centralized+hierarchical; filtering.
- §5.2 **PyMon** (Großmann & Klug / Großmann & Schenk lineage), 2017, open source.
- §5.3 **Prometheus Stack** — [Prometheus, 2022]; centralized, pull (push via gateway), infra+platform layers, aggregation; "Metric exchange format defined by Prometheus was the basis to create OpenMetrics"; available on GitHub.
- §5.4 **Osmotic Monitoring** — Souza, A., Cacho, N., Noor, A., Jayaraman, P. P., Romanovsky, A., & Ranjan, R. (2018). "Osmotic monitoring of microservices between the edge and cloud." IEEE HPCC/SmartCity/DSS 2018, pp. 758–765. "It is an extension of CLAMBS [Alhamazani et al., 2015], a microservice multi-cloud performance monitoring tool." Centralized, push, periodic, **infrastructure layer only**, no data-processing features; agents on IoT devices report to a Manager running in the cloud; evaluated CPU/latency/memory in six scenarios (three cloud, three fog), comparing one-container-many-microservices vs one-container-per-microservice; microservices kept at fixed positions despite osmotic migration capability; overhead/scalability not assessed; open-source = No.
- §5.5 **SCB (Support and Confidence Based) Monitoring** — Battula et al., 2019; hierarchical, push/pull/hybrid, infra only, resource-usage optimization via confidence prediction from historical data; Java prototype in a fog emulator with a real-time traffic use case.
- §5.6 **Monitoring for Fog and Mobile Cloud** ("Mobile") — Mourlin & Mahmoudi, 2018; MCC/Cloudlet architecture, IEEE 1451 sensor communication, Virtual Device Representation ("digital twin"), implemented with **Sensu** + **Graphite** + **Grafana**; centralized; collects metrics **and logs** (the ONLY log-collecting proposal of the ten); infra+platform+service layers; filtering + aggregation.
- §5.7 **FogMon** — Brogi et al., 2019 and Forti et al., 2021; lightweight hierarchical **P2P** monitoring tool, agent per fog node measuring hardware resource use and end-to-end network QoS, auto-detects attached IoT devices, adapts its P2P overlay, differential updates; infra layer only; GitHub [FogMon, 2020]. **Adaptive FogMon** — Colombo et al., 2022: adds a lightweight rule-based expert system with two countermeasures (i) Indicators Selection (reduce number of collected metrics) and (ii) Rate (modify metric delivery frequency); saved energy/resources at cost of larger memory usage; also on GitHub.
- §5.8 **Switch** — Taherizadeh et al., 2018b / Taherizadeh & Stankovski, 2019; MAPE-K (Monitor-Analyze-Plan-Execute over a shared Knowledge) capillary distributed computing architecture; collectors built on the non-intrusive **StatsD** protocol; server stores data in **Cassandra** (open-source TSDB); Docker-based, lightweight, multi-platform; alarm-trigger component creates events/notifications; GitHub [Switch, 2018].
- §5.9 **TEEMon** — Krahn, R., Dragoti, D., Gregor, F., Quoc, D. L., Schiavoni, V., Felber, P., Souza, C., Brito, A., & Fetzer, C. (2020). "Teemon: A continuous performance monitoring framework for TEEs." *Proceedings of the 21st International Middleware Conference*, pp. 178–192. Trusted Execution Environment monitoring; integrates with **Prometheus** and **Grafana**; optimized for Docker/Kubernetes deployments; four core components: performance metrics exporters, aggregator, analyzer, visualizer; centralized, pull, periodic-or-event; infra layer only; filtering + aggregation; GitHub [TEEMon, 2020].
- §5.10 **Rule Based** — Bali & Gherbi, 2019; container-technology-targeted; worker/master nodes; worker modules = Metrics collector, Rules updater, Analyzer; centralized, push, periodic-or-event; infra+platform layers; filtering.

**Cross-cutting findings relevant to telemetry types (verbatim):** "Observability and the management of instrumentation domains (Section 3) other than metrics are recent themes in the monitoring context. **Only one out of ten analyzed proposals collect logs** [Mourlin & Mahmoudi, 2018]. **None of them collect traces.** Logs and traces are related to white-box monitoring..." Also: "none of the works had the purpose of generating accurate bills"; "centralized is the most used control topology"; most common profile = "performance monitoring, a centralized topology with the monitoring agent collecting infrastructure metric values, in an active manner, sending them periodically to monitoring server using push communication model and partially addressing fog service orchestration needs." Proposals fully meeting orchestrator needs: Prometheus, Mourlin & Mahmoudi (Mobile/Sensu), Battula (SCB), Bali & Gherbi (Rule Based).

**Other taxonomies/surveys enumerated in its §6 (allowed secondary pointers):** Aceto et al. 2013; Ward & Barker 2014 (domains: architecture, communication mechanism, collection mechanism, environment monitored, use-case); Syed et al. 2017 (adds monitoring perspective user×provider, type of cloud public×private, license open-source×commercial); Abderrahim et al. 2017 (topology centralized/hierarchical/P2P + functional decomposition granularity); Taherizadeh et al. 2018a (four levels: VMs, containers, network connections, applications); da Rosa Righi et al. 2019 (global management view: system monitoring + resource management + load prediction); Abreha et al. 2021 (Architecture / Requirements / Design Parameters: Topology, Data, Frequency Sampling, Network Bandwidth). Additional multi-tenant monitoring work cited elsewhere: **DARGOS** — Povedano-Molina et al., FGCS 2013, 29, 2041–2056, "A highly adaptable and scalable monitoring architecture for multi-tenant Clouds".

## NAMES MENTIONED
(full inventory of named systems/tools appearing in arXiv:2206.07091v2)
FMonE; PyMon; Prometheus Stack; Prometheus; OpenMetrics; Osmotic Monitoring; CLAMBS; SCB (Support and Confidence Based Monitoring); Monitoring for Fog and Mobile Cloud; Sensu; Graphite; Grafana; FogMon; Adaptive FogMon; Switch; StatsD; Cassandra; MAPE-K; TEEMon; Kubernetes; Docker; Rule Based; Marathon; Grid5000; execo-utilities-g5k; Mesos/Marathon; Fixstream (not in this review); DARGOS; Bonomi et al. 2012 (fog definition); Ward & Barker; Syed et al.; Abderrahim et al.; Taherizadeh et al.; Abreha et al.; Aceto et al.; da Rosa Righi et al.

## KEY FACTS
- Enumerative source identified: arXiv:2206.07091v2 "Monitoring Fog Computing: a Review, Taxonomy and Open Challenges", published 2022, independent of the prohibited Usman et al. IEEE Access 2022 survey.
- Review funnel: search string "(Fog OR Edge) AND (Monitor* OR Observability)" over Scopus, Web of Science, ACM DL, IEEE Xplore → 791 deduplicated studies → 75 after title/abstract filter → 10 fully analysed fog monitoring proposals.
- Ten enumerated systems with year and open-source flag: FMonE 2018 Yes; PyMon 2017 Yes; Prometheus 2018 Yes; Osmotic 2018 No; SCB 2019 No; Mobile 2018 No; Fogmon 2022 Yes; Switch 2018 Yes; TEEMon 2020 Yes; Rule Based 2019 No.
- Multi-layer criterion used by this review = layers monitored ∈ {Infra, Platform, Service}; only FMonE and the Mobile/Sensu proposal cover all three; FogMon, TEEMon, SCB, Osmotic are infrastructure-only.
- Telemetry finding: exactly 1 of 10 proposals collects logs (Mourlin & Mahmoudi 2018); 0 of 10 collect traces ⇒ metrics dominate fog-monitoring academic systems.
- Multi-tenancy is NOT a dimension of this taxonomy, so tenancy verdicts must come from each system's own paper (as done for SmartX MVF, which does carry tenant tags).
- Of the five requested names, this independent source directly corroborates **FMonE** (§5.1, dedicated subsection) and **CLAMBS** (§5.4, as the base of Osmotic Monitoring, citing Alhamazani et al. 2015 IEEE TCC 7:48–61). It does NOT enumerate EMMCS, ZerOps4E, or SmartX MVF — those were verified from their own primary sources instead.
- Originating citation strings recovered verbatim for FMonE (WCMС 2018), Osmotic Monitoring (HPCC/SmartCity/DSS 2018, pp. 758–765), TEEMon (Middleware 2020, pp. 178–192), Alhamazani et al. 2015 (IEEE Transactions on Cloud Computing, 7, 48–61), FogMon/Adaptive FogMon (Brogi et al. 2019; Forti et al. 2021; Colombo et al. 2022), Switch (Taherizadeh & Stankovski 2019).

## Summary
arXiv:2206.07091v2 (Bermbach et al., 2022) is a usable independent enumerative source listing ten fog/edge monitoring systems (FMonE, PyMon, Prometheus Stack, Osmotic, SCB, Mobile/Sensu, FogMon, Switch, TEEMon, Rule Based) with years, open-source flags and layer coverage, corroborating FMonE and CLAMBS without relying on the prohibited survey.

## Sources
- [secondary] https://arxiv.org/html/2206.07091v2 (published: 2022-06-14)
- [secondary] https://arxiv.org/abs/2206.07091 (published: 2022-06-14)
