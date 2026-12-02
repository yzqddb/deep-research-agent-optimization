# ## CLAMBS — Cross-Layer Multi-Cloud Application Monitoring and Benchmarking as-a-Service

## Metadata
- **Note ID**: `33ef95`
- **Task ID**: `T3`
- **Tags**: `CLAMBS`, `CLAMS`, `multi-cloud`, `cross-layer`, `QoS`, `benchmarking`, `monitoring`, `academic-system`
- **Quality Score**: 90/100
- **Created**: 2026-11-26T04:57:15

## Content
## CLAMBS — Cross-Layer Multi-Cloud Application Monitoring and Benchmarking as-a-Service

**Exact acronym expansion (from the originating paper's abstract, verbatim):** "This paper proposes, develops and validates CLAMBS—**Cross-Layer Multi-Cloud Application Monitoring and Benchmarking as-a-Service** for efficient QoS monitoring and benchmarking of cloud applications hosted on multi-clouds environments."

**Originating sources (two versions by the same group; note the acronym drift):**
1. Earlier conference version named **CLAMS**: "CLAMS: Cross-Layer Multi-Cloud Application Monitoring-as-a-Service Framework", Khalid Alhamazani (UNSW), Rajiv Ranjan (CSIRO), Karan Mitra (Luleå University of Technology), Prem Prakash Jayaraman (CSIRO), Zhiqiang (George) Huang (CSIRO), Lizhe Wang (Chinese Academy of Sciences), Fethi Rabhi (UNSW). 2014 IEEE International Conference on Services Computing (SCC), ISBN 978-1-4799-5066-9/14, DOI 10.1109/SCC.2014.45, pp. 283–290. PDF: https://rajivranjan.net/wp-content/uploads/2015/02/clams2014.pdf
2. Extended journal version named **CLAMBS**: Alhamazani, K., Ranjan, R., Jayaraman, P. P., Mitra, K., Liu, C., Rabhi, F., Georgakopoulos, D., & Wang, L. (2015). "Cross-layer multi-cloud real-time application QoS monitoring and benchmarking as-a-service framework." *IEEE Transactions on Cloud Computing*, vol. 7, pp. 48–61 (published online 2015; arXiv:1502.00206 submitted 1 Feb 2015, v2 revised 29 Apr 2015). Also IEEE TCC 2019/01 record 07126933. Index Terms: "cloud benchmarking, cloud computing; multi-clouds; cross-layer monitoring; QoS; prototyping".
3. Author thesis corroborating the CLAMBS name: UNSW repository (unsworks.unsw.edu.au), K. Alhamazani, 2016, "Cross-layer multi-cloud real-time application QoS monitoring and benchmarking as-a-service framework" — "The core contributions made by this thesis are the development of the CLAMBS framework and underlying monitoring and benchmarking techniques".

**Scope.** **Multi-cloud** (Amazon EC2/AWS + Microsoft Azure), **cross-layer across *-aaS service layers** (IaaS/PaaS/SaaS) — NOT edge and NOT microservices-specific. Independent review arXiv:2206.07091 calls it "a microservice multi-cloud performance monitoring tool" in one sentence (§5.4), but its Table 2 classifies the derived system "Osmotic" (2018) as fog-relevant while CLAMBS itself is described as the multi-cloud base; Souza et al. 2018 explicitly state "works such as CLAMBS model [9] enables efficient monitoring of services in a multicloud environment but lacks capability to monitor microservices at the edge."

**Multi-layer monitoring: YES — this is CLAMBS's defining feature.** Criterion = ability to monitor/benchmark components across the IaaS/PaaS/SaaS cloud service layers simultaneously and across providers. Verbatim (TCC abstract): "The major highlight of CLAMBS is its capability of monitoring and benchmarking individual application components such as databases and web servers, distributed across cloud layers (*-aaS), spread among multiple cloud providers." And: "In addition, a model for multi-layer monitoring in the cloud is presented. In this way, QoS parameters relevant for each cloud service layer are listed." (Souza et al. 2018 §II.) The paper motivates it: "most of the approaches are limited to one cloud provider and/or one cloud layer (IaaS/PaaS/SaaS)"; Amazon CloudWatch "typically monitor[s] the entire VM as a black box".

**Telemetry sources: METRICS / QoS parameter values only** (no logs, no traces). Collection via SNMP, SIGAR, HTTP and custom-built APIs. Specifics: "SNMP is used to retrieve the QoS values related to networking, number of packets in and out, route information and number of network interfaces. SIGAR is used to obtain access to low-level system information such as CPU usage, actual used memory, actual free memory, total memory and process specific information (e.g. CPU and memory consumed by a process)." New SNMP OIDs defined, e.g. CPU usage of a specific process (tomcat) = OID `.1.3.6.1.9.1.1.0.0`; process memory = `.1.3.6.1.9.1.1.0.1`. Also HTTP-based Restlet communication standard. Manager stores QoS statistics in a MySQL database. Benchmarking component measures Network Latency, Network Bandwidth, Network download speed, Network upload speed. Load generator implemented with the JMeter package (HTTP sampler and SQL sampler; loop controller, thread group). Table 1 of the TCC paper is titled "Monitoring across different layers" and lists per-process/system entries (e.g. Winlogon.exe / Windows Logon App. / System).

**Architecture.** Manager–agent approach, "cloud provider environments agnostic, i.e. making it compatible with any cloud provider". Components: Manager, Monitoring agent, Benchmarking agent. Pull model in the proof of concept: "the Manager is responsible to poll for QoS data from agents distributed across multiple cloud provider VMs. The manager uses a simple broadcasting mechanism for agent discovery. On booting, a discovery message is broadcasted to the known networks." Agents bound to unique ports (e.g., VM hosting 30 agents → ports 8000–8030). Benchmarking agents bootstrapped with the VMs, communicate over HTTP port 80, server component Apache Tomcat. Agent↔manager communication implemented using RESTful Web services and SNMP. Hierarchical option supported ("The benchmarking agent also is capable of handling requests from more than one sub-manger in case of hierarchal architecture are adopted where sub-manager and one super manager are in use"). RESTful-based APIs allow external services/applications to query monitoring and benchmarking data.

**Multi-tenancy: NO / not addressed.** No mention of tenants or multi-tenancy in the CLAMS 2014 paper or the CLAMBS TCC text located. What IS addressed instead is **multi-provider heterogeneity** ("heterogeneous, hybrid environments (different resources constraints and operating systems)") and interoperability across cloud providers. Classification: not applicable / not found in source.

**Experimental evaluation (both papers).** CLAMS 2014: agents and managers deployed on four VM instances (3 on AWS, 1 on Microsoft Azure); four scenarios with 5, 30, 50 and 85 agents; each scenario run for 30 minutes with a 1-second query frequency; manager CPU grew from 6.25% (5 agents) to 10.92% (85 agents); manager memory from 177.5 MB (5 agents) to 177.85 MB (85 agents); no crashes/malfunctions. CLAMBS TCC: Azure instance configured 768 MB main memory, 1 GHz CPU (shared virtual core), 64-bit platform; three data centers (Sydney, US-Virginia, Singapore); Manager in Sydney, one agent in US-Virginia, one in Singapore; Windows VMs; persistent storage via Amazon EBS and Windows Azure XDrive; benchmark files of 50 MB, 100 MB, 200 MB; workload = web multimedia application with search/indexing server (Tomcat web server + MySQL database).

**Open-source status at early 2022: NOT FOUND / no public repository identified.** Neither the CLAMS 2014 paper nor the CLAMBS TCC paper mentions open-source release or a code repository; they describe a "proof-of-concept implementation"/prototype only. No GitHub project named CLAMBS by these authors was located. Classification: proprietary/unreleased prototype research code ⇒ "not open source (no evidence of any public release)".

**Derived/extension system worth noting:** Souza et al. 2018, "Osmotic Monitoring of Microservices between the Edge and Cloud" (IEEE HPCC/SmartCity/DSS 2018, pp. 758–765; authors Arthur Souza, Nélio Cacho, Ayman Noor, Prem Prakash Jayaraman, Alexander Romanovsky, Rajiv Ranjan) is an explicit extension of CLAMBS adding PUSH communication between agent and manager, a generic "SmarAgent"/SmartAgent model extended by ProcessAgent, SystemAgent, NetworkAgent and DeviceAgent, targeting microservices migrating between cloud and edge. Per arXiv:2206.07091 Table 2, the Osmotic system is Open-source = **No** (year 2018), weaknesses "Limited feature set, osmotic only, may not scale".

## NAMES MENTIONED
(verbatim items appearing in the CLAMS/CLAMBS sources)
- CLAMS (2014 conference name) / CLAMBS (journal name)
- Amazon EC2 / Amazon AWS; Microsoft Azure / Windows Azure
- Apache Tomcat; MySQL; JMeter; Restlet (RESTful framework); SNMP; SIGAR; Elastic Block Store (EBS); XDrive; ONOS/OpenDayLight not in this paper
- Vieslaf framework (cited ref [9]); Monalytics [11]; CloudCop [3]; DARGOS (cited in other works)
- Future-work items: Distributed Hash Tables (DHT)-based decentralized messaging; logical multi-dimensional/spatial indices; Kernel Canonical Correlation Analysis; decision tree learning; quadratic response surface models; time series clustering
- Extension system: Osmotic Monitoring / Osmotic Computing (Villari, Fazio, Dustdar, Rana, Ranjan, IEEE Cloud Computing 2016)
- SmartAgent / SmarAgent, ProcessAgent, SystemAgent, NetworkAgent, DeviceAgent

## KEY FACTS
- Exact expansion: CLAMBS = "Cross-Layer Multi-Cloud Application Monitoring and Benchmarking as-a-Service" (IEEE TCC version, Alhamazani et al.); earlier conference form CLAMS = "Cross-Layer Multi-Cloud Application Monitoring-as-a-Service Framework" (IEEE SCC 2014, DOI 10.1109/SCC.2014.45, pp. 283–290).
- Journal version citation: IEEE Transactions on Cloud Computing, 2015 (vol. 7, pp. 48–61), arXiv:1502.00206 (submitted 1 Feb 2015, v2 29 Apr 2015); author thesis confirms CLAMBS naming (UNSW, 2016).
- Scope: multi-cloud (Amazon EC2/AWS + Microsoft Azure), cross-layer IaaS/PaaS/SaaS application QoS monitoring and benchmarking; explicitly NOT an edge/microservice-native system (Souza et al. 2018: CLAMBS "lacks capability to monitor microservices at the edge").
- Multi-layer monitoring: YES — defining capability; monitors/benchmarks individual application components (databases, web servers) distributed across cloud layers and providers; presents a multi-layer monitoring model listing QoS parameters per cloud service layer; paper Table 1 titled "Monitoring across different layers".
- Telemetry: metrics/QoS values only — retrieved via SNMP, SIGAR, HTTP and custom APIs; stored in MySQL; no logs, no traces.
- Custom SNMP OIDs documented: process CPU (tomcat) = .1.3.6.1.9.1.1.0.0; process memory = .1.3.6.1.9.1.1.0.1.
- Benchmarking metrics: Network Latency, Network Bandwidth, Network download speed, Network upload speed; load generation via JMeter (HTTP + SQL samplers); test file sizes 50 MB, 100 MB, 200 MB.
- Architecture: Manager + Monitoring agent + Benchmarking agent; pull/polling proof-of-concept with broadcast-based agent discovery; RESTful Web services + SNMP for agent↔manager communication; Apache Tomcat on agents (HTTP port 80); optional hierarchical sub-manager/super-manager; RESTful APIs expose data externally.
- Multi-tenancy: NOT addressed — no tenant/multi-tenancy language in either paper; the analogous claim is cloud-provider agnosticism/heterogeneity support.
- Overhead results: manager CPU 6.25%→10.92% and memory 177.5 MB→177.85 MB when scaling from 5 to 85 agents (30-minute runs, 1 s query interval); stable/scalable, no crashes.
- Testbed geography: Manager in Sydney; agents in US-Virginia and Singapore; Azure VM = 768 MB RAM, 1 GHz shared vCPU, 64-bit; Windows guest OS; EBS/XDrive persistence.
- Open-source at early 2022: NOT FOUND — proof-of-concept/prototype only, no repository or license stated in any located source; verdict "not established as open source".
- Independent enumerative corroboration: arXiv:2206.07091 §5.4 describes CLAMBS as base of Osmotic Monitoring; Souza et al. 2018 §II describes CLAMBS's multi-layer model. Prohibited Usman et al. survey NOT used.

## Summary
CLAMBS = "Cross-Layer Multi-Cloud Application Monitoring and Benchmarking as-a-Service" (Alhamazani et al., IEEE TCC 2015; conference precursor CLAMS, IEEE SCC 2014): a manager-agent, SNMP/SIGAR/JMeter-based multi-cloud cross-layer QoS monitoring+benchmarking prototype with metrics-only telemetry, no tenancy support and no public repository.

## Sources
- [primary] https://rajivranjan.net/wp-content/uploads/2015/02/clams2014.pdf (published: 2014-12-01)
- [primary] https://arxiv.org/pdf/1502.00206 (published: 2015-04-29)
- [primary] https://arxiv.org/abs/1502.00206 (published: 2015-02-01)
- [official] https://www.computer.org/csdl/journal/cc/2019/01/07126933/13rRUwvT9if (published: 2019-01-01)
- [primary] https://rajivranjan.net/wp-content/uploads/2019-07-66.pdf (published: 2018-12-01)
- [secondary] https://arxiv.org/html/2206.07091v2 (published: 2022-06-14)
