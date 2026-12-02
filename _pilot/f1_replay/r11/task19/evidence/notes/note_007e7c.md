# Google SRE Book Ch.6 "Monitoring Distributed Systems" — official definitions (monitoring, white-box/black-box, dashboard, alert, root cause, node)

## Metadata
- **Note ID**: `007e7c`
- **Task ID**: `T2`
- **Tags**: `google-sre`, `monitoring`, `golden-signals`, `primary-source`, `alerting`, `definitions`, `pre-2022`
- **Quality Score**: 98/100
- **Created**: 2026-11-26T04:53:41

## Content
**Primary source:** Google Site Reliability Engineering book, Chapter 6 "Monitoring Distributed Systems," written by Rob Ewaschuk, edited by Betsy Beyer. Published by O'Reilly Media, copyright © 2017 Google, Inc.; freely published online at https://sre.google/sre-book/monitoring-distributed-systems/ under CC BY-NC-ND 4.0. (Well within the "available by early 2022" boundary — the book first appeared in 2016.)

## Definitions section (verbatim, with Google's own caveat)
The chapter opens this section with: "There's no uniformly shared vocabulary for discussing all topics related to monitoring. Even within Google, usage of the following terms varies, but the most common interpretations are listed here."

- **Monitoring**: "Collecting, processing, aggregating, and displaying real-time quantitative data about a system, such as query counts and types, error counts and types, processing times, and server lifetimes."
- **White-box monitoring**: "Monitoring based on metrics exposed by the internals of the system, including logs, interfaces like the Java Virtual Machine Profiling Interface, or an HTTP handler that emits internal statistics."
- **Black-box monitoring**: "Testing externally visible behavior as a user would see it."
- **Dashboard**: "An application (usually web-based) that provides a summary view of a service's core metrics. A dashboard may have filters, selectors, and so on, but is prebuilt to expose the metrics most important to its users. The dashboard might also display team information such as ticket queue length, a list of high-priority bugs, the current on-call engineer for a given area of responsibility, or recent pushes."
- **Alert**: "A notification intended to be read by a human and that is pushed to a system such as a bug or ticket queue, an email alias, or a pager. Respectively, these alerts are classified as *tickets*, *email alerts*, and *pages*." (Footnote 22: email alerts are "Sometimes known as 'alert spam,' as they are rarely read or acted on.")
- **Root cause**: "A defect in a software or human system that, if repaired, instills confidence that this event won't happen again in the same way. A given incident might have multiple root causes: for example, perhaps it was caused by a combination of insufficient process automation, software that crashed on bogus input, and insufficient testing of the script used to generate the configuration. Each of these factors might stand alone as a root cause, and each should be repaired."
- **Node and machine**: "Used interchangeably to indicate a single instance of a running kernel in either a physical server, virtual machine, or container. There might be multiple *services* worth monitoring on a single machine." Services may be related (e.g., caching server + web server) or unrelated services sharing hardware (e.g., code repository + a Puppet/Chef master).
- **Push**: "Any change to a service's running software or its configuration."

Note the container-relevance: Google's own definition of "node/machine" explicitly includes containers as a running-kernel instance, which grounds monitoring-layer abstraction down to containers.

## Why monitor? (five stated purposes)
1. **Analyzing long-term trends** — e.g., database size/growth rate, daily-active-user growth.
2. **Comparing over time or experiment groups** — e.g., "Are queries faster with Acme Bucket of Bytes 2.72 versus Ajax DB 3.14?"
3. **Alerting** — "Something is broken, and somebody needs to fix it right now! Or, something might break soon, so somebody should look soon."
4. **Building dashboards** — "Dashboards should answer basic questions about your service, and normally include some form of the four golden signals."
5. **Conducting ad hoc retrospective analysis (i.e., debugging)** — "Our latency just shot up; what else happened around the same time?"

Also: monitoring supplies raw input to business analytics and security-breach analysis (explicitly out of scope in the chapter). Key sentence: "Monitoring and alerting enables a system to tell us when it's broken, or perhaps to tell us what's about to break. When the system isn't able to automatically fix itself, we want a human to investigate the alert, determine if there's a real problem at hand, mitigate the problem, and determine the root cause of the problem. Unless you're performing security auditing on very narrowly scoped components of a system, you should never trigger an alert simply because 'something seems a bit weird.'"

Cost of paging: "Paging a human is a quite expensive use of an employee's time... When pages occur too frequently, employees second-guess, skim, or even ignore incoming alerts, sometimes even ignoring a 'real' page that's masked by the noise. Outages can be prolonged because other noise interferes with a rapid diagnosis and fix. Effective alerting systems have good signal and very low noise."

## Symptoms versus causes
"Your monitoring system should address two questions: what's broken, and why?" The "what's broken" indicates the symptom; the "why" indicates a (possibly intermediate) cause. Table 6-1 (Example symptoms and causes), reproduced completely:
| Symptom | Cause |
| I'm serving HTTP 500s or 404s | Database servers are refusing connections |
| My responses are slow | CPUs are overloaded by a bogosort, or an Ethernet cable is crimped under a rack, visible as partial packet loss |
| Users in Antarctica aren't receiving animated cat GIFs | Your Content Distribution Network hates scientists and felines, and thus blacklisted some client IPs |
| Private content is world-readable | A new software push caused ACLs to be forgotten and allowed all requests |

"'What' versus 'why' is one of the most important distinctions in writing good monitoring with maximum signal and minimum noise."

## Black-box versus white-box (anti-false-dichotomy material)
"We combine heavy use of white-box monitoring with modest but critical uses of black-box monitoring. The simplest way to think about black-box monitoring versus white-box monitoring is that black-box monitoring is symptom-oriented and represents active—not predicted—problems: 'The system isn't working correctly, right now.' White-box monitoring depends on the ability to inspect the innards of the system, such as logs or HTTP endpoints, with instrumentation. White-box monitoring therefore allows detection of imminent problems, failures masked by retries, and so forth."

Crucially, Google rejects a rigid binary: "Note that in a multilayered system, one person's symptom is another person's cause. For example, suppose that a database's performance is slow. Slow database reads are a symptom for the database SRE who detects them. However, for the frontend SRE observing a slow website, the same slow database reads are a cause. Therefore, white-box monitoring is sometimes symptom-oriented, and sometimes cause-oriented, depending on just how informative your white-box is."

For debugging telemetry: "When collecting telemetry for debugging, white-box monitoring is essential. If web servers seem slow on database-heavy requests, you need to know both how fast the web server perceives the database to be, and how fast the database believes itself to be. Otherwise, you can't distinguish an actually slow database server from a network problem between your web server and your database." — This is a direct primary-source argument for **cross-component/cross-layer correlated telemetry**.

For paging: "black-box monitoring has the key benefit of forcing discipline to only nag a human when a problem is both already ongoing and contributing to real symptoms. On the other hand, for not-yet-occurring but imminent problems, black-box monitoring is fairly useless."

## Setting reasonable expectations (organizational/operational cost)
"Monitoring a complex application is a significant engineering endeavor in and of itself. Even with substantial existing infrastructure for instrumentation, collection, display, and alerting in place, a Google SRE team with 10–12 members typically has one or sometimes two members whose primary assignment is to build and maintain monitoring systems for their service... every SRE team typically has at least one 'monitoring person.' (That being said... SRE teams carefully avoid any situation that requires someone to 'stare at a screen to watch for problems.')"

"Google has trended toward simpler and faster monitoring systems, with better tools for post hoc analysis. We avoid 'magic' systems that try to learn thresholds or automatically detect causality." Dependency-hierarchy rules ("If I know the database is slow, alert for a slow database; otherwise, alert for the website being generally slow") saw "only limited success"; "Few teams at Google maintain complex dependency hierarchies because our infrastructure has a steady rate of continuous refactoring." One common exception: "If a datacenter is drained, then don't alert me on its latency."

Aspirational caveat: "Some of the ideas described in this chapter are still aspirational: there is always room to move more rapidly from symptom to root cause(s)... it's important that monitoring systems—especially the critical path from the onset of a production problem, through a page to a human, through basic triage and deep debugging—be kept simple and comprehensible by everyone on the team." Also: "the elements of your monitoring system that direct to a pager need to be very simple and robust."

## Tail latency and instrumentation
"If you run a web service with an average latency of 100 ms at 1,000 requests per second, 1% of requests might easily take 5 seconds." "If your users depend on several such web services to render their page, the 99th percentile of one backend can easily become the median response of your frontend." Recommended approach: collect request counts bucketed by latencies (histograms) rather than actual latencies, with approximately exponentially distributed bucket boundaries (example progression 0–10 ms, 10–30 ms, 30–100 ms, 100–300 ms, factor ~3). Footnote 23: "If 1% of your requests are 50x the average, it means that the rest of your requests are about twice as fast as the average. But if you're not measuring your distribution, the idea that most of your requests are near the mean is just hopeful thinking."

## Measurement resolution (cost/performance trade-off)
- "Observing CPU load over the time span of a minute won't reveal even quite long-lived spikes that drive high tail latencies."
- "for a web service targeting no more than 9 hours aggregate downtime per year (99.9% annual uptime), probing for a 200 (success) status more than once or twice a minute is probably unnecessarily frequent."
- "checking hard drive fullness for a service targeting 99.9% availability more than once every 1–2 minutes is probably unnecessary."
- "Collecting per-second measurements of CPU load might yield interesting data, but such frequent measurements may be very expensive to collect, store, and analyze." Mitigation via server-side sampling: (1) record CPU utilization each second; (2) increment the appropriate bucket using 5% granularity buckets; (3) aggregate those values every minute.

## "As Simple as Possible, No Simpler" (design requirement)
Guidelines for what to monitor:
- "The rules that catch real incidents most often should be as simple, predictable, and reliable as possible."
- "Data collection, aggregation, and alerting configuration that is rarely exercised (e.g., less than once a quarter for some SRE teams) should be up for removal."
- "Signals that are collected, but not exposed in any prebaked dashboard nor used by any alert, are candidates for removal."

Standalone-system doctrine (key for "don't over-blend"): "In Google's experience, basic collection and aggregation of metrics, paired with alerting and dashboards, has worked well as a relatively standalone system... It can be tempting to combine monitoring with other aspects of inspecting complex systems, such as detailed system profiling, single-process debugging, tracking details about exceptions or crashes, load testing, log collection and analysis, or traffic inspection. While most of these subjects share commonalities with basic monitoring, blending together too many results in overly complex and fragile systems. As in many other aspects of software engineering, maintaining distinct systems with clear, simple, loosely coupled points of integration is a better strategy (for example, using web APIs for pulling summary data in a format that can remain constant over an extended period of time)."

## Alert-design checklist (five questions)
- "Does this rule detect *an otherwise undetected condition* that is urgent, actionable, and actively or imminently user-visible?" (Footnote 25: "Zero-redundancy (N+0) situations count as imminent, as do 'nearly full' parts of your service!")
- "Will I ever be able to ignore this alert, knowing it's benign? When and why will I be able to ignore this alert, and how can I avoid this scenario?"
- "Does this alert definitely indicate that users are being negatively affected? Are there detectable cases in which users aren't being negatively impacted, such as drained traffic or test deployments, that should be filtered out?"
- "Can I take action in response to this alert? Is that action urgent, or could it wait until morning? Could the action be safely automated? Will that action be a long-term fix, or just a short-term workaround?"
- "Are other people getting paged for this issue, therefore rendering at least one of the pages unnecessary?"

Pager philosophy (four bullets): "Every time the pager goes off, I should be able to react with a sense of urgency. I can only react with a sense of urgency a few times a day before I become fatigued." / "Every page should be actionable." / "Every page response should require intelligence. If a page merely merits a robotic response, it shouldn't be a page." / "Pages should be about a novel problem or an event that hasn't been seen before." Then: "if a page satisfies the preceding four bullets, it's irrelevant whether the page is triggered by white-box or black-box monitoring." And: "it's better to spend much more effort on catching symptoms than causes; when it comes to causes, only worry about very definite, very imminent causes."

## Monitoring for the long term (case studies)
- **Bigtable SRE over-alerting**: SLO was based on a synthetic well-behaved client's mean performance; the worst 5% of requests were often significantly slower. Email and paging alerts fired voluminously, consuming unacceptable engineering time; many pages were non-urgent with rote or no responses, and problems that actually affected users were often missed. Three-pronged remedy: improve Bigtable performance; temporarily dial back the SLO target to 75th-percentile request latency; disable email alerts. Outcome: breathing room to fix longer-term problems.
- **Gmail / Workqueue**: alerts fired when individual tasks were "de-scheduled" by Workqueue (a retrofitted batch distributed process-management system); with many thousands of tasks, each representing a fraction of a percent of users, the setup was unmaintainable. Gmail SRE built a tool to "poke" the scheduler; debates about fully automating the loop, with concerns that a hack would delay a real fix. Lesson: "Pages with rote, algorithmic responses should be a red flag. Unwillingness on the part of your team to automate such pages implies that the team lacks confidence that they can clean up their technical debt. This is a major problem worth escalating."
- **The Long Run**: tension between short-term and long-term availability; "Taking a controlled, short-term decrease in availability is often a painful, but strategic trade for the long-run stability of the system." Page-frequency statistics reviewed quarterly with management, "usually expressed as incidents per shift, where an incident might be composed of a few related pages."

## Conclusion (verbatim requirements relevant to observability systems)
"A healthy monitoring and alerting pipeline is simple and easy to reason about. It focuses primarily on symptoms for paging, reserving cause-oriented heuristics to serve as aids to debugging problems. Monitoring symptoms is easier the further 'up' your stack you monitor, though monitoring saturation and performance of subsystems such as databases often must be performed directly on the subsystem itself. Email alerts are of very limited value and tend to easily become overrun with noise; instead, you should favor a dashboard that monitors all ongoing subcritical problems for the sort of information that typically ends up in email alerts. **A dashboard might also be paired with a log, in order to analyze historical correlations.** Over the long haul, achieving a successful on-call rotation and product includes choosing to alert on symptoms or imminent real problems, adapting your targets to goals that are actually achievable, and making sure that **your monitoring supports rapid diagnosis**."

## KEY FACTS
- Google SRE Book Chapter 6 "Monitoring Distributed Systems" was written by Rob Ewaschuk and edited by Betsy Beyer; copyright 2017 Google, Inc., published by O'Reilly Media; available online at sre.google (book first published 2016) — predates early 2022.
- Google defines Monitoring as "Collecting, processing, aggregating, and displaying real-time quantitative data about a system, such as query counts and types, error counts and types, processing times, and server lifetimes."
- Google defines White-box monitoring as "Monitoring based on metrics exposed by the internals of the system, including logs, interfaces like the Java Virtual Machine Profiling Interface, or an HTTP handler that emits internal statistics."
- Google defines Black-box monitoring as "Testing externally visible behavior as a user would see it."
- Google defines Alert as "A notification intended to be read by a human and that is pushed to a system such as a bug or ticket queue, an email alias, or a pager"; classes are tickets, email alerts, and pages.
- Google defines Dashboard as "An application (usually web-based) that provides a summary view of a service's core metrics."
- Google defines Root cause as "A defect in a software or human system that, if repaired, instills confidence that this event won't happen again in the same way"; one incident may have multiple root causes.
- Google defines Node and machine as interchangeable for "a single instance of a running kernel in either a physical server, virtual machine, or container."
- Google defines Push as "Any change to a service's running software or its configuration."
- Google explicitly states there is "no uniformly shared vocabulary" for monitoring topics, even inside Google.
- Five stated reasons to monitor: analyzing long-term trends, comparing over time or experiment groups, alerting, building dashboards, conducting ad hoc retrospective analysis (debugging).
- Google's monitoring principle: "you should never trigger an alert simply because 'something seems a bit weird.'"
- "Effective alerting systems have good signal and very low noise."
- A monitoring system should address two questions: "what's broken" (symptom) and "why" (cause); "'What' versus 'why' is one of the most important distinctions in writing good monitoring."
- In a multilayered system "one person's symptom is another person's cause", so white-box monitoring is sometimes symptom-oriented and sometimes cause-oriented — Google itself avoids a rigid dichotomy.
- "When collecting telemetry for debugging, white-box monitoring is essential"; you need both the caller's and the callee's view (e.g., web server's perceived database speed and the database's self-perceived speed) to distinguish a slow database from a network problem.
- For paging, black-box monitoring forces discipline to only page when a problem is ongoing and contributes to real symptoms; for not-yet-occurring but imminent problems black-box monitoring is "fairly useless."
- An SRE team of 10–12 members typically has one or two members primarily assigned to build/maintain monitoring systems; every team has at least one "monitoring person".
- Google avoids "magic" systems that learn thresholds or automatically detect causality; complex dependency hierarchies saw only limited success.
- Recommendation: keep basic monitoring a "relatively standalone system"; blending monitoring with profiling, debugging, crash tracking, load testing, log collection/analysis, or traffic inspection "results in overly complex and fragile systems"; prefer "distinct systems with clear, simple, loosely coupled points of integration".
- Tail-latency guidance: collect request counts bucketed by latency (histograms) with approximately exponentially distributed buckets (~factor 3); "the 99th percentile of one backend can easily become the median response of your frontend."
- Resolution guidance: probe status no more than once or twice a minute for 99.9% annual uptime targets (≤9 hours aggregate downtime/year); check hard-drive fullness no more than once every 1–2 minutes; per-second CPU measurement is expensive to collect/store/analyze.
- Four alert-design principles: every page reacts with urgency (only a few times a day before fatigue), every page actionable, every page response requires intelligence, pages about a novel/unseen problem.
- Bigtable case study: SLO dialed back to 75th-percentile latency and email alerts disabled to escape over-alerting; Gmail case study: per-task Workqueue alerting was unmaintainable across many thousands of tasks.
- Page-load metric convention: incidents per shift, reviewed in quarterly reports with management.
- Conclusion requirements: healthy pipeline is simple and easy to reason about; pages focus on symptoms while cause-oriented heuristics aid debugging; "A dashboard might also be paired with a log, in order to analyze historical correlations"; monitoring must "support rapid diagnosis".

## Sources
- [official] https://sre.google/sre-book/monitoring-distributed-systems/ (published: 2016-05-03)
