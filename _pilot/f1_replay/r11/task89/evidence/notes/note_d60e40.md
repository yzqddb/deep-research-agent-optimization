# Doug Church (1999) "Formal Abstract Design Tools" — ORIGINAL text: design vs technology evolution, lack of common design vocabulary, FADT definition & three tools

## Metadata
- **Note ID**: `d60e40`
- **Tags**: `original-source`, `FADT`, `Doug-Church`, `design-vocabulary`, `game-design-vs-development`, `pre-2021`, `methodology-dilemma`
- **Quality Score**: 95/100
- **Created**: 2026-11-26T09:29:09

## Content
## Source
Doug Church, "Formal Abstract Design Tools", Gamasutra, July 16, 1999; originally published in *Game Developer* magazine, August 1999 issue (Vol 3, Issue 28 per Kreimeier's citation). Cached reprint read via https://www.yumpu.com/en/document/view/24588533/gamasutra-features-formal-abstract-design-tools-071699 (pages design_tools_01.htm … design_tools_07.htm of gamasutra.com/features/19990716/).

**Credibility tier: primary — this is the original 1999 article itself (full text recovered), not a paraphrase.**

## Core argument (verbatim excerpts)

### On design vs. the technical base (relevant to distinguishing Game Design from Game Development)
"What is a modern computer game made of? It fuses a technical base with a vision for the player's experience. All of the disciplines involved (design, art, audio, levels, code, and so on) work together to achieve this synthesis."

"In most disciplines, industry evolution is obvious: The machines we play on are far more powerful, screens have better resolution and more colors, paint and modeling tools are more sophisticated, audio processing is faster, and sound cards are more capable… The technical base on which games stand (game code and content creation tools) is evolving. Across all genres and companies, we build on our own and others' past ideas to expand technical limits, learn new techniques and explore possibilities. Ignoring an anomaly or two, no single company or team would be where it is now had it been forced to work in a vacuum."

"Design, on the other hand, is the least understood aspect of computer game creation. It actualizes the vision, putting art, code, levels, and sound together into what players experience, minute to minute. Clever code, beautiful art, and stunning levels don't help if they're never encountered. Design tasks determine player goals and pacing. The design is the game; without it you would have a CD full of data, but no experience."

"Sadly, design is also the aspect that has had the most trouble evolving. Not enough is done to build on past discoveries, share concepts behind successes, and learn apply lessons learned in one domain or genre to another. Within genres (and certainly within specific design teams), particular lines have evolved significantly. But design evolution still lags far behind the evolution of overall game technology."

### Why methods are fragmented — "How Do We Talk About Games?"
"The primary inhibitor of design evolution is the lack of a common design vocabulary. Most professional disciplines have a fairly evolved language for discussion. Athletes know the language of their sport and of general physical conditioning, engineers know the technical jargon of their field, doctors know Latin names for body parts and how to scribble illegible prescriptions. In contrast, game designers can discuss 'fun' or 'not fun,' but often the analysis stops there. Whether or not a game is fun is a good place to start understanding, but as designers, our job demands we go deeper."

### "A Language Without Borders" — cross-domain / genre-bound knowledge
"Our industry produces a wide variety of titles across a range of platforms for equally varied audiences. Any language we develop has to acknowledge this breadth and get at the common elements beneath seemingly disparate genres and products."

"A precise vocabulary would improve our understanding of and facility with game creation. This is something we already do naturally with many technical innovations, since they are often much easier to isolate within a product or transfer to another project. A texture mapper or motion capture system is easily encapsulated… But when the crowd disperses, few observations have been made as to what sorts of design leaps were in evidence and, more importantly, what worked and what didn't."

"Design is hard to point at directly on a screen. Because of this, its evolutionary path is often stagnant. Within a given genre, design evolution often occurs through refinement. This year's real-time strategy (RTS) games clearly built on last year's RTS games. And that will continue, because design vocabulary today is essentially specific to individual games or genres. You can talk about balancing each race's unit costs, or unit count versus power trade-offs. But we would be hard pressed to show many examples of how innovations in RTS games have helped role-playing games (RPGs) get better. In fact, we might have a hard time describing what could be shared."

### The FADT acronym, verbatim
"The notion of 'Formal Abstract Design Tools' (or FADT, as they'll be referred to from here on) is an attempt to create a framework for such a vocabulary and a way of going about the process of building it. Examining the phrase, we have: 'formal,' implying precise definition and the ability to explain it to someone else; 'abstract,' to emphasize the focus on underlying ideas, not specific genre constructs; 'design,' as in, well, we're designers; and 'tools,' since they'll form the common vocabulary we want to create."

Test cases: claiming "cool stuff" is a FADT violates formality ("cool" is not precise/explainable); "player reward" works. A "+2 Giant Slaying Sword" is not abstract (element of one particular game); the general notion of a "player power-up curve" might meet the definition.

### Limits of the method (Church's own caveats — key evidence for "methods cover only part of the problem")
"Abstract tools are not bricks to build a game out of. You don't build a house out of tools; you build it with tools… FADT are not magic ingredients you add and season to taste. You do not go into a product proposal meeting saying 'this game is all about player power-up curves.' As a designer, you still have to figure out what is fun, what your game is about, and what vision and goals you bring to it."
"Not every construction project needs a circular power saw (sadly), and every game doesn't need every tool." "Similarly, tools don't always work well together — sometimes they conflict."
"Tools Would Be Useful — Where Do We Find Them? There is no correct or official method to identify them. One easy way to start looking is to take a good game and describe concretely some of the things that work well. Then, from concrete examples of real game elements, we can attempt to abstract and formalize a few key aspects" — i.e. an **inductive, case-study-based (Mario 64) procedure**, not a deductive system.

### The three named FADT examples (verbatim definitions)
1. **INTENTION**: "Making an implementable plan of one's own creation in response to the current situation in the game world and one's understanding of the game play options."
2. **PERCEIVED CONSEQUENCE**: "A clear reaction from the game world to the action of the player." (Discussed via Mario 64: players must understand why results occurred; "Being given a real choice to do the evil wizard's bidding or resist and face the consequences has both intention and consequence.")
3. **STORY**: "The narrative thread, whether designer-driven or player-driven, that binds events together and drives the player forward toward completion of the game." (Examples: adventure-game plots = designer's story; NBA Live overtime/benchwarmer moments = the player's own story; fighting games = "a simple story, backed up by complete intention in a game that provides clear consequences".)

Additional tool candidates named in passing: "resource economies, learning, player power-up curves, punishment/reward and many others to consider."

Article section structure (verbatim TOC): Introduction / A Language Without Borders / Mario 64 Game Play / Great! But I'm Not Writing Mario 64 / Same Tools, Different Games / Using Multiple Tools: Cooperation, Conflict, Confusion / Tool-Based Analysis.

### Closing self-assessment (why it did not become a unified core system)
"This article is simply a primer to scratch the surface and give examples of this sort of process. I make no assumption that tools are necessarily useful. Many people may find them overly pedantic. And there's clearly a danger of people starting to use words such as 'intention' and 'consequence' in the same way that terms and phrases such as 'non-linear,' 'endless variety,' or 'hundreds of hours of game play' are used meaninglessly."
"FADT offers a potential framework for moving the design discussion forward — no more, no less. Although it's no magic bullet… If they're not the right framework, we should figure out why and determine what is the right framework."
"I only mentioned a few tools… this article was not intended to be exhaustive or complete. It's a justification for us to begin to put together a vocabulary."

## Secondary corroboration (tier: secondary)
Bloomsbury "More on the language of game design and research" (media.bloomsbury.com) restates FADT as three items: "Player Intention. Perceivable Consequences of interaction. Story/Narrative," and states "Unlike other technical disciplines, videogames have yet to formalize a shared language… essentially videogames came down to being described as being 'fun' or 'not fun.'" Veronica Zammitto's blog (2008) notes Church's identification method is effectively "case study": choosing a good game (Mario 64) and abstracting "the things that work well", and links Church (1999) to Greg Costikyan (1994) "I Have No Words & I Must Design" made "five years before him".

## KEY FACTS
- Doug Church, "Formal Abstract Design Tools", Gamasutra, 1999-07-16; originally in Game Developer magazine, August 1999 (Vol 3, Issue 28).
- Church calls design "the least understood aspect of computer game creation" and states "The design is the game; without it you would have a CD full of data, but no experience."
- Church: "The primary inhibitor of design evolution is the lack of a common design vocabulary"; designers "can discuss 'fun' or 'not fun,' but often the analysis stops there."
- Church distinguishes the fast-evolving "technical base" (code, content-creation tools, hardware) from design, which "lags far behind the evolution of overall game technology".
- Church: design knowledge is context/team/genre bound — "design vocabulary today is essentially specific to individual games or genres"; "Within genres (and certainly within specific design teams), particular lines have evolved significantly."
- Technical artifacts transfer easily ("A texture mapper or motion capture system is easily encapsulated"); design insights do not, because "Design is hard to point at directly on a screen."
- FADT = "formal" (precise definition, explainable to someone else) + "abstract" (underlying ideas, not genre constructs) + "design" + "tools" (forming the common vocabulary).
- Church presented exactly three FADT examples: INTENTION, PERCEIVED CONSEQUENCE, STORY.
- Verbatim: INTENTION = "Making an implementable plan of one's own creation in response to the current situation in the game world and one's understanding of the game play options."
- Verbatim: PERCEIVED CONSEQUENCE = "A clear reaction from the game world to the action of the player."
- Verbatim: STORY = "The narrative thread, whether designer-driven or player-driven, that binds events together and drives the player forward toward completion of the game."
- Church's discovery method for FADT is inductive case analysis (of Super Mario 64): "There is no correct or official method to identify them."
- Church explicitly limits scope: "Abstract tools are not bricks to build a game out of"; "every game doesn't need every tool"; "tools don't always work well together — sometimes they conflict."
- Further candidate tools named: resource economies, learning, player power-up curves, punishment/reward.
- Church closes: "FADT offers a potential framework for moving the design discussion forward — no more, no less"; the article "was not intended to be exhaustive or complete."
- Bloomsbury (secondary) paraphrases FADT as Player Intention / Perceivable Consequences of interaction / Story-Narrative.
- Costikyan (1994) "I Have No Words & I Must Design" preceded Church's vocabulary argument by five years (per Zammitto 2008 and Lankoski & Holopainen 2017).

## NAMES MENTIONED
- Doug Church
- Formal Abstract Design Tools (FADT)
- INTENTION
- PERCEIVED CONSEQUENCE
- STORY
- player power-up curve / player reward
- resource economies; learning; punishment/reward
- Super Mario 64; Warcraft; Final Fantasy VIII; NBA Live
- real-time strategy (RTS) games; role-playing games (RPGs); adventure games; fighting games; sports games
- Greg Costikyan, "I Have No Words & I Must Design" (1994)
- texture mapper; motion capture system
- Christopher Alexander (not cited in Church's text — absent)

## Contradicting Evidence
Kreimeier (2003) argues FADT remains a vocabulary/definition exercise rather than a true method: "By not clearly separating the idea of a vocabulary from that of methods, Church seems to restrain himself to definition instead of recipe." Church himself concedes "There is no correct or official method to identify" FADT and "I make no assumption that tools are necessarily useful."

## Summary
Doug Church's original 1999 FADT article diagnoses the absence of a common design vocabulary as "the primary inhibitor of design evolution", separates design from the fast-evolving technical base, and proposes three example tools (INTENTION, PERCEIVED CONSEQUENCE, STORY) while admitting there is "no correct or official method to identify" them.

## Sources
- [primary] https://www.yumpu.com/en/document/view/24588533/gamasutra-features-formal-abstract-design-tools-071699 (published: 1999-07-16)
- [primary] https://www.gamedeveloper.com/design/game-design-methods-a-2003-survey (published: 2003-03-03)
- [secondary] https://media.bloomsbury.com/rep/files/more-on-the-language-of-game-design-and-research.pdf
- [secondary] http://www.veronicazammitto.com/2008-01-22/formal-abstract-design-tools-by-doug-church (published: 2008-01-22)
