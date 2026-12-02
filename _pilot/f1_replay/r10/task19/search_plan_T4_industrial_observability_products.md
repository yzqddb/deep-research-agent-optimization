# Search Plan — T4: Official Capabilities of Industrial Observability/Monitoring Products (as of early 2022)

## Objective
For each of 8 offerings, verify from OFFICIAL sources (docs, release/status pages, source repos, dated announcements available by early 2022):
- Exact official product/project name
- Scope (what it does)
- Multi-tenancy support (native / deployment-dependent / yes / no / not applicable)
- Multi-layer monitoring support
- Data sources (metrics / logs / traces)
- Open-source yes/no (state nuance: components vs whole suite)
- Evidence date
- Citations
- Role: telemetry producer / collector / storage-query backend / integrated platform

## Offerings & key questions
1. **Prometheus** (prometheus.io, CNCF) — OSS (Apache 2.0), metrics only, storage/query server; multi-tenancy NOT native (single-tenant server; external tools like Cortex/thanos/prom-label-proxy).
2. **Jaeger** (jaegertracing.io, CNCF) — OSS (Apache 2.0), distributed tracing; multi-tenancy supported via tenant label/config.
3. **OpenTelemetry** (opentelemetry.io, CNCF) — OSS (Apache 2.0), instrumentation API/SDK + collectors/exporters (producer + collector); metrics/logs/traces.
4. **ELK Stack** (Elastic: Elasticsearch, Logstash, Kibana) — Elastic license nuance (SSPL/Elastic License, source-available vs Apache OSS pre-7.11); logs/metrics/traces/APM; multi-org in Kibana.
5. **Instana** (IBM) — proprietary SaaS; acquired by IBM 2020; full-stack APM (traces/metrics/logs events).
6. **Splunk** — proprietary; Enterprise SPLUNKS multi-tenancy; logs/metrics (ITSI)/APM traces.
7. **Dynatrace** — proprietary SaaS platform; OneAgent/Davis; full-stack metrics/logs/traces.
8. **Datadog** — proprietary SaaS; integrations; metrics/logs/traces/APM; org-based tenancy.

## Constraints
- EXCLUDE: Usman et al. paper; URLs ieeexplore.ieee.org/document/9837035/, pureadmin.qub.ac.uk/.../A_Survey_on_Observability..., doi.org/10.1109/ACCESS.2022.3193102.
- Prefer official docs with dates <= early 2022. Mark unknown where no evidence.

## Rounds plan (max ~4 rounds)
- Round 1: Prometheus, Jaeger, OpenTelemetry, ELK official docs (multi-tenancy, data sources, license).
- Round 2: Instana, Splunk, Dynatrace, Datadog official docs.
- Round 3: Fill gaps (licenses, multi-layer, dates, roles).
- Round 4: Final verification / contradictions.

## Acceptance
All 8 offerings have evidenced entries for every required column, with citations and evidence dates.
