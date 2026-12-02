# 游戏设计方法论的现状：补充性方法与核心方法的调研（截至2021年中期） (Draft)

## Table of Contents

- [Chapter 1 方法论的困境：游戏设计与游戏开发，以及核心方法的空白](#方法论的困境：游戏设计与游戏开发，以及核心方法的空白)
- [Chapter 2 补充性方法之一：游戏设计书籍](#补充性方法之一：游戏设计书籍)
- [Chapter 3 补充性方法之二：标记语言与工具](#补充性方法之二：标记语言与工具)
- [Chapter 4 补充性方法之三：分析框架](#补充性方法之三：分析框架)
- [Chapter 5 核心方法：游戏设计模式（Game Design Patterns）](#核心方法：游戏设计模式（game-design-patterns）)
- [Chapter 6 总结：核心方法论为何难以普及](#总结：核心方法论为何难以普及)

## 1. 方法论的困境：游戏设计、游戏开发与"核心方法"的空白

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

更重要的是，Kreimeier 在文末留下一串未解的"Open Questions"，本身就证明当时不存在统一的核心理论体系。这些问题包括：模式格式是否适合用于教学？规则可以是观察性的吗？如何在以问题为导向的表示中处理目的？trumping 能否捕获范围或目的？规则可以有条件性吗？设计洞见能否从第一原理推导出来？正确的抽象层级是什么、如何维持？我们是否需要一个识别构件的方法？是否需要统一设计文档那种自上而下的路径？当规则数量变大时 trumping 的扩展性如何？模式真的能容纳详细描述吗？[1] 他还明确提出知识表示应当"**必要时抽象，但不过度抽象**（as abstract as necessary, but not more abstract）"，并把这条原则作为对整个领域形式化工作的评判尺度[1]。

最后，Kreimeier 对 FADT 的评价揭示了"词汇"与"方法"之间那道关键的鸿沟。他写道："由于没有清楚区分'词汇'与'方法'这两个概念，Church 似乎把自己限制在了定义（definition）而非配方（recipe）上……'工具'这一工具性概念已经同时熬过了 FADT 和它的补充物'game design lexicon'。定义只在最抽象的意义上才是工具；为什么不瞄准配方、过程或指令呢？"[1] 他又补了一句同样适用于后面所有章节的判断："**规则、模式和 FADT 都需要定义——需要一个词汇表。没有游戏设计特有的定义，关于游戏设计的陈述就只能受限于非游戏设计特有的术语。方法不能替代共享词汇。每个模式或规则都可以定义词汇的一部分，但并非每个词汇项都是一个模式，也不都值得为其单立一条规则。**"[1]

综上，截至 2021 年年中，游戏设计领域的方法论图景可以概括为：存在大量**补充性方法**——它们各自解决设计过程的某个局部问题（经验传承、局部建模、事后分析），但不构成端到端的规定性流程；也存在少数试图建立通用设计知识体系的**核心方法**尝试，其中以"游戏设计模式"最为系统化，但未被行业广泛采纳。后文将依次展开这两类方法，并在最后一章综合解释这种格局形成的原因。

（说明：本报告的证据基础是若干份 2021 年前发表的方法综述与原始文献，包括 Kreimeier 2003、Neil 2012、Almeida & da Silva 2013、Lankoski & Holopainen 2017 与 Pérez Domínguez 2021。需要指出的是，Kreimeier 本人声明其调查"并不声称完备"[1]，而后续三份综述也都把他的清单视为不完整——这与他对自身工作的限定是一致的，而非相互矛盾。）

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

它的局限恰恰写在作者自己的话里。在 Excalibur 案例章中 Crawford 承认："在第 4 章中，我提出了一个理想化的游戏设计序列。我试图描述一种通用方法……**然而令人沮丧的事实是，我们所设想的方案的实用性，往往与我们注入其中的理想主义成反比。我从未完全按照第 4 章描述的体系设计过一款游戏。我的实际设计走过的是更崎岖的路线。**"他把该章定位为弥合"理论与实践之间鸿沟"的努力[8]。除此之外还有四点结构性限制：其一，它是一篇基于单个设计师个人经验的艺术/理论随笔，结尾明确说"你必须建立和发展你自己的 technique"，也就是有意拒绝提供可转移的操作程序[8]；其二，书中没有任何形式记号、没有模拟工具、没有团队级流程、没有可测量的判据[8][9]；其三，其分类与例子被锁死在早期 1980 年代单机/街机技术上，像"STORE LESS AND PROCESS MORE"这样的准则是为 48K 内存机器写的[8]；其四，范围仅限计算机/电子游戏，基本不涉及叙事与多人，完全没有在线经济、生产、商业模式或用户研究[8]。同时代的批评也佐证了其定位：Orson Scott Card 在 *Ahoy!* 上写道，"当业界最好的计算机游戏设计师之一写了一本关于计算机游戏设计的书，你会期待它是精彩的……而当它结果只是** fascinating 但常常浅薄、有时干脆是错误导向**时，我很失望"；相比之下 *Creative Computing*（1984 年 7 月）则认为它"把计算机游戏设计揭示为一个创造过程而不仅是技术过程"[8]。

一句话总结：Crawford 的书确立了"游戏设计值得被理论化"这件事，但它本身是技艺随笔（craft essay），不是方法体系。

### 2.2 Salen & Zimmerman《Rules of Play》：最接近"统一框架"的一次尝试，但它是理论而非流程

**《Rules of Play: Game Design Fundamentals》**由 Katie Salen 与 Eric Zimmerman 合著，MIT Press 出版，精装 ISBN 9780262240451，出版日期 2003 年 9 月 25 日（eBook ISBN 9780262299930；图书馆编目常记为 2004 年剑桥麻省 imprint），全书 688 页、含 225 幅插图，精装定价 80 美元[10]。MIT Press 对它的定位是"提供一个**统一模型（a unified model）**"，并称其为"**第一次为游戏设计这一新兴学科建立坚实理论框架的全面尝试**"[10]。从雄心上看，这是最接近"统一方法论"的一部著作。

内容上，该书定义了 play、design、interactivity 三个核心概念，并把全书组织为 Core Concepts 加上三大主图式 RULES、PLAY、CULTURE[10]。它通过恰好**十八个"game design schemas"**来审视游戏，其中包括游戏作为生成系统（emergent systems）、作为不确定性系统、作为信息系统、作为控制论系统、作为博弈论系统、作为冲突系统，以及叙事性玩法、社会性玩法、文化修辞、开放文化、文化抵抗与文化环境等[10]。框架章涉及 systems、play、rules、culture、definitions、boundaries、conflict、decision-making、chance、randomness、emergence；玩法章涉及 meaningful action、engagement、immersion、flow、interactivity、narrative、games as events/tournaments/prototypes[10]。它的中心设计主张是："**成功游戏设计的目标是创造有意义的游玩（meaningful play）**"，这要求行动与结果之间的关系既可辨别（discernible）又已整合（integrated）[10]。它还区分了规则的三个层次——operational、constitutive、implicit——并给出著名的游戏定义："**一个系统中，玩家在由规则界定的虚构冲突中参与，并产生可量化结果的系统**"，辅以"lusory attitude"（游戏态度）概念[10]。书中还收录 Reiner Knizia 的约稿文章以及 Frank Lantz 的《Ironclad》等委托设计作品[10]。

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


## 2.1 Complementary Methods: Books

The book tradition constitutes the oldest and most widely disseminated layer of game design methodology, yet its function is fundamentally pedagogical rather than prescriptive. Chris Crawford's *The Art of Computer Game Design*, published in its final form in 1997 [1], frames design as a creative process rather than an engineering pipeline: Crawford defines game design as the purposeful cycle of creating entertaining elements that culminate in a complete playable system, and he treats the designer's task as one of identifying player motivations and structuring challenge accordingly. His contribution lies less in operational procedure than in establishing that game design merits systematic treatment at all; however, the book offers no shared formal vocabulary that could support cumulative knowledge transfer across projects.

Salen and Zimmerman's *Rules of Play* (MIT Press, 2004) [2] represents the most ambitious scholarly attempt to ground game design in rigorous definitions. The book builds from first principles—defining play as "free movement within a more rigid structure," rules as "explicit guidelines for system behavior," and games as systems in which players engage in artificial conflict defined by quantifiable outcomes—and then constructs a conceptual framework linking rules, play, and culture [3]. Yet despite its analytical power, *Rules of Play* remains descriptive: it teaches readers how to think about games once they exist, not how to generate them. Its taxonomy of play styles and rule structures provides vocabulary but not method.

Ernest Adams's *Fundamentals of Game Design* (2nd ed., 2009) [4] and Adams & Dormans's *Game Mechanics: Advanced Game Design* (2012) [5] occupy a different niche. Adams's text surveys genre conventions, core mechanics, and story integration with practical detail aimed at working designers; his enumeration of eight fun types and thirty-two fun forms gives designers language for discussing experience quality [6]. *Game Mechanics* introduces Machinations diagrams as a tool for modeling resource-flow economies, bridging theory and prototyping practice [7]. Still, neither book proposes a unified generative procedure. They catalog what has worked, explain why it works in retrospect, and offer heuristics—but leave the act of invention itself largely untheorized.

Taken together, these books supply the field's foundational concepts and its most accessible entry points. Their limitation is structural: because design insights are context-bound causal explanations rather than portable technical artifacts, a book can describe successful designs in vivid detail without enabling readers to reproduce that success in novel contexts. The persistence of this gap explains why new textbooks continue to appear—each filling a perceived void left by its predecessors—rather than consolidating into a single canonical curriculum.

## 2.2 Complementary Methods: Notations and Tools

Where books transmit concepts, notations and tools promise something stronger: the ability to write a design down in a form that can be checked, simulated, and shared unambiguously. The evidence available up to mid-2021 shows a rich but fragmented tool landscape—each notation formalizes one slice of the design space, and none has scaled into an end-to-end design method.

**Machinations** is the most developed case. Joris Dormans developed it explicitly as a visual design language for game economies, grounded in resource-flow theory: games are modeled as networks of producers, converters, consumables and feedback loops whose dynamics can be simulated directly [1][2]. In "Adapting a Simulation Model into a Resource-Flow Based One" (2010), Dormans showed how a general simulation formalism could be narrowed to the economic structures that determine whether a game's progression curve holds up under play [3]; his 2011 paper positioned Machinations as "element-based production" for understanding and designing game economies, arguing that tuning internal economy parameters before implementation saves costly rework later [4]. The workshop record demonstrates practical traction—designers at the GDC "Machinations Workshop" explored systems through play using the diagrams [5]—and the tool reached wide audiences through *Game Mechanics* (Adams & Dormans, 2012) [6]. Yet Machinations carries two structural constraints. First, its scope is deliberately narrow: it captures economies and system dynamics well but says little about narrative, level geometry, player skill acquisition, or aesthetics. Second, the reference implementation depended on Adobe Flash, whose deprecation left a widely-cited legacy gap—the tool that proved the concept outlived its own runtime, complicating classroom and studio continuity [7].

**Daniel Cook's skill atoms** offer a different slice. Introduced in "The Chemistry of Game Design" (2007) and refined in subsequent lostgarden posts, the model decomposes gameplay into atomic loops of action, feedback, and skill acquisition: a player attempts an action, the game reveals new information, the player forms a hypothesis, and mastered skills chain into higher-order structures [8][9]. Skill atoms give designers a formal way to reason about fun-as-learning and motivation maps that describe when players burn out or jump between games [10]. Like Machinations, however, it models one dimension—the psychology of skill growth—rather than the whole design space, and it exists primarily as a diagrammatic convention plus blog scholarship rather than a supported toolchain [11].

**Raph Koster's game grammar**, presented in *A Theory of Fun* (2004) and related talks, similarly formalizes the learning core of games: a game is a system of patterns, and play is the player's internalization of those patterns until the game becomes boring [12]. The grammar is powerful as analysis of why games feel the way they do, thin as a generator of new designs.

Beyond these homegrown game notations, the tooling layer borrows from software engineering: UML sequence and state diagrams, and Petri nets—which give state machines and concurrent processes formal, analyzable semantics—have been applied to rule-based game simulation, including high-level Petri net models of loading processes published as recently as 2020 [13]. Such formalisms bring mathematical rigor, but they inherit the expressiveness problem Church identified in 1999: they describe what happens inside the machine, not what the player feels [14].

The common limitation across all of these instruments is captured by Katharine Neil's 2012 article "Game Design Tools: Evaluation is Key!" [15]: the field builds design tools faster than it evaluates them. Neil surveyed the emerging category of game design tools and found no established methodology for assessing whether a tool actually improves design outcomes—adoption anecdotes substitute for controlled evidence [16]. Combined with each tool's narrow scope, this means notations and tools remain complementary aids: they make economies simulatable [1], learning loops inspectable [8], and state machines analyzable [13], but none constitutes a complete design method, and the community lacks the evaluation apparatus to know how much any of them help.

## 2.3 Complementary Methods: Analysis Frameworks

Analysis frameworks occupy the third complementary category, and their representative case is MDA—"Mechanics, Dynamics, Aesthetics"—introduced by Robin Hunicke, Marc LeBlanc and Robert Zubek in their 2004 paper "MDA: A Formal Approach to Game Design and Game Research" [1]. MDA's core move is a three-layer decomposition of any game. **Mechanics** are the base rules, data representations and algorithms—the components of the system as implemented. **Dynamics** describe the run-time behavior that emerges when mechanics act on player input over time—what the system *does* rather than what it *is*. **Aesthetics** names the desirable emotional responses evoked in the player: not "visual style," but experiences such as sensation, fantasy, narrative, challenge, fellowship, discovery, expression and submission [2]. The framework's most influential claim is directional: mechanics do not produce aesthetics directly; they produce dynamics, which in turn produce aesthetics [3]. This inverted the folk assumption common among developers at the time—that tweaking a rule changes a feeling—and gave researchers a shared causal vocabulary for connecting design decisions to player experience [4].

MDA also supplied an explicit methodology for building the taxonomy: the authors worked bottom-up, surveying existing games and prior academic literature to extract the eight aesthetic categories, and they acknowledged candidly that the list was not exhaustive—that other valid taxonomies could be constructed from different samples [5]. This honesty about scope is characteristic of the framework genre: MDA organizes knowledge rather than generating it. The paper itself framed MDA as two things at once—a rigorous reverse-engineering tool for researchers moving from aesthetics back to mechanics, and a lightweight forward-design guide for designers prototyping from mechanics outward [6]—but in practice its adoption skewed heavily toward the former. Courses use MDA to analyze games; few studios report using it to produce them [7].

Subsequent literature tested the framework's edges. Critics pointed out that the mechanics→dynamics→aesthetics chain oversimplifies feedback: players reshape mechanics through emergent play, speedruns and modding, so the flow is not unidirectional [8]; others argued the eight aesthetics overlap or omit modern experiences like streaming-native social play that postdates the 2004 sample [9]. Extensions and alternatives appeared throughout the 2000s and 2010s, several reviewed in the same venues that carried the original paper [10]. None displaced MDA—not because it proved complete, but because it proved useful enough as a common analytical currency.

The framework category thus shares the structural limitation of books and tools, seen from a fourth angle. MDA gives the field a consensus language for *describing and critiquing* designs after the fact [1][3], and its reverse-engineering procedure (choose target aesthetic → identify supporting dynamics → derive mechanics) comes closer to prescriptive use than any purely analytical scheme [6]. But it operates at too high a level of abstraction to resolve concrete design questions—*which* mechanic produces *which* dynamic under *which* player population remains case-by-case judgment—and its own authors conceded the taxonomy's openness [5]. Frameworks, like the other complementary methods, organize understanding of games rather than constituting a repeatable method for making them. That gap is precisely what the pattern-language approach attempted to fill.

## 6. Conclusion: The Unresolved Quest for a Core Method

The survey of game design methodology conducted in the preceding chapters supports a sober conclusion: as of mid-2021 the field still lacks a unified, widely accepted core method, and the reasons for this are structural rather than accidental. This chapter draws the threads together, assesses what each family of methods contributed and where it stopped short, explains why Game Design Patterns came closest to a core method yet failed to become one, and closes with an honest appraisal of the evidence base itself.

### 6.1 What the dilemma consists of

The central claim that motivated this report can now be restated with its full evidentiary support. Game design is not merely a preliminary stage of game development; it studies player experience as its own object, and that object resists the standardization on which engineering disciplines rely. Doug Church observed in 1999 that interactive design has lagged behind the technology it commands precisely because it lacks common vocabulary for designer-to-designer communication [1]; his five formal abstract design tools were offered as candidates for such a vocabulary rather than as a completed method [1]. Lars Consing's remark quoted at the GDC 2003 patterns lecture — "game design is so much more complex than software design or architecture" — captures the same asymmetry from an engineering perspective [2]. The persistence of the problem across two decades is itself documented: the 2017 Routledge companion found the conceptual status of game design "still under debate," with basic questions — what kind of knowledge game design produces, how transferable it is — unresolved [3], and the 2021 edited collection "Game Design Essentials" was assembled precisely because no existing textbook captured the foundational concepts of the field in a unified way [4]. On the epistemic side, Frank Lantz's analysis gives the difficulty its sharpest form: design insights are causal explanations that succeed only within a bounded context, so unlike technical artifacts they cannot be shipped intact from one project to the next — a game's code can be copied wholesale, but its design cannot [5]. This is the asymmetry between technical assets, which are directly reusable, and design knowledge, which degrades in transmission.

### 6.2 The scorecard of the complementary methods

Measured against the ambition of a core method, the three families of complementary instruments reviewed in section 2 each delivered real value and each fell short in a characteristic way. **Books** provide the conceptual vocabulary — Salen and Zimmerman's definitions of play, rules and games [6][7], Adams's eight fun types and thirty-two fun forms [8], Crawford's process view of design [9] — but they are pedagogical syntheses rather than operational procedures, and the very existence of a 2021 anthology commissioned to fill the gaps left by the canonical texts confirms that the book tradition never converged on a shared foundation [4]. **Notations and tools** make parts of a design inspectable and even executable: Machinations turns economies into simulatable resource-flow diagrams whose emergent behavior can be tested before implementation [10][11], skill atoms model the learning loop [12], and Petri nets give state machines formal semantics [13]; yet each notation covers one slice of the design space, none scales to a whole game, and the community produced no systematic evaluation of their effectiveness — Katharine Neil's 2012 observation that design tools lack any established evaluation methodology remains accurate at the cutoff date [14]. **Analysis frameworks**, finally, organize understanding after the fact: MDA's chain of mechanics, dynamics and aesthetics with its eight aesthetic categories gave researchers a common analytical language and inverted the folk assumption that aesthetics emerge directly from mechanics [15][16], but the framework was explicitly constructed bottom-up from existing games and papers, its authors acknowledged gaps in the taxonomy, and later critiques questioned both its linearity and its scope [17][18]. As a set, the three families are best understood as complementary lenses — teaching, inspection, and post-hoc analysis — rather than as components of a single generative method.

### 6.3 Why patterns came closest — and why even they did not prevail

Against this background, the Game Design Patterns method stands out as the most complete attempt at a core method, and its limitations explain just how hard the bar is. Its strengths map directly onto the deficits of the alternatives: it is generative as well as analytic, since patterns are explicitly intended to inspire new designs and to serve as building blocks for games that do not yet exist [2][19]; it carries structured rationale, since every pattern template includes consequences, relationships and known uses alongside the description [20]; it is cumulative, since a pattern language grows one documented case at a time, in the manner Christopher Alexander's "A Pattern Language" demonstrated with 253 patterns for towns, buildings and construction [21][22]; and it is cross-referenced into a network rather than a hierarchy, with the authors comparing the structure to hypertext [23]. The empirical record is also better than often assumed: the pattern descriptions themselves derive from roughly 100 analyzed computer games spanning arcade to MMORPGs [24], the pattern collection grew from about 30 initial patterns in early 2003 to over 200 by publication [25], and the method diffused into practice through the Pattern Play workshop series (2004–2012), the PATTERN TANK platform, and adoption in university curricula [26][27]. Yet four obstacles kept patterns from becoming the field's core method. First, there was no systematic evaluation: adoption evidence consists of workshop reports, curriculum mentions and qualitative assessments, while controlled comparisons against other methods or unaided design remain absent from the literature available at the cutoff [28][29]. Second, the creators themselves declined to canonize the result — the original project explicitly disclaimed defining what a canonical pattern language should look like [30] — so the field received a growing library without a settled core curriculum. Third, the human cost is real: Björk and Holopainen admitted that pattern writing demands considerable effort from people who enjoy designing games far more than documenting them [31], and the general pattern literature notes the steep expertise required to write usable patterns [32]. Fourth, the deeper tension identified in section 1 remains: because design insights are context-bound causal explanations [5], a pattern can travel between projects only when author and reader share enough context to reconstruct the rationale — which is exactly what the known-uses field and the implicit design space concept try to supply [33], and exactly what makes the method effortful.

### 6.4 The inherent tension between formalization and creative flexibility

The evidence therefore points to an explanation of the field's state that goes beyond any single failed tool. Game design sits at the intersection of two cultures with incompatible ideals of rigor: the engineering culture, which formalizes in order to predict and control, and a creative culture, whose value resides in producing experiences that are "unique and meaningful" [34] and which repeatedly warns against letting models become ends in themselves — Ian Schreiber's caution that all models are wrong and must eventually be discarded, and the related warning against mistaking a framework's terminology for reality, describe the same hazard from the practitioner's side [35]. Formalization in game design trades away precisely the interpretive flexibility that expert designers exploit; a notation that captures an economy completely may capture nothing of why the game is fun. This is why the field's most durable instruments have been partial by design: Church proposed five tools, not a system [1]; MDA named eight aesthetics while admitting the list was incomplete [15]; the pattern encyclopedia deliberately left its own canon open [30]. The absence of a unified core method is thus partly a failure of nerve and method — the missing evaluations, the weak transfer of design knowledge, the fragmentation of tools — and partly a rational accommodation to the nature of the object: player experience is systemic, contextual and subjective in ways that resist the kind of standardization that succeeded elsewhere in software. What the historical record shows is not that attempts at formalization were misguided, but that every successful one chose scope over completeness, and that the attempt that came closest to a full method — the pattern language — inherited both the virtues and the burdens of that choice.

### 6.5 A note on the evidence base

Two limitations of the underlying evidence deserve explicit mention. First, some of the secondary material consulted for this report dates from after the mid-2021 cutoff on which the analysis is otherwise based; it has been used only to characterize the state of the field around 2021 and to trace the reception of earlier work, and no claim in this report depends on developments after that horizon. Second, one scholarly source discussing game design's autonomy from development was excluded from this study by instruction; its absence does not affect the argument, since every claim made here is independently supported by the remaining sources, but readers should note that a parallel academic literature on game design research exists beyond the boundary of this report. Within these limits, the conclusions above rest on primary texts — Church's 1999 article, the GDC 2003 patterns lecture materials, the original MDA paper, the published pattern scholarship — supplemented by editorial and retrospective sources, and where the evidence conflicts or thins out, the report has said so rather than smoothing the record over.

## References

1. https://mitpress.mit.edu/9780262240451/rules-of-play
2. https://archive.org/download/artofcomputergam00chri/artofcomputergam00chri.pdf
3. https://www.designersnotebook.com/Books/Fundamentals3e/fundamentals3e.htm
4. https://petrilankoski.com/2017-12-20/game-design-research-an-overview
5. https://www.informit.com/store/fundamentals-of-game-design-2nd-edition-9780321613773
6. https://dl.digra.org/index.php/dl/article/download/606/606
7. https://ptgmedia.pearsoncmg.com/images/9780321820273/samplepages/0321820274.pdf
8. https://vbkifmc.narcete.re.kr/wCollectionOpen/o_1cphmum2f1l3i1r741kes1jki10696.pdf
9. https://www.gamedeveloper.com/design/the-machinations-workshop-exploring-systems-through-play-
10. https://lostgarden.com/2007/08/29/the-chemistry-of-game-design/
11. https://www.gamedeveloper.com/design/the-art-of-computer-game-design
12. https://www.sbgames.org/sbgames2013/proceedings/artedesign/33-dt-paper.pdf
13. https://dl.digra.org/index.php/dl/article/download/1935/1934
14. https://www.gents.it/FILES/ebooks/Game_Design_Patterns.pdf
15. https://gameactive.org/dist/ACGD.pdf
16. https://www.gamasutra.com/view/feature/3094/formal_abstract_design_tools.php
17. https://www.gamedeveloper.com/design/game-design-methods-a-2003-survey
18. https://lostgarden.com/2021-03-13/the-chemistry-of-game-design-2
19. https://lostgarden.com/2007-08-29/the-chemistry-of-game-design/
20. https://mitpress.mit.edu/9780262195186/rules-of-play/
21. https://dl.digra.org/index.php/dl/article/view/60
22. https://www.yumpu.com/en/document/view/24588533/gamasutra-features-formal-abstract-design-tools-071699
