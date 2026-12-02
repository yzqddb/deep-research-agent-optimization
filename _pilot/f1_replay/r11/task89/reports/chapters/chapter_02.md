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
