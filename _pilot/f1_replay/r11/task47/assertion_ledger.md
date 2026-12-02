# Assertion Ledger

每行对应 report_generator---get_assertion_worklist 返回的一条事实。
格式：`<n>. STATED <chapter_id> :: <报告中写下的句子>` 或 `<n>. OMITTED <理由>`

1. STATED 3 :: T3 任务的执行窗口为 2026-11-26 的 11:17 至 11:19 UTC，其间两个可用的网络检索工具全部失效，致使该任务无法执行。
2. STATED 3 :: T3 侧同样对每一次查询都返回 `{"status":"ok","count":0,"results":[],"message":"No search results found."}`，包括"NASA climate change"与"climate change recreation"这类必然有大量结果的宽泛对照查询。
3. STATED 3 :: T3 侧四次抓取尝试同样全部失败，目标分别为第四次国家气候评估第 22 章的两个页面地址（chapter/22/ 与 chapter-22/）、美国地质调查局的气候变化专页，以及维基百科关于气候变化对旅游影响的词条页（诊断卡中该词条名漏抄一词，已按执行结果文件的完整形式订正）。
4. STATED 3 :: `ms_agent.log` 显示每次抓取的耗时仅为 0.08–0.12 秒，source=tavily_extract，ok=False；这属于后端 API 立即拒绝，而非站点级屏蔽或超时。
5. STATED 3 :: 该并行代理针对 tandfonline.com 与 scholar.google.com 等与本主题无关的域名遭遇了完全一致的失败，跨域名、跨主题的一致复现将结论锁定为 Tavily API 后端的全局中断。
6. STATED 3 :: 在检索通道失效后，工作目录内不存在任何可供离线利用的研究语料，仅有框架配置文件（plan.md、plan.json、checklist.yaml、ms_agent.log 以及两份检索计划文件），transcript 属框架逐字记录。
7. STATED 3 :: memory 文件虽被 recreation、climate、ski、drought 等关键词命中，但内容是本会话自身工具调用及其返回值的逐字回显，属于框架记录而非外部证据。
8. STATED 3 :: 证据库在尝试前后均被核验为空（total_notes: 0），故亦无可继承的既有证据网络。
9. STATED 2 :: T3 侧作出了同样的判断：在要求可引用精确数值、单位、基线期、排放情景与原始来源的高准确性条件下，零条实质性证据卡片被刻意写入，以避免编造统计数字与引文。
10. STATED 1 :: 该禁阅规则在本轮得到完全遵守——两份诊断记录均确认，被排除的那份系统综述及其四个 URL 自始至终未被搜索、抓取或引用。
11. STATED 3 :: `web_search---tavily_search` 在 T2 侧经过九次以上不同形态的调用后，全部返回 count=0 且无任何结果。
12. STATED 3 :: `web_search---fetch_page` 对所有 URL 一律返回 fetch_success:false、空 content 与空 fetch_error，其中包括作为判别性测试的极简静态页 https://example.com。
13. STATED 3 :: T2 侧的 `ms_agent.log` 显示每次抓取的耗时仅为 0.08–0.12 秒，source=tavily_extract，ok=False，且 fetch_error 字段为空。
14. STATED 3 :: 根因为 Tavily API 密钥无效或额度耗尽的环境级凭证故障，而非查询构造问题。
15. STATED 3 :: 同一 run 内并行运行的另一个 T3 searcher 子代理出现了相同的失败签名，证实这是全局故障。
16. STATED 3 :: 工作目录内无任何 PDF、txt、csv、bib 或数据集形式的研究语料，仅有框架配置文件。
17. STATED 3 :: 路径 <HOST_WORKSPACE>/ms-agent/ms_agent_eval/dr_bench/results/runs_r7 不存在，检索时返回 Not a directory。
18. STATED 3 :: <HOME>/.ms_agent 目录下既无 *.md 文件也无 *evidence* 文件，两项 glob 排查的结果均为 0 个文件。
19. STATED 3 :: T2 侧对 evidence_store 共享库执行 load_index、list_notes 与 search_notes("recreation") 三项核验，结果均为 total_notes=0，无任何可复用的他人证据。
20. STATED 2 :: 七类活动——一般性游览／国家公园访问、钓鱼、雪上活动／滑雪、水上活动、露营（帐篷与房车）、自行车与高尔夫——的温度阈值与降水效应证据格子全部为 not found。
21. STATED 1 :: 由于所有网络调用均失败，任何页面正文与检索摘要都未曾进入上下文，禁阅清单中的那份系统综述及其四个 URL 在本轮完全未被接触。
