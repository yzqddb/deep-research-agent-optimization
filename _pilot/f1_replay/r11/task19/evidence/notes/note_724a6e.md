# IBM Instana — proprietary full-stack APM/observability platform, traces+metrics+logs

## Metadata
- **Note ID**: `724a6e`
- **Task ID**: `T4`
- **Tags**: `instana`, `ibm`, `apm`, `proprietary`, `saas`, `full-stack`, `integrated-platform`
- **Quality Score**: 82/100
- **Created**: 2026-11-26T04:54:45

## Content
**Official name:** IBM Instana Observability (formerly "Instana"; branded "IBM® Instana® Observability" / "Instana Enterprise Observability Platform, powered by Automated APM"). Instana was acquired by IBM (announced 2020). Delivered as SaaS ("IBM Instana Observability SaaS") and an on-prem/for-Government variant.

**Scope / role:** **Integrated platform** — a full-stack enterprise observability/APM platform. It is both a collector (via the Instana agent/AutoTrace host sensor) and a storage/query/analytics backend with UI + REST APIs. IBM: "Automatically observe, monitor and fix your entire application stack." It "automatically ingests observability metrics, tracing every request and profiling all processes across 250+ platforms, 14 languages and the CI/CD pipeline." Discovers, maps, and monitors the full stack automatically.

**Data sources:** TRACES, METRICS, LOGS/EVENTS. Key features (IBM APM page): Full Stack APM, Discovery and monitoring, Logs in context, Distributed tracing, Unbounded analytics, Root cause analysis. "Zero-effort automated tracing... full distributed tracing with zero sampling across your entire application stack including browser and mobile apps, databases and individual lines of code." Metrics at 1-second granularity. Logging: "Collect application and service logs through Instana tracers without manual configuration; each log entry is linked to its specific transaction, service, or infrastructure component alongside metrics and traces." OpenTelemetry support added (traces GA, metrics preview, logs GA per IBM).

**Multi-tenancy:** Proprietary SaaS; supports organization/team scoping and Role-Based Access Control (RBAC) ("Role-based..." access in logging capabilities). True hard multi-tenancy within a single Instana unit is limited; typically one Instana hosted unit per tenant/org. Mark: yes via RBAC/org scoping but primarily deployment/account-based rather than native shared multi-tenant isolation. (Some uncertainty — mark partially deployment-dependent.)

**Multi-layer monitoring:** YES — explicitly "full-stack": application, microservices, containers/Kubernetes, hosts/VMs, databases, browser & mobile, network, and CI/CD, with automatic discovery and correlation across layers.

**Open-source:** NO. Proprietary/commercial product owned by IBM. (It consumes/supports open standards like OpenTelemetry but the platform itself is closed source.)

**Evidence date:** IBM product/docs pages accessed 2026 reflect current state; core positioning (Enterprise Observability Platform, Automated APM, full-stack, zero-sampling tracing, 1s metrics, acquired by IBM ~2020) was established by early 2022. Note OpenTelemetry trace/log GA features may postdate early 2022.

Sources: ibm.com/products/instana/application-performance-monitoring, ibm.com/docs/en/instana-observability/saas (logging, using-instana), info.techdata.com Instana roadmap PDF.

## Summary
IBM Instana Observability is a proprietary full-stack enterprise APM/observability SaaS platform covering traces/metrics/logs with automatic discovery, zero-sampling tracing and 1s metrics; not open source; tenancy via RBAC/org scoping.

## Sources
- [official] https://www.ibm.com/products/instana/application-performance-monitoring
- [official] https://www.ibm.com/docs/en/instana-observability/saas?topic=capabilities-logging
- [secondary] https://info.techdata.com/rs/946-OMQ-360/images/Tech_Data_Market_Moment_-_Instana.pdf
