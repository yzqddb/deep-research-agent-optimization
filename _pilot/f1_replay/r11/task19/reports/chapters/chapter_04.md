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