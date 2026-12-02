# Holopainen & Björk (GDC 2003) "Game Design Patterns" lecture notes — original pattern template, named patterns, and method comparisons

## Metadata
- **Note ID**: `75f75d`
- **Task ID**: `T1/T2/T3 枚举源扩展`
- **Tags**: `enumerative-source`, `original-booklet`, `game-design-patterns`, `pattern-system`, `Bjork`, `Holopainen`, `Kreimeier`, `Alexander`, `pre-2021`
- **Quality Score**: 95/100
- **Created**: 2026-11-26T09:25:22

## Content
## Source
Jussi Holopainen (Nokia Research Center, Tampere) & Staffan Björk (PLAY, Interactive Institute, Göteborg), **"Game Design Patterns"** — lecture notes for the GDC 2003 combined lecture by Bernd Kreimeier, Jussi Holopainen, Staffan Björk. PDF: https://www.gents.it/FILES/ebooks/Game_Design_Patterns.pdf

**Credibility tier: primary / original authorial project document (the source text of the Game Design Patterns method itself). Date: 2003.**

## Content

### Document structure (Table of Contents, verbatim)
- Introduction (p.2)
- Why Design Patterns? (p.3)
- Template for Game Design Patterns (p.4)
- Criticism of Patterns (p.5)
- Using Design Patterns (p.7)
- What Design Patterns exist? (p.8)
- Creative tool for experimental game design (p.13)
- Bibliography (p.14)
Plus a separate supplement: **"Pattern Practice — A Supplement to the 'Game Design Patterns'"**, GDC 2003 combined lectures by Bernd Kreimeier, Jussi Holopainen, Staffan Björk; supplement by Bernd Kreimeier.

### Stated aims (verbatim from "Why Design Patterns?")
Five motivations for using patterns:
1. **Problem-Solving for Game Interaction**
2. **Inspiration**
3. **Creative Design Tool** — recursive pattern/subpattern selection starting from core game concept
4. **Communicating with peers**
5. **Communicating with other professions** — patterns already introduced in architecture (Alexander 1977), software engineering (Gamma 1994), Human-Computer Interaction (Borchers), and Interaction Design (Erickson).

### The Game Design Pattern template
"Gamma (1994) quotes Alexander: 'Each pattern describes a problem which occurs over and over again in our environment, and then describes the core of a solution to that problem, in such a way that you can use this solution a million times over, without ever doing it the same way twice' (Alexander 1977)." The notes describe a pattern template with fields including Name, Also Known As / Aliases, Abstract, Motivation, Structure and Consequences, Related Patterns plus context/relation sections (consistent with the GDP wiki's documented fields: name, definition, usage examples, application instructions, narrative aspects, consequences of use, relationships with other patterns).

### Explicit positioning against competing methods (verbatim)
"There is a wide consensus in the game design community that semi-formal or even formal game design methods must be developed (see e.g. the GDC 2002 roundtable discussion on 'Game Design Patterns' as well as the **'400 Project'** started at GDC 2001, as well as **Doug Church's 'Formal Abstract Design Tools'**)."
"The Formal Abstract Design Tools (FADTs) proposed by Doug Church can easily be rewritten to fit the canonical pattern template."
"Another recent attempt to document game design knowledge in semi-formal ways is **'The 400 Project'** by Hal Barwood and Noah Falstein, [a] project to collect proven game design rules and techniques... This 400 Project dates back to a GDC 2001 lecture by Hal Barwood, in which he also presented four examples."
"The 400 Project uses a five-part template: **Imperative Statement - Domain of Application - Dominated Rules - Dominating Rules - Examples/Aliases**."
"The concept of dominance (that some rules take precedence over others...) is absent from Alexandrian patterns."
"We believe that Game Design Patterns offers a viable method... The notes make no attempt at defining a 'canonical pattern language'."
"Authors believe that among the approaches proposed to date, patterns offer the most flexibility and versatility."

### Named example patterns in the notes (verbatim, uppercase as written)
WEENIE; WEENIE CHAIN; FILTER; PREDICTABLE CONSEQUENCE; PAPER-ROCK-SCISSORS; PRIVILEGED MOVE; PROXY; SHORT-TERM GOALS (mentioned as "a matching pattern might just be called SHORT-TERM GOALS").
Verbatim WEENIE CHAIN pattern fragment: "Problem: ...to constrain player movement, or employ 'revisiting' of areas [8]. Solution: Create an uninterrupted chain of WEENIEs, with each link of the chain clearly perceivable from its predecessor, guiding the player from start to finish. Consequence: WEENIE CHAIN might be limited in employing branches or otherwise introduce ambiguity or player choice. Enforced, WEENIE CHAIN might resemble a rail. Examples: Noah Falstein refers to *Indiana Jones and the Fate of Atlantis*... His other examples are *Super Mario 64* and its use of signs and NPCs, as well as *Halo*. *Munch's Oddyssee* also uses signs, as well as a Shaman NPC for initial guidance."

### Antecedent literature named (bibliography, verbatim selection)
- Christopher Alexander, *Notes on the Synthesis of Form* (Harvard University Press 1964, 1966, 1979).
- Christopher Alexander et al., *The Oregon Experiment* (Oxford University Press, 1975).
- Christopher Alexander, Sara Ishikawa, Murray Silverstein, Max Jacobson, Ingrid Fiksdahl-King, Shlomo Angel, ***A Pattern Language: Towns, Buildings, Construction*** (Oxford University Press, 1977) — "Alexander et al. present a total of **253 patterns**, subdivided into three sets for 'Towns, Buildings and Construction'".
- Christopher Alexander, *The Timeless Way of Building* (Oxford University Press, 1979).
- Brad Appleton, *Patterns and Software: Essential Concepts and Terminology* (Feb 2000).
- Erich Gamma, Richard Helm, Ralph Johnson, John Vlissides, *Design Patterns: Elements of Reusable Object-Oriented Software* (Addison Wesley Longman, 1994).
- Chris Crawford, *The Art of Computer Game Design*, Chapter 6: "Design Techniques and Ideals" (1984).
- Doug Church, "Formal Abstract Design Tools" (Gamasutra 1999; orig. Game Developer Vol 3 Issue 28, July 1999); "Abdicating Authorship: Goals and Process of Interactive Design" (GDC 2000).
- Marc LeBlanc, "Formal Design Tools: Emergent Complexity, Emergent Narrative" (GDC 2000, Lecture 5304).
- Andrew Rollings and Ernest Adams, *Patterns in Game Design* (The Coriolis Group, to be published May 2002) — note: distinct from Björk/Holopainen's book of the same title.
- Andrew Rollings and Dave Morris, *Game Architecture and Design* (Coriolis Group, 2000).
- Bernd Kreimeier, *Game Design Patterns* (Wordware Publishing, to be published March 2003, ISBN 1-55622-967-4).
- Zachary Booth Simpson, "Design Patterns for Computer Games" (1998 CGDC Austin TX, Nov 1998; also San Jose CA, May 1999); Chris Hecker & Zachary Booth Simpson, "Game Programming Patterns & Idioms" (Game Developer, Sep 2000).
- Gerard Meszaros & Jim Doble, "A Pattern Language for Pattern Writing".
- John Vlissides, "Pattern Hatching – Seven Habits of Successful Pattern Writers" (C++ Report, Nov/Dec 1996; *Pattern Hatching: Design Patterns Applied*, Addison Wesley 1998).
- Aamod Sane, "The Elements of Pattern Style" (December 1995).
- Stephen Clarke-Willson, "Applying Game Design to Virtual Environments" (Digital Illusion, ACM Press, Vol 2 Issue 1, 1998).
- Brenda Laurel, *Computers as Theatre* (Addison Wesley, 1991, 1993).
- Karen Pryor, *Don't Shoot The Dog!* (Bantam Doubleday, 1999) — behavioural shaping.
- John Hopson, "Behavioral Game Design" (Gamasutra, April 2001).
- Cliff Bleszinski, "The Art and Science of Level Design" (GDC 2000, pp.107–118).
- Steven Chen & Duncan Brown, "The Architecture of Level Design" (GDC 2001 Proceedings, pp.167–175) — LucasArts level designers referring to "the 253 Alexandrian patterns merely as a guideline to create 'meaningful environments'".
- Jon Blossom & Collette Michaud, "Postmortem: LucasLearning's Star Wars DroidWorks" (Gamasutra 1999).
- Pierre-Alain Mueller, *Instant UML* (Wrox Press, 1997) — UML reference.
- Viktor Shklovsky, *Theory of Prose* (Dalkey Archive Press).
- Christopher Vogler, *The Writer's Journey: Mythic Structure for Writers* (Michael Wiese Productions, 1998).
- Troy Dunniway, "Using the Hero's Journey in Games" (Gamasutra 1999); *Professional Game Design* (New Riders, 2002).
- Richard Rouse, *Game Design: Theory & Practice* (Wordware, 2000).
- Hal Barwood, "Four of the Four Hundred" (GDC 2001); Barwood & Falstein, "More of the 400: Discovering Design Rules" (GDC 2002).
- Noah Falstein, "Better By Design: The 400 Project" (Game Developer, Vol 9, Issue 3, March 2002, p.26).
- Will Wright (Maxis) "credits the same book [Gamma's Design Patterns] as the original inspiration for *The Sims*, and refers to Christopher Alexander's works".

### Notable conceptual claims
- "one person's pattern might well be another's **'anti-pattern'** -- a recurring example of a bad design decision."
- "Patterns are a formal means of documentation, and such means open the door to software tools for maintaining and editing game design documents... A pattern language is a natural match for descriptive markup, e.g. XML, with a huge potential for tool support based on off-the-shelf software."
- "Structuring editing aids structured thinking" — "Structures editing aids structured thinking: if a design document does not have clear organization, its use of keywords and names is inconsistent... the document is practically useless."
- "Like rules, pattern names typically name the solution, not the problem."

## NAMES MENTIONED
- A Pattern Language: Towns, Buildings, Construction (Alexander, Ishikawa, Silverstein, Jacobson, Fiksdahl-King & Angel, 1977) — 253 patterns
- Notes on the Synthesis of Form (Alexander, 1964)
- The Timeless Way of Building (Alexander, 1979)
- The Oregon Experiment (Alexander et al., 1975)
- Design Patterns: Elements of Reusable Object-Oriented Software (Gamma, Helm, Johnson & Vlissides, 1994)
- Pattern Hatching: Design Patterns Applied (Vlissides, 1998)
- A Pattern Language for Pattern Writing (Meszaros & Doble)
- The Elements of Pattern Style (Sane, 1995)
- Patterns and Software: Essential Concepts and Terminology (Appleton, 2000)
- Formal Abstract Design Tools / FADT (Doug Church, 1999)
- Abdicating Authorship: Goals and Process of Interactive Design (Church, GDC 2000)
- Formal Design Tools: Emergent Complexity, Emergent Narrative (Marc LeBlanc, GDC 2000)
- The 400 Project / Four of the Four Hundred / More of the 400 (Barwood & Falstein)
- Better By Design column (Falstein, Game Developer magazine)
- Design Patterns for Computer Games (Zachary Booth Simpson, 1998/1999)
- Game Programming Patterns & Idioms (Hecker & Simpson, 2000)
- Patterns in Game Design (Rollings & Adams, Coriolis Group, 2002) — different book, same title
- Game Design Patterns (Kreimeier, Wordware, 2003) — different book, same title
- Game Architecture and Design (Rollings & Morris, 2000)
- The Art of Computer Game Design ch.6 "Design Techniques and Ideals" (Crawford, 1984)
- Behavioral Game Design (John Hopson, Gamasutra 2001)
- Don't Shoot The Dog! (Karen Pryor, 1999)
- Computers as Theatre (Brenda Laurel, 1991/1993)
- The Art and Science of Level Design (Cliff Bleszinski, GDC 2000)
- The Architecture of Level Design (Chen & Brown, GDC 2001)
- Instant UML (Pierre-Alain Mueller, 1997)
- Using the Hero's Journey in Games (Troy Dunniway, 1999)
- The Writer's Journey: Mythic Structure for Writers (Christopher Vogler, 1998)
- Theory of Prose (Viktor Shklovsky)
- Applying Game Design to Virtual Environments (Clarke-Willson, 1998)
- Postmortem: LucasLearning's Star Wars DroidWorks (Blossom & Michaud, 1999)
- WEENIE, WEENIE CHAIN, FILTER, PREDICTABLE CONSEQUENCE, PAPER-ROCK-SCISSORS, PRIVILEGED MOVE, PROXY, SHORT-TERM GOALS (named patterns)
- anti-pattern (concept)
- Pattern Practice (Kreimeier supplement, GDC 2003)
- The Sims (Maxis / Will Wright)
- Indiana Jones and the Fate of Atlantis; Super Mario 64; Halo; Munch's Odysssee (example games)

## KEY FACTS
- Holopainen & Björk's "Game Design Patterns" GDC 2003 lecture notes are the original authorial document of the Game Design Patterns method; PDF publicly available at gents.it.
- The notes state Alexander et al.'s A Pattern Language (1977) presents a total of 253 patterns subdivided into three sets for "Towns, Buildings and Construction".
- The notes' Table of Contents defines the method's structure: Introduction; Why Design Patterns?; Template for Game Design Patterns; Criticism of Patterns; Using Design Patterns; What Design Patterns exist?; Creative tool for experimental game design; Bibliography.
- Five stated motivations for pattern use: Problem-Solving for Game Interaction, Inspiration, Creative Design Tool, Communicating with peers, Communicating with other professions.
- Named example patterns in the notes: WEENIE, WEENIE CHAIN, FILTER, PREDICTABLE CONSEQUENCE, PAPER-ROCK-SCISSORS, PRIVILEGED MOVE, PROXY, SHORT-TERM GOALS.
- The notes record the 400 Project's five-part template as "Imperative Statement - Domain of Application - Dominated Rules - Dominating Rules - Examples/Aliases", and note dominance/trumping is absent from Alexandrian patterns.
- The notes state FADTs "can easily be rewritten to fit the canonical pattern template".
- The notes explicitly disclaim defining a "canonical pattern language": "The notes make no attempt at defining a 'canonical pattern language'."
- A companion supplement by Bernd Kreimeier titled "Pattern Practice" accompanied the GDC 2003 combined lecture.
- The notes introduce the term "anti-pattern" as the negative counterpart of a pattern ("one person's pattern might well be another's 'anti-pattern'").
- The notes anticipate tool support: "A pattern language is a natural match for descriptive markup, e.g. XML, with a huge potential for tool support".
- Will Wright of Maxis is cited as crediting Gamma's Design Patterns as the original inspiration for The Sims.
- Two other distinct works share the title "Patterns in Game Design" (Rollings & Adams, Coriolis Group 2002) and "Game Design Patterns" (Kreimeier, Wordware 2003) — important disambiguation for any name checklist.

## Summary
The original Holopainen/Bjork/Bernd Kreimeier GDC 2003 "Game Design Patterns" lecture notes enumerate the pattern template, five motivations for patterns, named patterns (WEENIE, WEENIE CHAIN, FILTER, PREDICTABLE CONSEQUENCE, PAPER-ROCK-SCISSORS, PRIVILEGED MOVE, PROXY), Alexander's 253 patterns, and disambiguate two same-titled books by Rollings/Adams and Kreimeier.

## Sources
- [primary] https://www.gents.it/FILES/ebooks/Game_Design_Patterns.pdf (published: 2003-03-01)
- [official] https://dl.digra.org/index.php/dl/article/view/60 (published: 2003-01-01)
