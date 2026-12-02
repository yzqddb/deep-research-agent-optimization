# Assertion Ledger

1. STATED 1 :: Google SRE Book 第 6 章《Monitoring Distributed Systems》由 Rob Ewaschuk 撰写、Betsy Beyer 编辑，版权归 © 2017 Google, Inc.，由 O'Reilly Media 出版，可在 sre.google 网站免费获取（全书最早于 2016 年面世），完全落在"截至 2022 年初公开信息"的时间边界之内。
2. STATED 1 :: SRE Book 将监控（Monitoring）定义为"收集、处理、聚合并展示关于系统的实时量化数据，例如查询数量与类型、错误数量与类型、处理时间以及服务器存活时间"。
3. STATED 1 :: 白盒监控（White-box monitoring）是"基于系统内部暴露出的指标的监控，包括日志、诸如 Java 虚拟机剖析接口（JVM Profiling Interface）之类的接口，或输出内部统计信息的 HTTP handler"。
4. STATED 1 :: 黑盒监控（Black-box monitoring）是"像用户那样从外部测试可见行为"。
5. STATED 1 :: 告警（Alert）是"意图供人阅读的通知，被推送到某个系统，如缺陷或工单队列、邮件别名或寻呼机"，其类别分为工单（tickets）、邮件告警（email alerts）和呼叫（pages）三种。
6. STATED 1 :: 仪表盘（Dashboard）是"一个（通常是基于 Web 的）应用，提供对服务核心指标的概览视图"。
7. STATED 1 :: 根因（Root cause）是"软件或人类系统中的某个缺陷，如果修复它，就能让人相信该事件不会以同样方式再次发生"，且一次事故可能有多个根因。
8. STATED 1 :: 节点（Node）与机器（machine）可互换使用，指"物理服务器、虚拟机或容器中运行内核的一个实例"。
9. STATED 1 :: 变更（Push）指"对服务运行中的软件或其配置的任何更改"。
10. STATED 1 :: Google 自己承认业界"并不存在统一共享的词汇表"来描述监控话题——即便在 Google 内部也是如此。
11. STATED 1 :: SRE Book 陈述了监控的五个理由：分析长期趋势、跨时间或实验组比较、触发告警、构建仪表盘、以及开展临时的回顾性分析（调试）。
12. STATED 1 :: Google 的监控原则明确："绝不应仅仅因为'某处看起来有点怪'就触发告警"。
13. STATED 1 :: SRE Book 指出"有效的告警系统具有良好的信号和极低的噪声"。
14. STATED 1 :: 监控系统应回答两个问题——"什么坏了"（症状）与"为什么"（原因），而"'什么'与'为什么'是编写良好监控中最重要的区分之一"。
15. STATED 1 :: 在多层系统中"一个人的症状是另一个人的原因"，因此白盒监控有时面向症状、有时面向原因——Google 自己就避免了僵化的二分法。
16. STATED 1 :: "用于调试时采集遥测数据，白盒监控是必不可少的"：需要同时拥有调用方与被调用方的视角（例如 Web 服务器感知的数据库速度与数据库自感的速度），才能区分"数据库慢"与"网络问题"。
17. STATED 1 :: 在呼叫值班人员方面，黑盒监控迫使团队只在问题正在发生且确实构成用户可见症状时才发起呼叫；但对于尚未发生、迫在眉睫的问题，黑盒监控"相当无用"。
18. STATED 1 :: 一个 10–12 人的 SRE 团队通常有一到两名成员主要负责构建与维护监控系统，每个团队至少有一名"监控专员（monitoring person）"。
19. STATED 1 :: Google 刻意回避"会学习阈值或自动检测因果"的"魔法"系统，复杂的依赖层级树只取得了有限成功。
20. STATED 1 :: SRE Book 建议把基础监控保持为一个"相对独立的系统"，将监控与剖析、调试、崩溃跟踪、负载测试、日志收集/分析或流量检查混为一体"会导致过度复杂而脆弱的系统"，应优先采用"具有清晰、简单、松耦合集成点的独立系统"。
21. STATED 1 :: 尾延迟采集指南要求按延迟分桶的请求计数（直方图）采集，桶近似指数分布（约 3 倍因子），因为"某个后端 99 分位的延迟很容易变成你前端的中位数响应"。
22. STATED 1 :: 采集分辨率方面：对于 99.9% 年度可用性目标（全年累计停机不超过 9 小时）的系统，探测状态每分钟不应超过一两次；检查磁盘写满的频率不应高于每 1–2 分钟一次；按秒采集 CPU 数据的采集/存储/分析成本高昂。
23. STATED 1 :: 告警设计的四条原则是：每一次呼叫都应以紧迫感回应（呼叫频率应在每天几次以内，否则会产生疲劳）；每一次呼叫都可付诸行动；每一次呼叫的响应都需要智力投入；呼叫应当针对新颖的、前所未见的问题。
24. STATED 1 :: Bigtable 案例中 SRE 把 SLO 回调到第 75 百分位延迟并禁用邮件告警以摆脱告警泛滥；Gmail 案例中按任务 Workqueue 告警在数千个任务的规模下无法维护。
25. STATED 1 :: Google 的页面加载指标惯例是按"每班次事故数"统计，并在季度报告中与管理层一起评审。
26. STATED 1 :: SRE Book 的结论性要求是：健康的监控管线应简单、易于推理；呼叫聚焦症状而面向原因的启发式方法辅助调试；"仪表盘也可以与日志配对，以便分析历史相关性"；监控必须"支持快速诊断"。
27. STATED 2 :: "可观测性三大支柱（logs、metrics、traces）"这一说法起源于 Cindy Sridharan 的 O'Reilly 著作《Distributed Systems Observability》（2018 年出版）第 4 章，该章标题即为"The Three Pillars of Observability"，在 2022 年初之前就早已公开发表。
28. STATED 2 :: Sridharan 将可观测性定义为"通过检查系统的外部输出来理解并调试系统的能力"，并把"监控已知故障模式"与"探索未知的未知"作为对照。
29. STATED 2 :: 这一概念的控制论祖先是 Rudolf Kálmán 于 1960 年提出的经典定义：可观测性衡量"系统的内部状态能在多大程度上从其外部输出的知识中推断出来"。
30. STATED 2 :: Sridharan 将事件日志定义为"包含时间戳与载荷（payload）的记录"，并区分三种形式：明文（plaintext）、结构化（structured，如 JSON）与二进制（binary，如 Protobuf 日志、MySQL binlog、systemd journal）。
31. STATED 2 :: Sridharan 强调"日志是三大支柱的基石，指标与追踪都构建在其上"。
32. STATED 2 :: Sridharan 将指标定义为"在时间区间上测量的数据的数值表示"，其优势在于适合机器学习分析、可长期保留、易于查询、便于构建历史趋势仪表盘。
33. STATED 2 :: Sridharan 对追踪的定义是"一系列具有因果关系的分布式事件的表示，这些事件编码了请求穿越分布式系统的端到端流程"。
34. STATED 2 :: Sridharan 的关键告诫是"仅仅拥有日志、指标和追踪并不能产生可观测的系统"——必须实现跨支柱的关联。
35. STATED 2 :: Google 的 Dapper（2010 年论文）是分布式追踪的奠基性文献：span、trace ID、父子关系、带内上下文传播等概念均出自该文，Dapper 也是 OpenTracing/OpenCensus/OpenTelemetry 的前身。
36. STATED 4 :: FMonE 的全称为"FMonE: A Flexible Monitoring Solution at the Edge"（Brandón、Pérez、Montes、Sanchez，2018，《Wireless Communications and Mobile Computing》vol. 2018）。
37. STATED 4 :: FMonE 的工作范畴是雾/边缘计算监控，基于 Marathon 容器编排方案构建，论文明确其他满足要求的容器方案亦可替换。
38. STATED 4 :: FMonE 的用途为性能监控与支持容错。
39. STATED 4 :: FMonE 采用集中式与层级式两种拓扑，以周期性频率、通过 pull 和 push 通信模型采集指标值。
40. STATED 4 :: FMonE 支持多层监控：它"prepared to monitor infrastructure, platform and service layers"（准备监控基础设施、平台与服务层），判定标准即 Bermbach 等人雾监控分类法（Table 1）中的层级覆盖，并且它还实现了监控数据过滤。
41. STATED 4 :: FMonE 的数据来源仅为指标（无日志、无追踪），综述的判断"十个提案无一收集追踪、仅一个收集日志且非 FMonE"佐证了这一点。
42. STATED 4 :: 任何已定位的来源都未提及 FMonE 的多租户——判定为"不适用/未发现"，因为租户根本不属于其分类维度（目的、拓扑、通信模型、频率、层级、数据处理、侵入性、可扩展性、自适应性、标准化、编排就绪）。
43. STATED 4 :: FMonE 作为独立监控框架交付，最终用户直接创建监控工作流；由于不具自适应性，它不能完全满足雾编排需求。
44. STATED 4 :: FMonE 轻量且多平台，在 Grid5000 测试床上用 78 台 VM 评估，被证明可扩展且资源开销很小。
45. STATED 4 :: FMonE 在 2022 年初为开源：GitHub 仓库 https://github.com/Brandonage/execo-utilities-g5k（2018 年引用、2022 年 6 月访问），arXiv:2206.07091 的 Table 2 明确列出 FMonE | 2018 | Open-source = Yes。
46. STATED 4 :: arXiv:2206.07091 Table 2 总结 FMonE 的优势为模块化、灵活架构、真实测试床，弱点为不自适应、特定于 Marathon。
47. STATED 4 :: FMonE 的核验使用了独立的枚举性来源 arXiv:2206.07091v2《Monitoring Fog Computing: a Review, Taxonomy and Open Challenges》（2022），且全程未使用被排除的 Usman 等 IEEE Access 2022 综述。
48. STATED 4 :: EMMCS 的准确展开为"An Edge Monitoring Framework for Multi-Cloud Environments using SNMP"（论文标题原文）。
49. STATED 4 :: EMMCS 的作者是 Saad Khoudali、Karim Benzidane、Abderrahim Sekkaki，发表于 IJACSA 第 10 卷第 1 期（2019 年），DOI 为 10.14569/IJACSA.2019.0100178。
50. STATED 4 :: EMMCS 的工作范畴为多云环境监控（实测 Amazon AWS 与 Microsoft Azure），通过边缘计算部署与 RESTful 微服务实现效率与可扩展性。
51. STATED 4 :: EMMCS 的遥测仅指标，经各 VM 上的 SNMP agent 采集；论文未提及日志或追踪。
52. STATED 4 :: EMMCS 的设计主张是"在每个云的边缘执行所有监控任务，以改善中心监控服务器层面的网络传输与数据处理"。
53. STATED 4 :: EMMCS 的动机是：CSP 自带工具缺乏跨 CSP 支持，而带逐 VM 代理并向中心服务器上报的第三方工具会加剧瓶颈与延迟。
54. STATED 4 :: 多层监控在 EMMCS 所定位的来源中未被宣称/未发现——判定为"未确立"，因为该标准需要显式的基础设施/平台/服务层覆盖。
55. STATED 4 :: Bermbach 综述的多层判据为"被监控的层级 ∈ {Infra, Platform, Service}"，其中只有 FMonE 和 Mobile/Sensu 提案覆盖全部三层，而 FogMon、TEEMon、SCB 与 Osmotic 仅覆盖基础设施层。
56. STATED 4 :: 遥测方面的发现是：十个提案中恰好只有 1 个收集日志（Mourlin 与 Mahmoudi 2018），0 个收集追踪，说明指标在雾监控学术系统中占绝对主导。
57. STATED 4 :: 多租户不是该综述分类法的维度，因此租户判定必须来自各系统自己的论文——如对 SmartX MVF 的处理，其确实带有租户标签。
58. STATED 4 :: 在被要求的五个名称中，该独立来源直接佐证了 FMonE（§5.1 专门小节）与 CLAMBS（§5.4，作为 Osmotic Monitoring 的基础，引 Alhamazani 等 2015 IEEE TCC 7:48–61），但未列举 EMMCS、ZerOps4E 与 SmartX MVF——后者由原始论文核验。
59. STATED 4 :: 从该综述逐字恢复的原始引用包括 FMonE（WCMС 2018）、Osmotic Monitoring（HPCC/SmartCity/DSS 2018, pp. 758–765）、TEEMon（Middleware 2020, pp. 178–192）、Alhamazani 等 2015（IEEE Transactions on Cloud Computing, 7, 48–61）以及 FogMon/Adaptive FogMon（Brogi 等 2019；Forti 等 2020）。
60. STATED 1 :: Wikipedia 将软件可观测性定义为"收集关于程序执行、模块内部状态以及组件之间通信的数据的能力"，其依据是 Fellows（1998）与 Cantrill（2006，ACM Queue 4(1):26–36，《Hidden in Plain Sight》）。
61. STATED 1 :: 软件可观测性被明确描述为借自控制论，在控制论中可观测性"衡量系统的状态能在多大程度上由其输出推断出来"。
62. STATED 1 :: "可观测性的目标之一就是最小化调试一个问题所需的先验知识量。"
63. STATED 1 :: "可观测性是站点可靠性工程的基础，因为它是服务中断分诊的第一步。"
64. STATED 1 :: 业界用数字缩写 o11y 来表示 observability（首尾字母之间有 11 个字母）。
65. STATED 1 :: Wikipedia 指出"可观测性的定义因厂商而异"，并整理了八种不同的厂商表述。
66. STATED 1 :: Google Cloud 的定义（pre-2022 的 DORA/DevOps 度量页面）为："可观测性是允许团队主动调试其系统的工具或技术解决方案，它建立在探索事先未定义的属性和模式之上。"
67. STATED 1 :: IBM Instana 的定义日期为 2021 年 10 月 15 日，强调对遥测数据"连同其运行所在的硬件与网络"进行"聚合、关联与分析"。
68. STATED 1 :: Dynatrace 的定义日期为 2021 年 10 月，点名"日志、指标与追踪"是测量系统当前状态所依据的数据。
69. STATED 1 :: New Relic 的定义日期为 2021 年 11 月 30 日，列举了"指标、事件、日志与追踪"四类（即 MELT）。
70. STATED 1 :: Honeycomb 的定义——"理解并解释你的系统可能进入的任何状态……而无需发布新代码"——出自 Majors、Fong-Jones 与 Miranda 合著的《Observability Engineering》（O'Reilly，2022）。
71. STATED 1 :: 反虚假对立的证据之一：Wikipedia 明确指出"可观测性与监控有时被互换使用"。
72. STATED 1 :: 反虚假对立的证据之二："'监控'被重新包装（re-branded）为可观测性，以便与新工具做出区分"——这种分裂部分源于商业定位。
73. STATED 1 :: 反虚假对立的证据之三（Google Cloud 表述）：系统是使用预定义的一组遥测数据来监控的，且"被监控的系统也可以是可观测的"——监控与可观测性是重叠而非对立关系。
74. STATED 1 :: Majors 等人（2022）指出：只有监控工具的团队依赖专家先验知识（seniority）排障，而有可观测性工具的团队依赖探索式分析（curiosity）。
75. STATED 2 :: "可观测性三大支柱"这一提法起源于 Cindy Sridharan 的《Distributed Systems Observability》（O'Reilly，2018）第 4 章，章名即为"The Three Pillars of Observability"，在早-2022 之前早已可得。
76. STATED 2 :: 可观测性"依赖于三种主要遥测数据类型：指标、日志与追踪"。
77. STATED 2 :: 指标（metric）被定义为某一时点的测量值（标量值）。
78. STATED 2 :: W3C《Trace Context》于 2021 年 11 月 23 日成为 W3C 推荐标准，在早-2022 之前就提供了标准化的分布式追踪上下文传播头部；Zipkin 的 b3-propagation 是更早的事实惯例。
