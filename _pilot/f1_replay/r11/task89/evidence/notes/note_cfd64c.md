# Game Design vs Game Development — sourced definitions of the conceptual and responsibility split (Kreimeier 2003, Church 1999, Lankoski & Holopainen 2017, Schreiber & Braithwaite, institutional role tables)

## Metadata
- **Note ID**: `cfd64c`
- **Task ID**: `T1 方法论困境与方法分类`
- **Tags**: `game-design-vs-development`, `role-separation`, `pre-production`, `definitions`, `Q1`, `pre-2021-core-plus-secondary`
- **Quality Score**: 88/100
- **Created**: 2026-11-26T09:30:37

## Content
## Question 1: Conceptual and practical division of responsibilities between Game Design and Game Development

### Source 1 (PRIMARY, pre-2021, scholarly-adjacent trade press): Bernd Kreimeier, "Game Design Methods: A 2003 Survey", Gamasutra/Game Developer, 2003-03-03
Conceptual boundary stated as a scope rule for what counts as a *design* method:
- Criterion 1: "Relate to game design. The method has to be applicable to the actual interaction structure and mechanics of a game, **not to concerns related to marketing, production, or management**… While methods addressing the development process and its constraints are certainly needed (whether or not their substance is specific to games), **they are not considered 'design methods'.**"
- "This article focuses on design - how to plan and define gameplay, and how to make it work. As such, **process and production methods are beyond the scope of this discussion**."
- Stage placement (citing Mark Cerny, "Method", GDCE 2002): "**According to Cerny, design is properly part of the pre-production stage.** In comparison, most of the conceptual work of movie making is performed before the actual shooting begins, relying on tools such as script and storyboard that have also been applied to game production."
- Practical caveat: the boundary "is debatable (as it is easily violated)".
- Note the design-document section shows overlap in practice: the design document "is a common attempt to organize **the development process**", and "for most team members, the decision itself and its immediate implications are more relevant than annotation capturing objectives and concerns, or rejected alternatives" — i.e. the design doc doubles as a development-communication artifact.

### Source 2 (PRIMARY, original 1999 article): Doug Church, "Formal Abstract Design Tools", Gamasutra, 1999-07-16
- Division of labor conceptually: "What is a modern computer game made of? It fuses a **technical base** with a vision for the player's experience. **All of the disciplines involved (design, art, audio, levels, code, and so on) work together to achieve this synthesis.**"
- Design's specific remit: "**Design tasks determine player goals and pacing. The design is the game**; without it you would have a CD full of data, but no experience." Design "actualizes the vision, putting art, code, levels, and sound together into what players experience, minute to minute."
- Development-side (technology) remit: "The technical base on which games stand (**game code and content creation tools**) is evolving… machines… screens… paint and modeling tools… audio processing… sound cards."
- Different evolution rates = different responsibilities: technology "evolves" visibly and cumulatively across companies; "Design… is the least understood aspect of computer game creation" and "design evolution still lags far behind the evolution of overall game technology."

### Source 3 (PRIMARY, peer-reviewed book chapter, 2017): Lankoski & Holopainen, "Game design research: An overview"
- Telos distinction: "*Game design* aims to solve a design problem of '**how do we create this specific game?**' The main goal of this process is a game; new understanding about **game development** and game design is merely a by-product of that process."
- Design is nested in development: "how game design is situated in the larger game development" is a designated topic of design praxiology.
- Process-method literature sits on the development side: Fullerton, Swain & Hoffman (2004) *Game Design Workshop* — "design methodology based on prototyping, iteration, and playtesting"; Keith (2010) *Agile Game Development with Scrum*; Pagulayan et al. (2003) user-centric design for games; Kultima (2015) iteration in game development; Tschang (2007) constraints in development.

### Source 4 (SECONDARY, higher-education explanatory pages — post-2021 dates possible, used only for the vocational/job-role split, not for historical claims)
- Champlain College, "Game Design vs Game Development": comparison table — Game Designer focus "Crafting the vision, mechanics, narrative, and player experience"; Game Programmer focus "Implementing, optimizing, and executing the vision in code, art, audio, and systems"; Workflow "Ideation → prototypes → iterative testing → handoffs to development" vs "Translate design into implementable modules → integrate art/animation/audio → test/optimize → iterate with designers"; Outcome "A compelling, coherent experience (rules, balance, narrative)" vs "A stable, performant, playable game". Also: "It's easy to mistake 'game development' for what is actually game programming or game engineering."
- University at Albany: "Game designers focus on conceptual planning and the player experience, defining how a game operates through its mechanics, rules, systems and narrative structure… Game developers, by contrast, concentrate on technical execution. Developers build the underlying systems… using programming languages, engines and tools to implement the design concepts." Roles listed under design: game designer, systems designer, narrative designer, UX designer.
- Vancouver Film School: "**Game development vs. game design: Development describes the broader process of making and delivering the game. Design focuses on the player experience: objectives, rules, decisions, challenge and feedback.**" Discipline table: Game design = "Define rules, goals, challenges and player feedback" (e.g. "Decide what happens when the player touches an obstacle"); Game programming = "Implement behaviour and systems in code or visual scripting" (e.g. "Detect the collision and trigger the failure state"); plus art/animation, audio, level & encounter design, QA.
- USNH Pressbooks, *Creating Games*, ch.14 "What is Game Design?" quoting Ian Schreiber & Brenda Braithwaite (*Challenges for Game Designers*): "**game design is the creation of the rules and content of a game. It does not involve programming, art or animation, or marketing, or any of the other myriad tasks required to make a game. All of these tasks collectively can be called 'game development' and game design is one part of development.**" Analogy set: designers as artists, as architects ("Architects do not build physical structures; they create blueprints. Video game designers also create 'blueprints' which are referred to as 'design docs.' Board game designers create 'blueprints' as well — in the form of prototypes — which are then mass-produced by publishers"), and as party hosts.
- SNHU (Bethany Crose): "Think of game development as an umbrella. Game designers… fall underneath that umbrella — as do programmers, project managers, sound designers and quality assurance testers."
- Practitioner counterpoint (Daniel Klein, Medium, "What is game design"): "anyone who works on a game is a game developer… So: an animator is a game developer, but not a game designer, even if part of what they do when they animate can be described as game design." Also disputes the documentation-centric job description: "Show me a piece of design documentation for a shipped game and I'll show you a hilariously out of date document that no one but the original author has ever looked at." States a game designer is NOT: the "ideas person", a visual artist, a writer (narrative design separate), primarily a coder, a UX/UI designer.

### Synthesized answer (marked as my inference)
Two distinct axes emerge and should not be conflated:
(a) **Stage axis** (industry usage, Cerny/Kreimeier/Fullerton): design = pre-production conceptualization of gameplay/rules/experience, output = vision, treatment/outline, design doc, prototype, playtest loop; development = the whole production pipeline including programming, art, audio, level building, QA, delivery.
(b) **Discipline axis** (Schreiber/Braithwaite via Pressbooks; VFS; Champlain): design is one subset of development, defined by object of responsibility (rules, goals, mechanics, pacing, player experience) rather than by calendar phase.
Both axes agree that design ≠ programming/art/marketing/production management, and both note heavy practical overlap (designers prototype/script; programmers tune balance; indie devs do everything). Academic game design research adds a third sense: design as a research subject distinct from game design *research* and from game research.

## KEY FACTS
- Kreimeier (2003) criterion 1 excludes "concerns related to marketing, production, or management" from game design methods, while conceding the restriction "is debatable (as it is easily violated)".
- Kreimeier (2003): "process and production methods are beyond the scope of this discussion"; "According to Cerny, design is properly part of the pre-production stage."
- Mark Cerny, "Method" (GDCE 2002 web lecture) is the cited origin of the design=pre-production position that rejects the monolithic design document.
- Church (1999) frames a game as "a technical base" fused with "a vision for the player's experience", with design, art, audio, levels and code as cooperating disciplines; "Design tasks determine player goals and pacing. The design is the game."
- Church (1999) contrasts fast-evolving technical base (code, content-creation tools, hardware) with design, which "lags far behind the evolution of overall game technology".
- Lankoski & Holopainen (2017): game design's goal is the game itself; "new understanding about game development and game design is merely a by-product"; game design research aims at knowledge about design.
- Schreiber & Braithwaite (quoted in USNH Pressbooks *Creating Games* ch.14): "game design is the creation of the rules and content of a game. It does not involve programming, art or animation, or marketing… All of these tasks collectively can be called 'game development' and game design is one part of development."
- VFS: "Development describes the broader process of making and delivering the game. Design focuses on the player experience: objectives, rules, decisions, challenge and feedback."
- Champlain College table splits workflow: designer "Ideation → prototypes → iterative testing → handoffs to development"; programmer "Translate design into implementable modules → integrate art/animation/audio → test/optimize → iterate with designers".
- University at Albany lists design roles: game designer, systems designer, narrative designer, UX designer; developers "build the underlying systems… using programming languages, engines and tools".
- SNHU (Crose): game development is an umbrella containing designers, programmers, project managers, sound designers and QA testers — so every game designer is a game developer but not vice versa.
- Architect/blueprint analogy: designers produce "blueprints" called design docs (digital) or prototypes (board games) that others build/mass-produce.
- Practitioner dissent (Daniel Klein): design documentation for shipped games is typically stale; a designer is not the "ideas person", writer, visual artist, primary coder, or UX/UI designer, though animators/sound engineers can engage in acts of game design without being designers.
- Secondary education pages carry unknown/post-2021 publication dates and are therefore used only for the contemporary vocational role split, not for the pre-2021 historical argument.

## NAMES MENTIONED
- Bernd Kreimeier; Game Design Methods: A 2003 Survey
- Doug Church; Formal Abstract Design Tools
- Mark Cerny; "Method" (GDCE 2002)
- Petri Lankoski; Jussi Holopainen; Game Design Research: An Introduction to Theory & Practice
- Ian Schreiber; Brenda Braithwaite; Challenges for Game Designers
- Tracy Fullerton; Game Design Workshop; Swain; Hoffman
- Chris Keith; Agile Game Development with Scrum
- pagulayan et al. (user-centric design); Lazarre & Keeker
- Champlain College; University at Albany; Vancouver Film School; SNHU (Bethany Crose); USNH Pressbooks "Creating Games"; Daniel Klein (Medium); Kimi.ai guide; CG Spectrum
- Roles named: game designer, systems designer, narrative designer, UX designer, gameplay programmer, artist/animator, sound designer, QA tester, producer/project manager, level designer

## Summary
Q1 answered with ≥2 verifiable sources: design vs development separated along a stage axis (Cerny/Kreimeier: design = pre-production gameplay definition, excluding marketing/production/management) and a discipline axis (Schreiber & Braithwaite: design = rules and content only; development = the umbrella of all tasks), with Church's design-vs-technical-base framing and modern institutional role tables corroborating.

## Sources
- [primary] https://www.gamedeveloper.com/design/game-design-methods-a-2003-survey (published: 2003-03-03)
- [primary] https://www.yumpu.com/en/document/view/24588533/gamasutra-features-formal-abstract-design-tools-071699 (published: 1999-07-16)
- [primary] https://petrilankoski.com/2017-12-20/game-design-research-an-overview (published: 2017-12-20)
- [secondary] https://pressbooks.usnh.edu/creatinggames/chapter/what-is-game-design
- [secondary] https://www.champlain.edu/blog/stories/game-design-vs-game-development
- [secondary] https://www.albany.edu/cehc/communications/game-design-vs-game-development
- [secondary] https://vfs.edu/learn/games/game-development-process
- [secondary] https://www.snhu.edu/about-us/newsroom/stem/what-does-a-game-designer-do
- [secondary] https://danielzklein.medium.com/what-is-game-design-441522cf1aa0
