## 3. 补充性方法（二）：标记语言与工具

如果说书籍传递的是"想问题的方式"，那么标记语言（notations）与工具（tools）试图提供的是"记录与推演问题的介质"。截至 2021 年中期，这一族系发展出了多种方案，但它们的共同特征是：每一种都只覆盖设计空间的某个切片，且几乎没有一种经过系统的效果评估——这正是 Katharine Neil 在 2012 年发出的核心批评[1]。

### 3.1 Machinations：资源流经济建模的代表

Machinations 是由 Joris Dormans 开发、并与 Ernest Adams 一起在《Game Mechanics: Advanced Game Design》（New Riders/Peachpit, 2012）中向公众呈现的可视化建模与模拟环境[2][3]。它的理论根基来自 Dormans 的博士论文《Engineering Emergence: Approaches and Systems for Game Design》（阿姆斯特丹大学/CITC-U；2010 年有仓库版本，2012 年完成正式提交），其核心主张是：游戏最好被理解为资源的产生、分配与消耗机器，设计师可以在实现之前显式建模这些流动，从而"工程化"有趣的涌现行为[2]。Neil 的综述准确描述了它的血统：Machinations 是对 Rollings 资源流模型（Rollings & Adams 2003）的扩展，是一个"受 Petri 网启发的实时建模与仿真环境"[1]。

Machinations 的记号词汇表包括：**pools**（资源存储）、**sources**（外部流入）、**drains**（移除汇）、**converters**（转换资源/对流动施加算术）、**inverters**（翻转流动符号或方向）、**counters**、代表玩家或 AI 输入的 actor 节点，以及阈值/门条件，全部由带方向的资源流箭头连接[2]。关键在于这些图是**可执行的**：它们逐步模拟资源流动，使设计师能在写代码之前观察反馈回路、振荡与死锁[2]。在《Game Mechanics》中，Adams 与 Dormans 用它演示了对 Pac-Man 的建模（p.98）、游戏中的反馈结构（p.113）以及"随机性 vs 涌现"（p.126）等主题，并建立了 Machinations Design Pattern Language（p.151）[3]。GDC 上的"Machinations Workshop: Exploring Systems Through Play"记录了从业者在真实会议环境中通过把玩系统图来学习该方法的过程[4]。

但 Machinations 有多重根本限制。第一是**范围限制**：它只对系统性的资源流动动力学建模，对叙事、角色、美学、情感、关卡、UI 与实时手感没有任何表示能力；它也没有显式的玩家技能或动机模型——这与 Dan Cook 的 skill atoms 形成对照[2][3]。驱动整个框架的理论愿景是一句假设而非证明："游戏性最终由有形、无形与抽象资源在游戏系统中的流动决定"，因此技能、意义与情感都必须被强行纳入节点与流动的表述[3]。第二是**学习曲线**：Dormans 自己明言"the Machinations framework is a lot to take in at once"，承认大量相互关联的概念造成了陡峭的上手门槛[2]。第三是**运行时依赖**：2012 年随书发布的工具依赖浏览器中的 Adobe Flash，Flash 终止支持后该版本停止工作；machinations.io 是后来的独立 Web 重写版——一套被广泛引用的工具链出现了 Legacy 断层，课堂与工作室的连续性受到直接影响[2][3]。结论只能如证据所示：Machinations 是规定性的，但仅对机制/经济这一切片成立，无法构成统一的端到端设计方法[2]。

### 3.2 Skill Atoms：把"学习循环"形式化

Daniel Cook（Danc）的《The Chemistry of Game Design》最初于 2007 年发表在 Gamasutra，基于他 2006 年 10 月 24 日在 Lostgarden 的博文《What Are Game Mechanics?》，并于 2021 年 3 月 13 日由作者本人重发修订版[5]。Cook 的基本单位是"**interaction loop**"——一个自包含的原子反馈回路，通俗名称即"**skill atom**（技能原子）"[5]。原始文本给出**五个要素：Decision（决策）、Action（动作）、Simulation（模拟）、Feedback（反馈）、Modeling（建模）**——广为流传的四段式简写（action、simulation、feedback、model）恰恰漏掉了 Decision[5]。

技能原子链接成"**skill chain**"，Cook 明确定义其为"a directed graph of atoms"（原子的有向图），再聚合为描述整款游戏的网络；文献中也宽松地使用"skill tree"一词[5]。层级结构是：玩家既有技能 → 技能原子（交互回路）→ 技能链 → 全游戏网络 → 类型[5]。Cook 枚举了链中原子的**五种状态：mastered（已精通）、partially mastered（部分精通）、unexercised（未练习）、active（又称 the Grind）、burned out（倦怠）**[5]。其中"burnout"定义为掌握了某技能却找不到有趣的用武之地；Cook 区分早期阶段的 burnout（切断整条分支）与后期阶段的 burnout（使上游活跃技能贬值或萎缩）[5]。他还引入"**arcs**"概念：一类唤起性刺激原子，"永远不会产生有用的游戏内技能"，是 Cook 用来表示故事、场景与意象的装置——玩家在它们身上会迅速 burnout[5]。

Cook 声称技能链是"a general notation that can be used to model pretty much any game imaginable"，并列举创建技能链的六项产出，包括识别所需既有技能、必须习得的技能、反馈需求、愉悦点，以及 burnout 发生的地点与时机[5]。但他同时承认文章只覆盖了"最基础的运作方面"，称模型为待改进的"foundational starting point"，目标是走向游戏设计的"basic atomic theory"[5]。有据可查的批评包括：Majewski 指出"skill atom"缺乏化学原子那样的清晰不可分性——Tetris 的"Rotating"与"Faster slot recognition"被标为同类物；Horn、Cooper 与 Deterding 等人（CHI PLAY 2017）描述技能链为"技能原子或核心回路的有向图……除了名字不同之外完全对应学习层次结构"，并且需要借助认知任务分析才能把技能从玩家行为中提炼出来[5]。已发表的示例集中于简单单人动作/解谜游戏（Super Mario Bros.、Tetris、Pac-Man），模型以单个玩家的技能获取为中心，不涉及生产流程、团队协作、经济、多人或商业问题[5]。

### 3.3 Koster 的游戏语法与 game atoms

Raph Koster 的工作占据第三个切片。他在《A Theory of Fun for Game Design》（2004/2005）与"A Grammar of Gameplay"中提出的 **game grammar / game atoms** 把游戏定义为待内化的模式系统、把游玩定义为玩家直至无聊为止的模式学习过程[1][6]。Project Horseshoe 2008 的分组报告《Multiplayer Game Atoms》（Blinn、Bura、Fortugno、Brodie、Cook 与 Jimenez）随后把原子概念扩展到多人情境[1]。Koster 在 GDC 上关于游戏语法的演讲曾被 Dormans 记录为"把听众劈成两半"的事件——这是设计形式化遭遇行业抵制的标志性个案[7]。与 skill atoms 一样，游戏语法长于解释既有游戏"为什么好玩"，短于生成新设计。

### 3.4 借自软件工程的形式记号：UML、Petri 网与游戏图解

研究社区还直接把软件工程的形式方法引入游戏建模。Natkin 与 Vega（2004）的《A petri net model for computer games analysis》把 Petri 网用于游戏分析；Araújo 与 Roque（DiGRA 2009）的《Modeling Games with Petri Nets》延续这条路线；Stephane Bura（2006）提出 Game Diagrams / A Game Grammar；Reyno 与 Cubel（2009）开发了面向游戏设计的图形记号系统；Miguel Sicart 则在《Defining Game Mechanics》（Game Studies 8(2), 2008）及后来《Game Studies—Against Procedurality》（2011）中对机制形式化既贡献又反思[1]。Almeida 与 da Silva 2013 的系统综述把这些努力归入四个族系——设计词汇、良好设计原则集合、可复用设计概念库、以及通过可视化建模实现的游戏设计视觉语言——并确认 UML 类记号与 Petri 网都在视觉语言族系之列[8]。Petri 网为状态机与并发过程提供了可分析的数学语义，但这类方法继承了 Church 1999 年指出的表达力问题：它们精确描述机器内部发生了什么，却不描述玩家感受到什么[9]；Dormans 也承认，此类正式模型"要么对设计师与研究者的多元群体而言过于数学化，要么没有被足够细致地探索或呈现"[1]。

### 3.5 Ludocore、Sketch-It-Up 与 GDD：工具的兴衰与"纸与文本"的 Persistence

Neil 2012 列举的三个具体软件工具中，除 Machinations 外还包括 **Ludocore**（Smith, Nelson & Mateas, 2010）——源自 Nelson 与 Mateas 的 FDG 2009 论文《A requirements analysis for videogame design support tools》的研究原型[1]——以及 **Sketch-It-Up**（Karakaya 等，ICEC 2009，卡内基梅隆大学）——一个辅助草拟游戏设计图的实验工具；更早还有 Agustin 等人 DIMEA 2007 的 game sketching 工作[1]。两者都停留在研究原型阶段，未进入主流实践。与之形成对照的是行业最普遍的"方法"其实是一份文档：**Game Design Document（GDD）**。Almeida 与 da Silva 确认 GDD 是"设计师产出的主要制品"、"被许多人视为一种生产方法"（引 Kreimeier 2003），其目标是把设计师的愿景传达给开发团队[8]；Kreimeier 更早就称它为"可能是最早的定义游戏设计方法的尝试"[1][8]。然而该综述的核心发现恰恰是反面："为改善对游戏设计的支持所做的工作很少"；设计师"仍然主要使用该领域早期就有的同一批工具：文本与纸张"；研究者与从业者都把标准工具的缺乏视为重要问题、视为设计工具与方法演进的障碍；当前设计过程"可以概括为设计、文档、原型三步"[8]。综述还点名了两项孤例：Kuittinen 的硕士论文《Computer-Aided Game Design》（于韦斯屈莱大学，2008 年 1 月 19 日）是唯一把概念集合与可视化建模语言整合起来的工作；而 Fabricatore、Nussbaum 与 Rosas 的 playability 模型（Human-Computer Interaction 17:4, 311–368, 2002）、Burkart 的结构化词汇工作（2005）、Zagal 等人的 Game Ontology（DiGRA 2005）与 Lindley 的游戏分类学（2003）则分属其他族系[8]。

### 3.6 评估缺位：这个族系的总病根

真正把这一族系的困境点破的是 Neil 的评估批评。她的论文标题就是号召——"Time to evaluate"——而她在文中给出的判断是："**我们不使用工具来支持我们的设计过程**……十多年来，设计师与研究者一直在倡导开发和运用概念层面与具体层面的工具。为此，正式与半正式的游戏设计模型被提出，最近研究社区还开发了实验性的软件工具。**然而迄今为止，这些工具或模型没有一个被游戏设计社区的主流实践所采纳**"[1]。她列举的八项形式化/分类学/图形记号工作正是上文逐一考察的那些——Björk and Holopainen 2005、Koster 2005、Araújo and Roque 2009、Natkin and Vega 2004、Bura 2006、Sicart 2008、Reyno and Cubel 2009、Cook 2007[1]。她指出的问题不是单个工具的缺陷，而是整个领域的做法：设计工具被不断建造出来，却从不被系统评估——没有任何既定方法学能够回答"用了这个工具，设计结果是否更好"[1]。她还引用有影响力的设计师 Jesse Schell（2008:145）对形式化与抽象在设计中是否有用的怀疑[1]；引用 Grünvogel 早在 2005 年《Game Studies》第 5 卷第 1 期《Formal models and game design》中的话："只有极少数尝试通过运用形式方法来支持这一过程"[1]；并把 Matt LeBlanc 1999 年在 GDC 的《Formal Design Tools: Feedback Systems and the Dramatic Structure of Competition》与 Church 的 FADT 并列为形式设计工具的先声[1]。

综合来看，标记语言与工具在每个覆盖到的切片上都做出了真实成绩——经济可以仿真了[2]，学习循环可以画图了[5]，状态机可以数学分析了[1]——但没有任何一种扩展到端到端的设计方法，也没有任何证据表明它们整体上改善了设计产出。工具族系的碎片化本身也被记录在案：Microsoft Visio 的数据流图曾被人挪用于游戏设计草图，恰说明领域连自己的标准绘图介质都尚未形成[8]。填补"局部记号"与"完整方法"之间空白的 attempts，集中体现在下一个主题：分析框架与游戏设计模式。

---

**References for this chapter**

[1] Katharine Neil, "Game design tools: Time to evaluate", Proceedings of DiGRA Nordic 2012 — https://dl.digra.org/index.php/dl/article/download/606/606  
[2] Joris Dormans, *Engineering Emergence: Approaches and Systems for Game Design* (PhD, University of Amsterdam/CITC-U, 2010/2012); Machinations notation & limitations — https://jorisdm.github.io/files/Dormans-Thesis-online-version.pdf ; https://machinations.io/  
[3] Ernest Adams & Joris Dormans, *Game Mechanics: Advanced Game Design*, New Riders/Peachpit, 2012, ISBN 978-0-321-82027-3 — https://ptgmedia.pearsoncmg.com/images/9780321820273/samplepages/0321820274.pdf  
[4] "The Machinations Workshop: Exploring Systems Through Play", GDC — https://www.gamedeveloper.com/design/the-machinations-workshop-exploring-systems-through-play-  
[5] Daniel Cook, "The Chemistry of Game Design", Gamasutra 2007; Lostgarden repost 2021-03-13 — https://lostgarden.com/2021-03-13/the-chemistry-of-game-design-2 ; Horn/Cooper/Deterding et al., CHI PLAY 2017  
[6] Raph Koster, *A Theory of Fun for Game Design* (2004/2005); Blinn, Bura, Fortugno, Brodie, Cook & Jimenez, "Group Report: Multiplayer Game Atoms", Project Horseshoe 2008  
[7] Koster's GDC game-grammar talk reception (via Dormans 2013)  
[8] Orita Almeida & da Silva, "Requirements for game design tools: A Systematic Survey", SBGames 2013, pp. 277–284 — https://www.sbgames.org/sbgames2013/proceedings/artedesign/33-dt-paper.pdf  
[9] Doug Church, "Formal Abstract Design Tools", Gamasutra, July 1999 — https://www.gamasutra.com/view/feature/3094/formal_abstract_design_tools.php  