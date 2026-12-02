## 4. 补充性方法（三）：分析框架

分析框架（analytical frameworks）是第三类补充性方法。与书籍和工具不同，它们的典型用途是**事后**的：为已经存在的游戏提供描述、比较与批评的语言。MDA 框架是这一族系中最具影响力的代表，也因此最能显示"分析性"与"规定性"之间的距离。

### 4.1 MDA：三层模型与八种美学

MDA 由 Robin Hunicke、Marc LeBlanc 与 Robert Zubek 提出，论文《MDA: A Formal Approach to Game Design and Game Research》发表于 2004 年的 AAAI Workshop on Challenges in Game AI（WS-04-04），其内容作为 GDC San Jose 的 Game Design and Tuning Workshop（2001–2004）的一部分被开发与讲授[1][2]。MDA 即 **Mechanics、Dynamics、Aesthetics** 三个词的首字母[1]。论文原话定义：**Mechanics** 是"游戏的特定组件，处于数据表示与算法层面"；**Dynamics** 是"机制在时间维度上作用于玩家输入及彼此输出时的运行时行为"；**Aesthetics** 是"当玩家与游戏系统交互时被唤起的可能情感响应"[1][2]。三者各自可被视为观察游戏的一个"透镜"或"视角"——相互分离但因果相连[2]。

MDA 最具传播力的主张是方向性命题：**设计师一侧的因果链是 Mechanics → Dynamics → Aesthetics 的单向传导，而玩家一侧的阅读顺序恰好相反——从 Aesthetics 回溯到 Dynamics 再到 Mechanics**[1][2]。论文据此指出，同时考虑两个方向"鼓励体验驱动（experience-driven）而非功能驱动（feature-driven）的设计"[2]。论文列出的**八种美学**（即"8 kinds of fun"，并注明"包括但不限于"）逐字为：**Sensation**（游戏作为感官愉悦）、**Fantasy**（游戏作为假扮）、**Narrative**（游戏作为戏剧）、**Challenge**（游戏作为障碍赛）、**Fellowship**（游戏作为社交框架）、**Discovery**（游戏作为未知领域）、**Expression**（游戏作为自我发现）与 **Submission**（游戏作为消遣）[1][2]。论文还用这些术语给既有游戏画出了美学剖面作为示范：Charades 是 Fellowship、Expression、Challenge；Quake 是 Challenge、Sensation、Competition、Fantasy；The Sims 是 Discovery、Fantasy、Expression、Narrative；Final Fantasy 是 Fantasy、Narrative、Expression、Discovery、Challenge、Submission[1]。这八项与 LeBlanc 早前提出的"八种乐趣类型"一脉相承，成为此后十余年游戏研究引用最多的分类之一[3]。

### 4.2 MDA 的自我定位：描述优先，明确否认公式

细读原文可以发现，MDA 的作者们对自己的框架有清醒的边界意识。论文把 MDA 定性为"**理解游戏的形式方法**"（a formal approach to understanding games），其分类学的功能是"帮助我们描述游戏"（the taxonomy helps us describe games），而其动机恰恰承认了现状——"我们使用的词汇相对有限"[2]。论文更明确否认生成能力："**不存在游戏的万能统一理论（Grand Unified Theory of games），也不存在一个能详述元素的组合与配比即可产生'乐趣'的公式**"[2]。论文的示范部分是两个小练习：用 D6 概率模型、正反馈回路与补贴/税收修正来重新描述调优《大富翁》，以及为 tag-based AI 构造三种美学目标的变体——都不是完整的设计管线[2]。结论一节说 MDA"支持正式的、迭代的设计与调优方法"，让设计者"显式推理特定设计目标""控制不期望的结果并为期望行为调参"[2]——这是一种调优辅助，而非从零生成游戏的方法。论文自己承认的弱点清单同样坦率：八种美学既无推导也无测量、没有程序性步骤/交付物/验证、宽度掩盖了细节、"aesthetics"一词频繁被误读为视觉风格、以及偏机制的重心被批评为不适合 gamification 或体验导向的设计[2]。论文还把 Barwood & Falstein 的《More of the 400》（2002）与 Church 的《Formal Abstract Design Tools》（1999）列为先行文献，并提及 Marc LeBlanc 2004 年在西北大学的讲座《Mechanics, Dynamics, Aesthetics: A Formal Approach to Game Design》[2]。

### 4.3 后续批评与框架族系的其他成员

围绕 MDA 的批评贯穿其后二十年。Pérez Domínguez 指出，MDA 虽然被列为"游戏研究中被提及最多的贡献之一，甚至在若干书籍与论文中被当作设计的'正道'（the way）"，但它"没有提供在设计过程中于机制、动力与美学之间转换或'跳跃'所需的理论要素"[3][4]。另有批评认为三层链条过度简化——玩家通过速通、模组与涌现玩法反过来重塑机制，因果并非单向；也有人指出八种美学的样本止于 2004 年，遗漏了此后出现的体验形态[5]。

MDA 并非孤例，而是一个庞大框架族系中最出名的成员。Lankoski 与 Holopainen 2017 年的综述（ETC Press《Game Design Research: An Introduction to Theory & Practice》第一章，pp.1–24）逐一命名了这个族系的其余成员：**Sweetser 与 Wyeth 2005 年发表于 Computers in Entertainment 3(3) 的 GameFlow 模型**，一个基于 Csikszentmihalyi（1990）心流理论的启发式评测模型[4]；**Zagal、Mateas、Fernández-Vara、Hochhalter 与 Lichti 2005 年启动的 Game Ontology Project**，建立在 Lakoff（1987）原型理论之上[4]；**Elias、Garfield 与 Gutschera 2012 年的《Characteristics of Games》**，理论驱动、大量借用博弈论[4]；以及 Lindley 2003 年的金字塔形游戏分类分析工具与 Koster 2005 年的 game atoms[3]。Almeida 与 da Silva 2013 的系统综述还收录了 Fabricatore、Nussbaum 与 Rosas 的 playability 模型（Human-Computer Interaction 17:4, 311–368, 2002）与 Burkart 的结构化词汇工作[6]。严肃游戏领域另有自成一支的框架群：Gunter、Kenny 与 Vick（2006）、Yusoff 等（2009）、Annetta（2010）与 Quinten、Malliet 和 Coninx（2017）[4]。Kreimeier 2003 年的原始综述则记录了更早的成员：Randy Smith 在 GDC 2002 提出的"Analog vs Discrete Interaction Structures"被他明确称为解构《Thief》潜行玩法的"分析工具"；叙事迁移类框架包括 Campbell 的英雄之旅（经 Dunniway 1999）、Vogler 的《The Writer's Journey》、Freeman 的对话与场景流动法则、Polti 的"三十六种戏剧情境"[7]。这些框架各有洞见，但共同点是：它们都在**描述与评价**已有游戏上着力，而非提供可重复执行的生成程序。

该族系的学术坐标也值得记录。Lankoski 与 Holopainen 采用 Nigel Cross（1999）设计研究三域——design epistemology、design praxiology、design phenomenology——以及 Forlizzi、Zimmerman 与 Stolterman（2009，承 Frayling 1993）的三分法：research on/about design、research for design、research through design，并把概念框架（conceptual frameworks）归入"research for design"[4]。这个分类本身就说明 MDA 一类框架的学科位置：它们是为设计服务的知识，而不是设计本身。

### 4.4 模式也是"半形式化描述"：分析框架与核心方法的边界

有趣的是，连通常被归为"核心方法"候选的游戏设计模式，其作者也把自己放在描述性一侧。Björk 与 Holopainen 的模式模板字段逐字为：**name、core definition、general description、using the pattern、consequences、relations，以及必要时的 references**；GDC 2003/DiGRA 2003 版本则为 Name、Description、Consequences、Using the Pattern、Relations（关系分三类：superior patterns、subpatterns、conflicting patterns）[8]。作者声称模式的整体特性是：**半形式化的描述、强相互关联且常成层级、在游戏中或刻意或涌现地存在**[8]。他们给出三条有据可查的理由拒绝纯粹的"问题—方案"配对：其一，那会把模式降格为消除不良效果的工具而非支持创造性设计；其二，某模式的问题可能已被更具体的子模式解决；其三，模式变更牵动游戏玩法的诸多侧面，使其无法充当精确的机械式问题求解器[8]。对照 Gamma 等人的 GoF 模板（Name – Intent – Aliases – Motivation – Applicability – Structure – Participants – Collaborations – Consequences – Implementation – Sample Code – Known Uses – Related Patterns），游戏设计模式刻意舍弃了实现级字段[8]。DiGRA 2003 论文把模式加结构框架定位为"一件工具，类似一支笔"，而非单一 prescribed 方法；定义是"中性的……基于游戏中的交互"[8]。《Patterns in Game Design》（2005）进一步声明设计模式"可以被视为假说"，一个模式集合是"一种能够且应该随时间演化的语言"[8]。Kreimeier 的判断与此呼应："使用模式的决定仅仅确定形式，不确定内容……模式方法 simply 是表达既有知识的成功方式"[8]。到 2003 年底，模式候选已超过 200 个；2004/2005 年的书印了大约一半，其余约 200 个放入随书 CD-ROM（评审者 Ian Schreiber 2007 年 7 月 22 日的记录）；项目网站为 www.gamedesignpatterns.org[8]。

这段边界证据对分析框架一节的意义在于：它显示 2021 年前的形式化运动内部有一条共识线——**框架与模式首先是"共享语言"，其次才是"设计辅助"**。MDA 的透镜隐喻[2]、模式的"笔"隐喻[8]、乃至 Kreimeier 所说的"方法不能替代共享词汇"[7]，都指向同一判断。

### 4.5 为什么分析框架仍是"补充"

分析框架的三重局限可以从证据中直接读出。其一，**方向性错位**：MDA 的核心价值是让研究者能从体验倒推机制、让评论者获得共同语言[1][2]，但它的逆向阅读路径并未转化为可操作的顺向设计配方——这一点连 Pérez Domínguez 与框架作者自己都承认[3][2]。其二，**分类学的开放性**：八种美学被标注为"包括但不限于"[1]，作者明言不存在唯一正确的分类[2]；Lankoski 与 Holopainen 更进一步给出总括判断："**框架的多样性表明，对于如何概念化游戏系统，学界仍然几乎没有共识**"，并且"这些游戏设计理论的性质、角色与建构方式在很大程度上仍未被探索（Dormans and Holopainen, this volume）"——他们把这一空白指向同书中 Dormans 与 Holopainen 撰写的专章《Investigating Game Design Methods and Models》[4]。其三，**规范与品味的纠缠**：Lankoski 与 Holopainen 指出"设计方法由规范驱动"，而"规范（至少在一定程度上）是品味问题"——改变规范就改变设计建议，他们以 Laramée 2002 年的"单一视点规则"被《巫师3》打破为例[4]。此外，早期游戏设计研究被描述为"非正式或临时凑合"，数据"通常不是系统收集的"，依赖"自传式的设计经验"[4]；Järvinen（2008）说游戏设计文献"大多是启发式的"，设计师必须依赖直觉；Dormans（2012）指出分析资源与设计资源之间几乎无人区分——这条批评链由 Pérez Domínguez 汇总，其每一环都落在 2021 年前[3][4]。

因此，分析框架与书籍、工具一样，构成了核心方法的必要铺垫——它们提供了词汇、透镜与评价基准——却没有一个自称或被证明是端到端的设计方法。填补这一空白的尝试，集中体现在下一个主题：游戏设计模式。

---

**References for this chapter**

[1] Robin Hunicke, Marc LeBlanc & Robert Zubek, "MDA: A Formal Approach to Game Design and Game Research", AAAI Workshop on Challenges in Game AI (WS-04-04), 2004 — https://www.cs.northwestern.edu/itc/media/hunicke04mda.pdf  
[2] MDA paper original wording (descriptive-vs-prescriptive quotes, Monopoly/tag-AI demonstrations, acknowledged weaknesses) — https://users.cs.northwestern.edu/~hunicke/pubs/MDA.pdf ; https://aaai.org/papers/ws04-04-001-mda-a-formal-approach-to-game-design-and-game-research/  
[3] Pérez Domínguez, "Beyond the old game design… C-K Theory", DiGRA 2021 — https://dl.digra.org/index.php/dl/article/download/1935/1934  
[4] Petri Lankoski & Jussi Holopainen, Ch.1 of *Game Design Research: An Introduction to Theory & Practice*, ETC Press, 2017, pp. 1–24 — https://petrilankoski.com/2017-12-20/game-design-research-an-overview ; http://press.etc.cmu.edu/index.php/product/game-design-research/  
[5] Revisiting the MDA framework (Game Developer) / critiques of MDA linearity & scope — https://www.gamedeveloper.com/design/revisiting-the-mda-framework  
[6] Orita Almeida & da Silva, "Requirements for game design tools: A Systematic Survey", SBGames 2013, pp. 277–284 — https://www.sbgames.org/sbgames2013/proceedings/artedesign/33-dt-paper.pdf  
[7] Bernd Kreimeier, "Game Design Methods: A 2003 Survey", Game Developer/Gamasutra, March 3, 2003 — https://www.gamedeveloper.com/design/game-design-methods-a-2003-survey  
[8] The Game Design Patterns template and its descriptive/normative boundary — https://dl.digra.org/index.php/dl/article/download/60/60/57 ; https://www.gents.it/FILES/ebooks/Game_Design_Patterns.pdf ; https://www.gbv.de/dms/ilmenau/toc/396957099.PDF  