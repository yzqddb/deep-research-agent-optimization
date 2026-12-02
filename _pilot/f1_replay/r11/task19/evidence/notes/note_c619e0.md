# DORA "Monitoring and observability" capability — formal definitions, required capabilities checklist, correlation/unified-view requirement, symptom-based alerting doctrine (rooted in 2016–2021 State of DevOps research)

## Metadata
- **Note ID**: `c619e0`
- **Task ID**: `T2`
- **Tags**: `dora`, `monitoring`, `observability`, `definitions`, `system-requirements`, `correlation`, `unified-source-of-truth`, `alerting`, `primary-source`, `pre-2022`
- **Quality Score**: 95/100
- **Created**: 2026-11-26T04:58:18

## Content
## Source
DORA (DevOps Research and Assessment, now Google Cloud), Capabilities page: "Monitoring and observability," https://dora.dev/capabilities/monitoring-and-observability. This page codifies findings from DORA's annual State of DevOps surveys/reports (published continuously 2014–2021, i.e., available by early 2022). Key framing sentence: "Good monitoring is a staple of high-performing teams. DORA research shows that a comprehensive monitoring and observability solution, along with a number of other technical practices, positively contributes to continuous delivery."

## DORA's formal definitions (verbatim)
- "**Monitoring** is tooling or a technical solution that allows teams to watch and understand the state of their systems. Monitoring is based on gathering predefined sets of metrics or logs."
- "**Observability** is tooling or a technical solution that allows teams to actively debug their system. Observability is based on exploring properties and patterns not defined in advance."

## Required capabilities checklist (verbatim, complete list — "To do a good job with monitoring and observability, your teams should have the following")
1. "Reporting on the overall health of systems (Are my systems functioning? Do my systems have sufficient resources available?)."
2. "Reporting on system state as experienced by customers (Do my customers know if my system is down and have a bad experience?)."
3. "Monitoring for key business and systems metrics."
4. "Tooling to help you understand and debug your systems in production."
5. "Tooling to find information about things you did not previously know (that is, you can identify *unknown unknowns*)."
6. "Access to tools and data that help trace, understand, and diagnose infrastructure problems in your production environment, including interactions between services."

## What monitoring/observability solutions are designed to do (complete list)
- "Provide leading indicators of an outage or service degradation."
- "Detect outages, service degradations, bugs, and unauthorized activity."
- "Help debug outages, service degradations, bugs, and unauthorized activity."
- "Identify long-term trends for capacity planning and business purposes."
- "Expose unexpected side effects of changes or added functionality."

## Implementation keys
- "your monitoring should tell you what is broken and help you understand why, before too much damage is done. The key metric in the event of an outage or service degradation is time-to-restore (TTR). A key contributor to TTR is the ability to rapidly understand what broke and the quickest path to restoring service."
- Two high-level views: "*blackbox* monitoring, where the system's internal state and mechanisms are not made known, and *whitebox* monitoring, where they are." DORA explicitly refers readers to "Monitoring Distributed Systems" in the Site Reliability Engineering book.
- Organizational requirement: "Monitoring systems should not be confined to a single individual or team within an organization. Empowering all developers to be proficient with monitoring helps develop a culture of data-driven decision making and improves overall system debuggability, reducing outages."

## Blackbox monitoring (DORA's elaboration)
Input sent "in the same way a customer might" (HTTP calls to public API, RPC calls to exposed endpoints, rendering an entire web page). Sampling-based; same system responsible for user requests is monitored; can provide "coverage of the target system's surface area" (probe each external API method; representative request mixture, e.g., "100 reads and only 1 write"). Governed by a *scheduling system* plus a *validation engine* (from checking response codes / regex matching up to rendering a dynamic site in a headless browser and traversing its DOM tree); results and metadata must be stored for reporting/alerting; "Examining a snapshot of a failure and its context can be invaluable for diagnosing an issue."

## Whitebox monitoring: MELT signals (DORA's elaboration)
- "Monitoring and observability rely on signals sent from the workload under scrutiny into the monitoring system. This can generally take the form of the three most common components: *metrics*, *logs*, and *traces*. Some monitoring systems also track and report *events*, which can represent user interactions with an entire system, or state changes within the system itself."
- **Metrics**: "simply measurements taken inside a system, representing the state of that system in a measurable way. These are almost always numeric and tend to take the form of counters, distributions, and gauges." Numeric preferred for math/statistics/visualizations.
- **Logs**: "append-only files that represent the state of a single thread of work at a single point in time" — plain string ("User pushed button X"), structured log entries with metadata (time, server, environment), or semi-structured strings like `[timestamp] [server] message [code]`. Written via client libraries: log4j, structlog, bunyan, log4net, Nlog. Logs are trustworthy statistics sources because immutable stored logs can be reprocessed even if the processing system is buggy; logs can be processed in real time to produce *log-based metrics*.
- **Traces**: "composed of *spans*, which are used to follow an event or user action through a distributed system. A span can show the path of a request through one server, while another span might run in parallel, both having the same parent span. These together form a trace, which is often visualized in a waterfall graph similar to those used in profiling tools." Lets developers understand time taken across servers, queues, network hops. "A common framework for this is OpenTelemetry, which was formed from both OpenCensus and OpenTracing."
- Reporting path: metrics/logs/traces reported "by the server under measurement, or by an adjacent *agent* that can witness or infer things about the system."

## Instrumentation (requirement)
"To make use of a monitoring system, your system must be *instrumented*. That is, code must be added to a system in order to expose its inner state." Example: connection-pool size/unused-connections tracked via code in pool logic — log entries/events per lifecycle step, gauge for queue size, counter per connection created/pool expansion.

## Correlation & unified view (core system requirement, verbatim)
- "Metrics can be collected from the application, as well as from its underlying systems, such as the JVM, guest OS, hypervisor, node OS, and the hardware itself." Going down the stack risks conflating metrics shared across workloads (multi-app machine: disk usage may not correspond to the app under observation). "Correlating issues across applications on a shared system, however, can help you pin down a contributing factor (such as a slow disk). Drilling down from a single application to its underlying system metrics, then pulling up to show all similarly affected applications can be very powerful."
- "**Measuring a distributed system means having observability in many places and being able to view them all together.** This might mean both a frontend and its database, or it might mean a mobile application running on a customer's device, a cloud load balancer, and a set of microservices. **Being able to connect data from all of these sources in one place is a fundamental requirement in modern observability tools.**" ← direct primary-source statement of the unified-source-of-truth requirement.

## Computation: cardinality & dimensionality
Aggregate statistics on-the-fly over cohorts/regions/geographies is advantageous but costly in storage and real-time compute. "*Cardinality* is the measure of distinct values in a system" — cpu-utilization ranges 0–100, but tracking a unique user ID across 1M users yields cardinality of 1M. "*Dimensionality* is the ability to record more than just a single value along with a timestamp" — e.g., `{time=x, value=y, server=foo, cluster=123, environment=prod, service=bar}`. "Combining high cardinality and high dimensionality can result in dramatically increased compute and storage requirements, to the point where monitoring might not work as expected!"

## Learning and improving
Retrospectives/postmortems with corrective actions feed improved monitoring. "It is critical to a fast-moving organization to allow their monitoring systems to be updated quickly and efficiently by anyone within the organization. Monitoring configuration is critical, so changes should be tracked by means of review and approval, just as with code development and delivery. Keeping your monitoring configuration in a version control system is a good first step… Developing automation around deploying monitoring configuration through an automation pipeline…" — i.e., treat monitoring configuration as code deployed via the same CD pipeline.

## Common pitfalls (complete list)
1. No plug-and-play solutions: requires "deep understanding of each component" plus direct code manipulation to instrument. Avoid a single monitoring person/dedicated team solely responsible (single point of failure); avoid restricting changes to ops/NOC only — follow CD patterns.
2. **Cause-based alerting anti-pattern**: "attempt to enumerate all possible error conditions and write an alert for each of them… Instead, you should focus on *symptom-based alerting,* which only alerts you when a user-facing symptom is visible or is predicted to arise soon." Non-user-facing systems can be observed but shouldn't page unless user-facing symptoms exist ("user-facing" includes internal users).
3. Alert delivery: multiple pathways to on-call (SMS, dedicated mobile apps, automated phone calls, email); avoid emailing an entire distribution list (diffusion of responsibility → ignored alerts); poor signal-to-noise → alarm fatigue; track silencing/suppression carefully.
4. The "Perfect Dashboard" trap: curated dashboards go stale faster than they're built; instead enable team members to quickly create ad-hoc dashboards/visualizations fitting their needs.
5. Failing to separate product/executive-facing metrics (user acquisition rate, revenue tracking) from operational/service-health dashboards — "Keeping these separate is highly recommended."

## KEY FACTS
- DORA defines Monitoring as "tooling or a technical solution that allows teams to watch and understand the state of their systems," based on "gathering predefined sets of metrics or logs."
- DORA defines Observability as "tooling or a technical solution that allows teams to actively debug their system," based on "exploring properties and patterns not defined in advance."
- DORA requires: reporting on overall system health; reporting on system state as experienced by customers; monitoring key business and systems metrics; tooling to understand/debug systems in production; tooling to identify *unknown unknowns*; tools/data to trace, understand and diagnose infrastructure problems "including interactions between services."
- DORA states monitoring/observability solutions should provide leading indicators of outage/degradation, detect outages/degradations/bugs/unauthorized activity, help debug them, identify long-term trends for capacity planning, and expose unexpected side effects of changes.
- Time-to-restore (TTR) is DORA's key outage metric; rapid understanding of what broke is a key contributor.
- DORA adopts blackbox vs whitebox monitoring and explicitly cites Google's SRE Book chapter "Monitoring Distributed Systems."
- DORA names metrics, logs, traces as "the three most common components" of whitebox signals, with events as an additional category.
- DORA describes traces as composed of spans with parent relationships, visualized as waterfall graphs; names OpenTelemetry (formed from OpenCensus and OpenTracing) as "a common framework."
- DORA names log-writing client libraries: log4j, structlog, bunyan, log4net, Nlog.
- DORA's correlation requirement: collect metrics from application, JVM, guest OS, hypervisor, node OS, and hardware; correlate across applications on shared systems; drill down then pull up across similarly affected applications.
- DORA's unified-source-of-truth requirement, verbatim: "Measuring a distributed system means having observability in many places and being able to view them all together… Being able to connect data from all of these sources in one place is a fundamental requirement in modern observability tools."
- DORA warns about cardinality (distinct values; 1M users keyed by user ID = cardinality 1M) and dimensionality (multi-attribute timeseries like {time, value, server, cluster, environment, service}); combining both can break monitoring at scale.
- DORA requires monitoring-as-code: version-controlled monitoring config, review/approval, deployment automation via the same CD pipeline, editable by anyone in the org.
- DORA prescribes symptom-based alerting over cause-based alerting; multiple alert delivery pathways (SMS, mobile apps, automated calls, email); avoid distribution-list email alerts and alarm fatigue; avoid the "Perfect Dashboard"; keep executive/product metrics separate from operational health dashboards.
- DORA's monitoring capability findings come from State of DevOps research (annual reports 2014–2021), available well before early 2022.

## Contradicting Evidence
None. Note: the live dora.dev page reflects ongoing revisions after early 2022, but this capability's definitions and findings originate in DORA's State of DevOps reports published annually since 2014 (e.g., 2016–2021 editions), well within the pre-early-2022 boundary; DORA itself cites Google's SRE Book Ch. 6 for blackbox/whitebox monitoring.

## Summary
DORA formally defines Monitoring as tooling to watch/understand system state based on predefined metrics or logs, and Observability as tooling enabling active debugging based on exploring properties not defined in advance; lists six required capabilities (incl. unknown-unknowns tooling and cross-service interaction tracing) and implementation requirements spanning instrumentation, cross-layer correlation ("connect data from all sources in one place"), computation (cardinality/dimensionality), learning/improving, and symptom-based alerting.

## Sources
- [official] https://dora.dev/capabilities/monitoring-and-observability
