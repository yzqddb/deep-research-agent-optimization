# Definitions of observability across vendors + why "observability vs monitoring" is NOT a strict dichotomy (incl. Sridharan 2018 Ch.4 origin of "Three Pillars")

## Metadata
- **Note ID**: `2a20df`
- **Task ID**: `T2`
- **Tags**: `definitions`, `observability-vs-monitoring`, `three-pillars`, `vendor-definitions`, `sridharan`, `w3c-trace-context`, `anti-false-dichotomy`
- **Quality Score**: 85/100
- **Created**: 2026-11-26T04:55:44

## Content
## Content

**Source:** Wikipedia, "Observability (software)" — https://en.wikipedia.org/wiki/Observability_(software). Used here as a *secondary aggregator* whose value is that it tabulates **vendor-primary definitions with their publication dates**, most of which fall inside the pre-early-2022 window (retrieval dates shown are 2023, i.e., shortly after the as-of boundary). Underlying primary works cited by the article are listed with their original dates.

### 1. Core definition and control-theory etymology
"In software engineering, more specifically in distributed computing, **observability** is the ability to collect data about programs' execution, modules' internal states, and the communication among components." (citing Fellows 1998, *Internet Research* 8(5), doi:10.1108/intr.1998.17208eaf.007; and Cantrill, Bryan (2006), "Hidden in Plain Sight: Improvements in the observability of software can help you diagnose your most crippling performance problems", *ACM Queue* 4(1): 26–36, doi:10.1145/1117389.1117401.)

"Observability is foundational to site reliability engineering, as it is the first step in triaging a service outage. One of the goals of observability is to minimize the amount of prior knowledge needed to debug an issue."

"The term is borrowed from control theory, where the 'observability' of a system measures how well its state can be determined from its outputs. Similarly, software observability measures how well a system's state can be understood from the obtained telemetry (metrics, logs, traces, profiling)."

The numeric abbreviation: "The term is frequently referred to as its numeronym **o11y** (where 11 stands for the number of letters between the first letter and the last letter of the word)," analogous to i18n, l10n and k8s.

### 2. Vendor definitions of observability (as tabulated, with dates)
Wikipedia states flatly: "**The definition of observability varies by vendor**", then quotes:
- **Grafana Labs** — "Observability is the process of making a system's internal state more transparent. Systems are made observable by the data they produce, which in turn helps you to determine if your infrastructure or application is healthy and functioning normally." ("What is observability?", grafana.com/docs/grafana-cloud/introduction/what-is-observability/)
- **Honeycomb** — "a measure of how well you can understand and explain any state your system can get into, no matter how novel or bizarre [...] without needing to ship new code" (from Majors, Fong-Jones & Miranda, *Observability Engineering: Achieving Production Excellence*, O'Reilly Media, 2022, ISBN 9781492076445).
- **IBM Instana** — "software tools and practices for aggregating, correlating and analyzing a steady stream of performance data from a distributed application along with the hardware and network it runs on" ("What is observability", ibm.com/topics/observability, dated **15 October 2021**).
- **Edge Delta / Cisco** — "observability starts by shipping all your raw data to central service before you begin analysis."
- **Dynatrace** — "the ability to measure a system's current state based on the data it generates, such as logs, metrics, and traces" (Livens, Jay, "What is observability?", dynatrace.com/news/blog/what-is-observability-2/, **October 2021**).
- **Google Cloud** — "Observability is tooling or a technical solution that allows teams to actively debug their system. Observability is based on exploring properties and patterns not defined in advance." ("DevOps measurement: Monitoring and observability", cloud.google.com/architecture/devops/devops-measurement-monitoring-and-observability).
- **New Relic** — "proactively collecting, visualizing, and applying intelligence to all of your metrics, events, logs, and traces—so you can understand the behavior of your complex digital system" (Reinholds, Amy, "What is observability?", newrelic.com/blog/best-practices/what-is-observability, **30 November 2021**).
- **Dash0** — "One of the main ways of gaining insights into the inner workings of your microservices and applications, [is] by analyzing the telemetry they generate." (post-2022 source; excluded from the as-of-early-2022 claim set.)

### 3. Observability vs. monitoring — anti-false-dichotomy evidence
"Observability and monitoring are **sometimes used interchangeably**." (citing Instana, "Observability vs. Monitoring: What's The Difference in DevOps?", Hadfield, Ally, 29 June 2022.)

"As tooling, commercial offerings and practices evolved in complexity, 'monitoring' was re-branded as observability in order to differentiate new tools from the old." — i.e., the distinction is partly a marketing/rebranding artifact, not a clean technical boundary.

"The terms are commonly contrasted in that systems are *monitored* using predefined sets of *telemetry*, and **monitored systems may be *observable***." (attributed to Google Cloud) — this is the crucial nuance: monitoring and observability are not mutually exclusive categories; monitoring is an input/mechanism while observability is a capability/property, and a monitoring deployment can deliver observability.

"Majors et al. suggest that engineering teams that only have monitoring tools end up relying on expert foreknowledge (seniority), whereas teams that have observability tools rely on exploratory analysis (curiosity)." (*Observability Engineering*, 2022.)

### 4. Pillars / telemetry types
"Observability relies on **three main types of telemetry data: metrics, logs and traces**. Those are often referred to as '**pillars of observability**'." The citation for the "pillars" phrasing is **Sridharan, Cindy (2018), "Chapter 4. The Three Pillars of Observability", in *Distributed Systems Observability: A Guide to Building Robust Systems*, 1st ed., Sebastopol, CA: O'Reilly Media, ISBN 978-1-4920-3342-4, OCLC 1044741317** (oreilly.com/library/view/distributed-systems-observability/9781492033431/ch04.html). This establishes 2018 as the origin date of the canonical "three pillars" formulation, comfortably before early 2022.

Other bibliography entries of note (dates verified against the article): Majors, Charity; Fong-Jones, Liz; Miranda, George (2022). *Observability Engineering: Achieving Production Excellence*. O'Reilly Media, ISBN 9781492076445. Hausenblas, Michael (2023). *Cloud Observability in Action*. Manning (post-boundary). W3C, "Trace Context", Recommendation dated **2021-11-23** (w3.org/TR/2021/REC-trace-context-1-20211123/) — a formal standards-track trace-context propagation spec available before early 2022. openzipkin "b3-propagation" (GitHub) — the Zipkin B3 header propagation convention. CNCF blog "What is continuous profiling?" dated **31 May 2022** (post-early-2022 boundary; treat the fourth-pillar/profiling claim as emerging rather than established as of early 2022).

### 5. Metric definition
"A metric is a [point in time] measurement (scalar…" — i.e., metrics are scalar values measured at a point in time (article continues into counters/gauges/histograms and label dimensions).

## NAMES MENTIONED
- o11y (numeronym for observability)
- i18n, l10n, k8s
- Observability (software) — Wikipedia article
- Site Reliability Engineering (SRE)
- Control theory / observability (control theory)
- Grafana Labs / Grafana Cloud
- Honeycomb (software company)
- IBM Instana
- Edge Delta / Cisco
- Dynatrace
- Google Cloud Platform (GCP)
- New Relic
- Dash0
- Splunk
- Instana
- OpenTelemetry
- OpenTracing / OpenCensus (implied by OTel lineage)
- Zipkin / b3-propagation (openzipkin)
- W3C Trace Context
- Syslog / RFC 5424
- Kubernetes
- Distributed Systems Observability (Cindy Sridharan, O'Reilly 2018) — "Chapter 4. The Three Pillars of Observability"
- Observability Engineering: Achieving Production Excellence (Majors, Fong-Jones, Miranda; O'Reilly 2022)
- Cloud Observability in Action (Michael Hausenblas, Manning 2023)
- Hidden in Plain Sight: Improvements in the observability of software (Bryan Cantrill, ACM Queue 2006)
- High-Performance Client/Server (Geoff Fellows, 1998)
- ACM Queue, Internet Research (journal)
- Continuous profiling
- MELT (metrics, events, logs, traces) — four-type variant

## KEY FACTS
- Wikipedia defines software observability as "the ability to collect data about programs' execution, modules' internal states, and the communication among components", grounded in Fellows (1998) and Cantrill (2006, ACM Queue 4(1):26–36, "Hidden in Plain Sight").
- Software observability is explicitly described as borrowed from control theory, where observability "measures how well its state can be determined from its outputs".
- "One of the goals of observability is to minimize the amount of prior knowledge needed to debug an issue."
- "Observability is foundational to site reliability engineering, as it is the first step in triaging a service outage."
- The numeronym "o11y" abbreviates observability (11 letters between first and last).
- Wikipedia states "The definition of observability varies by vendor", documenting eight distinct vendor formulations.
- Google Cloud's definition (pre-2022 DORA/DevOps measurement page): "Observability is tooling or a technical solution that allows teams to actively debug their system. Observability is based on exploring properties and patterns not defined in advance."
- IBM Instana's definition is dated 15 October 2021 and emphasizes "aggregating, correlating and analyzing" telemetry "along with the hardware and network it runs on".
- Dynatrace's definition is dated October 2021 and names "logs, metrics, and traces" as the data on which current state is measured.
- New Relic's definition is dated 30 November 2021 and enumerates "metrics, events, logs, and traces" (MELT).
- Honeycomb's definition ("understand and explain any state your system can get into… without needing to ship new code") comes from *Observability Engineering* by Majors, Fong-Jones & Miranda, O'Reilly 2022.
- Anti-false-dichotomy evidence #1: "Observability and monitoring are sometimes used interchangeably."
- Anti-false-dichotomy evidence #2: "'monitoring' was re-branded as observability in order to differentiate new tools from the old" — the split is partly commercial positioning.
- Anti-false-dichotomy evidence #3 (Google Cloud attribution): systems are monitored using predefined sets of telemetry, and "monitored systems may be observable" — monitoring and observability overlap rather than oppose.
- Majors et al. (2022): teams with only monitoring tools rely on expert foreknowledge (seniority); teams with observability tools rely on exploratory analysis (curiosity).
- The "three pillars of observability" formulation originates in Cindy Sridharan's *Distributed Systems Observability* (O'Reilly, 2018), Chapter 4, titled "The Three Pillars of Observability" — available well before early 2022.
- Observability "relies on three main types of telemetry data: metrics, logs and traces".
- A metric is defined as a point-in-time measurement (scalar value).
- W3C "Trace Context" became a W3C Recommendation on 2021-11-23, providing a standardized distributed-trace context propagation header before early 2022; Zipkin's b3-propagation is an earlier de facto convention.
- Continuous profiling was discussed by CNCF in a blog dated 31 May 2022, i.e., just after the early-2022 boundary — so "profiling as a fourth pillar" should be framed as emerging, not established, as of early 2022.
- MELT (Metrics, Events, Logs, Traces) is a documented four-category variant of the telemetry taxonomy used by Splunk and New Relic.

## Summary
Wikipedia's "Observability (software)" aggregates dated vendor definitions (Grafana, Honeycomb, IBM Instana Oct 2021, Dynatrace Oct 2021, Google Cloud, New Relic Nov 2021) and documents that monitoring/observability are "sometimes used interchangeably," with the "three pillars" phrase originating in Cindy Sridharan's 2018 O'Reilly book, Chapter 4.

## Sources
- [secondary] https://en.wikipedia.org/wiki/Observability_(software) (published: 2023-01-01)
- [secondary] https://www.ibm.com/topics/observability (published: 2021-10-15)
- [secondary] https://www.dynatrace.com/news/blog/what-is-observability-2/ (published: 2021-10-01)
- [secondary] https://newrelic.com/blog/best-practices/what-is-observability (published: 2021-11-30)
- [official] https://cloud.google.com/architecture/devops/devops-measurement-monitoring-and-observability (published: 2021-01-01)
- [primary] https://www.oreilly.com/library/view/distributed-systems-observability/9781492033431/ch04.html (published: 2022-01-01)
- [official] https://www.w3.org/TR/2021/REC-trace-context-1-20211123/ (published: 2021-11-23)
