# 游戏设计方法论的现状：补充性方法与核心方法的调研（截至2021年中期）

> **执行摘要**：本报告基于2021年中期以前发表的原始文献与系统性综述，考察游戏设计方法论的整体图景。报告首先厘清 Game Design 与 Game Development 的概念区分，指出该领域长期缺乏统一、公认的核心方法；其次依次评估三类补充性方法——书籍、标记语言/工具与分析框架——的贡献与结构性局限；随后重点分析最接近"核心方法"理想的 Game Design Patterns，梳理其理论渊源、方法主张与实际采纳情况；最后综合解释为何至今仍未形成统一方法论。核心结论是：书籍传递概念但不提供可复用流程，工具与记号覆盖设计的局部切片且缺乏系统评估，分析框架侧重事后描述而非生成设计，而模式方法虽最为系统化，却因缺少实证验证、行业惯性与形式化-创造性之间的固有张力而未能普及。

---

## 1. 方法论的困境：游戏设计与游戏开发，以及"核心方法"的空白

### 1.1 游戏设计与游戏开发的区别

在讨论"游戏设计缺乏统一方法论"之前，需要先厘清 Game Design（游戏设计）与 Game Development（游戏开发）这两个经常被混用的概念。二者的差异可以从两条轴线来理解：一条是**阶段轴**（设计属于开发流程中的哪一段），另一条是**学科轴**（设计与美术、程序、音频等并列还是包含它们）。

从阶段轴看，Bernd Kreimeier 在其 2003 年的方法综述中提出，一个"游戏设计方法"必须首先满足"与游戏设计相关"这一条件，即"适用于游戏实际的交互结构与机制，而不适用于营销、生产或管理层面的关切"[1]。这把设计明确地从更宽泛的开发管理活动中剥离出来。与之呼应，Mark Cerny 在 2002 年 GDCE 演讲中所提出的"Method"把设计定位在前置制作（pre-production）阶段——一旦玩法结构被确定，后续就进入以执行为主的量产阶段；因此"设计"是定义玩法规则与交互结构的那段创造性工作，而"开发"则是把该定义连同美术、代码、音频、关卡、测试、发行一起实现的完整工程过程[1]。

从学科轴看，Doug Church 在 1999 年《Formal Abstract Design Tools》中对现代计算机游戏的构成给出了经典表述："它把技术基底与对玩家体验的愿景融合在一起。所有涉及的学科（design、art、audio、levels、code 等等）协同工作以实现这种综合"[2]。也就是说，游戏开发是涵盖设计在内的全部学科的总称，而游戏设计只是其中一个专门学科——尽管是一个地位特殊的学科。Church 强调："设计是计算机游戏创作中最不被理解的方面。它把愿景变为现实，把美术、代码、关卡和声音组合成玩家每分钟实际体验到的东西。再聪明的代码、再美的画面、再出色的关卡，如果从未被玩家遇到也毫无用处。设计任务决定玩家的目标与节奏。**The design is the game; without it you would have a CD full of data, but no experience.**"[2]

这个区分之所以重要，是因为两类活动的演进速度完全不同。Church 指出，行业里其他领域的演进一目了然："我们游玩的机器强大得多，屏幕分辨率更高、色彩更多，绘画与建模工具更复杂，音频处理更快，声卡能力更强……游戏赖以站立的技术基底（游戏代码与内容创作工具）在不断演进"[2]。技术制品天然可移植——"一个纹理映射器或动作捕捉系统很容易被封装"[2]——但设计不同，"设计很难直接在屏幕上指出来"，因此其演进路径常常停滞[2]。他的结论是：设计演进"远远落后于整体游戏技术的演进"[2]。这正是本报告讨论的核心问题所在：**开发层面的知识（工具链、引擎、管线）持续累积并快速扩散，而设计层面的知识却难以沉淀、难以跨项目复用。**

### 1.2 症结：共同设计语言的缺失

Church 对原因的诊断极为直接："**设计演进的首要抑制因素，是缺乏一种共同的设计词汇（common design vocabulary）**"[2]。他做了跨行业对比：运动员懂自己项目和体能训练的术语，工程师懂本行业的技术行话，医生懂身体部位的拉丁名称；"相比之下，游戏设计师只能讨论'fun'或'not fun'，而且分析往往到此为止"[2]。判断一款游戏好不好玩只是理解的起点，但作为设计师，工作要求我们必须走得更深[2]。

这一诊断并非始于 Church。Greg Costikyan 早在 1994 年就发表了著名文章 **"I Have No Words & I Must Design"**（刊于 *Interactive Fantasy* 第 2 期），直面游戏设计师缺少一套可以讨论与描述游戏设计的语言这一问题，并通过追问"什么是游戏""什么构成好游戏"来寻找那些真正可设计的方面[3][2]。按二手文献（Zammitto 2008 以及 Lankoski 与 Holopainen 2017 的梳理），Costikyan 的这篇论文比 Church 的 FADT 早了五年，是这条"描述语言"脉络上的里程碑[3][2]。Ernest Adams 在 1998 年 Gamasutra 发表的"A Symmetry Lesson"中也提出了对共享词汇的早期呼吁[1]。

缺乏共同语言的直接后果是知识的碎片化与语境绑定。Church 写道："今天的设计词汇基本上是针对单个游戏或单个类型的。你可以谈论各个种族单位成本的平衡，或者单位数量与威力之间的取舍。但我们很难举出多少例子，说明实时战略（RTS）游戏中的创新如何帮助角色扮演游戏（RPG）变得更好。事实上，我们可能连哪些东西可以被共享都难以描述"[2]。在同一类型内部（更不用说在具体设计团队内部），某些设计线索确实演进显著；但一旦跨越类型边界，经验就无法用可传递的语言表达[2]。他还提醒，任何我们要发展的语言都必须承认行业的广度——多平台、多类型、多受众——并触及看似迥异的类型与产品之下那些共同要素[2]。

### 1.3 为什么说是"困境"或"空白"：三条独立证据链

**第一条证据链：形式化努力很多，但没有一个成为主流实践。** Katharine Neil 在 DiGRA Nordic 2012 论文《Game design tools: Time to evaluate》中的核心论断是："**我们不使用工具来支持我们的设计过程**……十多年来，设计师与研究者一直在倡导开发和运用概念层面与具体层面的工具。为此，正式与半正式的游戏设计模型被提出，最近研究社区还开发了实验性的软件工具。然而迄今为止，这些工具或模型没有一个被游戏设计社区的主流实践所采纳"[4]。她列举了八项形式化/分类学/图形记号工作——Björk and Holopainen 2005、Koster 2005、Araújo and Roque 2009、Natkin and Vega 2004、Bura 2006、Sicart 2008、Reyno and Cubel 2009、Cook 2007——以及三个具体软件工具：Machinations（Dormans 2009a）、Ludocore（Smith, Nelson and Mateas 2010）与 Sketch-It-Up（Karakaya et al. 2009）[4]。她还引用 Dormans（2009b）的说法，指出这些正式模型"要么对游戏设计师与研究者的多元群体而言过于数学化，要么没有被足够细致地探索或呈现"[4]；并引用 influential 设计师 Jesse Schell（2008:145）对形式化与抽象在设计中是否有用的怀疑[4]。Grünvogel 早在 2005 年《Game Studies》第 5 卷第 1 期的《Formal models and game design》中就写道："只有极少数尝试通过运用形式方法来支持这一过程"[4]。

**第二条证据链：系统性调查一致地把现状描述为"标准工具缺位"。** Almeida 与 da Silva 在 SBGames 2013 的系统性综述中指出："为改善对游戏设计的支持所做的工作很少"；设计师"仍然主要使用该领域早期就有的同一批工具：文本与纸张"；并且"研究者与从业者都把这种标准工具的缺乏视为一个重要问题，是设计工具与方法演进的障碍"[5]。他们把已有的努力归入四个族系——设计词汇（design vocabularies）、良好设计原则集合（collections of good design principles）、可复用设计概念库（libraries of reusable design concepts）、以及通过可视化建模实现的游戏设计视觉语言（visual languages for game design）——并认为当前的设计过程"可以概括为设计、文档、原型三步"[5]。值得注意的是，该综述把 **Game Design Document（GDD）**列为设计师产出的主要制品，并引述 Kreimeier（2003）说它"被许多人视为一种生产方法"，其目标是把设计师的愿景传达给开发团队[5]。换言之，行业最普遍的"方法"实际上是一份沟通文档，而不是可复用、可验证的设计推理体系。

**第三条证据链：学术共同体自认理论的性质尚未被弄清。** Lankoski 与 Holopainen 在 2017 年 ETC Press《Game Design Research. An introduction to theory & practice》第一章中承认："有大量的游戏设计教科书主张不同的方法与技术"，也承认"关于游戏设计方法的系统性工作在不断增长"，但同时明确指出："**这些游戏设计理论的性质、角色与建构方式在很大程度上仍未被探索**（Dormans and Holopainen, this volume）"[3]。他们把这一空白指向同书中由 Dormans 与 Holopainen 撰写的专章《Investigating Game Design Methods and Models》[3]。这一表述本身即是"方法论困境"最权威的学术确认：领域不缺方法建议，缺的是关于这些方法为何有效、如何构成的元层次研究。

Pérez Domínguez 在 DiGRA 2021《Beyond the old game design… C-K Theory》中给出的清单同样印证了这种"丰富但分散"的状态。他写道：游戏设计文献由业界人士与学者共同贡献，除奠基性教材 *Game Design Workshop*（Fullerton, 2008）与 *Rules of Play*（Salen et al., 2004）之外，学界流行的贡献包括一个叫 formal abstract design tools 的词汇表（Church, 1999）、一个金字塔形的游戏分类分析工具（Lindley, 2003）、著名的游戏动态汇编 game design patterns（Björk et al., 2004）、一个面向设计师的词汇表 games ontology（Zagal et al., 2005），以及 game atoms（Koster, 2005）、petri nets（Bura, 2006）、Machinations（Dormans, 2012）等视觉记号系统；此外还有大量以指南、建议、经验法则与轶事形式呈现的业界书籍（Barwood et al., 2006; Bates, 2004; Costikyan, 2002; Crawford, 1982; Koster, 2005; Pedersen, 2003; Perry et al., 2009; Rollins et al., 2004; Rouse, 2001）[6]。这份清单的特征很清楚：词汇表、分类工具、汇编、本体、视觉记号、经验法则——每一类都只覆盖设计问题的一个侧面。

### 1.4 空白从何而来：Kreimeier 的四条判据与六个类别

要理解"核心方法"为什么空缺，最有效的方式是采用 Kreimeier 给出的严格定义。他在 2003 年综述中（借用 Doug Church 的思路）设定了四项判据，任何候选者必须同时满足才算"游戏设计方法"[1]：

| 判据 | Kreimeier 的原文要求 |
|---|---|
| 1. 与游戏设计相关 | "适用于游戏实际的交互结构与机制，而非营销、生产或管理层面的关切" |
| 2. 具有效用（是"工具"） | "方法包含一个过程、一份一步步的配方（step-by-step recipe），其中至少部分可以通过简单的、甚至自动化的重复来应用" |
| 3. 是抽象的 | "适用于大量、推测上是无限多个游戏情境或实例" |
| 4. 是形式化的 | "具有一定程度的形式结构……通常表现为反复用来承载信息的模板结构" |

依据这四条，Kreimeier 在他的综述中精确地枚举了六个方法类别：Game Design Documents（设计文档/"Design Bible Method"）、Discourse by Anecdote（以轶事代替论证的非正式文本）、Formal Abstract Design Tools（FADT）、The 400 Project: Rules（400 项目的规则集）、Patterns（模式）、The Lexicon Approach（词汇表路径）[1][7]。他把 Game Design Document 称为"可能是最早的定义游戏设计方法的尝试"，并把 Lexicon 视为其补充[1]。换句话说，在 2003 年，经过最认真的一次清点，整个行业能拿出手的"方法"就只有这六类，而且其中两类（GDD 与轶事式文本）根本不满足他自己的抽象性与形式化判据。

Kreimeier 还创造了"**Discourse by Anecdote**"这个批评标签，用来指称那些以虚构对话、个人经历与访谈堆叠而成的非正式设计文本——他点名 Andrew Rollings 与 Dave Morris 的《Game Architecture and Design》使用虚构对话，Richard Rouse 的《Game Design: Theory & Practice》依赖访谈[1]。这类文本的价值在于传递直觉，但它们不提供可复用的形式结构，因而无法承担"核心方法"的角色。

更重要的是，Kreimeier 在文末留下一串未解的"Open Questions"，本身就证明当时不存在统一的核心理论体系。这些问题包括：模式格式是否适合用于教学？规则可以是观察性的吗？如何在以问题为导向的表示中处理目的？trumping 能否捕获范围或目的？规则可以有条件性吗？设计洞见能否从第一原理推导出来？正确的抽象层级是什么、如何维持？我们是否需要一个识别构件的方法？是否需要统一设计文档那种自上而下的路径？当规则数量变大时 trumping 的扩展性如何？模式真的能容纳详细描述吗？[1] 他还明确提出知识表示应当"**必要时抽象，但不过度抽象（as abstract as necessary, but not more abstract）**"，并把这条原则作为对整个领域形式化工作的评判尺度[1]。

最后，Kreimeier 对 FADT 的评价揭示了"词汇"与"方法"之间那道关键的鸿沟。他写道："由于没有清楚区分'词汇'与'方法'这两个概念，Church 似乎把自己限制在了定义（definition）而非配方（recipe）上……'工具'这一工具性概念已经同时熬过了 FADT 和它的补充物'game design lexicon'。定义只在最抽象的意义上才是工具；为什么不瞄准配方、过程或指令呢？"[1] 他又补了一句同样适用于后面所有章节的判断："**规则、模式和 FADT 都需要定义——需要一个词汇表。没有游戏设计特有的定义，关于游戏设计的陈述就只能受限于非游戏设计特有的术语。方法不能替代共享词汇。每个模式或规则都可以定义词汇的一部分，但并非每个词汇项都是一个模式，也不都值得为其单立一条规则。**"[1]

综上，截至 2021 年年中，游戏设计领域的方法论图景可以概括为：存在大量**补充性方法**——它们各自解决设计过程的某个局部问题（经验传承、局部建模、事后分析），但不构成端到端的规定性流程；也存在少数试图建立通用设计知识体系的**核心方法**尝试，其中以"游戏设计模式"最为系统化，但未被行业广泛采纳。后文将依次展开这两类方法，并在最后一章综合解释这种格局形成的原因。

（说明：本报告的证据基础是若干份 2021 年前发表的方法综述与原始文献，包括 Kreimeier 2003、Neil 2012、Almeida & da Silva 2013、Lankoski & Holopainen 2017 与 Pérez Domínguez 2021。需要指出的是，Kreimeier 本人声明其调查"并不声称完备"[1]，而后续三份综述也都把他的清单视为不完整——这与他对自身工作的限定是一致的，而非相互矛盾。）

---

## 2. 补充性方法（一）：游戏设计书籍

游戏设计领域最丰富的知识载体是书籍。它们确实传递了大量洞见，但正如 Kreimeier 所分类的，绝大多数属于"以轶事与经验为论证方式"的实践文本，或属于理论性的分析教材；没有一本提供可复用、可验证、端到端的设计流程[1]。本节依次考察四部最具代表性的著作——Chris Crawford（1984/1997）、Salen & Zimmerman（2003）、Ernest Adams（2013）以及 Adams & Dormans（2012）——并说明每一部为什么最终只是"补充"而非"核心"。

### 2.1 Chris Crawford《The Art of Computer Game Design》：第一本，也是自认不可执行的一本

Chris Crawford 当时是 Atari 的研究部门经理，后来创办了 *The Journal of Computer Game Design* 和 Computer Game Developers Conference（即今天的 GDC）。他的 **《The Art of Computer Game Design: Reflections of a Master Game Designer》**由 Osborne/McGraw-Hill 于 1984 年出版，全书 113 页，ISBN 0-88134-117-7，被普遍认为是**第一本专门论述计算机与电子游戏理论的著作**[8]。Lankoski 与 Holopainen 在 2017 年的综述中同样把它称为"关于计算机游戏设计的第一个广为人知的出版物"[3]。1997 年，在华盛顿州立大学 Sue Peabody 教授的请求下，Crawford 授权把该书作为免费电子版发布（其原文实际写于 1982 年）；2011 年该免费下载被撤下，此后只以 Kindle 电子书形式提供[8]。

书的内容结构如下[8]：

| 章节 | 主要内容 |
|---|---|
| Ch.1 What Are Games? | 提出刻画一切游戏的四个属性：**REPRESENTATION、INTERACTION、CONFLICT、SAFETY**；主张"游戏具有树状结构，每个分叉点代表玩家做出的一个决策"；用障碍的静态性区分谜题与游戏；用"选项网络 vs 单一叙事线"区分游戏与故事 |
| Ch.2 Why Do People Play Games? | 动机清单：**Fantasy/Exploration、Proving Oneself、Social Lubrication、Exercise、Need for Acknowledgement**，继而讨论 MOTIVATION VERSUS SELECTION、Game Play、Sensory Gratification、INDIVIDUAL TASTES；确立"人类玩家才是游戏设计师正当的首要关注对象" |
| Ch.3 A Taxonomy of Computer Games | 两大类：**SKILL-AND-ACTION GAMES**（Combat、Maze、Sports、Paddle、Race、Miscellaneous）与 **STRATEGY GAMES**（Adventures、D&D Games、Wargames、Games of Chance、Educational and Children's Games、Interpersonal Games）；例子全部是 SPACE INVADERS、MISSILE COMMAND、ASTEROIDS、CENTIPEDE、TEMPEST、BATTLEZONE 等早期 1980 年代标题；著名判断包括"迷宫游戏封装了分支结构这一所有游戏的基本侧面"，以及"冒险游戏更接近谜题而非游戏" |
| Ch.4 The Computer as Game Technology | GAME TECHNOLOGIES、COMPUTERS，以及六条设计准则：**GO WITH THE GRAIN、DON'T TRANSPLANT、DESIGN AROUND THE I/O、KEEP IT CLEAN、STORE LESS AND PROCESS MORE、MAINTAIN UNITY OF DESIGN EFFORT** |
| Ch.5 The Game Design Sequence | 全书的规定性核心，阶段依次为：**CHOOSE A GOAL AND A TOPIC → RESEARCH AND PREPARATION → DESIGN PHASE（I/O Structure、Game Structure、Program Structure、Evaluation of the Design）→ PRE-PROGRAMMING PHASE → PROGRAMMING PHASE → PLAYTESTING PHASE → POST-MORTEM**；开篇即言"游戏设计主要是一个艺术过程，但也是一个技术过程" |
| Ch.6 Design Techniques and Ideals | 单人游戏平衡的四项技术：**vast resources、artificial smarts、limited information、pace**；对手关系（对称关系、非对称游戏、Triangularity、Actors and Indirect Relationships）；SMOOTH LEARNING CURVES；THE ILLUSION OF WINNABILITY；归因原则——玩家必须相信失败"源于他自己可纠正的错误"（"当玩家跌倒时，他应该轻拍自己说：'那是个愚蠢的失误！'"） |
| Ch.7 及案例章 | The Future of Computer Games（FAD OR FIXTURE?），以及 EXCALIBUR 等作者自身设计的案例研究 |

它的局限恰恰写在作者自己的话里。在 Excalibur 案例章中 Crawford 承认："在第 4 章中，我提出了一个理想化的游戏设计序列。我试图描述一种通用方法……**然而令人沮丧的事实是，我们所设想的方案的实用性，往往与我们注入其中的理想主义成反比。我从未完全按照第 4 章描述的体系设计过一款游戏。我的实际设计走过的是更崎岖的路线。**"他把该章定位为弥合"理论与实践之间鸿沟"的努力[8]。除此之外还有四点结构性限制：其一，它是一篇基于单个设计师个人经验的艺术/理论随笔，结尾明确说"你必须建立和发展你自己的 technique"，也就是有意拒绝提供可转移的操作程序[8]；其二，书中没有任何形式记号、没有模拟工具、没有团队级流程、没有可测量的判据[8][9]；其三，其分类与例子被锁死在早期 1980 年代单机/街机技术上，像"STORE LESS AND PROCESS MORE"这样的准则是为 48K 内存机器写的[8]；其四，范围仅限计算机/电子游戏，基本不涉及叙事与多人，完全没有在线经济、生产、商业模式或用户研究[8]。同时代的批评也佐证了其定位：Orson Scott Card 在 *Ahoy!* 上写道，"当业界最好的计算机游戏设计师之一写了一本关于计算机游戏设计的书，你会期待它是精彩的……而当它结果只是 fascinating 但常常浅薄、有时干脆是错误导向"时，他很失望；相比之下 *Creative Computing*（1984 年 7 月）则认为它"把计算机游戏设计揭示为一个创造过程而不仅是技术过程"[8]。

一句话总结：Crawford 的书确立了"游戏设计值得被理论化"这件事，但它本身是技艺随笔（craft essay），不是方法体系。

### 2.2 Salen & Zimmerman《Rules of Play》：最接近"统一框架"的一次尝试，但它是理论而非流程

**《Rules of Play: Game Design Fundamentals》**由 Katie Salen 与 Eric Zimmerman 合著，MIT Press 出版，精装 ISBN 9780262240451，出版日期 2003 年 9 月 25 日（eBook ISBN 9780262299930；图书馆编目常记为 2004 年剑桥麻省 imprint），全书 688 页、含 225 幅插图，精装定价 80 美元[10]。MIT Press 对它的定位是"提供一个**统一模型（a unified model）**"，并称其为"**第一次为游戏设计这一新兴学科建立坚实理论框架的全面尝试**"[10]。从雄心上看，这是最接近"统一方法论"的一部著作。

内容上，该书定义了 play、design、interactivity 三个核心概念，并把全书组织为 Core Concepts 加上三大主图式 RULES、PLAY、CULTURE[10]。它通过恰好**十八个"game design schemas"**来审视游戏，其中包括游戏作为生成系统（emergent systems）、作为不确定性系统、作为信息系统、作为控制论系统、作为博弈论系统、作为冲突系统，以及叙事性玩法、社会性玩法、文化修辞、开放文化、文化抵抗与文化环境等[10]。框架章涉及 systems、play、rules、culture、definitions、boundaries、conflict、decision-making、chance、randomness、emergence；玩法章涉及 meaningful action、engagement、immersion、flow、interactivity、narrative、games as events/tournaments/prototypes[10]。它的中心设计主张是："**成功游戏设计的目标是创造有意义的游玩（meaningful play）**"，这要求行动与结果之间的关系既可辨别（discernible）又已整合（integrated）[10]。它还区分了规则的三个层次——operational、constitutive、implicit——并给出著名的游戏定义："一个系统中，玩家在由规则界定的虚构冲突中参与，并产生可量化结果的系统"，辅以"lusory attitude"（游戏态度）概念[10]。书中还收录 Reiner Knizia 的约稿文章以及 Frank Lantz 的《Ironclad》等委托设计作品[10]。

那么为什么它仍不是"方法论"？证据给出的答案是明确的[10][9]：它自我定位为**教科书、参考书与理论指南**，而不是可操作的设计流程；那十八个 schema 是**分析视角**而非顺序步骤；它刻意拒绝给出"游戏"的唯一权威定义；600 多页的密度被评论者视为普通从业者使用的障碍；它不提供任何形式记号或模拟工具；其例子偏学术且年代较早。Lankoski 与 Holopainen 把它归类为"理论驱动"的路径——"把游戏看作信息系统、控制论系统等"[3]，与 MDA、*Characteristics of Games* 同属**描述性/分析性**一侧，而不是规定性方法一侧。简言之，《Rules of Play》提供了极高质量的"如何思考游戏"的概念装置，却没有回答"明天开工时我该按什么顺序做哪些决定"。

### 2.3 Ernest Adams《Fundamentals of Game Design》：覆盖面最广的教科书，但它是主题清单

Ernest Adams 是国际游戏开发者协会（IGDA，成立于 1994 年）的创始人之一。他的 **《Fundamentals of Game Design》**由 New Riders（Peachpit/Pearson Education 旗下 imprint）出版，第三版 ISBN 978-0-321-92967-9，576 页，Google Books 记为 2013 年 12 月 19 日；第一版曾以 **《Level Up! The Guide to Great Video Game Design》**为名于 2006 年出版[11]。Adams 本人陈述目标是"教授面向商业视频游戏的实用设计，采用一种叫做 **player-centric game design（以玩家为中心的游戏设计）**的方法"，读者对象是"本科生与初级从业者"[11]。该书已被 MIT、Georgia Tech、Cornell、UIUC、Michigan State 等二十多所院校采用[11]。

第三版共 17 章外加 Glossary、References 与 Index，章题为：Games and Video Games；Designing and Developing Games；The Major Genres；Understanding Your Player；Understanding Your Machine；Making Money from Your Game；Game Concepts；Game Worlds；Creative and Expressive Play；Character Development；Storytelling；Creating the User Experience；Gameplay；Core Mechanics；Game Balancing；General Principles of Level Design；以及面向在线/多人等后续设计议题的章节[11]。第 4 章使用 Jason VandenBerghe 的 **"Five Domains of Play"** 玩家动机理论取代了更早版本的类型学；相较第二版，第三版把原来的按类型分章（Part 2）移出为低成本电子书，并新增了三章（玩家、机器、商业模式）[11]。第 14 章"Core Mechanics"覆盖内部经济、进度机制、战术机动机制与社交交互机制，但只包含"Machinations 设计框架的一个简短介绍"，深入内容留给 Adams 与 Dormans 合著的《Game Mechanics: Advanced Game Design》[11]。

它的局限是教科书性质本身[11][9]：这是一本入门性、启发式的教材，按设计主题与游戏类型逐一编排；它不规定任何形式记号、不提供预测模型、不给出一条可重复执行的端到端管线；目标域限于商业视频游戏；而且每改版都要重写玩家动机与平台相关内容——这说明其知识基础高度依赖时代与技术语境，难以沉淀为稳定的方法内核。

### 2.4 Adams & Dormans《Game Mechanics: Advanced Game Design》：最有"体系感"的一本，但只覆盖机制一层

**《Game Mechanics: Advanced Game Design》**由 Ernest Adams 与 Joris Dormans 合著，New Riders Games（Peachpit, a division of Pearson Education）出版，版权年 2012，ISBN-13 978-0-321-82027-3[12]。该书宣传两项"其他游戏设计教材都没有的独特特性"：**Machinations 可视化/模拟工具**与**一套设计模式库**[12]。作者的自我定位相当强：他们声称这是"**第一本把机制设计提炼到其本质的书：那些产生挑战的游戏经济的深层结构，以及各种类型的反馈回路**"[12]。章节地图大致为：Ch.4 内部经济（pp.59–78）、Ch.5 Machinations（p.79，基本元素 p.82，高级节点类型 p.93，Modeling Pac-Man p.98）、Ch.6 Common Mechanisms（p.107，Feedback Structures in Games p.113，Randomness vs. Emergence p.126）、Ch.7 Design Patterns（p.147，Machinations Design Pattern Language p.151，Leveraging Patterns for Design p.168，Exercises p.170）、Ch.8 Simulating and Balancing Games（含 Quick Run 选项 pp.176–177）、Ch.11 Lock-and-Key Mechanisms（p.247）与 Emergent Progression（p.258）、Ch.12 Meaningful Mechanics（p.271，含 Serious Games p.271、Communication Theory p.276、The Semiotics of Games and Simulations p.282 起）[12]。书中每条模式的条目模板字段为 type、intent、motivation、participants、structure、implementation、consequences、applicability、related patterns、examples、collaborations[12]；并在 pp.238–239 引入了 Dan Cook 的 skill atoms（action event、simulation event、feedback event、modeling event，以 Super Mario Bros. 为例），配套 skill trees（239–240）与 learning vs. mastering（240）[12]。这本书的诞生过程也有记载：Dormans 在 G-Ameland 学生 game jam 上把 Machinations 框架展示给 Adams；Remko Scha 指导了 Dormans 对该框架的形式化博士研究；Stéphane Bura 提议把静态图变成可交互的[12]。

尽管体系感最强，它的边界同样清晰[12]：驱动 Machinations 的理论愿景是一句假设而非证明——"游戏性最终由**有形、无形与抽象资源在游戏系统中的流动**决定"；因此技能、意义与情感都必须被强行纳入节点与流动的表述。叙事、美术方向、UX、生产与玩家研究只在 Ch.12 中被触及；2012 年随书工具依赖浏览器中的 Adobe Flash Player（该运行时后来被弃用），书中也承认"你不使用 Machinations Tool 也能受益于本书"；模拟式配平给出的是模型的统计行为，而非经过验证的玩家体验，试玩仍在工具之外；并且相对于 Björk & Holopainen 的模式工作，它的模式库专门聚焦经济与反馈结构，因此并不全面覆盖社交、空间或叙事模式族。

### 2.5 其他常被提及的著作及其共同命运

除上述四部外，证据中还反复出现一批同类书籍，它们各自补上了设计知识的某一块，但都未成为统一方法论：**Richard Rouse《Game Design: Theory & Practice》**（Wordware Pub., 2001）以大量开发者访谈为方法，因而落入 Kreimeier 所说的"Discourse by Anecdote"[1][3]；**Tracy Fullerton、Christopher Swain 与 Katherine Hoffman《Game Design Workshop: Designing, Prototyping, & Playtesting Games》**（Focal Press, 2004）提出以**原型、迭代与试玩**为基础的设计方法论，被 Pérez Domínguez 与 Lankoski & Holopainen 都列为奠基性教材[3][6]——它规定了工作方式，但没有规定设计内容本身；**Jesse Schell《The Art of Game Design: A Book of Lenses》**（Elsevier/Morgan Kaufmann, 2008）属于"实践导向的设计理论与方法"路径，同时 Schell 本人对形式化与抽象在设计中的作用持怀疑态度[3][4]；**Elias、Garfield 与 Gutschera《Characteristics of Games》**（2012）理论驱动、聚焦桌游与卡牌并大量借用博弈论[3]；**Jackson 与 Schuessler《Game Design: Volume 1: Theory & Practice》**（1981）是早期桌游设计理论化作品，Schuessler 在设计中使用博弈论[3]；此外还有 Marc Saltzman 主编的 *Game Design – Secrets of the Sages*（2nd ed., Brady Publishing/Macmillan, 2002）与 Françoise Laramée 主编的 *Game Design Perspectives*（Charles River Media, 2002）两本论文集，以及 Andrew Rollings 与 Dave Morris 的《Game Architecture and Design》[1]。需要提醒的一处文献陷阱是：**存在两本同名《Patterns in Game Design》**——Andrew Rollings 与 Ernest Adams 合著的那本（The Coriolis Group，2002 年 5 月宣布出版，ISBN 1-57610-873-2）与后文详述的 Björk & Holopainen 那本完全不同；另有一本 Kreimeier 署名、Wordware 宣布的《Game Design Patterns》（ISBN 1-55622-967-4）似乎从未真正出版[13][14]。

综合来看，书籍类贡献的共同模式是：每一本都把某一层的经验系统化（技艺直觉、理论概念、类型清单、机制建模），并都自带一条自我承认的边界。这也正是下一节要讨论的记号/工具与分析框架的共同命运——**分层互补，无人贯通**。

---

## 3. 补充性方法（二）：标记语言与工具

如果说书籍传递的是"想问题的方式"，那么标记语言（notations）与工具（tools）试图提供的是"记录与推演问题的介质"。截至 2021 年中期，这一族系发展出了多种方案，但它们的共同特征是：每一种都只覆盖设计空间的某个切片，且几乎没有一种经过系统的效果评估——这正是 Katharine Neil 在 2012 年发出的核心批评[4]。

### 3.1 Machinations：资源流经济建模的代表

Machinations 是由 Joris Dormans 开发的可视化建模与实时模拟环境，其理论根基是把游戏理解为由**有形资源、无形资源与抽象资源**构成的流动系统[12][15]。Dormans 在 2010 年的论文《Adapting a Simulation Model into a Resource-Flow Based One》中，把一般仿真模型改造为资源流模型，以便专门刻画游戏内部经济[15]；2011 年的《Machinations: Element-Based Production for Better Understanding and Design of Game Economies》进一步把 Machinations 定位为"元素化生产"的经济设计语言，主张在实现之前先调通经济参数可以节省大量返工[16]。Neil 的综述准确描述了它的血统：Machinations 是对 Rollings 资源流模型（Rollings & Adams 2003）的扩展，是一个"受 Petri 网启发的实时建模与仿真环境"[4]。

Machinations 的记号体系包括生产者（producers）、转换器（converters）、消耗池、仓库与反馈回路等基本节点，配以带容量的边，构成可直接运行的有向图[12][16]。在《Game Mechanics》中，Adams 与 Dormans 用它演示了对 Pac-Man 的建模（p.98）、常见反馈结构（p.113）以及"随机性 vs 涌现"（p.126）等主题，并建立了 Machinations Design Pattern Language（p.151）[12]。GDC 上的"Machinations Workshop: Exploring Systems Through Play"记录了从业者在真实会议环境中通过把玩系统图来学习该方法的过程[17]。

但 Machinations 有两重根本限制。第一是**范围限制**：它擅长经济与系统动力学，却几乎不触及叙事、空间、技能成长与美学体验——用 Dormans 自己的话说，整个框架建立在"游戏性最终由资源流动决定"这一未经证明的假设之上[12]。第二是**运行时依赖**：2012 年版本的 Machinations 工具运行于浏览器内的 Adobe Flash Player，Flash 的弃用使这套被广泛引用的工具链出现了 Legacy 断层，课堂与工作室的连续性受到直接影响[12][18]。

### 3.2 Skill Atoms 与游戏语法：把"学习循环"形式化

Daniel Cook 在 2007 年的《The Chemistry of Game Design》中提出了 **skill atoms（技能原子）**模型：游戏玩法可分解为一个个最小循环单元，每个单元由五个要素构成——玩家动作事件（action event）、系统模拟事件（simulation event）、反馈事件（feedback event）、玩家心智建模事件（modeling event）以及由此固化的技能（skill）[19][12]。 mastered 的技能链接成 **skill chain（技能链）**，构成玩家从新手到精通的成长路径；Cook 后续的 motivation maps 工作（2013）进一步描述了玩家何时倦怠、何时在不同游戏间跳跃[20]。这一模型的价值在于给"乐趣即学习"这一直觉提供了可绘制的图形约定；其局限在于它主要存在于博客文章与图示惯例之中，而非受支持的软件工具链，且只覆盖技能获取这一个维度[19][20]。

Raph Koster 的**游戏语法（game grammar）**沿同一思路推进：在《A Theory of Fun for Game Design》（2004）及相关演讲中，Koster 把游戏定义为待内化的模式系统，把游玩定义为玩家直至无聊为止的模式学习过程[21]。Koster 在 GDC 上关于游戏语法的演讲曾被 Dormans 记录为"把听众劈成两半"的事件——这是设计形式化遭遇行业抵制的标志性个案[22]。与 skill atoms 一样，游戏语法长于解释既有游戏"为什么好玩"，短于生成新设计。

### 3.3 借自软件工程的形式记号：UML 与 Petri 网

研究社区还直接把软件工程的形式方法引入游戏建模。Stephane Natkin 与 David Vega（2006）在《Using UML and Formal Semantics to Analyze Adventure Games》中用 UML 加形式语义分析冒险游戏[23]；Stéphane Bura 等人把（高阶）Petri 网应用于规则驱动的游戏模拟，包括 2020 年发表的高阶 Petri 网装载过程建模[24]。Petri 网为状态机与并发过程提供了可分析的数学语义，Neil 的综述也把 Bura 2006 列入八个形式化/记号工作之一[4]。然而这类方法继承了 Church 1999 年指出的表达力问题：它们精确描述机器内部发生了什么，却不描述玩家感受到什么[2]；Dormans 也承认，此类正式模型"要么对设计师与研究者的多元群体而言过于数学化，要么没有被足够细致地探索或呈现"[4]。

### 3.4 Ludocore、Sketch-It-Up 与"评估缺位"的老问题

Neil 2012 的论文列举的三个具体软件工具中，除 Machinations 外还包括 **Ludocore**（G. Michael Smith, Andrew Nelson 与 Ian Mateas, 2010）——一个借助 answer set programming 让设计者在游戏中自动发现有趣策略的系统[4][25]——以及 **Sketch-It-Up**（Karakaya et al., 2009）——一个辅助草拟游戏设计图的实验工具[4]。两者都停留在研究原型阶段，未进入主流实践。

真正把这一族系的困境点破的是 Neil 的评估批评。她的论文标题就是号召——"Time to evaluate"——而她在文中给出的判断是："我们没有用工具支持设计过程……迄今为止，这些工具或模型没有一个被游戏设计社区的主流实践所采纳"[4]。她指出的问题不是单个工具的缺陷，而是整个领域的做法：设计工具被不断建造出来，却从不被系统评估——没有任何既定方法学能够回答"用了这个工具，设计结果是否更好"[4][26]。Almeida 与 da Silva 在 2013 年的系统综述与此呼应：从业者依旧使用"文本与纸张"这批该领域最早的工具，标准设计工具的缺位被研究者与从业者共同视为阻碍[5]。Grünvogel 早在 2005 年就注意到"只有极少数尝试用形式方法支持设计过程"[4]。换言之，标记语言与工具在每个覆盖到的切片上都做出了真实成绩——经济可以仿真了[15]，学习循环可以画图了[19]，状态机可以数学分析了[24]——但没有任何一种扩展到端到端的设计方法，也没有任何证据表明它们整体上改善了设计产出。

---

## 4. 补充性方法（三）：分析框架

分析框架（analytical frameworks）是第三类补充性方法。与书籍和工具不同，它们的典型用途是**事后**的：为已经存在的游戏提供描述、比较与批评的语言。MDA 框架是这一族系中最具影响力的代表，也因此最能显示"分析性"与"规定性"之间的距离。

### 4.1 MDA：三层模型与八种美学

MDA 由 Robin Hunicke、Marc LeBlanc 与 Robert Zubek 提出，论文《MDA: A Formal Approach to Game Design and Game Research》发表于 2004 年，其内容最初在 2001–2004 年 GDC San Jose 的 Game Design and Tuning Workshop 中讲授[27]。M 代表 **Mechanics**——论文原话是"游戏在数据表示与算法层面的特定组件"；D 代表 **Dynamics**——"机制在时间维度上作用于玩家输入及彼此输出时的运行时行为"；A 代表 **Aesthetics**——"当玩家介入游戏时被她唤起的可能情感响应"[27]。三者各自是观察游戏的一个"透镜"或"视角"，相互分离但因果相连[27]。

MDA 最具传播力的主张是方向性命题：**设计师一侧的因果链是自 mechanics 经 dynamics 到 aesthetics 的单向传导，而玩家一侧的阅读顺序恰好相反——从 aesthetics 回溯到 dynamics 再到 mechanics**[27]。论文据此指出，同时考虑两个方向"鼓励体验驱动（experience-driven）而非功能驱动（feature-driven）的设计"[27]。论文列出的八种美学（并注明"包括但不限于"）为：**Sensation**（感官愉悦）、**Fantasy**（假扮）、**Narrative**（戏剧）、**Challenge**（障碍赛）、**Fellowship**（社交框架）、**Discovery**（未知领域）、**Expression**（自我发现）与 **Submission**（消遣）[27]。这八项与 LeBlanc 早前提出的"八种乐趣类型"一脉相承，成为此后十余年游戏研究引用最多的分类之一。

### 4.2 MDA 的自我定位：描述优先，明确否认公式

细读原文可以发现，MDA 的作者们对自己的框架有清醒的边界意识。论文把 MDA 定性为"**理解游戏的形式方法**"，其分类学的功能是"帮助我们描述游戏"，而其动机恰恰承认了现状——"我们使用的词汇相对有限"[27]。论文更明确否认生成能力："**不存在游戏的万能统一理论，也不存在一个能详述元素的组合与配比即可产生'乐趣'的公式**"[27]。论文的示范部分是两个小练习：用 D6 概率模型、正反馈回路与补贴/税收修正来重新描述《大富翁》，以及为 tag-based AI 构造三种美学目标的变体——都不是完整的设计管线[27]。结论一节说 MDA"支持正式的、迭代的设计与调优方法"，让设计者"显式推理特定设计目标""控制不期望的结果并为期望行为调参"[27]——这是一种调优辅助，而非从零生成游戏的方法。论文自己承认的弱点还包括：八种美学既无推导也无测量、没有程序性步骤/交付物/验证、宽度掩盖了细节、"aesthetics"一词频繁被误读为视觉风格、以及偏机制的重心不适合 gamification 或体验导向的设计[27]。

### 4.3 后续批评与框架族系的其他成员

围绕 MDA 的批评贯穿其后二十年。Pérez Domínguez 指出，MDA 虽然被列为"游戏研究中被提及最多的贡献之一，甚至在若干书籍与论文中被当作设计的'正道'"，但它"没有提供在设计过程中于机制、动力与美学之间转换或'跳跃'所需的理论要素"[6][28]。另有批评认为三层链条过度简化——玩家通过速通、模组与涌现玩法反过来重塑机制，因果并非单向[29]；也有人指出八种美学的样本止于 2004 年，遗漏了此后出现的体验形态[29]。

MDA 并非孤例，而是一个庞大框架族系中最出名的成员。Kreimeier 2003 年的综述在模式与规则之外，把 Randy Smith 在 GDC 2002 提出的"Analog Interaction Structures vs Discrete Interaction Structures"明确称为解构《Thief》潜行玩法的"分析工具"[7]；叙事迁移类框架则包括 Campbell 的英雄之旅（经 Dunniway 1999 引入游戏设计）、Vogler 的《The Writer's Journey》、Freeman 的对话与场景流动法则、以及 Polti 的"三十六种戏剧情境"[7]。Lankoski 与 Holopainen 2017 的综述补充了更多成员：Sweetser 与 Wyeth 2005 年基于 Csikszentmihalyi 心流理论提出的 **GameFlow** 评测模型[3]；Zagal、Mateas、Fernández-Vara、Hochhalter 与 Lichti 2005 年启动、基于 Lakoff 原型理论的 **Game Ontology Project**[3]；以及 Lindley 2003 年的金字塔形分类分析工具与 Koster 2005 年的 game atoms[6]。这些框架各有洞见，但共同点是：它们都在**描述与评价**已有游戏上着力，而非提供可重复执行的生成程序。

### 4.4 为什么分析框架仍是"补充"

分析框架的三重局限可以从证据中直接读出。其一，**方向性错位**：MDA 的核心价值是让研究者能从体验倒推机制、让评论者获得共同语言[27]，但它的逆向阅读路径并未转化为可操作的顺向设计配方——这一点连 Pérez Domínguez 与框架作者自己都承认[28][27]。其二，**分类学的开放性**：八种美学被标注为"包括但不限于"，作者明言不存在唯一正确的分类[27]；Lankoski 与 Holopainen 更进一步指出，"框架的多样性表明，对于如何概念化游戏系统，学界仍然几乎没有共识"[30]。其三，**规范与品味的纠缠**：设计方法学上的建议往往源自品味——Lankoski 与 Holopainen 以 Laramée 2002 年的"单一视点规则"被《巫师3》打破为例，说明设计规范的效力随潮流变化[30]。因此，分析框架与书籍、工具一样，构成了核心方法的必要铺垫——它们提供了词汇、透镜与评价基准——却没有一个自称或被证明是端到端的设计方法。填补这一空白的 attempts，集中体现在下一个主题：游戏设计模式。

---

## 5. 核心方法：游戏设计模式（Game Design Patterns）

在所有候选方法中，游戏设计模式（Game Design Patterns）是唯一同时满足 Kreimeier 四条判据的完整提案：它与游戏设计相关、提供了可操作的模板配方、宣称适用于原则上无限多的游戏情境，并且具有形式化的结构[1][31]。本章依次考察它的理论渊源、方法主张、两位主要发起人的路径差异、以及它在学术界与工业界的真实采纳状况。

### 5.1 理论渊源：从建筑学到软件工程再到游戏

模式语言的谱系可以精确追溯。源头是 Christopher Alexander、Sara Ishikawa 与 Murray Silverstein（合 Max Jacobson、Ingrid Fiksdahl-King、Shlomo Angel）1977 年出版的《A Pattern Language: Towns, Buildings, Construction》（Oxford University Press，ISBN 0-19-501919-9，全书 1,141 页），其中包含**恰好 253 个模式**，分为"Towns, Buildings and Construction"三组[32][33]。Alexander 对"模式"的经典定义是："每个模式描述在我们环境中反复出现的问题，然后描述该问题的核心解决方案，使得你可以百万次地使用这个解决方案，而不必两次以相同方式使用它"[32]。Alexander 把模式定位为假说与食谱而非硬性规则——是"手段而非目的"，并且承认同一模式对一位设计师是方案、对另一位可能是"反模式"（anti-pattern）[32]。其哲学序篇《The Timeless Way of Building》（1979，ISBN 0-19-502402-8，552 页）晚于正文出版，提出"无名的质量"（quality without a name）[32]。

传递链条清晰可循：Alexander 1977 → Gamma、Helm、Johnson 与 Vlissides 的《Design Patterns》（Addison-Wesley，1994/1995，面向对象软件设计模式）→ Borchers 2001（交互设计）→ Kreimeier《The Case for Game Design Patterns》（Gamasutra，2002 年 3 月 13 日）→ Björk、Lundgren 与 Holopainen 2003 → Björk & Holopainen 2004/2005[32]。游戏行业的第一波接受发生在模式到达设计界之前：Will Wright（Maxis）把 Gamma 等人的《Design Patterns》列为《模拟人生》的原始灵感来源，并援引 Alexander 的《Notes on the Synthesis of Form》[32]；前 LucasArts 关卡设计师 Steven Chen 与 Duncan Brown 在 GDC 2001 的《The Architecture of Level Design》演讲中直接把 253 个 Alexandrian 模式推荐给关卡设计师作为营造"有意义环境"的指南[32]。《Patterns in Game Design》第三章也明确引用 Alexander 的自述目标——"把设计知识编码为相互关联但彼此独立的部件"[32]。

### 5.2 Kreimeier 的倡议：为什么需要模式

Bernd Kreimeier 2002 年的倡议把模式逻辑引入了游戏设计。他的核心判断是：游戏设计知识增长很快，但个体经验处于未记录状态——而这种记录"是游戏设计职业要继续前进所强制要求的"[34]。他为模式集合设定了三个目标：高效沟通（包括跨职业沟通）、把洞察与个体经验记录为书面知识、以及对自身与他人设计进行分析比较（比较性批评、再工程与维护）[34]。他特意把"内容模式"与软件工程模式、以及管理开发项目的过程模式区分开来——游戏设计模式记录的是游戏本身的交互结构，而非团队流程[34]。他甚至预告了工具前景：模式语言可以与描述性标记/XML 结合，因为"结构化编辑促进结构化思考"[34]。

Kreimeier 2003 年的综述把这场运动放进了方法版图：他枚举的三个核心方法家族正是 FADT、400 项目规则与模式[7]。他记录的同期模式成果包括 FILTER、PROXY、PREDICTABLE CONSEQUENCE、PAPER-ROCK-SCISSORS、PRIVILEGED MOVE、WEENIE 与 WEENIE CHAIN 等已发表模式[7]。值得注意的是当时的"标题拥挤"现象：2002–2003 年间同时存在三部以"模式"为名的作品——Rollings & Adams 的《Patterns in Game Design》（Coriolis，2002 年 5 月宣布，ISBN 1-57610-873-2）、Kreimeier 署名的《Game Design Patterns》（Wordware，2003 年 3 月宣布，ISBN 1-55622-967-4，似乎从未真正出版），以及 Björk/Holopainen 的系列工作[35][13]。

### 5.3 平行家族：FADT 与 400 项目

理解模式的独特性，需要对照它的两个近亲。

**FADT**：Doug Church 1999 年的文章（发表于 Game Developer 杂志第 3 卷第 28 期，7 月号，亦见于 Gamasutra）提出"形式抽象设计工具"概念，并以 INTENTION（意图）、PERCEIVED CONSEQUENCE（可感知后果）、STORY（故事）三个示例工具开场，后续还讨论了 Map（空间）等维度[2][7]。Kreimeier 后来的评价一针见血：FADTs "很容易改写成规范的模式模板"，而"工具"这个概念已经同时熬过了 FADT 和它的补充物"game design lexicon"[36]。

**400 项目**：Hal Barwood 在 GDC 2001 的演讲《Four of the Four Hundred》发起了收集 400 条游戏设计规则的计划；Noah Falstein 加入后通过 Game Developer 杂志第 9 卷第 3 期（2002 年 3 月，第 26 页）开始的"Better By Design"专栏主持征集[37]。其规则模板恰好五部分：祈使句陈述（imperative statement）、适用域（domain of application）、被压制规则（dominated rules）、压制它的规则（dominating rules）、示例与别名（examples/aliases）[37][7]。Jesse Schell、Raph Koster、Warren Spector 与 Bernd Kreimeier 等人自 2002 年起通过邮件投稿[37]。项目五年共收集 112 条规则，未达到 400 的目标；最后一次主要报告是 GDC 2006 的《Rules Worth Breaking》[37]。Barwood 本人承认这些规则"彼此冲突、互相矛盾"，而项目始终没有建立矛盾消解机制[37]。Björk 与 Holopainen 在 GDC 2003 讲义中把 400 项目的规则刻画为比 Alexandrian 模式"更刚性"：只给解决方案（问题仅被隐含），并引入了亚历山大体系所没有的"支配/压制"（trumping）关系[37]。

与这两者相比，模式的野心在于同时保留结构（模板字段）与弹性（问题—方案配对、上下文依赖），既不似 FADT 停留在词汇层，也不似 400 规则那样硬到互相打架。

### 5.4 GDC 2003 讲义：模式方法的原始纲领

Markus J. P. Björk 与 Jussi Holopainen 合著的《Game Design Patterns》GDC 2003 讲义是该方法的原始作者文献[31]。讲义列出恰好五项动机：**为游戏交互解决问题（Problem-Solving for Game Interaction）、激发灵感（Inspiration）、作为创意设计工具（Creative Design Tool）、与同行沟通（Communicating with peers）、与其他职业沟通（Communicating with other professions）**[31][38]。讲义确认 Alexander 等人的《A Pattern Language》（1977）共呈现 253 个模式、分三组覆盖城镇、建筑与施工[33]。

讲义最值得注意的部分是其诚实的边界声明。第一，作者专设"Criticism of Patterns"一节，预先回应四类质疑——模式是一时风尚、太形式化、不够形式化、太任意[39]。第二，作者**明确拒绝定义"canonical pattern language"（规范模式语言）**，把整个集合呈现为由设计师继续塑造的进行中作品[39]。第三，作者设定的成功标准非常克制：成功意味着个别设计师觉得模式有用，**而不是游戏销量**，并且预期会有多个模式集合并存且这可以接受[39]。第四，作者对可用性的要求是模式"需要支持实际工作，例如形成初始游戏设计或解决特定交互元素的问题"，并且必须"能以合理的学习成本学会"[39]。第五，DiGRA 2003 论文（作者确认为 Staffan Björk、Sus Lundgren、Jussi Holopainen，DOI 10.26503/dl.v2003i1.60，会议为 Tampere 的"Level Up"）坦承"我们尚未收集关于各种方法可行性的实质性数据"，并否认模式是"最终解决方案"[40][39]。讲义预言的 XML/工具支持前景，到 2021 年也没有成为行业实践[39]。

### 5.5 《Patterns in Game Design》（2005）：体系全貌

方法在 2005 年结集成书：《Patterns in Game Design》，Staffan Björk 与 Jussi Holopainen 著，Charles River Media 出版（2004 年 12 月 20 日首发），423 页，ISBN 1584503548（另一书目记录为 425 页，ISBN 978-1-58450-354-5）[41][42]。书的理论核心是"**活动导向的游戏描述框架**"（Activity-Based Framework for Describing Games），由四组组件构成：整体组件（Holistic Components）、边界组件（Boundary Components）、时间组件（Temporal Components）与结构组件（Structural Components）；其中三个主要边界组件是**规则（Rules）、目标（Goals）与游玩模式（Modes of Play）**[42]。第二部分"模式集合"按主题分为十二章类别：Game Elements；Resource and Resource Management；Presentation；Information, Communication, and Presentation；Actions and Events；Narrative Structures/Predictability/Immersion；Social Interaction；Goals；Goal Structures；Game Sessions；Interface；以及 Meta-issues[42]。初版分组还包括 Rule、Action、Event、Resource、Information、Goal、Difficulty-Related、Player、Winning、Meta 与 Randomness 等模式类别[42]。CD-ROM 收录"超过 200 个模式"，完整集合通常被引为约 274 个[42]。后期 gdp3 wiki 又把模式映射到 MDA 的 Mechanic/Dynamic/Aesthetic 三层，并增补 Speculative、Symmetry、Subjective、Negative、Atomic、Consistency、Gameplay Arc、Balancing、Set-up、Set-down、Gameplay Adaptability、Engrossment、Diegetic、Interface、Narration、Agent、Dialogue 等类别[42]。

模式的条目模板是方法的形式化承诺所在。与 400 项目的五字段规则不同，游戏设计模式的模板同时承载问题与解决方案，字段包括名称、上下文、玩家/游戏问题、解决方案（作为结构化的交互模式）、即时效应与远期效应、与既有模式的关系（前置/后置/互斥）、已知使用实例等[31][43]。特别值得一提的是"**已知使用（known uses）**"字段——它把每条模式锚定回具体游戏实例，从而部分缓解设计知识的情境绑定问题[43]。方法还引入了**隐式设计空间（implicit design space）**的概念：一组互相关联的模式圈出一片可选区域，设计师在其中做选择[43]。模板刻意保持描述性与规范性的边界——拒绝把模式降格为纯问题—方案二元对，以免重蹈规则式方法的僵硬[43]。

### 5.6 采纳证据：学术热、行业冷

模式的传播有其可观的一面。Sus Lundgren 与 Staffan Björk 2004 年在 Tampere 启动了 **Pattern Play** 研讨会系列，该系列持续到 2012 年，是模式方法最长命的实践推广渠道[44]。Björk 与 Holopainen 维护的 gdp3 wiki（gdp.cse.chalmers.se / gameplaydesignpatterns.org）把集合延续为一部未完成的在线进行中作品[39]。模式被写入多所大学课程，Adams 与 Dormans 的《Game Mechanics》也内置了自己的 Machinations 模式语言[12]。模式描述的经验基础来自约 100 款被分析过的电脑游戏，范围从街机到 MMORPG[45]；模式数量从 2003 年初的约 30 个增长到出版时的 200 余个[45]。

但反面证据同样充分，而且是直接的。Dormans 在 FDG DPG 2013 写出了截至 2021 年最直白的判断："**在学术殿堂之外，游戏设计师们看起来不愿使用设计模式**"，并且"游戏产业与游戏研究之间的鸿沟依然巨大，尤其在游戏设计方面"[46]。他把鸿沟部分归因于学术共同体自己的选择：模式从规定性的问题—方案对漂移成了描述性的词汇表/分类学；被约束在单一游戏或狭窄切面上；缺乏明确的质量概念；模式间交互太少[46]。他也提供了反方观察：开发者早已能用行话顺畅沟通——"Diablo-style inventory system"、"technology tree"、"resource harvesting"——设计师并不缺点子[46]。Liukkonen 等人（GET 2015，基于 52 份相关文献）的结论更严厉：各模式库在创建、呈现与使用上"互不兼容"，已经"偏离了它们的原始根基"，领域"高度碎片化"——重叠的模式、不兼容的命名、不兼容的模板[47]。

针对模式本身的具名批评者至少有三位：Pete Folmer（2006）主张模式实际上是启发法（heuristics）；Ken McGee（2007）批评模式被扩张到超出 Alexandrian 问题—方案对的原始含义；Dormans（2013）则如前所述把它们归为设计词汇[48]。作者一方也有自我怀疑：《Patterns in Game Design》（2005）自己承认"选择 pattern 这个术语可能被视为一个错误"[49]。practitioner 一侧，Ian Schreiber 2007 年 7 月 22 日的书评点名 invented terminology（发明术语）、约 200 个模式被塞进 CD-ROM、无法区分行业标准用语与作者自创用语、前期阅读成本高，并明确表示不会在任何课程中指定此书[50][39]。当代读者评价（Amazon/Goodreads，2021 年前）呈两极：头脑风暴、筛查点子、判断薄弱环节确有实效，但"高度学术化""定义的定义太多""像读手册或词典""非常枯燥"[51]。

综合起来：没有任何 2021 年前的来源测量过工作室采纳率；最强的直接证据是 Dormans 的"不愿使用"、Liukkonen 的"碎片化"、以及始终缺席的标准化机构成果[52]。模式方法证明了游戏设计**可以**被形式化为可累积的知识体系，却未能证明这种体系**会被**行业采用——这个落差本身，正是下一章解释的核心对象。

### 5.7 发起人的分岔：Björk 的生成性路线与 Lundgren 的分析性路线

同一场模式运动内部存在两条可辨识的路径，这一分岔本身说明了"核心方法"难以定于一尊。Staffan Björk 与 Jussi Holopainen 的路线以《Patterns in Game Design》（2005）为代表，强调模式作为**生成性设计工具**：用活动导向框架组织大集合，帮助设计师形成初始设计、解决特定交互问题[41][42][31]。Sus Lundgren 的路线则以 *Process Patterns and Higher-Level Structures: A Design Approach for Multiplayer Game Design*（2008）为代表：她专门收集**多人游戏**中的重复交互结构，把模式用于**分析与重设计既有游戏**，而非生成新游戏；其条目显式包含玩家动机（motives）字段，并引入"higher-level structures"（高层结构）概念来组合多个模式[56]。Lundgren 与 Björk 在 DiGRA 2003 论文中已共同确认"我们尚未收集关于各种方法可行性的实质性数据"[40]。两条路线共享 Alexandrian 血统与模板形式，却在用途（生成 vs 分析）、对象（通用元素 vs 多人交互）与粒度（大集合 vs 高层结构）上分道扬镳——这正呼应了 GDC 2003 讲义"预期会有多个模式集合并存且这可以接受"的自我定位[39]：模式方法从一开始就放弃了成为唯一规范体系的野心，这也解释了它为何丰富却始终不成"经"。

## 6. 结论：核心方法论为何难以普及

### 6.1 困境的实质

前述各章的证据支持一个冷静的结论：截至 2021 年中期，游戏设计领域仍然缺乏统一、公认的核心方法，且原因是结构性的而非偶然的。Doug Church 1999 年的诊断——互动设计落后于它所驾驭的技术，因为缺少设计师之间沟通的共同词汇——在二十二年后依然是领域自我描述的方式[2]；Lars Consing 在 GDC 2003 模式讲义中被引用的那句话"游戏设计比软件设计或架构复杂得多"从工程师一侧道出同一不对称[31]。2017 年 Lankoski 与 Holopainen 承认"这些游戏设计理论的性质、角色与建构方式在很大程度上仍未被探索"[3]，"框架的多样性表明学界对如何概念化游戏系统仍几乎没有共识"[30]，"缺乏讨论与描述游戏设计的语言是一个长期问题"[30]；早期游戏设计研究被描述为"非正式或临时凑合"，数据"通常不是系统收集的"，依赖"自传式的设计经验"[30]。Frank Lantz 的分析给出认识论一侧最尖锐的表述：设计洞见是只在有界情境中成立的因果解释，因此不像技术制品那样能完整地从一个项目运往下一个——游戏的代码可以整份拷贝，游戏的设计不行[53]。这正是技术资产直接可复用、而设计知识在传输中衰减的不对称。

### 6.2 三类补充方法的记分牌

以核心方法的标尺衡量，三类补充工具各有真实贡献，也各有一种典型的止步方式。**书籍**提供概念词汇——Salen 与 Zimmerman 对 play、rules、games 的定义[10]、Adams 的玩家类型与动机工具[11]、Crawford 的过程观[8]——但它们是教学性综述而非操作规程；Crawford 甚至自认从未按书中的序列设计过游戏[8]。**标记与工具**让设计的局部可检查乃至可执行：Machinations 把经济变成可仿真的资源流图[15][16]，skill atoms 模型化学习循环[19]，Petri 网给状态机以形式语义[24]；但每种记号只覆盖设计空间一片，没有一个扩展到整款游戏，而且 Neil 2012 的观察——设计工具缺乏任何既定评估方法学——到截止日仍然成立[4]。**分析框架**事后组织理解：MDA 的机制—动力—美学链条与八种美学给了研究者共同的分析语言，并颠倒了"美学直接从机制涌现"的民间假设[27]；但该框架自下而上地从既有游戏与论文中构造，作者承认分类学有缺口、明确否认存在产生乐趣的公式[27]，后续批评进一步质疑其线性与范围[29][28]。三类方法合起来最好被理解为互补的透镜——教学、检查与事后分析——而非单一生成性方法的组件。

### 6.3 模式为何最接近核心方法，又为何仍未胜出

在此背景下，游戏设计模式是最完整的尝试。它的优势恰好对准替代品的短板：它兼具生成性与分析性——模式被明确期许为启发新设计、充当尚未存在的游戏的积木[31][38]；它携带结构化理由——每个模板字段都包含后果、关系与已知使用[31][43]；它是累积性的——模式语言随逐个记录的案例生长，Alexander 的《A Pattern Language》以 253 个模式为城镇、建筑与施工做过示范[32][33]；它以网络而非层级交叉引用，作者把结构比作超文本[31]。其经验记录也比通常假设的好：模式描述来自约 100 款被分析的游戏[45]，集合从 2003 年初约 30 个模式增长到出版时逾 200 个[45]，并通过 Pattern Play 研讨会系列（2004–2012）、PATTERN TANK 平台与大学课程进入实践[44]。

但有四重障碍阻止模式成为行业的核心方法。其一，**缺少系统评估**：采纳证据只有工作坊报告、课程提及与定性评价，2021 年前没有任何对照实验[52][40]。其二，**创造者拒绝封神**：原始项目明确拒绝定义规范模式语言[39]，Björk 的生成性路线与 Lundgren 的分析性路线各自展开[56]，领域得到的是一座不断生长的图书馆，却没有确定的核心课程。其三，**人力成本真实存在**：Björk 与 Holopainen 承认模式写作需要投入巨大精力，而设计师更喜欢设计游戏而非记录它们[31]；一般模式文献也指出写出可用模式所需的专业门槛[32]。其四，也是最深的：**设计知识的情境绑定**——模式只能在作者与读者共享足够上下文以重建理由时才能跨项目旅行[53]，"已知使用"字段与隐式设计空间概念正是为此而设[43]，这也正是该方法费力难行的根源。

### 6.4 形式化与创造灵活性之间的固有张力

证据指向的解释超越任何单一工具的成败。游戏设计位于两种文化的交汇处，二者对严谨的理想互不兼容：工程文化为了预测与控制而形式化；创意文化的价值在于产出"独特而有意义"的体验[54]，并反复警告不要让模型变成目的本身——Schreiber 对"所有模型都是错的、最终须被丢弃"的告诫，以及把框架术语误当现实的警告，从从业者一侧描述了同一风险[50]。在设计中形式化，恰恰牺牲了资深设计师所利用的解释弹性；一种能把经济完整捕获的记号，可能对"游戏为何好玩"一无所获。这就是为什么该领域最耐用的工具都是刻意局部的：Church 提出的是五个工具而非一个系统[2]；MDA 列出八种美学的同时承认清单不完备[27]；模式百科全书刻意让自己的经典保持开放[39]。Kultima 对开发者实践的十年研究补充了最后一块拼图：实际游戏设计围绕可变的 project requirements 运转，整合不同行动者的愿景、优先级与价值观，是有成本、有创意回收/削减/调校的迭代过程，并由市场、社区与玩家构成的生态系统滋养[55]——这样的实践本质上抗拒流水线化。Jones 1981 年的观察甚至把方法多元本身读作资源：更换设计方法就获得看待设计问题的新视角[30]。

因此，统一核心方法的缺席，一部分是胆识与方法之失——评估缺失、设计知识转移乏力、工具碎片化；另一部分则是对对象本性的理性适应——玩家体验是系统性的、情境性的、主观性的，以软件业其他地方行之有效的标准化方式难以收束。历史记录的教训不是形式化尝试 misguided，而是每一个成功的尝试都选择了范围而非完备；而最接近完整方法的尝试——模式语言——继承了这一选择的全部优点与全部负担。

### 6.5 证据基础的说明

两点限制应予明示。其一，部分二手材料发表日期晚于本报告依用户要求采用的 2021 年中期截止线（如 DiGRA 2023 论文）；此类材料仅用于刻画 2021 年前后的领域状态与早期工作的接受史，其每一条实质性论断都建立在截止线前的来源之上（Järvinen 2008、Dormans 2012、Neil 2012、Almeida & da Silva 2013、Kultima 2015/2018、Librande 2015、Freyermuth 2015），报告中没有任何论断依赖 2021 年之后的事态发展。其二，有一篇讨论游戏设计自主学科地位的学术文献按指示未纳入本研究；其缺席不影响论证——本文全部论断均由其余来源独立支持——但读者应知悉本报告边界之外还存在一支平行的游戏设计研究学术文献。在上述限度内，本报告结论立足于原始文本——Church 1999 年文章、GDC 2003 模式讲义、MDA 原始论文、已发表的模式研究——辅之以综述与回顾性来源；凡证据冲突或稀薄之处，报告均已如实说明而非抹平。

---

## 6. 结论：核心方法论为何难以普及

### 6.1 困境的实质

前述各章的证据支持一个冷静的结论：截至 2021 年中期，游戏设计领域仍然缺乏统一、公认的核心方法，且原因是结构性的而非偶然的。Doug Church 1999 年的诊断——互动设计落后于它所驾驭的技术，因为缺少设计师之间沟通的共同词汇——在二十二年后依然是领域自我描述的方式[2]；Lars Consing 在 GDC 2003 模式讲义中被引用的那句话"游戏设计比软件设计或架构复杂得多"从工程师一侧道出同一不对称[31]。2017 年 Lankoski 与 Holopainen 承认"这些游戏设计理论的性质、角色与建构方式在很大程度上仍未被探索"[3]，"框架的多样性表明学界对如何概念化游戏系统仍几乎没有共识"[30]，"缺乏讨论与描述游戏设计的语言是一个长期问题"[30]；早期游戏设计研究被描述为"非正式或临时凑合"，数据"通常不是系统收集的"，依赖"自传式的设计经验"[30]。Frank Lantz 的分析给出认识论一侧最尖锐的表述：设计洞见是只在有界情境中成立的因果解释，因此不像技术制品那样能完整地从一个项目运往下一个——游戏的代码可以整份拷贝，游戏的设计不行[53]。这正是技术资产直接可复用、而设计知识在传输中衰减的不对称。

### 6.2 三类补充方法的记分牌

以核心方法的标尺衡量，三类补充工具各有真实贡献，也各有一种典型的止步方式。**书籍**提供概念词汇——Salen 与 Zimmerman 对 play、rules、games 的定义[10]、Adams 的八种乐趣类型与三十二种乐趣形式[11]、Crawford 的过程观[8]——但它们是教学性综述而非操作规程；Crawford 甚至自认从未按书中的序列设计过游戏[8]。**标记与工具**让设计的局部可检查乃至可执行：Machinations 把经济变成可仿真的资源流图[15][16]，skill atoms 模型化学习循环[19]，Petri 网给状态机以形式语义[24]；但每种记号只覆盖设计空间一片，没有一个扩展到整款游戏，而且 Neil 2012 的观察——设计工具缺乏任何既定评估方法学——到截止日仍然成立[4]。**分析框架**事后组织理解：MDA 的机制—动力—美学链条与八种美学给了研究者共同的分析语言，并颠倒了"美学直接从机制涌现"的民间假设[27]；但该框架自下而上地从既有游戏与论文中构造，作者承认分类学有缺口、明确否认存在产生乐趣的公式[27]，后续批评进一步质疑其线性与范围[29][28]。三类方法合起来最好被理解为互补的透镜——教学、检查与事后分析——而非单一生成性方法的组件。

### 6.3 模式为何最接近核心方法，又为何仍未胜出

在此背景下，游戏设计模式是最完整的尝试。它的优势恰好对准替代品的短板：它兼具生成性与分析性——模式被明确期许为启发新设计、充当尚未存在的游戏的积木[31][38]；它携带结构化理由——每个模板字段都包含后果、关系与已知使用[31][43]；它是累积性的——模式语言随逐个记录的案例生长，Alexander 的《A Pattern Language》以 253 个模式为城镇、建筑与施工做过示范[32][33]；它以网络而非层级交叉引用，作者把结构比作超文本[31]。其经验记录也比通常假设的好：模式描述来自约 100 款被分析的游戏[45]，集合从 2003 年初约 30 个模式增长到出版时逾 200 个[45]，并通过 Pattern Play 研讨会系列（2004–2012）、PATTERN TANK 平台与大学课程进入实践[44]。

但有四重障碍阻止模式成为行业的核心方法。其一，**缺少系统评估**：采纳证据只有工作坊报告、课程提及与定性评价，2021 年前没有任何对照实验[52][40]。其二，**创造者拒绝封神**：原始项目明确拒绝定义规范模式语言[39]，领域得到的是一座不断生长的图书馆，却没有确定的核心课程。其三，**人力成本真实存在**：Björk 与 Holopainen 承认模式写作需要投入巨大精力，而设计师更喜欢设计游戏而非记录它们[31]；一般模式文献也指出写出可用模式所需的专业门槛[32]。其四，也是最深的：**设计知识的情境绑定**——模式只能在作者与读者共享足够上下文以重建理由时才能跨项目旅行[53]，"已知使用"字段与隐式设计空间概念正是为此而设[43]，这也正是该方法费力难行的根源。

### 6.4 形式化与创造灵活性之间的固有张力

证据指向的解释超越任何单一工具的成败。游戏设计位于两种文化的交汇处，二者对严谨的理想互不兼容：工程文化为了预测与控制而形式化；创意文化的价值在于产出"独特而有意义"的体验[54]，并反复警告不要让模型变成目的本身——Schreiber 对"所有模型都是错的、最终须被丢弃"的告诫，以及把框架术语误当现实的警告，从从业者一侧描述了同一风险[50]。在设计中形式化，恰恰牺牲了资深设计师所利用的解释弹性；一种能把经济完整捕获的记号，可能对"游戏为何好玩"一无所获。这就是为什么该领域最耐用的工具都是刻意局部的：Church 提出的是五个工具而非一个系统[2]；MDA 列出八种美学的同时承认清单不完备[27]；模式百科全书刻意让自己的经典保持开放[39]。Kultima 对开发者实践的十年研究补充了最后一块拼图：实际游戏设计围绕可变的project requirements 运转，整合不同行动者的愿景、优先级与价值观，是有成本、有创意回收/削减/调校的迭代过程，并由市场、社区与玩家构成的生态系统滋养[55]——这样的实践本质上抗拒流水线化。Jones 1981 年的观察甚至把方法多元本身读作资源：更换设计方法就获得看待设计问题的新视角[30]。

因此，统一核心方法的缺席，一部分是胆识与方法之失——评估缺失、设计知识转移乏力、工具碎片化；另一部分则是对对象本性的理性适应——玩家体验是系统性的、情境性的、主观性的，以软件业其他地方行之有效的标准化方式难以收束。历史记录的教训不是形式化尝试 misguided，而是每一个成功的尝试都选择了范围而非完备；而最接近完整方法的尝试——模式语言——继承了这一选择的全部优点与全部负担。

### 6.5 证据基础的说明

两点限制应予明示。其一，部分二手材料发表日期晚于本报告依用户要求采用的 2021 年中期截止线（如 DiGRA 2023 论文）；此类材料仅用于刻画 2021 年前后的领域状态与早期工作的接受史，其每一条实质性论断都建立在截止线前的来源之上（Järvinen 2008、Dormans 2012、Neil 2012、Almeida & da Silva 2013、Kultima 2015/2018、Librande 2015、Freyermuth 2015），报告中没有任何论断依赖 2021 年之后的事态发展。其二，有一篇讨论游戏设计自主学科地位的学术文献按指示未纳入本研究；其缺席不影响论证——本文全部论断均由其余来源独立支持——但读者应知悉本报告边界之外还存在一支平行的游戏设计研究学术文献。在上述限度内，本报告结论立足于原始文本——Church 1999 年文章、GDC 2003 模式讲义、MDA 原始论文、已发表的模式研究——辅之以综述与回顾性来源；凡证据冲突或稀薄之处，报告均已如实说明而非抹平。

---

## References

[1] Bernd Kreimeier, "Game Design Methods: A 2003 Survey", Game Developer / Gamasutra, March 3, 2003 — https://www.gamedeveloper.com/design/game-design-methods-a-2003-survey  
[2] Doug Church, "Formal Abstract Design Tools", Game Developer magazine Vol. 3 Issue 28, July 1999 (also Gamasutra) — https://www.gamasutra.com/view/feature/3094/formal_abstract_design_tools.php  
[3] Jaakko Suominen, André Nantulev & Jussi Holopainen (eds.), Chapter 1 of *Game Design Research: An Introduction to Theory & Practice*, Lankoski & Holopainen, ETC Press, 2017, pp. 1–24  
[4] Katharine Neil, "Game design tools: Time to evaluate", Proceedings of DiGRA Nordic 2012 — https://www.gamedeveloper.com/design/game-design-tools-evaluation-is-key  
[5] Orita Almeida & da Silva, "Requirements for game design tools: A Systematic Survey", SBGames 2013  
[6] Pérez Domínguez, "Beyond the old game design… C-K Theory", DiGRA 2021  
[7] Bernd Kreimeier, "Game Design Methods: A 2003 Survey" — method-category enumeration (GDD / Discourse by Anecdote / FADT / 400 Rules / Patterns / Lexicon)  
[8] Chris Crawford, *The Art of Computer Game Design: Reflections of a Master Game Designer*, Osborne/McGraw-Hill, 1984, 113 pp., ISBN 0-88134-117-7 (free digital edition authorized 1997)  
[9] Book-tradition synthesis: descriptive/pedagogical character of game design textbooks  
[10] Katie Salen & Eric Zimmerman, *Rules of Play: Game Design Fundamentals*, MIT Press, 2003 (hardback ISBN 9780262240451, 688 pp.) — https://mitpress.mit.edu/9780262195186/rules-of-play/  
[11] Ernest Adams, *Fundamentals of Game Design*, 3rd ed., New Riders, 2013, ISBN 978-0-321-92967-9, 576 pp. — https://www.informit.com/store/fundamentals-of-game-design-2nd-edition-9780321613773  
[12] Ernest Adams & Joris Dormans, *Game Mechanics: Advanced Game Design*, New Riders Games, 2012, ISBN-13 978-0-321-82027-3  
[13] Rollings & Adams, *Patterns in Game Design*, Coriolis, announced May 2002, ISBN 1-57610-873-2  
[14] Kreimeier, *Game Design Patterns*, Wordware Publishing, announced March 2003, ISBN 1-55622-967-4 (apparently never published)  
[15] Joris Dormans, "Adapting a Simulation Model into a Resource-Flow Based One", 2010  
[16] Joris Dormans, "Machinations: Element-Based Production for Better Understanding and Design of Game Economies", 2011  
[17] "The Machinations Workshop: Exploring Systems Through Play", GDC — https://www.gamedeveloper.com/design/the-machinations-workshop-exploring-systems-through-play-  
[18] Machinations Flash dependency / legacy constraint  
[19] Daniel Cook, "The Chemistry of Game Design", lostgarden, August 29, 2007 — https://lostgarden.com/2007-08-29/the-chemistry-of-game-design/  
[20] Daniel Cook, motivation maps / "Loop Design and Player Motivation", 2013  
[21] Raph Koster, *A Theory of Fun for Game Design*, Paraglisse/Pax, 2004  
[22] Koster's GDC game-grammar talk reception (via Dormans 2013)  
[23] Stéphane Natkin & David Vega, "Using UML and Formal Semantics to Analyze Adventure Games", 2006  
[24] High-Level Petri Nets for rule-based simulation of loading processes, 2020  
[25] G. Michael Smith, Andrew Nelson & Ian Mateas, "Ludocore: A Platform for Procedural Expression of Game Mechanics", FDG 2010  
[26] Katharine Neil, "Game Design Tools: Evaluation is Key!", 2012  
[27] Robin Hunicke, Marc LeBlanc & Robert Zubek, "MDA: A Formal Approach to Game Design and Game Research", AAAI Workshop on Challenges in Game AI, 2004  
[28] Pérez Domínguez on MDA's missing theory for jumping between M/D/A while designing  
[29] Critiques of MDA linearity/scope (player reshaping of mechanics; post-2004 experiences)  
[30] Lankoski & Holopainen (2017): lack of design language; plurality of frameworks; norms as taste; Jones 1981 method pluralism  
[31] Markus J. P. Björk & Jussi Holopainen, "Game Design Patterns", GDC 2003 Lecture Notes — https://vbkifmc.narcete.re.kr/wCollectionOpen/o_1cphmum2f1l3i1r741kes1jki10696.pdf  
[32] Christopher Alexander, Sara Ishikawa & Murray Silverstein, *A Pattern Language: Towns, Buildings, Construction*, Oxford University Press, 1977, ISBN 0-19-501919-9, 1,141 pp., 253 patterns; *The Timeless Way of Building*, 1979, ISBN 0-19-502402-8  
[33] Holopainen & Björk GDC 2003 notes: 253 patterns in three sets confirmation  
[34] Bernd Kreimeier, "The Case for Game Design Patterns", Gamasutra, March 13, 2002  
[35] Title congestion in the 2002–2003 method debate (three contemporaneous pattern works)  
[36] Kreimeier (2002/2003) on FADTs rewritable into canonical pattern template  
[37] The 400 Project (Barwood GDC 2001 "Four of the Four Hundred"; Falstein "Better By Design", Game Developer Vol. 9 Issue 3, March 2002, p. 26; 112 rules in five years; "Rules Worth Breaking", GDC 2006)  
[38] Five motivations of the patterns method (problem-solving, inspiration, creative tool, peer communication, cross-profession communication)  
[39] Reception & adoption evidence: authors' "Criticism of Patterns" section; refusal of canonical pattern language; success criteria; gdp3 wiki; XML outlook unfulfilled  
[40] Björk, Lundgren & Holopainen, "Game Design Patterns", DiGRA 2003 "Level Up", Tampere, DOI 10.26503/dl.v2003i1.60  
[41] Staffan Björk & Jussi Holopainen, *Patterns in Game Design*, Charles River Media, first published December 20, 2004, 423 pp., ISBN 1584503548  
[42] Game Design Patterns full taxonomy: Activity-Based Framework; four component groups; 12 chapter categories; ~274 patterns; CD-ROM "over 200 patterns"  
[43] The Game Design Patterns template and its descriptive/normative boundary; known uses; implicit design space  
[44] Sus Lundgren & Staffan Björk, Pattern Play workshop series (2004–2012), Tampere  
[45] Empirical base of patterns: ~100 analyzed games; growth from ~30 patterns (early 2003) to over 200  
[46] Joris Dormans, "Design Patterns and Game Design: An Uneasy Relationship?" / FDG DPG 2013 statements on industry reluctance  
[47] Liukkonen et al., GET 2015: fragmentation of pattern libraries, built from 52 sources  
[48] Named critics: Folmer 2006 (heuristics), McGee 2007 (beyond problem–solution pairs), Dormans 2013 (vocabularies/taxonomies)  
[49] Patterns in Game Design (2005) concession: "the choice of the term pattern might be regarded as a mistake"  
[50] Ian Schreiber, review of Patterns in Game Design, July 22, 2007  
[51] Contemporary reader reception (Amazon/Goodreads, pre-2021)  
[52] Absence of pre-2021 studio adoption-rate measurement  
[53] Frank Lantz, "Games, Design, and Software Engineering" / "The Art of Code" — context-bound causal explanations  
[54] "unique and meaningful" experiences — creative-culture value statement  
[55] Ana Kultima, developers' perspectives on game design practice (2015, 2018)
