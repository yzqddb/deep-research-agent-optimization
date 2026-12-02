# Comparison rubric and temporal/evidence caveats

## Metadata
- **Analysis ID**: `1369ed`
- **Task ID**: `T5`
- **Based on Notes**: `9ccd80`, `cde7f9`, `193986`, `f18be2`, `33ef95`, `cfd810`, `54a30b`, `47e508`, `df204a`, `724a6e`, `4edebf`, `b869cc`, `7771f9`, `794723`, `bf2607`
- **Tags**: `comparison`, `methodology`, `temporal-boundary`
- **Quality Score**: 94/100
- **Created**: 2026-11-26T05:06:52

## Summary
Compare intrinsic product role and documented native capability; do not conflate layer coverage with full-stack integration or tenant attribution with isolation. Keep status anchored to early 2022 and qualify uncertain/negative results.

## Content
## Comparison interpretation rules
- “工作范畴” indicates the documented target/environment and system role; it does not imply every deployment supports every layer.
- “多租户” means an explicitly evidenced platform-level tenant separation or attribution. SmartX MVF only attributes telemetry by tenant tags; this is not isolation. Jaeger/Prometheus lack native tenant isolation in their core services. OpenTelemetry is an instrumentation/collection standard, so backend tenant handling is not applicable.
- “多层监控” means an explicit claim of monitoring multiple architectural layers, not merely that a tool can be installed on multiple kinds of nodes. For ZerOps4E, record partial host/VM/container signal coverage as derived rather than a documented feature; EMMCS does not claim multi-layer monitoring.
- “数据来源” captures signal types natively handled by the project, not data obtainable only through integrations. OpenTelemetry spans metrics/logs/traces as an instrumentation/collector framework; Prometheus, Jaeger, and academic prototypes are narrower.
- “是否开源” is assessed as of early 2022. Elastic Stack had changed licensing in 2021 and should not be simply labelled OSS; SmartX source is public and self-described open source but has no detected formal license; ZerOps4E dependencies are OSS while the integrated system is not established as open source.
- Academic negative findings mean not reported/not found in located sources, not proof of universal absence. Cite evidence and preserve this caveat.
