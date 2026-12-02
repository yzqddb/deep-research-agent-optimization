# Google SRE Golden Signals (latency, traffic, errors, saturation) + USE method — official four-signal definitions and per-resource attributes

## Metadata
- **Note ID**: `e4827c`
- **Task ID**: `T2`
- **Tags**: `google-sre`, `golden-signals`, `latency`, `traffic`, `errors`, `saturation`, `use-method`, `primary-source`, `pre-2022`
- **Quality Score**: 95/100
- **Created**: 2026-11-26T04:58:18

## Content
## Source
Google Site Reliability Engineering book, Chapter 6 "Monitoring Distributed Systems" (Rob Ewaschuk; O'Reilly Media, book first published 2016; online at sre.google under CC BY-NC-ND 4.0). Available far before the early-2022 boundary. This card complements note 007e7c (same chapter's definitions/alerting material) by preserving the Golden Signals section verbatim.

## The Golden Signals — core statement (verbatim)
"If your system provides an online service, then you need to monitor your service's golden signals. Taken together, these metrics tell a coherent story about the health of your service. If none of them are in trouble, chances are good that the service is broadly healthy. Presenting a simple answer to the question 'Is my service healthy or not?' goes a long way toward satisfying many needs. For example, the concerns of different stakeholders looking at the same dashboard asking different questions can be addressed by showing each of them their relevant golden signal. So what are the golden signals? Four important metrics are latency, traffic, errors, and saturation." Caveat: "If you can only collect four metrics, you should be wary of picking others over these four."

### 1. Latency
"The amount of time it takes to service a request. It is important to be careful about the definition of latency for your service. An apparently fast reply might actually take considerably longer if it represents an error or a request for further input. For example, a server might respond with 'I don't know, ask someone else,' which is technically very fast, but probably not useful. **It is best to split latency measurements into two parts: the time taken to process the full request, and the time taken to perform some subtask.** The subtask might complete quickly, slowly, with an error, or might never happen. We preferentially measure requests successfully completed by the subsystem under examination, and separately measure requests rejected due to error or retried due to slowness (and so forth). **The end-to-end latency for the whole service is measured at the earliest point in the request path (typically at the front door or at load balancers), where all transactional elements (redirects, retries, client requests, and so on) are counted.** Measuring at the client adds valuable information about the experience of users located near the edge of the network, but makes it hard to determine which subsystem is slow without extensive instrumentation throughout the stack."
Tail latency: "mean or median response latencies will hide or flatten rare but elevated responses… **the 99th percentile of one backend can easily become the median response of your frontend.**" Recommended: histograms of request counts bucketed by latency bands with approximately exponentially distributed buckets (~factor 3), enabling percentile calculation at any level.
Practical guidance: "Latency should be measured at many levels in a complex stack of layers: as the client perceives it, as the server perceives it, on various subsystems and backends, and so forth."

### 2. Traffic
"A measure of how much demand is being placed on your service, measured in a high-level service-specific metric (like HTTP requests per second, number of I/O operations, transactions per second, number of files served, etc., depending on which kind of service you are measuring)." In a distributed autoscaling async environment, absolute throughput numbers are less meaningful than the relationship between offered load and the system's ability to serve it; "it is useful to consider the ratio of current traffic compared to last week's traffic at the same hour of the day."

### 3. Errors
"The rate of requests that fail, which can be explicit (like HTTP 500s) or implicit (an OK response with the wrong payload, or vice versa). Often an error-rate metric of your responses doesn't fit into a simple world of return codes: errors that are detected and returned directly to clients represent only a fraction of the errors you'll want to be aware of." Examples: silent caching proxy failures served from cache; malformed HTML pages served with HTTP 200 OK; a Web-to-image conversion service returning a default image on failure. "Error rates should be measured end-to-end if possible, rather than (only) for individual system components."

### 4. Saturation
"A measure of how 'full' your service is. Usually the most useful subsystem with the smallest capacity constraint determines the saturation, and has a corresponding useful metric: for example, a memory-bound service might track free space remaining in memory, while an IO-bound tracks kbps delivered over a particular storage medium. A service whose bottleneck is caused by some limited capacity resource (such as worker threads or file descriptors) will track their consumption, while a CPU-bound service will track load average. Most systems tend to degrade as they saturate—they won't necessarily drop dead when they hit 100%, but they may behave badly. Trying to reach 100% utilization of any resource is usually a mistake (**N+0 situations count as imminent**): some resources are elastic to a degree, but are not limitless. Ideally, saturation in the broad sense should be measured for all critical resources within a system, including CPU, memory, disk, disk I/O, network, power, database connections, and so forth."

### USE method
"For a quick check of the status of every resource, examine each resource for the **USE method:** for every resource, check **utilization, saturation, and errors**." Resources include cores/memory/disk nodes, logical disks, network interfaces, databases, locks, and so forth.

## KEY FACTS
- Google SRE Ch. 6 names exactly four golden signals: latency, traffic, errors, saturation; "If you can only collect four metrics, you should be wary of picking others over these four."
- Latency = "the amount of time it takes to service a request"; should be split into full-request time and subtask time; measure successful, error-rejected, and retried requests separately; end-to-end latency measured at the earliest point in the request path (front door/load balancers).
- Client-side latency measurement adds edge-user insight but obscures which subsystem is slow without extensive instrumentation.
- Tail latency matters: "the 99th percentile of one backend can easily become the median response of your frontend"; use latency histograms with ~exponentially distributed buckets (factor ~3).
- Latency should be measured at many levels: client-perceived, server-perceived, subsystems/backends.
- Traffic = demand measure in a service-specific unit (HTTP requests/sec, I/O operations, transactions/sec, files served); compare current traffic to last week's same-hour traffic.
- Errors = rate of failing requests, explicit (HTTP 500s) or implicit (OK with wrong payload); errors returned to clients are only a fraction of total errors; measure error rates end-to-end rather than only per component.
- Saturation = "how full" the service is, determined by the scarcest critical subsystem; examples: free memory, kbps over storage medium, worker-thread/file-descriptor consumption, CPU load average; hitting 100% utilization of any resource is "usually a mistake"; N+0 counts as imminent.
- Saturation should ideally be measured for all critical resources: CPU, memory, disk, disk I/O, network, power, database connections.
- USE method: for every resource check utilization, saturation, and errors; resources include cores/memory/disk nodes, logical disks, network interfaces, databases, locks.
- Source: sre.google/sre-book/monitoring-distributed-systems/, book first published 2016 — predates the early-2022 evidence boundary.

## Sources
- [official] https://sre.google/sre-book/monitoring-distributed-systems/ (published: 2016-05-03)

## Summary
Google SRE Book Ch. 6 defines the Four Golden Signals — latency, traffic, errors, saturation — as the essential monitoring outputs for every online service, with detailed sub-definitions (tail latency, success vs retryable vs policy-request latency, end-to-end measurement, N+0 saturation caveat) and recommends the USE method for resource inspection.

## Sources
- [official] https://sre.google/sre-book/monitoring-distributed-systems/ (published: 2016-05-03)
