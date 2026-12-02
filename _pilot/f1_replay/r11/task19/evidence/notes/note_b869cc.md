# Dynatrace — proprietary full-stack platform, OneAgent MELT collection, SaaS/Managed

## Metadata
- **Note ID**: `b869cc`
- **Task ID**: `T4`
- **Tags**: `dynatrace`, `oneagent`, `davis`, `proprietary`, `saas`, `full-stack`, `integrated-platform`, `melt`
- **Quality Score**: 85/100
- **Created**: 2026-11-26T04:55:50

## Content
**Official name:** Dynatrace — "Dynatrace Platform" / Dynatrace Hub; core agent "OneAgent"; AI engine "Davis AI"; routing component "Environment ActiveGate". Delivered as "Dynatrace SaaS" (cloud-hosted, managed by Dynatrace) and "Dynatrace Managed" (self-hosted on customer infrastructure).

**Scope / role:** **Integrated platform** — a unified full-stack observability platform acting as collector (OneAgent), processing/routing (ActiveGate), storage/query backend (Dynatrace Cluster), analytics (Davis AI), and UI single pane of glass. Dynatrace: OneAgent "automatically collects all observability signals like traces, metrics, logs, topology, profiling, meta data and behavior data within your monitored environment." "Full-stack monitoring that configures itself."

**Data sources:** METRICS, EVENTS, LOGS, TRACES (MELT) + topology, profiling, RUM. OneAgent "collects metrics across every tier of your stack... cloud instances, hosts, networks, processes, services, containers, and real user experience." Includes distributed tracing, log monitoring, Real User Monitoring, code-level insights (Java, .NET, Node.js, Python, Go injection). Davis AI does causal/root-cause analysis.

**Multi-tenancy:** Delivered per-environment model. Dynatrace SaaS tenants get isolated environments; Dynatrace Managed runs a self-contained environment on customer infra. Within an environment, scoping is via management zones, tags, and RBAC/user permissions rather than a hard shared multi-tenant DB exposed to end users. Effectively each customer/environment is its own tenant. Mark: yes at account/environment level; internal scoping via management zones + RBAC. (Deployment-model-dependent.)

**Multi-layer monitoring:** YES — explicitly full-stack across infrastructure (hosts, network, cloud), process, service/application, code, container/Kubernetes, and real-user/browser/mobile layers, auto-discovered.

**Open-source:** NO. Proprietary commercial platform. (Dynatrace supports/emits OpenTelemetry and has open APIs, but OneAgent/Davis/platform are closed source.)

**Evidence date:** "How OneAgent works" doc published Oct 13, 2018 (predates early 2022); OneAgent full-stack MELT collection, Davis AI, SaaS + Managed deployment models all established by early 2022. Current hub/docs pages accessed 2026 reflect same core positioning.

Sources: dynatrace.com/hub/detail/oneagent, dynatrace.com/platform/oneagent, docs.dynatrace.com/docs/platform/oneagent/how-one-agent-works.

## Summary
Dynatrace is a proprietary integrated full-stack observability platform (OneAgent collector + Davis AI + SaaS/Managed) covering metrics/events/logs/traces across all layers; tenancy at environment level with management-zone/RBAC scoping.

## Sources
- [official] https://www.dynatrace.com/hub/detail/oneagent
- [official] https://docs.dynatrace.com/docs/platform/oneagent/how-one-agent-works (published: 2018-10-13)
- [official] https://www.dynatrace.com/platform/oneagent
