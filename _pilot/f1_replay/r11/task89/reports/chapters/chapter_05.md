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
