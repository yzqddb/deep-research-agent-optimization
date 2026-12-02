# Kreimeier 2003 survey — FULL TEXT details on Game Design Documents, "Discourse by Anecdote", and Open Questions (why methods stay scattered)

## Metadata
- **Note ID**: `89df6c`
- **Tags**: `original-source`, `Kreimeier`, `game-design-document`, `discourse-by-anecdote`, `game-design-vs-development`, `open-questions`, `methodology-dilemma`, `pre-2021`
- **Quality Score**: 95/100
- **Created**: 2026-11-26T09:29:09

## Content
## Source
Bernd Kreimeier, "Game Design Methods: A 2003 Survey", Game Developer / Gamasutra, March 3, 2003 (26-min read; author bio: "Bernd Kreimeier is a physicist, a writer, and a coder at Oddworld, but not a game designer."). Full text cached at .ms_agent/web_search/20261126T012407Z_f4392cb5a7ae/bodies/000.md and re-fetched at .ms_agent/web_search/20261126T012737Z_59357d7c9120/bodies/003.md.
URL: https://www.gamedeveloper.com/design/game-design-methods-a-2003-survey
**Tier: primary (the requested original survey).** Complements existing note `4ac114` by adding the verbatim passages on the design-document and anecdote sections, the four criteria, and the closing Open Questions.

## Framing statement (evidence for "no unified core system yet in 2003")
"At the Game Developers Conference this week in San Jose, two roundtable discussions will be dedicated to the topic of 'game design methods' - that is, methods for planning and defining gameplay. To set the stage, this article presents a cursory overview of past and present efforts to define structured, formal game design methods. Some of the proposals referenced here were originally started several years ago, others were conceived as recently as a few months ago. **This survey does not claim to be complete, and introductions to efforts not presented here will be welcomed to the GDC roundtables.**"

"Compared with the vast body of operational knowledge found in the world of filmmaking, **the game design community is just beginning to articulate the concepts and techniques specific to our medium** in order to establish methods of game design."

## The four criteria verbatim (borrowed from Doug Church)
1. "**Relate to game design.** The method has to be applicable to the actual interaction structure and mechanics of a game, not to concerns related to marketing, production, or management. This restriction is debatable (as it is easily violated), but it does define the scope of this article as well as the roundtables. While methods addressing the development process and its constraints are certainly needed (whether or not their substance is specific to games), they are not considered 'design methods'."
2. "**Have utility** - it should be a 'tool'. A method has to be more than just a list of concrete examples or a definition of a building block. A method involves a procedure, a step-by-step recipe, at least parts of which can be applied by simple, even automatic repetition. In particular, it should address specific and concrete issues occurring during the design stage of game development."
3. "**Be abstract.** A method has to apply to a large, presumably infinite number of game situations or instances. The actual level of abstraction can vary (e.g., genre-specific, or applicable to any interactive medium, etc.) but it has to be at least one step removed from the concrete instance (game or game element)."
4. "**Be formalized.** A method needs some degree of formal structure, some amount of specific organization. Typically this consists of a template structure used repeatedly to contain information. Rollings' use of fictional dialog and anecdote [22] and Rouse's reliance on interview [29] are examples of forms found outside the context of game design."

## Game Design / Game Development boundary (explicit in Kreimeier)
"This article focuses on design - how to plan and define gameplay, and how to make it work. As such, **process and production methods are beyond the scope of this discussion**. According to Cerny [3], **design is properly part of the pre-production stage.** In comparison, most of the conceptual work of movie making is performed before the actual shooting begins, relying on tools such as script and storyboard that have also been applied to game production."
Three open transfer questions: "What are the equivalents of script or storyboard for game pre-production? To what extent are such movie-making methods applicable to making games? How can movie-making methods be adapted to fit the design of interactive games?"

## Why a unified top-down structure fails (verbatim, from the Game Design Documents section)
"If we had a unified, ultimate design document template, it would likely resemble some kind of spreadsheet or document template full of empty fields… The archetypical design document can thus be seen as a form into which the designer fills in the details of a given design-in-progress. The document's hierarchical structure embodies a decision tree, which, once all branches are traversed, places the designer in a leaf representing his game. In other words, **design document templates are a structured way of asking the designer questions, thereby forcing decisions.**"

"**The problem with the structured query approach is that it attempts a single top-down solution at a time when game design as a craft is lacking both overarching concepts and complete foundation.**"

"Furthermore, **the structured query approach is sequential, which does not suit well a game development process based on prototyping, iteration and progressive refinement.** Capturing document iterations by revision control raises issues of depth of the revision history. For production purposes, only the most recent change is relevant. There are also issues of granularity: for most team members, the decision itself and its immediate implications are more relevant than annotation capturing objectives and concerns, or rejected alternatives… However, given the complexity of the document maintenance task, **it is possible that design documents approach cannot be taken much further. It is possible that design document structures for production use simply do not exist outside specific domains, such as certain well-understood game genres.**"

"To preserve the concept of structured query in the absence of such a unified top-level structure, **methods are needed to conduct design analysis piecemeal**, discussing specific design concepts in isolation. Ideally, such methods will enable the designer to make connections between such isolated concepts for purposes of design by composition, as well as to progress from building blocks to higher levels of abstraction."

Also: "On some level, most discussions about game design methods can be considered part of a discourse on how to write a design document. Methods are tools used to extract, identify, refine, and organize knowledge… **Game design is typically a process of iterative refinement [11], and documenting intermediate results is an inherent part of any such refinement process.**"

## Additional verbatim passages recovered from full text (Patterns / Lexicon / Open Questions sections)

### Patterns section — why patterns lack unification
"Alexandrian patterns **originated in architecture** and have since been successfully applied in more rigid domains such as software engineering… At its core, a pattern is a template structure in which experiential knowledge is entered. Like the 400 Rule format, pattern templates preserve the idea of structured query, **yet by themselves lack the unified global structure implied by the design document method.** Alexandrian patterns incorporate a mechanism resembling trumping, as they attempt to capture side effects of, and interactions between, patterns in annotation sections. The notion of hierarchy is inherent to pattern formats, as new patterns can be defined by combining two or more existing ones. **Pattern languages appear to offer a roadmap to arrange individual patterns within a higher level structure, however, pattern languages beyond a mere collection of patterns are a complex topic best considered separately.**"

### 400 Rules section — Falstein's own positioning + limits
"Falstein further discusses [11] Rules as a method, **describing game design as a process of iterative refinement that requires knowledge of human nature**. Consequently, **Rules are inspired from linguistics, 'avoiding potentially rigid software engineering techniques as the template for game design'.** The assertion that 'Rules can be bent, others can be broken…' would defeat the assertive, authoritative choice of imperative rules in the absence of explicit trumping hierarchy. Falstein writes: '**Rules are tools that provide instructions to the designer, not just observations on the nature of what has been done previously. To be most useful, they must be reasonably concrete and aimed at practical use, not pure academic discourse.**' A similar point from a later installment [13] formulated **a rule about rules: 'Use common sense when applying rules'.**"

"While new rules have been introduced steadily, **the revision and refinement of existing rules has not been systematic.** Perhaps the 400 Rule to receive the most thorough peer review so far is 'Let Players Turn the Game Off'. Most of the peer discussion has focused on trumping. 'Name That Trump' [12] observes that trumping rules are sometimes implied by the recognition that counter-examples to a rule exist. **The issue of whether or not Rules are limited by a scope defined through design objectives is still open. Rules apply within specific contexts, but the 400 Rule does not make that context explicit.** The concept of scope is not to be confused with the Rule definition of 'domain'."

### Lexicon Approach section — the fragmentation risk stated explicitly
"'SUSPENSION OF DISBELIEF' [2] is a good example of [terminology borrowed from other media]. Patterns, rules and FADT alike exhibit in varying degrees the capacity to bundle a name, definition, and implementation description… **The risk, however, is a growing set of increasingly disconnected rules, patterns or FADT that establish different and even contradictory definitions within each individual scope.** Thus patterns, rules etc. cannot replace definitions… **the attempt to use them as such biases the designer to create, say, a pattern where just a simple definition is needed** [17]."
"**Efforts like the 'Game Lexicon Project' close the circle: while a lexicon on its own will never suffice as a tool, it is the indispensable complement to any conceptual tool or method.**"
Lexicon deliverable verbatim: "an HTML thesaurus and an XML compatible lexicon of a polyhierarchical vocabulary, distinguishing three user groups: video game production, game designers and developers, and players"; methods = "local focus groups and surveys, and ethnographic methods".

### Open Questions section — additional framing sentences
"The use of examples -- instances found in published games -- is the common denominator. However, our goal is to abstract from individual examples… Taking abstraction too far simply deprives it of meaning. Examples are the empirical foundation, and relevant data is not just found in published games, but can also be drawn from usability testing, behavioral psychology, and the research literature on human-computer interaction."
"**Game design is an iterative process. Consequently, any structured query as exemplified by game design documents constitutes only the very first step.** Each specific game design decision, each project-specific design statement is implicitly a challenge: Is this the best choice? What are the alternatives? Why is this solution preferred? **The same principle of iterative refinement applies on the level on which we discuss design itself.**"
"**Even the methods themselves should be questioned and refined.** … These questions, and countless others, will have to be addressed as our methods progress and our ability to employ them improves. The 'Game Design Methods' roundtable at the Game Developers Conference this week [20] will offer us another chance to advance towards better answers."

## Section: Game Design Documents ("Design Bible Method") — verbatim
"The design document (or 'Design Bible Method') is a common attempt to organize the development process. On the surface, it is a standard method (there is consensus that some amount of documentation is always needed), yet **the details a design document should contain are often debated**. To be considered a method, the proposal has to specify what type of information to include, how to organize that information, and how to maintain it. Additionally, questions of revision control and editing privileges must be addressed. The design document approach has been rejected by some (e.g. [3] = Mark Cerny, "Method", GDCE 2002). **Taken to its extreme, it is often found unworkable.** Detailed recommendations (such as [8] Dunniway, Professional Game Design) on game design document structure might ultimately be self-defeating: by adding more details to the prescription, the maintenance overhead is only increased. In practice, it appears that primarily the smaller design documents used in the early stages of the development process, i.e. treatments and outlines, are the most h[elpful/useful]."

## Section: Discourse by Anecdote — Kreimeier's critical category
Kreimeier's label for the dominant pre-method industry literature: game design experience presented as narrative — anecdotes, invented dialogs, interview-derived recommendations, annotated transcripts — i.e. forms "found outside the context of game design" and therefore failing criterion 4 (formalization). Named exemplars: Andrew Rollings & Dave Morris, *Game Architecture and Design* (Coriolis Group, 2000) — "Rollings' use of fictional dialog and anecdote"; Richard Rouse, *Game Design: Theory & Practice* (Wordware, 2000) — "Rouse's reliance on interview"; plus edited anthologies Marc Saltzman (ed), *Game Design - Secrets of the Sages*, 2nd ed. (Brady/Macmillan 2002) and Françoise Laramée (ed), *Game Design Perspectives* (Charles River Media 2002).

## Discourse by Anecdote — full verbatim passage (why anecdote blocks systematization)
"The collection *Game Design Perspectives* [21] is the most recent example of discussing game design with minimal formal constraints. One of the earliest examples is **Chris Crawford's *Art of Computer Game Design*** [6]. In these and similar texts, game design experience is presented as a narrative, e.g., as a series of anecdotes and invented dialogs [22], sometimes as recommendations derived from interviews [23], or simple as annotated transcript [29]."

"**The narrative, anecdotal representation of knowledge is the predecessor of Alexandrian patterns.** Thus Alexandrian patterns appear intuitive and accessible without prerequisites in training or adherence to strict form. Typically, a particular insight is described as a specific incident or concrete example. The rules of the 400 project also attempt capture concrete experience as instruction. **The most common problem with anecdotes is that they do not lend themselves to placing individual insight into a context of established knowledge. Anecdotes often don't use existing terminology, or worse, they redefine established terms.**"

"For example, **Crawford describes non-transitive relationships between game units as both 'triangularity' and 'asymmetric relationship'.** The term 'asymmetric game' [22, 30] is often used referring to other concepts. Essentially, Crawford and also Adams discuss which payoff matrices for unit-unit encounters deny the player a **'dominant strategy'**. A matching '400 Rule' formulation would be **'Prevent dominant strategies'**. Rollings [22] presents the game theory analysis of 'dominant strategy' in some depth. **This analysis dates back to 1944 [27 = von Neumann & Morgenstern], yet discussions of game design rarely make references to game theory explicit, or employ established terminology and notation. This appears to be a natural consequence of the anecdoctical form.** Clearly, while anecdotes are a natural choice to begin the game design discourse, **the time has come to advance beyond this form.**"

## Section: Open Questions (verbatim list) — direct evidence of non-unification
Kreimeier ends the survey with unresolved questions rather than a synthesis:
"Is the pattern format adequate for instruction? Can rules be observational? How do we address purpose within a problem-oriented representation? Can trumping capture scope or purpose? Can rules be conditional? Can design insights be derived from first principles…? What is the proper level of abstraction, and how do we maintain it? Do we need a method to identify building blocks? Do we need the top-down approach of unified design documents? How well does trumping scale with larger numbers of rules? Do patterns really accommodate detailed descriptions?"

## Key comparative conclusions (verbatim/near-verbatim)
- "How do these three examples of game design methods -- FADTs, 400 Rules, and Patterns -- relate to each other?"
- "Rules, patterns and FADT require definitions - a vocabulary. Without definitions specific to game design, statements about game design are restricted to terms not specific to game design."
- "Methods are no replacement for a shared vocabulary. Every pattern or rule can define a part of a vocabulary, but not every vocabulary term is a pattern, or warrants its own rule."
- On FADT: "By not clearly separating the idea of a vocabulary from that of methods, Church seems to restrain himself to definition instead of recipe... The instrumental notion of 'tools' has outlived both FADT and its complement, the 'game design lexicon'. Definitions are instruments only in the most abstract sense; why not aim for recipes, procedures, or instructions?"
- Guiding principle for representation: "as abstract as necessary, but not more abstract."
- Recommended evidence bases beyond shipped games: "usability testing, behavioral psychology, and the research literature on human-computer interaction."

## Full reference list of the survey (verbatim numbering, 1–30)
[1] Barwood "Four of the Four Hundred" GDC 2001 · [2] Barwood/Falstein/Horneman "More of the 400" GDC 2002 · [3] Mark Cerny, "Method", GDCE 2002 Web Lecture · [4] Doug Church, "Formal Abstract Design Tools", Game Developer, Vol 3 Issue 28, July 1999 · [5][6] Church follow-ups · [7] Campbell's Hero's Journey / Troy Dunniway "Using the Hero's Journey in Games" (Gamasutra 1999) · [8] Troy Dunniway, *Professional Game Design* (scheduled June 2002) · [9] Noah Falstein, "Interactive 'Show, Don't Tell': Fundamental Principles of Interactive Entertainment", 1996 · [10] Falstein "Better By Design: The 400 Project" (GD, Vol 9 Issue 3, March 2002, p.26) · [11] "Better By Design: Game Design at GDC 2002" (Vol 9 Issue 6, June 2002, p.30) · [12] "Better By Design: Turn-Offs" (Vol 9 Issue 7, July 2002, p.24) · [13] "Better By Design: The Story So Far" (Vol 9 Issue 9) · [14] Falstein, "The 400 Project" website (theinspiracy.com/400_project.htm) · [15] David Freeman, "22 Secrets of Dialogue and Scene Flow", GDC 2002 Proceedings CD ROM · [16] Georges Polti, "The Thirty-Six Dramatic Situations" (The Writer, Inc., Boston, 1916/1917/1921/1931/1940) · [17] Jussi Holopainen & Staffan Björk, "Computer Game Design Patterns", workshop at Computer Games and Digital Cultures Conference, June 6-8, Tampere, Finland · [18] Holopainen & Björk, "Game Design Patterns", GDC 2003 lecture with Bernd Kreimeier · [19] Kreimeier, "The Case for Game Design Patterns" (Gamasutra 2002) · [20] Kreimeier (moderator), IGDA Roundtable on "Game Design methods", GDC 2003 (Thursday & Saturday sessions) · [21] Françoise Dominic Laramée (ed), *Game Design Perspectives*, ISBN 1-58450-090-5, Charles River Media 2002 · [22] Rollings & Morris, *Game Architecture and Design*, Coriolis Group 2000, ISBN 1-57610-425-7 · [23] Saltzman (ed), *Game Design - Secrets of the Sages*, 2nd ed., ISBN 1-56686-987-0, Brady Publishing/Macmillan 2002 · [24] Harvey Smith, "Systemic Level Design", GDC 2002 · [25] Randy Smith, "Design Fundamentals of Stealth Gameplay in the Thief Series", GDC 2002 · [26] Warren Spector, Patrik Burkat, Aaron Thibault, private communications, 2003; IC² (ic2.org) · [27] von Neumann & Morgenstern, *Theory of Games and Economic Behavior*, Princeton Univ. Press, 1944 · [28] "Game Design Lexicon" forum at Gamasutra.com, 1999-2002, defunct · [29] Richard Rouse, *Game Design: Theory & Practice*, Wordware 2000, ISBN 1-55622-735-3 · [30] Ernest Adams, "A Symmetry Lesson", Gamasutra, October 1998.

## KEY FACTS (addendum 2 — Patterns / Rules / Lexicon limitations verbatim)
- Kreimeier on patterns: "pattern templates preserve the idea of structured query, yet by themselves lack the unified global structure implied by the design document method"; "pattern languages beyond a mere collection of patterns are a complex topic best considered separately."
- Alexandrian patterns "originated in architecture" and had been applied successfully only "in more rigid domains such as software engineering".
- Falstein (per Kreimeier [11]) describes game design as "a process of iterative refinement that requires knowledge of human nature"; Rules were "inspired from linguistics, 'avoiding potentially rigid software engineering techniques as the template for game design'".
- Falstein: "Rules are tools that provide instructions to the designer, not just observations… they must be reasonably concrete and aimed at practical use, not pure academic discourse."
- The 400 Project's own self-referential rule: "Use common sense when applying rules" — evidence that rules cannot be applied mechanically.
- Kreimeier: "the revision and refinement of existing rules has not been systematic"; only "Let Players Turn the Game Off" received thorough peer review.
- Kreimeier: "Rules apply within specific contexts, but the 400 Rule does not make that context explicit"; whether rules are bounded by design objectives "is still open".
- Kreimeier: risk of "a growing set of increasingly disconnected rules, patterns or FADT that establish different and even contradictory definitions within each individual scope".
- Kreimeier: using patterns/rules as definitions "biases the designer to create, say, a pattern where just a simple definition is needed".
- Kreimeier: "while a lexicon on its own will never suffice as a tool, it is the indispensable complement to any conceptual tool or method" — i.e. each method family covers only part of the need.
- Kreimeier: "Game design is an iterative process. Consequently, any structured query as exemplified by game design documents constitutes only the very first step."
- Kreimeier: "Even the methods themselves should be questioned and refined" — no settled canon claimed in 2003.

## KEY FACTS (addendum — verbatim causal arguments for fragmentation)
- Kreimeier: the top-down design-document approach "attempts a single top-down solution at a time when game design as a craft is lacking both overarching concepts and complete foundation."
- Kreimeier: "the structured query approach is sequential, which does not suit well a game development process based on prototyping, iteration and progressive refinement."
- Kreimeier: "it is possible that design documents approach cannot be taken much further… design document structures for production use simply do not exist outside specific domains, such as certain well-understood game genres" (team/genre context dependence).
- Kreimeier: revision-control granularity problem — "for most team members, the decision itself and its immediate implications are more relevant than annotation capturing objectives and concerns, or rejected alternatives."
- Kreimeier: "Game design is typically a process of iterative refinement" (ref [11] Falstein, "Better By Design: Game Design at GDC 2002").
- Kreimeier: in the absence of a unified top-level structure, "methods are needed to conduct design analysis piecemeal".
- Kreimeier: "The narrative, anecdotal representation of knowledge is the predecessor of Alexandrian patterns"; earliest exemplar cited is Chris Crawford's *Art of Computer Game Design*, most recent *Game Design Perspectives*.
- Kreimeier: "The most common problem with anecdotes is that they do not lend themselves to placing individual insight into a context of established knowledge. Anecdotes often don't use existing terminology, or worse, they redefine established terms."
- Concrete terminology-conflict example: Crawford calls non-transitive unit relationships both "triangularity" and "asymmetric relationship"; the equivalent 400 Rule formulation would be "Prevent dominant strategies"; game-theory analysis of "dominant strategy" dates back to 1944 yet "discussions of game design rarely make references to game theory explicit".
- Kreimeier's verdict: "while anecdotes are a natural choice to begin the game design discourse, the time has come to advance beyond this form."

## KEY FACTS
- Kreimeier states the game design community "is just beginning to articulate the concepts and techniques specific to our medium", benchmarked against "the vast body of operational knowledge found in the world of filmmaking".
- Kreimeier explicitly disclaims completeness: "This survey does not claim to be complete."
- Kreimeier's four criteria for a game design method: (1) relate to game design, (2) have utility/be a tool, (3) be abstract, (4) be formalized.
- Criterion 1 excludes marketing, production and management concerns: "While methods addressing the development process and its constraints are certainly needed…, they are not considered 'design methods'."
- Kreimeier places design inside pre-production: "According to Cerny, design is properly part of the pre-production stage"; "process and production methods are beyond the scope of this discussion."
- Game Design Document / "Design Bible Method": consensus that documentation is needed, but content, organization, maintenance, revision control and editing privileges are "often debated"; rejected by Mark Cerny; "taken to its extreme, it is often found unworkable"; more detail increases maintenance overhead; in practice only small early-stage treatments and outlines are useful.
- "Discourse by Anecdote" is Kreimeier's critical category for narrative/anecdote-based design writing, exemplified by Rollings' fictional dialog and anecdote (*Game Architecture and Design*, 2000) and Rouse's reliance on interview (*Game Design: Theory & Practice*, 2000).
- Kreimeier compares exactly three core method families: FADTs, 400 Rules, and Patterns; the Game Design Document is "possibly the earliest attempt to define a game design method" and the Lexicon Approach is the vocabulary complement.
- Kreimeier's critique of FADT: "Church seems to restrain himself to definition instead of recipe"; "Definitions are instruments only in the most abstract sense; why not aim for recipes, procedures, or instructions?"
- Kreimeier: "Methods are no replacement for a shared vocabulary. Every pattern or rule can define a part of a vocabulary, but not every vocabulary term is a pattern, or warrants its own rule."
- Kreimeier's knowledge-representation principle: "as abstract as necessary, but not more abstract."
- The survey closes with ~11 unanswered Open Questions (pattern adequacy for instruction, observability of rules, purpose/trumping scope, conditionality, derivation from first principles, proper level of abstraction, method to identify building blocks, need for top-down unified design documents, scalability of trumping, pattern detail capacity) — i.e. no unified core existed in 2003.
- Data sources recommended beyond published games: usability testing, behavioral psychology, HCI research literature.
- The survey enumerates 30 numbered references spanning 1916 (Polti) to 2003 (private communications), showing the method corpus drew on film (Campbell, Vogler, Freeman, Polti), mathematics (von Neumann & Morgenstern 1944), architecture (Alexander), conferences (GDC 2001/2002/2003), magazines (Game Developer, Gamasutra) and books — an interdisciplinary, non-canonical basis.

## NAMES MENTIONED
- Bernd Kreimeier
- Game Design Methods: A 2003 Survey
- Game Design Document / "Design Bible Method"
- treatments and outlines
- Discourse by Anecdote
- Formal Abstract Design Tools (FADT) — Doug Church
- The 400 Project / "400 Rules" — Hal Barwood, Noah Falstein
- Patterns / Alexandrian patterns — Jussi Holopainen, Staffan Björk
- The Lexicon Approach / Lexicon Project / "Game Design Lexicon" forum
- Mark Cerny, "Method" (GDCE 2002)
- Troy Dunniway, *Professional Game Design*; "Using the Hero's Journey in Games"
- Joseph Campbell, Hero's Journey; Christopher Vogler
- David Freeman, "22 Secrets of Dialogue and Scene Flow"
- Georges Polti, "The Thirty-Six Dramatic Situations"
- Harvey Smith, "Systemic Level Design"
- Randy Smith, "Design Fundamentals of Stealth Gameplay in the Thief Series"
- Andrew Rollings & Dave Morris, *Game Architecture and Design*
- Richard Rouse, *Game Design: Theory & Practice*
- Marc Saltzman (ed), *Game Design - Secrets of the Sages*
- Françoise Laramée (ed), *Game Design Perspectives*
- Warren Spector, Patrik Burkat, Aaron Thibault, IC²
- von Neumann & Morgenstern, *Theory of Games and Economic Behavior*
- Ernest Adams, "A Symmetry Lesson"
- IGDA Roundtable on "Game Design methods", GDC 2003
- Computer Games and Digital Cultures Conference (CGDC), Tampere 2002

## Contradicting Evidence
None internal; note tension with later surveys: Neil (2012), Almeida & da Silva (2013) and Pérez Domínguez (DiGRA 2021/2023) treat Kreimeier's list as incomplete and argue the field still lacked validated design tools — consistent with, not contradicting, Kreimeier's own disclaimer.

## Summary
Full-text detail from Kreimeier's 2003 survey on the Game Design Document/"Design Bible Method", the critical category "Discourse by Anecdote", the design-vs-production boundary (Cerny: design belongs to pre-production), and the eleven unresolved "Open Questions" that show no unified core method system existed in 2003.

## Sources
- [primary] https://www.gamedeveloper.com/design/game-design-methods-a-2003-survey (published: 2003-03-03)
