# 现代分布式系统的可观测性：核心概念、系统要求与解决方案对比（截至2022年初）

## Chapter 1: 监控与可观测性的根本区别 ✅

**Goals:**
- 给出监控与可观测性各自的定义与出处
- 阐明"已知未知"与"未知未知"的核心区分
- 说明两者并非严格二分、常被混用的实际情况
- 梳理各厂商（Splunk、Dynatrace、IBM、Grafana、Honeycomb、Google Cloud、New Relic）在2021年前后的定义口径

**Chapter structure:**
1. 传统监控的定义（Google SRE 第6章）
   - 监控是持续观察一组预定义指标/输出的活动
   - 白盒监控与黑盒监控的官方定义
   - 仪表盘、告警、根因分析、节点等配套术语定义
2. 可观测性的定义与控制论渊源
   - 源自控制论：由系统外部输出推断其内部状态的程度
   - Splunk/Dynatrace/IBM/New Relic/Grafana/Honeycomb 等的公开定义（含时间）
   - 强调"调试未预先定义的属性"、探索式查询
3. 关键区别：已知未知 vs 未知未知
   - 监控回答"我们知道要问的问题"，可观测性回答"我们尚未预料到的问题"
   - DORA 对两者的正式界定
4. 非严格二分
   - "三个支柱"提法起源于 Cindy Sridharan 2018 年 O'Reilly 著作第4章
   - 实践中两词常互换使用；可观测性通常建立在监控之上

**Related evidence:** 007e7c, 2a20df, 51859e, 55227a, e4827c, c619e0

## Chapter 2: 三大支柱与四大黄金信号 ✅

**Goals:**
- 准确定义指标、日志、分布式追踪三大支柱及其数据形态
- 说明 OpenTelemetry 的信号（signals）模型与带内/带外关联机制
- 完整给出 Google 四大黄金信号（延迟、流量、错误、饱和度）的定义与细分
- 补充 Blackbox/Whitebox 探测与合成监控等相关概念

**Chapter structure:**
1. 指标（Metrics）
   - 时序聚合数值、命名度量+时间戳+值+键值标签的数据模型
   - 计数器/仪表/直方图与摘要等类型（以证据为准）
2. 日志（Logs）
   - 时间戳事件记录；结构化日志与非结构化日志
   - 日志作为最古老也最灵活的信号
3. 分布式追踪（Traces）
   - Span 数据模型（操作名、起止时间、父子关系、标签、事件、链接）
   - Trace/SpanContext 与上下文传播；Dapper 的奠基作用
4. OpenTelemetry 信号模型
   - traces/metrics/logs（以及 baggage、profiles 等扩展信号）
   - 带内（in-band）与带外（out-of-band）关联
5. 四大黄金信号
   - 延迟 Latency：请求耗时，需区分成功与失败请求的延迟
   - 流量 Traffic：系统承受的需求量（如每秒查询数、入站带宽）
   - 错误 Errors：失败率与错误类型（显式与隐式）
   - 饱和度 Saturation：资源最紧张部分的余量与预测性指标
   - Google SRE 建议先聚焦这四个信号再逐步细化
6. 支柱与黄金信号的落地关系

**Related evidence:** 51859e, 007e7c, 2a20df, cfd810, 47e508, 54a30b, df204a

## Chapter 3: 构建有效可观测性系统的关键要求 ✅

**Goals:**
- 总结功能层面要求：多信号采集、数据关联、拓扑/依赖映射、上下文富化、统一事实来源、查询与告警
- 总结系统层面特性：可扩展性、低开销、自动化发现、跨层覆盖、多租户与权限、成本与采样策略
- 结合工业平台实践（Dynatrace Smartscape/Grail、Datadog、Splunk、Instana）说明这些要求如何被满足

**Chapter structure:**
1. 多信号覆盖与统一采集
   - 单一 instrumentation 标准产出三类信号（OpenTelemetry）
   - 避免为每类信号单独接入 SDK
2. 数据关联能力
   - 通过 trace ID / span ID / 资源属性把日志-指标-追踪串起来
   - 带内与带外关联的取舍
3. 拓扑映射与依赖发现
   - 自动服务发现与依赖图（Dynatrace Smartscape 等）
   - 边缘/容器环境中拓扑动态变化带来的额外要求
4. 关联上下文与单一事实来源
   - 统一数据模型（Dynatrace Grail）、规范化与语义约定
   - 避免数据孤岛
5. 基本系统特性
   - 水平扩展、高可用、存储与查询性能
   - 低侵入性与运行时开销
   - 采样与数据量/成本控制
   - 多租户隔离与 RBAC
   - 告警与异常检测（AIOps）
6. 面向边缘与容器微服务的特殊约束
   - 资源受限节点、高频指标采集（ZerOps4E/FMonE/CLAMBS 的做法）
   - 拉取与推送模式、网络不稳定

**Related evidence:** 55227a, e4827c, c619e0, 51859e, 007e7c, 47e508, f3f4b5, 193986, 33ef95, 7771f9, 794723, bf2607, 4edebf, b869cc, 724a6e

## Chapter 4: 学术界监控/可观测性方案 ✅

**Goals:**
- 逐一核实 EMMCS、ZerOps4E、FMonE、SmartX MVF、CLAMBS 五个学术方案的原名、范畴、数据来源、多租户、多层监控与开源状态
- 澄清 SmartX MVF 开源状态的矛盾结论
- 补充其他有代表性的雾/边缘监控学术系统

**Chapter structure:**
1. EMMCS
   - IJACSA 2019 提出的边缘/多云监控框架；MP 与 MMS 微服务构成；SNMP 指标采集
   - 全文核验：无租户相关表述；多层监控仅在相关工作中被提及；截至2022年初未见公开代码
2. ZerOps4E
   - arXiv:2102.09001（Bermbach 等，2021-02-16）面向异构边缘基础设施的 AIOps/自愈监控平台
   - 基于 Bitflow 流处理框架与 Kubernetes；bitflow-collector 经 libvirt 与 /proc 采集高频资源指标
   - 论文中零次提及租户/多层监控；仅其 Bitflow 依赖开源
3. FMonE
   - 边缘计算性能监控框架的定位与数据来源
4. SmartX MVF
   - NetSoft 2017 提出的多云测试床可视化框架；按租户标签归因遥测
   - 一方 GitHub 仓库（Visibility-SmartX-MultiView、OpenStack-MultiView）公开但无 LICENSE 文件
5. CLAMBS
   - 云应用监控与基准测试框架；层级覆盖与指标类型
6. 其他雾/边缘监控系统枚举
   - PyMon、Prometheus Stack、Osmotic、SCB、Mobile/Sensu、FogMon、Switch、TEEMon、Rule Based 等
7. 学术方案的共性局限

**Related evidence:** 9ccd80, f3f4b5, cde7f9, 0a4a02, 193986, 33ef95, 63be76, 30694c, 561cc2, dfe5e3, f18be2, 2948ba, 2020d3

## Chapter 5: 工业界开源与商业解决方案 ✅

**Goals:**
- 分别刻画 Prometheus、Jaeger、OpenTelemetry、ELK/Elastic Stack 四个开源方案的定位、信号覆盖、多租户与许可
- 分别刻画 Instana、Splunk、Dynatrace、Datadog 四个商业平台的同类属性
- 说明 2021—2022 年的许可变化（Elastic SSPL、Datadog Agent BSL）

**Chapter structure:**
1. 开源阵营
   - Prometheus：CNCF、Apache 2.0、仅指标、TSDB+PromQL+Alertmanager；多租户需 Cortex/Thanos/prom-label-proxy
   - Jaeger：CNCF 毕业项目、Apache 2.0、仅追踪、Uber 起源；设计上单租户
   - OpenTelemetry：CNCF、Apache 2.0、APIs/SDKs/OTLP/Collector；只生产与收集不做存储，故多租户不适用
   - ELK/Elastic Stack：Elasticsearch+Logstash+Kibana；日志/指标/追踪/APM；Kibana Spaces + ES RBAC；2021-01 v7.11 起改为 Elastic License/SSPL，非 OSI 开源
2. 商业阵营
   - IBM Instana Observability：专有 SaaS 全栈 APM；自动发现、零采样追踪、1 秒指标；RBAC/组织范围
   - Splunk Enterprise/Cloud（Observability Cloud、ITSI）：以日志为中心的统一平台；SPL 与索引器；多租户依部署版本而定
   - Dynatrace：OneAgent 自动发现、Davis AIOps、Smartscape 拓扑、Grail 统一数据模型；MELT 四类信号
   - Datadog：SaaS 集成平台；Agent 于 2021 年改 BSL 许可；原生父子组织 + RBAC/标签
3. 开源与商业在可观测性要求上的取舍

**Related evidence:** cfd810, 54a30b, 47e508, df204a, 724a6e, 4edebf, b869cc, 7771f9, 794723, bf2607

## Chapter 6: 解决方案综合对比表 ✅

**Goals:**
- 产出用户要求的六列对比表，覆盖全部指定具名方案
- 逐行说明判定依据与不确定性
- 给出选型解读

**Chapter structure:**
1. 主对比表（解决方案名称 / 工作范畴 / 多租户支持 / 多层监控支持 / 数据来源 / 是否开源）
   - 学术：EMMCS、ZerOps4E、FMonE、SmartX MVF、CLAMBS
   - 开源工业：Prometheus、Jaeger、OpenTelemetry、ELK Stack
   - 商业：Instana、Splunk、Dynatrace、Datadog
2. 判定口径与方法学说明
   - 工作范畴指文档化的目标环境，不等于所有部署都覆盖全部层级
   - 多租户指平台级租户隔离或归因，标签归因不等于隔离
   - 多层监控指明确宣称监控多个架构层级
   - 数据来源指原生处理的信号类型，不含仅靠集成获得的数据
   - 开源状态锚定 2022 年初
3. 表格要点解读
   - 学术原型普遍缺少多租户与多层监控的明确支持
   - 单一信号工具与一体化平台的分野
   - 商业平台在多租户与全信号覆盖上更完整
4. 证据缺口与待核实项

**Related evidence:** 9ccd80, cde7f9, 193986, f18be2, 33ef95, cfd810, 54a30b, 47e508, df204a, 724a6e, 4edebf, b869cc, 7771f9, 794723, bf2607, 2948ba, 63be76
