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