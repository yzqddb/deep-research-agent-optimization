# 现代分布式系统的可观测性：核心概念、系统要求与解决方案对比（截至2022年初）

## 目录

1. [监控与可观测性的根本区别](#1-监控与可观测性的根本区别)
2. [可观测性的三大支柱与四大黄金信号](#2-可观测性的三大支柱与四大黄金信号)
3. [构建有效可观测性系统的关键要求](#3-构建有效可观测性系统的关键要求)
4. [学术界提出的监控与可观测性方案](#4-学术界提出的监控与可观测性方案)
5. [工业界方案：开源与商业可观测性平台](#5-工业界方案开源与商业可观测性平台)
6. [解决方案综合对比表](#6-解决方案综合对比表)
7. [结论](#7-结论)
8. [参考文献](#参考文献)

> 说明：本报告全部结论基于截至 2022 年初的公开信息；本次研究按要求未访问、未引用 Usman、Ferlin、Brunstrom、Taheri 所著《A Survey on Observability of Distributed Edge & Container-Based Microservices》及其 IEEE / QUB / DOI 链接，对其中涉及的学术方案判定改用原始论文全文核验与独立枚举性综述（arXiv:2206.07091v2）佐证。证据间的矛盾与不确定性在第 1、2、4、5、6 章正文中显式说明，并汇总于文末冲突处理记录。

## 1. 监控与可观测性的根本区别

### 1.1 传统监控的正式定义

关于"监控"最常被引用的工程定义来自 Google《Site Reliability Engineering》一书第 6 章〈Monitoring Distributed Systems〉。该章由 Rob Ewaschuk 撰写、Betsy Beyer 编辑，版权归 2017 Google, Inc.，由 O'Reilly Media 出版，全书首次出版于 2016 年并在线免费发布，因此完全落在"截至 2022 年初已公开"的时间边界之内[1]。该书将监控定义为："收集、处理、聚合并展示关于系统的实时定量数据，例如查询数量与类型、错误数量与类型、处理时间以及服务器生命周期"[1]。这一定义的关键特征在于"实时定量数据"与"预先确定的采集对象"——监控是一套围绕已知指标运转的机制。

同一章还给出了若干配套术语的官方定义，构成后续讨论的词汇基础。白盒监控（White-box monitoring）被定义为"基于系统内部暴露出的指标进行监控，包括日志、类似 Java 虚拟机剖析接口这样的接口，或者输出内部统计信息的 HTTP handler"[1]。黑盒监控（Black-box monitoring）被定义为"以用户所看到的方式测试外部可见行为"[1]。告警（Alert）是"意图由人类阅读的通知，被推送到某个系统，例如缺陷或工单队列、邮件别名或寻呼机"，其类别分为工单（tickets）、邮件告警（email alerts）与呼叫（pages）三种[1]。仪表盘（Dashboard）是"一个（通常是 Web 形式的）应用，提供对服务核心指标的概览视图"[1]。根因（Root cause）被定义为"软件或人类系统中的某个缺陷，如果修复它，就能让人相信同一事件不会以同样方式再次发生"，并且一次事故可能存在多个根因[1]。节点（Node）与机器（machine）在书中可互换使用，指"在物理服务器、虚拟机或容器中运行内核的单个实例"[1]。推送（Push）指"对服务正在运行的软件或其配置所做的任何变更"[1]。值得注意的是，Google 自己承认在监控这一主题上"没有统一共享的词汇表"，即便在 Google 内部也是如此[1]。

DevOps Research and Assessment（DORA，现属 Google Cloud）给出了另一套同样被广泛引用的正式定义，其结论源自 2014 年起连续发布的 State of DevOps 年度报告（2016—2021 各版均在时间边界内）[2][3]。DORA 的定义是："监控是让团队能够观察并理解其系统状态的工具或技术解决方案。监控基于对预定义指标或日志集合的采集。"[3]

### 1.2 可观测性的定义与控制论渊源

可观测性一词借自控制理论，其中可观测性"衡量从其输出确定其状态的程度"；经典表述可追溯到 Rudolf Kálmán 于 1960 年给出的定义，即可观测性衡量"在了解系统外部输出的情况下，其内部状态可以被推断的程度"[4][5]。软件工程语境下，维基百科将软件可观测性定义为"收集有关程序执行、模块内部状态以及组件之间通信的数据的能力"，文献依据为 Fellows（1998，《Internet Research》8(5)）与 Cantrill（2006，"Hidden in Plain Sight: Improvements in the observability of software can help you diagnose your most crippling performance problems"，《ACM Queue》4(1): 26–36）[4]。该条目同时指出，可观测性是站点可靠性工程的基础，因为它是排查服务中断的第一步；而可观测性的目标之一是"尽量减少排查一个问题所需的先验知识量"[4]。业界亦使用缩略字符数词 o11y 表示 observability（首尾字母之间有 11 个字母）[4]。

DORA 对可观测性的定义与其对监控的定义构成直接对照："可观测性是让团队能够主动调试其系统的工具或技术解决方案。可观测性基于对未被事先定义的属性和模式的探索。"[3] Google Cloud 架构文档中的表述与此一致[6]。Dynatrace 在 2021 年 10 月发表的定义从测量角度出发：可观测性是"根据系统生成的数据（如日志、指标和追踪）来测量系统当前状态的能力"[7]。IBM Instana 的定义发布于 2021 年 10 月 15 日，强调把遥测数据"连同其运行所在的硬件和网络一起进行聚合、关联和分析"[8]。New Relic 的定义发布于 2021 年 11 月 30 日，列举的是"指标、事件、日志和追踪"（即 MELT）四类数据[9]。Honeycomb 的定义出自 Majors、Fong-Jones 与 Miranda 合著、O'Reilly 于 2022 年出版的《Observability Engineering》，即"理解和解释你的系统可能进入的任何状态……而无需发送新代码"[4]。维基百科明确指出"可观测性的定义因厂商而异"，并在条目中收录了 Grafana、Honeycomb、IBM Instana、Dynatrace、Google Cloud、New Relic 等八种不同的厂商表述[4]。

综合上述定义，两者的根本区别可以概括为三点。第一，问题域不同：监控面向"已知的未知"（known unknowns），运维者已经知道自己需要观察什么，于是预先埋点、预先设定阈值；可观测性面向"未知未知"（unknown unknowns），系统会出现何种异常状态事先无从预料，必须保留事后提问的能力——DORA 把这一点写成明确的验收要求：团队应当具备"用于查找你此前并不知道的信息的工具（也就是说，你可以识别未知未知）"[3]。第二，交互模式不同：监控本质上是被动观察一组预定义指标或日志，可观测性则要求工具支持主动调试与探索式查询，即 DORA 所说的"探索未被事先定义的属性和模式"[3]。第三，所需人力资本不同：Majors 等人（2022）指出，只有监控工具的团队依赖专家的预见能力（seniority），而有可观测性工具的团队依赖探索式分析（curiosity）[4]。

### 1.3 为什么这不是一个严格的二分

尽管上述区分被大量引用，证据同样清楚地表明"监控 vs 可观测性"并非严格的学术二分。维基百科记录了两条反证：其一，"可观测性与监控有时被互换使用"[4]；其二，"'监控'被重新品牌化为可观测性，以便将新工具与旧工具区分开来"——也就是说，这一分裂部分源于商业定位而非技术本质[4]。第三条反证来自 Google Cloud 自身：系统是"使用预定义的一组遥测数据"被监控的，而"被监控的系统可能是可观测的"，因此两者是重叠关系而非对立关系[6]。Google SRE 第 6 章本身也避免刚性二分：该书指出在一个多层系统中"一个人的症状是另一个人的原因"，因此白盒监控有时面向症状、有时面向原因[1]。它还强调监控系统应回答两个问题——"什么东西坏了"（症状）与"为什么坏"（原因），并且"'什么'与'为什么'是编写良好监控中最重要的区分之一"[1]。DORA 同样采纳黑盒与白盒两种视角，并明确引导读者参考《Site Reliability Engineering》的〈Monitoring Distributed Systems〉一章[3]。此处存在一项已备案的证据张力（conflict_ea5143）：功能性区分（预定义采集 vs 探索未预设属性）与"两者常互换使用、部分源于再品牌化"并存。本报告的处理是采取双重表述——先给出被广泛引用的功能性区分，随后注明它不是严格二分；立场归纳为：监控是可观测性的子集与基础设施，可观测性是在监控之上叠加高基数、可切片、可联动的原始遥测之后获得的"事后提问"能力[1][3][4][5]。

### 1.4 监控的动机、原则与组织形态

为理解可观测性"新增"了什么，需先明确传统监控自身的主张。Google SRE 列出监控的五个理由：分析长期趋势、跨时间或跨实验组进行比较、触发告警、构建仪表盘，以及开展临时的回顾性分析（即调试）[1]。在告警哲学上，该书的原则是"你绝不应该仅仅因为'某件事看起来有点奇怪'就触发告警"，并且"有效的告警系统具有良好的信号和极低的噪声"[1]。四条告警设计原则为：每一次呼叫都应以紧迫感响应（一天超过几次就会造成疲劳）、每一次呼叫都可采取行动、对每一次呼叫的响应都需要智力投入、每一次呼叫都应关乎一个新颖的或前所未见的问题[1]。案例研究包括：Bigtable 团队通过将服务等级目标回退到第 75 百分位延迟并停用邮件告警才摆脱过度告警；Gmail 团队发现按任务（Workqueue）粒度告警在数千个任务规模下无法维护[1]。页面加载指标的处理惯例是按"每班次事故数"计量，并在季度报告中与管理层共同评审[1]。

在组织层面，一个 10 至 12 人的 SRE 团队通常有一到两名成员主要负责构建和维护监控系统，且每个团队至少有一名"监控负责人"[1]。但 DORA 提出相反方向的要求："监控系统不应被限制在组织内的单一个人或单一团队。让所有开发者都能熟练使用监控，有助于形成数据驱动决策的文化，并提升整体系统的可调试性，减少宕机。"[3] Google SRE 也警告不要依赖会自行学习阈值或自动检测因果关系的"魔法"系统，并指出复杂的依赖层级只取得了有限的成功[1]。在架构层面，该书的建议甚至与"一体化可观测性平台"的商业叙事相左：应保持基础监控是一个"相对独立的系统"，把监控与剖析、调试、崩溃跟踪、负载测试、日志收集与分析或流量检查混在一起"会产生过于复杂而脆弱的系统"，应当优先选择"具有清晰、简单、松耦合集成点的独立系统"[1]。与之呼应，DORA 指出故障事件中的关键指标是恢复时间（time-to-restore, TTR），而"TTR 的一个关键贡献因素是能够快速理解是什么坏了，以及恢复服务的最快路径"[3]。

### 1.5 概念落地所需的标准与谱系

支撑可观测性区别于监控的技术前提是遥测数据的标准化。Google 的 Dapper 论文（2010 年）奠定了分布式追踪的基础，提出 span、trace ID、父子关系与带内上下文传播等概念，是 OpenTracing、OpenCensus 直至 OpenTelemetry 的前身[5][10]。OpenTelemetry 术语表把带内数据（in-band data）定义为作为业务消息的一部分在组件之间传递的数据（例如 HTTP header 中的 trace ID 与 baggage），并说明其用途正是"用来关联与拼接各组件产生的遥测数据"[11]——这正是可观测性相对于监控的核心增量：数据之间的连接关系本身被保留下来，而不是仅保留聚合后的结果。在标准层面，W3C "Trace Context" 于 2021 年 11 月 23 日正式成为 W3C Recommendation，在时间边界之前提供了标准化的分布式追踪上下文传播 header；Zipkin 的 b3-propagation 则是更早的事实约定[4][12]。

综上，截至 2022 年初的公开共识可归纳为一句话：监控回答"我们预先决定要问的问题"，可观测性让我们能够回答"我们尚未预料到的问题"；前者依赖预定义指标与阈值，后者依赖高保真、可关联、可探索的遥测数据；同时这两个词在业界文献中存在明显的混用与再品牌化现象，不宜理解为互斥的两类系统[1][3][4][6]。

## 2. 可观测性的三大支柱与四大黄金信号

### 2.1 "三大支柱"提法的来源与含义

"可观测性的三大支柱"（Three Pillars of Observability）这一表述并非来自学术论文，而是起源于 Cindy Sridharan 的 O'Reilly 著作《Distributed Systems Observability》（2018 年）第 4 章，该章标题即为"The Three Pillars of Observability"[5][13]。维基百科对软件可观测性的概述同样以这三类遥测数据为骨架，指出可观测性"依赖三类主要遥测数据：指标、日志和追踪"[4]。Dynatrace 在其可观测性支柱电子书中也明确写道，可观测性"历史上由三个关键支柱定义——指标、分布式追踪和日志，即所谓的'可观测性三支柱'"[14]。Sridharan 本人对可观测性的界定是：通过检查系统的外部输出来理解并调试系统的能力；这与"监控已知故障模式"形成对照，后者关注的是未知的未知[5]。

需要说明的是，三支柱只是遥测分类的一种口径而非唯一口径。Splunk、New Relic 与 Dynatrace 使用 MELT（Metrics、Events、Logs、Traces）这一四类目变体[4][9][15]；DORA 把 metrics、logs、traces 称为白盒信号中"最常见的三个组成部分"，同时补充"一些监控系统还会跟踪并报告事件（events），它可以代表用户与整个系统的交互，或系统内部的状态变化"[3]。OpenTelemetry 术语表采用更一般的"信号"（signals）概念："OpenTelemetry 围绕信号（即遥测数据的类别）构建。指标、日志、追踪、剖析和行李都是信号的例子。每个信号代表一套自洽且独立的功能。"[11] 关于"剖析作为第四支柱"的说法，CNCF 的相关博客日期为 2022 年 5 月 31 日，恰在时间边界之后，因此截至 2022 年初它应被理解为正在兴起而非已经确立的分类扩展[4]。这里存在一项已备案的口径差异（conflict_4a7c8c）：本报告以"三大支柱"为主轴（其提法有明确的 2018 年原始出处），并把 events、profiles、baggage 表述为同一分类体系的扩展变体而非矛盾结论；OpenTelemetry 当前文档中的 baggage/profiles 枚举反映的是 2022 年之后的修订[11]。

| 来源 | 时间 | 分类口径 |
|---|---|---|
| Sridharan《Distributed Systems Observability》第 4 章 | 2018 | 三大支柱：logs、metrics、traces[5] |
| DORA / Google Cloud | 2016–2021 研究，页面持续修订 | metrics、logs、traces 为最常见三类，events 为附加类别[3] |
| Splunk / New Relic / Dynatrace | 2021 | MELT：Metrics、Events、Logs、Traces[4][9][15] |
| OpenTelemetry 术语表 | 基础文档 2021–2022 | signals：metrics、logs、traces、profiles、baggage[11] |

### 2.2 支柱一：指标（Metrics）

Sridharan 将指标定义为"在时间区间上测量的数据的数值表示"，并指出其优势在于适合机器学习分析、可长期保留、易于查询，以及便于构建历史趋势仪表盘[5]。维基百科的表述更为简洁：一个指标是一个时间点上的测量值（标量值）[4]。DORA 的定义是："指标只是系统在内部进行的测量，以可度量的方式表示该系统的状态。它们几乎总是数字形式的，往往表现为计数器、分布和仪表。"[3] 之所以偏好数值形式，是因为数字便于做数学运算、统计和可视化[3]。在实现层面，Prometheus 给出了指标最典型的工程形态：它是一个时序数据库，采用维度化数据模型（指标名称 + 键值标签对）建模时间序列，原生只处理指标而不存储日志或追踪；查询语言为 PromQL，告警规则基于 PromQL 表达式，另有独立的 Alertmanager 组件负责通知、去重与静默[16]。这说明指标支柱的核心价值不在于单个数值，而在于带标签的可切片时序集合。

### 2.3 支柱二：日志（Logs）

Sridharan 将一条事件日志定义为"包含时间戳与负载的记录"，并将其分为三种形态：明文（plaintext）、结构化（如 JSON）与二进制（如 Protobuf 日志、MySQL binlog、systemd journal）[5]。她提出了一个常被引用的判断："日志是三支柱的基础，指标和追踪都构建在其之上。"[5] DORA 从存储形态角度定义日志为"仅追加的文件，表示单个工作线程在某一时间点的状态"，可以是纯字符串（例如"User pushed button X"）、带有元数据（时间、服务器、环境）的结构化日志条目，或形如 `[timestamp] [server] message [code]` 的半结构化字符串[3]。DORA 还特别指出日志的两个工程优点：其一，由于已存储的日志是不可变的，即使处理系统本身存在缺陷也可以重新处理，因此日志是可信的统计来源；其二，日志可以实时处理以产出"基于日志的指标"（log-based metrics）[3]。该书列举的日志写入客户端库包括 log4j、structlog、bunyan、log4net 与 Nlog[3]。

OpenTelemetry 术语表对日志给出规范化定义：日志记录（Log Record）是"对一个事件的记录，通常包含一个表明事件何时发生的时间戳，以及描述发生了什么、在哪里发生等信息的其他数据"[11]。结构化日志（Structured Logs）指"以具有明确定义结构的格式记录的日志，该结构允许区分一条日志记录的不同元素（例如时间戳、属性等）"，并以 RFC 5424 Syslog structured-data 为例[11]。扁平文件日志（Flat File Logs）指"记录在文本文件中的日志，通常一行一条记录"，而业界对于 JSON 文件是否算作扁平文件日志并无共识[11]。术语表还区分了嵌入式日志（Embedded Log，位于某个 Span 的 Events 列表内的日志记录）与独立日志（Standalone Log，未嵌入任何 Span 的日志记录）[11]。ELK/Elastic Stack 的历史演进印证了日志作为最早落地支柱的地位：Elasticsearch 被描述为面向"日志、指标、追踪与文档"的分布式搜索与分析引擎，而整个堆栈最初正是以日志管理与检索为核心[17]。

### 2.4 支柱三：分布式追踪（Traces）

Sridharan 将追踪定义为"一系列具有因果关系的分布式事件的表示，这些事件编码了一个请求穿过分布式系统的端到端流程"[5]。DORA 从数据结构角度解释：追踪"由 span 组成，span 用于跟踪一个事件或用户动作穿越分布式系统的路径。一个 span 可以显示请求穿过某一台服务器的路径，而另一个 span 可能并行运行，两者拥有同一个父 span。这些 span 共同构成一条追踪，通常以类似剖析工具所使用的瀑布图进行可视化"，从而让开发者理解跨服务器、跨队列、跨网络跳数所耗费的时间[3]。该领域的奠基文献是 Google 的 Dapper 论文（2010 年），它确立了 span、trace ID、父子关系与带内上下文传播等概念，是 OpenTracing、OpenCensus 与后来 OpenTelemetry 的前身[5][10]。Jaeger 即是这一定位的典型实现：它是 CNCF 的分布式追踪平台，由 Uber Engineering 创建并受 Google Dapper 论文与 OpenZipkin 社区启发，核心组件包括插桩库、agent、collector、query service、存储后端与 UI，用途涵盖分布式上下文传播、分布式事务监控、根因分析、服务依赖分析以及性能与延迟优化[18][19]。

OpenTelemetry 对 span 数据模型给出了截至 2021—2022 年最为完整的规范描述。一个 span 包含以下要素：Name（名称）、Parent span ID（父 span ID，根 span 为空）、Start and End Timestamps（起止时间戳）、Span Context（span 上下文）、Attributes（属性）、Span Events（span 事件）、Span Links（span 链接）、Span Status（状态）与 Span Kind（类型）[11][20]。其中 Span Context 包含 Trace ID、Span ID、Trace Flags 与 Trace State（后者是"可以携带厂商特定追踪信息的键值对列表"），它是跨越进程边界时被序列化并传播的那一部分[20]。Span Status 恰好有三个取值：Unset（默认值，表示无错误完成）、Error 与 Ok（由开发者显式标记成功）[20]。Span Kind 恰好有五个取值：Client、Server、Internal、Producer、Consumer；若未提供则假定为 Internal[20]。Span Events 是"Span 上的一条结构化日志消息（或注解），通常用于标记一个有意义的、单一时间点的现象"，当某个特定时间戳有意义时应选择事件而非属性[20]。Span Links 则"把一个 span 与一个或多个 span 关联起来，暗示一种因果关系"，用于连接异步后续工作的多条追踪[20]。规范文档进一步指出："每个 Span 看起来就像一条结构化日志。因为它某种程度上确实是！理解追踪的一种方式是把它们看作一组嵌入了上下文、关联、层级等能力的结构化日志。"[20] 并且追踪的 span"可以来自不同的进程、服务、虚拟机、数据中心等等。这正是追踪能够呈现任何系统端到端视图的原因"[20]。支撑追踪可行性的核心机制是上下文传播："上下文传播（Context Propagation）是实现分布式追踪的核心概念。借助上下文传播，无论 Span 在哪里生成，它们都可以相互关联并被组装成一条追踪。"[20] 语义约定（Semantic Conventions）则"标准化属性的命名，使得常见类型的元数据在各系统之间保持一致"，这构成了跨信号关联与统一事实来源在 schema 层的基础[20]。

### 2.5 三大支柱之间的关系：并列还是层次

三支柱并非彼此独立的三条管道。Sridharan 提出日志是基础、指标与追踪构建于其上[5]；OpenTelemetry 的文档也认为 span 本质上就是带上下文的结构化日志[20]。更重要的是她的告诫："仅仅拥有日志、指标和追踪并不会产生可观测的系统"——必须实现跨支柱的关联[5]。这一点在 Dynatrace 的厂商文档中被表述得同样直白："孤立地查看指标、追踪、日志、用户体验和安全数据——如果支柱之间没有有意义的相互依赖关系和上下文——在高度动态和复杂的环境中对于根因分析是无用的。"[14] 换言之，三大支柱只是必要条件，关联能力才是充分条件。这也解释了为什么 ELK/Elastic Stack 与 Datadog 这类一体化平台强调在同一界面中承载日志、指标与 APM 追踪：三者的价值只有在同一处可被联合查询时才释放出来[14][17][21]。

### 2.6 四大黄金信号（Four Golden Signals）

如果说三大支柱回答"采集什么类型的数据"，那么 Google SRE 提出的四大黄金信号回答"至少要采集哪四个指标"。该书明确指出，对于每一个在线服务，应当输出四个指标，并且"如果你只能采集四个指标，那么对于选取其他指标而非这四个，你应当保持警惕"[1][22]。四个信号均派生自指标支柱，其官方定义如下。

**延迟（Latency）** 指"为一个请求提供服务所花费的时间"[22]。Google 建议将其拆分为完整请求所花的时间与子任务所花的时间两个层次，并强调必须分别测量成功的请求、被拒绝的错误请求以及被重试的请求的延迟——否则一个通过大量重试才成功的请求可能表现出很低的平均延迟，却掩盖了底层问题[22]。延迟还应尽可能端到端地在请求路径的最早位置（如前门、负载均衡器）测量；客户端侧的延迟测量虽能补充边缘用户的视角，但在没有大量插桩的情况下会掩盖究竟是哪个子系统变慢[22]。尾部延迟尤其重要，书中的警句是"某一个后端的第 99 百分位很容易成为你前端的中间值"[22]。为此应采集按延迟分桶的请求计数（直方图），并使用近似指数分布的分桶（约因子 3）[1][22]。延迟应在多个层面测量：客户端感知的、服务端感知的，以及各子系统/后端的[22]。

**流量（Traffic）** 是服务的吞吐量度量，其单位取决于服务本身：HTTP 每秒请求数、每秒 I/O 操作数、每秒事务数或被服务的文件数等[22]。Google 建议将当前流量与上周同一小时的流量进行比较，以便识别周期性异常[22]。

**错误（Errors）** 是失败请求的速率[22]。错误既可能是显式的（例如 HTTP 500），也可能是隐式的（返回 OK 但负载内容错误）；书中提醒，返回给客户端的错误只是全部错误中的一小部分，因此应当端到端地测量错误率而不是只在单个组件上测量[22]。

**饱和度（Saturation）** 描述服务"有多满"，由其中最稀缺的关键子系统决定[22]。示例包括剩余内存、存储介质的 kbps 占用、工作线程或文件描述符的消耗，以及 CPU 负载均值[22]。Google 的判断是：把任何一种资源的利用率跑到 100% "通常是一个错误"，并且在 N+0 冗余配置下资源耗尽应被视为迫在眉睫的故障[22]。理想情况下应对所有关键资源分别测量饱和度，包括 CPU、内存、磁盘、磁盘 I/O、网络、电力与数据库连接数[22]。

作为配套方法，Google SRE 推荐用 USE 方法来检查资源：**U**tilization（利用率）、**S**aturation（饱和度）与 **E**rrors（错误），对每一种资源都要检查这三项；资源范围包括核心/内存/磁盘节点、逻辑磁盘、网络接口、数据库与锁[22]。此外，第 6 章还提供了采集频率的成本指引：对于年可用性 99.9%（全年累计宕机不超过 9 小时）的目标，探测状态的频率不应超过每分钟一到两次；检查磁盘写满的频率不应高于每一到两分钟一次；而逐秒采集 CPU 数据在采集、存储与分析上都很昂贵[1][22]。

### 2.7 支柱与黄金信号的对应关系

两套体系并不冲突，而是分工不同。三大支柱是数据类型层面的分类（数值时序、事件文本、跨进程调用链），四大黄金信号是在指标这一支柱内部对"最小可用集合"的规定。具体而言，延迟、流量、错误与饱和度都以指标形态实现，但它们的语义完备性依赖于另外两个支柱：错误率的隐式部分（返回 OK 但内容错误）通常需要日志才能确认，而延迟的归因（究竟慢在哪一跳）必须由追踪提供。DORA 的要求清单也体现了这种耦合：团队需要具备"用于跟踪、理解和诊断生产环境基础设施问题（包括服务之间的交互）的工具和数据"[3]。黑盒探测（如合成监控）则提供了互补路径：DORA 描述其输入方式是"以与客户相同的方式"发送（对公开 API 发起 HTTP 调用、对暴露端点发起 RPC 调用、渲染整个网页），由调度系统与验证引擎驱动，验证强度可以从检查响应码与正则匹配一直到用无头浏览器渲染动态站点并遍历其 DOM 树，且结果与元数据必须被存储下来用于报告与告警[3]。Google SRE 亦指出，在呼叫场景下黑盒监控迫使团队只在问题正在发生并造成真实症状时才呼叫；但对于尚未发生却即将发生的问题，黑盒监控"相当无用"[1]——这正是需要饱和度这类白盒预测性指标的原因。

## 3. 构建有效可观测性系统的关键要求

本章把散落在标准文档、平台厂商文献与学术原型中的要求归纳为两个层次：功能要求（系统必须做什么）与基本系统特性（系统必须是什么样）。所有结论均以截至 2022 年初的公开材料为依据。

### 3.1 能力基线：DORA 的六项要求清单

DORA 在其〈Monitoring and observability〉能力页中给出一份可直接当作验收清单使用的表述："要把监控与可观测性做好，你的团队应当具备以下能力"[3]。完整清单如下[3]：

| # | DORA 要求（原文要点） | 对系统设计意味着什么 |
|---|---|---|
| 1 | 报告系统整体健康状态（我的系统在正常运行吗？我的系统有足够的资源可用吗？） | 需要资源级与服务级指标，对应饱和度与 USE 方法 |
| 2 | 报告客户所体验到的系统状态（我的客户是否知道系统宕了并有糟糕体验？） | 需要真实用户监控与黑盒/合成探测 |
| 3 | 监控关键业务与系统指标 | 需要业务指标与技术指标并存且分离 |
| 4 | 用于理解和调试生产系统的工具 | 需要探索式查询而非仅预置仪表盘 |
| 5 | 用于获取你此前并不知道的信息的工具（即可以识别未知未知） | 需要高基数原始数据与事后提问能力 |
| 6 | 可访问用于跟踪、理解和诊断生产环境基础设施问题（包括服务之间的交互）的工具和数据 | 需要分布式追踪与服务拓扑 |

同一页面还列出了监控/可观测性解决方案的设计目的：提供宕机或服务劣化的先行指标；检测宕机、服务劣化、缺陷与未授权活动；帮助调试这些问题；识别长期趋势以用于容量规划与业务目的；暴露变更或新增功能带来的意外副作用[3]。在衡量口径上，DORA 指出故障事件中的关键指标是恢复时间（TTR），而"TTR 的一个关键贡献因素是能够快速理解是什么坏了，以及恢复服务的最快路径"[3]。

### 3.2 功能要求一：插桩与多信号覆盖

使用监控系统的前提是系统必须被"插桩"（instrumented），DORA 的定义是"必须向系统中加入代码以暴露其内部状态"；其举例是连接池的规模与空闲连接数，需要在池逻辑中加入代码，为每个生命周期步骤产生日志条目或事件、为队列长度提供 gauge、为每次连接创建与池扩容提供 counter[3]。Google SRE 从反面强调了白盒数据的必要性："在采集用于调试的遥测数据时，白盒监控是必不可少的"；必须同时拥有调用方与被调用方的视角（例如 Web 服务器所感知的数据库速度，与数据库自我感知的速度），才能区分"数据库慢"与"网络问题"[1]。在多信号覆盖方面，OpenTelemetry 的定位给出了明确答案：它是遥测的生产者与收集者，每个信号由四个核心组件构成——APIs、SDKs、OpenTelemetry Protocol（OTLP）与 Collector，并且"Collector 不打算成为你的遥测数据的最终目的地，Exporter 是 Collector 把数据发送到一或多个后端的方式"[23]。这意味着一套统一插桩标准即可同时产出 traces、metrics 与 logs，避免为每类信号分别接入 SDK。Dynatrace 也承认 OpenTelemetry 与 W3C trace-context 是内建遥测"很快将成为云原生软件必备特性"的原因[14]。

### 3.3 功能要求二：数据关联与上下文富化

这是可观测性系统区别于传统监控最关键的一项要求，多个来源独立地表达了同一判断。DORA 的原文最直接："测量一个分布式系统意味着在很多地方拥有可观测性并能够把它们全部一起查看。这可能意味着一个前端及其数据库，也可能意味着运行在客户设备上的移动应用、一个云负载均衡器和一组微服务。**能够把所有这些来源的数据在一个地方连接起来，是现代可观测性工具的一项基本要求。**"[3] Dynatrace 的说法同样强烈："孤立地查看指标、追踪、日志、用户体验和安全数据——如果支柱之间没有有意义的相互依赖关系和上下文——在高度动态和复杂的环境中对于根因分析是无用的。"[14] Sridharan 的告诫则是"仅仅拥有日志、指标和追踪并不会产生可观测的系统"[5]。

关联的技术机制在 OpenTelemetry 规范中被形式化为两类数据传递方式。带内（in-band）数据是作为业务消息一部分在组件之间传递的数据（如 HTTP header 中的 trace ID 与 baggage），其用途正是"用来关联与拼接各组件产生的遥测数据"[11]；带外（out-of-band）数据则是遥测本身，"通过专用消息从应用传输，通常由后台例程异步发送而非来自业务逻辑的关键路径"，导出到后端的指标、日志与追踪即是例子[11]。除运行时机制外，schema 层的标准化同样不可或缺：语义约定"标准化属性的命名，使得常见类型的元数据在各系统之间保持一致"[20]。规范文档中一条 2021-10-22 的示例 span 携带的属性可作为参照：net.transport、net.peer.ip、net.peer.port、net.host.ip、net.host.port、http.method、http.target、http.server_name、http.route、http.user_agent、http.scheme、http.host 与 http.flavor[20]。

工程实现上，Dynatrace 描述了自动富化的形态："所有捕获到的追踪、指标、日志文件和用户体验数据点都会被自动映射到它们所关联的被监控实体上"[14]；日志会被自动检测并"与相应的基础设施指标和追踪放在一起形成上下文"，由此派生出日志指标、日志模式事件与跨日志文本搜索等能力[14]。Datadog 的官方文档给出等价承诺：APM 提供"从浏览器和移动应用到后端服务和数据库的 AI 驱动的代码级分布式追踪……与其他遥测数据无缝关联"，并可将追踪与数据库监控、RUM、日志、合成监测与剖析互相关联[21]。IBM Instana 则强调"上下文中查看日志"与全栈自动发现[8][24]。

### 3.4 功能要求三：拓扑映射与依赖发现

在容器化与边缘场景中，实例生命周期极短、IP 与主机名不可靠，因此静态配置式的资产清单不足以支撑诊断，系统必须具备自动拓扑发现能力。Dynatrace 对此有最具体的描述：Smartscape"持续并自动地把数据映射成一张实时依赖图，展示所有实体的关系与依赖，既沿栈垂直向上向下，也在服务、进程与主机之间水平展开"[14]。其 OneAgent"自动发现主机上运行的所有进程，包括运行在容器内的动态微服务"，并且"新组件被持续地在实时中自动插桩，无需代码改动或人工配置"[14][25]。分布式追踪在此承担的角色被明确界定为"用于理解所有这些不同服务如何连接在一起，以及你的请求如何在其中流动"，其"服务流是由分布式追踪自动生成的"[14]。Datadog 与 Instana 同样把 agent 部署在主机、容器与 Kubernetes Pod 上以自动建立拓扑视图[21][24]。不过 Google SRE 提供了重要的反向提醒：它刻意回避会自行学习阈值或自动检测因果关系的"魔法"系统，并指出复杂的依赖层级只取得了有限的成功[1]。因此在设计取舍上，拓扑映射应被视为辅助定位手段，而不是替代显式埋点与清晰告警逻辑的捷径。

### 3.5 功能要求四：单一事实来源与统一存储查询

DORA 的"把所有来源的数据在一个地方连接起来"要求[3]，在产品形态上表现为统一数据层。Dynatrace 将其命名为 Grail："借助 Grail——Dynatrace 的 data lakehouse，可以存储大量非结构化数据从而形成一个统一数据集"，并且"其价值不仅在于速度和成本，还包括轻松查询与关联数据的能力"；Grail"无需 schema、索引和 rehydration 即可存储 PB 级数据"，从而"按需即时访问日志数据"[14]。其对统一可观测性的定义是：把一个组织的所有遥测带入单一平台，"日志、指标、追踪、事件、拓扑、用户体验、安全与业务数据被一起存储、保持在上下文中并作为一个互联的整体来分析"[14]。Splunk 的架构路线与此呼应：其 Enterprise 是"采集、索引并可视化数据"的数据平台，通过 Search Processing Language（SPL）构建在带有索引器的分布式架构之上，可水平扩展到 PB 级[26]。ELK/Elastic Stack 的多租户实践也说明"统一"与"隔离"必须同时设计：Kibana Spaces 只对 Kibana 对象做多租户，"并不隔离底层的 Elasticsearch 索引或文档"，真正的数据隔离还需要 Elasticsearch 索引级安全与基于角色的访问控制[27][28]。

与统一存储直接相关的是计算可行性约束。DORA 提出了两个必须纳入设计的量：**基数**（cardinality）是"系统中不同值的度量"——CPU 利用率的取值范围是 0 到 100，但如果为一个百万用户的系统按唯一用户 ID 追踪，基数就是一百万；**维度**（dimensionality）是"记录除单一数值之外的更多属性"的能力，例如 `{time=x, value=y, server=foo, cluster=123, environment=prod, service=bar}`[3]。该书警告："把高基数和高维度结合起来会导致计算与存储需求急剧增加，甚至达到监控无法正常工作的程度！"[3] 这解释了为什么任何声称支持任意切片探索的可观测性系统都必须正面回答成本与索引策略问题。

### 3.6 功能要求五：告警、异常检测与 AIOps

Google SRE 的告警原则是"绝不应该仅仅因为'某件事看起来有点奇怪'就触发告警"，且"有效的告警系统具有良好的信号和极低的噪声"[1]。DORA 把它发展为明确的反模式批判：不应"试图枚举所有可能的错误条件并为每一个写一条告警"（原因式告警），而应"聚焦于症状式告警，只在面向用户的症状可见或预计即将出现时才告警"；非面向用户的系统可以被观察，但除非存在面向用户的症状就不应呼叫（"面向用户"包含内部用户）[3]。在投递层面，DORA 要求提供多条到达值班人员的路径（短信、专用移动应用、自动电话、邮件），避免把告警群发给整个邮件列表（责任分散导致告警被忽略），并注意信噪比过低会造成告警疲劳，同时要谨慎跟踪静默与抑制[3]。Dynatrace 的 Davis AI 代表了另一条技术路线——用因果分析替代人工阈值，并把目标定为"AI 辅助的答案，而不只是相关性"[14]。ZerOps4E 则展示了边缘侧的 AIOps 路径：它在 Bitflow 内部以 Java 实现并在 Docker/cgroup 受限条件下评估了 ARIMA、BIRCH 与 LSTM 三种异常检测算法，测试设备包括一台 8 vCPU 的商品服务器、Raspberry Pi 3B 与 Raspberry Pi 4B[29][30]。

### 3.7 基本系统特性

**低开销与高频采集能力。** 边缘与容器环境的资源余量有限，采集本身的代价必须量化。ZerOps4E 的实验给出了一组具体数字：采样频率分别评估了 100 ms、500 ms 与 1 s，每个样本采集 28 个监控指标，collector 在 500 ms 频率下的 CPU 开销为 2%–3%，内存开销低于 2%[29][30]。FMonE 在 Grid5000 测试床上以 78 台虚拟机进行评估，被证明具备可扩展性与低资源开销[31]。EMMCS 的 Management Proxy 在每台云服务商的虚拟机数量从 10 台扩展到 70 台时，CPU 与内存占用仍保持很低（由 sysstat 测量）[32]。CLAMBS 的管理节点在代理数从 5 增加到 85（30 分钟运行、1 秒查询间隔）时，CPU 从 6.25% 升至 10.92%，内存从 177.5 MB 升至 177.85 MB，表现稳定且无崩溃[33]。工业平台的量级参照是：Dynatrace 称"平均每个计算节点约 500 个指标"[14]。

**拉取与推送两种采集模式。** Prometheus 采用基于服务发现的拉取（pull/scrape）模型[16]，而 FMonE 同时支持 pull 与 push 两种通信模型，采集频率为周期性，拓扑结构同时支持集中式与分层式[31]。在边缘这种网络不稳定、地址不可预测的环境中，push 能力往往是必需的补充。

**可扩展性与部署形态。** Splunk 的索引器架构可水平扩展到 PB 级[26]；Datadog 采用轻量 agent 加 SaaS 后端的形态[21]；Dynatrace 同时提供 SaaS 与自托管的 Managed 两种交付[14][34]；ZerOps4E 可以直接部署在至少能运行一个 Docker 容器的边缘设备上（例如 Raspberry Pi），并以 Kubernetes 作为底层基础设施[29]。

**多租户与权限。** 这一点在学术界与工业界差异显著。Datadog 原生支持父子组织结构加 RBAC 与标签作用域[21][35]；Splunk 的做法是基于 RBAC 与索引级权限（Citrix uberAgent 的实践指南称"Splunk 提供适当的 RBAC 控制，完全支持多租户"），而 Splunk SOAR/Phantom 的一等多租户特性仅适用于本地部署版本[26][36]；Instana 通过 RBAC 与组织作用域实现[24]；Elastic Stack 通过 Kibana Spaces 加 ES RBAC 组合实现[27][28]。相比之下，本报告核验的五种学术方案均未把多租户作为设计目标（详见第 4、6 章）。

**监控配置即代码与组织开放性。** DORA 要求监控配置像代码一样管理：变更须经评审与批准、保存在版本控制系统中，并通过自动化流水线部署；同时强调"对一个快速运转的组织而言，允许组织内的任何人快速高效地更新其监控系统至关重要"[3]。回顾与事后复盘（postmortem）连同纠正措施应当反馈到监控改进之中[3]。

**避免过度耦合。** Google SRE 建议基础监控保持"相对独立的系统"，与剖析、调试、崩溃跟踪、负载测试、日志收集与分析、流量检查混合会产生"过于复杂而脆弱的系统"，应采用"具有清晰、简单、松耦合集成点的独立系统"[1]。这与一体化平台的商业叙事构成真实的张力，实践中需要在关联便利性与系统脆弱性之间权衡。

### 3.8 常见陷阱与配套要求

DORA 列出的陷阱清单可直接作为需求反例[3]：第一，不存在即插即用的方案，需要深入理解每个组件并直接修改代码来插桩，同时应避免设置单一监控负责人或专职团队（单点故障），也应避免把变更权限限制在运维/NOC 手中；第二，原因式告警反模式；第三，告警投递通道不足或滥用邮件列表导致告警被忽略；第四，"完美仪表盘"陷阱——精心策划的仪表盘变陈旧的速度比建造它的速度更快，正确做法是让团队成员能快速创建符合自身需要的临时仪表盘与可视化；第五，未能把面向产品/高管的指标（用户获取率、营收跟踪）与面向运营/服务健康的仪表盘分开，DORA 明确建议"把这两者分开是高度推荐的"[3]。

Google SRE 的收尾要求与之互补：一条健康的管道应当简单且易于推理；呼叫应聚焦症状，而面向原因的启发式方法用于辅助调试；"仪表盘也可以与日志配对，以便分析历史相关性"；监控必须"支持快速诊断"[1]。把这些要求合起来看，一个有效的可观测性系统在 2022 年初的公认画像即为：以统一插桩标准产出三类以上信号，能把信号沿实体与拓扑自动关联，提供一个可探索的统一数据层并同时控制基数/维度成本，以症状式告警驱动响应，支持多租户隔离与配置即代码，并在资源受限的边缘节点上把采集开销控制在个位数百分比以内[1][3][14][20][29]。

## 4. 学术界提出的监控与可观测性方案

本章逐一核验用户指定的五个学术方案：EMMCS、ZerOps4E、FMonE、SmartX MVF 与 CLAMBS。所有判定均以原始论文全文或独立枚举性综述为依据，并明确区分"文档中未提及"与"确认不支持"。本领域部分二手资料来自一篇被本次研究明令排除的综述论文（Usman, Ferlin, Brunstrom, Taheri 所著《A Survey on Observability of Distributed Edge & Container-Based Microservices》及其 IEEE / QUB / DOI 链接），本报告未访问、未引用该文献；对 FMonE 与 CLAMBS 的能力判定改用独立的枚举性来源 arXiv:2206.07091v2《Monitoring Fog Computing: a Review, Taxonomy and Open Challenges》（Bermbach 等，2022-06-14）加以佐证[37][38]。

### 4.1 EMMCS：面向多云环境的边缘 SNMP 监控框架

EMMCS 的全称出自其原始论文标题《An Edge Monitoring Framework for Multi-Cloud Environments using SNMP》，作者为 Saad Khoudali、Karim Benzidane 与 Abderrahim Sekkaki（Hassan II University, Casablanca），发表于 IJACSA 第 10 卷第 1 期（2019 年），页码 619–629，DOI 为 10.14569/IJACSA.2019.0100178，并提供开放获取 PDF[32][39]。

**工作范畴。** EMMCS 面向多云环境（Amazon AWS 与 Microsoft Azure 两家云服务商实测，原生支持 OpenStack 编排器），并把监控功能下沉到边缘位置，以降低相对于集中式服务器的延迟与带宽消耗[32]。其动机是：CSP 自有工具缺乏跨 CSP 支持，而第三方工具以每 VM agent 向中心服务器发送数据的方式加剧了瓶颈与延迟[39]。设计主张是"在每个云的边缘执行全部监控任务，以提升中央监控服务器层面的网络传输与数据处理效率"[39]。

**架构。** 它由两类组件构成：部署在每个云边界、负责边缘侧处理的 MP（Management Proxy），以及可以位于中心、本地或云上的 MMS（Monitoring Management Service）；MMS 内部包含 SUM、AIM 与 DP 三个服务，每个微服务对外暴露 RESTful API，配套脚本包括 mms-mgmt-cli.py 与 test-mass-schedule.py，实现基于 PyPy 与 Falcon[32]。

**数据来源。** 每台虚拟机上运行 SNMP agent，通过 OID 采集资源状态指标与 QoS 统计，因此 EMMCS 是纯指标/QoS 方案，不含日志也不含追踪[32]。

**多租户与多层监控。** 对论文全文的检索显示，其中出现"tenant/tenancy"的次数为零，故多租户判定为不适用/未见证据；框架针对的是多供应商（多云）异构性与供应商锁定规避，而非租户隔离[32][39]。"layer/cross-layer"一词仅出现在相关工作的讨论中（针对 Zeginis 2013 与 CLAMS 两项工作），并非 EMMCS 自身的主张——EMMCS 贡献的是边缘侧 SNMP 虚拟机/QoS 监控，而非显式的 IaaS/PaaS/SaaS 分层模型，故多层监控判定为未确立/未见证据[32]。

**开源状态。** 截至 2022 年初，未找到任何公开代码发布、仓库或许可证，该项目属于自述处于早期阶段的研究原型；论文本身为 CC BY 4.0 开放获取，但这不等于软件开源[32][39]。

### 4.2 ZerOps4E：面向边缘的 AIOps 与自愈监控平台

ZerOps4E 的名称由其原创者原样书写，在文中被表述为"AIOps platform ZerOps4E"与"framework ZerOps4E"，来源并未给出该缩写的展开形式[29]。该工作的第一方描述见 arXiv:2102.09001《Towards AIOps in Edge Computing Environments》；关于作者与发表场所，两份核验材料存在著录差异（已备案为 conflict_4c3665），本报告如实并列说明：一份记为 Dirk Bermbach、Nico Wacker、Artur Herbert（Brandenburg University of Technology Cottbus-Senftenberg / Fraunhofer FOKUS 背景，v1 提交于 2021-02-16），另一份经全文核验记为 Soeren Becker、Florian Schmidt、Anton Gulenko、Alexander Acker 与 Odej Kao（TU Berlin 的 Complex and Distributed IT-Systems 课题组），canonical 发表场所为 2020 IEEE International Conference on Big Data（2020-12-10，pp. 3470–3475），arXiv:2102.09001v1 [cs.DC] 发布于 2021-02-12[29][30]。两处技术判定完全一致，分歧仅在署名与日期细节，不影响能力结论。

**工作范畴。** ZerOps4E 面向异构、分布式边缘与雾计算环境的 AIOps／自愈监控；它可以直接部署在至少能运行一个 Docker 容器的边缘设备上（例如 Raspberry Pi），并以 Kubernetes 作为底层基础设施[29]。

**架构与数据来源。** 平台建立在 Bitflow 就地流处理框架之上；bitflow-collector 通过 libvirt 采集虚拟机的资源指标、通过解析 /proc 采集物理服务器指标，每个样本包含 28 个监控指标，属于纯指标方案，论文中未出现日志与追踪[29][30]。论文评估了 100 ms、500 ms 与 1 s 三种监控频率，collector 在 500 ms 频率下的 CPU 开销为 2%–3%，内存开销低于 2%；异常检测算法在 Bitflow 内以 Java 实现并在 Docker/cgroup 受限条件下评估了 ARIMA、BIRCH 与 LSTM；测试设备为一台 8 vCPU 的商品服务器、Raspberry Pi 3B 与 Raspberry Pi 4B，运行 Raspbian Linux[29]。论文还引用了 AdepoS（其参考文献[4]）与 IFTM（无监督异常检测用于虚拟化网络功能服务）等相关工作；值得注意的是，Sensu、Prometheus 与 Grafana 在该论文中并未被提及，Amazon AWS 与 Grid5000 亦未被提及[29]。

**多租户与多层监控。** 对 arXiv:2102.09001 全文的扫描发现"tenant"/"tenancy"出现零次，因此多租户为未报告；"multi-layer"同样出现零次，唯一一次"layer"指的是第三方工作（参考文献[8]）中的"fog layer"，因此 ZerOps4E 没有显式的多层监控主张——它把自身描述为设备/主机层面的"资源监控"[30]。若按主机、虚拟机与容器三类信号来源宽泛解读，可以得到部分覆盖，但这是推导结论而非文档化的特性[30]。

**开源状态。** 论文本身未对 ZerOps4E 整体作出开源声明；文中出现的 GitHub 链接只有 github.com/bitflow-stream/go-bitflow-collector、github.com/bitflow-stream/ 与 github.com/bitflow-stream/bitflow-k8s-operator，全部属于第三方 Bitflow 生态项目而非 ZerOps4E 的发布；论文中没有代码可用性、制品或可复现性声明，Semantic Scholar、CatalyzeX 与 The Journal Club 的记录也均未关联代码，且针对"ZerOps4E"的 GitHub 仓库搜索无匹配结果。因此截至 2022 年初，ZerOps4E 不存在专属的公开代码库，仅其依赖项是开源的[29][30]。

### 4.3 FMonE：边缘侧的灵活监控方案

FMonE 的确切名称与展开为《FMonE: A Flexible Monitoring Solution at the Edge》，作者 Brandón、Pérez、Montes 与 Sanchez，2018 年发表于 Wireless Communications and Mobile Computing（vol. 2018）[31][38]。

**工作范畴与设计。** FMonE 面向雾/边缘计算监控，构建在 Marathon 容器编排器之上（其他满足要求的容器方案亦可采用），目的兼具性能监控与支持容错[31]。其拓扑同时支持集中式与分层式，采集频率为周期性，通信模型同时支持 pull 与 push，并实现了监控数据的过滤功能[31]。它作为一个独立的监控框架提供，最终用户直接创建监控工作流；由于不具备自适应性，因而未能完全满足雾编排场景的需求[31]。该方案轻量且跨平台，在 Grid5000 测试床（Balouek 等，2012）上以 78 台虚拟机进行评估，证明其可扩展且资源开销低[31]。

**多层监控。** FMonE 明确声称"prepared to monitor infrastructure, platform and service layers"，即覆盖基础设施层、平台层与服务层，判定为支持；该判定的口径来自 Bermbach 等的雾监控分类法（Table 1）中的层级覆盖维度[31][38]。

**数据来源。** 仅指标，不含日志与追踪；这一点得到综述结论的支持——在其考察的十个方案中没有一个采集追踪，只有一个采集日志（Mourlin & Mahmoudi 2018），而那个不是 FMonE[31][38]。

**多租户。** 在任何已定位来源中都未提及租户，判定为不适用/未见证据；租户本身也不是该分类法的维度之一[31]。

**开源状态。** 判定为是。GitHub 仓库 https://github.com/Brandonage/execo-utilities-g5k（2018 年被引用，2022 年 6 月访问）提供了实现，且 arXiv:2206.07091 的 Table 2 将 FMonE（年份 2018）的 Open-source 标记为 Yes[31][38]。同一表格列出的优点是模块化、灵活的架构与真实测试床，缺点是不具自适应性与绑定 Marathon[31]。

### 4.4 SmartX MVF：多云测试床的多视图可视化框架

SmartX MVF 全称为"SmartX Multi-View Visibility Framework"，来自 GIST 的 JongWon Kim 课题组（作者含 Usman、Rathore、Kim），首次发表于 IEEE NetSoft 2017，后续期刊版本包括 MDPI Applied Sciences 2019（9(10):2045）与 Wiley ETT 2022[40][41][42]。

**工作范畴。** 它是一个面向 SDN 使能的多站点云与云原生边缘盒子的多层可视化／统一监控框架，试验台横跨韩国 GIST、西班牙 NEC 与巴西 UFRGS 三地[40][41]。

**多层监控。** 判定为支持：其 README 列出 resource、slice、flow、workload 四层可见性，v2 版本支持 Overlay 基础的 Underlay Resource-layer、Physical Resource-layer、Virtual Resource-layer 与 Flow-layer[43][44]。

**数据来源。** 指标加上报文/流量（packet/flow）遥测[40][41]。其采集栈包括 Intel Snap Telemetry Framework、sFlow、基于 eBPF 的报文采集、SDN 控制器与自定义 Java 采集器；传输用 Kafka + Zookeeper；存储用 MongoDB + Elasticsearch + InfluxDB；可视化用 NodeJS/Express/Vis.js/D3.js/Bootstrap[43]。

**多租户。** 需要注意关键限定：SmartX MVF 只是按租户标签对遥测进行归因（Tenant ID/Project ID 打标签，在 OpenStack 多租户与 NFDV 场景验证），这属于归属而非隔离，不应等同于平台级多租户能力[40][41]。

**开源状态与矛盾澄清。** 早期核验卡片曾得出"未找到 SmartX MVF 的公开 GitHub 仓库，因此截至 2022 年初未被确立为独立发布的开源代码库"的结论，该结论已被后续一手证据推翻（已备案为 conflict_ed9db8，采纳后续核验）[40]。实际情况是：一方公开仓库 SmartX-Team/Visibility-SmartX-MultiView 创建于 2017-12-29，最后一次推送为 2018-10-17，共 121 次提交，visibility 为 public，因此在 2022 年初代码是公开可得的，但没有 LICENSE 文件（GitHub license=null）[43]；仓库由框架原作者本人发布（GitHub 用户 smartx-usman，隶属 SmartX-Team 组织账户），README 写明"SmartX Multi-View is an Open-source implementation of SmartX Multi-View Visibility Framework (MVF) ... for Multisite SDN-Cloud Playgrounds"，部署要求 Ubuntu 16.04.03 LTS（Xenial），仓库指标为 0 stars、1 fork、11 watchers、主语言 JavaScript、体积约 131059 KB，项目由韩国 MSIT/IITP 的 K-ONE 计划资助[43]。此外还有 K-OpenNet/OpenStack-MultiView 上游仓库（创建于 2016-02-16，推送持续到 2022-10-05）与 SmartX-Team/OpenStack-MultiView 分支（创建于 2020-09-14），二者自我描述为"Open-source visibility software ... over Multi-site SDN-Cloud Playgrounds"，同样未检测到许可证文件[44][45]。更直接的佐证是 2017 年 NetSoft 原始论文摘要的原话："所提出的开源框架旨在简化用于采集、验证、集成、存储、暂存和可视化的可见性工作流"——作者自己称其为 open-source framework；MDPI 2019 版本亦引用了托管在 Git 上的原型与开源技术栈（psd3/D3.js、Kibana、REST API）[41][42]。综合判定：截至 2022 年初 SmartX MVF 源码公开且自称开源，但缺少正式 OSI 许可证，属于"公开源码但未获正式开源许可"的状态，故对比表标注为"部分开源"。

### 4.5 CLAMBS：跨层多云应用监控与基准测试

CLAMBS 的期刊版全称是《Cross-Layer Multi-Cloud Application Monitoring and Benchmarking as-a-Service》（Alhamazani 等），其会议前身为《CLAMS: Cross-Layer Multi-Cloud Application Monitoring-as-a-Service Framework》，发表于 IEEE SCC 2014（DOI 10.1109/SCC.2014.45，pp. 283–290）；期刊版载于 IEEE Transactions on Cloud Computing（2015 年，vol. 7, pp. 48–61），对应 arXiv:1502.00206（2015-02-01 提交，v2 于 2015-04-29），作者博士论文（UNSW, 2016）确认了 CLAMBS 命名[33][46]。

**工作范畴。** 面向多云（Amazon EC2/AWS 与 Microsoft Azure）的跨层 IaaS/PaaS/SaaS 应用 QoS 监控与基准测试；它明确不是一个边缘/微服务原生系统——Souza 等（2018）指出 CLAMBS"缺乏在边缘监控微服务的能力"[33][47]。

**多层监控。** 判定为支持，且是其定义性能力：它监控并基准测试分布在多个云层级与多个云服务商中的单个应用组件（数据库、Web 服务器），提出了按云服务层级列出 QoS 参数的多层监控模型，论文中 Table 1 的标题即为"Monitoring across different layers"[33]。

**数据来源。** 仅指标/QoS 数值，通过 SNMP、SIGAR、HTTP 与自定义 API 获取并存入 MySQL；不含日志与追踪。文档中记录了自定义 SNMP OID：进程（tomcat）CPU 为 .1.3.6.1.9.1.1.0.0，进程内存为 .1.3.6.1.9.1.1.0.1[33]。

**基准测试与架构。** 基准测试指标包括 Network Latency、Network Bandwidth、Network download speed 与 Network upload speed；负载由 JMeter（HTTP 与 SQL sampler）生成，测试文件大小为 50 MB、100 MB 与 200 MB[33]。体系结构为 Manager + Monitoring agent + Benchmarking agent，采用拉取/轮询的概念验证实现并通过广播完成 agent 发现，agent 与 manager 之间用 RESTful Web services 加 SNMP 通信，agent 上运行 Apache Tomcat（HTTP 端口 80），可选支持分层的 sub-manager/super-manager，对外通过 RESTful API 暴露数据[33]。测试床地理分布为：manager 在悉尼，agent 在美国弗吉尼亚与新加坡；Azure 虚拟机规格为 768 MB 内存、1 GHz 共享 vCPU、64 位 Windows 客户机，使用 EBS/XDrive 持久化[33]。

**多租户与开源状态。** 两篇论文中均无 tenant/multi-tenancy 表述，判定为未涉及；与之相近的主张是云服务商无关性/异构支持[33]。截至 2022 年初未找到任何仓库或许可证声明，仅为概念验证/原型，判定为"未被确立为开源"[33]。

### 4.6 其他有代表性的雾/边缘监控学术方案

为保证对比不止于五个指定名称，此处补充独立枚举来源 arXiv:2206.07091v2 所收录的其余雾/边缘监控系统。该综述的检索漏斗为：以"(Fog OR Edge) AND (Monitor* OR Observability)"为检索串，在 Scopus、Web of Science、ACM DL、IEEE Xplore 中检索得到 791 篇去重研究，经标题/摘要筛选剩 75 篇，最终完整分析 10 个雾监控方案[38]。十个方案的名单及开源标记为：FMonE（2018，Yes）、PyMon（2017，Yes）、Prometheus Stack（2018，Yes）、Osmotic Monitoring（2018，No）、SCB（Support and Confidence Based Monitoring，2019，No）、Monitoring for Fog and Mobile Cloud（Mobile/Sensu，2018，No）、FogMon（2022，Yes）、Switch（2018，Yes）、TEEMon（2020，Yes）与 Rule Based（2019，No）[37][38]。按该综述的多层判据（被监控层 ∈ {Infra, Platform, Service}），只有 FMonE 与 Mobile/Sensu 方案覆盖全部三层；FogMon、TEEMon、SCB、Osmotic 仅覆盖基础设施层[38]。其中 Osmotic Monitoring 以 CLAMBS 为基础[37][38]。该综述还提到相关工作中出现的组件与技术栈，包括 OpenMetrics、StatsD、Cassandra、Docker、Kubernetes、IoTDeviceMonitor、Sensu、Graphite 与 Grafana，以及所引用的其他分类学研究（Abderrahim 等 2017、Taherizadeh 等 2018a、Abreha 等 2021、Ward & Barker 2014、Syed 等 2017、Aceto 等 2013、da Rosa Righi 等 2019）[38]。

### 4.7 学术方案的共性局限

横向比较上述方案，可以提炼出四条一致的规律。第一，遥测类型高度单一：五个指定方案全部只处理指标类数据（EMMCS 的 SNMP/QoS、ZerOps4E 的资源指标、FMonE 的周期指标、SmartX MVF 的指标加报文/流量、CLAMBS 的 SNMP/SIGAR QoS），没有任何一个原生处理分布式追踪；综述层面的结论同样是"十个方案中没有一个采集追踪，只有一个采集日志"[37][38]。第二，多租户几乎不被考虑：EMMCS、ZerOps4E、FMonE 与 CLAMBS 的文本中完全没有租户相关表述，只有 SmartX MVF 具备租户标签归因，而那是归属而非隔离[29][30][31][32][33][40]。第三，多层监控是少数派：只有 FMonE（基础设施/平台/服务三层）、CLAMBS（跨层 IaaS/PaaS/SaaS 模型）与 SmartX MVF（resource/slice/flow/workload 四层）作出了显式主张，EMMCS 与 ZerOps4E 均未主张[31][33][43]。第四，工程可持续性弱：除 FMonE 与 SmartX MVF 外，EMMCS、ZerOps4E 与 CLAMBS 均未留下可获得的代码库；这些方案自身也承认处于早期阶段（如 EMMCS 自述为 early-stage）[30][32][33][43]。

这些局限恰好对应第 3 章所列的功能要求缺口——尤其是跨信号关联、拓扑自动映射与统一事实来源三项。换言之，截至 2022 年初，学术界的边缘/雾监控原型主要解决"在资源受限节点上低成本地采到指标"，而工业界平台主要解决"把多信号关联起来并可探索"，两者之间的空白正是后来边缘可观测性研究的出发点。

## 5. 工业界方案：开源与商业可观测性平台

本章按"单一信号工具—插桩标准—一体化平台"的能力梯度梳理八个主要工业方案，全部状态锚定截至 2022 年初。判定原则是区分产品自身原生能力与通过集成才能获得的能力。

### 5.1 Prometheus：仅指标的时序数据库与告警工具包

Prometheus 的官方名称为"Prometheus - Monitoring system & time series database"（prometheus.io）[16]。其官网自述为"面向你的系统与服务的开源指标与监控。为你的告警、仪表盘及其他用例进行插桩、采集、存储与查询指标"；FAQ 进一步称"Prometheus 是一个拥有活跃生态的开源系统监控与告警工具包。它是唯一被 Kubernetes 直接支持的系统，也是云原生生态中的事实标准"[16]。角色上它是存储/查询后端（时序数据库），同时通过基于服务发现的拉取方式采集指标[16]。

**数据来源：** 仅指标。它以维度化数据模型建模时间序列（指标名 + 键值标签对），原生不存储日志或追踪；查询语言为 PromQL，告警规则基于 PromQL，另有独立的 Alertmanager 组件负责通知、去重与静默；对无法被拉取的短作业可通过 Pushgateway 接收推送[16]。**多租户：** 核心 Prometheus server 不具备原生多租户，单个 Prometheus 服务器实际上是单租户的（"Prometheus servers operate independently and only rely on local storage"）；多租户需通过外部配套系统与部署模式实现，例如 Cortex——被描述为"水平可扩展、高可用、多租户的 Prometheus 与 OpenTelemetry 长期存储方案"[16][48]。**多层覆盖：** 借助 exporter 与集成（"数百个官方与社区贡献的集成"，以及覆盖绝大多数主流语言的插桩库）可跨 Kubernetes、容器、虚拟机与裸金属采集基础设施与应用层指标，但它本质上是指标这一层，而非全栈一体化平台[16]。**开源：** 完全开源——"Prometheus 是 100% 开源且社区驱动的。所有组件都以 Apache 2 License 在 GitHub 上提供"，它是继 Kubernetes 之后第二个从 CNCF 毕业的项目[16]。证据时间边界说明：官网当前内容（访问于 2026 年）显示版本 1.8 已过时并提及 PromCon EU 2026，但上述 Apache 2.0 许可、CNCF 毕业与仅指标的定位在 2022 年前即已稳定成立[16][49]。

### 5.2 Jaeger：仅追踪的分布式追踪平台

Jaeger 的官方名称为"CNCF Jaeger, a Distributed Tracing Platform"（jaegertracing.io / github.com/jaegertracing/jaeger），由 Uber Engineering 创建，灵感来自 Google 的 Dapper 论文与 OpenZipkin 社区；自 2017 年 9 月起由 CNCF 托管，2019 年成为 CNCF 毕业项目[18][19][50]。它主要是追踪的收集器 + 存储/查询后端 + UI，而不是生产者——应用先通过 SDK/OpenTracing/OpenTelemetry 插桩，Jaeger 再负责接收、存储、查询与可视化；核心组件包括插桩库、agent、collector、query service、存储后端与 UI[18]。CNCF 列举的用例为分布式上下文传播、分布式事务监控、根因分析、服务依赖分析以及性能/延迟优化，可部署在 Kubernetes 上[19]。

**数据来源：** 仅追踪（分布式追踪 span），不把指标或日志作为主要数据类型；存储后端包括 Cassandra、Elasticsearch（以及后来的 OpenSearch）、Badger 与内存；摄取协议历史上为 Jaeger 原生加 Zipkin，v2 才围绕 OTLP 重新架构[18]。**多租户：** 非原生。Jaeger 团队官方文章《Jaeger and multitenancy》（Juraci Paixão Kröhling 撰写，早于 2022 年初）明确写道："请注意 Jaeger 是以单租户场景为前提构建的，没有对多租户的显式支持。"[18][51] 租户可以通过部署手段近似实现：一是在 span 层面注入租户信息（如 JAEGER_TAGS 环境变量设为 TENANT=tenant-1），二是存储层隔离，三是 agent/collector 分离部署[51]。**多层覆盖：** 工作在应用/微服务层做请求级追踪（跨服务上下文传播），基础设施层的指标监控不在其范围内[18]。**开源：** 完全开源，Apache 2.0 许可（"Copyright (c) The Jaeger Authors. Apache 2.0 License."）[18]。需要注意的时间陷阱：当前 GitHub README 提及 Jaeger v2（2024 年 11 月发布），晚于本报告边界；就 2022 年初而言 Jaeger 处于 v1.x，使用 OpenTracing/Jaeger 原生加 Zipkin 摄取[18]。

### 5.3 OpenTelemetry：跨三类信号的插桩标准与收集框架

OpenTelemetry（OTel）是 CNCF 项目（opentelemetry.io），2019 年由 OpenTracing 与 OpenCensus 合并而成[23][52]。它的定位是可观测性框架／插桩标准，而不是存储后端——本质是遥测的生产者加收集者[23]。官方规范状态页写道："OpenTelemetry 按信号逐个开发。Tracing、metrics、baggage 和 logging 都是信号的例子……每个信号由四个核心组件构成：APIs、SDKs、OpenTelemetry Protocol（OTLP）与 Collector。"[23] 厂商侧 Dynatrace 把它描述为"一个用于日志、指标与追踪的开源标准"[52]。组件包括 Specification、Data model、各语言 API、实现 API 的 SDK、OTLP 协议与 Collector（接收/处理/导出遥测到后端——"Collector 不打算成为你的遥测数据的最终目的地，Exporter 是 Collector 把数据发送到一或多个后端的方式"）[23][53]。

**数据来源：** 追踪、指标、日志（外加 baggage 与 profiles）。截至 2022 年初的成熟度并不均衡：Tracing 的 API/SDK 已稳定（客户端 v1.0），Metrics 仍在积极开发（API 稳定、SDK 混合、数据模型随 OTLP 发布），Logs Bridge API/SDK 尚在收尾（日志处理通过 Stanza 捐赠加入 Collector）；因此完整的三信号支持是在 2021—2022 年间逐步成熟的，其中追踪在 2022 年初最为成熟[23][53]。**多租户：** 在产品意义上不适用——OpenTelemetry 是插桩/API/SDK 标准与厂商中立的收集器，不是托管的多租户数据存储，租户与隔离取决于所选下游后端[23]。**多层覆盖：** 概念上支持——它被设计为在应用、库与基础设施各层插桩并以统一的语义约定关联 traces/metrics/logs（"所有插桩共享相同的语义约定"）[23]。**开源：** 完全开源，Apache 2.0；作为 CNCF 项目在 2022 年初处于孵化阶段（OpenTelemetry 于 2025 年才从 CNCF 毕业）[23]。插桩方式上，规范区分手工插桩（针对 API 编码）、自动插桩（不改源码，采用代码操纵、monkey patching、eBPF）与原生插桩（库直接使用 OTel API）；参与角色分为 Application Owner、Library Author、Instrumentation Author 与 Plugin Author，插件接口包括 SpanProcessor、Exporter 与 Sampler[53]。

### 5.4 ELK / Elastic Stack：日志起家的集成平台

ELK Stack / Elastic Stack 由 Elasticsearch、Logstash、Kibana 组成（外加 Beats 传输器与 Elastic Agent/Fleet），由 Elastic N.V. 开发；"ELK"即三者首字母，加入 Beats 后 Elastic 将该套件更名为"Elastic Stack"[17]。它是一个集成的可观测性加搜索/分析平台：Elasticsearch 是分布式搜索与分析引擎（面向日志、指标、追踪与文档的存储/查询后端），Logstash 是数据处理/摄取管道（采集/转换），Kibana 是可视化/仪表盘 UI 层，三者合起来构成"存储查询 + 采集 + 可视化"的一体化平台；AWS 将其描述为日志管理/搜索/分析堆栈[17]。

**数据来源：** 日志、指标、追踪/APM。特征描述为"Elasticsearch：面向日志、指标、追踪与文档的分布式搜索与分析引擎"以及"Observability：在一个界面中进行日志、指标、APM 与可用性监控"；Elastic APM 提供分布式追踪，Beats/Elastic Agent 传输日志与指标，Metricbeat/Prometheus 抓取提供指标，Logstash/Ingest Node 提供日志管道解析富化，因此三类信号均支持（日志是其历史核心）[17][54]。**多租户：** 支持，但是分层且依赖部署配置的：UI/对象层通过 Kibana Spaces 实现（Spaces 在 Kibana 6.x/7.x 引入，2022 年初已可用，每个 space 拥有自己的仪表盘、可视化、保存搜索与数据视图，对其他 space 的用户不可见），数据层则需要 Elasticsearch 索引级安全与 RBAC（含字段级与文档级安全）[17][28]。关键限定来自 elastic/kibana GitHub issue #96101 的原话："Spaces 是用来做多租户的 Kibana 对象，而不是底层的 Elasticsearch 索引或文档"[27]——也就是说 Spaces 只给条目打上 space id 标记，并不物理分离数据；真正的数据隔离需要额外限制角色只能访问租户专属的索引模式，或使用独立索引/独立部署；常见的 MSSP 模式是每个客户一个 Kibana Space 加上受命名空间限定的角色（较新堆栈还可配合 Fleet agent-policy namespaces）[27]。**多层覆盖：** 支持——基础设施监控、应用/APM 监控、日志监控与可用性/合成监测跨层覆盖，另含 SIEM/安全分析[17]。**开源：** 需要精确表述，不能简单标为开源。历史上是 Apache License 2.0；2021 年 1 月 21 日 Elastic 宣布不再以 Apache 2.0 发布 Elasticsearch 与 Kibana 的新版本（自 v7.11 起），改为双许可：Elastic License 或 SSPL；开放源代码促进会（OSI）明确指出 SSPL 不是开源许可，这一变更直接催生了 AWS 的 OpenSearch 分支[17][55]。因此截至 2022 年初，Elastic Stack 应标注为 source-available（源码可得）而非 OSI 意义上的开源；2024 年重新加入 AGPLv3 属于边界之外的事件，不予采纳[55]。此项与 Datadog Agent 的许可变更一并备案为 conflict_12d644，处理方式是"是否开源"一列按 OSI 口径判"否"并注明许可演变。

### 5.5 IBM Instana Observability：自动化优先的全栈 APM

官方名称为 IBM Instana Observability（前身为"Instana"，品牌写作"IBM® Instana® Observability"/"Instana Enterprise Observability Platform, powered by Automated APM"），Instana 被 IBM 收购（2020 年宣布），交付形态为 SaaS（"IBM Instana Observability SaaS"）以及本地/面向政府的变体[24]。它是一体化平台：既是采集器（Instana agent / AutoTrace host sensor），又是带 UI 与 REST API 的存储/查询/分析后端；IBM 的表述是"自动观察、监控并修复你的整个应用栈"，它会"自动摄取可观测性指标，追踪每一个请求并剖析所有进程，覆盖 250 多个平台、14 种语言以及 CI/CD 流水线"，并自动发现、映射与监控全栈[24]。

**数据来源：** 追踪、指标、日志/事件。IBM APM 页面列出的关键特性为 Full Stack APM、Discovery and monitoring、Logs in context、Distributed tracing、Unbounded analytics 与 Root cause analysis；其中"零成本自动追踪……在整个应用栈（包括浏览器与移动应用、数据库以及单行代码）上进行完整的分布式追踪且零采样"，指标粒度为 1 秒[24][8]。**多租户：** 通过 RBAC 与组织作用域、账户级机制实现，适合企业内多团队与服务商多客户场景，但并非超大规模 CSP 级的硬隔离[24]。**多层覆盖：** 自动发现主机、容器、微服务及中间件/数据库并建立全栈拓扑[24]。**开源：** 否，专有（IBM 商业产品；Agent 曾在 GitHub 发布源代码，但平台整体不开源）[24]。

### 5.6 Splunk：以日志与索引为中心的数据平台

官方名称涵盖核心产品"Splunk Enterprise"（本地部署引擎）与"Splunk Cloud Platform"，可观测性套件"Splunk Observability Cloud"（含 Splunk APM、Splunk Infrastructure Monitoring、Splunk Log Observer）以及 IT 运维应用"Splunk ITSI"（IT Service Intelligence）。时间边界提示：Splunk 被 Cisco 收购的交易于 2023 年完成，因此截至 2022 年初它仍是一家独立的上市公司（Splunk Inc.）[26]。定位为一体化平台／存储查询后端：Splunk Enterprise 是通过 Search Processing Language（SPL）"采集、索引并可视化数据"的数据平台，构建在带有用于存储与处理的索引器的分布式架构之上，可水平扩展到 PB 级；Splunk APM 提供全保真追踪，Splunk Infrastructure Monitoring 提供指标（源自 SignalFx）[26]。

**数据来源：** 日志、指标、追踪（外加事件，即 MELT）。官方表述为"摄取日志、指标与追踪……支持完整可观测性：日志、基础设施指标与 APM 数据"，Splunk 博客亦使用"可观测性三支柱：logs、metrics 和 traces（有时加 events 即 MELT）"的说法[26][15]。**多租户：** 结论是"是，但依赖部署与版本"。截至 2022 年初，核心 Splunk Enterprise 并未提供一个全局的"原生多租户"开关；实现路径有二：一是 RBAC 加索引级权限——Citrix uberAgent 官方实践指南称"Splunk 提供适当的 RBAC 控制，完全支持多租户"，具体做法是让不同租户/用户只能访问特定索引（客户专属索引），这是服务商/MSSP 在 Splunk Enterprise 与 Splunk Cloud 中的标准做法；二是 Splunk SOAR/Phantom 确实拥有一等的原生多租户特性（"启用多租户以便一个安全团队管理多个独立客户，同时隔离他们的客户资产与数据"），但它仅支持 Splunk SOAR 的本地部署版本，社区版许可证只允许一个租户，默认系统租户 id 为 0[26][36][56]。服务商版本历史上还提供过租户构造（如 SPLUNKS 式托管），但这些均属版本/部署特定而非通用核心特性[36]。**多层覆盖：** 基础设施→应用→业务服务链路贯通：Infrastructure Monitoring 管基础设施、APM 管服务、ITSI 管业务服务层[26]。**开源：** 否，专有（Splunkbase 上有开放的生态应用/插件并支持 OpenTelemetry 摄取，但核心产品闭源）[26]。

### 5.7 Dynatrace：自配置的全栈平台与统一数据层

官方名称为"Dynatrace Platform"/Dynatrace Hub，核心 agent 为 OneAgent，AI 引擎为 Davis AI，路由组件为 Environment ActiveGate；交付形态包括 Dynatrace SaaS（云托管，由 Dynatrace 运维）与 Dynatrace Managed（自托管在客户基础设施上）[34][57]。它是一体化平台，同时承担采集（OneAgent）、处理/路由（ActiveGate）、存储/查询后端（Dynatrace Cluster）、分析（Davis AI）与单一玻璃 pane UI 五种角色；Dynatrace 称 OneAgent"自动采集你被监控环境中的所有可观测性信号，如追踪、指标、日志、拓扑、剖析、元数据与行为数据"，并自称"自我配置的 full-stack 监控"[34][57]。

**数据来源：** 指标、事件、日志、追踪（MELT），外加拓扑、剖析与 RUM。OneAgent"在你的技术栈每一层采集指标……云实例、主机、网络、进程、服务、容器以及真实用户体验"，包含分布式追踪（PurePath）、日志监控、真实用户监控与代码级洞察（Java、.NET、Node.js、Go 注入），Davis AI 负责因果/根因分析[34][14]。**多层覆盖：** 显式支持，从云实例到主机、进程、服务与容器逐层覆盖，Smartscape 提供实时拓扑[14]。**多租户：** 以环境（environment）为单位，配合 management zones 与 RBAC 做作用域划分[34]。**开源：** 否，专有（仅 API/SDK 开放）[34]。其在可观测性方法论上的主张（Smartscape 拓扑映射、Grail 统一数据集、反数据孤岛）已在第 3 章详述；需要提醒的是该电子书页面当前含 2022 年后元素（如 2024 年截图与 2026 年 Gartner 引用），本报告仅采用其早于 2022 年即已确立的能力描述（Smartscape、PurePath、OneAgent、Davis 早于 2022 年，Grail 于 2021 年公布），此时间边界问题已并入 conflict_12d644 备案[14]。

### 5.8 Datadog：代理加 SaaS 后端的集成平台

官方名称为 Datadog，是一个 SaaS 可观测性与安全平台；核心组件包括 Datadog Agent（采集器）、APM（追踪）、Log Management、Infrastructure Monitoring，另有 RUM/Synthetics/Security，文档位于 docs.datadoghq.com[21]。架构上采用 agent 模式：在主机、容器与 Kubernetes Pod 上部署轻量采集器，把遥测转发到 Datadog 的 SaaS 后端进行索引与关联，从而把指标、追踪（APM）、日志、基础设施与安全监控统一到单一玻璃 pane；它同时充当采集器、存储/查询后端与分析/UI，并提供 650 余个集成[21][58]。

**数据来源：** 指标、日志、追踪（外加事件、RUM、合成监测、剖析与安全）。官方 APM 文档称"Datadog APM 提供 AI 驱动的、代码级的分布式追踪，从浏览器与移动应用到后端服务与数据库……与其他遥测数据无缝关联"；自定义指标、主机指标、日志管道/索引/归档与 trace explorer 均已具备，并可把追踪与数据库监控、RUM、日志、合成监测和剖析互相关联，跨信号关联依托 Unified Service Tagging[21]。**多租户：** 原生支持，通过账户结构实现——官方文档《Managing Multiple-Organization Accounts》允许一个账户下建立父/子组织，并结合 RBAC 与标签作用域进行隔离[21][35]。**多层覆盖：** 支持，覆盖主机、容器、Kubernetes、服务、浏览器与数据库[21]。**开源：** 否，核心平台闭源；一项重要的许可变化是其 Agent 在 2021 年从 BSD-3/Apache 时代改以 BSL（Business Source License）发布，仅旧版可查[21][59]。

### 5.9 开源与商业之间的结构性取舍

把这八个方案放在一起，可以看清 2022 年初工业生态的三条分界线。第一条是信号宽度：OpenTelemetry 与 Elastic Stack、Instana、Splunk、Dynatrace、Datadog 覆盖三类及以上信号，而 Prometheus 只做指标、Jaeger 只做追踪[16][18][23][17][24][26][34][21]。第二条是产品角色：Prometheus 与 Jaeger 是"存储/查询后端 + 采集器"，OpenTelemetry 刻意不做存储（"Collector 不打算成为你的遥测数据的最终目的地"），一体化平台则同时占据采集、存储、分析与 UI 四层[16][18][23][34][21]。第三条是多租户的成色：只有 Datadog 提供了原生的父子组织结构，其余方案要么依赖外部组件（Prometheus→Cortex/Thanos）、要么依赖部署配置（Elastic 的 Spaces+RBAC、Splunk 的 RBAC+索引、Instana 的 RBAC/组织作用域、Dynatrace 的环境+management zones），而 Jaeger 官方直接声明其为单租户设计、OpenTelemetry 则完全不适用该维度[16][18][51][23][27][26][36][34][21]。此外还需注意两条与"开源"标签相关的现实：Elastic Stack 自 2021 年 1 月的 v7.11 起转为 Elastic License/SSPL 双许可且 OSI 认定 SSPL 非开源[17][55]；Datadog Agent 于 2021 年改以 BSL 发布[59]。这两起变更都发生在时间边界之内，直接影响"是否开源"一列的判定口径。

## 6. 解决方案综合对比表

本章按用户指定的六个字段——解决方案名称、工作范畴、多租户支持、多层监控支持、数据来源、是否开源——对五个学术界方案与八个工业界方案进行统一对比。判定口径如下：**"是"**表示有直接文献或官方文档证据；**"否"**表示有明确的否定证据（如全文检索零命中）或官方明确限定（如 Jaeger 官方定位为单租户设计）；**"N.A."**表示该维度未被方案讨论、不适用于其架构角色，或截至 2022 年初公开信息不足以判定。学术方案的负向判定（EMMCS、ZerOps4E、CLAMBS 的多租户栏）来自对其论文全文的关键词检索（tenant/tenancy 零命中），属于"未报告即不成立"的证据学判断而非功能缺失的绝对断言。

### 6.1 主对比表

| 解决方案名称 | 工作范畴 | 多租户支持 | 多层监控支持 | 数据来源 | 是否开源 |
|---|---|---|---|---|---|
| EMMCS | 多云 + 边缘（AWS/Azure/OpenStack 之上的 VM 级 QoS 监控） | N.A.（全文无 tenancy 表述） | N.A.（跨层仅作为相关工作引用，自身未主张分层模型） | 指标（SNMP OID 采集的 VM 资源状态与 QoS 统计；无日志、无追踪） | 否（研究原型，未见公开代码仓库或许可证） |
| ZerOps4E | 边缘计算环境（Kubernetes/物理服务器混合栈的 AIOps 自动化） | N.A.（全文无 tenant/tenancy 命中） | N.A.（唯一"layer"表述指所引第三方工作的 fog layer，自身未主张多层模型） | 指标（bitflow-collector 经 libvirt 采集 VM 资源指标、经 /proc 解析采集物理机指标；无日志、无追踪） | 否（论文未提供代码可用性声明；GitHub 检索无 ZerOps4E 仓库，仅其依赖 Bitflow 生态开源） |
| FMonE | 雾/边缘计算（基于 Marathon 容器编排器的性能监控与容错支撑） | N.A.（任何已定位来源均未提及多租户） | 是（明确"prepared to monitor infrastructure, platform and service layers"） | 指标（周期性拉取+推送采集；雾计算十方案综述证实无方案采集追踪、FMonE 不在采集日志之列） | 是（GitHub execo-utilities-g5k 仓库；独立综述 Table 2 标注 Open-source = Yes） |
| SmartX MVF | SDN 使能的多站点云与云原生边缘盒子（跨韩国 GIST、西班牙 NEC、巴西 UFRGS 三地试验台） | 是（租户归因标签：以 Tenant ID/Project ID 为遥测打标签，OpenStack/NFDV 场景验证；属归属而非隔离） | 是（资源层、切片层、流层、工作负载层四层视图；v2 支持 Overlay-based Underlay Resource-layer/Physical/Virtual/Flow-layer） | 指标 + 日志/包与流分析（Prometheus 抓取与 StatsD 推送指标、NetData 系统指标、Zeek/Bro 网络流量日志、Tstat 流分析、Esper CEP，经 InfluxDB/Kafka/Grafana/Kibana 汇聚） | 部分开源（自述"open-source framework"，≥3 个第一方公开 GitHub 仓库，但无正式 LICENSE 文件） |
| CLAMBS | 多云应用监控与基准测试即服务（AWS EC2 + Microsoft Azure，非边缘/微服务原生） | N.A.（两版论文均无 tenancy 表述；相近主张为云供应商无关性） | 是（定义性能力：跨 IaaS/PaaS/SaaS 层监控并基准测试分布于各层的数据库、Web 服务器等组件，论文 Table 1 题为"Monitoring across different layers"） | 指标（经 SNMP、SIGAR、HTTP 与自定义 API 采集的 QoS 值，存于 MySQL；含 JMeter 生成的网络延迟/带宽/上下载速率基准指标；无日志、无追踪） | 否（概念验证/原型，任何来源均未给出仓库或许可证） |
| Prometheus | 云原生/容器化基础设施与服务监控 + 时序数据库（CNCF 毕业项目） | 否（核心服务器原生不支持，需借助 Cortex/Thanos 等外部组件实现） | 是（主机、容器、Kubernetes 对象与服务端点均可由 exporter 分层插桩，配 Alertmanager 告警路由） | 指标（拉取式指标采集，Pushgateway 接收无法拉取端的推送；不含日志与追踪） | 是（Apache 2.0） |
| Jaeger | 分布式系统的分布式追踪平台（CNCF 毕业项目，源自 Uber，受 Dapper 启发） | 否（官方明确"built for single-tenant with no explicit support for multi-tenancy"，可经 span tag、存储后端隔离或 agent/collector 分离变通） | 是（覆盖微服务调用链及其服务依赖拓扑；无分层数据模型的显式主张） | 追踪（Jaeger SDK/OpenTracing 埋点产生 Span；本身不是数据生产者，存储后端可选 Elasticsearch/Cassandra 等） | 是（Apache 2.0） |
| OpenTelemetry | 跨语言可观测性插桩标准/框架（2019 年由 OpenTracing 与 OpenCensus 合并而来，CNCF 孵化项目） | N.A.（纯生产者+收集器角色，不提供存储后端，租户隔离由所选后端决定） | 是（API/SDK/OTLP/Collector 对 traces、metrics、logs 三大信号统一建模，语义约定覆盖应用/库/基础设施层） | 指标 + 日志 + 追踪（截至 2022 年初：Tracing GA；Metrics API 稳定、SDK 开发中；Logs Bridge 尚在收尾） | 是（Apache 2.0） |
| ELK Stack（Elastic Stack） | 通用日志/指标/APM 集成观测与分析平台（Elasticsearch + Logstash + Kibana + Beats/Elastic Agent） | 是（Kibana Spaces 提供 UI/对象级逻辑隔离，需叠加 Elasticsearch 索引级 RBAC 才能实现真正的数据隔离） | 是（Beat 覆盖主机、容器、网络、数据库、APM 各层，索引命名体现层级） | 指标 + 日志 + 追踪（日志经 Logstash/Ingest Node 管道解析富化；指标经 Metricbeat/Prometheus 抓取；APM Server 提供事务级追踪） | 否（截至 2022 年初为 source-available：2021 年 1 月 v7.11 起默认改采 SSPL/Elastic License 双许可，不再属 OSI 开源；历史 Apache 2.0 分支仍可获取） |
| Instana（IBM Instana Observability） | 企业级全栈 APM/可观测性 SaaS 平台（2020 年被 IBM 收购，另有 On-Prem/Government 变体） | 是（以 RBAC 与组织作用域承载多团队/多客户使用；非超大规模 CSP 级硬隔离） | 是（自动发现主机、容器、微服务及中间件/数据库的全栈拓扑，1 秒粒度指标） | 指标 + 日志 + 追踪（AutoTrace 零采样全量追踪；日志摄取关联；1s 粒度指标） | 否（专有 SaaS；Agent 曾在 GitHub 发布源代码，平台整体不开源） |
| Splunk | 机器数据分析/SIEM 与可观测性集成平台（Splunk Enterprise/Cloud Platform、Observability Cloud、ITSI） | 是（部署/版本相关：Enterprise/Cloud 以 RBAC+按租户索引权限实现，官方实践指南称"Splunk provides appropriate RBAC controls, fully supporting multi-tenancy"；原生 tenant 特性仅限本地部署的 SOAR/Phantom） | 是（基础设施→应用→业务服务链路贯通：Infrastructure Monitoring 管基础设施、APM 管服务、ITSI 管业务服务） | 指标 + 日志 + 追踪（以日志为核心的搜索分析引擎，SPL 查询；APM 提供追踪，Infrastructure Monitoring 提供指标） | 否（专有商业软件） |
| Dynatrace | 一体化全栈可观测性与安全智能平台（Dynatrace SaaS / Dynatrace Managed 两种交付） | 是（环境级租户隔离，辅以 management zone 与 RBAC 作用域） | 是（OneAgent 单机部署即覆盖主机、容器、进程到代码方法级的全部层栈，Smartscape 实时拓扑） | 指标 + 事件 + 日志 + 追踪（OneAgent 统一采集 MELT；Davis AI 自动根因分析） | 否（专有平台；仅 API/SDK 开放） |
| Datadog | SaaS 可观测性与安全集成平台（650+ 集成，Infrastructure/APM/Log Management/RUM/Synthetics/Security） | 是（原生父子组织多租户 + RBAC/标签作用域） | 是（基础设施、容器、微服务、前端与合成监控各层统一覆盖） | 指标 + 日志 + 追踪（Agent 采集指标与日志，APM 采集追踪，Unified Service Tagging 跨信号关联） | 否（核心平台专有；Agent 2021 年由 BSD-3 改闭源 BSL 2021，仅旧版可查） |

### 6.2 逐行判定依据说明

**EMMCS**：IJACSA Vol. 10 No. 1（2019, pp. 619–629, DOI 10.14569/IJACSA.2019.0100178）全文核验显示：多租户关键词零命中，判 N.A.[32]；"layer/cross-layer"仅出现在对相关工作（Zeginis 2013 与 CLAMS）的引述中，EMMCS 自身贡献是边缘侧 SNMP 的 VM/QoS 监控而非显式的 IaaS/PaaS/SaaS 分层模型，故多层栏亦判 N.A.[32]；遥测仅有每 VM SNMP agent 的资源状态指标与 QoS OID，无日志无追踪[32]；未找到任何公开代码发布，仅为自述早期阶段的研究原型（sysstat 实测显示 MP 的 CPU 与内存开销在每 CSP 10→70 台 VM 扩展时保持极低）[32][39]。

**ZerOps4E**：IEEE Big Data 2020（2020-12-10, pp. 3470–3475；arXiv:2102.09001v1, 2021-02-12）全文核验：tenant/tenancy 零命中、multi-layer 零命中（唯一"layer"指被引第三方工作的 fog layer）[30]；遥测为 metrics-only（libvirt 采集 VM 资源指标、/proc 解析采集物理机指标）[30]；论文中仅有的 GitHub 链接全部指向第三方 Bitflow 生态（go-bitflow-collector、bitflow-k8s-operator 等），无 ZerOps4E 专属发布，GitHub 检索亦无匹配仓库，故开源判"否"[29][30]。

**FMonE**：《FMonE: A Flexible Monitoring Solution at the Edge》（Brandón et al., WCMC 2018）基于 Marathon 编排器（其他满足要求的容器方案亦可），面向雾/边缘的性能监控与容错支撑，集中式且分层的拓扑、周期采集、拉/推双通信模式；多层监控为原文直接主张（infrastructure/platform/service 三层，另实现监控数据过滤）；数据来源仅指标——独立枚举综述（arXiv:2206.07091v2）证实十个雾计算方案无一采集追踪、仅一个采集日志且非 FMonE；多租户在任何已定位来源中均未出现，判 N.A.；开源判"是"，依据 GitHub execo-utilities-g5k 仓库与该综述 Table 2 的 Open-source=Yes 标注（同表列出其优点为模块化、灵活架构、真实试验台，缺点为不自适应、绑定 Marathon；Grid5000 试验台 78 VM 评估显示低开销可扩展）[31][38]。

**SmartX MVF**：IEEE NetSoft 2017 起源论文明确自述"the proposed open-source framework"，另有不少于 3 个第一方公开仓库佐证，但 GitHub license 字段为空（无正式 LICENSE 文件），故开源栏记"部分开源"（该矛盾已备案为 conflict_ed9db8 并按后续核验处理）[41][42][43]；多租户判"是"的依据是其遥测打标签体系中的租户归因（Tenant ID/Project ID，OpenStack 多租户与 NFDV 场景验证），正文注明这是归属而非隔离[40][41]；多层判"是"（README 列 resource/slice/flow/workload 四层，v2 支持 Overlay-based Underlay Resource-layer、Physical Resource-layer、Virtual Resource-layer、Flow-layer）[43]；数据来源横跨指标与日志/包流两类（Prometheus、StatsD、NetData、Zeek/Bro、Tstat、Esper、Grafana、Kibana、InfluxDB、Kafka 组合）[40][41][43]。

**CLAMBS**：全称 Cross-Layer Multi-Cloud Application Monitoring and Benchmarking as-a-Service（IEEE TCC 2015, vol. 7, pp. 48–61；前身 CLAMS，IEEE SCC 2014, pp. 283–290）；多层判"是"是其定义性能力——跨 IaaS/PaaS/SaaS 层监控并基准测试分布各层的应用组件，论文 Table 1 即题为"Monitoring across different layers"[33]；遥测为 SNMP（含自定义 OID：tomcat 进程 CPU .1.3.6.1.9.1.1.0.0、内存 .1.3.6.1.9.1.1.0.1）、SIGAR、HTTP/自定义 API 采集的 QoS 指标入 MySQL，加 JMeter 基准指标（网络延迟、带宽、上/下载速率，50/100/200 MB 测试文件），无日志无追踪[33]；多租户无任何表述判 N.A.[33]；仅有概念验证原型判"否"[33]。Souza et al. 2018 指出 CLAMBS"lacks capability to monitor microservices at the edge"，佐证其工作范畴限于多云而非边缘微服务[47]。开销实测：管理端 CPU 从 6.25% 升至 10.92%、内存从 177.5 MB 升至 177.85 MB（代理数 5→85，30 分钟运行、1 秒查询间隔），稳定无崩溃[33]。

**Prometheus / Jaeger / OpenTelemetry**（开源组）：三者均为 CNCF 系 Apache 2.0 项目[16][18][23]。Prometheus 是拉取式指标 TSDB+告警工具包，多租户非核心原生而需 Cortex/Thanos 外挂，判"否"[16][48]；Jaeger 是追踪平台（收集器+存储/查询后端+UI，本身不产生数据），官方多租户博文自认单租户设计，判"否"[18][51]；OpenTelemetry 是插桩标准与数据生产/收集框架而非存储后端，多租户判 N.A.，三信号中截至 2022 年初 Tracing 已 GA、Metrics API 已稳定而 SDK 尚在开发、Logs Bridge 尚在收尾[23]。

**ELK Stack**：功能上覆盖日志、指标、追踪/APM 三类数据，Kibana Spaces 提供租户化的界面与对象隔离（配合 ES 索引级 RBAC 达成数据隔离），多租户判"是"[17][27]；开源判"否"是本项目最重要的口径修正——2021 年 1 月 v7.11 起默认许可改为 SSPL/Elastic License，OSI 认定 SSPL 非开源，截至 2022 年初已不属 OSI 开源（历史 Apache 2.0 分支仍在；2024 年的 AGPLv3 事件超出边界不予采纳）[17][55]。

**Instana / Splunk / Dynatrace / Datadog**（商业组）：四者均为专有集成平台、均覆盖三支柱数据、均判"是"于多租户与多层监控，但机制各异——Instana 靠 RBAC/组织作用域（2020 年并入 IBM，SaaS+On-Prem/Government，零采样全量追踪+1s 指标+自动拓扑）[24]；Splunk 靠 RBAC+按租户索引权限（官方实践指南称"fully supporting multi-tenancy"，但属部署/版本相关，原生 tenant 特性仅限本地 SOAR/Phantom）[26][36]；Dynatrace 靠环境级隔离+management zone（OneAgent 单机覆盖全栈 MELT，Davis AI 根因分析，SaaS/Managed 双交付）[34]；Datadog 靠原生父子组织（650+ 集成，Unified Service Tagging；Agent 于 2021 年由 BSD-3 改为闭源 BSL 2021）[21][35][59]。

### 6.3 选型解读

表格呈现出清晰的能力—开放性权衡格局。**其一，学术界方案普遍"窄而深"**：EMMCS、ZerOps4E、CLAMBS 三个方案的数据来源全部止步于指标，且均未处理多租户问题；只有面向雾计算分层视角的 FMonE 和脱胎于实验网络基础设施的 SmartX MVF 明确主张多层监控——这印证了第 4 章的判断：学术研究解决的是特定场景的局部监控问题，尚无任何学术方案同时具备三支柱数据、租户隔离与统一关联能力。**其二，工业界开源工具"专而活"**：Prometheus、Jaeger、OpenTelemetry 各自守住单一信号或以标准覆盖三信号，并以 Apache 2.0 保证完全开放，通过组合（OTel 插桩 → Prometheus/Jaeger/后端存储）可以拼出真开源的完整可观测性栈，代价是多租户与关联能力需要自行搭建（Cortex、存储层隔离等）[16][18][23][48][51]。**其三，商业平台"全而闭"**：四个商业方案在六个维度上几乎全满——三支柱齐备、多层覆盖、租户机制成熟——但全部不开源，且两家（Elastic、Datadog）连历史上最开放的组件都在 2021 年转向了限制性的 SSPL/BSL 许可[17][55][59]。对于截至 2022 年初的技术选型而言：若必须完全开源且需求限于指标与追踪，CNCF 组合（Prometheus + Jaeger + OpenTelemetry [+ Grafana/Loki]）是唯一路径；若需要开箱即用的全栈关联、拓扑与多租户隔离，则只能在 Elastic（source-available）、Splunk、Dynatrace、Datadog、Instana 等商业/准商业平台中选择；学术方案的价值在于思想供给——SmartX MVF 的统一接入与分层视图、ZerOps4E 的策略驱动自动化、CLAMBS 的跨层 QoS 基准方法均已可以在商业平台的产品形态中找到对应物。

## 7. 结论

截至 2022 年初，"监控 vs 可观测性"的主流共识是一种功能性区分而非严格二分：监控是对预定义指标与日志的采集、处理与展示（Google SRE 定义），可观测性则继承了控制理论中"由外部输出推断内部状态"的含义（Kálmán, 1960），在工程上意味着对"未知未知"的探索式调试能力（DORA 定义、Sridharan 2018）；同时必须承认这两个词在业界存在混用与再品牌化现象。承载这一区分的是三大支柱（logs、metrics、traces，源自 Sridharan 2018 年第 4 章；MELT 与 OTel signals 为其扩展变体）与派生自指标支柱的四大黄金信号（latency、traffic、errors、saturation，源自 Google SRE 第 6 章，辅以 USE 方法）。一个有效的可观测性系统需要满足两类条件：功能上具备统一插桩、跨信号关联与上下文富化、自动拓扑映射、单一事实来源的统一存储查询、以及症状式告警与 AIOps 辅助；基本特性上则要控制开销与基数/维度成本、支持拉取与推送双模式、具备多租户隔离、配置即代码并保持松耦合。方案对比揭示了结构性缺口：五个学术原型全部偏重指标、普遍不涉及多租户，八个工业方案则在完整性与开放性之间呈阶梯分布——完全开源的组合缺关联与租户能力，商业平台能力最全但专有且许可持续收紧。弥合这一缺口（把云原生可观测性栈下沉到资源受限的边缘节点并保持多租户隔离）正是当时研究与选型共同面对的开放问题。

## 冲突与不确定性处理记录

本研究共备案五项证据冲突，处理方式如下：（1）conflict_ed9db8——SmartX MVF 开源状态先后结论矛盾，采纳经一手仓库核验的后续结论（源码公开、作者自称开源、但无 LICENSE 文件），表中记"部分开源"；（2）conflict_4c3665——ZerOps4E 作者与发表场所著录不一致，两卡片技术判定完全一致，报告并列呈现两组署名信息并采用 canonical 的 IEEE Big Data 2020 出处；（3）conflict_4a7c8c——三支柱与 MELT/signals 口径不一，以三大支柱为主轴、其余作为扩展变体说明；（4）conflict_ea5143——"监控 vs 可观测性"是否严格二分存在证据张力，采用"功能性区分+非严格二分"的双重表述；（5）conflict_12d644——ELK 与 Datadog 的开源判定不能二值化，按 OSI 口径判"否"并注明 2021 年许可变更史，Dynatrace 页面含 2022 年后元素，仅采信其早于 2022 年的能力描述。此外，学术方案的多租户"N.A."判定属于"论文未报告"而非"确认不支持"的证据学限定，已在第 6 章口径说明中显式声明。

## References

1. Google SRE Book, Ch.6 "Monitoring Distributed Systems" — sre.google. https://sre.google/sre-book/monitoring-distributed-systems/
2. Wikipedia, "Observability (software)". https://en.wikipedia.org/wiki/Observability_(software)
3. DORA / Google Cloud, "Monitoring and observability" capability. https://cloud.google.com/architecture/devops/devops-measurement-monitoring-and-observability ; https://dora.dev/capabilities/monitoring-and-observability
4. Wikipedia, "Observability (software)" — vendor definitions section. https://en.wikipedia.org/wiki/Observability_(software)
5. Cindy Sridharan, *Distributed Systems Observability*, O'Reilly 2018, Ch.4 "The Three Pillars of Observability". https://www.oreilly.com/library/view/distributed-systems-observability/9781492033431/ch04.html
6. Google Cloud Architecture Center, observability guidance. https://cloud.google.com/architecture/devops/devops-measurement-monitoring-and-observability
7. Dynatrace, "What is observability?" (Oct 2021). https://www.dynatrace.com/news/blog/what-is-observability-2/
8. IBM, "What is observability?" (2021-10-15). https://www.ibm.com/topics/observability
9. New Relic, "What is observability?" (2021-11-30). https://newrelic.com/blog/best-practices/what-is-observability
10. Benjamin H. Sigelman et al. (Google), "Dapper, a Large-Scale Distributed Systems Tracing Infrastructure" (2010). https://research.google/pubs/pub36356/
11. OpenTelemetry Glossary. https://opentelemetry.io/docs/specs/otel/glossary/
12. W3C, "Trace Context" Recommendation (2021-11-23). https://www.w3.org/TR/2021/REC-trace-context-1-20211123/
13. Cindy Sridharan, *Distributed Systems Observability*, O'Reilly 2018. https://www.oreilly.com/library/view/distributed-systems-observability/9781492033431/ch04.html
14. Dynatrace, "The three pillars of observability" (eBook). https://www.dynatrace.com/resources/ebooks/pillars-of-observability
15. Splunk, "Distributed tracing" blog. https://www.splunk.com/en_us/blog/learn/distributed-tracing.html
16. Prometheus official site & FAQ. https://prometheus.io/ ; https://prometheus.io/docs/introduction/faq
17. AWS, "What is the ELK Stack?". https://aws.amazon.com/what-is/elk-stack
18. Jaeger GitHub repository. https://github.com/jaegertracing/jaeger
19. CNCF, "CNCF Hosts Jaeger" (2017-09-13). https://www.cncf.io/blog/2017-09-13/cncf-hosts-jaeger
20. OpenTelemetry Concepts/Signals & Trace spec. https://opentelemetry.io/docs/concepts/signals/
21. Datadog docs: APM & Multi-Organization Accounts. https://docs.datadoghq.com/tracing ; https://docs.datadoghq.com/account_management/multi_organization
22. Google SRE Book, "Golden Signals" & "Monitoring Techniques". https://sre.google/sre-book/monitoring-distributed-systems/
23. OpenTelemetry Specification Status. https://opentelemetry.io/docs/specs/status
24. IBM Instana Observability — Application Performance Monitoring. https://www.ibm.com/products/instana/application-performance-monitoring
25. Dynatrace OneAgent. https://www.dynatrace.com/platform/oneagent ; https://www.dynatrace.com/hub/detail/oneagent
26. Splunk Enterprise explainer. https://www.splunk.com/en_us/products/splunk-enterprise-explainer.html
27. elastic/kibana GitHub issue #96101 (Spaces vs data isolation). https://github.com/elastic/kibana/issues/96101
28. Elastic discuss thread on multi-tenancy. https://discuss.elastic.co/t/multi-tenancy-siem/356108
29. Becker/Schmidt/Gulenko/Acker/Kao (also catalogued as Bermbach/Wacker/Herbert), "Towards AIOps in Edge Computing Environments" (ZerOps4E), arXiv:2102.09001. https://arxiv.org/html/2102.09001 ; https://arxiv.org/pdf/2102.09001
30. IEEE Big Data 2020 record for ZerOps4E (pp. 3470–3475). https://dl.acm.org/doi/abs/10.1109/BigData50022.2020.9378408 ; https://www.semanticscholar.org/paper/Towards-AIOps-in-Edge-Computing-Environments-Becker-Schmidt/7edf23a8341a47f58bb387f387cd36df8695bb8a
31. Brandón, Pérez, Montes, Sanchez, "FMonE: A Flexible Monitoring Solution at the Edge", WCMC 2018; code repo. https://github.com/Brandonage/execo-utilities-g5k
32. Khoudali, Benzidane, Sekkaki, "EMMCS: An Edge Monitoring Framework for Multi-Cloud Environments using SNMP", IJACSA 10(1), 2019. https://thesai.org/Downloads/Volume10No1/Paper_78-EMMCS_An_Edge_Monitoring_Framework.pdf ; https://doi.org/10.14569/IJACSA.2019.0100178
33. Alhamazani et al., "CLAMBS: Cross-Layer Multi-Cloud Application Monitoring and Benchmarking as-a-Service", IEEE TCC 2015 / SCC 2014. https://rajivranjan.net/wp-content/uploads/2015/02/clams2014.pdf ; https://arxiv.org/pdf/1502.00206 ; https://arxiv.org/abs/1502.00206
34. Dynatrace Platform / OneAgent how-it-works docs. https://docs.dynatrace.com/docs/platform/oneagent/how-one-agent-works
35. Datadog docs, Managing Multiple-Organization Accounts. https://docs.datadoghq.com/account_management/multi_organization
36. Citrix uberAgent multi-tenancy practice guide (Splunk RBAC). https://docs.citrix.com/us/en/uberagent/current-release/advanced-topics/multi-tenancy.html ; https://help.splunk.com/en/splunk-soar/soar-on-premises/rest-api-reference/8.7.0/multi-tenancy-endpoints
37. Bermbach et al., "Monitoring Fog Computing: a Review, Taxonomy and Open Challenges", arXiv:2206.07091. https://arxiv.org/abs/2206.07091
38. Same review, HTML v2 (Tables 1–2, §5.1–§5.10). https://arxiv.org/html/2206.07091v2
39. EMMCS DOI landing page. https://doi.org/10.14569/IJACSA.2019.0100178
40. SmartX MVF overview paper (MDPI Appl. Sci. 2019). https://www.mdpi.com/2076-3417/9/10/2045
41. SmartX MVF origin paper, IEEE NetSoft 2017. https://ieeexplore.ieee.org/document/8004242
42. SmartX MVF GIST thesis/streamlining paper (2021). https://scholar.gist.ac.kr/bitstream/local/11298/2/39149.pdf
43. SmartX-Team/Visibility-SmartX-MultiView GitHub repository. https://github.com/SmartX-Team/Visibility-SmartX-MultiView
44. K-OpenNet/OpenStack-MultiView GitHub repository. https://github.com/K-OpenNet/OpenStack-MultiView
45. SmartX-MultiSec first-party repository. https://github.com/smartx-jsshin/SmartX-MultiSec
46. IEEE TCC journal record for CLAMBS. https://www.computer.org/csdl/journal/cc/2019/01/07126933/13rRUwvT9if
47. Souza et al. 2018 (edge microservice monitoring gap analysis of CLAMBS). https://rajivranjan.net/wp-content/uploads/2019-07-66.pdf
48. Cortex documentation (multi-tenant Prometheus long-term storage). https://cortexmetrics.io/docs
49. Prometheus FAQ. https://prometheus.io/docs/introduction/faq
50. CNCF hosts Jaeger announcement. https://www.cncf.io/blog/2017-09-13/cncf-hosts-jaeger
51. Jaeger and multitenancy (project blog, Juraci Paixão Kröhling). https://medium.com/jaegertracing/jaeger-and-multitenancy-99dfa1d49dc0
52. Dynatrace, "What is OpenTelemetry?". https://www.dynatrace.com/news/blog/what-is-opentelemetry
53. CNCF, "The components of OpenTelemetry" (2022-05-25). https://www.cncf.io/blog/2022-05-25/the-components-of-opentelemetry
54. Elastic Stack overview (instaclustr/bigdataboutique descriptions). https://www.instaclustr.com/blog/elk-stack
55. Elastic blog, "Doubling down on open, comprehensive, and flexible licensing" (2021-01-21). https://www.elastic.co/blog/licensing-change
56. Splunk Phantom/SOAR Admin Guide, Multi Tenancy. https://docs.splunk.com/Documentation/Phantom/4.10.7/Admin/MultiTenancy
57. Dynatrace Hub — OneAgent. https://www.dynatrace.com/hub/detail/oneagent
58. Datadog glossary (third-party description). https://www.infralovers.com/glossary/datadog
59. DataDog/datadog-agent LICENSE (BSL). https://github.com/DataDog/datadog-agent/blob/main/LICENSE
