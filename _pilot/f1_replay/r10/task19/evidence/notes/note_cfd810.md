# Prometheus — official scope, data sources, licensing, multi-tenancy

## Metadata
- **Note ID**: `cfd810`
- **Task ID**: `T4`
- **Tags**: `prometheus`, `metrics`, `open-source`, `apache-2.0`, `cncf`, `multi-tenancy`, `storage-query-backend`
- **Quality Score**: 92/100
- **Created**: 2026-11-26T04:53:20

## Content
**Official name:** Prometheus — "Prometheus - Monitoring system & time series database" (prometheus.io).

**Scope / role:** Prometheus is an open-source systems monitoring and alerting toolkit. It is a **storage/query backend** (a time-series database) that also scrapes/collects metrics via pull-based service discovery. Homepage: "Open source metrics and monitoring for your systems and services. Instrument, collect, store, and query your metrics for alerting, dashboarding, and other use cases." FAQ: "Prometheus is an open-source system monitoring and alerting toolkit with an active ecosystem. It is the only system directly supported by Kubernetes and the de facto standard across the cloud native ecosystem."

**Data sources:** METRICS ONLY. Prometheus models time series (dimensional data model: metric name + key-value label pairs). It does NOT natively store logs or traces. Query language = PromQL. Alerting rules based on PromQL; separate Alertmanager component handles notification/deduplication/silencing.

**Multi-tenancy:** NOT native to the core Prometheus server. A single Prometheus server is effectively single-tenant ("Prometheus servers operate independently and only rely on local storage"). Multi-tenancy is achieved through external companion systems/deployment patterns, e.g. Cortex ("horizontally scalable, highly available, multi-tenant, long-term storage solution for Prometheus and OpenTelemetry Metrics"), Thanos, Amazon Managed Service for Prometheus workspaces, prom-label-proxy, and per-team/per-namespace deployments. So multi-tenancy = deployment-dependent / via external tools, not built into the OSS core server.

**Multi-layer monitoring:** Covers infrastructure/application metrics collection and alerting across cloud-native stacks (Kubernetes, containers, VMs, bare metal) via exporters/integrations ("hundreds of official and community-contributed integrations", instrumentation libraries for most major languages). It is a metrics layer, not a full-stack integrated platform.

**Open-source:** YES, fully. "Prometheus is 100% open source and community-driven. All components are available under the Apache 2 License on GitHub." Second project to graduate from CNCF after Kubernetes.

**Evidence date:** Official site content reflects state consistent with early 2022 (Apache 2.0 license, CNCF graduation, metrics-only scope all predate 2022). Note: current page (accessed 2026) shows version 1.8 as outdated and references PromCon EU 2026; the capability facts above were stable as of early 2022.

Sources: prometheus.io homepage, prometheus.io/docs/introduction/faq, cortexmetrics.io/docs.

## Summary
Prometheus is a CNCF open-source (Apache 2.0) metrics-only monitoring/alerting TSDB; multi-tenancy is not native to the core server but achieved via external tools like Cortex/Thanos.

## Sources
- [official] https://prometheus.io/
- [official] https://prometheus.io/docs/introduction/faq
- [primary] https://cortexmetrics.io/docs
