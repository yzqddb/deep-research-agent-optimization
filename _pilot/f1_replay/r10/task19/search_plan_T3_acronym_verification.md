# Research Plan — T3: Verify academic monitoring/observability system names

## Constraint (hard)
PROHIBITED SOURCE — must never be opened, read, cited or relied upon:
- "A Survey on Observability of Distributed Edge & Container-Based Microservices" (Usman, Ferlin, Brunstrom, Taheri), IEEE Access 2022
- https://ieeexplore.ieee.org/document/9837035/
- https://pureadmin.qub.ac.uk/ws/portalfiles/portal/577257166/A_Survey_on_Observability_of_Distributed_Edge_amp_Container-Based_Microservices.pdf
- https://doi.org/10.1109/ACCESS.2022.3193102
- Also avoid ieeexplore.ieee.org/iel7/6287639/6514899/09837035.pdf (same paper's PDF mirror)
Any search result that is this paper must be discarded, not read.

## Target systems (exact-name accounting required)
1. EMMCS
2. ZerOps4E
3. FMonE
4. SmartX MVF
5. CLAMBS

## Per-system attributes to establish
- Exact source name / acronym expansion (as written by originating source)
- Scope (edge / cloud / fog / multi-cloud / microservices / container)
- Multi-tenancy support: yes / no / not applicable + evidence
- Multi-layer monitoring: yes / no / not applicable + criterion + evidence
- Telemetry sources: metrics / logs / traces / other
- Open-source status at early 2022
- Publication / source date

## Independent enumerative sources identified (allowed)
- arXiv:2206.07091 "Monitoring Fog Computing: a Review, Taxonomy and Open Challenges" (Bermbach et al.) — has sections 5.1 FMonE, 5.4 Osmotic Monitoring/CLAMBS; contains comparative tables. PRIMARY SPINE.
- arXiv:2102.09001 "Towards AIOps in Edge Computing Environments" (Bermbach, Wacker, Gulenko) — first-party ZerOps4E description.
- rajivranjan.net PDFs: CLAMS 2014 (Alhamazani et al.) and "Osmotic Monitoring of Microservices between the Edge and Cloud" (Souza et al. 2018).
- MDPI Appl. Sci. 9(10):2045 (Rathore/Kim) + Wiley ETT 33(8) e3819 (Usman/Kim) for SmartX MVF; GIST SmartX Multi-Sec (IEEE Access 2021) as corroborating (not the prohibited paper).
- IJACSA 10(1) for EMMCS (Khoudali, Benzidane, Sekkaki, 2019).

## Steps
1. Round 1: name-targeted searches for each acronym (done partially).
2. Round 2: read full text of allowed primary/independent sources; extract attribute-level detail (telemetry, multi-tenancy, layers, open-source repos, dates).
3. Round 3: verify open-source status via GitHub/repos; find additional named academic systems from the fog-computing survey's enumerative tables only if useful.
4. Write evidence cards per system with KEY FACTS; report gaps explicitly rather than inferring.

## Acceptance criteria
Each of the 5 systems has: expansion, scope, multi-tenancy verdict, multi-layer verdict, telemetry list, open-source-at-early-2022 verdict, date — each backed by a non-prohibited source, or explicitly marked "not found".
