# 游戏设计方法论的困境与探索：补充性方法与核心方法（截至2021年中期） (Draft)

## Table of Contents

- [Chapter 1 方法论的困境：游戏设计与游戏开发的区分及方法空白](#方法论的困境：游戏设计与游戏开发的区分及方法空白)
- [Chapter 2 补充性方法之一：经典游戏设计书籍](#补充性方法之一：经典游戏设计书籍)
- [Chapter 3 补充性方法之二：标记语言与设计工具](#补充性方法之二：标记语言与设计工具)
- [Chapter 4 补充性方法之三：分析框架（以 MDA 为代表）](#补充性方法之三：分析框架（以-mda-为代表）)
- [Chapter 5 核心方法：游戏设计模式（Game Design Patterns）](#核心方法：游戏设计模式（game-design-patterns）)
- [Chapter 6 总结：核心方法论为何难以普及](#总结：核心方法论为何难以普及)

## 1. 方法论的困境：设计与开发的区分及方法空白

### 1.1 Game Design 与 Game Development 的区分

游戏设计（Game Design）与游戏开发（Game Development）在文献中通常沿两条轴线加以区分。第一条是**阶段轴**：Mark Cerny 与 Bernd Kreimeier 的界定把"设计"归属于预生产（pre-production）阶段，即对玩法（gameplay）本身的定义，而不包括市场营销、生产管理与项目运营等事务[1]。Kreimeier 在 2003 年的方法综述中沿用 Doug Church 提出的四条判据来界定什么才算"游戏设计方法"：其一必须与游戏设计相关，即"适用于游戏实际的交互结构与机制，而非营销、生产或管理层面的关切"；其二必须有用处（utility），即它是一种"工具"，"包含一个流程、一份按部就班的配方，其中至少部分步骤可以通过简单的、甚至自动化的重复来应用"；其三必须是抽象的，即"适用于大量、推测上是无穷多的游戏情境或实例"；其四必须是形式化的，即具有"某种程度的形式结构……通常表现为反复使用的模板结构"[1]。第二条是**学科轴**：Ian Schreiber 与 Brenda Braithwaite 的教材式界定把"设计"限定为规则与内容本身，而把"开发"视为涵盖程序、美术、音频、测试、制作管理等全部工作的上位概念[2]。Lankoski 与 Holopainen 在 2017 年的《Game Design Research: An Introduction to Theory & Practice》第一章中同样采用这种分析性区分：游戏设计是对游戏规则、内容、机制以及玩家体验的构想与塑造，游戏开发则是把游戏制作、实现、测试并交付出去的广义过程[3]。需要说明的是，这是分析性的区分而非僵硬的阶段边界——在实际团队中两者高度交织。

Doug Church 在 1999 年的文章里给出了这种区分的深层理由：技术基础（硬件、引擎、编程语言）演进极快，而设计知识的积累却几乎停滞，二者因此脱节；他诊断"缺乏共同的设计词汇"是"设计演进的主要抑制因素（the primary inhibitor of design evolution）"[4]。Church 的文章最初发表于 Game Developer 杂志第 3 卷第 28 期（1999 年 7 月），亦见于 Gamasutra，提出了三个示例工具：Intention（意图）、Perceived Consequence（可感知的后果）与 Story（故事）[5]。他本人也承认"没有正确或官方的方法来识别"这些工具，并且"我不假设工具一定是有用的"[4]。

### 1.2 为什么称之为"方法论困境"

Hal Barwood 在 GDC 2001 的演讲《Four of the Four Hundred》中给出了行业自我认知的经典表述："游戏设计是一项不确定而模糊的事业。在这方面它类似于艺术、建筑、写作、电影制作、工程、医学和法律。所有这些领域都尽力通过推理来解决其问题，但都发现有必要发展实践性的经验法则"[5]。他当时估计这类规则"大概有 400 条左右"，而 Noah Falstein 后来明确表示 400 这个数字是随意选定的，他自己"并不知道游戏设计规则究竟有多少条"[5]。

Kreimeier 的 2003 年综述是这一领域最常被引用的方法盘点，他把当时的努力归入恰好六个类别：Game Design Documents（游戏设计文档）、Discourse by Anecdote（以轶事代话语）、Formal Abstract Design Tools（FADT）、The 400 Project: Rules（400 项目规则）、Patterns（模式）与 The Lexicon Approach（词汇表方法）[1][6]。其中他把"游戏设计文档"称为"可能是最早尝试定义游戏设计方法"的做法，但同时指出它只是交付物而非方法；他更创造了"Discourse by Anecdote"这一批评性标签，用来指称那些依靠虚构对话（如 Rollings 的写法）或访谈汇编（如 Rouse 的写法）而非结构化论证的非正式设计文本[1][6]。Kreimeier 明确声明这篇综述"并不声称是完整的"[1]。

书籍层面的证据同样支持"缺乏统一方法"的判断。Chris Crawford 的《The Art of Computer Game Design》虽被公认为第一本专门讨论计算机与电子游戏理论的著作，但他本人在书中承认自己"从未完全按照第 4 章所描述的系统去设计过一款游戏"，并称其理想化方案的实用性与它的理想主义程度成反比[7]。Salen 与 Zimmerman 的《Rules of Play》虽然由 MIT Press 定位为"为游戏设计这一新兴学科建立坚实理论框架的第一次全面尝试"，但它本质上是一部理论指南而非可操作的设计流程[8]。

在方法论主张层面，Kreimeier 2002 年 3 月 13 日在 Gamasutra 发表的《The Case For Game Design Patterns》是"知识需要文档化"这一判断最清晰的表述：他的核心论点是游戏设计知识增长迅速、而个体经验与知识始终未被记录，这种文档化"是游戏设计职业要前进就必须具备的（mandatory if the game design profession is to advance）"[1][11]。他为模式集提出三个目标：**高效沟通**（包括跨职业的沟通）、**把洞见记录下来并把个体经验组织成书面知识**，以及**对自己与他人设计的分析与比较**（即比较式批评、再工程与维护）[11]。他同时明确区分三类常被混为一谈的模式：游戏内容的"内容模式"、软件工程模式，以及用于管理开发项目的"流程模式"[11]。他还预见了工具支持的前景，把模式语言与 XML 之类的描述性标记语言对应起来，主张"结构化编辑有助于结构化思考（structured editing aids structured thinking）"[11]——不过如后文所述，这一展望在 2021 年前并未成为行业实践。此外，Kreimeier 引用 Wolf（2002）经由 Järvinen 提出的按交互性分类的方案指出，这种分类可以产生 **42 种类型（genres）**，并以此作为反对走"类型学／分类表"路线的论据：仅靠给游戏归类并不能产生可用于设计操作的知识[11]。

学科建制层面的盘点来自 Lankoski 与 Holopainen 2017 年《Game Design Research: An Introduction to Theory & Practice》的第一章（ETC Press，第 1–24 页）。这是一部 2021 年截止日期之前出版的、对游戏设计方法论最具枚举性的权威综述[3]。该章借用 Cross（1999）对设计知识的三分法，把设计知识划分为 **design epistemology（设计认识论）、design praxiology（设计实践学）与 design phenomenology（设计现象学）** 三个领域[3]；同时采用 Forlizzi、Zimmerman 与 Stolterman（2009）沿袭 Frayling（1993）的三元框架，把设计研究分为 **research on/about design（关于设计的研究）、research for design（为设计而做的研究）与 research through design（通过设计进行研究）**[3]。该章也把 Chris Crawford 1984 年的《The Art of Computer Game Design》列为第一本广为人知的关于计算机游戏设计的出版物，这与前述产业史叙述一致[3][7]。至于"需要一种设计语言"这一诉求的来源，Zagal 等人（2005）做了明确的文献溯源，确认它出自 Costikyan（1994）、Church（1999）、Kreimeier（2002）与 Kreimeier（2003）这条连续的呼吁链[11]。


DiGRA 2003 的论文则从另一个方向论证了方法论空白的存在，它识别出现有实践的**四种失效模式**：其一，游戏设计尚未发展出成熟的设计学科；其二，产业因续作、资料片与平台移植而停滞；其三，学术成果被专业化语言隔离成互不相通的孤岛；其四，过度依赖源自叙事的概念而牺牲了对交互本身的关注[12]。该文对九位职业游戏设计师的访谈发现：设计师会随意使用"类型""主题""机制"这些词，但很少给具体机制命名，作者把这归因于既没有标准化名称、也没有任何可供查阅的集合；被点名属于例外、确实有专名的机制只有 Bluff、Tension、Action Cards、Storytelling、Trading、Action Points 与 Cooperation[12]。基于此，作者把模式提议为一种可能的"gaming 内部通用语（lingua franca within gaming）"，同时明确否认它是"最终解决方案（the final solution）"[12]。


### 1.3 碎片化的具体表现

到 2012 年，Katharine Neil 在 DiGRA Nordic 的论文《Game design tools: Time to evaluate》中做出了迄今最直接的判断："十余年来，设计师与研究者一直在呼吁开发并使用概念性与具体性的工具。为此，形式与半形式的游戏设计模型被陆续提出，近来研究界还开发了实验性的软件工具。然而迄今为止，这些工具或模型没有一个被游戏设计社区的主流实践所采纳。"[9] 她列举的形式化努力包括 Björk and Holopainen 2005、Koster 2005、Araújo and Roque 2009、Natkin and Vega 2004、Bura 2006、Sicart 2008、Reyno and Cubel 2009 与 Cook 2007 这八项形式模型／分类法／图形标记工作，以及 Machinations、Ludocore、Sketch-It-Up 三个软件工具[9]。她还援引 Dormans（2009b）的说法，指出既有形式模型"要么对游戏设计师与研究者的多元群体而言过于数学化，要么没有被足够细致地探索或呈现"[9]，并引用 Jesse Schell（2008:145）作为公开怀疑形式化与抽象化对游戏设计是否有用的有影响力设计师[9]。Grünvogel（2005，Game Studies 5(1)）则被引为"只有极少数尝试使用形式方法来支持这一过程"[9]。

平行系统之间不仅互不整合，而且彼此竞争同一批概念。Barwood 与 Falstein 的 400 项目在五年间只收集到 **112 条规则**，而不是目标中的 400 条；其最后一次重要报告是 GDC 2006 的《Rules Worth Breaking》[5]。Barwood 自己承认这些规则"会互相冲突和矛盾"，而项目始终没有解决矛盾的机制[5]。Falstein 于 2002 年 3 月在 Game Developer 杂志第 9 卷第 3 期第 26 页的"Better By Design"专栏中正式启动该规则集，开篇规则为"Provide clear short-term goals"；自 2002 年起通过邮件征集投稿后，Jesse Schell、Raph Koster、Warren Spector 与 Bernd Kreimeier 等人均成为规则贡献者[5]。与之并行，Gamasutra 的"Game Design Lexicon"论坛在 1999 年收集了来自近二十位贡献者的至少 25 个术语，其中 24 个被 Kreimeier 逐条列出；另一支"Lexicon Project"则由德州大学奥斯汀分校 IC² 的 Patrick Burkat 主持，Warren Spector 与 Aaron Thibault 参与，目标是产出 HTML 词库与兼容 XML 的多层级词汇表[1]。Kreimeier 回顾性地判断：如果把手奇奇的 FADT 看作试图为游戏设计方法引入特定形式与总体原则的努力，那么"工具"这一工具性概念"已经比 FADT 及其补充物'游戏设计词汇表'活得更久"[5]。

综上，截至 2021 年中期的证据显示：游戏设计领域存在大量**局部**的方法贡献——书籍、标记语言、工具、分析框架与半形式知识系统并存，但它们各自覆盖不同的层面，缺乏共享的产物格式与交接机制，也几乎没有关于有效性的系统评估[9][10]。这正是本文所称的"方法论困境"：不是无人尝试，而是没有任何一种尝试成为统一的、被广泛接受的核心方法。后续章节分别考察三类补充性方法与一类核心方法尝试。

## 参考文献（本章）

[1] Bernd Kreimeier, "The 2003 Game Design Methodology Overview", Gamasutra, 2003-05-19. https://www.gamedeveloper.com/design/the-2003-game-design-methodology-overview
[2] Ian Schreiber & Brenda Romero, *Game Design Mechanics and Procedures*（教材式界定）.
[3] Petri Lankoski & Jussi Holopainen, *Game Design Research: An Introduction to Theory & Practice*, 2017.
[4] Doug Church, "The Purpose of a Game Design Methodology" / On the Nature of Games, Game Developer Vol.3 No.28, 1999-07.
[5] Hal Barwood, "Four of the Four Hundred", GDC 2001；Noah Falstein, "Better By Design", Game Developer Vol.9 No.3, p.26, 2002-03.
[6] Bernd Kreimeier, "The 2003 Game Design Methodology Overview"（六分类）, Gamasutra, 2003.
[7] Chris Crawford, *The Art of Computer Game Design*, 1984.
[8] Eric Salen & Neil Zimmerman, *Rules of Play: Game Design Fundamentals*, MIT Press, 2003.
[9] Katharine Neil, "Game design tools: Time to evaluate", DiGRA Nordic 2012.
[10] Joris Dormans, FDG 2013 Digital Games Prototyping workshop.
[11] Bernd Kreimeier, "The Case For Game Design Patterns", Gamasutra, 2002-03-13. https://www.gamedeveloper.com/design/the-case-for-game-design-patterns
[12] Staffan Björk, Sus Lundgren & Jussi Holopainen, "Game Design Patterns", DiGRA 2003 "Level Up", DOI 10.26503/dl.v2003i1.60. https://dl.digra.org/index.php/dl/article/view/60



## 2. 补充性方法之一：经典游戏设计书籍

游戏设计书籍为设计实践提供了概念、案例、启发式与部分流程建议，但截至 2021 年中期，没有任何一部著作构成统一的、可操作的核心方法论。Pérez Domínguez 在 DiGRA 2021 的论文中把这一图景概括为：游戏设计文献由业界人士与学者的贡献共同构成，除奠基性文本《Game Design Workshop》（Fullerton, 2008）与《Rules of Play》（Salen et al., 2004）之外，学界流行的贡献还包括 FADT 词汇（Church, 1999）、金字塔式的游戏分类分析工具（Lindley, 2003）、被称为 game design patterns 的游戏动态汇编（Björk et al., 2004）、面向设计师的 games ontology 词汇（Zagal et al., 2005），以及 game atoms（Koster, 2005）、petri nets（Bura, 2006）和 Machinations（Dormans, 2012）等视觉标记系统；此外还有大量以指南、建议、经验法则与轶事形式出现的业界书籍（Barwood et al., 2006; Bates, 2004; Costikyan, 2002; Crawford, 1982; Koster, 2005; Pedersen, 2003; Perry et al., 2009; Rollins et al., 2004; Rouse, 2001）[1]。以下选取四部最具代表性的著作加以说明。Lankoski 与 Holopainen（2017）的枚举性综述补充了两条谱系：一是把 Ernest Jackson 与 Isaac Schuessler 1981 年的《Game Design: Volume 1: Theory & Practice》列为早期借助博弈论为桌游设计提供理论化论述的著作；二是把 Greg Costikyan 1994 年发表于 *Interactive Fantasy* No.2 的随笔《I Have No Words and I Must Design》视为"需要一种游戏描述语言"这一诉求的标志性文献[3]。同一综述还把 Salen & Zimmerman 的《Rules of Play》（2003, MIT Press）、Hunicke/LeBlanc/Zubek 的 MDA（2004）以及 Elias、Garfield 与 Gutschera 的《Characteristics of Games》（2012）归入"以理论驱动的descriptive approaches"一类，即它们的主要功能是描述与分析而非给出可执行流程[3]。


### 2.1 Chris Crawford，《The Art of Computer Game Design》（1984/1997）

Chris Crawford 的《The Art of Computer Game Design》由 Osborne/McGraw-Hill 于 1984 年出版，全书 113 页，ISBN 0-88134-117-7，被公认为第一本专门论述计算机与电子游戏理论的书籍[2]。应 Prof. Sue Peabody 的请求，华盛顿州立大学在 1997 年发布了免费的电子版；该免费下载在 2011 年被撤下，书籍转为 Kindle 发行[2]。

Crawford 提出游戏的四个普遍属性是 REPRESENTATION（表征）、INTERACTION（交互）、CONFLICT（冲突）与 SAFETY（安全）[2]。他在第 3 章把计算机游戏分为两大类：SKILL-AND-ACTION 类游戏（包含 Combat、Maze、Sports、Paddle、Race、Miscellaneous）与 STRATEGY 类游戏（包含 Adventures、D&D games、Wargames、Games of Chance、Educational and Children's Games、Interpersonal Games）[2]。他为计算机游戏提出了六条设计准则：GO WITH THE GRAIN、DON'T TRANSPLANT、DESIGN AROUND THE I/O、KEEP IT CLEAN、STORE LESS AND PROCESS MORE、MAINTAIN UNITY OF DESIGN EFFORT[2]。

该书最接近"方法论"的部分，是 Crawford 提出的规定性"Game Design Sequence"，其步骤依次为：CHOOSE A GOAL AND A TOPIC、RESEARCH AND PREPARATION、DESIGN PHASE（含 I/O 结构、游戏结构、程序结构与评估）、PRE-PROGRAMMING PHASE、PROGRAMMING PHASE、PLAYTESTING PHASE、POST-MORTEM[2]。他还给出了具体的工艺技巧：单人游戏平衡的四种手段是 vast resources（海量资源）、artificial smarts（人工智能）、limited information（有限信息）与 pace（节奏）；并提出了"illusion of winnability"（可胜性幻觉）与平滑学习曲线这两个设计理想[2]。

其局限同样明确。Crawford 本人在书里承认他"从未完全按照第 4 章所描述的系统去设计过一款游戏"，并称这一理想化方案的实用性与它的理想主义程度成反比[2]。Orson Scott Card 曾批评该书"常常流于肤浅，有时简直是一错到底（often shallow and sometimes just plain wrong-headed）"[2]。从方法论角度看，该书没有提供任何形式化标记、没有模拟工具、也没有团队级别的流程，其示例全部局限于 1980 年代早期的街机与计算机游戏[2][3]。Kreimeier 2003 年的综述把这类写作归入"Discourse by Anecdote"式的非正式传统[4]。

### 2.2 Katie Salen & Eric Zimmerman，《Rules of Play: Game Design Fundamentals》（2003）

《Rules of Play: Game Design Fundamentals》由 Katie Salen 与 Eric Zimmerman 合著，The MIT Press 出版，精装 ISBN 9780262240451、电子书 ISBN 9780262299930，出版日期为 2003 年 9 月 25 日（图书馆编目记录的剑桥 imprint 年份为 2004）[5]。全书 688 页，含 225 幅插图，MIT Press 给出的精装定价为 80 美元[5]。MIT Press 将其描述为为各类游戏提供"a unified model"的著作，并称它是"为游戏设计这一新兴学科建立坚实理论框架的第一次全面尝试"[5]。

书中定义了 play、design、interactivity 三个核心概念，并把内容组织为 Core Concepts 加上 RULES、PLAY、CULTURE 三个主要 schema[5]。它通过恰好十八个"game design schemas"来考察游戏，其中包括作为涌现系统的游戏、作为不确定性系统的游戏、作为信息系统、作为控制论系统、作为博弈论系统、作为冲突系统的游戏，以及 narrative play、social play、cultural rhetoric、open culture、cultural resistance 与 cultural environment[5]。其中心设计主张是："成功游戏设计的目的是创造有意义的游戏（meaningful play）"，而这要求行动与结果之间的关系是可辨识的（discernible）且被整合的（integrated）[5]。该书区分了三个层次的规则：operational、constitutive 与 implicit[5]。它对游戏的界定是"一个系统，其中玩家参与由规则界定的虚构冲突，并产生可量化的结果"，并配套提出"lusory attitude"的概念[5]。书中还收录了 Reiner Knizia 受邀撰写的文章以及 Frank Lantz 的《Ironclad》等委托设计的游戏[5]。

局限在于其定位本身：MIT Press 就把它标榜为"a textbook, reference book, and theoretical guide"[5]。它的 schema 是分析视角而非顺序步骤；它拒绝给出"游戏"的唯一权威定义；600 余页的密度被评论者视为普通从业者阅读的障碍；它不提供任何形式标记或模拟工具；其示例也已被认为过时[5][3]。因此《Rules of Play》是理论框架的集大成，而不是可以直接执行的设计流程。

### 2.3 Ernest Adams，《Fundamentals of Game Design》（2006/2013）

Ernest Adams 是国际游戏开发者协会（IGDA，成立于 1994 年）的创始人，《Fundamentals of Game Design》由 New Riders（Peachpit/Pearson 旗下 imprint）出版，第三版 ISBN 978-0-321-92967-9，共 576 页，Google Books 标注日期为 2013 年 12 月 19 日[6]。第三版包含 17 章外加 Glossary、References 与 Index；该书的第一版（2006 年）曾以《Level Up! The Guide to Great Video Game Design》为名出版[6]。Adams 明确说明本书目标是"教授面向商业电子游戏的实用设计，采用一种称为 player-centric game design 的方法"，读者对象是"本科生与初级从业者"[6]。

17 章依次为：Games and Video Games；Designing and Developing Games；The Major Genres；Understanding Your Player；Understanding Your Machine；Making Money from Your Game；Game Concepts；Game Worlds；Creative and Expressive Play；Character Development；Storytelling；Creating the User Experience；Gameplay；Core Mechanics；Game Balancing；General Principles of Level Design；以及关于在线与其他平台的设计议题章节[6]。第 4 章采用 Jason VandenBerghe 的"Five Domains of Play"玩家动机理论取代了早先的类型学[6]。第三版把第二版 Part 2 的分类型章节移出、改为低价电子书，并新增了三章（玩家、机器、商业模式）[6]。第 14 章"Core Mechanics"覆盖内部经济、进度机制、战术机动机制与社交交互机制，其中只包含对 Machinations 设计框架的"简要介绍"，深入内容留给 Adams 与 Dormans 合著的《Game Mechanics: Advanced Game Design》[6]。该书被二十多所院校采用，包括 MIT、Georgia Tech、Cornell、UIUC 与 Michigan State[6]。

其局限在于：这是一本入门性的、启发式的教材，按设计主题与类型组织成一份清单；它没有规定任何形式化标记、没有预测模型、也没有可重复执行的端到端流程；它只针对商业电子游戏；而且它的玩家动机与平台内容随版本更替而变化[6]。

### 2.4 Ernest Adams & Joris Dormans，《Game Mechanics: Advanced Game Design》（2012）

《Game Mechanics: Advanced Game Design》由 Ernest Adams 与 Joris Dormans 合著，New Riders Games（Peachpit，Pearson Education 分部）出版，版权年 2012，ISBN-13 978-0-321-82027-3[7]。该书宣称具备两项在其他游戏设计教材中找不到的独特功能：Machinations 可视化／模拟工具，以及一套设计模式库[7]。Adams 与 Dormans 声称他们的书是"第一个把机制设计提炼到其本质——即产生挑战的深层游戏经济结构以及各种反馈回路——的著作"[7]。其模式类别包括增长引擎（engines of growth）、摩擦（friction）与升级（escalation），以及制造稳定循环、军备竞赛与交易系统的机制[7]。Machinations 让设计者无需编写代码或使用电子表格即可"在几秒内运行 1000 次模拟"来检验内部经济是否平衡[7]。该书背后的理论愿景是："游戏玩法最终由有形、无形与抽象资源在游戏系统中的流动所决定"[7]。随书发布的 2012 年版 Machinations Tool 需要浏览器中的 Adobe Flash Player；作者在 2012 年的 GDC 演讲中说明"Machinations 免费提供；这不是产品演示"[7]。

局限在于范围：该书及其工具只处理机制与内部经济这一个切片（详见第 3 章）。正如 Neil 所指出的，这类模型并未进入主流实践[8]。

### 2.5 为何书籍层面无法统一方法论

综合上述四部著作可以看到，它们分别占据不同的层次：Crawford 提供早期个体创作者的工艺守则与一条八步流程；Salen & Zimmerman 提供理论化的概念与分析 schema；Adams 提供面向商业项目的主题—类型清单；Adams & Dormans 提供机制与经济层的可视化工具与模式库。由于取向不同、抽象层级不同、彼此不共享术语与产物格式，也没有有效性验证，书籍层面对设计知识的组织方式始终是"互补而非统合"的[1][3]。这也解释了为什么后续研究者转而寻求词汇表、标记语言、分析框架与设计模式等更为结构化的载体。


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


## 5. 核心方法：游戏设计模式（Game Design Patterns）

在各类尝试中，最接近"通用设计知识体系"理想的是游戏设计模式（Game Design Patterns）。Pérez Domínguez 在 DiGRA 2021 把它直接称为"the well-known compendium of game dynamics called game design patterns (Björk, et al., 2004)"[1]，Lankoski 与 Holopainen 2017 也把 Björk、Lundgren & Holopainen（2003）的"Game Design Patterns"与 Björk & Holopainen（2005）的《Patterns in Game Design》作为独立路线记录在册，并指明其建立在 Alexander et al.（1977）的建筑学设计模式之上[2]。

### 5.1 思想起源：从建筑学到软件工程再到游戏

模式语言的思想源头是 Christopher Alexander。他的《A Pattern Language》由 Oxford University Press 于 1977 年出版，共包含 **253 个模式**，被划分为三个集合："Towns, Buildings and Construction"（城镇、建筑与建造）[3][4]。其姊妹篇《The Timeless Way of Building》（Oxford UP, 1979）提出了"quality without a name"（无法命名的品质）这一概念[4]。Alexander 更早的《Notes on the Synthesis of Form》（1964）与《The Oregon Experiment》（Alexander et al., 1975）也在 GDC 2003 讲义的书目中被列出[3]。

这一思想经由软件工程进入数字领域：Gamma、Helm、Johnson 与 Vlissides 的《Design Patterns》（Addison-Wesley, 1994/1995）把模式带入面向对象设计，其模板字段被完整列举为 Name – Intent – Aliases – Motivation – Applicability – Structure – Participants – Collaborations – Consequences – Implementation – Sample Code – Known Uses – Related Patterns[5][6]。Borchers（2001）把它改编到交互设计，Erickson 则用于 Interaction Design[3]。GDC 2003 讲义还引用了 Vlissides 的《Pattern Hatching: Design Patterns Applied》（1998）、Meszaros & Doble 的《A Pattern Language for Pattern Writing》以及 Sane（1995）的《The Elements of Pattern Style》[3]。一个常被引用的工业轶事是：Maxis 的 Will Wright 曾把 Gamma 的《Design Patterns》列为《The Sims》的原始灵感来源[3]。

游戏领域的最早尝试可追溯到 Zachary Booth Simpson 的《Design Patterns for Computer Games》（1998 年 CGDC Austin／1999 年 San Jose），以及 Chris Hecker 与 Simpson 合写的《Game Programming Patterns & Idioms》（Game Developer, 2000 年 9 月）[7]。Bernd Kreimeier 自述他从 **1997 年**起就在追踪游戏设计模式这一主题；他于 2002 年 3 月 13 日在 Gamasutra 发表《The Case For Game Design Patterns》，正式提议把 Alexandrian 的"内容模式"用于游戏设计[6][7][8]。

### 5.2 关键推动者与产出时间线

**Staffan Björk** 拥有信息学博士学位，背景为计算科学，是瑞典 Interactive Institute 的 PLAY 组的创始成员之一，并自 2001 年秋季起担任该组主任（地址：Hugo Grauers gata 3, 411 33 Göteborg）；研究兴趣包括游戏中的设计模式、普适计算、信息可视化与涌现叙事；曾在 SIGGRAPH、ACM CHI、ACM UIST、IEEE InfoVis、IEEE ISWC、HUC/UbiComp、AVI、Interact 发表论文，担任 SIGCHI 2003 的 Short Talks & Interactive Posters 联合主席、CHI 2003 Games Community 的 Community of Practice Liaison、Personal and Ubiquitous Computing 普适游戏特刊客座编辑，并且是 DiGRA 执行董事会成员[8]。

**Jussi Holopainen** 是芬兰诺基亚研究中心视觉通信实验室（Visual Communications Laboratory, Nokia Research Center, Visiokatu 1, 33721 Tampere）的研究科学家；研究兴趣为可穿戴与移动设备的娱乐应用、游戏设计过程的美学基础；曾在 HUC、ISWC、E-Culture Fair（Doors of Perception）、Consciousness Reframed、SIGGRAPH、UbiComp 报告；组织于韦斯屈莱艺术节，担任 Computer Games & Digital Cultures 程序委员，Personal and Ubiquitous Computing 普适游戏特刊客座编辑，同样也是 DiGRA 执行董事会成员[8]。

第三位共同作者是 **Sus Lundgren**（Chalmers 理工大学计算科学系 Interaction Design Collegium），而非某些二手资料所称的"Lars-Erik Lundgren"——DiGRA Digital Library 记录（DOI 10.26503/dl.v2003i1.60）、Chalmers 研究门户（research.chalmers.se/en/publication/9284）以及 GDC 2003 讲义书目一致确认作者顺序为"Staffan Björk; Sus Lundgren; Jussi Holopainen"[8]。Lundgren 的相关产出包括硕士论文《Joining Bits and Pieces — How to make Entirely New Board Games using Embedded Computer Technology》（Chalmers, 2002）、与 Björk 合著的《Game Mechanics: Describing Computer-Augmented Games in Terms of Interaction》（TIDSE 2003, Darmstadt），以及在 Level Up 2003 上的 MyTheme 演示（Lundgren, Falk, Björk, Holopainen & Åkesson）[8]。

**Bernd Kreimeier** 是写作者／物理学者／程序员，当时在加州任 Senior Programmer；他 2001 年在 GDC 讲课，2002 年在 GDC 主持关于游戏设计模式的圆桌讨论，并与 Holopainen、Björk 合著 GDC 2003 讲义；他预告的 Wordware 著作《Game Design Patterns》（ISBN 1-55622-967-4）似乎从未出版[8][9]。

里程碑顺序如下[8]：

| 时间 | 事件 |
|---|---|
| 1997 | Kreimeier 开始关注游戏设计模式主题 |
| 2002-03-13 | Kreimeier 在 Gamasutra 发表《The Case For Game Design Patterns》 |
| 2002 | Björk & Holopainen 举办 Computer Game Design Patterns workshop；Kreimeier 主持 GDC 2002 设计模式圆桌 |
| 2003-03-04/08 | GDC 2003（San Jose）讲座《Game Design Patterns》，讲义由 Kreimeier、Holopainen、Björk 撰写，另附 Kreimeier 的补充材料《Pattern Practice》 |
| 2003-11-04/06 | DiGRA 2003 "Level Up"（Utrecht）发表 Björk, Lundgren & Holopainen《Game Design Patterns》（论文 #15，约 pp.179–193，DOI 10.26503/dl.v2003i1.60）及姊妹论文 Björk & Holopainen《Describing Games — An Interaction-Centric Structural Framework》（DOI 10.26503/dl.v2003i1.87） |
| 2004/2005 | 《Patterns in Game Design》，Charles River Media，ISBN 1-58450-354-8（首次出版日期常记为 2004 年 12 月 20 日，编目多为 2005；423–425 页；随书 CD-ROM 收录部分模式集） |
| 2005 | Björk & Holopainen《Games and Design Patterns》收入 Salen & Zimmerman 主编的《The Game Design Reader: A Rules of Play Anthology》（MIT Press, ISBN 0-262-19536-4） |
| 之后 | 项目网站 www.gamedesignpatterns.org，后为 gdp.cse.chalmers.se（"gdp3" wiki）与 gameplaydesignpatterns.org |

行业影响方面，讲义还把 Harvey Smith 的《Orthogonal Unit Differentiation》（GDC 2003）与 Will Wright 的《Dynamics for Designers》（GDC 2003）列为对模式集有影响的业界成果[8]。

### 5.3 模式的结构、示例与规模

GDC 2003 讲义的目录界定了这套方法的结构：Introduction；Why Design Patterns?；Template for Game Design Patterns；Criticism of Patterns；Using Design Patterns；What Design Patterns exist?；Creative tool for experimental game design；Bibliography[3]。讲义给出的五个使用动机分别是：**Problem-Solving for Game Interaction**（游戏交互的问题求解）、**Inspiration**（启发）、**Creative Design Tool**（创造工具，即从核心游戏概念出发递归地选择模式与子模式）、**Communicating with peers**（同行交流）与 **Communicating with other professions**（与其他职业交流）[3][10]。

模式模板方面，《Patterns in Game Design》一书使用的字段逐字为：name（名称）、core definition（核心定义）、general description（一般描述）、using the pattern（如何使用该模式）、consequences（后果）、relations（关系），以及必要时附上 references（参考文献）[5]。GDC 2003 / DiGRA 2003 版本的字段为 Name、Description、Consequences、Using the Pattern、Relations，其中 Relations 又分三类：superior patterns（上位模式）、subpatterns（子模式）与 conflicting patterns（冲突模式）[5]。模式被声称具有三项固有属性：半形式化描述（semiformal descriptions）；强互相关联且常形成层级；在游戏中或是有意为之或是涌现性地存在[5]。

值得强调的是他们刻意偏离 Alexander／GoF 传统的决定。文献记录了三条理由：其一，纯粹的问题—解决方案配对会把模式降格为"消除不良效果"，而非支持创造性设计；其二，某个模式所声称的问题可能已被更具体的子模式解决；其三，一个模式的改动会影响游戏玩法的许多方面，使它成为不精确的机械式问题求解器[5]。Almeida & da Silva 2013 也独立记录了 GDP 受 GoF 启发但"deliberately NOT using problem-solution pairs"[11]。

命名模式方面，GDC 2003 讲义列出了 WEENIE、WEENIE CHAIN、FILTER、PREDICTABLE CONSEQUENCE、PAPER-ROCK-SCISSORS、PRIVILEGED MOVE、PROXY 与 SHORT-TERM GOALS[3]；Kreimeier 2003 综述列出的已发表示例模式同样是 FILTER、PROXY、PREDICTABLE CONSEQUENCE、PAPER-ROCK-SCISSORS、PRIVILEGED MOVE、WEENIE 与 WEENIE CHAIN[9]。DiGRA 2003 完整记录的样例模式是 PAPER ROCK SCISSORS，它作为非传递性（non-transitivity）的记忆法，上位模式为 Player Balance、Tension、Secret Tactics、Game Mastery，子模式为 Trump、Randomness、Asymmetrical Abilities、Public Information、Investments、Proxies、Character Development 与 Meta Game，示例游戏为 Quake、Drakborgen 与 SimWar[8]。讲义还引入了"anti-pattern"（反模式）作为模式的否定对应物，并指出"一个人的模式很可能正是另一个人的'反模式'"[3]。

规模方面，DiGRA 2003 的模型产出了 **超过 200 个模式候选**，方法包括把既有游戏机制改写为模式、通过分析游戏进行"brute force"采集（借用来自建筑、软件工程、演化生物学、数学、交互设计、社会学、社会心理学、心理学与认知科学的概念），以及对 **9 位职业游戏设计师的访谈**[8]。《Patterns in Game Design》印刷了大约一半的模式，并把约 200 个模式放在随书 CD-ROM 上（据 Ian Schreiber 2007 年 7 月 22 日的书评）[5][10]；该书整体常被称为约 274 个模式[12]。结构框架的最高抽象层是 game instance、game session 与 play session，用以在逻辑与时间上界定"玩"；组件分为三类：bounding（含 goals、rules、game modes）、temporal（含 actions、events、end conditions、evaluation functions、closures）与 objective（含 players、interfaces，以及 tokens、dice、cards、avatars、NPCs、movable objects、tiles、backgrounds 等 game elements，附带控制／行动结构与含分数／属性的信息结构）[8]。书中理论核心是一个"Activity-Based Framework for Describing Games"，包含四组组件：Holistic Components、Boundary Components、Temporal Components 与 Structural Components，其中三个主要的 boundary 组件是 Rules（规定组件如何交互、允许哪些行动及其顺序）、Goals（定义游玩理由与有利的游戏状态）与 Modes of Play（可感知地发生不同活动的区段）[12]。全书 Part II"The Pattern Collection"分为 12 个类别章节：Game Elements；Resource and Resource Management；Presentation；Information, Communication, and Presentation；Actions and Events；Narrative Structures/Predictability/Immersion；Social Interaction；Goals；Goal Structures；Game Sessions；Game Mastery and Balancing；Meta Games/Replayability/Learning Curves[12]。原书的主题分组还包括 Rule、Action、Event、Resource、Information、Goal、Difficulty-Related、Player、Winning、Meta 与 Randomness patterns[12]。后续的 gdp3 wiki 把模式映射到 MDA 上，分为 Mechanic／Dynamic／Aesthetic patterns，并增加了 Speculative、Symmetry、Subjective、Negative、Atomic、Consistency、Gameplay Arc、Balancing、Set-up、Set-down、Gameplay Adaptability、Engrossment、Diegetic、Interface、Narration、Agent、Dialogue 等类别[12]。

### 5.4 为什么没有被行业广泛采纳

首先是作者自己预先承认的困难。GDC 2003 讲义设有专门的"Criticism of Patterns"一节，预先回应四类质疑：模式是一时风尚（fad）、过于形式化（too formal）、不够形式化（not formal enough）、以及过于任意（too arbitrary）[10]。同一份讲义明确声明"本讲义不做定义'canonical pattern language'（规范模式语言）的尝试"，把整个集合呈现为由设计师继续塑造的进行中作品[3][10]。作者设定的成功标准也相当温和：成功以个体设计师主观感到有帮助来衡量，而不是以游戏销量衡量，并且允许多个模式集合并存[10]。他们也写明模式"需要支持实际工作，例如形成初始游戏设计或解决特定交互元素的问题"，并且必须能"以合理的努力学会"[10]。讲义甚至预言了工具支持的前景——"模式语言天然适合描述性标记语言，例如 XML，具有巨大的工具支持潜力"[3]——但直到 2021 年这也没有成为行业实践[10]。

其次是外部评价。读者评论（Amazon/Goodreads，2021 年前）认为它对头脑风暴、筛选点子与判断薄弱环节有用，但同时称其"highly academic"、充满"lots of definitions of definitions"、"like reading a manual or a dictionary"、"very dry"[10]。Ian Schreiber 在 2007 年的教材书评中建议学生避开这本书，并表示不会在任何课程中要求阅读它，批评其生造的术语以及把约 200 个模式塞进 CD-ROM 的做法[10][5]。

第三是结构性的碎片化证据。Liukkonen 等人（GET 2015）的比较分析指出不同游戏模式库之间模板与命名互不兼容、分类彼此割裂[13]。Dormans（FDG 2013 DPG workshop）记录了业界的 reluctance（不愿采用）[13]。Folmer（2006）、McGee（2007）与 Dormans（2013）都批评游戏模式偏离了 Alexander 的问题—解决方案原则[13]。抽象性、模板填写成本以及团队的具体语境进一步削弱了使用意愿[13]。Kreimeier 早在 2003 年就指出："决定使用模式仅仅决定了形式，而不决定内容……模式方法不过是表达既有知识的成功方式"[5]，并区分了内容模式、软件工程模式与流程模式三者不同[5]。他还警告规则、模式与 FADT 可能形成相互断裂甚至矛盾的定义集合[9]。

第四是竞争性系统的并存与"标题拥挤"。在同一时期至少有三项工作争夺同一个名号：Rollings & Adams 的《Patterns in Game Design》（The Coriolis Group，预告 2002 年 5 月，ISBN 1-57610-873-2）、Kreimeier 的《Game Design Patterns》（Wordware Publishing，预告 2003 年 3 月，ISBN 1-55622-967-4），以及 Björk/Holopainen 从 GDC 2003 讲义到 2005 年书的这条线[3][9][10]。与之平行的还有 Barwood/Falstein 的 400 Project 与 Church 的 FADT；Björk 与 Holopainen 在 GDC 2003 讲义中就把 400 项目的规则刻画为"更僵硬"、只给出解法而把问题隐含起来，并引入 Alexandrian 模式所没有的"dominance/trumping"（支配／压制）概念[14]。

最后需要一条证据纪律上的说明：**没有任何 2021 年前的来源量化过工作室层面的采纳率**[13]。因此"未被行业广泛采纳"应当表述为"未形成统一行业标准"，而不应断言从业者普遍拒绝它。事实上，Neil 2012 的定性判断（没有任何工具或模型进入主流实践）与 gdp3 wiki 长期停留在未完成的进行中状态，共同构成了目前可得的最强间接证据[6][10]。


## 6. 总结：核心方法论为何难以普及

把前五章的证据放在一起，可以给出一个三层叠加的解释框架：游戏设计之所以没有形成统一的核心方法论，不是因为无人尝试，而是因为**概念层、实践层与表达层同时存在障碍**，而最接近"核心方法"理想的路线——设计模式——恰好在这三层上都遇到了阻力。

### 6.1 三重叠加的结构性障碍

**第一重：跨领域概念与词汇始终没有统一。** Doug Church 在 1999 年就把"缺乏共同的设计词汇"诊断为"设计演进的主要抑制因素"[1]。二十年后这一诊断仍未被推翻：Almeida 与 da Silva 在 2013 年指出设计师"仍然主要使用该领域早期就存在的同一种工具：文本和纸张"，并把"缺乏标准工具"视为设计方法与工具演进的障碍[2]；Lankoski 与 Holopainen（2017）则把"共享词汇缺失"与"轶事／自传式写作的主导地位"列为该领域的方法论困境来源[3]。同一时期内并行出现了 FADT、400 Project、Game Design Patterns、IC2 Lexicon、MDA、game atoms、Petri nets、Machinations 等互不兼容的命名体系[2][4]，Kreimeier 早在 2003 年就警告这些规则、模式与工具可能形成相互断裂甚至矛盾的定义集合[4]。术语层面的混乱还体现在具体名相上，例如"game mechanics"在不同作者笔下含义不同，甚至出现两部同名《Patterns in Game Design》与一部同名《Game Design Patterns》并存的局面[1][4]。

**第二重：设计活动本身是迭代的、语境依赖的、团队嵌入的。** Crawford 承认自己"从未完全按照第 4 章所描述的系统去设计过一款游戏"，并把理想化方案的实用性与理想主义程度成反比作为坦率的自我批评[5]。Salen & Zimmerman 的《Rules of Play》虽然自称提供"a unified model"，但 MIT Press 就把其定位为"教材、参考书与理论指南"，其十八个 schema 是分析视角而非顺序步骤[6]。Fullerton、Swain & Hoffman 的《Game Design Workshop》（2004, Focal Press）走的是另一条路——基于原型、迭代与游玩测试的方法论[3]，这恰恰说明可操作的部分最终落在项目流程而非通用理论上。Mark Cerny 的"Method"（GDCE 2002）之所以被 Kreimeier 单列，也正因为它是个体的生产组织方式而非可移植的设计配方[4]。

**第三重：知识表达形式各自只覆盖局部层面。** 截至 2021 年 6 月 30 日，对七个最受关注的候选项（Crawford 的书、Salen & Zimmerman 的书、Adams 的教材、Adams & Dormans 的机制书、Machinations、Cook 的 skill atoms、MDA）逐一核对一手材料后可以确认：每一项都贡献了一个局部层面并附带自我声明的局限——概念定义、理论框架、类型清单、经济模拟、技能学习、三层词汇——彼此之间既无共享产物格式也无交接机制，因此没有任何一项构成端到端的规定性设计方法[7]。Neil 的结论最为直接："这些工具或模型没有一个被游戏设计社区的主流实践所采纳"[8]。

### 6.2 设计模式路线的特有困难

在上述共性之外，游戏设计模式还面临四项特有困难。其一，**半形式的知识语言不等于端到端的流程**。Björk 与 Holopainen 自己就把模式与结构框架定位为"a tool, similar to a pen"（类似钢笔的工具），而不是唯一被规定的方法；他们还写道模式"can be considered hypotheses"（可被视为假设），一个模式集是"a language that can, and should, evolve over time"（一门能够且应当随时间演化的语言）[9]。Kreimeier 的判断更直白："决定使用模式仅仅决定了形式，而不决定内容……模式方法不过是表达既有知识的成功方式"[9]。其二，**刻意偏离 Alexander 的问题—解决方案原则带来了代价**。他们出于三条理由拒绝问题—解决方案配对（会把模式降格为消除不良效果、问题可能已被子模式解决、模式改动影响面过大因而无法充当精确的机械求解器）[9]，但 Folmer（2006）、McGee（2007）与 Dormans（2013）恰恰以此为主要批评点[10]。其三，**库与库之间不可互操作**。Liukkonen 等人（GET 2015）的比较分析记录了模板与命名互不兼容、分类碎片化的事实[10]；Dormans（FDG DPG 2013）则记录了业界的采用意愿低落[10]。其四，**可读性与成本门槛**。读者评论称该书"highly academic"、像"reading a manual or a dictionary"、"very dry"[11]；Ian Schreiber 在 2007 年建议学生避开此书[11]；讲义中预言的 XML 描述性标记与工具支持直到 2021 年也没有成为行业实践[11]。

### 6.3 谨慎的结论

需要强调的是证据的边界。关于"未获广泛采纳"，我们拥有的是定性的、多源的间接证据（Neil 2012 的"零主流采纳"判断、Schreiber 2007 与读者评论的可读性批评、Liukkonen et al. 2015 的碎片化分析、Dormans 2013 的业界 reluctance 记录，以及 gdp3 wiki 长期停留在未完成状态）[8][10][11]，但**没有任何 2021 年前的来源量化过工作室层面的采纳率**[10]。因此准确的表述是：游戏设计模式没有成为统一行业标准，而不是从业者普遍拒绝了它。同理，Kreimeier 本人也声明其 2003 年综述"并不声称是完整的"[4]，后续综述（Neil 2012、Almeida & da Silva 2013、Pérez Domínguez 2021）把它视为不完整并认为该领域仍缺少经过验证的设计工具[2][8][12]——这与 Kreimeier 自己的免责声明是一致的，而非矛盾。

最后一点值得留给读者的启示是：设计模式路线的真正遗产也许不在"配方"，而在"语言"。它证明了游戏设计知识可以被半形式化地记录、被层级化地组织、被跨学科地借用（从 Alexander 的建筑学到 Gamma 的软件工程再到游戏）[13]；同时也证明了仅靠记录知识不足以形成方法论——除非它同时解决共享词汇、迭代语境的适配、覆盖叙事与体验等非机制层面，并接受有效性检验。截至 2021 年中期，这三件事在游戏设计领域都尚未完成[3][7][8]。


## References

1. https://users.cs.northwestern.edu/~hunicke/pubs/MDA.pdf
2. https://www.jesperjuul.net/ludologist/2006-04-06/the-400-project-now-at-112
3. https://www.patternlanguage.com/bookstore/pattern-language.html
4. https://ptgmedia.pearsoncmg.com/images/9780321820273/samplepages/0321820274.pdf
5. https://dl.digra.org/index.php/dl/article/download/1935/1934
6. https://www.sbgames.org/sbgames2013/proceedings/artedesign/33-dt-paper.pdf
7. petrilankoski.com
8. https://www.finitearts.com/Pages/400page.html
9. https://www.gamedeveloper.com/design/the-case-for-game-design-patterns
10. https://research.chalmers.se/en/publication/9284
11. http://teachingdesign.blogspot.com/2007/07/textbook-review-patterns-in-game-design.html
12. https://en.wikipedia.org/wiki/The_Timeless_Way_of_Building
13. https://dl.digra.org/index.php/dl/article/download/606/606
14. https://www.gamedeveloper.com/design/the-designer-s-notebook-machinations-a-new-way-to-design-game-mechanics
15. https://tt.utu.fi/ar/wp-content/uploads/2016/09/Comparative-Analysis-on-Game-Design-Pattern-Collections-final_typokorjaus.pdf
16. https://petrilankoski.com/2017-12-20/game-design-research-an-overview
17. https://www.gamasutra.com/view/feature/129948/the_chemistry_of_game_design.php
18. https://www.cs.northwestern.edu/itc/media/hunicke04mda.pdf
19. https://www.gamedeveloper.com/design/revisiting-the-mda-framework
20. https://www.designersnotebook.com/Books/Fundamentals3e/fundamentals3e.htm
21. https://lostgarden.com/2021-03-13/the-chemistry-of-game-design-2
22. https://www.gents.it/FILES/ebooks/Game_Design_Patterns.pdf
23. http://www.fdg2013.org/program/workshops/papers/DPG2013/b3-dormans.pdf
24. https://dl.digra.org/index.php/dl/article/download/60/60/57
25. https://gdp.cse.chalmers.se/index.php?title=Category%3APatterns
26. https://www.yumpu.com/en/document/view/24588533/gamasutra-features-formal-abstract-design-tools-071699
27. https://www.gbv.de/dms/ilmenau/toc/396957099.PDF
28. https://dl.digra.org/index.php/dl/article/view/60
29. https://jorisdm.github.io/files/Dormans-Thesis-online-version.pdf
30. https://mitpress.mit.edu/9780262240451/rules-of-play
31. https://gameactive.org/dist/ACGD.pdf
32. https://www.gamedeveloper.com/design/game-design-methods-a-2003-survey
33. https://aaai.org/papers/ws04-04-001-mda-a-formal-approach-to-game-design-and-game-research/
