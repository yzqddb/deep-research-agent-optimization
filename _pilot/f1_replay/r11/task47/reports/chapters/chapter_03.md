## 3. 证据缺口的技术成因与后续补证路径

前一章的全部 not found 都源于同一个原因：外部检索能力在本次运行中完全缺失。本章给出可核实的故障证据链、本地替代源的排查结果，以及修复后可直接续跑的补证路径。

### 3.1 检索工具失效的可核实证据链

T3 任务的执行窗口为 2026-11-26 的 11:17 至 11:19 UTC，其间两个可用的网络检索工具全部失效，致使该任务无法执行[2]。T2 任务在同一时段遭遇完全相同的情形[1]。

**搜索接口零结果。** `web_search---tavily_search` 在 T2 侧经过九次以上不同形态的调用后，全部返回 count=0 且无任何结果[1]；T3 侧同样对每一次查询都返回 `{"status":"ok","count":0,"results":[],"message":"No search results found."}`，包括"NASA climate change"与"climate change recreation"这类必然有大量结果的宽泛对照查询，参数组合覆盖了 search_depth 的 basic、advanced 与 ultra-fast 三档、topic=general、有无 include_answer 以及 fetch_content=false[2]。值得注意的是 status 为 ok 而 count 为 0——调用本身成功送达服务端并被正常处理，只是返回空集，符合鉴权通过但检索后端不可用或额度耗尽的典型表现[1]。T2 侧尝试的查询式从宽泛到高度具体不等，例如 national park visitation weather temperature precipitation empirical study elasticity degree days、ski resort visits snow depth inches economic model artificial snowmaking United States temperature threshold、weather effects on national park visitation demand tourism climate US、effects of weather on outdoor recreation participation temperature rainfall study、golf rounds rainfall temperature econometric analysis United States，以及 weather and outdoor recreation demand、outdoor recreation weather climate United States、skiing weather demand[1]。

**抓取接口全域失败。** `web_search---fetch_page` 对所有 URL 一律返回 fetch_success:false、空 content 与空 fetch_error，其中包括作为判别性测试的极简静态页 https://example.com[1]。T3 侧四次抓取尝试同样全部失败，目标分别为 nca2018.globalchange.gov/chapter/22/、nca2018.globalchange.gov/chapter-22/、www.usgs.gov/climate-change 与 en.wikipedia.org/wiki/Effects_of_climate_on_tourism[2]。example.com 几乎不可能因反爬、超时或 DNS 问题而失败，因此目标站点侧的原因可以排除[1]。

**日志判据指向服务层。** `ms_agent.log` 显示每次抓取的耗时仅为 0.08–0.12 秒，source=tavily_extract，ok=False[1]。亚十分之一秒的失败远短于一次真实 HTTP 往返加正文解析所需时间，说明请求并未真正抵达目标站点，而是在 Tavily extract 接口的前置校验阶段即被拒绝；这属于后端 API 立即拒绝，而非站点级屏蔽或超时[1][2]。日志中 `Replacing tavily_api_key with extra value.` 紧接 `Initialized search engine: tavily` 的顺序表明配置已加载但密钥无效或额度耗尽，因此根因为 Tavily API 密钥无效或额度耗尽的环境级凭证故障，而非查询构造问题[1]。

**故障为全局性而非会话偶发。** 同一 run 内并行运行的另一个 searcher 子代理出现了相同的失败签名，证实这是全局故障[1]。该并行代理针对 tandfonline.com 与 scholar.google.com 等与本主题无关的域名遭遇了完全一致的失败，跨域名、跨主题的一致复现进一步排除了瞬时抖动或单次查询不当的解释，并将结论锁定为 Tavily API 后端的全局中断[1][2]。

### 3.2 本地替代语料与既有证据库的排查结果

在检索通道失效后，工作目录内不存在任何可供离线利用的研究语料，仅有框架配置文件[1]。递归列举得到的文件限于 plan.md、plan.json、checklist.yaml、ms_agent.log 以及两份检索计划文件，无 PDF、txt、csv、bib 或数据集[1][2]。排查的位置、方法与结果汇总如下：

| 核查位置 | 方法 | 结果 |
|---|---|---|
| 工作目录全部文件 | glob `**/*` | 仅框架自身文件，无文献语料[1][2] |
| `<HOST_WORKSPACE>/ms-agent/ms_agent_eval/dr_bench/results/runs_r7` | glob 文献语料 | 路径不存在，返回 Not a directory[1] |
| `<HOME>/.ms_agent` 下 `**/*.md` | glob | 0 个文件[1] |
| `<HOME>/.ms_agent` 下 `**/*evidence*` | glob | 0 个文件[1] |
| 项目 transcript 目录 | glob `**/*` | 仅 4 组 session 逐字记录，按协议不得作为研究发现引用[1] |
| `.ms_agent/memory/*.json` | 关键词命中后读取 | 为本会话自身的逐字转录，非独立证据[1][2] |
| evidence_store 索引与列表 | load_index / list_notes / search_notes("recreation") | total_notes=0，无可复用的他人证据[1][2] |

其中需要特别说明 memory 文件的性质：它们虽被 recreation、climate、ski、drought 等关键词命中，但内容是本会话自身工具调用及其返回值的逐字回显，属于框架记录而非外部证据，因而依协议予以排除[1][2]。证据库在尝试前后均被核验为空（total_notes: 0），故亦无可继承的既有证据网络[1][2]。综合来看，既无离线文献副本，也无其他 agent 先前收集的可复用证据，因此七类活动的全部证据格子一律记为 not found[1]。

### 3.3 补证路径与阈值解读纪律

第一，运维侧须修复 Tavily 凭证，更换有效的 tavily_api_key 或补充额度，并以抓取 example.com 作为最小可用性冒烟测试——只有该测试返回正文，才说明检索链路恢复[1]。第二，两轮已设计好的检索计划可直接复用：T2 计划采用三轮 broad-to-narrow 策略，第一轮定位各活动的原始实证研究，第二轮做阈值细化与空缺格子补齐，第三轮核实 DOI 与来源元数据[1]；T3 计划则已保存 A 至 G 共七个检索域及其对应查询式，网络恢复后可直接续跑[2]。第三，重试时的检索要点是显式定位各类活动的列举型来源，例如国家公园访客统计、雪场经营管理信息系统类数据、共享单车出行日志、高尔夫回合数统计与露营地入住率，并保留因变量的原始单位以便正确的摄氏换算标注[1]。第四，专题优先目标应包括第四次国家气候评估的游憩与旅游章节及其后续版本、Dawson 与 Scott 关于佛蒙特州滑雪运营季与自然雪可靠性的投影研究系列、美国垦务局的 Lake Mead 与 Powell 水位及码头关闭记录、科罗拉多河径流削减实测序列、国家公园管理局烟霾与火灾对入园量影响的研究，以及 NOAA 强降水趋势的区域分解[2]。

最后是贯穿始终的解读纪律：重试所得的每一个阈值都必须逐条绑定其原始研究的活动定义、指标口径与研究地点，严禁跨研究合并为普适阈值；每一项结论还须显式标注其属于观测归因还是气候模式投影，数值须原样带单位并附基线期、情景标签、时间窗与地理范围限定语[1][2]。唯有如此，本报告第 2 章表格中的 not found 才能在下一轮被真正可靠的定量证据替换，而不是被看似精确实则未经核对的数字填满。