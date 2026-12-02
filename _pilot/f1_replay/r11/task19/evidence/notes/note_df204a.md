# ELK / Elastic Stack — scope, signals, Kibana Spaces tenancy, SSPL/Elastic License nuance

## Metadata
- **Note ID**: `df204a`
- **Task ID**: `T4`
- **Tags**: `elk`, `elastic`, `elasticsearch`, `kibana`, `logstash`, `sspl`, `license`, `multi-tenancy`, `integrated-platform`
- **Quality Score**: 85/100
- **Created**: 2026-11-26T04:54:22

## Content
**Official name:** ELK Stack / Elastic Stack — Elasticsearch, Logstash, Kibana (plus Beats shippers and Elastic Agent/Fleet). Developed by Elastic N.V. "ELK" = Elasticsearch + Logstash + Kibana; when Beats were added Elastic renamed the bundle the "Elastic Stack."

**Scope / role:** Integrated observability + search/analytics platform. Elasticsearch = distributed search & analytics engine (storage/query backend for logs, metrics, traces, documents). Logstash = data processing/ingestion pipeline (collector/transform). Kibana = visualization/dashboard UI layer. Together they form an **integrated platform** (storage/query + collection + visualization). AWS describes it as a log management/search/analytics stack.

**Data sources:** LOGS, METRICS, TRACES/APM. OpenMSP summary of Elastic features: "Elasticsearch: Distributed search and analytics engine for logs, metrics, traces and documents"; "Observability: Log, metric, APM and uptime monitoring in one interface." Elastic APM provides distributed tracing; Beats/Elastic Agent ship logs and metrics. So all three signals supported (logs primary/historical core).

**Multi-tenancy:** Supported at the Kibana/UI layer via **Kibana Spaces** (isolate dashboards/saved objects per team/use case) and Elasticsearch index/role-based security (RBAC, field/document-level security). This is deployment/configuration-dependent within the suite rather than a single hard-wired tenant model; also achievable via separate clusters/indices. Mark: yes, via Kibana Spaces + RBAC/security (built into the platform's paid/security features). Note: some advanced multi-tenancy/security features are in paid subscription tiers.

**Multi-layer monitoring:** YES — infrastructure monitoring, application/APM monitoring, log monitoring, and uptime/synthetics across layers, plus SIEM/security analytics.

**Open-source:** NUANCED / source-available (NOT OSI open source after 2021). Historically Apache License 2.0. On January 21, 2021, Elastic announced it would stop releasing new versions of Elasticsearch and Kibana under Apache 2.0 (as of v7.11), switching to dual license: Elastic License or SSPL. The Open Source Initiative states SSPL is NOT an open-source license. This triggered the AWS OpenSearch fork (Apache 2.0) from Elasticsearch/Kibana 7.10. IMPORTANT for early-2022 state: as of early 2022 Elasticsearch/Kibana were under Elastic License/SSPL (source-available, not OSI open source). (The later addition of AGPLv3 as a third option was in August 2024 — AFTER early 2022.) Some components/tools remained Apache 2.0.

**Evidence date:** Licensing change announced 2021-01-21 (effective v7.11, early 2021); fully applicable to early 2022. AGPLv3 re-addition (2024) excluded as post-early-2022.

Sources: aws.amazon.com/what-is/elk-stack (cites Jan 21 2021 Elastic announcement), instaclustr.com/blog/elk-stack, bigdataboutique.com/what-is-elk-stack, openmsp.ai/vendor/elastic-stack, logz.io.

## Summary
ELK/Elastic Stack (Elasticsearch+Logstash+Kibana) supports logs/metrics/traces/APM with Kibana Spaces for tenancy; as of early 2022 it is source-available under Elastic License/SSPL (not OSI open source since the Jan 2021 v7.11 license change from Apache 2.0).

## Sources
- [primary] https://aws.amazon.com/what-is/elk-stack
- [secondary] https://www.instaclustr.com/blog/elk-stack
- [secondary] https://bigdataboutique.com/what-is-elk-stack
- [secondary] https://www.openmsp.ai/vendor/elastic-stack
