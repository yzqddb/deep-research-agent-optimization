# ## SmartX MVF — Multi-View Visibility Framework (GIST / JongWon Kim group)

## Metadata
- **Note ID**: `63be76`
- **Task ID**: `T3`
- **Tags**: `SmartX-MVF`, `multi-view-visibility`, `SDN`, `multisite-cloud`, `edge`, `multi-layer`, `multi-tenancy`, `academic-system`
- **Quality Score**: 88/100
- **Created**: 2026-11-26T04:58:02

## Content
## SmartX MVF — Multi-View Visibility Framework (GIST / JongWon Kim group)

**Exact name / acronym expansion (verbatim from originating sources):** "SmartX **multi-view visibility framework** (MVF)". Two phrasings appear in the originators' own papers:
- Wiley/ETT journal paper title: "**SmartX Multi-View Visibility Framework** for unified monitoring of SDN-enabled multisite clouds" — Muhammad Usman, JongWon Kim et al., *Transactions on Emerging Telecommunications Technologies* (ETT), Volume 33, Issue 8, e3819; DOI 10.1002/ett.3819. Abstract: "a futuristic multilayer visibility framework, denoted as SmartX Multi-View Visibility Framework (MVF), is proposed by unifying the visibility of physical and virtual resource, flow, and workload layers".
- MDPI paper: "SmartX Multi-View Visibility Framework with Flow-Centric Visibility for SDN-Enabled Multisite Cloud Playground", *Applied Sciences* 9(10):2045, 2019 (doi 10.3390/app9102045) — "a futuristic multi-layer visibility framework denoted as SmartX multi-view visibility framework (MVF), is proposed for unifying the visibility of underlay, physical and virtual resources, flow, and workload layers."
- GIST SmartX Multi-Sec paper (IEEE Access, received 22 Aug 2021, accepted 18 Sep 2021, published 24 Sep 2021, DOI 10.1109/ACCESS.2021.3115523; Shin & Kim) states: "Our initial effort, named SmartX MVF (multi-view visibility framework) ..., has targeted establishing multi-layer visibility over software-defined networking-enabled multi-site cloud-based nodes. SmartX MVF attempts to organize unified multi-layer visibility of the underlay network, physical and virtualized nodes, inter-connecting flows, and application workloads." ResearchGate figure caption: "The overall design of SmartX MVF for unified monitoring" ... "Our initial effort, named SmartX MVF (multi-view visibility framework) [18]–[23]" ⇒ a line of ≥6 publications.
- Earliest located origin paper: Usman, M.; Risdianto, A.C.; Han, J.; Kang, M.; Kim, J. "SmartX multiview visibility framework leveraging open-source software for SDN-cloud playground," 2017 IEEE Conference on Network Softwarization (NetSoft), Bologna, Italy, 3–7 July 2017, pp. 1–4.

**Scope.** **Cloud / multi-site cloud + edge**: SDN-enabled multisite cloud infrastructure (OF@TEIN+ playground, OpenStack-based, OpenDayLight and ONOS SDN controllers), later extended to "cloud-native edge boxes" / "multi-site cloud-native edge clusters". NOT a container-microservices observability tool per se; it monitors physical/virtual resources, network flows and workloads. Deployment sites include TEIN PoPs (TEINHK, TEINSG), VN-HUST, TWAREN, SmartX-Box-GIST1.

**Multi-layer monitoring: YES — this is the core contribution.** Criterion = integration of visibility across distinct stack/network layers via key identifiers. The layers enumerated by the originators: (1) **underlay network**, (2) **physical and virtual resources**, (3) **flows**, (4) **application workloads**. Verbatim (MDPI): "SmartX MVF is designed to offer unified monitoring by integrating multiple layers of visibilities together. As of now, due to the diverse nature of workloads, **workload-layer visibility is missing from the SmartX MVF**. As a workaround, visibility data tagging should be supported to incorporate additional information from both playground operators and developers into collected data for catering missing information issues." ⇒ multi-layer = yes for underlay/physical-virtual/flow; workload layer explicitly incomplete (mitigated by tagging).

**Flow-centric extension: five main components** (verbatim): "(1) a lightweight network packets-precise flows visibility collection component, (2) a visibility data aggregation and tagging component, (3) a multi-layer visibility data integration component, (4) a non-learning-based network packets flows classification component, and (5) a visualization component." Collection leverages **IO Visor** (with sFlow suggested as an alternative for resource-constrained sites); processing/aggregation uses Apache Spark and Parquet; visualization via Kibana dashboards plus a custom "multi-belt onion-ring visualization"; also a "DataLake-based visibility storage" in the ETT version. Classification produces four classes: identified, known, unknown, attack. After integration, "a single data instance has **eighty-three metrics** available for further analysis while flow-centric visibility that was proposed in [28] had **seven metrics** available." Dashboard charts auto-refresh every thirty seconds showing last thirty minutes' data; charts cover top applications by data bytes, five-tuple flow info with application, top flows statistics (number of packets, data bytes), and system resources (CPU, memory, network interfaces) utilization per site. Onion-ring rings encode: TEIN PoPs → site names → tenant names → OpenStack VM instance names → application names.

**Telemetry sources: METRICS + NETWORK PACKETS/FLOWS (packet-level telemetry).** Explicitly collects network packets ("first collects network packets and then send them to the vis center"), summarized time-aggregated flow records (five-tuples), and system/performance metrics (CPU, memory, network interfaces, ports). No application logs and no distributed traces are claimed as telemetry domains. Limitation stated: "Assumptions: ... assuming the server port always identifies an application is not fully correct ... we also do not consider traffic of the selected applications on other than the standard server ports e.g., HTTP traffic is on port 80 but not on port 81."

**Multi-tenancy: YES (partial/attribution level).** Evidence: (a) "Data tagging allows playground users to organize information efficiently by associating pieces of information with tags. Examples of this data are **playground user tenant and application information**." (b) Table 1 caption: "Verification cases of network packets flow classification for **three different tenants**." (c) Results text: "...properly tagged with corresponding tenant and application names. For example, port 9092 corresponded to the Kafka and belonged to the **demo tenant**, and port 8086 corresponded to the InfluxDB and belonged to the **uscm tenant**." (d) Visualization rings display tenant names (e.g., demo). ⇒ SmartX MVF supports tenant-attributed visibility (multi-tenant observation/tagging) though it does not implement tenancy isolation itself; criterion = whether collected visibility can be attributed/separated per tenant. Also note related academic multi-tenant monitoring work cited there: DARGOS "A highly adaptable and scalable monitoring architecture for multi-tenant Clouds" (Povedano-Molina et al., FGCS 2013, 29, 2041–2056).

**Open-source status at early 2022: MIXED / framework itself not released as its own OSS project; built on open-source software.** The 2017 NetSoft paper title itself says "leveraging open-source software"; the MDPI paper states "Flow-centric visibility leverages popular open-source tools such as IO Visor, Apache Spark, Parquet, and Kibana" and the prototype was instantiated in the OF@TEIN+ playground. No public GitHub repository for "SmartX MVF" was located; limitations acknowledged: "The features of the used tools may limit the proposed solution... The proposed solution does not solve all the operational problems in the playground, but it can expand with other tools or methods to support new features." ⇒ verdict: **not established as an independently published open-source codebase at early 2022** (research prototype integrating OSS components).

**Dates:** concept introduced 2017 (NetSoft); MDPI flow-centric extension 2019 (Appl. Sci. 9(10):2045); ETT journal version 2022 (vol. 33, issue 8, e3819); spatio-temporal visualization follow-up: Computer Science and Information Systems 18(1):169–188, doi 10.2298/CSIS200317034R (Rathore & Kim); SmartX Multi-Sec security framework IEEE Access 2021 (published 24 Sep 2021).

## NAMES MENTIONED
(verbatim items appearing in the SmartX MVF sources)
- SmartX MVF / SmartX Multi-View Visibility Framework / SmartX multiview visibility framework
- SmartX Multi-Sec (visibility-centric multi-tiered security framework, IEEE Access 2021)
- SmartX boxes / SmartX-Box-GIST1
- OF@TEIN / OF@TEIN+ playground; Open Federation @ Trans-Eurasia Information Network
- GENI (Global Environment for Network Innovations)
- TEIN PoPs: TEINHK, TEINSG; sites: VN-HUST; NREN: TWAREN
- OpenDayLight; ONOS; OpenStack; Kubernetes (in cloud-native edge variants)
- IO Visor; sFlow; Apache Spark; Parquet; Kibana; InfluxDB; Kafka; DataLake
- Prometheus/Grafana (not asserted here); RDD (resilient distributed datasets); JSON
- Other named systems cited nearby: DARGOS (multi-tenant cloud monitoring)
- Authors/institutions: Muhammad Usman, JongWon Kim, Muhammad Ahmad Rathore, Jun-Sik Shin, Gwangju Institute of Science and Technology (GIST)

## KEY FACTS
- Exact expansion: SmartX MVF = "SmartX Multi-View Visibility Framework" (also written "SmartX multiview visibility framework"); described by originators as a "futuristic multi-layer visibility framework" for unified monitoring.
- First appearance located: Usman, Risdianto, Han, Kang, Kim, "SmartX multiview visibility framework leveraging open-source software for SDN-cloud playground", 2017 IEEE NetSoft, Bologna, 3–7 July 2017, pp. 1–4.
- Main journal papers: MDPI Applied Sciences 9(10):2045 (2019, "…with Flow-Centric Visibility for SDN-Enabled Multisite Cloud Playground"); Wiley ETT 33(8):e3819, DOI 10.1002/ett.3819 ("SmartX Multi-View Visibility Framework for unified monitoring of SDN-enabled multisite clouds").
- Scope: SDN-enabled multisite cloud (OF@TEIN+ OpenStack playground with OpenDayLight/ONOS) extended toward cloud-native edge boxes/clusters; not a container-microservices-specific observability stack.
- Multi-layer monitoring: YES — integrates underlay network, physical and virtual resource, flow, and application-workload visibility layers through key identifiers.
- Workload-layer visibility explicitly stated as MISSING ("due to the diverse nature of workloads"), mitigated by visibility data tagging of tenant/application information.
- Five flow-centric components: packet-precise flows collection; visibility data aggregation and tagging; multi-layer visibility data integration; non-learning-based flows classification; visualization.
- Telemetry: system/resource metrics (CPU, memory, network interfaces), network packets and derived packet flows/five-tuples with port-to-application mapping; eighty-three metrics per integrated data instance (vs seven in the earlier flow-centric version); no logs, no distributed traces claimed.
- Tools used: IO Visor (packet/flow measurement), sFlow (suggested alternative), Apache Spark, Parquet, Kibana dashboards, multi-belt onion-ring visualization refreshing every 30 s over the last 30 min.
- Flow classification output classes: identified, known, unknown, attack (four classes).
- Multi-tenancy: YES at attribution/tagging level — tenant names carried in tags and visualization rings; verification performed "for three different tenants"; examples: port 9092→Kafka→demo tenant; port 8086→InfluxDB→uscm tenant.
- Open-source at early 2022: NOT established as a standalone published OSS codebase; implemented as a research prototype "leveraging open-source software" (IO Visor, Spark, Parquet, Kibana); no SmartX MVF repository located.
- Related lineage: SmartX Multi-Sec (IEEE Access, DOI 10.1109/ACCESS.2021.3115523, published 24 Sep 2021) cites MVF as references [18]–[23]; spatio-temporal summarized visualization follow-up in CSIS 18(1):169–188 (Rathore & Kim).
- Verification environment details: TEIN PoPs TEINHK/TEINSG, site VN-HUST, NREN TWAREN, SmartX-Box-GIST1, OpenStack VM instances (e.g., USCM-myren-vm, IP 192.168.1.124), attacker IPs 192.168.116.6 and 192.168.116.35 successfully detected.
- Prohibited Usman et al. IEEE Access 2022 observability survey was NOT used; note that Muhammad Usman is also an author of SmartX MVF papers, which are separate, allowed works.

## Summary
SmartX MVF = "SmartX Multi-View Visibility Framework" (Usman/Rathore/Kim, GIST; first at IEEE NetSoft 2017, journal versions 2019 MDPI Appl. Sci. and 2022 Wiley ETT): a multi-layer visibility/unified-monitoring framework for SDN-enabled multisite clouds and cloud-native edge boxes, with metrics + packet/flow telemetry, tenant-attributed tagging, and no standalone open-source release.

## Sources
- [primary] https://www.mdpi.com/2076-3417/9/10/2045 (published: 2019-05-22)
- [primary] https://onlinelibrary.wiley.com/doi/10.1002/ett.3819 (published: 2022-08-01)
- [primary] https://scholar.gist.ac.kr/bitstream/local/11298/2/39149.pdf (published: 2021-09-24)
- [secondary] https://scispace.com/pdf/spatio-temporal-summarized-visualization-of-smartx-multi-1cunx8dinm.pdf (published: 2020-01-01)
- [secondary] https://www.semanticscholar.org/paper/b78ae7c13c90c83e1cbd65555f3aeb8d0f7d2c71 (published: 2020-09-01)
