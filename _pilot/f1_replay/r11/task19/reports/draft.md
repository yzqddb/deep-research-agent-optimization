# 从监控到可观测性：分布式边缘与容器化微服务系统的概念、系统要求与解决方案对比（截至2022年初） (Draft)

## Table of Contents

- [Chapter 1 监控与可观测性的根本区别](#监控与可观测性的根本区别)
- [Chapter 2 三大支柱与四大黄金指标](#三大支柱与四大黄金指标)
- [Chapter 3 构建有效可观测性系统的关键要求](#构建有效可观测性系统的关键要求)
- [Chapter 4 学术界与工业界解决方案对比](#学术界与工业界解决方案对比)

## 1. 监控与可观测性的根本区别

### 1.1 权威定义：从 Google SRE 出发

理解这一区别的起点是 Google 站点可靠性工程（SRE）体系的官方定义。Google SRE Book 第 6 章《Monitoring Distributed Systems》由 Rob Ewaschuk 撰写、Betsy Beyer 编辑，由 O'Reilly Media 出版（版权归 © 2017 Google, Inc.），全书最早于 2016 年面世，可在 sre.google 网站免费获取，因此完全落在"截至 2022 年初公开信息"的时间边界之内[1]。该章将**监控（Monitoring）**定义为："收集、处理、聚合并展示关于系统的实时量化数据，例如查询数量与类型、错误数量与类型、处理时间以及服务器存活时间"[1]。围绕这一核心概念，SRE Book 还给出了一组配套术语的官方定义：**仪表盘（Dashboard）**是"一个（通常是基于 Web 的）应用，提供对服务核心指标的概览视图"；**告警（Alert）**是"意图供人阅读的通知，被推送到某个系统，如缺陷或工单队列、邮件别名或寻呼机"，其类别分为工单（tickets）、邮件告警（email alerts）和呼叫（pages）三种；**根因（Root cause）**是"软件或人类系统中的某个缺陷，如果修复它，就能让人相信该事件不会以同样方式再次发生"，且一次事故可能有多个根因；**节点（Node）**与**机器（machine）**可互换使用，指"物理服务器、虚拟机或容器中运行内核的一个实例"；**变更（Push）**指"对服务运行中的软件或其配置的任何更改"[1]。值得注意的是，Google 自己也承认业界"并不存在统一共享的词汇表"来描述监控话题——即便在 Google 内部也是如此[1]。

### 1.2 DORA 的形式化区分

DORA（DevOps Research and Assessment，源自 2014 年起每年发布的 State of DevOps 报告研究，2016–2021 各版均在时间边界内）给出了目前最清晰的形式化区分：**监控**是"基于预定义的指标或日志来观察和理解系统状态的工具"；**可观测性**则是"使团队能够基于探索'未预先定义的属性与模式'来主动调试系统的工具或技术方案"[2][3]。这一定义也被 Google Cloud 的 DevOps 度量页面以前述几乎相同的措辞正式表述过："可观测性是允许团队主动调试其系统的工具或技术解决方案，它建立在探索事先未定义的属性和模式之上"[4]。换言之，监控面向的是**已知的已知**（known knowns）——运维者事先知道要问什么问题、阈值在哪里；可观测性面向的是**未知的未知**（unknown unknowns）——系统会以你未曾预料的方式出错，你必须能够事后提出新问题。DORA 的这份能力页面本身也直接引用了 Google SRE Book 第 6 章作为黑盒/白盒监控概念的出处[2]。

| 维度 | 监控（Monitoring） | 可观测性（Observability） |
|---|---|---|
| 提问方式 | 回答预先定义好的问题（预设指标/日志、固定阈值） | 支持对未预先定义的属性进行探索式调试[2][4] |
| 目标 | 发现"什么坏了"并触发响应 | 最小化调试一个问题所需的先验知识量[3] |
| 依赖 | 依赖专家的先验知识（seniority） | 依赖探索式分析（curiosity）[3] |
| 定位 | 系统状态的持续观察 | SRE 的基础：服务中断分诊的第一步[3] |

### 1.3 可观测性的来源与含义

在软件工程（更具体地说是分布式计算）语境中，可观测性被定义为"收集关于程序执行、模块内部状态以及组件之间通信的数据的能力"，该定义可追溯至 Fellows（1998，*Internet Research* 8(5)）与 Cantrill 等人 2006 年在 *ACM Queue* 上发表的《Hidden in Plain Sight》（ACM Queue 4(1): 26–36）[3]。这一概念明确借自控制论：在控制论中，可观测性"衡量系统的状态能在多大程度上由其输出推断出来"（Rudolf Kálmán 于 1960 年提出的经典定义，详见第 2 章）[3][5]。"可观测性的目标之一就是最小化调试一个问题所需的先验知识量"，并且"可观测性是站点可靠性工程的基础，因为它是服务中断分诊的第一步"[3]。业界还用数字缩写 **o11y** 来表示 observability（首尾字母之间有 11 个字母）[3]。

与之对应，Google SRE 在传统监控体系内区分了两种监控范式：**白盒监控（White-box monitoring）**是"基于系统内部暴露出的指标的监控，包括日志、诸如 Java 虚拟机剖析接口（JVM Profiling Interface）之类的接口，或输出内部统计信息的 HTTP handler"；**黑盒监控（Black-box monitoring）**则是"像用户那样从外部测试可见行为"[1]。两者各有分工：在多层系统中"一个人的症状是另一个人的原因"，因此白盒监控有时面向症状、有时面向原因——Google 自己就避免了僵化的二分法[1]。用于调试时采集遥测数据，"白盒监控是必不可少的"：需要同时拥有调用方与被调用方的视角（例如 Web 服务器感知的数据库速度与数据库自感的速度），才能区分"数据库慢"与"网络问题"[1]。而在呼叫值班人员方面，黑盒监控迫使团队只在问题正在发生且确实构成用户可见症状时才发起呼叫；但对于尚未发生、迫在眉睫的问题，黑盒监控"相当无用"[1]。

### 1.4 为什么这不是一个严格的二分

尽管上述区分在概念上清晰，证据同样表明"监控 vs 可观测性"并非严格对立。Wikipedia 的《Observability (software)》条目明确指出："可观测性与监控有时被互换使用"；"'监控'被重新包装（re-branded）为可观测性，以便与旧工具做出区分"——这种分裂部分源于商业定位而非技术本质[3]。Google Cloud 的表述则提供了第三种视角：系统是使用预定义的一组遥测数据来监控的，而"被监控的系统也可以是可观测的"——即监控与可观测性是重叠关系而非对立关系[4]。Wikipedia 还指出"可观测性的定义因厂商而异"，并整理了八种不同的厂商表述[3]。其中与本报告相关的、发布于 2021–2022 年间的代表性定义包括：IBM Instana 的定义（日期为 2021 年 10 月 15 日）强调对遥测数据"连同其运行所在的硬件与网络"进行"聚合、关联与分析"[6]；Dynatrace 的定义（2021 年 10 月）点名"日志、指标与追踪"是测量系统当前状态所依据的数据[7]；New Relic 的定义（2021 年 11 月 30 日）列举了"指标、事件、日志与追踪"四类（即 MELT）[8]；Honeycomb 的定义——"理解并解释你的系统可能进入的任何状态……而无需发布新代码"——出自 Majors、Fong-Jones 与 Miranda 合著的《Observability Engineering》（O'Reilly，2022）[3]。此外 Grafana Labs、Edge Delta/Cisco、Dash0、Splunk 等厂商也在 Wikipedia 汇总之列[3]。Majors 等人的对比进一步说明了两类工具的行为差异：只有监控工具的团队依赖专家先验知识来排障，而有可观测性工具的团队依赖探索式分析[3]。

OpenTelemetry/CNCF 的信号模型也为两者的桥梁提供了技术注脚：可观测性"依赖于三种主要遥测数据类型：指标、日志与追踪"[3][9]。其中指标被定义为某一时点的测量值（标量值）[3]。在跨服务关联层面，W3C《Trace Context》标准于 2021 年 11 月 23 日正式成为 W3C 推荐标准（Recommendation），在 2022 年初之前就已提供了标准化的分布式追踪上下文传播头部；Zipkin 的 b3-propagation 则是更早的事实惯例[10][3]。至于"连续剖析（continuous profiling）是否构成第四支柱"，CNCF 的相关博客日期为 2022 年 5 月 31 日，恰在早-2022 边界之后——因此在 2022 年初的时点上，"剖析作为第四支柱"应被视为新兴提法而非既定共识[3]。MELT（Metrics、Events、Logs、Traces）则是 Splunk 与 New Relic 使用的四分类遥测变体[3]。

### 1.5 监控实践的原则性要求（SRE 视角）

SRE Book 第 6 章还给出了监控体系设计的一系列原则，它们构成了从"监控"迈向"可观测性"的工程基线。其一，监控的目的有五个陈述理由：分析长期趋势、跨时间或实验组比较、触发告警、构建仪表盘、以及开展临时的回顾性分析（调试）[1]。其二，告警必须低噪声："绝不应仅仅因为'某处看起来有点怪'就触发告警"；"有效的告警系统具有良好的信号和极低的噪声"[1]。其三，监控系统应回答两个问题——"什么坏了"（症状）与"为什么"（原因），而"'什么'与'为什么'是编写良好监控中最重要的区分之一"[1]。其四，告警设计的四条原则：每一次呼叫都应以紧迫感回应（呼叫频率应在每天几次以内，否则会产生疲劳）；每一次呼叫都可付诸行动；每一次呼叫的响应都需要智力投入（而非机械操作）；呼叫应当针对新颖的、前所未见的问题[1]。其五，采集分辨率要有节制：对于 99.9% 年度可用性目标（全年累计停机不超过 9 小时）的系统，探测状态每分钟不应超过一两次；检查磁盘写满的频率不应高于每 1–2 分钟一次；按秒采集 CPU 数据的采集/存储/分析成本高昂[1]。延迟分布的采集则应按延迟分桶的请求计数（直方图）进行，桶近似指数分布（约 3 倍因子）[1]。其六，系统架构上，Google 刻意回避"会学习阈值或自动检测因果"的"魔法"系统，复杂的依赖层级树只取得了有限成功；建议把基础监控保持为一个"相对独立的系统"，将监控与剖析、调试、崩溃跟踪、负载测试、日志收集/分析或流量检查混为一体"会导致过度复杂而脆弱的系统"，应优先采用"具有清晰、简单、松耦合集成点的独立系统"[1]。组织层面，一个 10–12 人的 SRE 团队通常有一到两名成员主要负责构建与维护监控系统，每个团队至少有一名"监控专员（monitoring person）"[1]。两个案例说明了过度告警的代价：Bigtable 曾把 SLO 回调到第 75 百分位延迟并禁用邮件告警以摆脱告警泛滥；Gmail 的按任务 Workqueue 告警在数千个任务的规模下无法维护[1]。页面加载指标的惯例是按"每班次事故数"统计，并在季度报告中与管理层一起评审[1]。结论性的要求是：健康的监控管线应简单、易于推理；呼叫聚焦症状，而面向原因的启发式方法辅助调试；"仪表盘也可以与日志配对，以便分析历史相关性"；监控必须"支持快速诊断"[1]。

综合来看，监控与可观测性的根本区别可以概括为：监控是一套围绕预定义问题运转的观察机制，而可观测性是一套允许你在事后、对从未预料过的故障模式提出任意新问题的能力；前者以后者的输入为基础（被监控的系统可以是可观测的），后者以前者的数据管道为原料（指标、日志、追踪的采集与关联）。下一章将展开这些原料的具体形态——三大支柱与四大黄金指标。

## 2. 可观测性的三大支柱与四大黄金指标

### 2.1 "三大支柱"提法的起源与控制论根基

"可观测性三大支柱（Three Pillars of Observability）"这一广为流传的说法，起源于 Cindy Sridharan 的 O'Reilly 著作《Distributed Systems Observability》（2018 年出版）第 4 章，该章标题即为"The Three Pillars of Observability"——在 2022 年初之前就早已公开发表[1][2]。Sridharan 将可观测性定义为"通过检查系统的外部输出来理解并调试系统的能力"，并把"监控已知故障模式"与"探索未知的未知"作为对照[1]。这一概念的控制论祖先可追溯到 Rudolf Kálmán 1960 年的经典定义：可观测性衡量"系统的内部状态能在多大程度上从其外部输出的知识中推断出来"[1]。三大支柱即：**日志（logs）、指标（metrics）、追踪（traces）**。Dynatrace 的官方文档也确认了这一历史框架："可观测性历来由三个关键支柱定义——指标、分布式追踪与日志——即所谓的'可观测性三支柱'"[3]。

### 2.2 三大支柱逐一解析

**日志。** Sridharan 将事件日志（event log）定义为"包含时间戳与载荷（payload）的记录"，并区分三种形式：明文（plaintext）、结构化（structured，如 JSON）与二进制（binary，如 Protobuf 日志、MySQL binlog、systemd journal）[1]。她特别强调日志的基础地位："日志是三大支柱的基石，指标与追踪都构建在其上"[1]。OpenTelemetry 术语表对**日志记录（Log Record）**的定义是："对某一事件的记录，通常包含指示事件发生时间的时间戳，以及描述发生了什么、发生在何处的其他数据"；**结构化日志（Structured Logs）**指"以具有明确定义的结构记录的日志，该结构允许区分日志记录的不同元素（例如时间戳、属性等）"，并以 RFC 5424 Syslog 的 structured-data 为例；**平面文件日志（Flat File Logs）**指"记录在文本文件中的日志，通常每条记录一行"（JSON 文件是否算结构化日志，业界尚无共识）；OTel 还区分**嵌入式日志（Embedded Log，位于 Span 的 Events 列表内的日志记录）**与**独立日志（Standalone Log，不嵌入 Span 的日志记录）**[4]。

**指标。** Sridharan 将指标定义为"在时间区间上测量的数据的数值表示"，其优势在于适合机器学习分析、可长期保留、易于查询、便于构建历史趋势仪表盘[1]。Wikipedia 汇总的定义则将指标刻画为某一时点的测量值（标量）[2]。

**追踪。** Sridharan 对追踪的定义是："一系列具有因果关系的分布式事件的表示，这些事件编码了请求穿越分布式系统的端到端流程"[1]。追踪支柱的技术谱系奠基于 Google 的 **Dapper**（2010 年论文）：span、trace ID、父子关系、带内（in-band）上下文传播等概念均出自该文，Dapper 也是 OpenTracing/OpenCensus/OpenTelemetry 的前身[1]。OpenTelemetry 的文档进一步指出："每个 Span 看起来就像一条结构化日志——因为它差不多就是！可以把追踪理解为'一组内建了上下文、关联与层级结构的结构化日志'"；而且这些 span"可以来自不同的进程、服务、虚拟机、数据中心等，这正是追踪能够提供任何系统端到端视图的原因"[4][5]。

下表汇总三大支柱的核心特征：

| 支柱 | Sridharan 定义 | 关键形态/要素 | 主要用途与局限 |
|---|---|---|---|
| 日志 | 含时间戳与载荷的事件记录[1] | 明文 / 结构化(JSON) / 二进制(Protobuf、MySQL binlog、systemd journal)[1]；OTel 的 Log Record、Structured/Flat File/Embedded/Standalone Log[4] | 三支柱之基础；细节丰富但检索成本高 |
| 指标 | 时间区间上测量的数值表示[1] | 时点标量测量[2] | 适合 ML 分析、长期保留、易查询、趋势仪表盘[1] |
| 追踪 | 因果相关分布式事件的序列，编码端到端请求流[1] | Span 数据模型（见 2.4）、Dapper 谱系[1] | 跨服务因果视图；依赖上下文传播 |

Sridharan 的关键告诫是：**"仅仅拥有日志、指标和追踪并不能产生可观测的系统"**——必须实现跨支柱的关联，才能真正获得可观测性[1]。Dynatrace 表达了同样的立场："孤立地查看指标、追踪、日志、用户体验与安全数据——若支柱之间缺乏有意义的相互依赖与上下文——在高度动态复杂的环境中对根因分析是无用的"[3]。

### 2.3 四大黄金指标（Four Golden Signals）

Google SRE Book 第 6 章为每一个在线服务指定了恰好四个 essential 监控输出，即四大黄金指标：**延迟（latency）、流量（traffic）、错误（errors）、饱和度（saturation）**，并明确写道："如果你只能采集四个指标，那么选择其他指标而不选这四个都需要慎之又慎"[6]。

| 黄金指标 | 官方定义与要点 |
|---|---|
| 延迟 | "服务一个请求所花费的时间"；应拆分为完整请求时间与子任务时间分别统计；成功请求、被错误拒绝的请求、被重试的请求应分开测量；须在请求路径的最早入口（前门/负载均衡器）做端到端测量[6] |
| 流量 | 以服务特定单位度量的需求，如 HTTP 请求/秒、I/O 操作数、事务/秒、文件分发数；应与上周同一时刻的流量对比[6] |
| 错误 | 失败请求的速率，既包括显式错误（HTTP 500），也包括隐式错误（返回 OK 但载荷错误）；返回给客户端的错误只是总错误的一部分，错误率应端到端测量而非仅按组件测量[6] |
| 饱和度 | 服务"有多满"，由最稀缺的关键子系统决定；示例如剩余内存、存储介质的 kbps、工作线程/文件描述符消耗、CPU 平均负载；任一资源达到 100% 利用率"通常是个错误"，冗余耗尽后的 N+0 状态应计为迫在眉睫的饱和[6] |

关于延迟的两条补充准则：客户端侧的延迟测量能增加对边缘用户的洞察，但若无大量插桩会掩盖到底是哪个子系统慢[6]；尾延迟至关重要——"某个后端 99 分位的延迟很容易变成你前端的中位数响应"，因此应使用近似指数分布（约 3 倍因子）分桶的延迟直方图[6]。延迟应当在多个层面测量：客户端感知、服务端感知、各子系统/后端[6]。饱和度理想情况下应对所有关键资源测量：CPU、内存、磁盘、磁盘 I/O、网络、电力、数据库连接[6]。除四大黄金指标外，SRE Book 还推荐用 **USE 方法**检查每一种资源：对每个资源检查**利用率（Utilization）、饱和度（Saturation）与错误（Errors）**，这里的资源包括核心/内存/磁盘等节点部件、逻辑磁盘、网络接口、数据库与锁[6]。

### 2.4 OpenTelemetry 信号模型与跨信号关联机制

OpenTelemetry 是 CNCF 项目，2019 年由 OpenTracing 与 OpenCensus 合并创建并于 2019 年 5 月以 sandbox 身份加入 CNCF；其追踪与指标 API 在 2021 年已稳定，Logs API 随 Collector v0.54.0 于 2021 年年中 GA，因此其核心信号模型形成于 2022 年初之前[4]。OTel 术语表阐明其组织方式："OpenTelemetry 围绕信号（signals，即遥测的类别）构建。指标、日志、追踪、剖析与 baggage 都是信号的例子，每个信号代表一套自洽、独立的功能"[4]。信号被定义为"描述操作系统与平台上运行的应用程序底层活动的系统输出"，并且"你可以把不同的信号组合在一起，从不同角度观察同一技术对象的内部运作"[7]。各信号的一句话定义是：Traces——"请求穿越你的应用的路径"；Metrics——"运行时捕获的一次测量"；Logs——"对一个事件的记录"；Baggage——"在信号之间传递的上下文信息"；Profiles——"在代码层面进行的资源使用记录"[7]。需要注明的时间限定是：在早-2022 的 OTel 表述中，核心信号是 traces、metrics、logs 三种；baggage 与 profiles 作为正式枚举信号出现在 Concepts/Signals 页面的后续修订中[4]。

跨信号关联依赖两类数据通道。**带内数据（in-band）**是"作为业务消息一部分在组件之间传递的数据（如 HTTP 头中的 trace ID 与 baggage），用于关联并连接各组件产生的遥测"；**带外数据（out-of-band）**则是遥测本身，"经由专用消息从应用传输，通常由后台例程异步发出，而非来自业务逻辑的关键路径"，导出到后端的指标、日志与追踪即属此类[4]。Span 的数据模型是关联的载体：一个 OTel span 包含 Name、父 Span ID（根 span 为空）、起止时间戳、Span Context、Attributes、Span Events、Span Links、Span Status 与 Span Kind[5]。其中 **Span Context** 包含 Trace ID、Span ID、Trace Flags 与 Trace State（"可携带厂商特定追踪信息的键值对列表"），正是被序列化并跨进程边界传播的部分[5]。**Span Status** 恰有三个取值：Unset（默认，无错误完成）、Error、Ok（由开发者显式判定的成功）[5]。**Span Kind** 恰有五个取值：Client、Server、Internal、Producer、Consumer，未提供时默认为 Internal[5]。**Span Events** 是"Span 上的结构化日志消息（或注解），通常用于标记有意义的时间单点"——当特定时间戳有意义时应选择 events 而非 attributes[5]。**Span Links** 则"把一个 span 与一个或多个 span 关联起来，暗示因果关系"，用于连接异步后续工作的不同追踪[5]。示例 span 观测到的属性（2021-10-22 的例子）包括 net.transport、net.peer.ip、net.peer.port、net.host.ip、net.host.port、http.method、http.target、http.server_name、http.route、http.user_agent、http.scheme、http.host、http.flavor[5]。OTel 明确总结："上下文传播（Context Propagation）是实现分布式追踪的核心概念。借助上下文传播，无论 Span 在何处生成，它们都能彼此关联并组装成一条追踪"[5]。**语义约定（Semantic Conventions）**则把属性名标准化，"使常见类型的元数据在各系统之间保持一致"——这是跨信号关联与统一事实来源在 schema 层面的基础[4]。在插桩方式上，OTel 区分手动插桩（Manual Instrumentation，直接对 API 编码）、自动插桩（Automatic instrumentation，不改源码，采用代码操纵、monkey patching、eBPF 等手段）与原生插桩（Natively Instrumented，库直接使用 OTel API）；参与角色包括 Application Owner、Library Author、Instrumentation Author、Plugin Author，插件接口包括 SpanProcessor、Exporter、Sampler[4][8]。

### 2.5 从支柱到"超越支柱"：Dynatrace 的扩展观点

在 Dynatrace 的厂商方法论中，三大支柱只是"实现真正现代可观测性的起点"，其最终目标是"从采集到的数据点中得出可用于决策的有用输出"[3]。Dynatrace 在三支柱之外点名了三个附加的富化维度：**用户体验（user experience）、拓扑（topology）与安全数据（security data）**[3]。其中拓扑维度的具体要求是服务映射：Smartscape"持续、自动地把数据映射为一张实时依赖图，展示所有实体的关系与依赖，既沿栈垂直上下，也在服务、进程与主机之间水平展开"[3]。（需注明：Dynatrace 当前页面含有 2022 年之后的元素，但其核心方法论内容——三支柱框架、Smartscape 实时拓扑、PurePath、OneAgent 容器自动插桩、Davis AI 因果分析——描述的均是 2022 年前已交付的能力；Grail 统一数据集亦于 2021 年宣布[3]。）这一扩展观点与 Sridharan"三支柱必要而不充分"的告诫一脉相承，并自然引出下一章的主题：构建有效可观测性系统所需的功能与系统特性要求。

## 3. 构建有效可观测性系统的关键要求

综合 DORA 的能力模型、Dynatrace 的厂商方法论与 OpenTelemetry 的信号规范，可以把"一个有效的可观测性系统需要满足什么"归纳为功能要求与系统特性要求两个层面。本章先给出定义基线，再逐项展开。

### 3.1 定义基线与能力清单（DORA）

DORA 将**监控**定义为"允许团队观察并理解其系统状态的工具或技术解决方案"，其基础是"采集预定义的一组指标或日志"；将**可观测性**定义为"允许团队主动调试其系统的工具或技术解决方案"，其基础是"探索事先未定义的属性与模式"[1]。DORA 关于监控能力的结论来自其 State of DevOps 研究（2014–2021 年年度报告），全部在 2022 年初之前公开[1]。在此基础上，DORA 列出了一套有效监控/可观测性必须交付的六项能力：(1) 报告系统整体健康状况；(2) 报告客户实际体验到的系统状态；(3) 监控关键业务与系统指标；(4) 提供理解/调试生产系统的工具；(5) 提供识别**未知-未知（unknown unknowns）**的工具；(6) 提供能够追踪、理解和诊断基础设施问题（**包括服务之间的交互**）的工具与数据[1]。此外，DORA 要求监控/可观测性方案应能提供故障或性能退化的先导指标（leading indicators），检测故障、退化、缺陷与未经授权的活动，辅助调试这些问题，识别用于容量规划的长期趋势，并暴露变更带来的意外副作用[1]。**恢复时间（Time-to-Restore, TTR）**是 DORA 衡量故障影响的关键指标，而"快速理解什么东西坏了"是其重要贡献因素——这正是可观测性系统存在的价值锚点[1]。DORA 还直接采纳了 Google SRE Book《Monitoring Distributed Systems》一章的黑盒/白盒监控区分（并明确引用该章），并把**指标、日志、追踪**称为白盒信号"三个最常见的组件"，另加**事件（events）**作为补充类别；对追踪的描述为由父子关系的 span 组成、可视化为瀑布图（waterfall graphs），并点名由 OpenCensus 与 OpenTracing 合并而成的 OpenTelemetry 是这一领域的"通用框架"[1][4]。在日志工具生态上，DORA 列举了 log4j、structlog、bunyan、log4net、Nlog 等日志写入客户端库[1]。

### 3.2 功能要求一：跨层数据关联

第一项核心功能是**数据关联**。DORA 的相关性要求具体到采集粒度：应从应用、JVM、客户机操作系统（guest OS）、hypervisor、节点操作系统和硬件各层采集指标；对在共享系统上运行的多个应用进行跨应用关联；排障时先向下钻取（drill down）到具体实例，再向上拉取（pull up）到同样受影响的其他应用[1]。Dynatrace 的机制化表述是："所有捕获的追踪、指标、日志文件与用户体验数据点，都会被自动映射到它们所关联的被监控实体上"[2]——即遥测必须携带**实体级上下文**。其方法论对反面情形的判断非常直接："孤立地查看指标、追踪、日志、用户体验与安全数据——若支柱之间缺乏有意义的相互依赖与上下文——在高度动态复杂的环境中对根因分析是无用的"[2]。OpenTelemetry 则从协议层面提供了关联的两条通道：**带内数据**（in-band，如 HTTP 头中的 trace ID 与 baggage，"用于关联并连接各组件产生的遥测"）与**带外数据**（out-of-band，即经由专用消息异步导出的遥测本身：指标、日志、追踪）[3]。配合 Span Context（Trace ID/Span ID/Trace Flags/Trace State）的跨进程传播、语义约定（Semantic Conventions）对属性名的标准化，以及结构化日志机制，跨信号关联在 schema 与传输两个层面都成为可能[3]。OTel 术语表对信号体系的总括是："OpenTelemetry 围绕信号（遥测的类别）构建——指标、日志、追踪、剖析与 baggage 都是信号的例子，每个信号代表一套自洽、独立的功能"[3]；信号即"描述操作系统与平台之上应用程序底层活动的系统输出"，且"可以把不同信号组合在一起，从不同角度观察同一技术对象的内部运作"[3]。早-2022 的核心信号仍是 traces、metrics、logs 三种，baggage 与 profiles 属后续修订中正式枚举的附加信号[3]。各信号的一句话定义——Traces："请求穿越你的应用的路径"；Metrics："运行时捕获的一次测量"；Logs："对一个事件的记录"；Baggage："在信号之间传递的上下文信息"；Profiles："在代码层面的资源使用记录"[3]——以及 span 的完整字段集（Name、父 Span ID、起止时间戳、Span Context、Attributes、Span Events、Span Links、Span Status、Span Kind）、Span Status 的三个取值（Unset/Error/Ok）、Span Kind 的五个取值（Client/Server/Internal/Producer/Consumer）、Events 作为"span 上的结构化日志消息"、Links 表达跨追踪因果关系、上下文传播使"无论 Span 在何处生成都能组装成一条追踪"、示例属性（net.transport、net.peer.ip、http.method、http.route 等，2021-10-22 例子）、手动/自动/原生三种插桩方式与 Application Owner/Library Author/Instrumentation Author/Plugin Author 四种角色及 SpanProcessor/Exporter/Sampler 插件接口，共同构成了关联能力的实现细节（详见第 2 章）[3]。

### 3.3 功能要求二：拓扑映射

第二项核心功能是**拓扑映射（service/topology mapping）**。Dynatrace 的要求原文是：Smartscape"持续、自动地把数据映射为一张实时依赖图，展示所有实体的关系与依赖，既沿栈垂直上下，也在服务、进程与主机之间水平展开"[2]。分布式追踪在此的角色被定位为"理解所有这些不同服务如何连接、请求如何在其中流动"，Dynatrace 的服务流程图（Service Flow）即"由分布式追踪自动生成"[2]。Google SRE 的视角也支持这一点：在多层系统中"一个人的症状是另一个人的原因"，因此诊断必须能在层级结构中定位——仪表盘可以"与日志配对，以便分析历史相关性"，监控系统必须"支持快速诊断"[4]。

### 3.4 功能要求三：单一事实来源（统一数据集）

第三项核心功能是**作为单一事实来源的统一视图**。DORA 的表述几乎是公理性的："度量一个分布式系统意味着在很多地方拥有可观测性，并且能够把它们放在一起查看……能够把所有这些来源的数据连接到一个地方，是现代可观测性工具的一项基本要求"[1]。Dynatrace 的产品化答案是 Grail："借助 Dynatrace 的数据湖仓 Grail，可以存储海量非结构化数据，形成统一数据集（unified dataset）"，"其价值不仅在于速度和成本，更在于能够轻松查询与关联数据"；Grail"无需 schema、索引与重建即可存储 PB 级数据，实现对日志数据的即时按需访问"[2]。Dynatrace 对"统一可观测性（unified observability）"的定义随之给出：把"组织所有的遥测带入单一平台，让日志、指标、追踪、事件、拓扑、用户体验、安全与业务数据共同存储、保持上下文、作为一个相连的整体来分析"[2]。

### 3.5 系统特性要求

除上述三大功能外，证据还刻画了一组基本系统特性：

| 系统特性 | 具体要求 | 出处 |
|---|---|---|
| 关联上下文 | 每条遥测自动绑定到其实体（host/service/process），支柱间保留因果与拓扑上下文 | DORA[1]、Dynatrace[2] |
| 单一事实来源 | 所有来源的数据可在一个地方连接查看；避免数据孤岛 | DORA[1]、Dynatrace[2] |
| 未知-未知处理 | 提供面向从未预设过的故障模式的探索式调试工具 | DORA[1]、Dynatrace[2] |
| 基数/维度控制 | 警惕高基数（如按用户 ID 键控 100 万用户＝基数 100 万）与高维度（{time, value, server, cluster, environment, service} 多属性时序）；两者叠加会在规模上压垮监控系统 | DORA[1] |
| 容器自动插桩 | OneAgent"自动发现主机上运行的所有进程，包括容器内运行的动态微服务"；"新组件持续被实时自动插桩，无需改代码或手工配置" | Dynatrace[2] |
| 监控即代码 | 监控配置纳入版本控制、经评审批准、通过同一条 CD 流水线自动化部署、组织内任何人可编辑 | DORA[1] |
| 症状式告警 | 基于症状而非原因告警；多条告警投递路径（短信、移动应用、自动语音电话、邮件）；避免邮件列表式告警与告警疲劳；避免追求"完美仪表盘"；高管/产品指标与运维健康仪表盘分开放置 | DORA[1] |
| 学习改进 | 将监控视为持续学习/改进的实践（learning/improving） | DORA[1] |

Dynatrace 侧还有若干量化与边界性观察：其宣称"平均每个计算节点的指标数约为 500 个"[2]；同时坦承分布式追踪的局限——它能定位到出问题的服务，但"不会帮你深入代码"，代码级可见性与 CPU 剖析才能补足，PurePath 即在分布式追踪之上扩展出包含 CPU 时间、挂起时间与网络 I/O 时间的代码级执行树[2]。日志被"自动检测"并"与相应的基础设施指标和追踪置于同一上下文"，衍生能力包括日志指标、日志模式事件与跨日志文本搜索[2]。Dynatrace 也把可观测性明确对准"未知-未知"："那些你没有意识到、不理解、可能也没有监控的事情"，并声称其平台目标是"AI 辅助的答案——而不只是相关性"（Davis/Davis AI 因果引擎）[2]。Dynatrace 在 2021 年 10 月（Livens，《What is observability?》）给出的定义是：可观测性是"基于系统生成的数据（如日志、指标与追踪）来度量系统当前状态的能力"[2]；其平台同时支持经 OneAgent 与直接接入两种方式摄取 OpenTelemetry 数据，并引用 OTel 与 W3C trace-context 作为内置遥测"很快将成为云原生软件的必备特性"的理由[2]。

### 3.6 小结与证据限定

综上，截至 2022 年初的公开共识可以将有效可观测性系统的关键要求概括为三点功能与一组特性：功能上需要**跨层/跨信号的数据关联**、**自动维护的实时拓扑映射**、以及**作为单一事实来源的统一数据集**；特性上需要**实体级关联上下文**、**面向未知-未知的探索能力**、**基数/维度可扩展性**、**容器环境的零配置自动插桩**、**监控即代码**、**症状式低噪声告警**与**持续学习改进**[1][2]。两条证据限定必须说明：其一，Dynatrace 当前页面含有 2022 年之后的元素（2024 年的截图、2026 年 Gartner 魔力象限引用），但其核心能力（Smartscape、PurePath、OneAgent、Davis）均早于 2022 年交付，Grail 亦于 2021 年宣布，故引用时以其 2021 年 10 月的定义文为准[2]；其二，Google SRE 建议基础监控保持"相对独立"的系统、警惕把监控与剖析/调试/崩溃跟踪等混为一体造成"过度复杂而脆弱的系统"[4]——这与"统一事实来源"并不矛盾：前者针对管线架构的松耦合，后者针对查询与分析视图的统一。下一章将在这些要求的背景下对比具体的学术与工业解决方案。

## 4. 学术界与工业界解决方案对比

### 4.1 对比方法与判定准则

本对比遵循如下方法论准则（源自证据库中的比较性分析）：区分产品的**内在角色**与其**文档化的原生能力**；不把"层级覆盖"混同为"全栈集成"，也不把"租户归属（tagging/attribution）"混同为"租户隔离（isolation）"；所有状态一律锚定在 **2022 年初**这一时间边界；对不确定的或负面的结果（"未发现""未提及"）如实标注[1]。各列含义：**工作范畴**指方案面向的运行环境（边缘/雾、云/多云、微服务/通用分布式系统）；**多租户支持**按"是/否/不适用"判定——"不适用"保留给本身不提供存储与查询后端的组件（如纯插桩框架）；**多层监控支持**按是否显式覆盖多个技术栈层级判定；**数据来源**指其采集的遥测类型（指标/日志/追踪/网络包）；**是否开源**以 2022 年初可获得的许可证或代码发布状态为准。需要预先说明的是：本次调研刻意未使用某篇被排除的 IEEE Access 2022 综述文献；学术方案的判定全部基于原始论文全文核验与一篇独立的枚举性综述 arXiv:2206.07091v2（Bermbach 等，《Monitoring Fog Computing: a Review, Taxonomy and Open Challenges》，2022 年 6 月，检索覆盖 Scopus、Web of Science、ACM DL 与 IEEE Xplore，从 791 项研究中筛选 75 项、精选 10 项方案）[2][3]。该综述还给出一个总体背景判断：在其分析的十个雾计算监控提案中，只有一个收集日志，没有一个收集追踪——说明边缘侧学术研究在 2022 年初仍以指标为绝对主导[3]。

### 4.2 学术界方案逐项剖析

**EMMCS**（"An Edge Monitoring Framework for Multi-Cloud Environments using SNMP"，Khoudali、Benzidane、Sekkaki，哈桑二世大学，IJACSA 第 10 卷第 1 期，2019 年，pp. 619–629，DOI 10.14569/IJACSA.2019.0100178，开放获取 CC BY 4.0）面向多云环境（实测 Amazon AWS 与 Microsoft Azure，原生支持 OpenStack 编排器），主张把监控任务放到"每个云的边缘"执行以降低集中式服务器的带宽与延迟瓶颈——其动机正是 CSP 自带工具缺乏跨 CSP 支持、而第三方逐 VM 代理向中心上报会造成瓶颈[4][5]。架构上由位于每个云边界的 MP（Management Proxy）做边缘处理，加上中心的 MMS（Monitoring Management Service），内部含 SUM、AIM、DP 服务，每个微服务暴露 RESTful API，配有 mms-mgmt-cli.py 与 test-mass-schedule.py 脚本，以 PyPy + Falcon 构建[4]。遥测完全来自各 VM 上的 SNMP agent（资源状态指标 + 通过 OID 的 QoS 统计），**无日志、无追踪**[4][5]。全文检索显示零次出现 tenant/tenancy——多租户未涉及，该框架转而针对多供应商（多云）异构性与避免厂商锁定；"layer/cross-layer"措辞只出现在评述相关工作（Zeginis 2013 与 CLAMS）时，EMMCS 自身并未宣称 IaaS/PaaS/SaaS 分层模型——多层监控未确立[4][5]。论文本身是开放获取（CC BY 4.0），但截至 2022 年初未发现任何公开代码仓库或代码许可声明，属研究原型——不开源[4][5]。性能方面，MP 的 CPU 与内存在每 CSP 10→70 台 VM 扩展时保持极低（sysstat 测量），作者自认处于早期阶段[4]。

**ZerOps4E**（正名核验：作者为 Soeren Becker、Florian Schmidt、Anton Gulenko、Alexander Acker、Odej Kao，柏林工业大学 Complex and Distributed IT-Systems 组；发表于 2020 IEEE International Conference on Big Data（2020-12-10，pp. 3470–3475），arXiv:2102.09001v1 [cs.DC] 挂出于 2021-02-12；提出者写作"AIOPs platform ZerOps4E"/"framework ZerOps4E"，未给出缩写展开）是一个面向异构分布式边缘/雾基础设施的 AIOps/自愈资源监控与异常检测平台，可部署在至少能运行一个 Docker 容器的边缘设备（如 Raspberry Pi）上[6][7][8]。它构建于开源 Bitflow 原位流处理框架（go-bitflow-collector、bitflow-k8s-operator 均为公开仓库）与 Kubernetes 之上：bitflow-k8s-operator 解析基础设施依赖模型并用"data sources"与"data analysis steps"两种 Kubernetes CRD 对象调度分析流水线，控制器自动创建/删除分析容器[6][7]。遥测**仅指标**——经 libvirt 采集 VM 资源指标、经 /proc 解析采集物理服务器指标，实验每样本 28 个指标，无日志无追踪[6][7][8]。评估频率为 100 ms/500 ms/1 s（另有 200 ms–1 s），边缘设备 500 ms 频率下采集开销约 2–3% CPU、内存开销 <2%；在边缘上评测了 ARIMA、BIRCH、LSTM（Bitflow 内 Java 实现，Docker/cgroup 限额）三种异常检测算法，BIRCH/ARIMA 在 ≤0.6 vCPU、≥500 ms 速率下可行，LSTM 建议放云端；测试硬件为 8 vCPU 商用服务器、Raspberry Pi 4B 与 3B（定制 Raspbian 内核以支持 cgroup）[6][7]。相关工作中对比了商业 AIOps（Fixstream AIOps+、被描述为闭源的 Moogsoft）[6]。全文零次出现"tenant/tenancy"——多租户未涉及；"multi-layer"零次出现，唯一的"layer"指第三方文献中的"fog layer"——但实际覆盖物理服务器、VM 与容器/Kubernetes 编排层而未覆盖应用/服务层，故判**部分多层**[6][7][8]。GitHub 检索"ZerOps4E"无匹配仓库，论文亦无代码可得性声明（Semantic Scholar/CatalyzeX 均无关联代码）——平台本体不开源，仅其监控平面经由 Bitflow 开源[6][7][8]。（说明：早期证据卡片曾误记作者为 Bermbach/Wacker/Gulenko、日期 2021-02-16，已被全文核验卡修正为上述信息。）

**FMonE**（"FMonE: A Flexible Monitoring Solution at the Edge"，Brandón、Pérez、Montes、Sanchez，2018，*Wireless Communications and Mobile Computing*, vol. 2018）面向雾/边缘监控，基于 Marathon 容器编排方案构建（论文明确其他满足要求的容器方案亦可替换），用途为性能监控与支持容错；采用集中式与层级式两种拓扑、周期性拉取（pull）与推送（push）通信模型采集**指标值**（仅指标，无日志无追踪）[3][9]。它是十个被综述提案中仅有的两个覆盖三层者之一："prepared to monitor infrastructure, platform and service layers"，并实现了监控数据过滤——多层监控为**是**[3][9]。FMonE 作为独立监控框架交付，最终用户直接创建监控工作流；轻量、多平台，但不具自适应性，因而不满足编排需求；在 Grid5000 测试床上用 78 台 VM 模拟雾基础设施评估，证明可扩展且资源开销很小[3][9]。多租户在综述分类维度（目的、拓扑、通信模型、频率、层级、数据处理、侵入性、可扩展性、自适应性、标准化、编排就绪）中根本不存在——未涉及[9]。开源状态为**是**：综述正文称"FMonE is available on Github"，参考文献指向 https://github.com/Brandonage/execo-utilities-g5k（2018 年建立，2022 年 6 月访问），Table 2 明确标注 FMonE | 2018 | Open-source = Yes，优势为模块化、灵活架构、真实测试床，弱点为不自适应、绑定 Marathon[3][9]。

**SmartX MVF**（"SmartX Multi-View Visibility Framework"，Usman、Rathore、Kim 等，GIST/JongWon Kim 组；首见于 2017 IEEE NetSoft（博洛尼亚，2017-07-03~07，pp.1–4，标题即"leveraging open-source software for SDN-cloud playground"），期刊版为 MDPI Applied Sciences 9(10):2045（2019）与 Wiley ETT 33(8):e3819（2022）；后续谱系含 SmartX Multi-Sec（IEEE Access, DOI 10.1109/ACCESS.2021.3115523，2021-09-24 发表）与时空汇总可视化（CSIS 18(1):169–188））[10][11]。工作范畴为 SDN 使能的多站点云（OF@TEIN+ 试验场：OpenStack + OpenDayLight/ONOS；站点含 TEIN PoP 的 TEINHK/TEINSG、VN-HUST、TWAREN、SmartX-Box-GIST1），后扩展到云原生边缘盒/边缘集群（Kubernetes）；它不是专门的容器微服务可观测性工具，而是监控物理/虚拟资源、网络流与工作负载的统一可见性框架[10]。**多层监控是其核心贡献**：整合 underlay 网络、物理与虚拟资源、流（flows）、应用工作负载四个可见性层；MDPI 论文同时承认"workload-layer visibility is missing from the SmartX MVF"，以数据打标签作为缓解[10]。Flow-centric 扩展含五大组件（包精确流采集、可见性数据聚合与打标、多层可见性数据集成、非学习式流分类、可视化），采集借助 IO Visor（资源受限站点建议 sFlow），处理用 Apache Spark 与 Parquet，可视化用 Kibana 仪表盘加自定义"multi-belt onion-ring"视图（环依次为 TEIN PoP→站点→租户名→OpenStack VM 实例名→应用名，每 30 秒刷新展示最近 30 分钟），分类输出 identified/known/unknown/attack 四类；集成后单条数据实例有 83 个指标（早先 flow-centric 版为 7 个）[10]。遥测为**指标 + 网络包/流**，无应用日志、无分布式追踪[10]。多租户判定为**是（归属级）**：数据标签携带"playground user tenant and application information"，流分类验证针对"three different tenants"，端口→应用→租户映射示例（9092→Kafka→demo 租户；8086→InfluxDB→uscm 租户），但框架本身不实现租户隔离[10]。开源判定经历一次修正：早期核验称"未找到公开仓库"[10]，随后确认存在第一方公开 GitHub 仓库——SmartX-Team/Visibility-SmartX-MultiView（创建于 2017-12-29，最后推送 2018-10-17，121 次提交，visibility=public）与 OpenStack-MultiView 系列（K-OpenNet 上游创建于 2016-02-16、持续推送到 2022-10-05；SmartX-Team 分支创建于 2020-09-14，自我描述为"Open-source visibility software … over Multi-site SDN-Cloud Playgrounds"），且 2017 NetSoft 论文及至少三个第一方仓库明确自称"the proposed open-source framework"[11][12][13][14]。因此 2022 年初其代码公开可得，判**是**，唯一保留意见是所有仓库均无正式 LICENSE 文件（GitHub license=null）[11][12][13]。

**CLAMBS**（"Cross-Layer Multi-Cloud Application Monitoring and Benchmarking as-a-Service"，Alhamazani 等，IEEE Transactions on Cloud Computing 2015；会议前身 CLAMS，IEEE SCC 2014）是一个 manager-agent 架构的多云**跨层** QoS 监控与基准测试原型，基于 SNMP、SIGAR 与 JMeter 采集，遥测仅指标；虽名为"cross-layer"，其定位是跨 IaaS/PaaS/SaaS 的 QoS 层级监控；无租户支持，未发现公开仓库——不开源[15]。arXiv:2206.07091 亦将其列为 Osmotic Monitoring 的基础[3][9][15]。

作为整体版图参照，Bermbach 等人的综述共列举了十个雾/边监控系统及其年份与开源标记：FMonE（2018，开源）、PyMon（2017，开源）、Prometheus Stack（2018，开源）、Osmotic Monitoring（2018，不开源）、SCB 支持置信度监控（2019，不开源）、Mobile/Sensu 雾与移动云监控（2018，不开源）、FogMon（2022，开源）、Switch（2018，开源）、TEEMon（2020，开源）与 Rule Based（Bali & Gherbi，2019，不开源）[2][3]。

### 4.3 工业界方案逐项剖析

**Prometheus** 是 CNCF 项目，官方定位为"Monitoring system & time series database"：开源（Apache 2.0）的系统监控与告警工具集加时序数据库，通过 HTTP pull 模型从暴露的 /metrics 端点抓取指标，配合 PromQL、 exporters、Alertmanager 与本地 TSDB 存储[16]。数据来源为**仅指标**（无原生日志与追踪后端）。多租户并非核心服务器原生特性，需借助 Cortex/Thanos 等外部存储/查询后端实现租户化[16]。层级上聚焦基础设施/系统与应用指标层，属云原生/Kubernetes 生态的事实标准监控件[16]。

**Jaeger** 是源自 Uber（受 Dapper 启发）的 CNCF 毕业项目，官方名称"CNCF Jaeger, a Distributed Tracing Platform"，Apache 2.0 开源；数据来源**仅追踪**（span 采集、存储与查询 UI）[17]。官方立场是"built for single-tenant"，无显式多租户支持——社区给出的变通包括 span tag 过滤、存储层隔离或 agent/collector 分离部署[17]。

**OpenTelemetry** 是 2019 年由 OpenTracing 与 OpenCensus 合并而成的 CNCF 项目，全面开源（Apache 2.0），提供 APIs/SDKs、OTLP 协议与 Collector，用于**生产与采集 traces、metrics、logs** 三类信号；它是插桩标准与传输管线而非存储后端，因此多租户"不适用"（由所选后端决定）[18]。

**ELK / Elastic Stack**（Elasticsearch + Logstash + Kibana，外加 Beats 采集器与 Elastic Agent/Fleet，Elastic N.V. 开发）是集成式日志/数据分析栈，支持**日志、指标、追踪/APM**[19]。多租户经由 Kibana Spaces（6.x/7.x 引入，UI/对象级逻辑隔离）实现，但 Spaces 本身不隔离底层数据，真正的数据隔离需要 Elasticsearch 索引级 RBAC——判定为"是（部署相关）"[19][20]。开源状态存在关键细节：2021 年 1 月 v7.11 起许可证由 Apache 2.0 改为 Elastic License/SSPL，属 source-available 而非 OSI 认可的开源——2022 年初口径下判"否（source-available）"[19]。

**IBM Instana Observability**（前身为 Instana，现品牌"IBM® Instana® Observability"/"Instana Enterprise Observability Platform, powered by IBM"）是专有全栈企业 APM/可观测性 SaaS，覆盖**追踪、指标、日志**，特色为自动发现、零采样（zero-sampling）追踪与 1 秒粒度指标；不开源；租户化经由 RBAC/组织范围划分[21]。

**Splunk**（核心产品 Splunk Enterprise 本地引擎与 Splunk Cloud Platform，观察套件 Splunk Observability Cloud，IT 服务智能 ITSI）是专有集成式数据/可观测平台，经 SPL 与 indexer 摄取**日志、指标、追踪**（APM 管理 services/spans/traces）[22]。多租户为部署/版本相关：Enterprise/Cloud 中靠 RBAC 与逐 index 权限，原生的租户功能仅限本地部署的 Splunk SOAR/Phantom（专用 SPLUNKS 租户特性随版本而定）——判定"是（部署相关）"[22][23]。不开源[22]。

**Dynatrace**（Dynatrace Platform；OneAgent 采集 + ActiveGate 路由 + Dynatrace Cluster 存储查询 + Davis AI 分析；交付形态 Dynatrace SaaS 与 Dynatrace Managed）是专有全栈集成平台，OneAgent"自动收集所有可观测性信号——追踪、指标、日志、拓扑、剖析、元数据与行为数据"，即 **MELT（指标、事件、日志、追踪）**加拓扑/RUM，横跨主机、网络、云实例、进程、服务、容器与真实用户体验全层，"配置全自知的全栈监控"；"How OneAgent works"文档发布于 2018-10-13，能力体系在 2022 年初已全部确立[24]。租户模式为按环境隔离（每个客户/环境即自己的租户），环境内以 management zones、标签与 RBAC 划分——判定"是（账户/环境级）"[24]。不开源（支持 OTel 接入并有开放 API，但 OneAgent/Davis/平台闭源）[24]。

**Datadog** 是专有集成式 SaaS 可观测与安全平台：轻量 Agent 部署于主机/容器/Kubernetes pod，把**指标、追踪（APM）、日志**（以及 events、RUM、synthetics、profiles、安全数据）转发到 SaaS 后端统一索引与关联，兼具采集、存储查询与分析 UI[25]。官方文档《Managing Multiple-Organization Accounts》定义了母组织/子组织（sub-organizations）结构——继承父计划与计费、同站点、可经 API/Terraform 开通，叠加 RBAC 与标签分区（如 Zendesk 用标签在多租户环境中区分客户做逐租户 Trace Search 分析）——判定"是（原生 org/sub-org + RBAC）"[25]。多层监控覆盖基础设施/主机、容器/Kubernetes、网络、应用/APM 代码级、数据库（DBM）、RUM、合成监控与日志/安全层——判定"是"[25]。不开源：核心平台闭源，Datadog Agent 历史上含 BSD-3/Apache 开源组件，2021 年改更为 BSL 2.0 的 source-available 许可，集成 SDK 部分仍开放[25]。

### 4.4 汇总对比表

下表汇总第 4.2–4.3 节的全部判定（状态均锚定 2022 年初）[1]：

| 解决方案名称 | 类别 | 工作范畴 | 多租户支持 | 多层监控支持 | 数据来源 | 是否开源 |
|---|---|---|---|---|---|---|
| EMMCS | 学术 | 边缘 + 多云（AWS/Azure/OpenStack） | 否（未涉及） | 否（未确立，仅相关文献提及跨层） | 指标（SNMP/QoS） | 否（未见代码发布） |
| ZerOps4E | 学术 | 边缘/雾（AIOps、自愈） | 否（未涉及） | 部分（host/VM/容器层，无应用层） | 指标（libvirt、/proc） | 否（本体无仓库；依赖 Bitflow 开源） |
| FMonE | 学术 | 雾/边缘 | 否（未涉及） | 是（infrastructure/platform/service 三层） | 指标（pull/push） | 是（GitHub: Brandonage/execo-utilities-g5k） |
| SmartX MVF | 学术 | 多站点云（SDN/OpenStack）+ 云原生边缘盒 | 是（归属/标签级，非隔离） | 是（underlay/物理虚拟资源/流/工作负载四层，工作负载层不完整） | 指标 + 网络包/流（IO Visor/sFlow） | 是（第一方公开仓库；无正式 LICENSE 文件） |
| CLAMBS | 学术 | 多云（跨层 QoS + 基准测试） | 否 | 是（跨层 QoS 监控） | 指标（SNMP/SIGAR/JMeter） | 否（无公开仓库） |
| Prometheus | 工业·开源 | 云原生/基础设施与应用指标 | 否（核心不原生；经 Cortex/Thanos 实现） | 部分（系统与指标层为主） | 指标（HTTP pull） | 是（Apache 2.0） |
| Jaeger | 工业·开源 | 微服务/分布式系统 | 否（官方单租户设计；可借 span tag/存储层变通） | 部分（服务/调用链层） | 追踪（spans） | 是（Apache 2.0） |
| OpenTelemetry | 工业·开源 | 通用（云/微服务插桩与采集） | 不适用（非存储后端，由后端决定） | 不适用（插桩/传输层，跨应用与库层） | 指标 + 日志 + 追踪（生产/采集） | 是（Apache 2.0） |
| ELK / Elastic Stack | 工业·集成 | 通用（日志分析为主，云/容器生态） | 是（Kibana Spaces + ES 索引级 RBAC，部署相关） | 是（主机/容器/应用/APM 层） | 日志 + 指标 + 追踪/APM | 否（2021-01 v7.11 起 Elastic License/SSPL，source-available） |
| IBM Instana | 工业·商业 | 微服务/云/全栈 APM（SaaS） | 是（RBAC/组织范围划分） | 是（全栈：基础设施/容器/应用） | 追踪 + 指标 + 日志（零采样追踪、1s 指标） | 否（专有） |
| Splunk | 工业·商业 | 通用（日志/SIEM + 可观测云） | 是（RBAC/index；SOAR 本地版原生租户，部署相关） | 是（IT/应用/日志/指标/追踪层） | 日志 + 指标 + 追踪（SPL） | 否（专有） |
| Dynatrace | 工业·商业 | 全栈（云/容器/微服务，SaaS + Managed） | 是（环境级隔离 + management zones/RBAC） | 是（全栈自动发现至代码层） | MELT（指标/事件/日志/追踪）+ 拓扑/剖析/RUM | 否（专有；支持 OTel 接入） |
| Datadog | 工业·商业 | 云/容器/微服务/安全（SaaS） | 是（母/子组织 + RBAC + 标签分区） | 是（基础设施/容器/网络/APM/DB/RUM/合成/日志/安全层） | 指标 + 日志 + 追踪（+events/RUM/synthetics/profiles） | 否（专有；Agent 2021 年转 BSL 2.0 source-available） |

### 4.5 结论性观察

对比揭示出三条清晰的分界线。其一，**遥测广度**：工业集成平台（Instana、Splunk、Dynatrace、Datadog、ELK）普遍覆盖日志+指标+追踪三支柱，而学术边缘方案除 SmartX MVF 引入网络包/流外几乎清一色"仅指标"——这与综述"十提案无一收集追踪"的判断一致，也印证了第 2–3 章所述"三大支柱 + 跨支柱关联"的要求在边缘场景尚未落地[3]。其二，**多租户**：商业 SaaS 以组织/RBAC/环境隔离为一等公民，开源组件中 Prometheus/Jaeger 需外部方案补齐，OpenTelemetry 因不承担存储而天然"不适用"，学术方案则基本未涉及（仅 SmartX MVF 做到租户归属标注而非隔离）[1]。其三，**开源口径的复杂性**：ELK 的 SSPL/Elastic License 变更（2021-01）与 Datadog Agent 的 BSL 转更（2021）表明"是否开源"必须锚定时点与许可证类型；SmartX MVF 的"公开仓库存在但无 LICENSE 文件"则是学术侧的典型灰区[12][19][25]。对从事边缘与容器化微服务系统的团队而言，务实的组合路径是以 OpenTelemetry 统一插桩与传输、以 Prometheus/Jaeger/ELK 类开源栈或 Dynatrace/Datadog/Instana 类商业平台承载存储与关联，并借鉴 FMonE/SmartX MVF 的分层视角弥补纯指标型边缘监控的不足。

## References

1. https://www.oreilly.com/library/view/distributed-systems-observability/9781492033431/ch04.html
2. https://newrelic.com/blog/best-practices/what-is-observability
3. https://www.ibm.com/topics/observability
4. https://github.com/elastic/kibana/issues/96101
5. https://arxiv.org/pdf/2102.09001
6. https://sre.google/sre-book/monitoring-distributed-systems/
7. https://www.dynatrace.com/resources/ebooks/pillars-of-observability
8. https://thesai.org/Downloads/Volume10No1/Paper_78-EMMCS_An_Edge_Monitoring_Framework.pdf
9. https://opentelemetry.io/docs/concepts/signals/
10. https://github.com/jaegertracing/jaeger
11. https://en.wikipedia.org/wiki/Observability_(software)
12. https://www.ibm.com/products/instana/application-performance-monitoring
13. https://opentelemetry.io/docs/specs/otel/glossary/
14. https://docs.datadoghq.com/account_management/multi_organization
15. https://arxiv.org/pdf/1502.00206
16. https://github.com/SmartX-Team/Visibility-SmartX-MultiView
17. https://opentelemetry.io/docs/specs/status
18. https://github.com/Brandonage/execo-utilities-g5k
19. https://www.dynatrace.com/platform/oneagent
20. https://arxiv.org/html/2206.07091v2
21. https://www.dynatrace.com/news/blog/what-is-observability-2/
22. https://docs.splunk.com/Documentation/Phantom/4.10.7/Admin/MultiTenancy
23. https://dora.dev/capabilities/monitoring-and-observability
24. https://cloud.google.com/architecture/devops/devops-measurement-monitoring-and-observability
25. https://prometheus.io/docs/introduction/faq
26. https://www.w3.org/TR/2021/REC-trace-context-1-20211123/
27. https://aws.amazon.com/what-is/elk-stack
28. https://opentelemetry.io/docs/specs/otel/overview/
29. https://www.splunk.com/en_us/products/splunk-enterprise-explainer.html
30. https://opentelemetry.io/docs/concepts/signals/traces/
31. https://www.mdpi.com/2076-3417/9/10/2045
32. https://research.google/pubs/pub36356/
