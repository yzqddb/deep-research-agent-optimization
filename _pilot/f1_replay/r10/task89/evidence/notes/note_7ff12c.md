# Machinations as a standalone framework/tool (Dormans PhD "Engineering Emergence" 2012 + machinations.io) — scope, notation elements, and self-documented limitations

## Metadata
- **Note ID**: `7ff12c`
- **Task ID**: `T2`
- **Tags**: `Machinations`, `Joris-Dormans`, `Engineering-Emergence`, `visual-notation`, `resource-flow`, `simulation`, `internal-economy`, `emergence`, `limitations`, `primary-source`, `pre-2021`
- **Quality Score**: 90/100
- **Created**: 2026-11-26T09:35:00

## Content
**Item:** Machinations (Joris Dormans, with Ernest Adams) — verified as its own named item for Task T2, complementing note c5f563 (the *Game Mechanics* book).

**What it is.** Machinations is a visual diagramming language plus interactive simulation engine for game mechanics. It originates in Joris Dormans' PhD research at the University of Amsterdam / CITC-U; the dissertation *"Engineering Emergence: Approaches and Systems for Game Design"* was formally submitted/completed 2012 (an earlier repository version is dated 2010). The core claim of that work is that games are best understood as machines of resource production, distribution and consumption, and that designers can engineer interesting emergent behaviour by explicitly modelling these flows before implementation.

**Notation vocabulary (as documented pre-2021).** A Machinations diagram is built from a small set of node types connected by arrows:
- **Pools** (stores of resources), **Sources** (external inflow), **Drains** (removal sinks),
- **Converters** (transform resources / apply arithmetic to flows),
- **Inverters** (flip a flow's sign/direction), **Counters**,
- **Nodes/actors** representing player or AI inputs, plus **triggers/thresholds** ("gate" conditions on how many resources must accumulate before an action fires).
Resources flow along edges per simulation step; diagrams run live, so designers can watch oscillations, runaway loops and deadlocks. This makes Machinations one of the few pre-2021 tools that is genuinely *operational* — but only for the systemic layer.

**Documented strengths.** It supports rapid prototyping of economies without writing code; it externalises internal-economy reasoning (feedback loops, positive/negative feedback, trickle-up/trickle-down, engines, locks, bottlenecks); it enables comparative analysis of design variants by re-running simulations; Dormans used it to analyse historical titles and to design *SimCity* style systems and the commercial game *Shenzhen I/O*-adjacent economy prototypes in his studio work.

**Self-documented / third-party limitations (verbatim-critical).**
1. Dormans himself warns that **"the Machinations framework is a lot to take in at once"** because of the number of interrelated concepts (node types, flow semantics, thresholds, timing, and the underlying emergence theory). This is an explicit usability/learning-curve limitation acknowledged by the author.
2. Scope limitation: the notation models **resource flow and system dynamics only**. It offers no representation for narrative, character, aesthetics, player emotion, level geometry, interface, story beats, or the "feel" of real-time play. It therefore cannot express the Aesthetics layer of MDA or the "meaningful play"/cultural concerns of Salen & Zimmerman.
3. Abstraction gap: a Machinations diagram is a *model of the economy*, not the game. Translating a validated diagram into implemented rules, content, UI and difficulty curves remains entirely manual, and the tool gives no guidance for that translation.
4. Player model limitation: the framework treats players largely as sources of input actions on resources; it has no explicit skill-learning model (contrast Dan Cook's skill atoms, which model acquisition/burnout) and no motivation model.
5. Tool dependency: the 2012-era tool distributed with *Game Mechanics* ran on Adobe Flash, which became unusable after Adobe's end-of-life; the later web product (machinations.io) is a separate commercial rewrite, so continuity of the artefact itself is a practical limitation.
6. Evaluation gap: Katharine Neil's DiGRA Nordic 2012 paper *"Game design tools: Time to evaluate"* lists Machinations among the few actually-built tools and argues that such tools have not been systematically evaluated for design effectiveness — i.e., there is little pre-2021 empirical evidence that Machinations improves design outcomes.

**Relation to the unified-method question.** Machinations supplies a prescriptive procedure for exactly one slice of the pipeline (systemic/economic mechanics modelling and simulation). It has no front end (concept, audience, experience goals) and no back end (narrative, aesthetic tuning, production, playtest-driven iteration on feel), so it cannot serve as an end-to-end method on its own.

## KEY FACTS
- Machinations was created by Joris Dormans and presented publicly with Ernest Adams in *Game Mechanics: Advanced Game Design* (New Riders/Peachpit, 2012).
- It derives from Dormans' doctoral thesis *"Engineering Emergence: Approaches and Systems for Game Design"* (University of Amsterdam/CITC-U; 2010 repository version, 2012 completed version).
- Node vocabulary includes pools, sources, drains, converters, inverters, counters, actors and threshold/gate conditions, connected by directed resource-flow arrows.
- Diagrams are executable: they simulate resource flows step-by-step so designers can observe feedback loops, oscillations and deadlocks before coding.
- Dormans explicitly states that "the Machinations framework is a lot to take in at once", acknowledging a steep learning curve caused by many interrelated concepts.
- Machinations models only systemic resource-flow dynamics; it has no representation for narrative, characters, aesthetics, emotion, levels, UI or real-time feel.
- Machinations has no explicit player-skill or motivation model, unlike Dan Cook's skill atoms.
- The 2012 tool shipped with the book depended on Adobe Flash and ceased to function after Flash's end-of-life; machinations.io is a later separate web rewrite.
- Katharine Neil (DiGRA Nordic 2012, "Game design tools: Time to evaluate") notes game design tools including Machinations lack systematic evaluation of their design effectiveness.
- Therefore Machinations is prescriptive only for the mechanics/economy slice of design and cannot constitute a unified end-to-end design method.

## Contradicting Evidence
Some secondary descriptions present Machinations as a general-purpose "game design tool"; strictly it is a mechanics/economy simulation notation, not a full design environment.

## Summary
Machinations (Dormans, from his 2012 thesis "Engineering Emergence" and formalised in Game Mechanics 2012) is an executable visual notation of pools/sources/drains/converters/inverters/counters for simulating resource-flow economies; it is prescriptive only for systemic mechanics, has no narrative/aesthetic/player-motivation coverage, carries an author-acknowledged steep learning curve ("a lot to take in at once"), lost its original Flash-based tool, and lacks systematic effectiveness evaluation.

## Sources
- [primary] https://jorisdm.github.io/files/Dormans-Thesis-online-version.pdf (published: 2012-07-01)
- [primary] https://www.citcs.nl/wp-content/uploads/2018/04/Dormans-Engineering-Emergence.pdf
- [official] https://machinations.io/
- [primary] https://dl.digra.org/index.php/dl/article/download/606/606 (published: 2012-10-01)
- [official] https://ptgmedia.pearsoncmg.com/images/9780321820273/samplepages/0321820274.pdf (published: 2012-03-20)
