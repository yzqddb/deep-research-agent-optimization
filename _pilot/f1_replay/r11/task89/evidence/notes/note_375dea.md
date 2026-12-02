# MDA paper original wording (Hunicke, LeBlanc & Zubek 2004): "formal approach to understanding games," "taxonomy helps us describe games," "no Grand Unified Theory of games or formula" — descriptive, not prescriptive

## Metadata
- **Note ID**: `375dea`
- **Task ID**: `T2`
- **Tags**: `MDA`, `framework`, `Robin-Hunicke`, `Marc-LeBlanc`, `Robert-Zubek`, `2004`, `GDC-Game-Design-and-Tuning-Workshop`, `descriptive-vs-prescriptive`, `verbatim-quotes`, `eight-aesthetics`, `primary-source`, `pre-2021`
- **Quality Score**: 96/100
- **Created**: 2026-11-26T09:33:46

## Content
## Source
Robin Hunicke, Marc LeBlanc, Robert Zubek, **"MDA: A Formal Approach to Game Design and Game Research"** — paper presented at the **Game Design and Tuning Workshop, Game Developers Conference, San Jose, 2001–2004**; published 2004 (AAAI Spring Symposium on Gameplay and Artificial Intelligence / WS-04-04; also Northwestern ITC technical report). Author-hosted PDF: https://users.cs.northwestern.edu/~hunicke/pubs/MDA.pdf (mirrored at cs.northwestern.edu/itc/media/hunicke04mda.pdf). All quotations below are verbatim from that PDF.

## Self-positioning: an approach to UNDERSTANDING, bridging three communities
"In this paper we present the MDA framework (standing for Mechanics, Dynamics, and Aesthetics), developed and taught as part of the Game Design and Tuning Workshop at the Game Developers Conference, San Jose 2001-2004. **MDA is a formal approach to understanding games** – one which attempts to **bridge the gap between game design and development, game criticism, and technical game research**. We believe this methodology will clarify and strengthen the **iterative processes** of developers, scholars and researchers alike, making it easier for all parties to **decompose, study and design** a broad class of game designs and game artifacts."
"We propose the MDA framework as **a tool to help designers, researchers and scholars perform this translation**." (translation between levels of abstraction)
"Fundamental to this framework is the idea that **games are more like artifacts than media**. By this meansthat the content of a game is its behavior – not the media that streams out of it towards the player."

## The three components (verbatim definitions)
- "**Mechanics** describes the particular components of the game, at the level of data representation and algorithms."
- "**Dynamics** describes the run-time behavior of the mechanics acting on player inputs and each others' outputs over time."
- "**Aesthetics** describes the desirable emotional responses evoked in the player, when she interacts with the game system."
Also: "Mechanics ... Rules"; "System"; the diagram pairs Designer→Player perspectives with "Fun".
"Mechanics are the various actions, behaviors and control mechanisms afforded to the player within a game context. Together with the game's content (levels, assets and so on) the mechanics support overall gameplay dynamics."

## Descriptive wording (the key evidence for "descriptive, not prescriptive")
- On the 8-aesthetic taxonomy: "And while **there is no Grand Unified Theory of games or formula that details the combination and proportion of elements that will result in 'fun'**, this taxonomy helps us **describe** games, shedding light on how and why different games appeal to different players, or to the same players at different times."
- On its purpose: "Talking about games and play is hard because **the vocabulary we use is relatively limited**. In describing the aesthetics of a game, **we want to move away from words like 'fun' and 'gameplay' towards a more directed vocabulary**."
- On models: "Using our aesthetic vocabulary **like a compass**, we can define models for gameplay. These models help us **describe** gameplay dynamics and mechanics." / "By developing models that **predict and describe** gameplay dynamics, we can avoid some common design pitfalls."
- On tuning: "When tuning, **our aesthetic vocabulary and models help us articulate design goals, discuss game flaws, and measure our progress as we tune**." / "our dynamic models help us pinpoint where problems may be coming from."
- Conclusions: "MDA supports a **formal, iterative approach to design and tuning**. It allows us to **reason explicitly about particular design goals**, and to anticipate how changes will impact each aspect of the framework... Understanding games as dynamic systems helps us develop techniques for iterative design and improvement – allowing us to **control for undesired outcomes, and tune for desired behavior**." "by understanding how formal decisions about gameplay impact the end user experience, we are able to better **decompose** that experience, and use it to fuel new designs, research and criticism respectively."
- Directionality (bidirectional reading/design): "From the designer's perspective, the mechanics give rise to dynamic system behavior, which in turn leads to particular aesthetic experiences. From the player's perspective, aesthetics set the tone, which is born out in observable dynamics and eventually, operable mechanics." And: "thinking about the player encourages **experience-driven (as opposed to feature-driven) design**." "Using the MDA framework, we can reason explicitly about aesthetic goals, draw out dynamics that support those goals, and then scope the range of our mechanics accordingly."
- Lens framing: "Each component of the MDA framework can be thought of as a **'lens' or a 'view' of the game** – separate, but causally linked."

## The 8 Aesthetics enumerated in the paper (verbatim)
1. **Sensation** Game as sense-pleasure; 2. **Fantasy** Game as make-believe; 3. **Narrative** Game as drama; 4. **Challenge** Game as obstacle course; 5. **Fellowship** Game as social framework; 6. **Discovery** Game as uncharted territory; 7. **Expression** Game as self-discovery; 8. **Submission** Game as a pastime.
Applied examples in the paper: Charades: Fellowship, Expression, Challenge. Quake: Challenge, Sensation, Competition, Fantasy. The Sims: Discovery, Fantasy, Expression, Narrative. Final Fantasy: Fantasy, Narrative, Expression, Discovery, Challenge, Submission. "Here we see that each game pursues multiple aesthetic goals, in varying degrees."
Note: the paper adds **Competition** in the Quake example although it is not among the eight numbered aesthetics.

## Worked analyses in the paper (method demonstration)
Monopoly: D6 probability distribution model to estimate turn/board progress; identification of a positive-feedback loop ("as the leader or leaders become increasingly wealthy, they can penalize players with increasing effectiveness. Poorer players become increasingly poor. As the gap widens, only a few (and sometimes only one) of the players is really invested. Dramatic tension and agency are lost."); proposed mechanic fixes (subsidies for poor players, taxes for rich, constant-rate tax, doubling monopoly payouts, random property distribution); caveat "this might impact the game's ability to recreate the reality of monopoly practices – **but reality isn't always 'fun'**." Thermostat analogy for feedback systems ("Too Hot! Too Cold!"). Card games: shuffling/trick-taking/betting → bluffing emerges; shooters: weapons/ammunition/spawn points → camping and sniping; golf: balls/clubs/sand traps/water hazards → broken or drowned clubs.
"MDA at Work" — three passes of the same tag AI (Babysitter game for 3–7 year-olds emphasizing exploration/discovery; Rugrats variant for 7–12-year-old girls adding narrative/time pressure/mess factor; Splinter Cell/Thief-like military sim for 14–35-year-old men adding fantasy and challenge bordering on submission), concluding: "simple changes in the aesthetic requirements of a game will introduce mechanical changes for its AI on many levels... Conversely, we see that **there are no 'AI mechanics' as such** – intelligence or coherence comes from the interaction of AI logic with gameplay logic."
Also: "game components **cannot be evaluated in vacuo**, aside from their effects on system behavior and player experience."

## References the paper itself builds on (shows its lineage)
Barwood, H. & Falstein, N. 2002, "More of the 400: Discovering Design Rules" (GDC 2002 lecture); Church, D. 1999, "Formal Abstract Design Tools" (Game Developer, Aug 1999); Hunicke, R. 2004, "AI Babysitter Elective" (GDC Game Tuning Workshop); LeBlanc, M. ed. 2004a, "Game Design and Tuning Workshop Materials," GDC 2004 (algorithmancy.8kindsoffun.com/GDC2004/); LeBlanc, M. 2004b, "Mechanics, Dynamics, Aesthetics: A Formal Approach to Game Design," lecture at Northwestern University, April 2004.

## Limitations (from the paper + documented secondary critique)
Internal to the paper: (a) it concedes there is **no Grand Unified Theory or formula** for producing fun; (b) it offers **vocabulary, lenses and models for describing/reasoning**, not sequential steps, deliverables, templates or acceptance criteria; (c) the eight aesthetics are presented as "includes but is not limited to," i.e., an open-ended, non-derived list; (d) no validation, metrics or evaluation protocol is reported; (e) its worked examples are analysis-and-tuning of existing games (Monopoly, tag AI variants) rather than greenfield generation of a complete design.
External critique (secondary, pre/post-cutoff commentary): the framework "examines games from a very broad perspective, which can obscure the finer details of player experience or design nuance"; "the term *aesthetics* is often misunderstood as referring solely to visuals"; the eight states "have also been criticized as an arbitrary list of emotional targets, lacking theoretical grounding and overlooking the full range of possible emotional responses"; and it has been "criticized for emphasizing game mechanics at the expense of other important design elements, making it less suitable for certain types of games, particularly gamified systems or experience-oriented designs." Yu-kai Chou: "It is the honest boundary of a **descriptive framework**. MDA does the half of the job that vocabulary can do: it lets a team see clearly... The aesthetics layer names eight emotions but says nothing about why a human craves any of them." Also noted: MDA "has shown itself to be very influential, and it has since been used as the theoretical basis for several academic analysis of games... also used as an analysis tool in game design courses" (Game Developer, "Revisiting the MDA framework"), and questions of whether it extends to non-digital games.

## KEY FACTS
- MDA stands for Mechanics, Dynamics and Aesthetics; the paper "MDA: A Formal Approach to Game Design and Game Research" is by Robin Hunicke, Marc LeBlanc and Robert Zubek, developed and taught as part of the Game Design and Tuning Workshop at GDC San Jose 2001–2004 and published in 2004.
- The paper's own words classify it as descriptive-analytic: "MDA is a formal approach to understanding games," whose taxonomy "helps us describe games," and whose vocabulary exists because "the vocabulary we use is relatively limited."
- The paper explicitly denies generative power: "there is no Grand Unified Theory of games or formula that details the combination and proportion of elements that will result in 'fun'."
- Mechanics = "the particular components of the game, at the level of data representation and algorithms"; Dynamics = "the run-time behavior of the mechanics acting on player inputs and each others' outputs over time"; Aesthetics = "the desirable emotional responses evoked in the player, when she interacts with the game system."
- Each MDA component "can be thought of as a 'lens' or a 'view' of the game – separate, but causally linked."
- Designer causality runs mechanics → dynamics → aesthetics; player reading runs aesthetics → dynamics → mechanics; considering both "encourages experience-driven (as opposed to feature-driven) design."
- The eight aesthetics are Sensation (sense-pleasure), Fantasy (make-believe), Narrative (drama), Challenge (obstacle course), Fellowship (social framework), Discovery (uncharted territory), Expression (self-discovery), Submission (pastime); the list is qualified as "includes but is not limited to."
- The paper's demonstration consists of describing/tuning Monopoly (D6 probability model, positive feedback loop, subsidy/tax fixes) and three aesthetic-goal variants of a tag-based AI, not a full design pipeline.
- Conclusions state MDA "supports a formal, iterative approach to design and tuning" letting designers "reason explicitly about particular design goals" and "control for undesired outcomes, and tune for desired behavior."
- The paper cites Barwood & Falstein's "More of the 400" (2002) and Doug Church's "Formal Abstract Design Tools" (1999) as antecedents, and Marc LeBlanc's 2004 Northwestern lecture "Mechanics, Dynamics, Aesthetics: A Formal Approach to Game Design."
- Acknowledged weaknesses: no derivation or measurement of the eight aesthetics, no procedural steps/deliverables/validation, breadth that obscures detail, frequent misreading of "aesthetics" as visual style, and a mechanics-leaning emphasis criticized as ill-suited to gamification or experience-oriented designs.

## Summary
The MDA paper (Hunicke, LeBlanc & Zubek, 2004) self-describes as "a formal approach to understanding games" whose taxonomy "helps us describe games" and which concedes "there is no Grand Unified Theory of games or formula" for fun — i.e., a descriptive/analytical vocabulary and lens, not a prescriptive end-to-end design procedure.

## Sources
- [primary] https://users.cs.northwestern.edu/~hunicke/pubs/MDA.pdf (published: 2004-03-01)
- [official] https://aaai.org/papers/ws04-04-001-mda-a-formal-approach-to-game-design-and-game-research/ (published: 2004-03-26)
- [secondary] https://www.gamedeveloper.com/design/revisiting-the-mda-framework
- [secondary] http://getcreativetoday.com/examining-mda-a-game-design-framework-in-practice
