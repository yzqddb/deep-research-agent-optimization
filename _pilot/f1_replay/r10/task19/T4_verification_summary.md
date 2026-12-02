# T4 Verification Summary — 8 Industrial Observability/Monitoring Products (state as of early 2022)

| Product | Official name | Role | Data sources | Multi-tenancy | Open-source | Notes |
|---|---|---|---|---|---|---|
| Prometheus | Prometheus | Storage/query backend + collector (TSDB) | Metrics only | No native; via Cortex/Thanos/prom-label-proxy | YES Apache 2.0 (CNCF) | PromQL, Alertmanager |
| Jaeger | CNCF Jaeger | Collector + storage/query + UI (traces) | Traces only | No explicit; single-tenant by design (span tags/storage-layer workarounds) | YES Apache 2.0 (CNCF graduated) | Uber-origin |
| OpenTelemetry | OpenTelemetry | Producer + collector (standard/framework) | Traces, metrics, logs | Not applicable (backend-determined) | YES Apache 2.0 (CNCF) | APIs/SDKs/OTLP/Collector |
| ELK / Elastic Stack | Elasticsearch+Logstash+Kibana | Integrated platform | Logs, metrics, traces/APM | Yes: Kibana Spaces (UI-level) + ES RBAC for data | Source-available (Elastic License/SSPL since v7.11 Jan 2021), NOT OSI OSS | Was Apache 2.0 pre-7.11 |
| Instana | IBM Instana Observability | Integrated platform (collector+backend) | Traces, metrics, logs/events | Yes via RBAC/org; account-based | NO (proprietary IBM) | Full-stack APM, zero-sampling |
| Splunk | Splunk Enterprise/Cloud (+Obs Cloud, ITSI) | Integrated platform / storage-query | Logs, metrics, traces | Yes but deployment/edition-dependent (RBAC/index; SOAR on-prem tenants) | NO (proprietary) | SPL, indexers |
| Dynatrace | Dynatrace Platform (OneAgent/Davis) | Integrated platform | Metrics, events, logs, traces (MELT) | Per-environment + management zones/RBAC | NO (proprietary) | SaaS + Managed |
| Datadog | Datadog | Integrated platform (SaaS) | Metrics, logs, traces | Yes native: parent/child orgs + RBAC/tags | NO (proprietary; agent relicensed BSL 2021) | Agent→SaaS backend |

Excluded prohibited sources: ieeexplore 9837035, QUB survey PDF, doi 10.1109/ACCESS.2022.3193102 — never accessed.
