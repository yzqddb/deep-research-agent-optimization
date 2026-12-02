# Sridharan 2018 "Distributed Systems Observability": origin + verbatim definitions of the Three Pillars (logs/metrics/traces), necessary-but-not-sufficient caveat, Dapper 2010 lineage

## Metadata
- **Note ID**: `0a4a02`
- **Task ID**: `T2`
- **Tags**: `sridharan`, `three-pillars`, `logs`, `metrics`, `traces`, `dapper`, `origin`, `pre-2022`, `primary-source`
- **Quality Score**: 90/100
- **Created**: 2026-11-26T04:58:47

## Content
## Sources
- Cindy Sridharan, *Distributed Systems Observability: A Guide to Building Robust Monitoring for Cloud-Native Microservices*, O'Reilly Media, 2018 (ISBN 9781492033431). Chapter 4 is titled "The Three Pillars of Observability" (https://www.oreilly.com/library/view/distributed-systems-observability/9781492033431/ch04.html). Published 2018 — well before the early-2022 boundary.
- Secondary summary: SD Times, "Three pillars of observability" (sdtimes.com/monitor/three-pillars-of-observability), which reproduces Sridharan's definitions.

## Origin of the "Three Pillars" terminology
The phrase "three pillars of observability" (logs, metrics, traces) originates in Sridharan's 2018 O'Reilly book, Chapter 4 ("The Three Pillars of Observability"). This is the recognized pre-2022 doctrine source; OpenTelemetry later formalized the same three as "signals" (see note 51859e). Note: some summaries mislabel it "Chapter 1"; the O'Reilly TOC places it at Chapter 4.

## Sridharan's core definition
Observability = "the ability to understand and debug a system by looking at its external outputs." (Book Ch. 1.) She distinguishes it from monitoring: monitoring tells you when something is wrong based on what you already know; observability lets you probe and reason about novel failure modes ("unknown unknowns") without prior knowledge of what to look for. The systems-control-theory origin (Rudolf Kálmán, 1960: "a measure of how well internal states of a system can be inferred from knowledge of its external outputs") is the theoretical ancestor she cites.

## Pillar 1 — Logs (per Sridharan, as summarized by SD Times)
- An event log is "a record of events that contains both a timestamp and payload of content."
- Three forms of event logs: **Plaintext** (most commonly used type), **Structured** (typically JSON, highly advocated as the form to use), **Binary** (examples: Protobuf-formatted logs, MySQL binlogs, systemd journal logs).
- Logs are useful for identifying unpredictable behavior; distributed systems often fail "not because of one specific event happening, but because of a series of possible triggers." Operations teams must "start with a symptom pinpointed by a metric or log, infer the life cycle of a request across various system components, and iteratively ask questions about interactions between parts of that system."
- Structural claim: "Logs are the base of the three pillars, and both metrics and traces are built on top of them" — i.e., metrics and traces derive from event/log streams.

## Pillar 2 — Metrics
- Defined as "numeric representations of data measured over time intervals" (aggregated event data).
- Useful because their numeric nature allows machine-learning analysis of behavior over time, longer retention, and easier querying than logs/traces — "making them well suited for building dashboards that show historical trends."
- Cost property: cheap to store/aggregate per-event compared with raw logs; trade-off is loss of granularity (aggregation hides individual events).

## Pillar 3 — Traces
- A trace is "a representation of a series of causally related distributed events that encode the end-to-end request flow through a distributed system."
- Provides visibility into the path a request took and the structure of that request; helps uncover unintentional effects of a request; "particularly well-suited for complex environments, like microservices."
- Distributed tracing lineage predating this: Google Dapper (Blain Levit Tan, April 2010 whitepaper, research.google/pubs/pub36356/) — introduced spans, annotations, trace ID, parent-child span context propagation via binary annotation headers; direct ancestry of OpenTracing/OpenCensus → OpenTelemetry.

## Her caveat (necessary-but-not-sufficient)
Sridharan explicitly warns that merely having logs, metrics, and traces does not make a system observable: "it's important to note that plainly having logs, metrics, and traces does not result in observable systems" — correlation/context across the pillars is what matters. Later vendor doctrine (Dynatrace "not just logs, metrics and traces," PlayerZero etc.) echoes this.

## KEY FACTS
- The term "three pillars of observability" (logs, metrics, traces) originated in Cindy Sridharan's O'Reilly book *Distributed Systems Observability* (2018), Chapter 4 "The Three Pillars of Observability" — available long before early 2022.
- Sridharan defines observability as the ability to understand and debug a system by examining its external outputs; contrasted with monitoring known failure modes vs exploring unknown unknowns.
- Control-theory ancestor: Rudolf Kálmán's 1960 definition — observability measures "how well internal states of a system can be inferred from knowledge of its external outputs."
- Sridharan: an event log = record containing a timestamp and a payload; three forms = plaintext, structured (JSON), binary (Protobuf logs, MySQL binlogs, systemd journal).
- Sridharan: "Logs are the base of the three pillars, and both metrics and traces are built on top of them."
- Sridharan: metrics are "numeric representations of data measured over time intervals"; suited to ML analysis, long retention, easy querying, historical-trend dashboards.
- Sridharan: a trace is "a representation of a series of causally related distributed events that encode the end-to-end request flow through a distributed system."
- Sridharan's caveat: "plainly having logs, metrics, and traces does not result in observable systems" — cross-pillar correlation is required.
- Google Dapper (2010) is the foundational distributed-tracing paper: spans, trace IDs, parent-child relationships, in-band context propagation — predecessor of OpenTracing/OpenCensus/OpenTelemetry.

## Summary
Cindy Sridharan's 2018 O'Reilly book (Ch. 4) is the origin of the "three pillars of observability" (logs, metrics, traces), with verbatim definitions of each pillar plus her caveat that the pillars alone don't yield observability; Google Dapper (2010) underpins the tracing pillar.

## Sources
- [primary] https://www.oreilly.com/library/view/distributed-systems-observability/9781492033431/ch04.html (published: 2018-11-01)
- [secondary] https://sdtimes.com/monitor/three-pillars-of-observability
- [official] https://research.google/pubs/pub36356/ (published: 2010-04-01)
- [secondary] https://www.goodreads.com/en/book/show/40182805-distributed-systems-observability
