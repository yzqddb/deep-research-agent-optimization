## 3. 补充性方法之二：标记语言与设计工具

如果说书籍传递的是概念与经验，那么标记语言（notations）与工具（tools）试图解决的是"如何把设计画出来、算出来"的问题。Almeida 与 da Silva 在 SBGames 2013 的系统综述中把这类努力分为四个家族：design vocabularies（设计词汇表）、collections of good design principles（良好设计原则集）、libraries of reusable design concepts（可复用设计概念库）以及 visual languages for game design through visual modeling（通过可视化建模的游戏设计视觉语言）[1]。他们指出设计师"仍然主要使用该领域早期就存在的同一种工具：文本和纸张"，而研究者与从业者都把"缺乏标准工具"视为一个重要问题、视为设计工具与方法演进的障碍[1]。本章重点介绍两项最常被引用的成果——Machinations 与 skill atoms——并概览其他尝试。

### 3.1 Machinations：资源流的可视化与可执行模拟

Machinations 由 Joris Dormans 创建，并与 Ernest Adams 一起在《Game Mechanics: Advanced Game Design》（New Riders/Peachpit, 2012）中公之于众[2][3]。它源自 Dormans 在阿姆斯特丹大学／CITC-U 的博士研究，学位论文《Engineering Emergence: Approaches and Systems for Game Design》正式提交并完成于 2012 年（更早的仓库版本标注为 2010 年）[2][4]。该工作的核心主张是：游戏最好被理解为资源生产、分配与消费的机器，设计者可以通过在实现之前显式建模这些流动来工程化地制造有趣的涌现行为[2]。Lankoski 与 Holopainen 2017 年的综述把 Machinations 归入"基于模拟的游戏系统微调"路线，并同时给出其网址 machinations.io[5]。

**符号词汇。**一张 Machinations 图由少量节点类型加箭头构成：pools（资源存储）、sources（外部流入）、drains（移除汇）、converters（转换资源／对流量施加算术运算）、inverters（翻转流量的符号或方向）、counters，以及代表玩家或 AI 输入的 actor 节点，再加上 threshold/gate（阈值／门控）条件；节点之间以有向的资源流箭头连接[2][6]。

**可执行性。**Machinations 图是可执行的：它们逐步模拟资源流动，使设计者能在写代码之前观察反馈回路、振荡与死锁[2]。Adams 与 Dormans 强调这让设计者可以在几秒内运行 1000 次模拟来检验内部经济是否平衡，而不必编写代码或使用电子表格[3]。Neil 则指出 Machinations 是对 Rollings 资源流模型（Rollings & Adams, 2003）的扩展，是一个"受 Petri 网启发的实时建模与模拟环境"[6]。

**局限。**Dormans 本人明确表示"the Machinations framework is a lot to take in at once"，承认由于大量相互关联的概念导致学习曲线陡峭[2]。范围上，Machinations 只建模系统性的资源流动力学；它对叙事、角色、美学、情感、关卡、UI 与实时手感没有任何表示手段[2]。与 Dan Cook 的 skill atoms 不同，Machinations 也没有显式的玩家技能或动机模型[2]。工具可持续性方面，随书发布的 2012 年版工具依赖 Adobe Flash，在 Flash 生命周期结束后即无法运行；今天的 machinations.io 是后来的独立 Web 重写版本[2][3]。最后，Neil（DiGRA Nordic 2012）指出包括 Machinations 在内的游戏设计工具缺乏对其设计有效性的系统评估[2][6]。因此，Machinations 只对机制／经济这一个切片具有规定性，不可能构成统一的端到端设计方法[2]。

### 3.2 Daniel Cook 的 skill atoms / interaction loops

《The Chemistry of Game Design》是 Daniel Cook（Danc）的文章，最初发表于 Gamasutra.com 的 2007 年（官方页面日期 2007-08-09），基于他 2006 年 10 月 24 日在 Lostgarden 发布的《What Are Game Mechanics?》；Cook 于 2021 年 3 月 13 日在 Lostgarden 重新发布了略有修订的版本[7][8]。

Cook 的基本单位是"interaction loop"，他称之为"一个自包含的原子级反馈回路（a self contained atomic feedback loop）"，通俗名称是"skill atom"[7]。原始文本中该回路由**五个**要素构成：Decision（决策）、Action（行动）、Simulation（模拟）、Feedback（反馈）与 Modeling（建模）；广为流传的四要素简写（action、simulation、feedback、model）遗漏了 Decision[7]。这些原子被串成"skill chain"，Cook 明确定义它为"一张原子的有向图"，多条链聚合为描述整个游戏的网络；文献中也 loosely 使用"skill tree"一说[7]。层级结构为：玩家的 pre-existing skills → skill atom（interaction loop）→ skill chain → 完整游戏网络 → genre[7]。

Cook 列举了 skill chain 中原子的五种状态：mastered（已掌握）、partially mastered（部分掌握）、unexercised（未被行使）、active（又称 the Grind，即刷）与 burned out（燃尽）[7]。他把"burnout"定义为掌握了某项技能却找不到有趣的用途，并区分早期阶段的 burnout（会切断整个分支）与后期阶段的 burnout（使上游活跃技能贬值或萎缩）[7]。此外，"arcs"是一类唤起性刺激的原子，Cook 说它们"永远不会产生有用的游戏内技能"，是他用来表示故事、设定与意象的手段，玩家会对它们"迅速燃尽"[7]。

Cook 声称 skill chain 是"一种通用记号，可以用来建模几乎任何可以想象的游戏"，并列出构建它的六项产出，其中包括识别所需的先验技能、所需技能、反馈需求、愉悦点，以及燃尽在何处、何时发生[7]。但他同时承认这篇文章只涵盖了"它们运作方式的最基本方面（only the most basics aspects）"，并称该模型是需要改进的"foundational starting point"，目标是通向游戏设计的"basic atomic theory"[7]。他有意把文章定位为"化学"而非"炼金术"，即强调可预测性与意图性[7]。

批评方面：Majewski 认为"skill atom"并不具备化学原子那种清晰的不可分性——例如俄罗斯方块中"旋转"与"更快的槽位识别"被标为同一类东西[7]。Horn、Cooper 与 Deterding 等人在 CHI PLAY 2017 中描述 skill chains 为"原子的或有向图的 core loops……除了名字之外完全对应学习层级"，并且需要借助认知任务分析（cognitive task analysis）才能把它操作化[7]。已发表的示例集中于简单的单人动作／解谜作品（Super Mario Bros.、Tetris、Pac-Man），模型关注单个玩家的技能获取，而非生产流程、团队协作、经济、多人或商业问题[7]。

### 3.3 其他标记、模型与工具

Katharine Neil 在 DiGRA Nordic 2012 的《Game design tools: Time to evaluate》中给出了这一家族最整齐的清单。形式模型／分类法／图形标记一侧包括八项工作：Björk and Holopainen 2005（Patterns in Game Design）、Koster 2005（A Grammar of Gameplay / game grammar 与 A Theory of Fun for Game Design 中的 game atoms）、Araújo and Roque 2009（Modeling Games with Petri Nets）、Natkin and Vega 2004（A petri net model for computer games analysis）、Bura 2006（Game Diagrams / A Game Grammar）、Sicart 2008（Defining Game Mechanics，Game Studies 8(2)）、Reyno and Cubel 2009 的图形标记系统，以及 Cook 2007（The Chemistry of Game Design）[6]。软件工具一侧则点名三个：Machinations（Dormans 2009a）、Ludocore（Smith, Nelson, and Mateas 2010）与 Sketch-It-Up（Karakaya et al. 2009，卡内基梅隆大学，ICEC 2009）[6]。Neil 的作者关键词直接命名了这些制品："Game design, design tools, ludocore, machinations, game atoms, game diagramming"[6]。她还列出了相关的邻近工作，如 Project Horseshoe 2008 的"Group Report: Multiplayer Game Atoms"（Blinn, Bura, Fortugno, Brodie, Cook & Jimenez）、Dormans 2011 的 Simulating Mechanics to Study Emergence in Games、Nelson & Mateas 在 FDG 2009 的设计支持工具需求分析、Agustin 等人 DIMEA 2007 的 game sketching、Grünvogel 2005 的 Formal models and game design，以及实践中常用的 GDD 与 Microsoft Visio 数据流图[6]。Matt LeBlanc 1999 年在 GDC 的《Formal Design Tools: Feedback Systems and the Dramatic Structure of Competition》也与 Church 的 FADT 并列被点名为形式设计工具的干预[6]。

Almeida & da Silva 2013 的补充视角同样重要[1]：他们把 GDD 认定为设计师的主要产物与"生产方法"（引 Kreimeier 2003）；把 Doug Church 1999 年 7 月发表于 Gamasutra 的 FADT 认定为设计词汇表的里程碑；把 Björk、Lundgren & Holopainen（DiGRA 2003）的 Game Design Patterns 项目（GDP）认定为受 Gamma/Helm/Johnson/Vlissides《Design Patterns》（Addison-Wesley, 1994）启发但刻意不使用"problem-solution"配对的系统，并记录其模式模板有七个字段（name、definition、usage examples、application instructions、narrative aspects、consequences of use、relationships with other patterns），且截至 2013 年 3 月 13 日 GDP wiki 上有"almost one hundred patterns"（约一百个模式）[1]；他们把 LeBlanc、Hunicke & Zubek 在 AAAI-04 Workshop（2004）提出的 MDA 列为三层互相关联组件的框架；把 Falstein & Barwood 的《More of the 400: Discovering Design Rules》（GDC 2002）列为设计规则集；把 Fabricatore、Nussbaum & Rosas 的 playability 模型（Human-Computer Interaction 17:4, 311-368, 2002）与 Burkart 的结构化词汇／lexicon 工作（International Digital Media and Arts Association Journal 2(1), 18-24, 2005）纳入同一谱系；把 Zagal et al. 的 Game Ontology（DiGRA 2005）与 Lindley 的 Game Taxonomies（2003）列为本体／分类法；并指出 Kuittinen 的硕士论文《Computer-Aided Game Design》（University of Jyväskylä, 2008 年 1 月 19 日）是唯一一个把概念集合与可视化建模语言整合起来的工作[1]。该综述还提出了一份 14 项的游戏设计工具需求清单[1]。

### 3.4 小结：局部覆盖而非统一体系

下表概括各标记／工具的关注面与局限：

| 名称 | 关注面 | 主要局限 |
|---|---|---|
| Machinations（Dormans, 2009–2012） | 内部经济、资源流、反馈环与涌现的可执行模拟 | 不覆盖叙事／美学／动机；学习曲线陡；原 Flash 工具失效；缺有效性评估 |
| Skill atoms / interaction loops（Cook, 2007） | 单玩家技能学习与原子反馈回路 | 作者自称仅最基本方面；"原子"划分不够清晰；不涉团队与生产 |
| Game atoms / game grammar（Koster 2005; Bura 2006） | 玩法元素的语法化拆解与图形表示 | 偏理论抽象，未进入主流实践 |
| Petri nets（Natkin & Vega 2004; Araújo & Roque 2009） | 事件与状态的形式化建模 | 过于数学化，设计师群体难以采用 |
| Ludocore（Smith, Nelson & Mateas 2010）；Sketch-It-Up（Karakaya et al. 2009） | 实验性软件工具／草图式原型 | 研究原型性质，未见广泛采纳 |
| GDD / Visio 数据流图 | 沟通设计愿景的事实标准载体 | 是交付物而非方法，无形式语义 |

三者的共同点是：每一种都精确地照亮了设计问题的一个局部，却没有一种能够贯通从目标体验到具体机制、再到验证与交接的完整链条。Neil 的判断因此成立——"这些工具或模型没有一个被游戏设计社区的主流实践所采纳"[6]。
