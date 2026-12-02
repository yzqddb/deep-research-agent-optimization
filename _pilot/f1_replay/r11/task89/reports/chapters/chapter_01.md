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

