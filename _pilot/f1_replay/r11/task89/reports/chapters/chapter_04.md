## 4. 补充性方法之三：分析框架（以 MDA 为代表）

分析框架（analytical frameworks）与前述工具的区别在于：它们提供的是描述游戏的词汇与层次，而不是制造游戏的手续。MDA 是这一类中最知名的代表，也最清楚地展示了"描述性而非规定性"的特征。

### 4.1 MDA 的构成

MDA 是 Mechanics、Dynamics 与 Aesthetics 的缩写，论文《MDA: A Formal Approach to Game Design and Game Research》由 Robin Hunicke、Marc LeBlanc 与 Robert Zubek 撰写，2004 年发表于 AAAI Workshop on Challenges in Game AI（WS-04-04）[1][2]。该框架源自 Marc LeBlanc 每年在 GDC San Jose（2001 至 2004 年）开设的 Game Design and Tuning Workshop，并在西北大学的一次讲座中被表述为《Mechanics, Dynamics, Aesthetics: A Formal Approach to Game Design》（2004）[1][2]。论文摘要的原话是："MDA is a formal approach to understanding games – one which attempts to bridge the gap between game design and development, game criticism, and technical game research."[3]

三个组件的定义如下[1][3]：

| 组件 | 原文定义 |
|---|---|
| Mechanics | "the particular components of the game, at the level of data representation and algorithms"（游戏在数据表示与算法层面的具体组件） |
| Dynamics | "the run-time behavior of the mechanics acting on player inputs and each others' outputs over time"（机制在时间维度上作用于玩家输入及彼此输出的运行时行为） |
| Aesthetics | "the desirable emotional responses evoked in the player, when she interacts with the game system"（玩家与游戏系统交互时被唤起的理想情感响应） |

论文强调每个组件"可以被看作游戏的一个'lens'或'view'——彼此分离但因果相连"[3]。因果方向是 Mechanics 产生 Dynamics、Dynamics 产生 Aesthetics；设计者的因果链是 M→D→A，而玩家的阅读方向相反，即 A←D←M[1][3]。同时考虑两个方向"鼓励体验驱动（experience-driven）而非功能驱动（feature-driven）的设计"[3]。

**八类美学（"8 kinds of fun"）**逐条列出如下[1][3]：

| # | Aesthetic | 论文的界定 |
|---|---|---|
| 1 | Sensation | game as sense-pleasure（作为感官愉悦的游戏） |
| 2 | Fantasy | game as make-believe（作为假装的游戏） |
| 3 | Narrative | game as drama（作为戏剧的游戏） |
| 4 | Challenge | game as obstacle course（作为障碍赛的游戏） |
| 5 | Fellowship | game as social framework（作为社会框架的游戏） |
| 6 | Discovery | game as uncharted territory（作为未知领域的游戏） |
| 7 | Expression | game as self-discovery（作为自我发现的游戏） |
| 8 | Submission | game as pastime（作为消遣的游戏） |

论文明确说这份清单"includes but is not limited to"（包含但不限于此）[3]。论文给出的示例美学剖面包括：Charades 为 Fellowship、Expression、Challenge；Quake 为 Challenge、Sensation、Competition、Fantasy；The Sims 为 Discovery、Fantasy、Expression、Narrative；Final Fantasy 为 Fantasy、Narrative、Expression、Discovery、Challenge、Submission[1]。值得注意的是，论文在 Quake 的吸引力中列出了"competition"，尽管 competition 并不属于八类美学之一[3]。

### 4.2 为什么 MDA 是描述性的而非规定性的

第一重证据来自论文的自我定位。作者写道 MDA 的分类法"helps us describe games"（帮助我们描述游戏），并解释之所以需要这套词汇，是因为"the vocabulary we use is relatively limited"（我们使用的词汇相对有限）[3]。第二重证据是论文对生成能力的明确否认："there is no Grand Unified Theory of games or formula that details the combination and proportion of elements that will result in 'fun'"（不存在游戏的统一大理论，也不存在说明元素组合与比例将产生"趣味"的公式）[3]。第三重证据是论文的示范内容本身：它演示的是如何描述与调优 Monopoly（用 D6 概率模型、正反馈回路、补贴／税收修正）以及三种不同美学目标下的 tag-based AI 变体，而不是一条完整的设计流水线[3]。结论部分的原话是："MDA supports a formal, iterative approach to design and tuning"，让设计师能够"reason explicitly about particular design goals"并"control for undesired outcomes, and tune for desired behavior"[3]——这是关于推理与调优的主张，不是关于确定性程序的主张。

被承认的弱点还包括：八类美学既没有推导也没有测量；缺少流程步骤、交付物与验证方法；覆盖面过广以致细节被遮蔽；"aesthetics"一词常被误读为视觉风格；其偏重机制的取向被批评为不适合 gamification 或体验导向的设计[3]。后续讨论（如 Game Developer 上的《Revisiting the MDA Framework》）延续了这些争议[3]。此外，MDA 论文把 Barwood & Falstein 的"More of the 400"（2002）与 Doug Church 的"Formal Abstract Design Tools"（1999）列为先行工作[3]。

Almeida & da Silva 2013 从工具谱系的角度把 MDA 归为 LeBlanc、Hunicke & Zubek 在 AAAI-04 Workshop（2004）提出的"三层互相关联组件"框架，与 FADT、Game Design Patterns 并列在"设计词汇表"家族中[4]。这一定位再次印证：MDA 首先是一套说话的方式。

### 4.3 同类分析框架与本体

Lankoski 与 Holopainen（2017，ETC Press，第一章 pp.1–24）把 Salen & Zimmerman 的《Rules of Play》（2003, MIT Press）、Hunicke/LeBlanc/Zubek 的 MDA（2004）以及 Elias/Garfield/Gutschera 的《Characteristics of Games》（2012）一并归为"理论驱动的描述性进路"[5]。同一章还点名了 Zagal、Mateas、Fernández-Vara、Hochhalter & Lichti（2005）的 Game Ontology Project，它建立在 Lakoff（1987）的原型理论之上[5]；以及 Sweetser & Wyeth 的 GameFlow 模型（2005, Computers in Entertainment 3(3)），这是一个基于 Csikszentmihalyi（1990）心流理论的启发式评估模型[5]。Pérez Domínguez（DiGRA 2021）则把 Lindley（2003）的"金字塔形游戏分类分析工具"与 Zagal et al.（2005）的"games ontology"列为学界流行的分析性贡献[6]。其他被 Lankoski & Holopainen 记录的相邻工作包括：Greg Costikyan 的随笔"I have no words & I must design"（1994, Interactive Fantasy No.2）作为描述语言的里程碑；Jackson & Schuessler（1981）《Game design: Volume 1: Theory & practice》作为早期借助博弈论进行桌游设计理论化的著作；Aki Järvinen 的博士论文《Games Without Frontiers: Theories and Methods for Game Studies and Design》（2008, University of Tampere）；Lankoski & Björk（2015a）的"Formal analysis of gameplay"；Klabbers（2008）把模拟游戏设计传统（《Simulation & Gaming》期刊，1970–）与其他游戏设计领域连接起来；以及严肃游戏设计框架 Gunter, Kenny & Vick（2006）、Yusoff et al.（2009）、Annetta（2010）、Quinten, Malliet & Coninx（2017）[5]。作为对照，同一章也把 Fullerton, Swain & Hoffman 的《Game Design Workshop》（2004, Focal Press）列为基于原型、迭代与游玩测试的方法论尝试，把 Jesse Schell 的《The Art of Game Design: A Book of Lenses》（2008, Elsevier/Morgan Kaufmann）与 Richard Rouse 的《Game Design: Theory & Practice》（2001, Wordware）列为实践导向的设计理论／方法[5]。

这些框架的共同特征是：它们回答"如何系统地谈论与比较一个已完成的游戏"，而不回答"如何从零开始做出一个游戏"。GameFlow 用于评估可用性体验，Game Ontology 用于分类游戏结构要素，Lindley 的金字塔用于分层分析叙事与游戏性，MDA 用于把机制与情感反应联系起来。即便是最接近设计动作的 MDA，其自身也拒绝给出配方。这一点在设计模式阵营内部同样得到呼应：Björk 与 Holopainen 在 DiGRA 2003 / GDC 2003 的材料中就把模式与结构框架定位为"a tool, similar to a pen"（一种类似钢笔的工具），而不是唯一被规定的方法[7]。因此，分析框架与标记工具一样，属于核心方法论之外的补充性支撑。
