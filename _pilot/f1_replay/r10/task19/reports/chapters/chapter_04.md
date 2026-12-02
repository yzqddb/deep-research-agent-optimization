## 4. 学术界提出的监控与可观测性方案

本章逐一核验用户指定的五个学术方案：EMMCS、ZerOps4E、FMonE、SmartX MVF 与 CLAMBS。所有判定均以原始论文全文或独立枚举性综述为依据，并明确区分"文档中未提及"与"确认不支持"。特别需要说明的是，本领域的部分二手资料来自一篇被本次研究明令排除的综述论文（Usman, Ferlin, Brunstrom, Taheri 所著 *A Survey on Observability of Distributed Edge & Container-Based Microservices* 及其 IEEE / QUB / DOI 链接），本报告未访问、未引用该文献；对 FMonE 与 CLAMBS 的能力判定改用独立的枚举性来源 arXiv:2206.07091v2《Monitoring Fog Computing: a Review, Taxonomy and Open Challenges》（Bermbach 等，2022-06-14）加以佐证[1][2]。

### 4.1 EMMCS：面向多云环境的边缘 SNMP 监控框架

EMMCS 的全称出自其原始论文标题 *"An Edge Monitoring Framework for Multi-Cloud Environments using SNMP"*，作者为 Khoudali、Benzidane 与 Sekkaki（Hassan II University, Casablanca），发表于 IJACSA 第 10 卷第 1 期（2019 年），页码 619–629，DOI 为 10.14569/IJACSA.2019.0100178，并提供开放获取 PDF[3][4]。

**工作范畴。** EMMCS 面向多云环境（AWS 与 Azure 两家云服务商，原生支持 OpenStack 编排器），并把监控功能下沉到边缘位置，以降低相对于集中式服务器的延迟与带宽消耗[3]。

**架构。** 它由两类组件构成：部署在每个云边界、负责边缘侧处理的 MP（Management Proxy），以及可以位于中心、本地或云上的 MMS（Monitoring Management Service）；MMS 内部包含 SUM、AIM 与 DP 三个服务，每个微服务对外暴露 RESTful API，配套脚本包括 mms-mgmt-cli.py 与 test-mass-schedule.py，实现基于 PyPy 与 Falcon[3]。

**数据来源。** 每台虚拟机上运行 SNMP agent，通过 OID 采集资源状态指标与 QoS 统计，因此 EMMCS 是纯指标/QoS 方案，不含日志也不含追踪[3]。

**多租户与多层监控。** 对论文全文的检索显示，其中出现"tenant/tenancy"的次数为零，故多租户判定为不适用/未见证据；"layer/cross-layer"一词仅出现在相关工作的讨论中（针对 Zeginis 2013 与 CLAMS 两项工作），并非 EMMCS 自身的主张——EMMCS 贡献的是边缘侧 SNMP 虚拟机/QoS 监控，而非显式的 IaaS/PaaS/SaaS 分层模型，故多层监控判定为未确立/未见证据[3]。

**开源状态。** 截至 2022 年初，未找到任何公开代码发布、仓库或许可证，该项目属于研究原型[3]。

### 4.2 ZerOps4E：面向边缘的 AIOps 与自愈监控平台

ZerOps4E 的名称由其原创者原样书写，在文中被表述为"AIOPs platform ZerOps4E"与"framework ZerOps4E"，来源并未给出该缩写的展开形式[5]。该工作的第一方描述见 arXiv:2102.09001《Towards AIOps in Edge Computing Environments》；关于作者与发表场所，两份核验材料存在著录差异，本报告如实并列说明：一份记为 Bermbach、Wacker、Herbert（Brandenburg University of Technology Cottbus-Senftenberg，v1 提交于 2021-02-16），另一份经全文核验记为 Soeren Becker、Florian Schmidt、Anton Gulenko、Alexander Acker 与 Odej Kao（TU Berlin 的 Complex and Distributed IT-Systems 课题组），canonical 发表场所为 2020 IEEE International Conference on Big Data（2020-12-10，pp. 3470–3475），arXiv:2102.09001v1 [cs.DC] 发布于 2021-02-12[5][6]。两处技术判定完全一致，分歧仅在署名与日期细节，不影响能力结论。

**工作范畴。** ZerOps4E 面向异构、分布式边缘与雾计算环境的 AIOps／自愈监控；它可以直接部署在至少能运行一个 Docker 容器的边缘设备上（例如 Raspberry Pi），并以 Kubernetes 作为底层基础设施[5]。

**架构与数据来源。** 平台建立在 Bitflow 就地流处理框架之上；bitflow-collector 通过 libvirt 采集虚拟机的资源指标、通过解析 /proc 采集物理服务器指标，每个样本包含 28 个监控指标，属于纯指标方案，论文中未出现日志与追踪[5][6]。论文评估了 100 ms、500 ms 与 1 s 三种监控频率，collector 在 500 ms 频率下的 CPU 开销为 2%–3%，内存开销低于 2%；异常检测算法在 Bitflow 内以 Java 实现并在 Docker/cgroup 受限条件下评估了 ARIMA、BIRCH 与 LSTM；测试设备为一台 8 vCPU 的商品服务器、Raspberry Pi 3B 与 Raspberry Pi 4B，运行 Raspbian Linux[5]。论文还引用了 AdepoS（其参考文献[4]）与 IFTM（无监督异常检测用于虚拟化网络功能服务）等相关工作；值得注意的是，Sensu、Prometheus 与 Grafana 在该论文中并未被提及，Amazon AWS 与 Grid5000 亦未被提及[5]。

**多租户与多层监控。** 对 arXiv:2102.09001 全文的扫描发现"tenant"/"tenancy"出现零次，因此多租户为未报告；"multi-layer"同样出现零次，唯一一次"layer"指的是第三方工作（参考文献[8]）中的"fog layer"，因此 ZerOps4E 没有显式的多层监控主张——它把自身描述为设备/主机层面的"资源监控"[6]。若按主机、虚拟机与容器三类信号来源宽泛解读，可以得到部分覆盖，但这是推导结论而非文档化的特性[6]。

**开源状态。** 论文本身未对 ZerOps4E 整体作出开源声明；文中出现的 GitHub 链接只有 github.com/bitflow-stream/go-bitflow-collector、github.com/bitflow-stream/ 与 github.com/bitflow-stream/bitflow-k8s-operator，全部属于第三方 Bitflow 生态项目而非 ZerOps4E 的发布；论文中没有代码可用性、制品或可复现性声明，Semantic Scholar、CatalyzeX 与 The Journal Club 的记录也均未关联代码，且针对"ZerOps4E"的 GitHub 仓库搜索无匹配结果。因此截至 2022 年初，ZerOps4E 不存在专属的公开代码库，仅其依赖项是开源的[5][6]。

### 4.3 FMonE：边缘侧的灵活监控方案

FMonE 的确切名称与展开为 *"FMonE: A Flexible Monitoring Solution at the Edge"*，作者 Brandón、Pérez、Montes 与 Sanchez，2018 年发表于 Wireless Communications and Mobile Computing（vol. 2018）[7][2]。

**工作范畴与设计。** FMonE 面向雾/边缘计算监控，构建在 Marathon 容器编排器之上（其他满足要求的容器方案亦可采用），目的兼具性能监控与支持容错[7]。其拓扑同时支持集中式与分层式，采集频率为周期性，通信模型同时支持 pull 与 push，并实现了监控数据的过滤功能[7]。它作为一个独立的监控框架提供，最终用户直接创建监控工作流；由于不具备自适应性，因而未能完全满足雾编排场景的需求[7]。该方案轻量且跨平台，在 Grid5000 测试床（Balouek 等，2012）上以 78 台虚拟机进行评估，证明其可扩展且资源开销低[7]。

**多层监控。** FMonE 明确声称"prepared to monitor infrastructure, platform and service layers"，即覆盖基础设施层、平台层与服务层，判定为支持；该判定的口径来自 Bermbach 等的雾监控分类法（Table 1）中的层级覆盖维度[7][2]。

**数据来源。** 仅指标，不含日志与追踪；这一点得到综述结论的支持——在其考察的十个方案中没有一个采集追踪，只有一个采集日志，而那个不是 FMonE[7][2]。

**多租户。** 在任何已定位来源中都未提及租户，判定为不适用/未见证据；租户本身也不是该分类法的维度之一[7]。

**开源状态。** 判定为是。GitHub 仓库 https://github.com/Brandonage/execo-utilities-g5k（2018 年被引用，2022 年 6 月访问）提供了实现，且 arXiv:2206.07091 的 Table 2 将 FMonE（年份 2018）的 Open-source 标记为 Yes[7][2]。同一表格列出的优点是模块化、灵活的架构与真实测试床，缺点是不具自适应性与绑定 Marathon[7]。

### 4.4 SmartX MVF：多云测试床的多视图可视化框架

SmartX MVF 全称为"SmartX Multi-View Visibility Framework"，来自 GIST 的 JongWon Kim 课题组（作者含 Usman、Rathore、Kim），首次发表于 IEEE NetSoft 2017，后续期刊版本包括 MDPI Applied Sciences 2019（9(10):2045）与 Wiley ETT 2022[8][9]。

**工作范畴。** 它是一个面向 SDN 使能的多站点云与云原生边缘盒子的多层可视化／统一监控框架[8]。

**多层监控。** 判定为支持：其 README 列出 resource、slice、flow、workload 四层，v2 版本支持 Overlay 基础的 Underlay Resource-layer、Physical Resource-layer、Virtual Resource-layer 与 Flow-layer[10]。

**数据来源。** 指标加上报文/流量（packet/flow）遥测[8]。

**多租户。** 需要注意关键限定：SmartX MVF 只是按租户标签对遥测进行归因（tenant-attributed tagging），这属于归属而非隔离，不应等同于平台级多租户能力[8]。

**开源状态与矛盾澄清。** 早期核验卡片曾得出"未找到 SmartX MVF 的公开 GitHub 仓库，因此截至 2022 年初未被确立为独立发布的开源代码库"的结论，该结论已被后续一手证据推翻[8]。实际情况是：一方公开仓库 SmartX-Team/Visibility-SmartX-MultiView 创建于 2017-12-29，最后一次推送为 2018-10-17，共 121 次提交，visibility 为 public，因此在 2022 年初代码是公开可得的，但没有 LICENSE 文件（GitHub license=null）[11]；此外还有 K-OpenNet/OpenStack-MultiView 上游仓库（创建于 2016-02-16，推送持续到 2022-10-05）与 SmartX-Team/OpenStack-MultiView 分支（创建于 2020-09-14），二者自我描述为"Open-source visibility software ... over Multi-site SDN-Cloud Playgrounds"，同样未检测到许可证文件[12][10]。更直接的佐证是 2017 年 NetSoft 原始论文摘要的原话："所提出的开源框架旨在简化用于采集、验证、集成、存储、暂存和可视化的可见性工作流"——作者自己称其为 open-source framework；MDPI 2019 版本亦引用了托管在 Git 上的原型与开源技术栈（psd3/D3.js、Kibana、REST API）[9][10]。综合判定：截至 2022 年初 SmartX MVF 源码公开且自称开源，但缺少正式 OSI 许可证，属于"公开源码但未获正式开源许可"的状态。

### 4.5 CLAMBS：跨层多云应用监控与基准测试

CLAMBS 的期刊版全称是 *"Cross-Layer Multi-Cloud Application Monitoring and Benchmarking as-a-Service"*（Alhamazani 等），其会议前身为 *"CLAMS: Cross-Layer Multi-Cloud Application Monitoring-as-a-Service Framework"*，发表于 IEEE SCC 2014（DOI 10.1109/SCC.2014.45，pp. 283–290）；期刊版载于 IEEE Transactions on Cloud Computing（2015 年，vol. 7, pp. 48–61），对应 arXiv:1502.00206（2015-02-01 提交，v2 于 2015-04-29）[13][14]。

**工作范畴。** 面向多云（Amazon EC2/AWS 与 Microsoft Azure）的跨层 IaaS/PaaS/SaaS 应用 QoS 监控与基准测试；它明确不是一个边缘/微服务原生系统——Souza 等（2018）指出 CLAMBS"缺乏在边缘监控微服务的能力"[13]。

**多层监控。** 判定为支持，且是其定义性能力：它监控并基准测试分布在多个云层级与多个云服务商中的单个应用组件（数据库、Web 服务器），提出了按云服务层级列出 QoS 参数的多层监控模型，论文中 Table 1 的标题即为"Monitoring across different layers"[13]。

**数据来源。** 仅指标/QoS 数值，通过 SNMP、SIGAR、HTTP 与自定义 API 获取并存入 MySQL；不含日志与追踪。文档中记录了自定义 SNMP OID：进程（tomcat）CPU 为 .1.3.6.1.9.1.1.0.0，进程内存为 .1.3.6.1.9.1.1.0.1[13]。

**基准测试与架构。** 基准测试指标包括 Network Latency、Network Bandwidth、Network download speed 与 Network upload speed；负载由 JMeter（HTTP 与 SQL sampler）生成，测试文件大小为 50 MB、100 MB 与 200 MB[13]。体系结构为 Manager + Monitoring agent + Benchmarking agent，采用拉取/轮询的概念验证实现并通过广播完成 agent 发现，agent 与 manager 之间用 RESTful Web services 加 SNMP 通信，agent 上运行 Apache Tomcat（HTTP 端口 80），可选支持分层的 sub-manager/super-manager，对外通过 RESTful API 暴露数据[13]。测试床地理分布为：manager 在悉尼，agent 在美国弗吉尼亚与新加坡；Azure 虚拟机规格为 768 MB 内存、1 GHz 共享 vCPU、64 位 Windows 客户机，使用 EBS/XDrive 持久化[13]。

**多租户与开源状态。** 两篇论文中均无 tenant/multi-tenancy 表述，判定为未涉及；与之相近的主张是云服务商无关性/异构支持[13]。截至 2022 年初未找到任何仓库或许可证声明，仅为概念验证/原型，判定为"未被确立为开源"[13]。

### 4.6 其他有代表性的雾/边缘监控学术方案

为保证对比不止于五个指定名称，此处补充独立枚举来源 arXiv:2206.07091v2 所收录的其余雾/边缘监控系统。该综述列出了十个方案，附带年份、开源标记与层级覆盖信息，完整名单为：FMonE、PyMon、Prometheus Stack、Osmotic（Osmotic Monitoring）、SCB（Support and Confidence Based Monitoring）、Monitoring for Fog and Mobile Cloud（Mobile/Sensu）、FogMon、Switch、TEEMon 与 Rule Based[1][2]。其中 Osmotic Monitoring 以 CLAMBS 为基础[1][13]。该综述还提到相关工作中出现的组件与技术栈，包括 OpenMetrics、StatsD、Cassandra、Docker、Kubernetes、IoTDeviceMonitor、Sensu、Graphite 与 Grafana，以及所引用的其他分类学研究（Abderrahim 等 2017、Taherizadeh 等 2018a、Abreha 等 2021、Ward & Barker 2014、Syed 等 2017、Aceto 等 2013、da Rosa Righi 等 2019）[1]。

### 4.7 学术方案的共性局限

横向比较上述方案，可以提炼出四条一致的规律。第一，遥测类型高度单一：五个指定方案全部只处理指标类数据（EMMCS 的 SNMP/QoS、ZerOps4E 的资源指标、FMonE 的周期指标、SmartX MVF 的指标加报文/流量、CLAMBS 的 SNMP/SIGAR QoS），没有任何一个原生处理分布式追踪；综述层面的结论同样是"十个方案中没有一个采集追踪，只有一个采集日志"[1][2]。第二，多租户几乎不被考虑：EMMCS、ZerOps4E、FMonE 与 CLAMBS 的文本中完全没有租户相关表述，只有 SmartX MVF 具备租户标签归因，而那是归属而非隔离[3][6][7][13][8]。第三，多层监控是少数派：只有 FMonE（基础设施/平台/服务三层）与 CLAMBS（跨层 IaaS/PaaS/SaaS 模型）以及 SmartX MVF（resource/slice/flow/workload 四层）作出了显式主张，EMMCS 与 ZerOps4E 均未主张[7][13][10][3][6]。第四，工程可持续性弱：除 FMonE 与 SmartX MVF 外，EMMCS、ZerOps4E 与 CLAMBS 均未留下可获得的代码库；这些方案自身也承认处于早期阶段（如 EMMCS 自述为 early-stage）[3][6][13][11]。

这些局限恰好对应第 3 章所列的功能要求缺口——尤其是跨信号关联、拓扑自动映射与统一事实来源三项。换言之，截至 2022 年初，学术界的边缘/雾监控原型主要解决"在资源受限节点上低成本地采到指标"，而工业界平台主要解决"把多信号关联起来并可探索"，两者之间的空白正是后来边缘可观测性研究的出发点。