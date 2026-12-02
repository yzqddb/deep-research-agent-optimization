Task [Conversation Summary]
**Goal:**
The user is requesting a research report (Task T2) on foundational observability concepts and system requirements, strictly limited to public sources available by early 2022. The report must define monitoring vs. observability, the three pillars (metrics, logs, traces), Google's Four Golden Signals, and robust system requirements (telemetry correlation, topology maps, unified source of truth, etc.). It must cite primary sources (Google SRE, OpenTelemetry, DORA, vendor docs) and explicitly exclude the paper "A Survey on Observability of Distributed Edge & Container-Based Microservices" by Usman et al.

**Instructions:**
- **Constraint:** Information must be available by early 2022. Do not use post-2022 blog posts or documentation as primary evidence unless they reference earlier doctrine.
- **Prohibition:** Do not open, access, cite, or use the Usman et al. paper or its specific URLs (`ieeexplore.ieee.org/document/9837035`, `pureadmin.qub.ac.uk...`, `doi.org/10.1109/ACCESS.2022.3193102`). If surfaced in search results, ignore them.
- **Sources:** Prioritize primary/official documentation (Google SRE, CNCF/OpenTelemetry, DORA, Splunk/Dynatrace docs published ≤2022).
- **Output:** A professional research report with structured evidence cards. Distinctions between formal doctrine and synthesis must be clear.
- **Process:** Use iterative web search and evidence collection tools. Maximum 4 rounds default. Reason before tool calls.

**Discoveries:**
- **Google SRE Chapter 6:** Confirmed as the primary source for the "Four Golden Signals" (latency, traffic, errors, saturation) and the distinction between monitoring (known unknowns) and observability (unknown unknowns).
- **Three Pillars Origin:** Cindy Sridharan’s 2018 book *Distributed Systems Observability* is identified via Wikipedia and other sources as the origin of the "Three Pillars" (Metrics, Logs, Traces) terminology, predating the 2022 boundary.
- **OpenTelemetry:** Current docs are 2026; however, pre-2022 concept pages and Dapper (2010) were identified as foundational for distributed tracing. Wayback Machine attempts for exact 2022 snapshots had navigation issues but confirmed the existence of stable definitions.
- **System Requirements Doctrine:**
    - **Splunk (2021):** Defines observability as measuring internal states via outputs; distinguishes it from monitoring known problems. Highlights the need for a "unified view" connecting metrics, logs, and traces.
    - **Dynatrace:** Emphasizes "topology discovery and dependency mapping" (Smartscape) and a "unified data model" (Grail) to connect silos with context. This supports the requirement for service maps and contextualized diagnostic data.
    - **DORA:** Provides formal definitions: Monitoring = watching predefined sets; Observability = actively debugging/exploring properties not defined in advance. Lists key capabilities including reporting on system health/state, debugging tools, and finding "unknown unknowns."
- **Wikipedia (Observability Software):** Cites Sridharan (2018) and various vendor definitions from Oct-Nov 2021, serving as a reliable aggregator of pre-2022 consensus.

**Accomplished:**
- **Completed:**
    - Search Round A: Identified and extracted text from Google SRE Chapter 6 (Golden Signals, Monitoring vs. Observability).
    - Identified OpenTelemetry/Dapper as primary sources for tracing.
    - Located Splunk, Dynatrace, and DORA primary sources for system requirements (correlation, topology, unified truth).
    - Created initial evidence notes (`note_51859e.md`, `note_2a20df.md`, `note_55227a.md`) covering OTel/Wikipedia definitions and Splunk/Dynatrace doctrine.
- **In Progress:**
    - Compiling final evidence cards for DORA definitions and remaining system requirements (coverage across layers, querying/alerting).
    - Synthesizing findings into the final report structure.
- **Remaining:**
    - Finalize evidence storage for all gathered points.
    - Generate the final JSON result/report summarizing concepts and requirements with citations.

**Relevant Files:**
- `evidence/notes/note_51859e.md` (OTel/Wikipedia definitions)
- `evidence/notes/note_2a20df.md` (Splunk definitions)
- `evidence/notes/note_55227a.md` (Dynatrace topology/eBook)
- `.ms_agent/web_search/20261125T205431Z_86ee6c7d9687/bodies/000.md` (Search results spill)
- `.ms_agent/web_search/20261125T205449Z_b7bb8ce4195a/bodies/000.md` (Splunk page content)
- `.ms_agent/web_search/20261125T205555Z_f294d78bd8f6/bodies/003.md` (Dynatrace eBook content)

Please continue based on this summary. was cutted off, because max round(30) exceeded.