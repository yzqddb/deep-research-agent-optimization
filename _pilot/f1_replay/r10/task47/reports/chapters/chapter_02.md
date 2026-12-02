## 2. 证据基础设施故障的诊断认定

本章以日志级证据说明外部信息获取通道为何完全失效。这一认定直接决定了本报告的可信边界：只有在故障性质被明确证实之后，"所有格子为 not found"才是一个可审计的结论，而不是一次未完成的检索。

### 2.1 搜索通道全面返回空结果

在执行 T2（美国户外游憩活动天气影响的定量经验证据）期间，`web_search---tavily_search` 对任意查询一律返回 `{"status":"ok","count":0,"results":[],"message":"No search results found."}`[1]。该工具在 T2 中被调用 **9 次以上**，覆盖三种 `search_depth` 取值（advanced、basic、ultra-fast）、`topic=general`、`num_results` 3–8 等参数组合，查询词从宽泛到高度具体不等，全部返回 count=0[1]。已尝试的具体查询形态包括："national park visitation weather temperature precipitation empirical study elasticity degree days"（advanced）、"ski resort visits snow depth inches economic model artificial snowmaking United States temperature threshold"（advanced）、"weather effects on national park visitation demand tourism climate US"（basic）、"effects of weather on outdoor recreation participation temperature rainfall study"（basic）、"golf rounds rainfall temperature econometric analysis United States"（ultra-fast），以及 "weather and outdoor recreation demand"、"outdoor recreation weather climate United States"、"skiing weather demand"（topic=general）[1]。

T3 的运行窗口为 2026-11-26 的 11:17 至 11:19 UTC，在此期间两个可用的 `web_search` 工具均无功能，Task T3 因此无法执行[2]。T3 共发起 8 次搜索调用，同样全部返回 count 0 与 "No search results found."，且覆盖了 basic/advanced/ultra-fast 三种深度、general/news 两种 topic、`include_answer` 的多种取值以及 `fetch_content=false` 的组合[2]。关键在于对照组同样失败：**"NASA climate change" 这类必然有海量结果的通用查询亦返回 0**，另一条对照查询为 "climate change recreation"[2]。这排除了查询式构造不佳的可能。值得注意的是 `status` 字段为 `ok` 而 `count` 为 0——即调用本身成功送达服务端并被正常处理，只是返回空集，符合 API 鉴权通过但检索后端不可用或额度耗尽的典型表现[1]。

T3 还针对同一后端进行了多轮参数化重试（不同 depth/topic/include_answer/fetch_content 组合及 4 个异构域名），均无效，据此判断继续重试的边际收益为零[2]。

### 2.2 抓取通道对所有域名失败

`web_search---fetch_page` 在 T2 中对所有 URL 返回 `fetch_success:false`，`content` 为空字符串，`fetch_error` 亦为空[1]。T3 中尝试抓取的四个 URL 全部失败：`https://nca2018.globalchange.gov/chapter/22/`、`https://nca2018.globalchange.gov/chapter-22/`、`https://www.usgs.gov/climate-change`、`https://en.wikipedia.org/wiki/Effects_of_climate_change_on_tourism`[2]。T2 额外尝试的域名还包括 `tandfonline.com/doi/full/10.1080/02664739.2022.2036915` 与 `scholar.google.com` 检索页[1]。

判别性测试是 `https://example.com`：连这类极简静态页面也抓取失败[1]。该页面几乎不可能因反爬、超时或 DNS 问题而失败，因此可以排除目标站点侧的原因[1]。

### 2.3 根因判定：环境级凭证故障

`ms_agent.log` 显示每次 fetch 均在约 **0.08–0.12 秒**内返回 `ok=False source=tavily_extract`[1][2]。亚十分之一秒量级的失败远短于一次真实 HTTP 往返加正文解析所需时间，说明请求并未真正抵达目标站点，而是在 Tavily extract 接口的前置校验阶段即被拒绝；这是后端 API 立即拒绝的特征，而非站点级屏蔽或超时[1][2]。日志逐条形如：

```
[web_search] fetch done url=https://example.com elapsed=?s ok=False source=tavily_extract
[web_search] fetch done url=https://en.wikipedia.org/wiki/Effects_of_climate_change_on_tourism elapsed=0.10s ok=False source=tavily_extract
[web_search] fetch done url=https://nca2018.globalchange.gov/chapter-22/ elapsed=0.12s ok=False source=tavily_extract
[web_search] fetch done url=https://www.usgs.gov/climate-change elapsed=0.11s ok=False source=tavily_extract
```

启动阶段的日志线索 `Replacing tavily_api_key with extra value.` 紧接 `Initialized search engine: tavily`，表明配置已加载但密钥无效或额度耗尽[1]。因此根因判定为 **Tavily API 密钥无效或额度耗尽所致的环境级凭证故障，属基础设施配置问题，而非查询构造问题**，需运维侧修复凭证后方可重试[1]。

### 2.4 故障的全局性与并行复现

同一 run 内并行的另一个 searcher 子代理记录了完全相同的失败签名，证明这是环境级全局故障而非本会话偶发问题[1]。T2 卡片将该并行会话标识为 task T3、session id `...-searcher_tool-0e54cc69`，其失败包括对 `nca2018.globalchange.gov/chapter-22` 与 `usgs.gov/climate-change` 的抓取失败[1]；T3 卡片则记载并行 agent 的 memory 条目为 `deep-research-researcher-searcher_tool-54216135`，在无关域名 `tandfonline.com` 与 `scholar.google.com` 上遭遇同样的 `ok=False`、`elapsed≈0.09–0.10s`[2]。两份记录指向的是同一次跨会话复现，仅在会话标识的书写形式上不一致，这一点在第2.5节作为待核验项列出。跨域名、跨主题的一致复现排除了瞬时抖动或单次查询不当的解释，同时两个独立会话共享同一失效凭证池，进一步排除了配额瞬时恢复的可能[1][2]。

### 2.5 离线替代数据源的排查（均为空）

在确认在线通道失效后，T2 与 T3 分别对工作目录及全局配置目录做了递归核查，结果一致：不存在任何可供离线利用的文献副本，也不存在其他 agent 先前收集的可复用证据[1][2]。

| 核查位置 | 方法 | 结果 |
|---|---|---|
| 工作目录全部文件 | glob `**/*` | 仅框架自身文件：plan.json、plan.md、checklist.yaml、ms_agent.log、search_plan_T2_*.md、search_plan_T3_*.md；无 PDF/txt/csv/bib 研究语料[1][2] |
| `<HOST_WORKSPACE>/ms-agent/ms_agent_eval/dr_bench/results/runs_r7` | glob | 路径不存在，返回 "Not a directory"[1] |
| `<HOME>/.ms_agent/**/*.md` | glob | 0 个文件[1] |
| `<HOME>/.ms_agent/**/*evidence*` | glob | 0 个文件[1] |
| 项目 transcript 目录 | glob `**/*` | 仅 4 组 session_*.jsonl/.meta.json，为框架逐字对话记录，按协议不得作为研究发现引用[1] |
| `.ms_agent/memory/*.json` | 关键词 `recreation\|climate\|ski\|drought` 检索后读取 | 命中的是本会话自身的逐字转录，内含本会话的 system prompt、本会话自己的 tool 调用参数，以及上述 count:0 与 fetch_success:false 的原始返回值；属框架记录而非外部证据，已按协议排除[2] |
| evidence_store 索引 | load_index | `total_notes: 0, total_analyses: 0`[1][2] |
| evidence_store 列表 | list_notes | `count: 0`[1] |
| evidence_store 关键词 | search_notes("recreation") | `count: 0`[1] |

T3 特别指出，`evidence_store` 在尝试之前与之后各执行一次检查，两次均为 `total_notes: 0`、`notes: []`，因此无可继承的既有证据网络[2]。综合来看，既无可离线利用的文献副本，也无他人已收集的证据可复用[1][2]。

唯一持久化的实质记录即为诊断性证据卡本身：T2 写入 `note_id=674e8b`（quality_score 0），T3 写入 `note_id=444eeb`（quality_score 100），二者均位于 `evidence/notes/` 下，用于固定故障证据链以支持审计与复现[1][2]。除这两张诊断卡外，本轮未写入任何研究证据卡片——因为不存在经过核实的研究证据可写[2]。
