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
