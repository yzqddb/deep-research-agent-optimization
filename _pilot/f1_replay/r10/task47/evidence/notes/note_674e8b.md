# T2 检索中断：web_search 工具全量失效（诊断记录，非研究证据）

## Metadata
- **Note ID**: `674e8b`
- **Task ID**: `T2`
- **Tags**: `infrastructure-failure`, `diagnostic`, `no-evidence`, `tavily-outage`, `T2`
- **Quality Score**: 0/100
- **Created**: 2026-11-26T11:18:46

## Content
## Content

**本卡片不是研究证据，而是任务执行失败的诊断记录，用于审计与复现。**

### 故障现象
在执行 T2（美国户外游憩活动天气影响的定量经验证据）检索时，`web_search` MCP server 提供的全部工具均无法返回任何内容：

1. `web_search---tavily_search`：对任意查询一律返回 `{"status":"ok","count":0,"results":[],"message":"No search results found."}`。已尝试的查询形态包括：
   - "national park visitation weather temperature precipitation empirical study elasticity degree days"（search_depth=advanced）
   - "ski resort visits snow depth inches economic model artificial snowmaking United States temperature threshold"（search_depth=advanced）
   - "weather effects on national park visitation demand tourism climate US"（search_depth=basic）
   - "effects of weather on outdoor recreation participation temperature rainfall study"（search_depth=basic）
   - "golf rounds rainfall temperature econometric analysis United States"（search_depth=ultra-fast）
   - "weather and outdoor recreation demand"、"outdoor recreation weather climate United States"、"skiing weather demand"（topic=general）
   → 共 9 次以上调用，全部 count=0。

2. `web_search---fetch_page`：对任意 URL 一律返回 `fetch_success:false`、空 content、空 fetch_error。关键判据：连 https://example.com 这类极简页面也失败。

### 根因判定
`ms_agent.log` 显示每次 fetch 均在约 0.08–0.12 秒内返回 `ok=False source=tavily_extract`：
```
[web_search] fetch done url=https://example.com elapsed=?s ok=False source=tavily_extract
[web_search] fetch done url=https://en.wikipedia.org/wiki/Effects_of_climate_change_on_tourism elapsed=0.10s ok=False source=tavily_extract
[web_search] fetch done url=https://nca2018.globalchange.gov/chapter-22/ elapsed=0.12s ok=False source=tavily_extract
[web_search] fetch done url=https://www.usgs.gov/climate-change elapsed=0.11s ok=False source=tavily_extract
```
亚十分之一秒的失败说明请求未真正到达目标站点，而是在 Tavily API 鉴权/额度阶段被拒。日志中 `Replacing tavily_api_key with extra value.` 与 `Initialized search engine: tavily` 表明配置已加载但密钥无效或额度耗尽。因此这是**凭证/服务层面故障**，而非查询构造问题。

### 影响范围（非孤立事件）
同一 run 内并行的另一个 searcher 子代理（task T3，session id `...-searcher_tool-0e54cc69`）记录了完全相同的失败签名，包括对 nca2018.globalchange.gov 与 usgs.gov 的抓取失败。证明为环境级全局故障。

### 本地替代语料核查（均为空）
- `file_system---glob **/*.pdf|txt|csv|json|md|bib` 于工作目录：仅找到框架自身文件（plan.json、plan.md、checklist.yaml、ms_agent.log、两份 search_plan_*.md），无任何研究文献语料。
- `<HOST_WORKSPACE>`：返回 "Not a directory"，不存在。
- `<HOME>/.ms_agent` 下 `**/*.md` 与 `**/*evidence*`：0 个文件。
- 项目 transcript 目录仅含 4 组 session_*.jsonl（框架逐字对话记录，按协议不得作为研究发现引用）。
- `evidence_store---load_index` / `list_notes` / `search_notes("recreation")`：total_notes=0，共享证据库为空，无其他 agent 已收集的证据可复用。

### 结论
在无网络访问、无本地文献语料、无既有证据的情况下，**不可能在不 hallucinate 的前提下产出带精确作者、年份、DOI 与温度阈值的定量证据**。依据任务的硬性约束（"不得主观推测"、"未找到则写 not found，不推算"、"绝不编造引文"），本次运行判定为 failed，且七类活动的全部证据格子一律记为 **not found — retrieval unavailable**。

## KEY FACTS
- web_search---tavily_search 在 9 次以上不同查询下全部返回 count=0，无任何结果。
- web_search---fetch_page 对所有 URL 返回 fetch_success:false，包括 https://example.com。
- ms_agent.log 显示 fetch 失败耗时仅 0.08–0.12 秒，source=tavily_extract，ok=False。
- 根因为 Tavily API 密钥无效或额度耗尽，属环境级凭证故障，非查询构造问题。
- 并行运行的 T3 searcher 子代理出现相同失败签名，证实为全局故障。
- 工作目录内无任何 PDF/txt/csv/bib 研究语料，仅有框架配置文件。
- <HOST_WORKSPACE>/ms-agent/ms_agent_eval/dr_bench/results/runs_r7 不存在（Not a directory）。
- <HOME>/.ms_agent 下无 *.md 也无 *evidence* 文件。
- evidence_store 共享库 total_notes=0，无可复用的他人证据。
- 七类活动（一般性游览/国家公园、钓鱼、雪上活动/滑雪、水上活动、露营帐篷与房车、自行车、高尔夫）的温度阈值与降水效应证据格子全部为 not found。
- 禁阅清单（Wilkins & Horne 综述及其 4 个 URL）在本轮未被接触，因所有网络调用均失败。

## Contradicting Evidence
无。本卡片不构成任何关于天气与户外游憩关系的实质性主张。

## Summary
T2 检索任务因 web_search 工具（Tavily search 与 extract）全量失效而无法获取任何外部证据；本卡片记录完整诊断过程与本地替代语料核查结果，七类活动的证据格子一律记为 not found。
