# 从监控到可观测性：分布式边缘与容器化微服务系统的概念、系统要求与解决方案对比（截至2022年初）

## Chapter 1: 监控与可观测性的根本区别 ✅

**Goals:**
- 给出监控与可观测性的权威定义（Google SRE、DORA、控制论起源）
- 阐明'被动预设阈值告警'与'主动探索未知问题'的本质差异
- 说明白盒/黑盒监控以及二者并非严格二分的行业共识

**Chapter structure:**
1. 定义的来源与含义
   - Google SRE Book 第6章对 monitoring 的官方定义及 dashboard/alert/root cause/node 等术语
   - 可观测性的控制论起源（匈牙利语观察者，Rudolf Kálmán）与软件领域借用
   - DORA 对 Monitoring 与 Observability 的形式化定义对比
   预期输出：连贯段落 + 定义对照表
2. 根本区别的展开
   - 监控回答'已知问题'（预定义指标/日志），可观测性支持对'未预先定义属性'的主动调试
   - 白盒 vs 黑盒监控；症状式告警理念
   - 行业共识：两个术语有时互换使用，并非严格二分
   预期输出：叙述性综合，引用厂商定义（Grafana/Honeycomb/IBM/Dynatrace/Google Cloud/New Relic）

**Related evidence:** 007e7c, 2a20df, c619e0, 51859e

## Chapter 2: 三大支柱与四大黄金指标 ✅

**Goals:**
- 完整解释 logs/metrics/traces 三大支柱的定义、类型与局限
- 交代'三大支柱'提法的出处（Sridharan 2018 Ch.4）与 tracing 的 Dapper 谱系
- 完整解释四大黄金指标 latency/traffic/errors/saturation 及 USE 方法
- 说明 OpenTelemetry 信号模型与跨信号关联机制

**Chapter structure:**
1. 三大支柱
   - 'Three Pillars of Observability' 提法起源于 Cindy Sridharan 2018 O'Reilly《Distributed Systems Observability》第4章
   - 各支柱逐一定义：结构化日志/事件、指标类型（counter/gauge/histogram/summary）、分布式追踪（span 数据模型、Dapper 2010 谱系）
   - Sridharan 的'必要而不充分'告诫
   预期输出：分小节叙述 + 支柱对照表
2. 四大黄金指标
   - latency/traffic/errors/saturation 的官方定义与子定义（尾延迟、成功vs可重试延迟、端到端测量、N+0 饱和告诫）
   - USE 方法（Utilization/Saturation/Errors）用于资源检查
   预期输出：四指标表格
3. 信号模型与关联
   - OpenTelemetry 将遥测定义为 signals（traces/metrics/logs + baggage/profiles），in-band/out-of-band 传播、context propagation、semantic conventions、W3C Trace Context
   预期输出：叙述性综合

**Related evidence:** 0a4a02, e4827c, 51859e, 55227a

## Chapter 3: 构建有效可观测性系统的关键要求 ✅

**Goals:**
- 总结功能要求：数据关联、拓扑映射、统一事实来源
- 总结系统特性要求：上下文关联、单一事实来源、未知-未知处理、基数/维度计算能力
- 给出 DORA 六项能力清单与 Dynatrace 技术要求的对照

**Chapter structure:**
1. 功能性要求
   - 跨源/跨层数据关联：DORA 'connect data from all sources in one place'
   - 拓扑映射：Dynatrace Smartscape 服务拓扑图；反对数据孤岛（siloed telemetry 'useless for root cause analysis'）
   - 实体关联的上下文遥测与统一数据集（Grail）作为单一事实来源
   预期输出：要求清单表
2. 系统特性要求
   - DORA 六项必备能力（含 unknown-unknowns 工具与跨服务交互追踪）
   - 实施要求：instrumentation、跨层关联、cardinality/dimensionality 计算、learning/improving、symptom-based alerting
   - 容器环境的自动插桩要求
   预期输出：叙述性综合 + 能力核对表
3. 要求到实践的映射
   - OpenTelemetry 的关联机制如何满足上述要求
   预期输出：简短衔接段

**Related evidence:** c619e0, 55227a, 51859e, 007e7c

## Chapter 4: 学术界与工业界解决方案对比 ✅

**Goals:**
- 产出符合用户列要求的对比大表（名称/范畴/多租户/多层/数据来源/开源）
- 覆盖学术方案 EMMCS、ZerOps4E、FMonE、SmartX MVF、CLAMBS 及工业方案 Prometheus、Jaeger、OpenTelemetry、ELK、Instana、Splunk、Dynatrace、Datadog
- 说明关键判定依据与争议（如 SmartX 开源性、ELK 许可证）

**Chapter structure:**
同原计划；在 4.2 末尾增加 arXiv:2206.07091 十系统枚举（含年份与开源标记：FMonE 2018 Yes; PyMon 2017 Yes; Prometheus 2018 Yes; Osmotic 2018 No; SCB 2019 No; Mobile 2018 No; Fogmon 2022 Yes; Switch 2018 Yes; TEEMon 2020 Yes; Rule Based 2019 No）。

**Related evidence:** 9ccd80, 2020d3, f3f4b5, 760d33, cde7f9, 193986, 63be76, 30694c, 561cc2, dfe5e3, f18be2, 33ef95, 2948ba, cfd810, 54a30b, 47e508, df204a, 794723, 724a6e, 4edebf, bf2607, b869cc, 7771f9
