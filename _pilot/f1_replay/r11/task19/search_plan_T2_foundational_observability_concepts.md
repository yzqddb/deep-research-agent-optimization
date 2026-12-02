# Search Plan — T2: Foundational Observability Concepts & Requirements (as-of early 2022)

## Task ID
T2 (from plan.json / plan.md)

## Objective
Build a cited evidence base for:
1. **Monitoring vs. observability** — definitions and the distinction, *without* creating a false dichotomy
   (i.e., monitoring is a subset/tooling of observability; control theory origins of "observability").
2. **The three pillars** — metrics, logs, distributed traces (definitions, data shapes, cardinality, use cases).
3. **Google's Four Golden Signals** — latency, traffic, errors, saturation (exact Google SRE definitions).
4. **Robust observability system requirements** — telemetry correlation, topology/service maps,
   contextualized diagnostic data, unified source of truth, coverage across distributed / cloud / edge /
   container / microservice layers, querying & alerting, plus operational considerations.

## Constraints
- Public sources only; prefer primary/official docs (Google SRE book, OpenTelemetry/CNCF docs, vendor docs).
- Everything must be **published no later than early 2022** (target <= 2022-06; strongly prefer <= 2022-03).
- **PROHIBITED**: "A Survey on Observability of Distributed Edge & Container-Based Microservices" (Usman et al.)
  and URLs: ieeexplore.ieee.org/document/9837035/, pureadmin.qub.ac.uk/.../A_Survey_on_Observability...,
  doi.org/10.1109/ACCESS.2022.3193102. If surfaced in results → ignore entirely, do not restate content.
- Distinguish **formal doctrine** (explicit statements in primary sources) from **synthesis** (our inference).

## Planned Queries (broad → narrow)
Round A (doctrine anchors):
- A1: Google SRE book "Four Golden Signals" latency traffic errors saturation site:landing.google.com / sre.google
- A2: OpenTelemetry docs "metrics logs traces" telemetry data types / observability definition
- A3: observability vs monitoring definition Wikipedia / CNCF landscape / Martin Fowler / CyberDyne Peter Bourgon / Cynthia Leung
- A4: distributed tracing definition Dapper Google whitepaper (primary, 2010)
- A5: Google SRE "monitoring distributed systems" / "Why we don't use log files" / Borgmon

Round B (system requirements):
- B1: RedMonk / vendor (Datadog, Dynatrace, Splunk, ServiceNow/Lightstep) "what makes a good observability platform" — service map, correlation, single pane of glass
- B2: CNCF observability definition / tag-core / otel "context propagation", "correlation"
- B3: Kubernetes/container observability: events, logs, metrics, traces (k8s docs, Prometheus docs)
- B4: edge/cloud observability requirements pre-2022 (ETSI MEC, Nfv, KubeEdge)
- B5: alerting best practices (Google SRE capstone/alerting philosophy, Prometheus alertmanager, SLI/SLO/SLA/error budgets)

Round C (gap fill / verification):
- C1: verify exact quotes and dates for each anchor page fetched
- C2: cardinality / structured logging / exemplars / logs-vs-traces distinction
- C3: unified source of truth / single pane of glass phrasing in reputable pre-2022 sources

## Acceptance Criteria
- Every concept in questions_to_answer has >=1 primary or reputable citation with date <= early 2022.
- Golden signals: exact definitions + rationale ("why these four") from Google SRE.
- Three pillars: definition + characteristics (structure, query model, storage cost) from OpenTelemetry or equivalent.
- System requirements: each of the six named requirements backed by at least one citable statement, with
  explicit labeling of which are direct doctrine vs. synthesis across multiple sources.
- No use of the forbidden paper anywhere.

## Stopping Condition
All six requirement categories + 3 concept groups covered with dated citations; further searches unlikely to
change conclusions; max ~4 rounds.
