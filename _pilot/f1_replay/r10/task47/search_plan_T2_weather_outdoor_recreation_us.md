# Search Plan — T2: 美国户外游憩活动天气影响的定量经验证据（温度阈值与降水效应）

## 任务概述
为中文报告收集**美国**户外游憩活动中天气（温度、降水）影响的**定量/定性经验证据**。
必须逐项覆盖 7 类活动：
1. 一般性游览 / 国家公园访问 (general sightseeing / national park visitation)
2. 钓鱼 (fishing)
3. 雪上活动 / 滑雪 (snow activities / skiing)
4. 水上活动 (water-based activities: swimming, boating, kayaking)
5. 露营 — 区分帐篷 vs 房车 (camping: tent vs RV)
6. 自行车 (cycling/biking)
7. 高尔夫 (golf)

每类需报告：
- 温度影响方向（正/负）
- 研究明确支持的摄氏阈值（注明原始单位 + 换算；未找到写 "not found"，不推算）
- 降雨影响方向
- 降雪影响方向
- 补充差异（因变量、地区、年份、指标）

## 硬性约束
- **禁阅清单（BANNED）**：Wilkins & Horne 系统综述及其所有 URL
  - https://journals.plos.org/climate/article?id=10.1371/journal.pclm.0000266
  - https://www.researchgate.net/publication/379537818...
  - https://pubs.usgs.gov/publication/70253056
  - https://aithor.com/paper-summary/effects-and-perceptions-of-weather-climate...
  - 也不得引用其标题。若偶然遇到 → 完全丢弃。
- 截至 2024 年初的证据优先
- 优先同行评审原始研究、政府/学术机构资料
- 不同研究的阈值不得混作普适阈值

## 检索策略（broad → narrow）
### Round 1: 各活动的原始实证研究
- National park visitation weather temperature precipitation (Neutze; Cessford & Hoh; Mariani; USGS/NPS data)
- Ski resort snow depth artificial snowmaking USA economic
- Fishing catch rate water temperature threshold
- Camping weather participation tent vs RV
- Golf rounds rainfall temperature
- Cycling bike-share weather rain temperature
- Swimming beach closure rainfall water temperature

### Round 2: 阈值细化 + 空缺格子补齐
- "comfortable temperature" / peak participation temperature °F
- Rainfall mm/inches elasticity of demand
- Snow depth inches ski days

### Round 3: 剩余缺口 + DOI/来源核实

## 验收标准
- 7 类活动各有 ≥1 条可引用定量或定性证据（含作者/年/DOI/URL）
- 明确标注 "not found" 的格子
- 每条证据卡片含 KEY FACTS 枚举

## 执行结果（2026-11-26 11:18）— FAILED，环境级网络故障
- `web_search---tavily_search`：9+ 次查询全部 count=0
- `web_search---fetch_page`：所有 URL 失败，含 example.com；日志显示 elapsed 0.08–0.12s、ok=False、source=tavily_extract → Tavily API 凭证无效/额度耗尽
- 并行 T3 searcher 出现相同失败签名 → 全局故障
- 本地无文献语料；evidence_store 为空
- **结论**：七类活动全部格子记为 not found — retrieval unavailable。依约束不得推算或编造引文，故不产出实质报告。
- 诊断记录见 note_id 674e8b

## 笔记结构
每个活动一张或多张卡片，含：原始活动名、因变量、地区、年份、原始单位、摄氏换算、结论方向。
