# Kreimeier 2003 method-category coverage audit — exact headings and per-category characteristics (GDD / Discourse by Anecdote / FADT / 400 Rules / Patterns / Lexicon)

## Metadata
- **Note ID**: `db022f`
- **Tags**: `Kreimeier`, `method-categories`, `coverage-check`, `game-design-document`, `discourse-by-anecdote`, `FADT`, `400-Project`, `patterns`, `lexicon-approach`, `Q2`, `pre-2021`, `primary`
- **Quality Score**: 96/100
- **Created**: 2026-11-26T09:32:01

## Content
## Task requirement: precise coverage check of the five named categories in Kreimeier's survey
Source (PRIMARY): Bernd Kreimeier, "Game Design Methods: A 2003 Survey", Game Developer/Gamasutra, 2003-03-03. Full text verified twice (cached copies: .ms_agent/web_search/20261126T012407Z_f4392cb5a7ae/bodies/000.md and .ms_agent/web_search/20261126T012737Z_59357d7c9120/bodies/003.md). URL: https://www.gamedeveloper.com/design/game-design-methods-a-2003-survey

### The article's section headings ARE the method taxonomy (verbatim order)
1. The Aim Of Game Design Methods
2. **Game Design Documents**
3. **Discourse by Anecdote**
4. **Formal Abstract Design Tools**
5. **The 400 Project: Rules**
6. **Patterns**
7. **The Lexicon Approach**
8. Open Questions
Plus a closing References list of 30 numbered items. Note on exact wording: the task-named "Formal Abstract Design Tools (FADT)" appears without "(FADT)" in the heading but FADT is used throughout the body; "Lexicon Approach" appears as "The Lexicon Approach"; the body says "The design document (or 'Design Bible Method')" under the plural heading "Game Design Documents".

### Category-by-category characteristics (as stated by Kreimeier)

**(2) Game Design Documents / "Design Bible Method"**
- Status: "Possibly the earliest attempt to define a game design method is the game design document." "a common attempt to organize the development process."
- Surface consensus but contested details: "there is consensus that some amount of documentation is always needed, yet the details a design document should contain are often debated."
- Methodhood test: must specify "what type of information to include, how to organize that information, and how to maintain it", plus "revision control and editing privileges".
- Rejection: "The design document approach has been rejected by some (e.g. [3] Mark Cerny)". "Taken to its extreme, it is often found unworkable."
- Self-defeating detail: "by adding more details to the prescription, the maintenance overhead is only increased."
- What works in practice: "primarily the smaller design documents used in the early stages… i.e. treatments and outlines, are the most helpful application".
- Conceptual model: template = "a structured way of asking the designer questions, thereby forcing decisions"; hierarchy = decision tree ending in a leaf = the game.
- Fatal flaw named: "it attempts a single top-down solution at a time when game design as a craft is lacking both overarching concepts and complete foundation"; also "the structured query approach is sequential, which does not suit well a game development process based on prototyping, iteration and progressive refinement".
- Granularity/team-context issue: revision history depth; "for most team members, the decision itself and its immediate implications are more relevant than annotation capturing objectives and concerns, or rejected alternatives".
- Conclusion: "it is possible that design documents approach cannot be taken much further. It is possible that design document structures for production use simply do not exist outside specific domains, such as certain well-understood game genres."
- Salvageable concept: "structured query" preserved via piecemeal analysis methods.

**(3) Discourse by Anecdote** (Kreimeier's critical label, not a self-described method)
- Definition: "game design experience is presented as a narrative, e.g., as a series of anecdotes and invented dialogs, sometimes as recommendations derived from interviews, or simple as annotated transcript."
- Exemplars: Chris Crawford's *Art of Computer Game Design* [6] ("one of the earliest examples"); Françoise Laramée (ed) *Game Design Perspectives* [21] ("the most recent example of discussing game design with minimal formal constraints"); Rollings & Morris *Game Architecture and Design* [22] (fictional dialog and anecdote); Saltzman (ed) *Game Design - Secrets of the Sages* [23] (recommendations from interviews); Rouse *Game Design: Theory & Practice* [29] (annotated transcript).
- Fails criterion 4 (formalization): these are "examples of forms found outside the context of game design".
- Relationship to patterns: "The narrative, anecdotal representation of knowledge is the predecessor of Alexandrian patterns. Thus Alexandrian patterns appear intuitive and accessible without prerequisites in training or adherence to strict form."
- Core defect: "anecdotes… do not lend themselves to placing individual insight into a context of established knowledge. Anecdotes often don't use existing terminology, or worse, they redefine established terms."
- Worked example of terminology drift: Crawford's "triangularity" / "asymmetric relationship" vs. established game-theoretic "dominant strategy" (analysis dating to von Neumann & Morgenstern 1944); matching 400 Rule formulation would be "Prevent dominant strategies"; Ernest Adams' "A Symmetry Lesson" [30]. "discussions of game design rarely make references to game theory explicit, or employ established terminology and notation. This appears to be a natural consequence of the anecdoctical form."
- Verdict: "while anecdotes are a natural choice to begin the game design discourse, the time has come to advance beyond this form."

**(4) Formal Abstract Design Tools (FADT)** — Doug Church, 1998/1999
- Nature: "Church's suggestion of 'Formal Abstract Design Tools' in 1998 marks an early explicit demand for a shared vocabulary. It was also the introduction to conceptual tools specific to game design problems."
- Church's own definition quoted by Kreimeier: "'formal, implying precise definition and the ability to explain it to someone else; abstract, to emphasize the focus on underlying ideas, not specific genre constructs; design as in [game design]; and tools since they will form the common vocabulary [needed as an instrument for design]'."
- Content: comparative analysis of several games; three examples INTENTION, PERCEIVED CONSEQUENCE, STORY (definitions verbatim in notes d60e40 / 4ac114).
- Kreimeier's positive assessment: "Indeed, Church's FADTs are more than just mutually agreed upon definitions of game design terms. PERCEIVED CONSEQUENCE is not only specific to interactive media, it also lends itself directly to explicit implementation requirements."
- Critique: "By not clearly separating the idea of a vocabulary from that of methods, Church seems to restrain himself to definition instead of recipe… The instrumental notion of 'tools' has outlived both FADT and its complement, the 'game design lexicon'. Definitions are instruments only in the most abstract sense; why not aim for recipes, procedures, or instructions?"
- Further material harvested from the defunct Gamasutra "Game Design Lexicon" forum [28]: "In 1999, at least 25 terms were submitted by almost as many contributors" (24 listed verbatim in note 4ac114).

**(5) The 400 Project: Rules** — Barwood & Falstein
- Origin: "Hal Barwood's '400 Rules', introduced at GDC 2001 [1], led to the '400 Project' spearheaded by Noah Falstein (whose quest for 'Fundamental Principles of Interactive Entertainment' dates back at least to 1996 [9])." GDC 2002 "More of the 400" [2]; "Better By Design" column [10]-[13]; site [14].
- Format: five-part rule template (imperative statement; domain of application; rules it trumps; rules it is trumped by; examples and counter-examples).
- Trumping = bi-directional precedence web; "a solution that does not scale well" (Kreimeier).
- Epistemic stance: rules "inspired from linguistics, 'avoiding potentially rigid software engineering techniques as the template for game design'"; "Rules can be bent, others can be broken"; "Use common sense when applying rules".
- Progress metric: "averaging about one rule per month" since March 2002; 19 rules published as of Feb 2003 (numbered 1–17, 20, 21).
- Weaknesses: non-systematic revision/refinement; implicit scope/context; open question whether rules are bounded by design objectives.

**(6) Patterns** — Alexandrian / Björk, Lundgren & Holopainen
- Lineage: "Alexandrian patterns originated in architecture and have since been successfully applied in more rigid domains such as software engineering"; Kreimeier's own "The Case for Game Design Patterns" [19]; Holopainen & Björk CGDC Tampere 2002 workshop [17]; GDC 2003 lecture [18].
- Nature: "At its core, a pattern is a template structure in which experiential knowledge is entered." Preserves structured query "yet by themselves lack the unified global structure implied by the design document method."
- Interaction handling: annotation sections resembling trumping; hierarchy inherent — "new patterns can be defined by combining two or more existing ones"; pattern languages "beyond a mere collection of patterns are a complex topic best considered separately".
- Published examples (verbatim): FILTER; PROXY; PREDICTABLE CONSEQUENCE; PAPER-ROCK-SCISSORS; PRIVILEGED MOVE; WEENIE; WEENIE CHAIN.

**(7) The Lexicon Approach** — IC² / Burkat, Spector, Thibault
- Rationale: "Rules, patterns and FADT require definitions - a vocabulary. Without definitions specific to game design, statements about game design are restricted to terms not specific to game design… in the absence of a game design vocabulary, rules and patterns will describe games using terminology borrowed from other media" (example: SUSPENSION OF DISBELIEF).
- Risk if not done: "a growing set of increasingly disconnected rules, patterns or FADT that establish different and even contradictory definitions within each individual scope".
- Asymmetry: "Methods are no replacement for a shared vocabulary. Every pattern or rule can define a part of a vocabulary, but not every vocabulary term is a pattern, or warrants its own rule." Using patterns as definitions "biases the designer to create, say, a pattern where just a simple definition is needed".
- The project: hosted by IC² / University of Texas at Austin, headed by Patrick (Patrik) Burkat, with Warren Spector and Aaron Thibault; deliverable "an HTML thesaurus and an XML compatible lexicon of a polyhierarchical vocabulary, distinguishing three user groups: video game production, game designers and developers, and players"; methods = local focus groups, surveys, ethnographic methods.
- Status claim: "The latest addition to this line-up"; "Efforts like the 'Game Lexicon Project' close the circle: while a lexicon on its own will never suffice as a tool, it is the indispensable complement to any conceptual tool or method."

### Cross-cutting comparison (my organization; quoted content is Kreimeier's)
| Category | Formalized? | Abstract? | Procedural recipe? | Vocabulary role | Unified global structure? |
|---|---|---|---|---|---|
| Game Design Document | yes (template) | partially | yes (top-down query) | none | intended, but judged likely unattainable |
| Discourse by Anecdote | no | no | no | ad hoc, conflicting | no |
| FADT | partially | yes | no (definition not recipe) | yes (its main role) | no |
| 400 Rules | yes (5-part template) | yes | yes (imperative instruction) | partial | trumping web, "does not scale well" |
| Patterns | yes (pattern template) | yes | partially | partial | lacks unified global structure |
| Lexicon | yes (thesaurus/XML) | yes | no (definitions only) | yes, primary | polyhierarchical but "will never suffice as a tool" |

## KEY FACTS
- Kreimeier's survey contains exactly eight sections, six of which name method categories: Game Design Documents, Discourse by Anecdote, Formal Abstract Design Tools, The 400 Project: Rules, Patterns, The Lexicon Approach.
- All five task-named categories are confirmed present in the original article with those exact (or near-exact) wordings.
- Kreimeier names the Game Design Document/"Design Bible Method" as "possibly the earliest attempt to define a game design method" and the only category claiming a unified global structure.
- Kreimeier holds the unified design-document structure probably cannot be achieved: "design document structures for production use simply do not exist outside specific domains, such as certain well-understood game genres."
- "Discourse by Anecdote" is Kreimeier's coinage for pre-method design writing; earliest cited example Chris Crawford's Art of Computer Game Design, latest Game Design Perspectives (Laramée, ed., 2002).
- Kreimeier identifies anecdote's key defect as terminological: anecdotes "often don't use existing terminology, or worse, they redefine established terms" (Crawford's "triangularity"/"asymmetric relationship" vs game theory's "dominant strategy", traceable to 1944).
- Kreimeier credits FADT (Church, 1998/1999) as "an early explicit demand for a shared vocabulary" and "the introduction to conceptual tools specific to game design problems", but criticizes it as "definition instead of recipe".
- Kreimeier states the 400 Project's rules are "inspired from linguistics, 'avoiding potentially rigid software engineering techniques as the template for game design'" and that their revision "has not been systematic".
- Kreimeier states patterns "by themselves lack the unified global structure implied by the design document method".
- Kreimeier states the lexicon is "the indispensable complement to any conceptual tool or method" but "on its own will never suffice as a tool".
- Kreimeier's fragmentation warning: disconnected rules/patterns/FADT "establish different and even contradictory definitions within each individual scope".
- The 400 Project had published 19 numbered rules by February 2003 at "about one rule per month"; the Game Design Lexicon forum collected "at least 25 terms" from "almost as many contributors" in 1999.
- Seven published game design patterns named verbatim: FILTER, PROXY, PREDICTABLE CONSEQUENCE, PAPER-ROCK-SCISSORS, PRIVILEGED MOVE, WEENIE, WEENIE CHAIN.
- Lexicon Project deliverable: HTML thesaurus + XML-compatible polyhierarchical lexicon for three user groups (video game production; game designers and developers; players), built via focus groups, surveys and ethnographic methods.

## NAMES MENTIONED
- Game Design Documents / Design Bible Method / treatments / outlines
- Discourse by Anecdote
- Formal Abstract Design Tools (FADT) / INTENTION / PERCEIVED CONSEQUENCE / STORY
- The 400 Project: Rules / trumping / domain / "Name That Trump" / "Use common sense when applying rules" / "Prevent dominant strategies"
- Patterns / Alexandrian patterns / pattern language / FILTER / PROXY / PREDICTABLE CONSEQUENCE / PAPER-ROCK-SCISSORS / PRIVILEGED MOVE / WEENIE / WEENIE CHAIN
- The Lexicon Approach / Game Design Lexicon forum / Lexicon Project / Game Lexicon Project / SUSPENSION OF DISBELIEF
- Bernd Kreimeier; Doug Church; Hal Barwood; Noah Falstein; Mark Cerny; Jussi Holopainen; Staffan Björk; Chris Crawford; Richard Rouse; Andrew Rollings; Dave Morris; Françoise Laramée; Marc Saltzman; Troy Dunniway; Ernest Adams; Harvey Smith; Randy Smith; Warren Spector; Patrik (Patrick) Burkat; Aaron Thibault; Georges Polti; David Freeman; Christopher Vogler; Joseph Campbell; von Neumann; Oskar Morgenstern; Christopher Alexander
- IC² (University of Texas at Austin); IGDA; GDC 2001/2002/2003; CGDC Tampere 2002; Game Developer magazine; Gamasutra

## Summary
Exact-coverage verification that Kreimeier's 2003 survey enumerates precisely six method categories (Game Design Documents, Discourse by Anecdote, Formal Abstract Design Tools, The 400 Project: Rules, Patterns, The Lexicon Approach) with each category's defining features, strengths and named limitations.

## Sources
- [primary] https://www.gamedeveloper.com/design/game-design-methods-a-2003-survey (published: 2003-03-03)
