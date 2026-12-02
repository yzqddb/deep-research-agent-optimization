## 5. 工业界方案：开源与商业可观测性平台

本章按"单一信号工具—插桩标准—一体化平台"的能力梯度梳理八个主要工业方案，全部状态锚定截至 2022 年初。判定原则是区分产品自身原生能力与通过集成才能获得的能力。

### 5.1 Prometheus：仅指标的时序数据库与告警工具包

Prometheus 的官方名称为"Prometheus - Monitoring system & time series database"（prometheus.io）[1]。其官网自述为"面向你的系统与服务的开源指标与监控。为你的告警、仪表盘及其他用例进行插桩、采集、存储与查询指标"[1]；FAQ 进一步称"Prometheus 是一个拥有活跃生态的开源系统监控与告警工具包。它是唯一被 Kubernetes 直接支持的系统，也是云原生生态中的事实标准"[1]。角色上它是存储/查询后端（时序数据库），同时通过基于服务发现的拉取方式采集指标[1]。

**数据来源：** 仅指标。它以维度化数据模型建模时间序列（指标名 + 键值标签对），原生不存储日志或追踪；查询语言为 PromQL，告警规则基于 PromQL，另有独立的 Alertmanager 组件负责通知、去重与静默[1]。**多租户：** 核心 Prometheus server 不具备原生多租户，单个 Prometheus 服务器实际上是单租户的（"Prometheus servers operate independently and only rely on local storage"）；多租户需通过外部配套系统与部署模式实现，例如 Cortex——被描述为"水平可扩展、高可用、多租户的 Prometheus 与 OpenTelemetry 长期存储方案"[1][2]。**多层覆盖：** 借助 exporter 与集成（"数百个官方与社区贡献的集成"，以及覆盖绝大多数主流语言的插桩库）可跨 Kubernetes、容器、虚拟机与裸金属采集基础设施与应用层指标，但它本质上是指标这一层，而非全栈一体化平台[1]。**开源：** 完全开源——"Prometheus 是 100% 开源且社区驱动的。所有组件都以 Apache 2 License 在 GitHub 上提供"，它是继 Kubernetes 之后第二个从 CNCF 毕业的项目[1]。证据时间边界说明：官网当前内容（2026 年访问）显示版本 1.8 已过时并提及 PromCon EU 2026，但上述 Apache 2.0 许可、CNCF 毕业与仅指标的定位在 2022 年前即已稳定成立[1]。

### 5.2 Jaeger：仅追踪的分布式追踪平台

Jaeger 的官方名称为"CNCF Jaeger, a Distributed Tracing Platform"（jaegertracing.io / github.com/jaegertracing/jaeger），由 Uber Engineering 创建，灵感来自 Google 的 Dapper 论文与 OpenZipkin 社区；自 2017 年 9 月起由 CNCF 托管，2019 年成为 CNCF 毕业项目[3][4]。它主要是追踪的收集器 + 存储/查询后端 + UI，而不是生产者——应用先通过 SDK/OpenTracing/OpenTelemetry 插桩，Jaeger 再负责接收、存储、查询与可视化；核心组件包括插桩库、agent、collector、query service、存储后端与 UI[3]。CNCF 列举的用例为分布式上下文传播、分布式事务监控、根因分析、服务依赖分析以及性能/延迟优化，可部署在 Kubernetes 上[3]。

**数据来源：** 仅追踪（分布式追踪 span），不把指标或日志作为主要数据类型；存储后端包括 Cassandra、Elasticsearch（以及后来的 OpenSearch）、Badger 与内存；摄取协议历史上为 Jaeger 原生加 Zipkin，v2 才围绕 OTLP 重新架构[3]。**多租户：** 非原生。Jaeger 团队官方文章《Jaeger and multitenancy》（Juraci Paixão Kröhling 撰写，早于 2022 年初）明确写道："请注意 Jaeger 是以单租户场景为前提构建的，没有对多租户的显式支持。"[3][5] 租户可以通过部署手段近似实现：一是在 span 层面注入租户信息（如 JAEGER_TAGS 环境变量设为 TENANT=tenant-1），二是存储层隔离，三是 agent/collector 分离部署[3]。**多层覆盖：** 工作在应用/微服务层做请求级追踪（跨服务上下文传播），基础设施层的指标监控不在其范围内[3]。**开源：** 完全开源，Apache 2.0 许可（"Copyright (c) The Jaeger Authors. Apache 2.0 License."）[3]。需要注意的时间陷阱：当前 GitHub README 提及 Jaeger v2（2024 年 11 月发布），晚于本报告边界；就 2022 年初而言 Jaeger 处于 v1.x，使用 OpenTracing/Jaeger 原生加 Zipkin 摄取[3]。

### 5.3 OpenTelemetry：跨三类信号的插桩标准与收集框架

OpenTelemetry（OTel）是 CNCF 项目（opentelemetry.io），2019 年由 OpenTracing 与 OpenCensus 合并而成[6]。它的定位是可观测性框架／插桩标准，而不是存储后端——本质是遥测的生产者加收集者[6]。官方规范状态页写道："OpenTelemetry 按信号逐个开发。Tracing、metrics、baggage 和 logging 都是信号的例子……每个信号由四个核心组件构成：APIs、SDKs、OpenTelemetry Protocol（OTLP）与 Collector。"[6] 厂商侧 Dynatrace 把它描述为"一个用于日志、指标与追踪的开源标准"[6]。组件包括 Specification、Data model、各语言 API、实现 API 的 SDK、OTLP 协议与 Collector（接收/处理/导出遥测到后端——"Collector 不打算成为你的遥测数据的最终目的地，Exporter 是 Collector 把数据发送到一或多个后端的方式"）[6]。

**数据来源：** 追踪、指标、日志（外加 baggage 与 profiles）。截至 2022 年初的成熟度并不均衡：Tracing 的 API/SDK 已稳定（客户端 v1.0），Metrics 仍在积极开发（API 稳定、SDK 混合、数据模型随 OTLP 发布），Logs Bridge API/SDK 尚在收尾（日志处理通过 Stanza 捐赠加入 Collector）；因此完整的三信号支持是在 2021—2022 年间逐步成熟的，其中追踪在 2022 年初最为成熟[6]。**多租户：** 在产品意义上不适用——OpenTelemetry 是插桩/API/SDK 标准与厂商中立的收集器，不是托管的多租户数据存储，租户与隔离取决于所选下游后端[6]。**多层覆盖：** 概念上支持——它被设计为在应用、库与基础设施各层插桩并以统一的语义约定关联 traces/metrics/logs（"所有插桩共享相同的语义约定"）[6]。**开源：** 完全开源，Apache 2.0；作为 CNCF 项目在早期 2022 年处于孵化阶段（OpenTelemetry 于 2025 年才从 CNCF 毕业）[6]。插桩方式上，规范区分手工插桩（针对 API 编码）、自动插桩（不改源码，采用代码操纵、monkey patching、eBPF）与原生插桩（库直接使用 OTel API）；参与角色分为 Application Owner、Library Author、Instrumentation Author 与 Plugin Author，插件接口包括 SpanProcessor、Exporter 与 Sampler[7]。

### 5.4 ELK / Elastic Stack：日志起家的集成平台

ELK Stack / Elastic Stack 由 Elasticsearch、Logstash、Kibana 组成（外加 Beats 传输器与 Elastic Agent/Fleet），由 Elastic N.V. 开发；"ELK"即三者首字母，加入 Beats 后 Elastic 将该套件更名为"Elastic Stack"[8]。它是一个集成的可观测性加搜索/分析平台：Elasticsearch 是分布式搜索与分析引擎（面向日志、指标、追踪与文档的存储/查询后端），Logstash 是数据处理/摄取管道（采集/转换），Kibana 是可视化/仪表盘 UI 层，三者合起来构成"存储查询 + 采集 + 可视化"的一体化平台；AWS 将其描述为日志管理/搜索/分析堆栈[8]。

**数据来源：** 日志、指标、追踪/APM。特征描述为"Elasticsearch：面向日志、指标、追踪与文档的分布式搜索与分析引擎"以及"Observability：在一个界面中进行日志、指标、APM 与可用性监控"；Elastic APM 提供分布式追踪，Beats/Elastic Agent 传输日志与指标，因此三类信号均支持（日志是其历史核心）[8]。**多租户：** 支持，但是分层且依赖部署配置的：UI/对象层通过 Kibana Spaces 实现（Spaces 在 Kibana 6.x/7.x 引入，2022 年初已可用，每个 space 拥有自己的仪表盘、可视化、保存搜索与数据视图，对其他 space 的用户不可见），数据层则需要 Elasticsearch 索引级安全与 RBAC（含字段级与文档级安全）[8][9]。关键限定来自 elastic/kibana GitHub issue #96101 的原话："Spaces 是用来做多租户的 Kibana 对象，而不是底层的 Elasticsearch 索引或文档"[9]——也就是说 Spaces 只给条目打上 space id 标记，并不物理分离数据；真正的数据隔离需要额外限制角色只能访问租户专属的索引模式，或使用独立索引/独立部署；常见的 MSSP 模式是每个客户一个 Kibana Space 加上受命名空间限定的角色（较新堆栈还可配合 Fleet agent-policy namespaces）[9]。**多层覆盖：** 支持——基础设施监控、应用/APM 监控、日志监控与可用性/合成监测跨层覆盖，另含 SIEM/安全分析[8]。**开源：** 需要精确表述，不能简单标为开源。历史上是 Apache License 2.0；2021 年 1 月 21 日 Elastic 宣布不再以 Apache 2.0 发布 Elasticsearch 与 Kibana 的新版本（自 v7.11 起），改为双许可：Elastic License 或 SSPL；开放源代码促进会（OSI）明确指出 SSPL 不是开源许可，这一变更直接催生了 AWS 的 OpenSearch 分支[8]。因此截至 2022 年初，Elastic Stack 应标注为 source-available（源码可得）而非 OSI 意义上的开源；2024 年重新加入 AGPLv3 属于边界之外的事件，不予采纳[8]。

### 5.5 IBM Instana Observability：自动化优先的全栈 APM

官方名称为 IBM Instana Observability（前身为"Instana"，品牌写作"IBM® Instana® Observability"/"Instana Enterprise Observability Platform, powered by Automated APM"），Instana 被 IBM 收购（2020 年宣布），交付形态为 SaaS（"IBM Instana Observability SaaS"）以及本地/面向政府的变体[10]。它是一体化平台：既是采集器（Instana agent / AutoTrace host sensor），又是带 UI 与 REST API 的存储/查询/分析后端；IBM 的表述是"自动观察、监控并修复你的整个应用栈"，它会"自动摄取可观测性指标，追踪每一个请求并剖析所有进程，覆盖 250 多个平台、14 种语言以及 CI/CD 流水线"，并自动发现、映射与监控全栈[10]。

**数据来源：** 追踪、指标、日志/事件。IBM APM 页面列出的关键特性为 Full Stack APM、Discovery and monitoring、Logs in context、Distributed tracing、Unbounded analytics 与 Root cause analysis；其中"零成本自动追踪……在整个应用栈（包括浏览器与移动应用、数据库以及单行代码）上进行完整的分布式追踪且零采样"[10]。**多租户：** 通过 RBAC 与组织作用域、账户级机制实现[10]。**开源：** 否，专有（IBM 商业产品）[10]。

### 5.6 Splunk：以日志与索引为中心的数据平台

官方名称涵盖核心产品"Splunk Enterprise"（本地部署引擎）与"Splunk Cloud Platform"，可观测性套件"Splunk Observability Cloud"（含 Splunk APM、Splunk Infrastructure Monitoring、Splunk Log Observer）以及 IT 运维应用"Splunk ITSI"（IT Service Intelligence）。时间边界提示：Splunk 被 Cisco 收购的交易于 2023 年完成，因此截至 2022 年初它仍是一家独立的上市公司（Splunk Inc.）[11]。定位为一体化平台／存储查询后端：Splunk Enterprise 是通过 Search Processing Language（SPL）"采集、索引并可视化数据"的数据平台，构建在带有用于存储与处理的索引器的分布式架构之上，可水平扩展到 PB 级；Splunk APM 提供全保真追踪，Splunk Infrastructure Monitoring 提供指标（源自 SignalFx）[11]。

**数据来源：** 日志、指标、追踪（外加事件，即 MELT）。官方表述为"摄取日志、指标与追踪……支持完整可观测性：日志、基础设施指标与 APM 数据"，Splunk 博客亦使用"可观测性三支柱：logs、metrics 和 traces"的说法[11]。**多租户：** 结论是"是，但依赖部署与版本"。截至 2022 年初，核心 Splunk Enterprise 并未提供一个全局的"原生多租户"开关；实现路径有二：一是 RBAC 加索引级权限——Citrix uberAgent 官方实践指南称"Splunk 提供适当的 RBAC 控制，完全支持多租户"，具体做法是让不同租户/用户只能访问特定索引（客户专属索引），这是服务商/MSSP 在 Splunk Enterprise 与 Splunk Cloud 中的标准做法；二是 Splunk SOAR/Phantom 确实拥有一等的原生多租户特性（"启用多租户以便一个安全团队管理多个独立客户，同时隔离他们的客户资产与数据"），但它仅支持 Splunk SOAR 的本地部署版本，社区版许可证只允许一个租户，默认系统租户 id 为 0[11][12]。服务商版本历史上还提供过租户构造（如 SPLUNKS 式托管），但这些均属版本/部署特定而非通用核心特性[12]。**开源：** 否，专有[11]。

### 5.7 Dynatrace：自配置的全栈平台与统一数据层

官方名称为"Dynatrace Platform"/Dynatrace Hub，核心 agent 为 OneAgent，AI 引擎为 Davis AI，路由组件为 Environment ActiveGate；交付形态包括 Dynatrace SaaS（云托管，由 Dynatrace 运维）与 Dynatrace Managed（自托管在客户基础设施上）[13]。它是一体化平台，同时承担采集（OneAgent）、处理/路由（ActiveGate）、存储/查询后端（Dynatrace Cluster）、分析（Davis AI）与单一玻璃pane UI 五种角色；Dynatrace 称 OneAgent"自动采集你被监控环境中的所有可观测性信号，如追踪、指标、日志、拓扑、剖析、元数据与行为数据"，并自称"自我配置的full-stack 监控"[13]。

**数据来源：** 指标、事件、日志、追踪（MELT），外加拓扑、剖析与 RUM。OneAgent"在你的技术栈每一层采集指标……云实例、主机、网络、进程、服务、容器以及真实用户体验"，包含分布式追踪、日志监控、真实用户监控与代码级洞察（Java、.NET、Node.js、Go 注入），Davis AI 负责因果/根因分析[13][14]。**多层覆盖：** 显式支持，从云实例到主机、进程、服务与容器逐层覆盖[13]。**多租户：** 以环境（environment）为单位，配合 management zones 与 RBAC 做作用域划分[13]。**开源：** 否，专有[13]。其在可观测性方法论上的主张（Smartscape 拓扑映射、Grail 统一数据集、反数据孤岛）已在第 3 章详述，此处不再重复；需要提醒的是该电子书页面当前含 2022 年后元素，引用时须限定在其早于 2022 年的能力描述上[14]。

### 5.8 Datadog：代理加 SaaS 后端的集成平台

官方名称为 Datadog，是一个 SaaS 可观测性与安全平台；核心组件包括 Datadog Agent（采集器）、APM（追踪）、Log Management、Infrastructure Monitoring，另有 RUM/Synthetics/Security，文档位于 docs.datadoghq.com[15]。架构上采用 agent 模式：在主机、容器与 Kubernetes Pod 上部署轻量采集器，把遥测转发到 Datadog 的 SaaS 后端进行索引与关联，从而把指标、追踪（APM）、日志、基础设施与安全监控统一到单一玻璃 pane；它同时充当采集器、存储/查询后端与分析/UI[15]。

**数据来源：** 指标、日志、追踪（外加事件、RUM、合成监测、剖析与安全）。官方 APM 文档称"Datadog APM 提供 AI 驱动的、代码级的分布式追踪，从浏览器与移动应用到后端服务与数据库……与其他遥测数据无缝关联"；自定义指标、主机指标、日志管道/索引/归档与 trace explorer 均已具备，并可把追踪与数据库监控、RUM、日志、合成监测和剖析互相关联[15]。**多租户：** 原生支持，通过账户结构实现——官方文档〈Managing Multiple-Organization Accounts〉允许一个账户下建立父/子组织，并结合 RBAC 与标签作用域进行隔离[15]。**多层覆盖：** 支持，覆盖主机、容器、Kubernetes、服务、浏览器与数据库[15]。**开源：** 否，核心平台闭源；一项重要的许可变化是其 Agent 在 2021 年从 Apache 2.0 改以 BSL（Business Source License）发布[15]。

### 5.9 开源与商业之间的结构性取舍

把这八个方案放在一起，可以看清 2022 年初工业生态的三条分界线。第一条是信号宽度：OpenTelemetry 与 Elastic Stack、Instana、Splunk、Dynatrace、Datadog 覆盖三类及以上信号，而 Prometheus 只做指标、Jaeger 只做追踪[1][3][6][8][10][11][13][15]。第二条是产品角色：Prometheus 与 Jaeger 是"存储/查询后端 + 采集器"，OpenTelemetry 刻意不做存储（"Collector 不打算成为你的遥测数据的最终目的地"），一体化平台则同时占据采集、存储、分析与 UI 四层[1][3][6][13][15]。第三条是多租户的成色：只有 Datadog 提供了原生的父子组织结构，其余方案要么依赖外部组件（Prometheus→Cortex/Thanos）、要么依赖部署配置（Elastic 的 Spaces+RBAC、Splunk 的 RBAC+索引、Instana 的 RBAC/组织作用域、Dynatrace 的环境+management zones），而 Jaeger 官方直接声明其为单租户设计、OpenTelemetry 则完全不适用该维度[1][3][5][6][9][10][12][13][15]。此外还需注意两条与"开源"标签相关的现实：Elastic Stack 自 2021 年 1 月的 v7.11 起转为 Elastic License/SSPL 双许可且 OSI 认定 SSPL 非开源[8]；Datadog Agent 于 2021 年改以 BSL 发布[15]。这两起变更都发生在时间边界之内，直接影响"是否开源"一列的判定口径。