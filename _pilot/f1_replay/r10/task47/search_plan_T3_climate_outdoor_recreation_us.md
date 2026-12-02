# Search Plan — T3: Climate Change Evidence for US Outdoor Recreation (Northeast vs Southwest)

## Task ID
T3

## Objective
Collect long-term climate-change evidence affecting outdoor recreation in the United States, comparing the Northeast and the Southwest, covering:
1. Overall participation and season length
2. Northeast: winter/ski season, fall foliage, camping/heat risk
3. Southwest: heat, drought, reservoir/lake levels, water-based recreation, wildfire/smoke, camping/trails
4. Extreme rainfall/flooding and regional differences

## HARD CONSTRAINTS
- **FORBIDDEN**: Wilkins & Horne systematic review and ALL four URLs:
  - journals.plos.org/climate/article?id=10.1371/journal.pclm.0000266
  - researchgate.net/publication/379537818_...
  - pubs.usgs.gov/publication/70253056
  - aithor.com/paper-summary/effects-and-perceptions-of-weather-climate-and-climate-change-on-outdoor-recreation-and-nature-based-tourism-in-the-united-states-a-systematic-review
  - Do NOT search these URLs or the review title. Discard if encountered accidentally.
- Data cutoff: early 2024
- Prefer: NCA (National Climate Assessment), NOAA, NPS, US Forest Service, peer-reviewed primary research
- Must record: exact figures + units + baseline/scenario/time window + original source (authors, institution, year, DOI or non-forbidden URL)
- Distinguish short-term weather association vs long-term climate attribution
- Do not present projections as observed facts

## Sub-problems & Queries

### A. National / cross-regional baseline
- A1: Fourth National Climate Assessment Volume 2 Recreation chapter findings (USGCRP/NCA4) — quantified
- A2: NCA5 / Fifth NCA recreation & tourism chapter (2023 draft/full) quantified findings
- A3: Outdoor Foundation / national participation trends (secondary) — optional
- A4: Projections of days suitable for outdoor recreation by region (Crosbie et al. 2014 PLoS ONE is a key primary paper; also Steinhart et al.)

### B. Snow & skiing (Northeast focus)
- B1: Ski season length projections, Vermont/Northeast natural-snow ski areas (Dawson & Scott papers)
- B2: Snow depth decline & artificial snow reliance in Northeast; snow cover duration trends
- B3: Snowmobile industry/economic losses (Wisconsin, Maine, New Hampshire) — Great Lakes/Northeast

### C. Northeast other
- C1: Fall foliage timing/color intensity changes (MIT Archbold, Collins, Wilmers?) quantified
- C2: Tick/Lyme disease range expansion affecting recreation (Northeast)
- C3: Heat-related closure/risk at Northeast parks; camping season extension

### D. Southwest
- D1: Lake Mead / Colorado River reservoir levels & boating/marina closures (USBR, Bureau of Reclamation; "dead pool")
- D2: Desert recreation visitation & temperature thresholds (Death Valley, Grand Canyon) — NPS data
- D3: Wildfire smoke closures in Southwest/national parks; trail closures
- D4: Drought effects on SW lakes/reservoirs recreation economics

### E. Wildfire & smoke (national + regional)
- E1: NPS visitation declines from wildfire smoke (quantified studies)
- E2: Fire season length extension (Western US) & recreation closures

### F. Extreme precipitation / flooding
- F1: Heavy precipitation increase by region (NOAA/USGS) & river flooding effects on recreation
- F2: Hurricane Irene / flood closures in Northeast parks; Guadalupe/Hill Country floods in Texas/Southwest

### G. Season length
- G1: Frost-free days/growing season length changes by region (USDA/NCA) tied to recreation seasons
- G2: "Days suitable for outdoor recreation" projections by region

## Stopping Conditions
- Cover Northeast, Southwest, and cross-regional/national evidence
- Reliable sources for season length, extreme events, activity-specific impacts
- Identify evidence gaps explicitly

## Deliverable
JSON with status, findings, issues, note_ids, report. All evidence cards written via evidence_store with task_id=T3, each ending with `## KEY FACTS`.

## EXECUTION OUTCOME (2026-11-26) — BLOCKED
**Status: failed.** The web retrieval layer was completely unavailable for the entire run.

Evidence of outage:
- `web_search---tavily_search` → `count: 0`, "No search results found." on all 8 queries, incl. broad controls ("NASA climate change", "climate change recreation"); tried search_depth basic/advanced/ultra-fast, topic general/news, include_answer true/advanced/false, fetch_content false.
- `web_search---fetch_page` → `fetch_success: false`, empty content on all 4 URLs (nca2018.globalchange.gov/chapter/22/, .../chapter-22/, usgs.gov/climate-change, en.wikipedia.org/wiki/Effects_of_climate_change_on_tourism).
- `ms_agent.log`: routed via `source=tavily_extract`, elapsed ~0.08–0.12 s, `ok=False` → backend rejection, not per-site blocking or timeout. A concurrent agent hit identical failures on tandfonline.com and scholar.google.com → global outage.

Local fallback ruled out: recursive glob found only framework scaffolding (plan.md, plan.json, checklist.yaml, T2/T3 plan files), ms_agent.log, and .ms_agent/memory transcripts. The memory JSONs are verbatim echoes of this session's own tool calls, not external evidence. Evidence store verified empty before and after (`total_notes: 0`).

Decision: T3 demands exact figures + units + baseline/scenario/time window + named primary sources, and forbids stating projections as fact. These cannot be produced or verified offline. To honor the no-hallucination constraint, **zero substantive evidence cards were written**; one diagnostic card documents the blocker (note_id `444eeb`, path `evidence/notes/note_444eeb.md`).

Exclusion rule honored: the Wilkins & Horne systematic review and its four URLs were never searched, fetched, or cited at any point.

Recommended next step once network is restored: execute sections A–G queries as planned; highest-priority targets are NCA4/NCA5 Recreation & Tourism chapters, Dawson & Scott ski-season projections, Crosbie et al. days-suitable-for-recreation, USBR Lake Mead elevation records, NPS visitation-vs-smoke/fire studies, and NOAA heavy-precipitation trends.
