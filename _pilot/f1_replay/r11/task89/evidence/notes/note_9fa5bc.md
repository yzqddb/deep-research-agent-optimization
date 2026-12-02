# Almeida & da Silva (SBGames 2013) "Requirements for game design tools: A Systematic Survey" — full enumeration of design vocabularies, pattern systems, notations

## Metadata
- **Note ID**: `9fa5bc`
- **Task ID**: `T1/T2/T3 枚举源扩展`
- **Tags**: `enumerative-source`, `systematic-survey`, `game-design-tools`, `formal-notation`, `pattern-system`, `FADT`, `MDA`, `Machinations`, `pre-2021`
- **Quality Score**: 90/100
- **Created**: 2026-11-26T09:21:49

## Content
## Source
Marcos S. O. Almeida (UTFPR Campo Mourão) & Flávio S. C. da Silva (USP), "Requirements for game design tools: A Systematic Survey", *SBC – Proceedings of SBGames 2013*, Art & Design Track – Full Papers, pp.277–284. URL: https://www.sbgames.org/sbgames2013/proceedings/artedesign/33-dt-paper.pdf

**Credibility tier: primary (peer-reviewed conference proceedings, Brazilian SBGames). Date: 2013 — within cutoff.**

## Content

This is a **systematic survey organised chronologically by approach family**, explicitly framed as: "Conceptual and concrete software tools have been proposed by many authors... Mostly, they have focused efforts in some specific design threads, such as **design vocabularies, collections of good design principles, libraries of reusable design concepts and visual languages for game design through visual modeling.**"

### Stated problem framing
- "little has been made to improve the support to game design"; designers "still made primarily use of the same instruments from the earlier days of the area: text and paper."
- "Researchers and professionals consider this lack of standard tools an important issue, a barrier to the evolution of design tools and methods."
- Current design process "can be currently summarized into a three steps process: design, documentation and prototyping."

### Section A — The Game Design Document (GDD)
- The GDD is "the main artifact produced by game designers"; "considered by many as a production method" [Kreimeier 2003]. Objective: communicate the designer's vision to the development team.
- Dormans [2] states "the main inhibitor of the creation of a universal design methodology is the lack of standard in the design documents."
- Keith [3] (*Agile Game Development with Scrum*, Addison-Wesley Professional, 2010): document "usually becomes too long, hard to used, being rarely used by developers in later development stages, serving for contractual purposes only."
- Costikyan [4] ("I Have No Words & I Must Design", *Interactive Fantasy* n2, 1994): even with sketches and storyboards, the GDD is not enough to describe the design; static nature of a document is the highlighted issue.
- Demachy [5] ("Extreme Game Development: Right on Time, Every Time", Gamasutra, Jul 2003): suggests lightweight documentation and diagramming, applying **Extreme Programming** (an agile software development method) to game production.
- Librande [6] ("One-Page Designs", GDC 2010 presentation, stonetronix.com/gdc-2010/): people in production feel little motivation to read the GDD; advocated a **visual language** / one-page design.
- Cerny [7] ("The Road to the PlayStation 4", GameLab Conference 2013) — cited alongside.
- Sigman [10] ("The Siren Song of the Paper Cutter: Tips and Tricks from the Trenches of Paper Prototyping", Gamasutra, 2005) — **paper prototyping**.

### Section B — Design vocabularies / collections of design concepts
- **FADT — "Formal Abstract Design Tools"** by Doug Church (Gamasutra, Jul 1999) [11]: described as a design vocabulary; the survey notes FADT lacks guidance on how to actually design games.
- **Game Design Patterns project (GDP)** — Björk, Lundgren & Holopainen [14] ("Game Design Patterns", Level Up – DiGRA 2003, Utrecht University), inspired by the **design patterns model from software engineering** (Gamma, Helm, Johnson & Vlissides, *Design Patterns: Elements of Reusable Object-Oriented Software*, Addison-Wesley, 1994 [13]) which documents design concepts as **"problem-solution" pairs allowing relations between patterns**.
- GDP's stated modification: "they don't follow the approach of pairs 'problem-solution' when structuring patterns, once game concepts are not solutions to design problems: they are tools to build game concepts."
- **The GDP model documents each design pattern by a well-defined structure**: name, definition, usage examples, application instructions, narrative aspects, consequences of use, and relationships with other patterns.
- GDP wiki holds "almost hour hundred patterns" (sic — nearly a hundred patterns at time of survey, visited 2013-03-13), mostly written by the tool authors plus later contributions of designers.
- Critique: "just like FADT, there is no guidance on how to design games with the GDPs. Together, all cited issues makes the GDP in a little intuitive scattered collection that requires a high learning curve."

### Section C — Mechanics and MDA
- Church [11], Kreimeier [1] and Björk/Lundgren/Holopainen [14] "proposed approaches based on collections of design concept, focusing on defining the structure of the collection and, at some extent, on populating the collection."
- **LeBlanc, Hunicke and Zubek [15]** ("MDA: A formal approach to game design and game research", Proceedings of the AAAI-04 Workshop on Challenges, 2004) chose "a different path": "They proposed a framework to describe games through a **three layer framework of interrelated components**. The MDA framework separates game concepts into three [layers: mechanics, dynamics, aesthetics]."
- Järvinen [16] (*Games Without Frontiers: Theories and Methods for Game Studies and Design*, Doctoral Dissertation, University of Tampere, 2008) — game components/principles.
- Sicart [17] ("Defining Game Mechanics", *Game Studies* 8(2), Dec 2008) — mechanics definition.

### Other named enumerative artefacts in the survey
- **Falstein & Barwood [18]** — "More of the 400: Discovering Design Rules", presentation at GDC 2002 (gdconf.com/archives/2002/hal_barwood.ppt) — i.e. **the "400" design rules collection** (Noah Falstein / Hal Barwood).
- **Fabricatore, Nussbaum & Rosas [19]** — "Playability in Action Videogames: A Qualitative Design Model", *Human-Computer Interaction* 17:4, 311–368, 2002 — **playability model**.
- **Burkart [20]** — "Discovering a lexicon for video games: New research on structured vocabularies", *International Digital Media and Arts Association Journal* 2(1), 18–24, 2005 — **structured vocabulary / lexicon** approach.
- **Zagal, Mateas, Fernández-Vara, Hochhalter & Lichti [21]** — "Towards an Ontological Language for Game Analysis", Proceedings of DiGRA Canada, Jun 2005 — **games ontology**.
- **Lindley [22]** — "Game Taxonomies: A High Level Framework for Game Analysis and Design", Gamasutra, 2003 — **game taxonomies** (pyramid-shaped taxonomical analysis tool per other sources).
- **Kuittinen [23]** — *Computer-Aided Game Design*, Master's Thesis in Information Technology, University of Jyväskylä, Jan 19 2008 — noted as the ONLY work combining a collection of design concepts with a visual language for design modelling.
- **Karakaya et al. [24]** — "Sketch-It-Up! Demo", *Entertainment Computing–ICEC* 2009: 313–314 (Carnegie Mellon University, until 2009).
- **Visual-language / notation lineage surveyed:**
  - Fowler, *UML Distilled: A Brief Guide to the Standard Object Modeling Language*, Addison-Wesley, 3rd ed., 2004 [25].
  - Blumenthal, "Space Invaders: A UML Case Study", Regis University class notes, 2005 [26] — **UML applied to games**.
  - Brom & Abonyi, "Petri-Nets for Game Plot", *Proceedings of AISB*, Vol. 3, 2006 [27].
  - Araújo & Roque, "Modeling Games with Petri Nets", DiGRA 2009 [28].
  - Natkin & Vega, "A petri net model for computer games analysis", *International Journal of Intelligent Games Simulation* 3(1): 37–44, 2004 [29].
  - Koster, "A Grammar of Gameplay", GDC 2005 presentation, raphkoster.com/gaming/atof/grammarofgameplay.pdf [30] — **game grammar**.
  - Bura, "A Game Grammar", stephanebura.com/diagrams, 2006 [31] — **game diagrams / game atoms**.
  - Smith, Nelson & Mateas, "LUDOCORE: A logical game engine for modeling videogames", CIG 2010 IEEE Symposium, 91–98 [32] — **Ludocore**.
  - Dormans — **Machinations** (via *Engineering Emergence: Applied Theory for Game Design*, Doctoral Dissertation, Amsterdam University of Applied Sciences, 2012 [2]).

### Requirements list proposed at the end of the paper (verbatim bullets)
- "It must provide software tools to aid game design, not only at a conceptual level"
- "It must provide integration with the tools currently used in game industry, mostly the design document and the prototyping approach."
- "It must define a formal structure for the concepts documentation, with well defined fields and relations"
- "It must provide guidance on how to build and use the collection"
- "It must relate concepts, games and genres"
- "It must allow designers to use and extend the concepts in order to compose the design of new games"
- "It must consider both the designer's perspective (game rules) and the player's perspective (aesthetics) when describing each concept"
- "It must provide analysis of concepts, games and genres related to market, critics and player data"
- "It must provide a formal visual language to model games through assembling of smaller concepts and to allow visualization of relations between them"
- "The visual modeling must address different aspects of the design, both high (design overview) and low level of abstractions (concepts details)"
- "The visual language should be based on a proven existing language from other area, but must be specifically tailored to game design"
- "It must provide a database tool in order to manage the concepts collections, its maintenance and usage"
- "It must allow a collaborative environment in order to allow designers to work and evolve the collection"
- "It must have a moderation mechanism to ensure that erroneous concepts are not added to the database"

### Conclusion claims
- "none of the previous approach had succeeded as tools of practical use"; causes: "unfamiliar and counter intuitive languages, the high learning curve required to use them and the uncertainty of practical gains".
- Tools "have been evaluated in academic environments, applied to restricted work groups, usually composed by academics and beginners, which does not reflect the area."
- Neil [9] proposed the evaluation study; Librande's work cited as an example of undocumented "secret weapons" of practice.

## NAMES MENTIONED
- GDD (Game Design Document)
- Formal Abstract Design Tools (FADT) — Doug Church, Gamasutra, Jul 1999
- Game Design Patterns project (GDP) — Björk, Lundgren & Holopainen, DiGRA 2003 (+ wiki, ~100 patterns)
- Design Patterns: Elements of Reusable Object-Oriented Software — Gamma, Helm, Johnson & Vlissides, Addison-Wesley, 1994
- "problem-solution" pair pattern template
- MDA framework (mechanics / dynamics / aesthetics) — LeBlanc, Hunicke & Zubek, AAAI-04 Workshop, 2004
- Games Without Frontiers: Theories and Methods for Game Studies and Design — Järvinen, 2008
- Defining Game Mechanics — Sicart, Game Studies 8(2), 2008
- More of the 400: Discovering Design Rules — Falstein & Barwood, GDC 2002
- Playability in Action Videogames: A Qualitative Design Model — Fabricatore, Nussbaum & Rosas, HCI 17:4, 2002
- Discovering a lexicon for video games: New research on structured vocabularies — Burkart, 2005
- Towards an Ontological Language for Game Analysis (Game Ontology) — Zagal, Mateas, Fernández-Vara, Hochhalter & Lichti, DiGRA 2005
- Game Taxonomies: A High Level Framework for Game Analysis and Design — Lindley, 2003
- Computer-Aided Game Design — Kuittinen, MSc thesis, University of Jyväskylä, 2008
- Sketch-It-Up! — Karakaya et al., ICEC 2009, Carnegie Mellon University
- UML Distilled — Fowler, Addison-Wesley, 3rd ed. 2004
- Space Invaders: A UML Case Study — Blumenthal, Regis University, 2005
- Petri-Nets for Game Plot — Brom & Abonyi, AISB Vol. 3, 2006
- Modeling Games with Petri Nets — Araújo & Roque, DiGRA 2009
- A petri net model for computer games analysis — Natkin & Vega, IJIGS 3(1), 2004
- A Grammar of Gameplay — Raph Koster, GDC 2005
- A Game Grammar / Game Diagrams — Stephane Bura, 2006
- LUDOCORE: A logical game engine for modeling videogames — Smith, Nelson & Mateas, CIG 2010
- Machinations — Dormans, 2012 (Engineering Emergence PhD)
- One-Page Designs — Stone Librande, GDC 2010
- The Siren Song of the Paper Cutter (paper prototyping) — Sigman, Gamasutra 2005
- Extreme Game Development: Right on Time, Every Time (Extreme Programming for games) — Demachy, Gamasutra 2003
- Agile Game Development with Scrum — Keith, Addison-Wesley Professional, 2010
- Game Design Methods: A 2003 Survey — Bernd Kreimeier, Gamasutra, Mar 2003
- I Have No Words & I Must Design — Costikyan, Interactive Fantasy n2, 1994
- Rules of Play: Game Design Fundamentals — Salen & Zimmerman, MIT Press, 2003
- Game Design Workshop: Designing, Prototyping, and Playtesting Games — Fullerton, Swain & Hoffman, CMP Books, 2004
- The Road to the PlayStation 4 — Mark Cerny, GameLab Conference 2013

## KEY FACTS
- Almeida & da Silva (2013) "Requirements for game design tools: A Systematic Survey" (SBGames 2013, Art & Design Track, pp.277-284) is a peer-reviewed enumerative survey listing game-design method/tool names across four families: design vocabularies, collections of good design principles, libraries of reusable design concepts, and visual languages for game design.
- It identifies the Game Design Document (GDD) as the primary designer artifact and "production method", citing Kreimeier (2003).
- It names Doug Church's "Formal Abstract Design Tools" (FADT), Gamasutra, July 1999, as the design-vocabulary landmark.
- It names the Game Design Patterns project (GDP) of Björk, Lundgren & Holopainen (DiGRA 2003) as inspired by Gamma/Helm/Johnson/Vlissides *Design Patterns* (Addison-Wesley, 1994) but deliberately NOT using "problem-solution" pairs.
- The GDP pattern template has seven documented fields: name, definition, usage examples, application instructions, narrative aspects, consequences of use, and relationships with other patterns.
- The GDP wiki contained "almost hour hundred patterns" (~100) as accessed 2013-03-13.
- It names MDA (Mechanics-Dynamics-Aesthetics) by LeBlanc, Hunicke & Zubek (AAAI-04 Workshop, 2004) as a three-layer framework of interrelated components.
- It names Falstein & Barwood's "More of the 400: Discovering Design Rules" (GDC 2002) as a design-rules collection.
- It names Fabricatore, Nussbaum & Rosas' playability model (Human-Computer Interaction 17:4, 311-368, 2002).
- It names Burkart's structured-vocabulary/lexicon work (International Digital Media and Arts Association Journal 2(1), 18-24, 2005).
- It names Zagal et al.'s Game Ontology (DiGRA 2005) and Lindley's Game Taxonomies (2003).
- It names Kuittinen's "Computer-Aided Game Design" (MSc thesis, University of Jyväskylä, 19 Jan 2008) as the only work integrating a concept collection with a visual modelling language.
- It enumerates the visual-notation family: UML (Fowler 2004; Blumenthal 2005), Petri nets (Brom & Abonyi 2006; Araújo & Roque DiGRA 2009; Natkin & Vega 2004), game grammars (Koster GDC 2005 "A Grammar of Gameplay"; Bura 2006 "A Game Grammar"), Ludocore (Smith/Nelson/Mateas CIG 2010), Sketch-It-Up (Karakaya et al. ICEC 2009), Machinations (Dormans 2012).
- It proposes exactly 14 explicit requirements for future game design tools (listed verbatim above).
- It concludes "none of the previous approach had succeeded as tools of practical use", attributing failure to unfamiliar/counter-intuitive languages, high learning curves, and uncertain practical gains.

## Summary
Almeida & da Silva's SBGames 2013 systematic survey enumerates game-design vocabularies (FADT, GDP, MDA), rule collections (Falstein/Barwood "400", playability), ontologies/taxonomies (Zagal, Lindley) and visual notations (UML, Petri nets, game grammars, Ludocore, Sketch-It-Up, Machinations), plus a 14-item requirements list.

## Sources
- [primary] https://www.sbgames.org/sbgames2013/proceedings/artedesign/33-dt-paper.pdf (published: 2013-01-01)
