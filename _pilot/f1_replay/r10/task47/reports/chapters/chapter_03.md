## 3. 七类活动关键影响因素覆盖矩阵

本章按用户要求的表格列结构逐项呈现覆盖状态。需要预先声明的是：下表中的 `not found` 一律表示"检索不可用，证据状态未知"，不得被解读为"相关研究不存在"[1]。

### 3.1 主覆盖矩阵

T2 卡片的 KEY FACTS 明确记载：七类活动（一般性游览/国家公园、钓鱼、雪上活动/滑雪、水上活动、露营帐篷与房车、自行车、高尔夫）的温度阈值与降水效应证据格子**全部为 not found**[1]。逐格展开如下：

| # | 活动类别 | 高温影响方向（促进/抑制） | 具体摄氏温度阈值 | 降雨影响（促进/抑制/不确定） | 降雪影响（促进/抑制/不确定） | 补充说明 | 证据状态 |
|---|---|---|---|---|---|---|---|
| 1 | 一般性游览 / 国家公园访问 | not found | not found | not found | not found | not found | retrieval unavailable[1] |
| 2 | 钓鱼 | not found | not found | not found | not found | not found | retrieval unavailable[1] |
| 3 | 雪上活动 / 滑雪 | not found | not found | not found | not found | not found | retrieval unavailable[1] |
| 4 | 水上活动（游泳、划船、皮划艇） | not found | not found | not found | not found | not found | retrieval unavailable[1] |
| 5a | 露营 — 帐篷 | not found | not found | not found | not found | not found | retrieval unavailable[1] |
| 5b | 露营 — 房车（RV） | not found | not found | not found | not found | 帐篷 vs 房车的形式敏感度差异：not found | retrieval unavailable[1] |
| 6 | 自行车 | not found | not found | not found | not found | not found | retrieval unavailable[1] |
| 7 | 高尔夫 | not found | not found | not found | not found | not found | retrieval unavailable[1] |

水上活动的范围界定沿用 T2 检索计划中的定义，即 swimming、boating、kayaking 三类；露营须区分 tent 与 RV 两种形式；自行车对应 cycling/biking；一般性游览对应 general sightseeing / national park visitation[1]。每类活动原计划需报告五个字段：温度影响方向（正/负）、研究明确支持的摄氏阈值（注明原始单位并给出换算）、降雨影响方向、降雪影响方向、以及包含因变量/地区/年份/指标的补充差异[1]。上述 8 行 × 5 列的全部交叉单元格均无值可填。

关于温度阈值列的特别说明：任务要求"未找到写 not found，不推算"，因此本表不含任何推测性的摄氏度数值，也不含华氏原始读数及摄氏换算标注——因为不存在可供换算的原始读数[1]。同时，任务提示中"不同研究阈值不可混作普适阈值""摄氏换算须注明原始单位"这两项纪律要求，在无实际文献的情况下无从落实[1]。

### 3.2 专项检索目标的落空情况

除逐活动矩阵外，T2 还设定了若干横向专项目标，其结果同样为空：

- **高温参与度下降 / 过热阈值的实证研究**：not found[1]。这直接对应用户提出的"是否存在一个过热的临界点"之问，本轮无法给出任何有来源支撑的回答。
- **降水量与形态影响的实证研究**（雨量 mm/inch、积雪深度 inch）：not found[1]。这对应"降雨与降雪对不同活动的影响有何差异"之问，同样无法回答。
- **帐篷露营者与房车露营者敏感度差异**的证据：not found[1]。
- **可引用的精确来源标题、作者、发表年、DOI 或非禁用 URL**：not found，零条[1]。

T3 侧的横向缺口与之互补：气候变化如何影响美国户外活动总体参与及季节长度、东北部冬季/滑雪季与秋叶游览与露营热风险的量化证据、西南部热/干旱/水位/水上活动/野火烟霾/露营步道的证据、极端降雨与洪水及区域差异——四类子问题**全部未回答**，原因均为无来源可用[2]。此外，"天气短期关联 vs 气候长期归因的区分"这一方法论要求因无来源可依而无法落实；"资料截止2024年初"的核验亦无法执行，因为没有取得任何带日期的文献，该约束在本轮既未被满足也未被违反（无引用产生）[1][2]。

### 3.3 原计划检索的证据类型（供重试对齐）

为使第3.1节的空缺具备可操作性，此处保留 T2 检索计划原本锁定的列举型数据来源与指标口径。这些是重试时应显式定位的对象，而非本轮已确认存在的结论：

| 活动类别 | 原定列举型来源 | 需保留的原始因变量单位 |
|---|---|---|
| 一般性游览 / 国家公园访问 | NPS 官方访问统计 | visits/day[1] |
| 雪上活动 / 滑雪 | Ski Area Management Information System 类雪场经营数据 | ski days、snow depth（inch）[1] |
| 自行车 | bike-share 出行日志 | trips[1] |
| 高尔夫 | 高尔夫回合数统计 | rounds[1] |
| 露营（帐篷/房车） | 露营地入住率 | occupancy rate（visits/trips）[1] |
| 钓鱼 | 垂钓参与调查与渔获率研究 | catch rate、trips[1] |
| 水上活动 | 海滩关闭记录与水域使用统计 | closures、trips[1] |

温度类指标须保留 °F 原始读数以便正确的摄氏换算标注，降水类指标须保留 inch 与 mm 两种量纲[1]。Round 1 定位为各活动的原始实证研究（涉及 Neutze、Cessford & Hoh、Mariani 等研究者线索以及 USGS/NPS 数据），Round 2 做阈值细化与空缺格子补齐（如 "comfortable temperature"、peak participation temperature °F、rainfall mm/inches elasticity of demand、snow depth inches ski days），Round 3 做剩余缺口补齐与 DOI/来源核实[1]。必须强调：上述人名与查询词组仅为本轮**已设计但未能执行**的检索目标记录，不构成任何已核实的文献存在断言——由于所有网络调用均失败，这些线索本身未经证实，重试时须重新验证。
