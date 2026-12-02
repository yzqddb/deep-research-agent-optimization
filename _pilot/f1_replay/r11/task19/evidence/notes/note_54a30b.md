# Jaeger — official scope, tracing-only, Apache 2.0, single-tenant by design

## Metadata
- **Note ID**: `54a30b`
- **Task ID**: `T4`
- **Tags**: `jaeger`, `tracing`, `open-source`, `apache-2.0`, `cncf`, `multi-tenancy`, `uber`
- **Quality Score**: 90/100
- **Created**: 2026-11-26T04:53:58

## Content
**Official name:** Jaeger — "CNCF Jaeger, a Distributed Tracing Platform" (jaegertracing.io / github.com/jaegertracing/jaeger). Created by Uber Engineering, inspired by Google's Dapper paper and the OpenZipkin community. CNCF-hosted since Sept 2017; graduated CNCF project in 2019.

**Scope / role:** Open-source distributed tracing system. It is primarily a **collector + storage/query backend + UI** for traces (not a producer — applications are instrumented via SDKs/OpenTracing/OpenTelemetry, then Jaeger receives, stores, queries, visualizes). Core components: instrumentation libraries, agent, collector, query service, storage backends, and UI. Use cases per CNCF: distributed context propagation, distributed transaction monitoring, root cause analysis, service dependency analysis, performance/latency optimization. Deployable on Kubernetes.

**Data sources:** TRACES ONLY (distributed tracing spans). Not metrics or logs as primary data type. Storage backends: Cassandra, Elasticsearch (and later OpenSearch), Badger, in-memory. Ingestion protocols historically Jaeger-native + Zipkin; v2 re-architected around OTLP.

**Multi-tenancy:** NOT native/explicit. Official Jaeger team post ("Jaeger and multitenancy", Juraci Paixão Kröhling, jaegertracing publication): "Note that Jaeger was built with a single tenant scenario in mind and has no explicit support for multitenancy." Tenancy can be achieved through deployment options: (1) tenant info at the span level via JAEGER_TAGS env var e.g. TENANT=tenant-1; (2) multitenancy at the storage layer (separate indices/keyspaces); (3) multitenancy at agent/collector level (each component has only a few tens of MB overhead per tenant). So multi-tenancy = deployment-dependent / config-based, not a built-in first-class feature.

**Multi-layer monitoring:** Operates across application/microservice layers for request tracing (context propagation across services). Infrastructure-level metric monitoring is out of scope.

**Open-source:** YES, fully. Apache 2.0 License. "Copyright (c) The Jaeger Authors. Apache 2.0 License."

**Evidence date:** CNCF hosting announcement 2017-09-13; graduation 2019; multitenancy post authored by Jaeger core maintainer (predates early 2022). All facts stable as of early 2022. Note: current GitHub README references Jaeger v2 (released Nov 2024) which is AFTER early 2022 — for early 2022 state, Jaeger was v1.x with OpenTracing/Jaeger-native ingestion plus Zipkin.

Sources: github.com/jaegertracing/jaeger, cncf.io/blog/2017/09/13/cncf-hosts-jaeger, medium.com/jaegertracing/jaeger-and-multitenancy-99dfa1d49dc0.

## Summary
Jaeger is a CNCF graduated open-source (Apache 2.0) distributed tracing platform; officially built for single-tenant with no explicit multi-tenancy support (achievable via span tags, storage-layer, or agent/collector separation).

## Sources
- [official] https://github.com/jaegertracing/jaeger
- [official] https://www.cncf.io/blog/2017/09/13/cncf-hosts-jaeger (published: 2017-09-13)
- [primary] https://medium.com/jaegertracing/jaeger-and-multitenancy-99dfa1d49dc0
